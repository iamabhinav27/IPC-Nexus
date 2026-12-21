"""Local HTTP adapter for the existing IPC Nexus engines.

Run from the repository root: python web_api.py
Anonymous browser sessions, with bounded server-wide experiment concurrency.
"""
from dataclasses import asdict
from contextlib import asynccontextmanager
from web_sessions import SessionMiddleware, registry, get_session, Session, PUBLIC_ORIGIN, setting
import asyncio
from ipc_capacity import request_cost, BUSY, TOO_LARGE
from typing import Literal
from fastapi import FastAPI, HTTPException, Depends
from pydantic import BaseModel, Field
from typing import Annotated
from benchmark_engine import BenchmarkConfig, run_suite
from bankers_algorithm import Banker
from deadlock_scenario import run_scenario
from ipc_inspector import InspectorSession
from synchronization_lab import run_producer_consumer, run_race_condition

@asynccontextmanager
async def lifespan(app):
    import anyio
    anyio.to_thread.current_default_thread_limiter().total_tokens = setting("IPC_API_THREADS", 12, 4, 40)
    registry.reopen()
    async def reap():
        while True:
            await asyncio.sleep(5)
            await asyncio.to_thread(registry.sweep)
    reaper = asyncio.create_task(reap())
    try:
        yield
    finally:
        reaper.cancel()
        await asyncio.to_thread(registry.shutdown)

app = FastAPI(title="IPC Nexus API", version="0.4.0", lifespan=lifespan,
              docs_url=None if PUBLIC_ORIGIN else "/docs",
              redoc_url=None if PUBLIC_ORIGIN else "/redoc",
              openapi_url=None if PUBLIC_ORIGIN else "/openapi.json")
app.add_middleware(SessionMiddleware)
Browser = Annotated[Session, Depends(get_session)]
Mechanism = Literal["pipe", "queue", "shared"]

def execute(session, route, request, callback):
    units = request_cost(route, request)
    if units > session.lock.budget.capacity:
        raise HTTPException(422, TOO_LARGE)
    if not session.lock.acquire(blocking=False, units=units):
        raise HTTPException(409, BUSY)
    try:
        return callback()
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc
    except (RuntimeError, TimeoutError, OSError) as exc:
        raise HTTPException(500, str(exc)) from exc
    finally:
        session.lock.release()

class LiveInput(BaseModel):
    mechanism: Mechanism = "pipe"
    workers: int = Field(default=4, ge=2, le=8)
    deadlock: bool = False

@app.post("/api/live/start")
def live_start(request: LiveInput, browser: Browser):
    try:
        return browser.live.start(request.workers, request.mechanism, request.deadlock)
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc
    except RuntimeError as exc:
        raise HTTPException(409, str(exc)) from exc

@app.get("/api/live/status")
def live_status(browser: Browser, after: int = 0, session: int = -1):
    return browser.live.snapshot(after, session)

@app.post("/api/live/stop")
def live_stop(browser: Browser):
    return browser.live.stop()

class Message(BaseModel):
    mechanism: Mechanism = "queue"
    workers: int = Field(default=2, ge=2, le=8)
    src: int = Field(default=0, ge=0, le=7)
    dst: int = Field(default=1, ge=0, le=7)
    data: str = Field(default="Hello from IPC Nexus", max_length=1024)

class InspectorInput(Message):
    receive: bool = True
    count: int = Field(default=1, ge=1, le=16)

class BenchmarkInput(BaseModel):
    workers: int = Field(default=4, ge=2, le=8)
    messages: int = Field(default=100, ge=1, le=1000)
    payload: int = Field(default=128, ge=8, le=1024)
    repeats: int = Field(default=1, ge=1, le=3)

class DeadlockInput(BaseModel):
    cycles: list[Annotated[int, Field(strict=True, ge=2, le=12)]] = Field(default=[2, 3], min_length=1, max_length=4)

ResourceCount = Annotated[int, Field(strict=True, ge=0, le=1000000)]
ResourceRow = Annotated[list[ResourceCount], Field(min_length=1, max_length=8)]

class BankerInput(BaseModel):
    available: list[ResourceCount] = Field(min_length=1, max_length=8)
    allocation: list[ResourceRow] = Field(min_length=1, max_length=20)
    maximum: list[ResourceRow] = Field(min_length=1, max_length=20)
    operation: Literal["safety", "request", "release"] = "safety"
    pid: int = Field(default=0, ge=0, le=19)
    values: list[ResourceCount] = Field(default_factory=list, max_length=8)

class BufferInput(BaseModel):
    items: int = Field(default=30, ge=1, le=200)
    capacity: int = Field(default=5, ge=1, le=16)

class RaceInput(BaseModel):
    workers: int = Field(default=4, ge=2, le=8)
    iterations: int = Field(default=100, ge=1, le=500)

def run_messages(request, count=1, receive=True):
    if request.src == request.dst or max(request.src, request.dst) >= request.workers:
        raise ValueError("Choose two distinct worker indices within the worker count.")
    with InspectorSession(mechanism=request.mechanism, workers=request.workers) as session:
        accepted = [session.send(request.src, request.dst, request.data) for _ in range(count)]
        before = session.snapshot()
        messages = []
        if receive:
            for _ in range(sum(accepted)):
                message = session.receive(request.dst, wait_seconds=0.5)
                if message is not None:
                    messages.append(message)
        after = session.snapshot()
        return {"accepted": sum(accepted), "messages": messages, "before": before, "after": after}

