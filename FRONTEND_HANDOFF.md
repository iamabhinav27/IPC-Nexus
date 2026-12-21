# IPC Nexus — frontend handoff

This is a combined **development preview**, prepared 20 December 2026 for the frontend developer. It combines upstream main (including the merged process-validation and stability fixes) with four submitted feature branches. It is not a release or a claim that these PRs have been merged.

## 1. Start here (Windows / PowerShell)

Extract the ZIP, open the `IPC-Nexus` folder in VS Code, and open a PowerShell terminal in that folder. Python 3.12 is recommended.

```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python main.py
```

The existing QML dashboard will open. The new labs are backend modules with CLI entry points; they do not yet have QML screens. If pip reports a download hash mismatch, retry with a clean download on a reliable connection; do not disable integrity checks.

Read `README.md` for the original app and screenshots in `docs/screenshots/`. The manifest lists the source of each assembled code file.

## 2. Repository workflow

Upstream: https://github.com/AyanChangdar/IPC_visulaizer

| PR | Feature | Status at handoff |
|---|---|---|
| #4 | Process ID validation | Merged |
| #6 | IPC stability, backpressure, resource management | Merged |
| #8 | Performance benchmarking | Open |
| #10 | Multi-cycle deadlock detection and cooperative recovery | Open |
| #12 | Banker's algorithm | Open |
| #14 | IPC inspector and synchronization lab | Open |

Use this local archive to design and test the UI now. For the final PR, coordinate with the maintainer, wait for the required backend PRs to merge, and create a new frontend branch from updated upstream main. Reapply your UI/controller changes and test again. Do not overwrite upstream with this snapshot or submit duplicate backend code. The ZIP deliberately contains no Git metadata, virtual environment, credentials, or generated reports.

Example after dependencies merge, in an existing fork clone with the correct remotes:
```powershell
git switch main
git fetch upstream
git merge --ff-only upstream/main
git switch -c feature/frontend-redesign
```

Coordinate which developer owns the frontend PR. Keep simulation and algorithms independent of visual styling.

## 3. Proposed interface

| Page | Controls and displays |
|---|---|
| Overview | App navigation, module summaries, quick launch into each lab |
| IPC Simulator | Transport, process count, start/pause/resume/stop, speed, animated routes, CPU and RSS, throughput, latency, event timeline |
| Benchmark Lab | Workload configuration, run/repeat, result table, throughput and latency comparison charts, CPU and RSS, CSV/JSON export |
| Deadlock Lab | Configurable cycles, wait-for graph, involved workers, lock ownership, recovery result and event replay |
| Banker's Algorithm | Editable available/allocation/maximum matrices, computed need, safety check, safe sequence steps, resource request/release |
| IPC Inspector | Transport, source/destination, message text, send/receive, inbox pending counts, shared-memory ring slots |
| Synchronization Lab | Producer-consumer occupancy visualization; race-condition comparison with and without synchronization |
| Settings | Light/dark theme, keyboard shortcuts, animation preferences |

Use the current dark cyan dashboard as a starting point, but make the navigation and panels consistent. Support common desktop sizes and scroll where needed. Use clear units, accessible contrast, focus states, and meaningful empty/error states. Persist theme using QML Settings or QSettings. Space should start/pause/resume (when not editing input); arrow keys should adjust speed without interfering with text input or table navigation. Provide visible buttons as alternatives.

Pause/resume and speed controls **still require implementation**. Existing `start` is not resume; calling it during a running session can stop/restart the simulation. Implement cooperative control via shared process synchronization or commands, not OS-level process suspension. A pause should define whether receivers drain pending messages, avoid deadlocks, and allow immediate Stop. Separate message-generation speed from visualization playback speed; suggested range 0.25x–4x. Do not change benchmark workloads based on these simulator controls.

## 4. Existing Qt controller (`main.py`, `gui.qml`)

Keep the `backend` QML context property and existing controller contract.

- `backend.start(num_procs, ipc_index)`: 0 Pipe, 1 Queue, 2 Shared Memory.
- `backend.stop()`, `backend.toggleDeadlock()`, `backend.exportLog()`.
- `backend.running`, `status`, `timeline`, `alert`, `throughput`, `latency`, `deadlockActive`, `channelType`, `frozenProcesses`, `processMetrics`.
- `dataFlow(src, dst)` signal represents confirmed delivery; use it for route animations.
- Process metrics records: `index`, `pid`, `cpu`, `memory` (RSS MiB), `status`, `alive`.
- Existing throughput/latency properties are formatted strings. Add numeric properties/signals for real chart data instead of parsing labels or inventing data.
- Timeline displays latest 2,000 lines and export includes the current-run full log.
- Original two-lock deadlock demo requires Shared Memory and at least four workers.

