# IPC Nexus — Phase 8 cloud preparation validation

Date: 21 December 2026
Release: 0.6.0

## Results
- All 67 automated Python tests passed, including four new deployment tests.
- Independent mixed-transport concurrency test passed: eight isolated sessions, two workers each, 16 distinct kernel-assigned PIDs, confirmed message receptions and OS metrics, ninth experiment rejected, capacity recovered, independent stop, and all tracked worker PIDs exited.
- The 23 frontend source/build files are unchanged from the audited Phase 7 baseline.
- Public-origin mode fails startup without a sufficiently long shared pilot password. Tests cover access checks, host/origin restrictions, secure cookies, protected legacy routes and task-budget admission/release.

## Limitations and outstanding checks
- Tests ran in a Linux test environment, not under the Docker memory/CPU/PID limits. Docker was unavailable here. The 512 MiB pilot profile must be verified on the user's Docker installation before a hosted pilot.
- Weighted admission estimates are conservative planning units, not measured resource use or a hard OS quota. Eight concurrent experiments were verified with two workers each in the test environment, not eight maximum-sized experiments. The hosted pilot defaults to two experiments.
- No real cloud service or HTTPS reverse proxy has been deployed or tested. The shared pilot password is an invite gate, not individual-account authentication. An authorized TLS gateway and rate limits are required.
- Dependency vulnerability scan and validation of pinned production dependencies remain outstanding. Do not treat the test results as a security certification.
- FastAPI TestClient emitted a Starlette deprecation warning; it did not cause any test failures.