@app.get("/api/health")
def health():
    return {"status":"ok", "engine":"IPC Nexus", "version":"0.4.0", "release":"0.6.0", "mode":"isolated-sessions"}

@app.post("/api/simulator")
def simulator(request: Message, browser: Browser):
    if PUBLIC_ORIGIN and request.workers != 2:
        raise HTTPException(422, "The hosted landing demo supports two workers. Use the simulator lab for larger experiments.")
    return execute(browser, "simulator", request, lambda: run_messages(request))

@app.post("/api/inspector")
def inspector(request: InspectorInput, browser: Browser):
    return execute(browser, "inspector", request, lambda: run_messages(request, request.count, request.receive))

@app.post("/api/benchmark")
def benchmark(request: BenchmarkInput, browser: Browser):
    return execute(browser, "benchmark", request, lambda: {"rows": run_suite(BenchmarkConfig(request.workers, request.messages, request.payload, 25), repeats=request.repeats)})

# Compatibility routes use this browser's bounded job controller as well.
@app.post("/api/benchmark/start")
def benchmark_start(request: BenchmarkInput, browser: Browser):
    try:
        return browser.jobs.start("benchmark", request)
    except RuntimeError as exc:
        raise HTTPException(409, str(exc)) from exc

@app.get("/api/benchmark/status/{job_id}")
def benchmark_status(job_id: str, browser: Browser):
    job = browser.jobs.status(job_id)
    if job is None or job["route"] != "benchmark":
        raise HTTPException(404, "Benchmark session no longer exists. Run a new benchmark.")
    return {"id":job["id"], "status":job["status"], "rows":job["state"].get("rows", []),
            "total":3*job["config"]["repeats"], "current":job["state"].get("current"), "error":job["error"]}

@app.post("/api/deadlock")
def deadlock(request: DeadlockInput, browser: Browser):
    if any(n < 2 for n in request.cycles) or sum(request.cycles) > 12:
        raise HTTPException(422, "Cycle sizes must be at least 2, with a total of at most 12 workers.")
    return execute(browser, "deadlock", request, lambda: asdict(run_scenario(tuple(request.cycles), timeout=25)))

@app.post("/api/banker")
def banker(request: BankerInput, browser: Browser):
    def run():
        model = Banker(request.available, request.allocation, request.maximum)
        result = None
        if request.operation == "request":
            result = asdict(model.request(request.pid, request.values))
        elif request.operation == "release":
            result = asdict(model.release(request.pid, request.values))
        return {"snapshot":model.snapshot(), "safety":asdict(model.safety()), "operation_result":result}
    return execute(browser, "banker", request, run)

@app.post("/api/buffer")
def buffer(request: BufferInput, browser: Browser):
    return execute(browser, "buffer", request, lambda: asdict(run_producer_consumer(request.items, request.capacity)))

@app.post("/api/race")
def race(request: RaceInput, browser: Browser):
    return execute(browser, "race", request, lambda: asdict(run_race_condition(request.workers, request.iterations)))

# Interactive experiment sessions, independent of the original synchronous API.
_MODELS = {"benchmark": BenchmarkInput, "deadlock": DeadlockInput,
           "banker": BankerInput, "inspector": InspectorInput,
           "buffer": BufferInput, "race": RaceInput}

@app.post("/api/jobs/{route}/start")
def job_start(route: str, body: dict, browser: Browser):
    from pydantic import ValidationError
    if route not in _MODELS:
        raise HTTPException(404, "Unknown experiment")
    try:
        request = _MODELS[route].model_validate(body)
        return browser.jobs.start(route, request)
    except ValidationError as exc:
        raise HTTPException(422, str(exc)) from exc
    except RuntimeError as exc:
        raise HTTPException(409, str(exc)) from exc

@app.get("/api/jobs/{token}")
def job_status(token: str, browser: Browser):
    job = browser.jobs.status(token)
    if job is None:
        raise HTTPException(404, "Experiment session not found.")
    return job

@app.post("/api/jobs/{token}/stop")
def job_stop(token: str, browser: Browser):
    if not browser.jobs.stop(token):
        raise HTTPException(404, "Experiment session not found.")
    return {"status":"stopping"}

# Serve the production React build from the same origin when it exists.
from pathlib import Path
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
_dist = Path(__file__).resolve().parent / "web" / "dist"
if _dist.is_dir():
    @app.get("/labs/{lab}", include_in_schema=False)
    def lab_page(lab: str):
        if lab not in ("simulator", "benchmark", "deadlock", "banker", "inspector", "sync"):
            raise HTTPException(404, "Unknown lab")
        return FileResponse(_dist / "index.html")
    app.mount("/", StaticFiles(directory=str(_dist), html=True), name="website")

if __name__ == "__main__":
    import multiprocessing as mp
    import uvicorn
    mp.freeze_support()
    uvicorn.run(app, host="127.0.0.1", port=8000)
