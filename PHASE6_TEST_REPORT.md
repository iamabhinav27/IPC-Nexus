# Phase 6 validation — release 0.5.0

- Linux: 63 non-Qt tests passed (56 existing, 7 new isolation/limits tests).
- Live HTTP smoke test using Uvicorn and separate cookie jars: two independent clients started real workers and stopped their own simulation without interfering with the other. Capacity enforcement rejected excess simultaneous experiments.
- Verified HTTPS-mode cookie attributes, disabled API documentation, allowed same-origin requests, rejected cross-origin requests and unapproved local hosts.
- Compared the frontend files (including built web/dist) and original simulation engines against the prior web release: identical bytes.
- Docker Compose and GitHub Actions YAML parsed successfully. Docker is not installed in the test environment: the container build, runtime resource restrictions, and CI workflow are not yet validated by execution.
- Windows: the previous release was manually confirmed by the user; this Phase 6 release has not been tested on Windows.
- Qt desktop tests were not run. No public deployment, external authentication, or internet-scale load test was performed.

See PRODUCTION_README.md for remaining deployment gates. Anonymous session isolation is not user authentication; tabs in one browser profile share a session.
