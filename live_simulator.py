"""Continuous local IPC simulation using the original multiprocessing worker."""
import multiprocessing as mp
import threading
import time
import os
from collections import deque
from queue import Empty
import psutil
from diagnostics import Diagnostics, LockWait
from ipc_engine import PipeChannel, QueueChannel, SharedMemoryChannel
from worker import process_worker
from ipc_capacity import estimate, BUSY, TOO_LARGE

CHANNELS = {"pipe": PipeChannel, "queue": QueueChannel, "shared": SharedMemoryChannel}


class LiveSimulator:
    def __init__(self, lab_lock):
        self.lock = threading.RLock()
        self.lab_lock = lab_lock
        self.ctx = mp.get_context("spawn")
        self.running = False
        self.session = 0
        self.workers = 4
        self.mechanism = "pipe"
        self.events = deque(maxlen=2000)
        self.seq = 0
        self.processes = []
        self.writers = []
        self.channel = self.queue = None
        self.diagnostics = Diagnostics()
        self.records = []
        self.handles = {}
        self.count = 0
        self.latency = 0.0
        self.started = self.elapsed = 0.0
        self.status = "Idle"
        self.armed = False
        self.alert = ""
        self.last_poll = 0.0
        self.max_runtime = int(os.environ.get("IPC_LIVE_MAX_SECONDS", "300"))
        self.idle_limit = int(os.environ.get("IPC_LIVE_IDLE_SECONDS", "120"))

    def _log(self, text, **extra):
        self.seq += 1
        self.events.append({"id": self.seq, "text": text, **extra})

    def start(self, workers, mechanism, deadlock=False):
        with self.lock:
            if self.running:
                raise RuntimeError("Stop the current simulation first.")
            if deadlock and (workers < 4 or mechanism != "shared"):
                raise ValueError("Deadlock demo requires Shared Memory and at least four workers.")
            units = estimate("live", workers, mechanism)
            if units > self.lab_lock.budget.capacity:
                raise RuntimeError(TOO_LARGE)
            if not self.lab_lock.acquire(blocking=False, units=units):
                raise RuntimeError(BUSY)
            self.session += 1
            self.events.clear()
            self.seq = self.count = 0
            self.latency = self.elapsed = 0.0
            self.workers, self.mechanism, self.armed = workers, mechanism, deadlock
            self.diagnostics = Diagnostics()
            self.alert = ""
            self.records = []
            self.handles = {}
            self.running = True
            self.started = self.last_poll = time.monotonic()
            try:
                self.channel = CHANNELS[mechanism](workers, self.ctx)
                self.queue = self.ctx.Queue()
                # Keep the shared synchronization objects alive in the parent.
                self.demo = ((self.ctx.Lock(), self.ctx.Lock()), self.ctx.Barrier(2)) if deadlock else None
                self._log(f"--- Starting {workers} workers using {self.channel.type_name()} ---")
                if deadlock:
                    self._log("Deadlock demo armed: P2 and P3 acquire separate locks.")
                for index in range(workers):
                    reader, writer = self.ctx.Pipe(duplex=False)
                    self.writers.append(writer)
                    try:
                        proc = self.ctx.Process(target=process_worker, args=(
                            index, workers, self.channel, reader, self.queue,
                            self.demo if index in (2, 3) else None), daemon=True)
                        proc.start()
                        self.processes.append(proc)
                    finally:
                        reader.close()
                self.status = "Running deadlock demo" if deadlock else self.channel.status()
                self._sample()
                threading.Thread(target=self._run, args=(self.session,), daemon=True).start()
            except Exception:
                self.stop()
                raise
            return self.snapshot()

    def _drain(self):
        if self.queue is None:
            return
        for _ in range(256):
            try:
                event = self.queue.get_nowait()
            except (Empty, EOFError, OSError, ValueError):
                break
            if isinstance(event, LockWait):
                self.diagnostics.record_wait(event)
                self._log(f"[P{event.index}] Waiting for Lock {event.requested} while holding Lock {event.held}.", kind="wait")
            elif isinstance(event, str):
                self._log(event)
            else:
                message, latency = event
                self.count += 1
                self.latency += latency
                self._log(f"[P{message.dst}] Received {message.data!r} from P{message.src}, latency={latency*1000:.2f} ms",
                          kind="delivery", src=message.src, dst=message.dst, latency_ms=latency*1000)
        if self.diagnostics.alert and self.diagnostics.alert != self.alert:
            self.alert = self.diagnostics.alert
            self._log(self.alert, kind="deadlock")

    def _sample(self):
        records = []
        for index, proc in enumerate(self.processes):
            record = {"index": index, "pid": proc.pid, "alive": proc.is_alive(),
                      "cpu": None, "memory": None, "status": None}
            if record["alive"]:
                try:
                    handle = self.handles.get(proc.pid)
                    if handle is None:
                        handle = self.handles[proc.pid] = psutil.Process(proc.pid)
                        handle.cpu_percent(None)
                    else:
                        record["cpu"] = handle.cpu_percent(None)
                    record["memory"] = handle.memory_info().rss / 1048576
                    record["status"] = handle.status()
                except (psutil.Error, OSError):
                    pass
            records.append(record)
        self.records = records

    def _run(self, session):
        next_sample = time.monotonic() + 1
        while True:
            time.sleep(0.07)
            with self.lock:
                if not self.running or self.session != session:
                    return
                try:
                    self._drain()
                    now = time.monotonic()
                    self.elapsed = now - self.started
                    if now >= next_sample:
                        self._sample()
                        next_sample = now + 1
                        failed = [p for p in self.processes if p.exitcode is not None]
                        if failed:
                            self.stop("Worker exited unexpectedly.")
                            return
                    if now - self.started > self.max_runtime:
                        self.stop("Simulation time limit reached.")
                        return
                    if now - self.last_poll > self.idle_limit:
                        self.stop("Stopped after monitor inactivity.")
                        return
                except Exception as exc:
                    self.stop(f"Simulation error: {exc}")
                    return

    def stop(self, reason="Simulation stopped."):
        with self.lock:
            if not self.running:
                return self.snapshot()
            try:
                for writer in self.writers:
                    try:
                        writer.send_bytes(b"stop")
                    except OSError:
                        pass
                    finally:
                        writer.close()
                deadline = time.monotonic() + 0.5
                while any(p.is_alive() for p in self.processes) and time.monotonic() < deadline:
                    self._drain()
                    time.sleep(0.02)
                self._drain()
                for proc in self.processes:
                    if proc.is_alive():
                        proc.terminate()
                for proc in self.processes:
                    proc.join(timeout=1)
                    if proc.is_alive():
                        proc.kill()
                        proc.join()
                    proc.close()
            finally:
                self.processes.clear()
                self.writers.clear()
                if self.queue is not None:
                    self.queue.close()
                    self.queue = None
                if self.channel is not None:
                    self.channel.close()
                    self.channel = None
                self.demo = None
                self.running = False
                self.records = []
                self.handles = {}
                self.armed = False
                self.diagnostics = Diagnostics()
                self.alert = ""
                self.elapsed = time.monotonic() - self.started
                self.status = reason
                self._log(f"--- {reason} ---")
                self.lab_lock.release()
            return self.snapshot()

    def snapshot(self, after=0, session=None):
        with self.lock:
            self.last_poll = time.monotonic()
            cursor = after if session == self.session else 0
            return {"session": self.session, "running": self.running, "workers": self.workers,
                    "mechanism": self.mechanism, "armed": self.armed, "status": self.status,
                    "alert": self.alert, "blocked": self.diagnostics.blocked,
                    "waits": [dict(index=e.index, held=e.held, requested=e.requested)
                              for e in self.diagnostics.waits.values()],
                    "records": self.records, "count": self.count, "elapsed": self.elapsed,
                    "throughput": self.count / self.elapsed if self.elapsed else 0,
                    "latency_ms": self.latency * 1000 / self.count if self.count else 0,
                    "last_id": self.seq, "events": [e for e in self.events if e["id"] > cursor]}
