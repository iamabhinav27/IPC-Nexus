# Web edition verification

- React/TypeScript production build: passed.
- Original non-Qt backend tests: 42/42 passed.
- New HTTP integration tests: 9/9 passed.
- Browser smoke checks: hero particle canvas changed between frames; actual landing IPC roundtrip delivered; benchmark measured result rendered; Deadlock, Banker, Inspector, Synchronization (buffer), IPC Simulator, and Synchronization (race) produced results in the browser. No page JavaScript errors observed.
- Desktop width 1280 and mobile width 390: zero horizontal page overflow observed.
- Production root returned HTTP 200 and API health reported ok.
- All files from the original handoff archive verified byte-for-byte unchanged.
- Native QML application was not launched; PySide6 is not installed in the test environment.
- Test environment: Linux; Windows setup instructions are provided, but Windows has not been directly tested.
- Public hosting, persistent cross-request inspector sessions, and continuous live Qt-controller parity have not been implemented.

## Live simulator update
- Continuous IPC controller tests: 2/2 passed (all three transports; unique real worker PIDs, measured CPU/RSS, confirmed delivery count and incremental event cursor; overlapping experiments rejected; worker cleanup on stop; shared memory deadlock with remaining workers delivering; cleanup on application shutdown).
- Existing web API integration tests re-run: 9/9 passed.
- Live dashboard browser test: Start, real receipts, four process records, Stop, shared-memory deadlock with five workers, P2/P3 waiting, continuing deliveries, 390px responsive dashboard, no JavaScript errors.
- Production React/TypeScript build passed. The existing original landing animations remain unchanged; simulator navigation now opens the live workspace.
- Limitations: no pause/resume; deadlock is armed before starting; the other labs retain their earlier bounded-result interfaces. Linux tested; Windows not directly tested.

## All-module visualization update
- Real-time benchmark progress API: 1/1 integration test passed (six runs, actual deliveries, monotonic row count).
- Previous HTTP API regression: 9/9 passed; live simulator regression: 2/2 passed.
- Chromium browser tests: benchmark chart, deadlock event graph, Banker's safety replay, inspector trace, producer-consumer and race comparison all rendered real engine results; replay seeking and 390px layout passed. Simulated failed health request disabled experiment submission; Retry connection restored it. No page errors observed.
- Local launcher: forced port 8001 conflict; successfully served both website and API on port 8002.
- Replay is recorded history, not a claim that paused replay pauses workers; race visual compares aggregate trial results only. Windows launcher not tested directly on Windows.

## Standalone live laboratory update (0.4.0)
- Production build passed.
- Web job tests: 2/2 passed, including each of benchmark, deadlock, Banker, inspector, buffer and race receiving live progress before completion, stop/cancellation, direct lab routes.
- Previous non-Qt test suite: all individual non-Qt test files passed: 9 banker, 3 benchmark, 1 benchmark progress, 4 deadlock, 9 diagnostics, 3 event log, 6 IPC engine, 4 inspector, 2 live simulator, 4 synchronization, 9 web API = 54 tests. New 2 web jobs tests separately passed (56 total). An initial ad-hoc stdin runner failed because multiprocessing spawn cannot import <stdin>; the correct module-based test invocation passed.
- Chromium: landing without appended workspace, Open simulator navigation, live IPC delivery, navigation stopping simulator, benchmark live ring, deadlock circular wait while RUNNING, direct reload, Banker, inspector, buffer and race live updates, 390px overflow check, no JS errors.
- Existing desktop GUI files unchanged. Four engine modules have backward-compatible optional web observation/pacing hooks; default calls retain existing behavior.
- Windows not directly tested. Very fast benchmark events may be batched and counter instrumentation has small overhead. Stop is cooperative. Optional recorded replay remains available.
