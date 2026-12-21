"""Anonymous browser isolation and admission control for a single ASGI process."""
import os
import base64
import binascii
import secrets
import threading
import time
from urllib.parse import urlsplit

from fastapi import HTTPException, Request
from starlette.responses import JSONResponse
from live_simulator import LiveSimulator
from web_jobs import WebJobs


def setting(name, default, low, high):
    value = int(os.environ.get(name, default))
    if not low <= value <= high:
        raise ValueError(f"{name} must be between {low} and {high}")
    return value


class TaskBudget:
    def __init__(self, capacity):
        self.capacity = capacity
        self.used = 0
        self.guard = threading.Lock()

    def acquire(self, units):
        with self.guard:
            if self.used + units > self.capacity:
                return False
            self.used += units
            return True

    def release(self, units):
        with self.guard:
            self.used -= units


class Admission:
    """A session can occupy only one global experiment slot at once."""
    def __init__(self, global_slots, budget):
        self.budget = budget
        self.units = 0
        self.local = threading.Lock()
        self.global_slots = global_slots

    def acquire(self, blocking=False, units=1):
        if not self.local.acquire(blocking=False):
            return False
        if not self.global_slots.acquire(blocking=False):
            self.local.release()
            return False
        if not self.budget.acquire(units):
            self.global_slots.release()
            self.local.release()
            return False
        self.units = units
        return True

    def release(self):
        self.budget.release(self.units)
        self.units = 0
        self.global_slots.release()
        self.local.release()

    def locked(self):
        return self.local.locked()


class Session:
    def __init__(self, slots, budget):
        self.lock = Admission(slots, budget)
        self.live = LiveSimulator(self.lock)
        self.jobs = WebJobs(self.lock)
        self.last_seen = time.monotonic()
        self.inflight = 0
        self.tokens = 80.0
        self.refill = self.last_seen

    def admit_request(self, now):
        self.tokens = min(80, self.tokens + (now - self.refill) * 40)
        self.refill = now
        if self.tokens < 1 or self.inflight >= 8:
            return False
        self.tokens -= 1
        self.inflight += 1
        self.last_seen = now
        return True


class SessionRegistry:
    def __init__(self):
        self.limit = setting("IPC_MAX_SESSIONS", 32, 2, 256)
        self.idle_ttl = setting("IPC_SESSION_IDLE_SECONDS", 900, 60, 86400)
        self.slots = threading.BoundedSemaphore(setting("IPC_MAX_ACTIVE", 2, 1, 8))
        self.budget = TaskBudget(setting("IPC_TASK_BUDGET", 96, 8, 512))
        self.guard = threading.RLock()
        self.sessions = {}
        self.closing = False
        self.new_tokens = 32.0
        self.new_refill = time.monotonic()

    def get(self, token):
        now = time.monotonic()
        with self.guard:
            if self.closing:
                raise HTTPException(503, "Server is shutting down.")
            entry = self.sessions.get(token) if token else None
            if entry is None:
                self.new_tokens = min(32, self.new_tokens + (now-self.new_refill)*4)
                self.new_refill = now
                if self.new_tokens < 1 or len(self.sessions) >= self.limit:
                    raise HTTPException(429, "Too many browser sessions. Try again later.")
                self.new_tokens -= 1
                token = secrets.token_urlsafe(32)
                entry = self.sessions[token] = Session(self.slots, self.budget)
                created = True
            else:
                created = False
            if not entry.admit_request(now):
                raise HTTPException(429, "Too many requests. Wait a moment.")
            return token, entry, created

    def release(self, entry):
        with self.guard:
            entry.inflight -= 1

    def sweep(self):
        now = time.monotonic()
        with self.guard:
            entries = list(self.sessions.items())
        for token, entry in entries:
            entry.jobs.cancel_if_expired(now)
            with self.guard:
                if (self.sessions.get(token) is entry and not entry.inflight
                    and not entry.lock.locked() and now-entry.last_seen > self.idle_ttl):
                    del self.sessions[token]

    def shutdown(self):
        with self.guard:
            self.closing = True
            entries = list(self.sessions.values())
        for entry in entries:
            entry.jobs.stop()
        for entry in entries:
            entry.live.stop()
        for entry in entries:
            entry.jobs.join(10)
        with self.guard:
            self.sessions.clear()

    def reopen(self):
        with self.guard:
            self.closing = False
            self.new_tokens = 32
            self.new_refill = time.monotonic()


registry = SessionRegistry()
PUBLIC_ORIGIN = os.environ.get("IPC_PUBLIC_ORIGIN", "").rstrip("/")
# Validate the configured origin. HTTPS termination must be provided by the host.
if PUBLIC_ORIGIN:
    parsed = urlsplit(PUBLIC_ORIGIN)
    if parsed.scheme != "https" or not parsed.netloc or parsed.path or parsed.query or parsed.fragment or parsed.username:
        raise ValueError("IPC_PUBLIC_ORIGIN must be an https origin, without a path")
