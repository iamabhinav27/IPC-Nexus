# IPC Nexus — web edition

This package contains the original IPC Nexus development handoff plus a separate React web edition. The QML application and original algorithm modules are unchanged. The snapshot incorporates feature-branch work that may not yet be merged upstream: coordinate with the maintainer before opening a PR.

## Option A: run the ready-built website (Windows)

Extract the archive and open its inner `IPC-Nexus` folder. Double-click **run-web.bat**.
It creates a local virtual environment, installs Python dependencies, starts the server
on an available localhost port (8001–8020), and opens the actual website URL.
Keep the console window open while using the site. Do not open dist/index.html directly
or use VS Code Live Server, since those do not provide the Python API.

Alternatively, from the inner folder in PowerShell:

```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements-web.txt
python launch_web.py
```

If the browser shows Backend unavailable, verify the console has not stopped, open the
URL it prints, and click Retry connection. If the backend is outdated, stop the old
server and launch this package. No public deployment is provided.

## Option B: frontend development

Terminal 1 (from IPC-Nexus root):
```powershell
.\.venv\Scripts\Activate.ps1
python -m uvicorn web_api:app --host 127.0.0.1 --port 8001
```

Terminal 2:
```powershell
cd web
npm ci
npm run dev
```

Vite proxies /api to port 8001. For a custom backend URL, set `$env:IPC_API_URL`
before running Vite. The prebuilt production site does not require Node.

## Structure

- `web/src/landing.html`, `landing.css`, `motion.js`: approved landing-page visual and animations (original orange/black typography, binary wave, morphing particle sculpture, cable signals).
- `web/src/App.tsx`: landing page at / and standalone experiment pages at /labs/simulator, /labs/benchmark, /labs/deadlock, /labs/banker, /labs/inspector and /labs/sync. Navigation and browser refresh are supported.
- `web_jobs.py`: bounded live experiment sessions, event polling and cooperative cancellation.
- `web/src/components/ui/card.tsx`: reusable shadcn-style card; Tailwind CSS v4, TypeScript and aliases configured.
- `live_simulator.py`: continuous multiprocessing controller and diagnostics.
- `web/src/components/LiveSimulator.tsx`: live monitoring dashboard.
- `web_api.py`: FastAPI adapter for the existing Python engines; it is independent of Qt.
- `web/dist`: ready-to-serve production build.
- `tests/test_web_api.py`: integration tests of actual worker processes.
- `main.py` and `gui.qml`: unchanged desktop app (requires original requirements.txt).

## Feature mapping

- IPC Simulator: real isolated Pipe/Queue/Shared Memory send and receive; landing animation plays only after confirmed backend delivery; full lab runs 2–8 continuous real workers with animated confirmed deliveries, OS PID/CPU/RSS/status, throughput, latency, and timeline export. Shared memory with at least four workers supports arming the original two-lock deadlock demo before Start. Stop before running another lab in the same browser session. A disconnected monitor is automatically stopped after two minutes; live runs are capped at five minutes; the most recent 2,000 timeline entries are retained in memory.
- IPC Inspector: live confirmed message routing and inbox counts; isolated send batch with initial and final inbox / buffer snapshots, optional receive and export; a new session is created and closed per run.
- Benchmarks: actual measured throughput, latency, CPU and RSS with per-worker receive counts, per-run progress and selectable line/bar chart comparisons and CSV/JSON export. Points represent separate runs, not continuous telemetry.
- Deadlock: real bounded multi-cycle detection and cooperative recovery; live wait-for graph connected to lock events. The controlled recovery is paced to make the circular wait visible before cancellation. Show deadlock jumps to the detected cycle in the optional after-run replay.
- Banker's Algorithm: editable matrices, live computed resource pool and safety steps, resource requests/releases, state updated on successful operation.
- Synchronization: live producer-consumer slot operations and occupancy, plus sampled real shared-counter readings during the race and mutex trials.
- Results can be downloaded as JSON, benchmarks also as CSV.

The continuous simulator polls a real Python background controller every 300 ms; OS telemetry is sampled about once per second. Animation illustrates confirmed receipts rather than measuring message transit in real time. Live pause/resume and persistent multi-message inspector sessions are not implemented. The other five pages poll live bounded-session updates roughly every 100 ms. The producer-consumer and race workers are deliberately paced for teaching, and deadlock diagnostics and Banker steps are paced. Benchmark workers are not deliberately slowed; optional shared receive counters add small measurement overhead. Very quick benchmark deliveries may be batched. Banker is an algorithm model, not actual OS resource allocation. Stop requests are cooperative and may take until an observer callback or bounded operation to complete; replay controls are separate and do not pause OS workers. Optional engine observer hooks preserve original default behavior. No fictitious live metrics are displayed. The API permits one active experiment per browser session, up to two active experiments outside Docker by default (eight in base Compose, subject to weighted task reservations), and bounds inputs.

## Tests

Install httpx for the HTTP integration tests:
```powershell
python -m pip install httpx
python -m unittest discover -s tests -p test_web_api.py -v
python -m unittest discover -s tests -p test_live_simulator.py -v
```

Original QML tests need PySide6 separately. Keep the original desktop README and source manifest.

## Public deployment

This build intentionally binds to localhost by default. Phase 6 adds anonymous session ownership, admission controls, cancellation deadlines and container resource quotas. See PRODUCTION_README.md for Docker/CI validation and requirements for authenticated HTTPS deployment. Do not expose the development API directly to the internet.

## Additional tests

`python -m unittest discover -s tests -p test_benchmark_progress.py -v` checks incremental benchmark results. All bounded experiment replay controls change visualization only; they do not pause OS processes.

`python -m unittest discover -s tests -p test_web_jobs.py -v` verifies live results before completion, all six bounded job routes, Stop, and direct lab routes.

For Phase 8 cloud pilot preparation, see CLOUD_DEPLOYMENT.md.