## 5. Backend integration contracts

### Performance benchmarking — `benchmark_engine.py`

```python
from benchmark_engine import BenchmarkConfig, run_benchmark, run_suite, export_results

config = BenchmarkConfig(workers=4, messages_per_worker=500,
                         payload_bytes=128, timeout=30.0)
rows = run_suite(config, repeats=3)
export_results(rows, "benchmarks/comparison")
```

Workload constraints: 2–20 workers, 1–10,000 messages per worker, 8–1,024 payload bytes, 1–20 repeats. Channel keys: `pipe`, `queue`, `shared`. `run_benchmark(mechanism, config)` returns a dataclass; `run_suite` returns rows with run numbers.

Result keys: mechanism, workers, messages_per_worker, payload_bytes, expected_messages, delivered_messages, elapsed_seconds, throughput_msg_s, delivery_rate_pct, latency_mean_ms, latency_median_ms, latency_p95_ms, latency_p99_ms, cpu_seconds, cpu_pct_of_one_core, sum_worker_sampled_peak_rss_mib, retry_count.

Display throughput in msg/s; latency in ms; CPU as percentage of one core (aggregate can exceed 100%); RSS as sum of sampled worker peaks in MiB, not total system memory. Show individual repeats and clearly labeled summary statistics. P95/P99 are per-run values, not pooled percentiles. Do not invent intermediate progress: `run_suite` is synchronous and has no progress callback; report completed runs if orchestrating individually. Keep concurrent workloads off during benchmark comparisons.

CLI:
```powershell
python benchmark_engine.py --procs 4 --messages 500 --payload 128 --repeats 3 --output benchmarks/comparison
```

### Deadlock detection and recovery — `diagnostics.py`, `deadlock_scenario.py`

```python
from dataclasses import asdict
from deadlock_scenario import run_scenario

result = asdict(run_scenario(cycle_sizes=(2, 3, 4), timeout=30))
```

Inputs: positive cycle sizes totaling at most 20 workers. Result: cycle_sizes, detected_components, victims, cancelled_workers, completed_workers, remaining_blocked, elapsed_seconds, history. Each history entry is an event with its relevant worker/resource fields. The scenario creates actual ring-lock workers; current recovery automatically cooperatively cancels one selected victim per cycle (highest ID). A replay of returned history is not a live stream. A manual recovery button would require a new live controller.

`Diagnostics` handles lock events (LockAcquired, LockRequested, LockReleased, LockCancelled), exposes a wait-for graph through `wait_for_graph()`, cyclic strongly connected components via `cycles`, and ownership/request/blocking information. A component is a set of mutually reachable nodes, not necessarily a chronological traversal. Worker removal cleans diagnostic state, not the actual held locks.

CLI:
```powershell
python deadlock_scenario.py --cycles 2,3,4
```

### Banker's algorithm — `bankers_algorithm.py`

```python
from bankers_algorithm import Banker
banker = Banker([3, 3, 2],
                [[0,1,0],[2,0,0],[3,0,2],[2,1,1],[0,0,2]],
                [[7,5,3],[3,2,2],[9,0,2],[2,2,2],[4,3,3]])
snapshot = banker.snapshot()
safety = banker.safety()
request = banker.request(1, [1,0,2])
current_state = banker.snapshot()
```

`snapshot()`: available, allocation, maximum, need, total. `safety()`: safe, sequence, blocked, final_work, steps. Each step includes process, work_before, need, released, work_after. `request(pid, values)`: granted, reason, safety. Reasons: granted, exceeds_remaining_need, insufficient_available, unsafe_state. Rejected requests leave the real model unchanged; distinguish the tentative unsafe-state analysis from the current snapshot. `release(pid, values)` returns a safety result (refresh state via snapshot). All values are integer resource counts; this is an educational resource-allocation model rather than actual OS resource allocation.

CLI:
```powershell
python bankers_algorithm.py
python bankers_algorithm.py --request-pid 1 --request 1,0,2
```