DEMO_PASSWORD = os.environ.get("IPC_DEMO_PASSWORD", "")
# Set IPC_DEMO_PASSWORD="" and IPC_PUBLIC_OPEN=1 to serve the public demo without a login.
PUBLIC_OPEN = os.environ.get("IPC_PUBLIC_OPEN", "") == "1" and not DEMO_PASSWORD
if PUBLIC_ORIGIN and not PUBLIC_OPEN and len(DEMO_PASSWORD.encode("utf-8")) < 24:
    raise ValueError("Public mode requires IPC_DEMO_PASSWORD of at least 24 bytes. Use a random secret.")
PUBLIC_HOST = urlsplit(PUBLIC_ORIGIN).hostname if PUBLIC_ORIGIN else None

def authorized(value):
    try:
        scheme, encoded = value.split(" ", 1)
        if scheme.lower() != "basic" or len(encoded) > 1024:
            return False
        expected = b"ipc:" + DEMO_PASSWORD.encode("utf-8")
        return secrets.compare_digest(base64.b64decode(encoded, validate=True), expected)
    except (ValueError, binascii.Error):
        return False

COOKIE = "__Host-ipc_session" if PUBLIC_ORIGIN else "ipc_session"
MAX_BODY = 32768


def get_session(request: Request):
    return request.state.ipc_session


class SessionMiddleware:
    """Limit request size, reject browser cross-origin writes, supply a private cookie."""
    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            return await self.app(scope, receive, send)
        path = scope["path"]
        api = path.startswith("/api/") and path != "/api/health"
        request = Request(scope)
        async def reject(status, detail):
            response = JSONResponse({"detail": detail}, status_code=status,
                                    headers={"Cache-Control": "no-store"})
            await response(scope, receive, send)
        if PUBLIC_ORIGIN and path != "/api/health":
            if request.url.hostname != PUBLIC_HOST:
                return await reject(403, "Use the configured HTTPS hostname.")
            if not PUBLIC_OPEN and not authorized(request.headers.get("authorization", "")):
                response = JSONResponse({"detail": "Invite-only IPC Nexus demo."}, status_code=401,
                    headers={"WWW-Authenticate": 'Basic realm="IPC Nexus demo", charset="UTF-8"',
                             "Cache-Control": "no-store"})
                return await response(scope, receive, send)
            if path in {"/api/benchmark", "/api/deadlock", "/api/banker", "/api/buffer", "/api/race", "/api/inspector", "/api/benchmark/start"} or path.startswith("/api/benchmark/status/"):
                return await reject(404, "Use the interactive experiment workspace.")
        if not PUBLIC_ORIGIN:
            # The development server is loopback-only; reject unrelated Host
            # values (including DNS-rebinding attempts). TestClient is in-process.
            host = request.url.hostname
            test_host = host == "testserver" and request.client and request.client.host == "testclient"
            if host not in ("localhost", "127.0.0.1", "::1") and not test_host:
                return await reject(403, "Use the localhost URL printed by IPC Nexus.")
        if api and request.method == "POST":
            origin = request.headers.get("origin")
            if request.headers.get("sec-fetch-site") == "cross-site" or (
                origin and origin != (PUBLIC_ORIGIN or str(request.base_url).rstrip("/"))):
                return await reject(403, "Cross-origin experiment request rejected.")
            try:
                if int(request.headers.get("content-length", "0")) > MAX_BODY:
                    return await reject(413, "Request body too large.")
            except ValueError:
                return await reject(400, "Invalid Content-Length.")
            body = bytearray()
            while True:
                message = await receive()
                if message["type"] == "http.disconnect":
                    return
                body.extend(message.get("body", b""))
                if len(body) > MAX_BODY:
                    return await reject(413, "Request body too large.")
                if not message.get("more_body", False):
                    break
            if body and request.headers.get("content-type", "").split(";")[0].strip().lower() != "application/json":
                return await reject(415, "Use application/json.")
            original_receive = receive
            delivered = False
            async def receive():
                nonlocal delivered
                if not delivered:
                    delivered = True
                    return {"type":"http.request","body":bytes(body),"more_body":False}
                return await original_receive()
        entry = None
        cookie = None
        # Bootstrap the browser cookie before JS starts polling. Health remains stateless.
        if api or (request.method == "GET" and (path == "/" or path.startswith("/labs/")) and not request.cookies.get(COOKIE)):
            try:
                token, entry, created = registry.get(request.cookies.get(COOKIE))
            except HTTPException as exc:
                return await reject(exc.status_code, exc.detail)
            scope.setdefault("state", {})["ipc_session"] = entry
            if created:
                cookie = f"{COOKIE}={token}; Path=/; HttpOnly; SameSite=Strict" + ("; Secure" if PUBLIC_ORIGIN else "")
        async def secure_send(message):
            if message["type"] == "http.response.start":
                headers = list(message.get("headers", []))
                headers += [(b"x-content-type-options", b"nosniff"), (b"x-frame-options", b"DENY"),
                            (b"referrer-policy", b"no-referrer")]
                if PUBLIC_ORIGIN or path.startswith("/api/") or path == "/" or path.startswith("/labs/"):
                    headers = [(k,v) for k,v in headers if k.lower() != b"cache-control"]
                    headers.append((b"cache-control", b"no-store"))
                if cookie:
                    headers.append((b"set-cookie", cookie.encode("ascii")))
                message["headers"] = headers
            await send(message)
        try:
            await self.app(scope, receive, secure_send)
        finally:
            if entry:
                registry.release(entry)
