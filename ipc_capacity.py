"""Conservative task reservation estimates; not a kernel resource measurement.

Leave headroom for Uvicorn, its thread pool, and multiprocessing helpers.
Queue workers may start one feeder thread per destination. Budget is an
additional admission bound, not a substitute for a container PID limit.
"""
def estimate(route, workers=2, mechanism="pipe", cycles=()):
    if route == "live":
        return 4 + workers * (workers + 1 if mechanism == "queue" else 2)
    if route == "benchmark":
        return 5 + workers * 4
    if route == "deadlock":
        return 5 + 2 * sum(cycles)
    if route == "race":
        return 5 + workers * 2
    if route == "buffer":
        return 9
    if route in ("simulator", "inspector"):
        return 5 + workers * 3
    return 2

def request_cost(route, r):
    return estimate(route, getattr(r, "workers", 2),
                    getattr(r, "mechanism", "pipe"), getattr(r, "cycles", ()))

BUSY = "Experiment capacity is busy. Stop your active experiment or retry after another finishes."

TOO_LARGE = "This experiment exceeds the host task budget. Reduce the worker or cycle count, or choose a lighter transport."
