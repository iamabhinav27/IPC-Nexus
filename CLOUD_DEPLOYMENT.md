# Phase 8 — IPC Nexus 0.6.0: hosted pilot candidate

## What is different
The existing React source, prebuilt frontend and core simulation algorithms remain
unchanged. The web adapter and controllers implement a workload-aware reservation,
explicit hosted authentication, and bounded API thread pool. This is an invite-only
pilot, not an unrestricted public service. No public server or paid service was
created. Keep your working Phase 7 folder as a backup.

## Local validation (Windows)
Extract the new archive into a new directory. Open the inner IPC-Nexus folder.
Stop the *previous project's* Compose service first (from its original directory).
Then from this new project directory run:

    docker compose up -d --build
    docker compose ps
    Invoke-RestMethod http://127.0.0.1:8001/api/health

Expected release is 0.6.0; protocol version is still 0.4.0 for UI compatibility.
Open http://127.0.0.1:8001. No password is required on localhost. Two admission
checks apply: a maximum of eight experiments in the base Compose file and a
96-unit estimated task budget. Lightweight combinations can use eight slots.
Heavy combinations may intentionally be rejected earlier. The server estimates
task pressure rather than measuring it; the Docker PID/memory ceilings and
observed workload measurements remain essential.

### Small-host rehearsal, locally (not a cloud deployment)
After stopping the base profile with docker compose down, run:

    docker compose -f compose.yaml -f compose.pilot.yaml up -d --build
    docker compose -f compose.yaml -f compose.pilot.yaml ps
    docker stats --no-stream

Open http://127.0.0.1:8001. Test all six labs one at a time with two workers where
applicable, then two lightweight concurrent experiments, rejection of excess load,
stop/recovery, and repeat actual measurements during load. The small profile has
0.5 CPU, 512 MiB RAM, 96 PIDs, two slots, a 48-unit estimate budget and eight API
threads. It is a local rehearsal, not a promise that a free provider will supply
these resources or permit multiprocessing. Some heavier inputs are intentionally
rejected. To return to normal local use, stop the pilot with:

    docker compose -f compose.yaml -f compose.pilot.yaml down

## Managed Linux deployment handoff
Only deploy to a permitted hosting environment that supports actual Python
multiprocessing, semaphores and shared memory. Configure one container replica
and one Uvicorn worker. The application listens on container port 8000.
The host administrator must provide an HTTPS hostname and TLS gateway, with the
backend reachable only through the gateway. A university-managed sandbox is an
option if the institution authorizes ownership and access. The hosted Compose
override is intended for a managed server where Compose is supported; a PaaS
may need matching environment and resource settings applied in its own control
panel instead. Do not assume the Compose limits are enforced by the PaaS.

Required server-side secrets/config:
- IPC_PUBLIC_ORIGIN: exact https:// hostname (no path).
- IPC_DEMO_PASSWORD: random secret at least 24 bytes; no default. Use a
  cryptographically random value generated through the host's secret manager.
- IPC_MAX_ACTIVE: start with 2 rather than the local maximum 8.
- IPC_MAX_SESSIONS: start with 16.
- IPC_TASK_BUDGET: start with 48, then adjust based on measured resource pressure.
- IPC_API_THREADS: 8 for the pilot.

Use secret storage, not the repository or image. A server administrator can
apply the hosted override with "docker compose -f compose.yaml -f compose.hosted.yaml
up -d --build" after arranging the gateway and secret configuration. That override
retains the base 1.5 GiB and 2 CPU container limits; use a provider-specific resource
configuration if different. Loopback port mapping stays 127.0.0.1:8001:8000.
The gateway must forward the original configured Host and the Authorization header,
enforce HTTPS, never log Authorization headers, and enforce request/connection
rate limits, body size and timeouts. The live health check is intentionally
unauthenticated and stateless. Confirm unauthenticated access to the page and API
is rejected through the actual gateway, and that the browser prompts for credentials.
The HTTP Basic username is ipc; the password is the configured secret. The user
interface itself is unchanged after authentication. A shared invite code is not
an individual user account, does not create OS-level user isolation, and cannot
revoke users individually; rotate it if needed. It is safe only behind HTTPS.
Do not place credentials in URL query strings. Never expose the backend directly.

Public mode denies legacy synchronous lab routes except the two-worker landing
demo. It disables API docs and retains secure session cookies, origin checks,
bounded logs and lifetimes. Unexpected gateway/configuration issues may prevent
access. On plain HTTP, use local mode only.

## Publication gates — still outstanding
- Actual cloud host selection and account eligibility; do not choose a paid plan
  or upload source unless authorized. Keep the zero-cost objective.
- Dependency and base-image vulnerability scan and pinned reviewed versions.
- Test the host's ability to enforce memory, CPU and PID limits, confirm shared
  memory and real-worker cleanup. The reservation model counts estimated task
  units (including queue feeder pressure) but is not an OS quota.
- Test mixed max-sized jobs; assess peak memory/CPU, 409/429 rates, slow clients,
  and cleanup under resource exhaustion. Lower capacity if insufficient.
- Confirm TLS and proxy authorization forwarding, admission controls, and
  reasonable edge-level abuse protections. The app has no individual accounts.
- Full cloud testing: all six labs, concurrent sessions, cancellation, restart,
  idle wake-up and health. No availability guarantee on free tiers.
- Cursor-based job polling and improved hosted connection help remain optional
  follow-up improvements. The current UI is deliberately byte-identical.

## Stop/rollback
Use the same Compose file arguments used to launch the service, with "down".
For rollback, stop the new project and launch the previous Phase 7 project again.
No persistent database or migration is needed. Active experiments and session
state are ephemeral across container restart.
