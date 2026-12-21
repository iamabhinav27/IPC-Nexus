# IPC Nexus — Phase 8 deployment candidate (0.6.0)

The approved UI and all desktop/IPC algorithm source files from the 0.4.0 web release
are unchanged. This release changes the web adapter and two web-only controllers.

## Local Windows use (unchanged)

Extract into a new folder and run the inner `IPC-Nexus/run-web.bat`. It binds to localhost
and opens the actual port. All six modules still use the same endpoints and prebuilt UI.
The API health response retains protocol version 0.4.0 for the approved frontend's
compatibility check and adds release 0.6.0.

## Test

From the project root, with the virtual environment activated:
```powershell
python -m pip install -r requirements-web.txt httpx
python scripts/run_web_tests.py
```
Qt-specific desktop tests are separate. The GitHub Actions workflow will run the
non-Qt suite on Windows and Linux, build the UI, and smoke-test the Docker image
when this project is committed into GitHub. CI is included, not yet executed there.

## Local Docker smoke test (Docker Engine + Compose required)

```powershell
docker compose up --build -d
docker compose ps
docker compose logs -f
```
Open http://127.0.0.1:8001 (Ctrl+C exits log viewing, not the container).
Stop with `docker compose down`. If 8001 is occupied, change only the host side of
the mapped port in compose.yaml or shut down your local development server.

The compose file deliberately binds to loopback, uses 2 CPU cores, 1.5 GiB memory,
128 PIDs, a non-root user, no Linux capabilities, read-only filesystem and an init
process. Container execution must be verified on a Docker-capable machine.
The Dockerfile itself does NOT enforce resource limits; the compose file or host
must do so. Dependency ranges and base image tags still need a deployment-time
dependency scan and reproducibility review.

## Isolation and limits

- Random HttpOnly, SameSite=Strict anonymous cookie, server-side browser state.
  Each browser cookie owns its live simulator, job history and cancellation rights.
  Different browser profiles/incognito windows can work independently. Tabs sharing
  cookies share a session. This is not authenticated user identity.
- One active experiment per session; two active experiments globally by default outside Docker; base Compose sets eight subject to a weighted task budget.
  Busy experiments receive HTTP 409 rather than spawning more workers. Up to 32
  retained sessions, request throttling (40/s per session, burst 80), 8 in-flight
  requests per session, and a global session-creation token bucket. HTTP 429
  indicates capacity/rate pressure. Anonymous clients can still exhaust global
  capacity by rotating cookies; public abuse controls are a further requirement.
- 32 KiB request body limit, JSON-only POST data, origin checks, validated numeric
  matrix dimensions and resource counts, bounded logs and worker counts. API/page
  responses are not cached. Public mode disables interactive API schema pages.
- A live simulator stops at 300 seconds or 120 seconds without monitor polls.
  Background jobs cancel after 120 seconds without job status polls or a
  360-second runtime ceiling, checked cooperatively during engine progress.
  Idle sessions are discarded after 900 seconds. Cleanup stops simulations and
  requests cancellation of jobs. Legacy synchronous bounded experiments keep their
  original engine timeouts; cancellation isn't immediate inside blocking operations.
- In-memory state is lost on process restart. Run **one Uvicorn worker and one
  replica**; do not scale horizontally until session routing and global admission
  are implemented across processes.

## Before exposing to the internet

1. Verify the image builds and tests on the target host; measure CPU/RSS with real
   eight-worker simulations, concurrent experiments and cancellation. Tune the
   server-wide slot limit based on these measurements.
2. Set a random `IPC_DEMO_PASSWORD` (at least 24 bytes) and `IPC_PUBLIC_ORIGIN=https://your-exact-hostname` on the server (not a path).
   Terminate TLS at the host/reverse proxy; public mode issues Secure, HttpOnly,
   host-only session cookies. Do not enable public mode for plain localhost HTTP.
3. Keep the application behind the TLS proxy and restrict access to the backend
   port. Configure the proxy/platform with request body, concurrency, request rate,
   connection and timeout limits; consider authentication or a demo access gate.
   The app is an anonymous demo, not a hardened multi-tenant execution platform.
4. Monitor process cleanup, memory/PID pressure, 409/429 response rates and errors.
   Review dependency/OS image vulnerabilities, pin reviewed dependencies/images,
   and configure deployment health checks. Do not expose the local launch command
   directly to the public internet.
5. Public hosting is a separate step after these checks. No host/account or paid
   infrastructure has been selected.

## Configurable server defaults

| Environment key | Default |
|---|---:|
| IPC_MAX_ACTIVE | 2 |
| IPC_MAX_SESSIONS | 32 |
| IPC_SESSION_IDLE_SECONDS | 900 |
| IPC_LIVE_MAX_SECONDS | 300 |
| IPC_LIVE_IDLE_SECONDS | 120 |
| IPC_JOB_IDLE_SECONDS | 120 |
| IPC_JOB_MAX_SECONDS | 360 |
| IPC_PUBLIC_ORIGIN | unset (local mode) |

## Phase 8 hosted pilot

See CLOUD_DEPLOYMENT.md for the latest hosted access gate, capacity budget, small-host rehearsal, hosted override and launch criteria.
