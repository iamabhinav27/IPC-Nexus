"""Bounded interactive experiments, exposing actual engine events as they happen."""
from dataclasses import asdict
from copy import deepcopy
from threading import Event, Lock, Thread
import time
import os
from uuid import uuid4
from ipc_capacity import request_cost, BUSY, TOO_LARGE
from benchmark_engine import BenchmarkConfig, run_benchmark
from bankers_algorithm import Banker
from deadlock_scenario import run_scenario
from ipc_inspector import InspectorSession
from synchronization_lab import run_producer_consumer, run_race_condition


class Stopped(Exception):
    pass


class WebJobs:
    def __init__(self, lab_lock):
        self.lab_lock = lab_lock
        self.guard = Lock()
        self.job = None
        self.cancel = None
        self.thread = None
        self.started = self.last_poll = 0.0
        self.idle_limit = int(os.environ.get("IPC_JOB_IDLE_SECONDS", "120"))
        self.run_limit = int(os.environ.get("IPC_JOB_MAX_SECONDS", "360"))

    def start(self, route, request):
        units = request_cost(route, request)
        if units > self.lab_lock.budget.capacity:
            raise RuntimeError(TOO_LARGE)
        if not self.lab_lock.acquire(blocking=False, units=units):
            raise RuntimeError(BUSY)
        token = uuid4().hex
        cancellation = Event()
        job = {"id": token, "route": route, "status": "running", "events": [],
               "config": request.model_dump(), "state": {}, "result": None, "error": None}
        with self.guard:
            self.job, self.cancel = job, cancellation
            self.started = self.last_poll = time.monotonic()

        def check(delay=0):
            if time.monotonic() - self.started > self.run_limit or cancellation.wait(delay):
                raise Stopped()
        def publish(event=None, state=None, delay=0):
            check()
            with self.guard:
                if event is not None:
                    job["events"].append(event)
                if state is not None:
                    job["state"] = state
            check(delay)
        def work():
            result = None
            error = None
            status = "complete"
            try:
                result = self._execute(route, request, publish, check)
                check()
            except Stopped:
                status = "stopped"
            except Exception as exc:
                status = "error"
                error = str(exc) or type(exc).__name__
            finally:
                # A terminal status is visible only after the experiment slot
                # has been returned, so a following request can start promptly.
                with self.guard:
                    job.update(result=result if status == "complete" else None,
                               status=status, error=error)
                    self.lab_lock.release()
        try:
            self.thread = Thread(target=work, daemon=True)
            self.thread.start()
        except Exception:
            with self.guard:
                job.update(status="error", error="Unable to start experiment thread.")
                self.lab_lock.release()
            raise
        return {"id": token}

    def status(self, token=None):
        with self.guard:
            if self.job is None or (token is not None and self.job["id"] != token):
                return None
            self.last_poll = time.monotonic()
            return deepcopy(self.job)

    def stop(self, token=None):
        with self.guard:
            if self.job is None or (token is not None and self.job["id"] != token):
                return False
            if self.job["status"] == "running":
                self.cancel.set()
            return True

    def cancel_if_expired(self, now):
        with self.guard:
            if self.job and self.job["status"] == "running" and (
                now-self.last_poll > self.idle_limit or now-self.started > self.run_limit):
                self.cancel.set()

    def join(self, timeout=10):
        thread = self.thread
        if thread:
            thread.join(timeout)

    def _execute(self, route, r, publish, check):
        if route == "deadlock":
            if any(n < 2 for n in r.cycles) or sum(r.cycles) > 12:
                raise ValueError("Use cycle sizes of at least 2 and at most 12 workers total.")
            return asdict(run_scenario(tuple(r.cycles), timeout=35,
                observer=lambda e: publish(e, delay=.85 if e["event"]=="RecoveryRequested" else .22)))
        if route == "buffer":
            return asdict(run_producer_consumer(r.items, r.capacity, timeout=45,
                observer=lambda e: publish(e), pace=min(.22, 12/r.items)))
        if route == "race":
            return asdict(run_race_condition(r.workers, r.iterations, timeout=45,
                observer=lambda e: publish(e), pace=min(.10, 5/r.iterations)))
        if route == "banker":
            model = Banker(r.available, r.allocation, r.maximum)
            operation = None
            if r.operation == "request":
                operation = asdict(model.request(r.pid, r.values))
            elif r.operation == "release":
                operation = asdict(model.release(r.pid, r.values))
            snap = model.snapshot()
            publish(state={"snapshot": snap, "operation_result": operation}, delay=.3)
            safety = model.safety(observer=lambda e: publish(e, delay=.65))
            return {"snapshot": snap, "safety": asdict(safety), "operation_result": operation}
        if route == "inspector":
            if r.src == r.dst or max(r.src,r.dst)>=r.workers:
                raise ValueError("Choose two distinct worker indices within the worker count.")
            with InspectorSession(mechanism=r.mechanism, workers=r.workers) as session:
                snap = session.snapshot()
                publish(state={"inboxes":snap["inboxes"]}, delay=.3)
                accepted = []
                for _ in range(r.count):
                    check()
                    accepted.append(session.send(r.src,r.dst,r.data))
                    snap = session.snapshot()
                    publish(snap["history"][-1], {"inboxes":snap["inboxes"]}, .55)
                before = session.snapshot()
                messages = []
                if r.receive:
                    for _ in range(sum(accepted)):
                        check()
                        message = session.receive(r.dst,wait_seconds=.5)
                        if message is not None:
                            messages.append(message)
                            snap = session.snapshot()
                            publish(snap["history"][-1], {"inboxes":snap["inboxes"]}, .55)
                return {"accepted":sum(accepted),"messages":messages,"before":before,"after":session.snapshot()}
        if route == "benchmark":
            config = BenchmarkConfig(r.workers,r.messages,r.payload,25)
            rows = []
            for repeat in range(r.repeats):
                modes = ("pipe","queue","shared"); shift=repeat%3
                for mode in modes[shift:]+modes[:shift]:
                    current={"mechanism":mode,"run":repeat+1}
                    def state(counts):
                        return {"current":current,"counts":counts,"rows":list(rows),"total":r.repeats*3}
                    publish(state=state([0]*r.workers),delay=.35)
                    row={"run":repeat+1,**asdict(run_benchmark(mode,config,observer=lambda counts:publish(state=state(counts))))}
                    rows.append(row)
                    publish({"event":"benchmark_completed","mechanism":mode,"run":repeat+1},state([r.messages]*r.workers),delay=.85)
            return {"rows":rows}
        raise ValueError("Unknown experiment.")
