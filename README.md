# IPC Nexus

**An interactive operating systems laboratory powered by real inter-process communication.**

![Release](https://img.shields.io/badge/release-v0.6.0-f04b23)
![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![React](https://img.shields.io/badge/React-19-61DAFB?logo=react&logoColor=black)
![FastAPI](https://img.shields.io/badge/FastAPI-Backend-009688?logo=fastapi&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-Containerized-2496ED?logo=docker&logoColor=white)

IPC Nexus turns operating systems concepts into interactive, observable experiments. It combines a responsive React interface with a Python multiprocessing backend, allowing students to explore communication, process scheduling effects, deadlocks, resource allocation and synchronization through live visualizations.

Unlike a purely browser-based animation, the IPC experiments create real worker processes and exchange actual messages using operating-system-backed primitives. The interface visualizes confirmed events and measured results.

**Current status:** Web Edition v0.6.0 is published as source code and has been tested locally. Public cloud hosting is not yet verified.

## Six interactive laboratories

| Laboratory | What you can explore |
| --- | --- |
| **IPC Simulator** | Real Pipe, Message Queue and Shared Memory communication; animated message routes, worker PIDs, CPU utilization, memory, latency and throughput. |
| **Benchmark Lab** | Compare IPC transports with measured throughput, latency, CPU usage and RSS; inspect progress and export results. |
| **Deadlock Lab** | Observe instrumented circular waits, wait-for graphs, detected cycles and controlled recovery using real locks. |
| **Banker's Algorithm** | Edit allocation and maximum-demand matrices, calculate safe sequences and evaluate resource requests and releases. |
| **IPC Inspector** | Send custom payloads between isolated workers, inspect inboxes and buffers, and visualize confirmed delivery. |
| **Synchronization Lab** | Observe bounded producer-consumer buffers, semaphore and mutex coordination, race conditions and shared-counter behavior. |

Each lab has its own page, experiment controls and visual monitor. The landing page features animated particle geometry and process-signal effects, while experiment pages present live measurements, event timelines, graphs and exportable results.

## System architecture

```mermaid
flowchart TD
    Browser["React + TypeScript browser interface"]
    API["FastAPI / Uvicorn"]
    Sessions["Session ownership and workload admission"]
    Engine["Python experiment engines"]
    Workers["Multiprocessing workers"]
    IPC["Pipes / Queues / Shared memory / Locks"]
    Model["Banker's Algorithm resource model"]
    Telemetry["Confirmed events, measurements and results"]
    Browser -->|"HTTP API requests"| API
    API --> Sessions
    Sessions --> Engine
    Engine --> Workers
    Engine --> Model
    Workers <-->|"IPC and synchronization"| IPC
    Workers --> Telemetry
    Model --> Telemetry
    Telemetry --> API
    API -->|"Polled state and results"| Browser
```

- **Frontend:** React 19, TypeScript, Vite, Tailwind CSS and Lucide icons.
- **Backend:** Python 3.12, FastAPI, Uvicorn and Pydantic.
- **Operating systems primitives:** Python multiprocessing, pipes, queues, shared arrays, locks, semaphores and barriers.
- **Monitoring:** psutil and monotonic high-resolution timing.
- **Infrastructure:** multi-stage Docker build, Alpine Linux runtime, Docker Compose and a GitHub Actions test workflow.

The frontend and API are served together from the same container.

## Quick start

### 1. Run the web edition with Docker (recommended)

Prerequisites: Git and a running Docker Engine or Docker Desktop installation with Docker Compose.

```bash
git clone https://github.com/iamabhinav27/IPC-Nexus.git
cd IPC-Nexus
docker compose up -d --build
docker compose ps
```

Open **[http://localhost:8001](http://localhost:8001)** after the service becomes healthy.

The container builds the frontend automatically. No separate development server is needed.

Health check in Windows PowerShell:

```powershell
Invoke-RestMethod http://localhost:8001/api/health
```

The expected response includes `status: ok`, `release: 0.6.0` and `mode: isolated-sessions`.

Monitor and stop the service:

```bash
docker compose logs -f
# Press Ctrl+C to exit log viewing.
docker compose down
```

### 2. Run the web edition without Docker

Prerequisites: Python 3.12 and Node.js 22. From the repository root in PowerShell:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements-web.txt
cd web
npm ci
npm run build
cd ..
python -m uvicorn web_api:app --host 127.0.0.1 --port 8001
```

Open [http://localhost:8001](http://localhost:8001). Keep the Python server running while using the site. Do not open the HTML file directly or use a static-only preview server.

For frontend development and other launch options, see [WEB_README.md](WEB_README.md).

### 3. Low-resource local pilot

After stopping the standard Compose service, use the smaller resource profile:

```bash
docker compose down
docker compose -f compose.yaml -f compose.pilot.yaml up -d --build
docker stats --no-stream
```

The pilot remains available on localhost:8001. To stop it:

```bash
docker compose -f compose.yaml -f compose.pilot.yaml down
```

## Session isolation and capacity

| Setting | Standard Compose | Small pilot |
| --- | ---: | ---: |
| Maximum active experiments | 8 | 2 |
| Maximum retained sessions | 32 | 16 |
| Estimated task budget | 96 | 48 |
| CPU limit | 2 cores | 0.5 core |
| Memory limit | 1.5 GiB | 512 MiB |
| PID limit | 128 | 96 |

Each independent browser session owns its experiments and cancellation controls. Tabs sharing a session cookie share the same session. Admission limits prevent excessive worker creation, and a finished or stopped experiment releases its reservation.

The eight-experiment result was verified using lightweight, two-worker experiments. Larger or mixed workloads can reach the task budget sooner. Session isolation here means application-level ownership, not a separate OS security boundary per user.

The service runs with a non-root user, bounded request and experiment lifetimes, and a read-only container filesystem under Compose. Session state is in memory; a restart clears active sessions. One Uvicorn worker and one replica are required for consistent admission and session ownership.

## Real execution, not fabricated metrics

- Worker PIDs are assigned by the operating system where the Python backend runs (inside the container's PID namespace when containerized).
- CPU use, resident memory and process status are sampled using psutil.
- Actual message deliveries produce events and latency readings.
- Benchmark graphs display measured runs, not randomly generated values.
- Animation and optional replay explain observed events; they are not a stopwatch for packet movement.
- Some synchronization and deadlock operations are deliberately paced for learning.
- Banker's Algorithm operates on a mathematical resource-allocation model rather than changing OS resource allocations.

The browser displays the results; the backend performs the experiments.

## Project structure

```text
IPC-Nexus/
├── web/                         # React frontend
│   └── src/
│       ├── App.tsx                # Landing page and lab routes
│       ├── components/            # Lab visualizations
│       └── lib/api.ts             # Backend API client
├── web_api.py                    # FastAPI endpoints
├── web_sessions.py               # Browser session management
├── web_jobs.py                   # Background experiment control
├── ipc_capacity.py               # Workload admission budget
├── live_simulator.py             # Continuous IPC monitoring
├── ipc_engine.py                 # IPC transports
├── worker.py                     # Worker process entry point
├── benchmark_engine.py           # IPC performance measurements
├── deadlock_scenario.py          # Deadlock experiments
├── diagnostics.py                # Wait-for graph detection
├── bankers_algorithm.py          # Safety and resource requests
├── ipc_inspector.py              # Message inspection
├── synchronization_lab.py        # Synchronization experiments
├── tests/                        # Unit and integration tests
├── scripts/run_web_tests.py      # Non-Qt test runner
├── Dockerfile
├── compose.yaml
├── compose.pilot.yaml
└── compose.hosted.yaml
```

## Testing and validation

The [Phase 8 test report](PHASE8_TEST_REPORT.md) records **67 passing automated Python tests** in the Linux validation environment and an independent eight-session concurrency test.

Local validation also covered the six modules, admission rejection, slot recovery and isolated stopping of experiments. The final container's reported Docker Scout scan found no known vulnerabilities at the time of that scan; scans are point-in-time checks, not a security certification. The final Alpine runtime and hosted environments should be retested after changes.

To run the non-Qt test suite in a local development environment:

```bash
python -m pip install -r requirements-web.txt httpx
python scripts/run_web_tests.py
```

The included [GitHub Actions workflow](.github/workflows/web-ci.yml) is configured for Windows and Linux backend tests, frontend builds and a Docker smoke test. Check the repository's Actions tab for actual CI results.

## Documentation

| Document | Purpose |
| --- | --- |
| [Web edition guide](WEB_README.md) | Development setup and detailed lab behavior |
| [Production guide](PRODUCTION_README.md) | Session isolation and container operation |
| [Cloud deployment notes](CLOUD_DEPLOYMENT.md) | Authorized hosted pilot requirements and outstanding checks |
| [Phase 8 test report](PHASE8_TEST_REPORT.md) | Validation results and limitations |
| [Synchronization guide](docs/synchronization-lab.md) | Operating systems synchronization concepts |
| [Changelog](CHANGELOG.md) | Historical development notes |
| [Source manifest](SOURCE_MANIFEST.json) | Original source provenance |

Public hosting requires an authorized Linux environment with multiprocessing support, HTTPS, access controls and resource limits. This repository does not currently provide a verified live public demo URL.

## Original desktop edition and attribution

This web edition builds on [AyanChangdar/IPC_visulaizer](https://github.com/AyanChangdar/IPC_visulaizer), the original IPC Nexus desktop project, and the documented feature-branch contributions by [iamabhinav27](https://github.com/iamabhinav27).

The original Python/PySide6/QML desktop application remains included in `main.py`, `gui.qml` and `build.bat`. The web edition extends the project with browser-based lab interfaces, API integration, session management and containerized execution. The source manifest preserves provenance of the imported files.

<details>
<summary>Original desktop application preview</summary>

![Original QML dashboard](docs/screenshots/dashboard.png)

*Historical desktop screenshot, not the current React web interface.* See the [original project documentation](https://github.com/AyanChangdar/IPC_visulaizer) for the desktop architecture and demonstrations.

</details>

---

IPC Nexus — learn operating systems by observing them in action.
