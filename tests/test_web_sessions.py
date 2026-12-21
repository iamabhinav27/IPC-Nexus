"""Multi-client isolation, admission and HTTP boundary tests."""
import time
import unittest
import psutil
from fastapi.testclient import TestClient
from web_api import app
from web_sessions import registry, SessionRegistry, COOKIE

class SessionTests(unittest.TestCase):
    def test_two_clients_live_capacity_and_ownership(self):
        with TestClient(app) as a:
            b = TestClient(app)
            c = TestClient(app)
            self.assertEqual(a.get("/api/live/status").status_code,200)
            self.assertEqual(b.get("/api/live/status").status_code,200)
            self.assertNotEqual(a.cookies.get(COOKIE),b.cookies.get(COOKIE))
            first=a.post("/api/live/start",json={"workers":2,"mechanism":"pipe"})
            second=b.post("/api/live/start",json={"workers":2,"mechanism":"queue"})
            self.assertEqual(first.status_code,200,first.text)
            self.assertEqual(second.status_code,200,second.text)
            pids_a={p["pid"] for p in first.json()["records"]}
            pids_b={p["pid"] for p in second.json()["records"]}
            self.assertFalse(pids_a & pids_b)
            self.assertEqual(c.post("/api/live/start",json={}).status_code,409)
            self.assertFalse(c.get("/api/live/status").json()["running"])
            self.assertFalse(c.post("/api/live/stop").json()["running"])
            self.assertTrue(a.get("/api/live/status").json()["running"])
            self.assertFalse(a.post("/api/live/stop").json()["running"])
            self.assertTrue(b.get("/api/live/status").json()["running"])
            self.assertFalse(any(psutil.pid_exists(p) for p in pids_a))
            self.assertFalse(b.post("/api/live/stop").json()["running"])
            self.assertFalse(any(psutil.pid_exists(p) for p in pids_b))
    def test_private_job_and_stop(self):
        with TestClient(app) as a:
            b=TestClient(app)
            job=a.post("/api/jobs/buffer/start",json={"items":40,"capacity":4})
            self.assertEqual(job.status_code,200,job.text)
            token=job.json()["id"]
            self.assertEqual(b.get("/api/jobs/"+token).status_code,404)
            self.assertEqual(b.post("/api/jobs/"+token+"/stop",json={}).status_code,404)
            self.assertEqual(a.get("/api/jobs/"+token).json()["status"],"running")
            self.assertEqual(a.post("/api/jobs/"+token+"/stop",json={}).status_code,200)
            deadline=time.monotonic()+10
            while time.monotonic()<deadline:
                if a.get("/api/jobs/"+token).json()["status"]!="running": break
                time.sleep(.1)
            self.assertEqual(a.get("/api/jobs/"+token).json()["status"],"stopped")
    def test_boundary(self):
        with TestClient(app) as client:
            self.assertEqual(client.post("/api/live/start",json={},headers={"Origin":"https://not-the-origin.example"}).status_code,403)
            self.assertEqual(client.post("/api/live/start",content="x"*33000,headers={"Content-Type":"application/json"}).status_code,413)
            self.assertEqual(client.post("/api/live/start",content="{}",headers={"Content-Type":"text/plain"}).status_code,415)
            response=client.get("/api/live/status")
            self.assertIn("HttpOnly",response.headers["set-cookie"])
            self.assertEqual(client.post("/api/banker",json={"available":[1],"allocation":[[0]*9],"maximum":[[1]*9]}).status_code,422)
            self.assertEqual(client.post("/api/banker",json={"available":[1000001],"allocation":[[0]],"maximum":[[0]]}).status_code,422)
            response=client.get("/api/live/status")
            self.assertIn("no-store",response.headers["cache-control"])
    def test_registry_ceiling_and_expiry(self):
        pool=SessionRegistry()
        pool.limit=2
        t,a,_=pool.get(None);pool.release(a)
        _,b,_=pool.get(None);pool.release(b)
        with self.assertRaises(Exception) as exc: pool.get(None)
        self.assertEqual(exc.exception.status_code,429)
        a.last_seen=time.monotonic()-pool.idle_ttl-1
        pool.sweep()
        self.assertNotIn(t,pool.sessions)
        _,entry,_=pool.get(None);pool.release(entry)
        pool.shutdown()
    def test_expired_job_lease(self):
        with TestClient(app) as a:
            token=a.post("/api/jobs/buffer/start",json={"items":40,"capacity":4}).json()["id"]
            entry=registry.sessions[a.cookies.get(COOKIE)]
            entry.jobs.last_poll=time.monotonic()-entry.jobs.idle_limit-1
            registry.sweep()
            deadline=time.monotonic()+10
            while time.monotonic()<deadline:
                status=a.get("/api/jobs/"+token).json()["status"]
                if status!="running":break
                time.sleep(.1)
            self.assertEqual(status,"stopped")
            self.assertFalse(entry.lock.locked())
    def test_simulator_hard_runtime(self):
        with TestClient(app) as a:
            a.get("/api/live/status")
            entry=registry.sessions[a.cookies.get(COOKIE)]
            entry.live.max_runtime=.5
            r=a.post("/api/live/start",json={"workers":2})
            self.assertEqual(r.status_code,200,r.text)
            pids=[p["pid"] for p in r.json()["records"]]
            deadline=time.monotonic()+5
            while time.monotonic()<deadline:
                state=a.get("/api/live/status").json()
                if not state["running"]:break
                time.sleep(.1)
            self.assertFalse(state["running"])
            self.assertIn("time limit",state["status"])
            self.assertFalse(any(psutil.pid_exists(p) for p in pids))
    def test_request_throttle(self):
        pool=SessionRegistry()
        token,entry,_=pool.get(None)
        pool.release(entry)
        entry.tokens=0
        entry.refill=time.monotonic()
        with self.assertRaises(Exception) as exc: pool.get(token)
        self.assertEqual(exc.exception.status_code,429)
        pool.shutdown()