### IPC Inspector — `ipc_inspector.py`

```python
from ipc_inspector import InspectorSession
with InspectorSession(mechanism="shared", workers=4) as session:
    accepted = session.send(0, 2, "Hello")
    before = session.snapshot()
    message = session.receive(2)
    after = session.snapshot()
```

`send` returns True on accepted, False on backpressure. `receive` returns a message dict or None; wait_seconds defaults to 0.25 (range 0–0.5). Input payload is text up to 1,024 UTF-8 bytes. `snapshot` includes mechanism, accepted, delivered, retries, inboxes, history. Inbox fields include index, pid, pending_count, capacity, accepted_pending. Shared memory additionally has actual_count, head, tail, slots with message details. Queue pending counts represent the session ledger, not an OS queue-depth query. The session uses a logical queue capacity of 64; pipe capacity is 1; shared capacity is 64. Do not expose fake buffer contents. Own the session on one controller thread and close it on exit/transport switch/error.

CLI demo:
```powershell
python ipc_inspector.py --ipc shared
```

### Producer-consumer / race condition — `synchronization_lab.py`

```python
from synchronization_lab import run_producer_consumer, run_race_condition
buffer = run_producer_consumer(items=100, capacity=8)
race = run_race_condition(workers=4, iterations=100)
```

Buffer result: capacity, produced, consumed, peak_occupancy, final_occupancy, producer_waits, consumer_waits, history. Each event includes sequence, action, item, slot and occupancy. Visualize slots, occupancy and produce/consume events; distinguish returned-history replay from live updates. Race result: workers, iterations, expected, unsynchronized, synchronized, lost_updates. The unsynchronized run deliberately coordinates conflicting read/write steps for a reproducible teaching demonstration; it is not a performance comparison of locks.

CLI:
```powershell
python synchronization_lab.py buffer --items 100 --capacity 8
python synchronization_lab.py race --workers 4 --iterations 100
```

## 6. Integration architecture and safety

- Keep QML for presentation; add isolated Python QObject controllers with slots, properties and signals for the labs.
- Long-running operations spawn workers and may block. Execute in a QThread/QRunnable or separate QProcess rather than on the Qt main thread. Emit results, busy/finished/error signals and transfer dataclasses as dictionaries (use `dataclasses.asdict`). Never directly update QML from a background thread.
- Keep multiprocessing functions and classes importable and preserve Windows spawn guards (`if __name__ == "__main__"`, `mp.freeze_support()` where relevant).
- Disable conflicting actions while an experiment runs; never imply a cancel command works until cooperative cancellation is implemented. Ensure bounded stop timeouts and resource cleanup. Inspector session operations should be serialized.
- Prevent multiple concurrent CPU-heavy labs, especially during benchmarking; provide user feedback rather than silently timing out.
- Preserve existing backend behavior and avoid modifying benchmark/algorithm internals solely for styling.
- If a new screen needs live events rather than replay, design an explicit event/command interface and add tests first.

## 7. Acceptance checklist

- [ ] Current simulator works for all three transports and starts/stops repeatedly.
- [ ] Theme toggle persists; labels readable in both modes.
- [ ] Speed and pause/resume have real, tested semantics; shortcuts do not trigger during text entry.
- [ ] Benchmark run does not freeze GUI; shows actual reported metrics and exports valid CSV/JSON.
- [ ] Multi-cycle deadlock components, cancelled workers and recovery are correct.
- [ ] Banker's algorithm supports safe and unsafe requests, reset and release.
- [ ] Inspector routes custom messages correctly; full-buffer state and empty receive are accurate.
- [ ] Producer-consumer reaches empty final buffer; race screen reports expected/synchronized/lost updates.
- [ ] Stop/close/error releases worker processes and resources; no stale signals.
- [ ] All automated tests pass after backend branches merge; add controller/UI smoke tests and update screenshots and README.

The original GUI and standalone engines are included; the proposed new screens, theme, speed, pause/resume and UI bridges are intentionally left for frontend development.

## 8. Handoff verification

All Python files compiled successfully. The 42 tests across the eight non-Qt test modules passed in the packaging environment. Six additional tests in `tests/test_backend.py` are included but were not run successfully here because PySide6 is not installed. The combined GUI has not been launched in this environment; run the full 48-test suite and smoke-test the app on Windows before frontend development and again before submission.
