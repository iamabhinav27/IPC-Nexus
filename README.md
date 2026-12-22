<div align="center">

# IPC Nexus

**Understand how systems connect.**

An interactive operating systems laboratory that turns real inter-process communication, concurrency, deadlock detection, resource allocation and synchronization into observable experiments through an animated web interface.

![Release](https://img.shields.io/badge/Web%20Edition-v0.6.0-f04b23)
![React](https://img.shields.io/badge/React-19-61DAFB?logo=react&logoColor=white)
![TypeScript](https://img.shields.io/badge/TypeScript-5-3178C6?logo=typescript&logoColor=white)
![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-Backend-009688?logo=fastapi&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-Containerized-2496ED?logo=docker&logoColor=white)
![Railway](https://img.shields.io/badge/Railway-Web%20deployment-000000?logo=railway&logoColor=white)

**[Launch IPC Nexus](https://ipc-nexus-production.up.railway.app/)** · **[https://ipc-nexus-production.up.railway.app/](https://ipc-nexus-production.up.railway.app/)**

[Application preview](#application-preview) · [Features](#key-features) · [Architecture](#system-architecture) · [Experiments](#experiment-laboratories) · [Getting started](#getting-started) · [API](#api-reference) · [Validation](#evaluation-and-validation)

</div>

---

## Application preview

### Landing page — animated systems playground

![IPC Nexus animated black and orange landing page with particle sculpture and navigation](docs/screenshots/web/landing.webp)

*The landing page introduces the laboratory with an animated particle sculpture, binary background and direct access to experiments.*

### Simulator — experiment selection and controls

![Six experiment tabs, process count, IPC transport selector and simulation controls](docs/screenshots/web/simulator-options.webp)

*The central laboratory interface provides access to all six experiment modules and configurable simulation controls.*

### Running simulation — live IPC and process monitoring

![Live message queue simulation showing four communicating processes, OS PIDs, CPU utilization, RSS and IPC metrics](docs/screenshots/web/live-ipc.webp)

*Process-to-process routes follow confirmed deliveries from real workers. The monitor displays server-side operating-system measurements, message throughput and average latency.*

### Banker's Algorithm — resource allocation and safety

![Banker's Algorithm resource release graph and configurable available vector, allocation and maximum matrices](docs/screenshots/web/bankers-algorithm.webp)

*Editable resource matrices drive a computed safety check. The graph illustrates resource release as processes complete within the mathematical model.*

### Synchronization — producer-consumer

![Producer, bounded buffer and consumer, five occupied slots, production and consumption counts](docs/screenshots/web/producer-consumer.webp)

*Semaphore-protected operations populate and drain the bounded circular buffer. Slot contents, occupancy and the event timeline reflect recorded operations.*

### Recorded replay — race condition and mutual exclusion

<div align="center">

<img src="docs/screenshots/web/recorded-replay.webp" width="407" alt="Recorded replay controls and observed shared-counter results for synchronized and unsynchronized workers" />

</div>

*Recorded replay exposes a timeline, navigation controls and playback speed. The comparison shows observed counter totals, not fabricated individual writes. In the illustrated trial, 400 updates were expected, 100 were recorded without a lock and 400 with a mutex.*

### Interactive graph — buffer occupancy

![Orange line chart of recorded buffer occupancy after producer and consumer operations](docs/screenshots/web/buffer-occupancy.webp)

*Graphs connect recorded operations with their numerical effects. The occupancy chart shows a snapshot from a run, not a claim that occupancy always rises or that the run has finished.*

See [screenshot maintenance](docs/screenshots/web/README.md). The dedicated Deadlock and Benchmark labs are described below; the supplied gallery does not contain dedicated screenshots of those pages.

## Contents

- [Overview](#overview) · [Project at a glance](#project-at-a-glance) · [Key features](#key-features)
- [System architecture](#system-architecture) · [Technology stack](#technology-stack)
- [Experiment laboratories](#experiment-laboratories) · [Visualization and replay](#visualization-and-replay)
- [Session isolation and resource management](#session-isolation-and-resource-management)
- [Evaluation and validation](#evaluation-and-validation) · [Project structure](#project-structure)
- [Getting started](#getting-started) · [First-run verification](#first-run-verification)
- [API reference](#api-reference) · [Running tests](#running-tests) · [Deployment](#deployment)
- [Limitations](#limitations) · [Troubleshooting](#troubleshooting) · [Contributing and attribution](#contributing-and-attribution)

## Overview

Operating systems concepts are often introduced using static textbook diagrams. IPC Nexus provides an experimental environment in which learners can follow real IPC operations, observe how processes compete for resources and understand the effects of synchronization.

The system combines:

- **Systems programming:** real worker processes, destination-addressed communication and synchronization primitives.
- **Performance engineering:** reproducible workloads, delivery checks and measured latency, throughput and resource consumption.
- **Algorithm visualization:** wait-for graphs, deadlock recovery and Banker's Algorithm safety sequences.
- **Full-stack engineering:** an animated React interface connected to a Python FastAPI service.
- **Deployment engineering:** containerized execution, session-level ownership, workload admission and bounded experiment lifetimes.

Unlike a purely browser-based simulation, IPC Nexus executes IPC and synchronization experiments using operating-system-backed primitives on the server. Banker's Algorithm is a mathematical resource-allocation model; it does not allocate actual operating-system resources.

## Project at a glance

| Metric | Documented result |
|:--|:--|
| Interactive laboratories | 6 |
| IPC mechanisms | 3 — Pipe, Message Queue, Shared Memory |
| Continuous simulator worker range | 2–8 |
| Automated Python tests | 67 passed in the documented development test run |
| Independent concurrency validation | 8 lightweight sessions, 16 distinct worker PIDs |
| Large-workload desktop benchmark | 288,000/288,000 messages delivered |
| Multi-cycle deadlock demonstration | 3 independent cycles, 9 workers, 3 recovery victims |
| Recent upstream issues | 6 closed |
| Author's merged upstream PRs | 7, including earlier contribution |
| Release | Web Edition v0.6.0 |
| Hosted web edition | [Railway deployment](https://ipc-nexus-production.up.railway.app/) |

> Test and benchmark numbers refer to documented development runs, not a fresh production load test or a service-level guarantee. The deployment URL was supplied by the project developer.

## Key features

| Feature | Description |
|:--|:--|
| Process-addressed IPC | Select Pipe, Message Queue or Shared Memory to exchange messages between actual workers. |
| Animated process graphs | Render directions and routes corresponding to confirmed messages and recorded dependencies. |
| Live process monitoring | Display worker PIDs, OS status, liveness, CPU utilization and resident memory (RSS). |
| Configurable simulation | Select process count and IPC mechanism, start or stop execution and export event logs. |
| Benchmarking | Compare fixed-count workloads using throughput, delivery success, latency percentiles, CPU and memory. |
| Multi-cycle deadlock detection | Use wait-for graphs and strongly connected components to identify independent circular waits. |
| Cooperative deadlock recovery | Cancel selected workers through cooperative control and release held resources. |
| Banker's Algorithm | Calculate Need, safety sequence, safe/unsafe states and evaluate resource requests/releases. |
| IPC Inspector | Send custom payloads and inspect destination inboxes, queue accounting and shared-memory slots. |
| Producer-consumer | Visualize bounded circular-buffer operations protected by semaphores and a mutex. |
| Race-condition laboratory | Compare observed results without synchronization and with mutual exclusion. |
| Recorded replay | Inspect completed-experiment history using seek, step, play and speed controls. |
| Interactive charts | Explore measured benchmark comparisons and recorded buffer occupancy. |
| Export | Download experiment results as JSON, benchmarks as CSV and live simulator logs. |
| Animated responsive UI | Black, orange and white visual identity with independently accessible lab pages. |
| Workload management | Isolated browser-session ownership, admission limits, bounded jobs and cleanup. |
| Container deployment | Multi-stage Docker build serving the frontend and API together. |

## System architecture

### High-level architecture

```mermaid
flowchart TB
    U["User / Web Browser"]
    F["Frontend<br/>React 19 · TypeScript · Vite · Tailwind CSS<br/>Interactive labs · Graphs · Charts · Timeline · Replay"]
    A["API layer<br/>FastAPI + Uvicorn<br/>Railway / Docker · HTTP JSON · Static frontend"]
    C["Session &amp; experiment control<br/>Session ownership · Job lifecycle · Workload admission"]
    E["Process-based experiments<br/>IPC Simulator · Benchmark Engine<br/>Deadlock Detection &amp; Recovery · IPC Inspector<br/>Synchronization Lab: Producer–consumer / Race conditions"]
    B["Banker's Algorithm<br/>Model-based experiment"]
    W["Real process execution<br/>Python multiprocessing workers<br/>Pipes · Queues · Shared arrays · Locks · Semaphores · Barriers"]
    M["Resource model<br/>Safety checks · Allocation · Requests · Release"]
    T["Measured events &amp; telemetry<br/>PID · CPU · RSS · Throughput · Latency · Deliveries"]
    S["Computed safety steps<br/>Safe sequence · Resource state"]
    R["Results &amp; event history<br/>Structured API responses · Recorded experiment events"]
    V["Browser visualization<br/>Live graphs · Metrics · Comparison charts · Replay"]

    U --> F
    F -->|HTTP / JSON requests| A
    A --> C
    C --> E & B
    E --> W --> T
    B --> M --> S
    T & S --> R
    R -->|HTTP / JSON polling via API| V

    classDef accent fill:#26170f,stroke:#ff6239,color:#f5f4f1,stroke-width:2px
    classDef layer fill:#151515,stroke:#737373,color:#f5f4f1
    class U,A,B,R accent
    class F,C,E,W,M,T,S,V layer
```

1. **Presentation layer:** React/TypeScript renders the landing page, experiment controls, live graph, metrics and replay.
2. **API layer:** FastAPI validates requests, manages the experiment lifecycle and exposes status and result endpoints. Browser updates are retrieved through HTTP polling, not WebSockets.
3. **Session and admission layer:** Browser-session records own jobs and live simulator state; capacity checks reserve slots and estimated task units.
4. **Engine layer:** Python modules execute IPC, benchmarking, deadlock, inspection and synchronization workloads. The Banker module calculates resource-model decisions.
5. **OS execution and telemetry:** Real processes use pipes, queues, shared arrays, locks, barriers and semaphores. Confirmed events and measured results return through the API.

The React build and Python service run together inside a Docker container. The original desktop QML interface remains separate from the web runtime.


### Source-level architecture

```mermaid
%% Adapted from the supplied GitDiagram source; dependencies checked against repository main.
flowchart TD
  user(("Lab user"))
  subgraph web["Web interface"]
    entry["Browser entry<br/>[main.tsx]"]
    app["Experiment dashboard<br/>[App.tsx]"]
    view["Live simulation view<br/>[LiveSimulator.tsx]"]
    visual["Experiment visualization<br/>[ExperimentVisual.tsx]"]
    client["API client<br/>[api.ts]"]
  end
  subgraph request["Request and session management"]
    api["Web API<br/>[web_api.py]"]
    session["Session manager<br/>[web_sessions.py]"]
    jobs["Experiment jobs<br/>[web_jobs.py]"]
    live["Live simulator<br/>[live_simulator.py]"]
  end
  subgraph engines["Experiment engines"]
    bench["Benchmark engine<br/>[benchmark_engine.py]"]
    dead["Deadlock scenario<br/>[deadlock_scenario.py]"]
    sync["Synchronization lab<br/>[synchronization_lab.py]"]
    banker["Banker’s Algorithm<br/>[bankers_algorithm.py]"]
    inspector["IPC inspector<br/>[ipc_inspector.py]"]
  end
  subgraph shared["Shared runtime and observability"]
    capacity["IPC capacity<br/>[ipc_capacity.py]"]
    channel["IPC engine<br/>[ipc_engine.py]"]
    worker["IPC worker<br/>[worker.py]"]
    diagnostics["Diagnostics<br/>[diagnostics.py]"]
  end
  subgraph desktop["Separate desktop application / QML"]
    runner["Desktop runner<br/>[main.py]"]
    log["Event log<br/>[event_log.py]"]
  end
  user -->|"opens application"| entry
  entry -->|"mounts"| app
  app -->|"renders"| view
  app -->|"renders"| visual
  app -->|"sends requests"| client
  view -->|"polls live data"| client
  client -->|"HTTP / JSON"| api
  api -->|"resolves browser session"| session
  session -->|"owns / cancels jobs"| jobs
  session -->|"owns simulator"| live
  api -->|"starts / polls / stops"| jobs
  api -->|"starts / polls / stops"| live
  api -->|"direct benchmark"| bench
  api -->|"direct scenario"| dead
  api -->|"direct safety check"| banker
  api -->|"direct inspection"| inspector
  api -->|"direct synchronization"| sync
  api -->|"admission cost"| capacity
  jobs -->|"runs benchmark"| bench
  jobs -->|"runs scenario"| dead
  jobs -->|"runs synchronization"| sync
  jobs -->|"checks safety"| banker
  jobs -->|"runs inspection"| inspector
  jobs -->|"admission cost"| capacity
  bench -->|"uses transport"| channel
  inspector -->|"uses transport"| channel
  dead -->|"records lock events"| diagnostics
  live -->|"records waits"| diagnostics
  live -->|"uses transport"| channel
  live -->|"estimates workload"| capacity
  live -->|"starts processes"| worker
  runner -->|"tracks waits"| diagnostics
  runner -->|"writes events"| log
  runner -->|"uses transport"| channel
  runner -->|"starts processes"| worker
  worker -->|"uses LockWait"| diagnostics
  classDef webTone fill:#161616,stroke:#ff794f,stroke-width:1.5px,color:#f5f4f1
  class entry,app,view,visual,client webTone
  classDef requestTone fill:#161616,stroke:#f6b65e,stroke-width:1.5px,color:#f5f4f1
  class api,session,jobs,live requestTone
  classDef enginesTone fill:#161616,stroke:#8ec9ab,stroke-width:1.5px,color:#f5f4f1
  class bench,dead,sync,banker,inspector enginesTone
  classDef sharedTone fill:#161616,stroke:#91b8e8,stroke-width:1.5px,color:#f5f4f1
  class capacity,channel,worker,diagnostics sharedTone
  classDef desktopTone fill:#161616,stroke:#b8a1d9,stroke-width:1.5px,color:#f5f4f1
  class runner,log desktopTone
  class user webTone
```

The source-level view complements the high-level runtime flow. It is adapted from the GitDiagram dependency map and checked against the source modules on `main`. Each layer maps to actual implementation files:

| Layer | Source modules |
|:--|:--|
| Web interface | `web/src/main.tsx`, `App.tsx`, `components/LiveSimulator.tsx`, `components/ExperimentVisual.tsx`, `lib/api.ts` |
| Request and session control | `web_api.py`, `web_sessions.py`, `web_jobs.py`, `live_simulator.py` |
| Experiment engines | `benchmark_engine.py`, `deadlock_scenario.py`, `bankers_algorithm.py`, `ipc_inspector.py`, `synchronization_lab.py` |
| Shared runtime | `ipc_capacity.py`, `ipc_engine.py`, `worker.py`, `diagnostics.py` |
| Separate desktop runtime | `main.py`, `event_log.py` (PySide6/QML edition) |

The detailed dependency diagram identifies the individual module connections. The desktop entry point is not invoked by the web server.

## Technology stack

| Layer | Technologies |
|:--|:--|
| Frontend | React 19, TypeScript 5, Vite, Tailwind CSS v4, Lucide |
| Interface components | Reusable shadcn-style cards, custom visualization components and animated landing |
| Backend | Python 3.12, FastAPI, Uvicorn, Pydantic |
| IPC and concurrency | Python multiprocessing, pipes, queues, shared arrays, locks, semaphores, barriers |
| Monitoring | psutil, monotonic/high-resolution clocks |
| Algorithms | Wait-for graphs, Tarjan's strongly connected components, Banker's safety algorithm, bounded buffers |
| Deployment | Docker, Docker Compose, Railway |
| Testing | Python unittest, HTTPX, TypeScript build checks, GitHub Actions |
| Original desktop edition | PySide6, QML |

## Experiment laboratories

### 1. IPC Simulator

[Open simulator](https://ipc-nexus-production.up.railway.app/labs/simulator)

- Configure 2–8 processes and choose the communication mechanism.
- Start/stop real worker processes and observe confirmed routes.
- Monitor per-worker CPU, RSS, PID and liveness.
- Inspect throughput, average latency and delivery count.
- Export the event log. Shared-memory mode with at least four workers supports the original forced-deadlock demonstration.

| Transport | Implementation concept |
|:--|:--|
| Pipe | Destination-addressed bounded pipe inboxes, with backpressure. |
| Message Queue | Per-destination multiprocessing queues. |
| Shared Memory | Synchronized shared-array ring-buffer inboxes. |

Process IDs are validated to reject negative, non-integer and out-of-range logical identifiers.

### 2. Performance Benchmarking

[Open benchmark lab](https://ipc-nexus-production.up.railway.app/labs/benchmark)

Experiments compare identical configurable workloads across IPC transports. Repeated runs report delivery rate, throughput, mean/median/P95/P99 latency, CPU time or utilization and sampled peak RSS. Benchmarks expose per-run progress and line/bar comparisons, with CSV and JSON export.

```text
Throughput (msg/s) = confirmed deliveries / elapsed seconds
Delivery rate (%)  = 100 × confirmed deliveries / expected messages
Latency (ms)       = 1,000 × elapsed time between send and receipt
```

Aggregate CPU utilization can exceed 100% of one core. Summed worker sampled peak RSS is not total system memory. Benchmark chart points represent separate runs, not continuous monitoring.

### 3. Deadlock Detection and Recovery

[Open deadlock lab](https://ipc-nexus-production.up.railway.app/labs/deadlock)

The generalized diagnostic engine constructs a wait-for graph from reported lock ownership and pending requests. A strongly connected component with multiple nodes (or a self-loop) identifies a circular wait for the modeled exclusive locks. Tarjan's algorithm finds strongly connected components in O(V + E) time.

```mermaid
flowchart LR
    P0["P0 holds R0"] -->|"waits for R1"| P1["P1 holds R1"]
    P1 -->|"waits for R0"| P0
```

*Conceptual two-worker wait-for cycle; the live lab renders instrumented worker events.*

- Supports configurable, independent circular-wait groups.
- Highlights detected components and affected workers.
- Uses deterministic cooperative recovery in controlled scenarios.
- Reports cancelled and completed workers, and any remaining blocked workers.
- Records lock acquisition, request, release and recovery events for replay.

Recovery demonstrates cooperative cancellation; it is not a generic mechanism for arbitrarily recovering unrelated OS processes.

### 4. Banker's Algorithm

[Open Banker's Algorithm](https://ipc-nexus-production.up.railway.app/labs/banker)

The safety algorithm evaluates whether available resources can satisfy all processes in at least one safe completion sequence.

```text
Need = Maximum − Allocation
Work = Available
Find an unfinished process with Need[i] ≤ Work.
If found, Work = Work + Allocation[i] and mark it finished.
Repeat until all processes finish or no further process can finish.
```

The lab accepts JSON vectors and matrices, calculates Need, displays safety-check steps and evaluates resource requests and releases. Requests exceeding remaining need, available resources or safety constraints are rejected; unsafe tentative allocations are rolled back. The visualization represents computed model steps.

### 5. IPC Inspector

[Open IPC Inspector](https://ipc-nexus-production.up.railway.app/labs/inspector)

Send custom messages, inspect inbox contents and observe delivery. Compare buffer snapshots before and after receive operations.

- Select workers, source/destination, mechanism and payload.
- Inspect accepted messages, pending entries and shared-memory slots.
- Observe capacity and backpressure behavior.
- Export structured results.

For message queues, pending counts are tracked by the session's accounting ledger, not a portable OS queue-depth measurement. Inspector experiments use bounded sessions rather than a persistent inbox shared across browser runs.

### 6. Synchronization Laboratory

[Open synchronization lab](https://ipc-nexus-production.up.railway.app/labs/sync)

**Producer-consumer:** A bounded circular buffer coordinates producer and consumer processes. Semaphores represent available/occupied slots; a mutex protects buffer operations. The graph, slot contents, occupancy timeline and counters reflect recorded operations.

**Race condition:** Multiple workers update a shared counter in unsynchronized and mutex-protected trials. The experiment deliberately coordinates conflicting updates for an observable teaching example. It demonstrates lost updates, not a general benchmark of mutex speed.

## Visualization and replay

- Live animation illustrates confirmed receive and synchronization events, rather than measuring visual transit time.
- The continuous simulator polls state roughly every 300 ms; process telemetry is sampled about once per second.
- The bounded lab pages poll for incremental experiment updates, then expose recorded replay where supported.
- Recorded replay controls allow play, step, seek and playback-speed changes. They do not pause live operating-system workers.
- The application uses chart data and recorded results from actual experiments; the landing-page animation is illustrative.
- Some deadlock, resource-allocation and synchronization steps are deliberately paced for teaching. Benchmark workloads are not deliberately paced.

## Session isolation and resource management

| Setting | Standard local Compose | Small local pilot |
|:--|--:|--:|
| Maximum active experiments | 8 | 2 |
| Maximum retained sessions | 32 | 16 |
| Estimated task budget | 96 | 48 |
| CPU limit | 2 cores | 0.5 core |
| Memory limit | 1.5 GiB | 512 MiB |
| PID limit | 128 | 96 |

These are repository Compose profiles, not independently verified Railway plan limits.

- One active experiment per browser session; tabs sharing a session cookie share the session.
- Job ownership prevents one session from controlling another's work.
- Workload admission reserves global slots and estimated task units, releasing them on completion or stop.
- Bounded inputs, session lifetimes, cooperative cancellation and worker cleanup reduce resource leakage.
- The continuous simulator retains a bounded display timeline (2,000 recent entries) with log export.
- The container runs as a non-root user. Local Compose adds process, memory and CPU limits, read-only filesystem and restricted capabilities.
- Session state is in memory. Run a single Uvicorn worker and a single application replica unless session/admission storage is redesigned.

Application-level ownership is not a dedicated OS isolation boundary for each visitor. Deployment access controls and quotas must be configured for the host.

## Evaluation and validation

### Previously reported benchmark results

Example local desktop benchmark: 16 workers, 2,000 messages per worker, 1,024-byte ASCII payload, three repetitions per transport. The first repetition produced:

| Transport | Delivered | Throughput (msg/s) | Mean latency (ms) | P95 latency (ms) |
|:--|--:|--:|--:|--:|
| Pipe | 32,000/32,000 | 13,100.1 | 0.652 | 1.185 |
| Message Queue | 32,000/32,000 | 130,912.2 | 86.994 | 144.740 |
| Shared Memory | 32,000/32,000 | 116,970.9 | 3.197 | 7.230 |

Across all nine local runs, 288,000 messages were delivered with 100% delivery in that test. These numbers are machine-, workload- and implementation-dependent; they do not establish universal IPC rankings or hosted performance.

### Deadlock recovery example

| Metric | Documented example |
|:--|:--|
| Independent cycle sizes | 2, 3 and 4 |
| Detected components | [0,1], [2,3,4], [5,6,7,8] |
| Cooperatively cancelled workers | P1, P4, P8 |
| Completed workers | 6 |
| Remaining blocked workers | 0 |

### Automated validation

| Check | Previously reported result |
|:--|:--|
| Python regression and integration tests | 67/67 passed |
| Independent lightweight concurrency test | 8 sessions, 16 worker PIDs |
| Admission rejection, capacity recovery and isolated stop | Passed in documented test |
| Worker cleanup | All tracked PIDs exited in documented test |
| Desktop backend PRs | 6 recent merged PRs; 7 including earlier contribution |
| Frontend build/CI | Workflow configured; consult Actions for actual results |
| Public deployment and load testing | URL supplied; fresh end-to-end and hosted capacity checks recommended |

## Project structure

```text
IPC-Nexus/
├── web/
│   ├── package.json
│   └── src/
│       ├── App.tsx
│       ├── landing.html / landing.css / motion.js
│       ├── components/
│       │   ├── LiveSimulator.tsx
│       │   ├── ExperimentVisual.tsx
│       │   └── ui/
│       └── lib/api.ts
├── web_api.py
├── web_sessions.py
├── web_jobs.py
├── ipc_capacity.py
├── live_simulator.py
├── ipc_engine.py
├── worker.py
├── event_log.py
├── benchmark_engine.py
├── deadlock_scenario.py
├── diagnostics.py
├── bankers_algorithm.py
├── ipc_inspector.py
├── synchronization_lab.py
├── main.py / gui.qml              # Original desktop application
├── tests/
├── scripts/run_web_tests.py
├── docs/
│   ├── architecture/              # Architecture diagram and source
│   └── screenshots/web/           # Current web edition screenshots
├── requirements-web.txt
├── Dockerfile
├── compose.yaml
├── compose.pilot.yaml
├── compose.hosted.yaml
└── README.md
```

## Getting started

### Option A — Docker (recommended)

Prerequisites: Git and Docker with Compose.

```bash
git clone https://github.com/iamabhinav27/IPC-Nexus.git
cd IPC-Nexus
docker compose up -d --build
docker compose ps
```

Visit **[http://localhost:8001](http://localhost:8001)**. The multi-stage build compiles the React frontend and serves it through the Python backend.

```bash
docker compose logs -f
# Press Ctrl+C to stop following logs
docker compose down
```

### Option B — Windows / PowerShell without Docker

Prerequisites: Python 3.12 and Node.js 22.

```powershell
git clone https://github.com/iamabhinav27/IPC-Nexus.git
cd IPC-Nexus
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements-web.txt
cd web
npm ci
npm run build
cd ..
python -m uvicorn web_api:app --host 127.0.0.1 --port 8001
```

Visit [http://localhost:8001](http://localhost:8001). Keep the server running while using the application.

### Frontend development

Start the Python service on port 8001, then in a second terminal:

```bash
cd web
npm ci
npm run dev
```

Vite proxies API requests to the local Python service. See [WEB_README.md](WEB_README.md) for further setup options.

### Small local pilot

```bash
docker compose down
docker compose -f compose.yaml -f compose.pilot.yaml up -d --build
docker stats --no-stream
```

Stop with `docker compose -f compose.yaml -f compose.pilot.yaml down`.

## First-run verification

1. Check the local API health endpoint: `http://localhost:8001/api/health`.
2. Open the web application and confirm the Python backend connection indicator.
3. Run a short two- or four-worker IPC experiment and confirm live deliveries.
4. Stop it and verify the UI returns to idle.
5. Run a small benchmark and a deadlock scenario.
6. Check safe/unsafe resource requests, inspector delivery and both synchronization experiments.
7. Verify result downloads and recorded replay, where available.

PowerShell health check:

```powershell
Invoke-RestMethod http://localhost:8001/api/health
```

Expected fields include `status: ok`, `release: 0.6.0` and `mode: isolated-sessions`.

## API reference

The web client uses same-origin JSON requests under `/api`. Experiment state is scoped to the browser's session.

| Method | Endpoint | Purpose |
|:--|:--|:--|
| GET | `/api/health` | Service health and release |
| POST | `/api/live/start` | Start continuous IPC simulation |
| GET | `/api/live/status` | Poll live status and incremental events |
| POST | `/api/live/stop` | Stop continuous simulation |
| POST | `/api/simulator` | Run a bounded IPC message experiment |
| POST | `/api/inspector` | Send messages and inspect inboxes |
| POST | `/api/benchmark` | Run a benchmark suite |
| POST | `/api/benchmark/start` | Start a background benchmark |
| GET | `/api/benchmark/status/{job_id}` | Retrieve benchmark progress |
| POST | `/api/deadlock` | Run a controlled deadlock scenario |
| POST | `/api/banker` | Evaluate a resource-model operation |
| POST | `/api/buffer` | Run a producer-consumer experiment |
| POST | `/api/race` | Run counter synchronization trials |
| POST | `/api/jobs/{route}/start` | Start a bounded lab job |
| GET | `/api/jobs/{token}` | Poll owned job state |
| POST | `/api/jobs/{token}/stop` | Request cooperative job cancellation |

See [web_api.py](web_api.py) for validated request models, constraints and response structures.

## Running tests

```bash
python -m pip install -r requirements-web.txt httpx
python scripts/run_web_tests.py
```

Frontend production check:

```bash
cd web
npm ci
npm run build
```

The [GitHub Actions workflow](.github/workflows/web-ci.yml) is configured for backend tests, frontend build and Docker smoke validation. Original Qt-specific tests require the desktop dependencies from `requirements.txt`.

## Deployment

**Hosted web edition:** [IPC Nexus on Railway](https://ipc-nexus-production.up.railway.app/)

The Dockerfile builds frontend assets using Node.js 22 and runs the Python API in a non-root Python 3.12 Alpine container. It exposes port 8000 internally. The local Compose service maps host port 8001 to container port 8000.

Hosting architecture:

```text
Browser → HTTPS ingress → Single Docker service
                           ├─ React static build
                           └─ FastAPI / Uvicorn
                               └─ Python multiprocessing experiments
```

When hosting, configure capacity, access control, HTTPS and the ingress port for the selected environment. Validate actual plan limits and resource consumption; do not treat local Compose quotas as Railway configuration. Session/admission state requires a single service replica and one Uvicorn worker.

See [CLOUD_DEPLOYMENT.md](CLOUD_DEPLOYMENT.md) and [PRODUCTION_README.md](PRODUCTION_README.md) for deployment-specific requirements and historical validation notes.

## Limitations

- Measurements reflect the machine or container hosting the Python backend, not the visitor's local operating system.
- Network polling and visual animation are not direct measures of IPC delivery latency.
- Banker's Algorithm operates on modeled resources.
- Deadlock recovery is scoped to controlled, instrumented workloads.
- Live pause/resume of operating-system workers is not implemented; recorded replay is separate.
- In-memory sessions and jobs do not persist across server restarts.
- Prior automated and concurrency tests were local; hosted capacity and all deployment paths require separate verification.
- No claim of production-grade security certification or unlimited concurrent capacity is made.

## Troubleshooting

| Symptom | Suggested check |
|:--|:--|
| Backend unavailable | Verify Python/Uvicorn is running and use its served URL; do not open the HTML file directly. |
| Busy or capacity exceeded | Stop the active job, reduce worker count or wait for capacity to become available. |
| Missing frontend assets | Run `npm ci` and `npm run build` in `web/`. |
| Container fails health check | Inspect `docker compose logs` and confirm the API starts. |
| Slow hosted experiment | Check server CPU/memory limits and experiment workload. |
| Replay behaves differently from a live run | Replay follows recorded history; it does not control actual processes. |

## Contributing and attribution

IPC Nexus Web Edition builds on the original [AyanChangdar/IPC_visulaizer](https://github.com/AyanChangdar/IPC_visulaizer) desktop project, with documented contributions by [iamabhinav27](https://github.com/iamabhinav27). The web edition extends the original code with browser-based interfaces, HTTP API integration, session management and Docker deployment. The original desktop application remains included.

### Upstream contributions

| Contribution | Merged PR |
|:--|:--|
| IPC routing, process monitoring and original deadlock demo | [#1](https://github.com/AyanChangdar/IPC_visulaizer/pull/1) |
| Process ID validation | [#4](https://github.com/AyanChangdar/IPC_visulaizer/pull/4) |
| Stability, backpressure and resource management | [#6](https://github.com/AyanChangdar/IPC_visulaizer/pull/6) |
| Reproducible performance benchmarking | [#8](https://github.com/AyanChangdar/IPC_visulaizer/pull/8) |
| Multi-cycle deadlock detection and cooperative recovery | [#10](https://github.com/AyanChangdar/IPC_visulaizer/pull/10) |
| Banker's Algorithm | [#12](https://github.com/AyanChangdar/IPC_visulaizer/pull/12) |
| IPC inspector and synchronization laboratory | [#14](https://github.com/AyanChangdar/IPC_visulaizer/pull/14) |

To contribute, fork the relevant repository, create a focused branch, write tests, update documentation and submit a pull request referencing the relevant issue. Preserve existing engine behavior when changing UI components and keep experiment metrics grounded in actual results.

See [SOURCE_MANIFEST.json](SOURCE_MANIFEST.json) for provenance and [CHANGELOG.md](CHANGELOG.md) for historical development. A separate license file has not been verified here; check applicable repository licensing and obtain maintainer permission where necessary before redistribution.

## Additional documentation

| Document | Purpose |
|:--|:--|
| [Web edition guide](WEB_README.md) | Lab behavior and development setup |
| [Production guide](PRODUCTION_README.md) | Session ownership and container operation |
| [Cloud deployment notes](CLOUD_DEPLOYMENT.md) | Hosted pilot requirements |
| [Synchronization guide](docs/synchronization-lab.md) | Concurrency concepts and experiments |

---

<div align="center">

**IPC Nexus — Learn operating systems by observing them in action.**

[Explore the live application](https://ipc-nexus-production.up.railway.app/) · [Web source](https://github.com/iamabhinav27/IPC-Nexus) · [Original desktop project](https://github.com/AyanChangdar/IPC_visulaizer)

</div>
