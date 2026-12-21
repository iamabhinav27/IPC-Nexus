import os
import subprocess
import sys
import textwrap
import threading
import unittest

from fastapi.testclient import TestClient
from ipc_capacity import estimate
from web_sessions import Admission, TaskBudget, registry
from web_api import app

class DeploymentTests(unittest.TestCase):
    def test_weighted_reservation_and_release(self):
        slots = threading.BoundedSemaphore(8)
        budget = TaskBudget(96)
        a, b = Admission(slots,budget), Admission(slots,budget)
        heavy = estimate("live",8,"queue")
        self.assertEqual(heavy,76)
        self.assertTrue(a.acquire(units=heavy))
        self.assertFalse(b.acquire(units=heavy))
        self.assertFalse(b.locked())
        self.assertEqual(budget.used,heavy)
        self.assertTrue(b.acquire(units=estimate("live",2,"pipe")))
        b.release()
        a.release()
        self.assertEqual(budget.used,0)
        self.assertTrue(b.acquire(units=heavy))
        b.release()

    def test_budget_rejection_and_live_cleanup(self):
        with TestClient(app) as a:
            b = TestClient(app)
            original = registry.budget.capacity
            registry.budget.capacity = 16
            try:
                self.assertEqual(a.post("/api/live/start",json={"workers":8,"mechanism":"queue"}).status_code,409)
                self.assertIn("Reduce",a.post("/api/live/start",json={"workers":8,"mechanism":"queue"}).json()["detail"])
                self.assertEqual(a.post("/api/live/start",json={"workers":2,"mechanism":"queue"}).status_code,200)
                self.assertEqual(b.post("/api/live/start",json={"workers":2,"mechanism":"queue"}).status_code,409)
                self.assertFalse(a.post("/api/live/stop",json={}).json()["running"])
                self.assertEqual(b.post("/api/live/start",json={"workers":2,"mechanism":"queue"}).status_code,200)
                b.post("/api/live/stop",json={})
                self.assertEqual(registry.budget.used,0)
            finally:
                registry.budget.capacity = original
                b.close()

    def test_public_requires_secret(self):
        env = dict(os.environ, IPC_PUBLIC_ORIGIN="https://demo.example.test", IPC_DEMO_PASSWORD="")
        r = subprocess.run([sys.executable,"-c","import web_api"],env=env,capture_output=True,text=True,timeout=30)
        self.assertNotEqual(r.returncode,0)
        self.assertIn("Public mode requires IPC_DEMO_PASSWORD",r.stderr)

    def test_public_authenticated_mode(self):
        # A randomly generated, temporary test secret; never a deployment credential.
        import secrets
        env = dict(os.environ, IPC_PUBLIC_ORIGIN="https://demo.example.test", IPC_DEMO_PASSWORD=secrets.token_urlsafe(32))
        code = textwrap.dedent("""
            import os
            from fastapi.testclient import TestClient
            from web_api import app
            from web_sessions import registry
            with TestClient(app,base_url="https://demo.example.test") as c:
                assert c.get("/api/health").status_code==200
                assert c.get("/").status_code==401
                assert "Basic" in c.get("/").headers["www-authenticate"]
                assert c.get("/api/live/status").status_code==401
                assert c.post("/api/jobs/banker/start",json={}).status_code==401
                assert len(registry.sessions)==0
                assert c.get("/",auth=("ipc","incorrect")).status_code==401
                auth=("ipc",os.environ["IPC_DEMO_PASSWORD"])
                c.auth=auth
                assert c.get("/",headers={"Host":"wrong.example.test"}).status_code==403
                r=c.get("/")
                assert r.status_code==200,r.text
                assert "Secure" in r.headers["set-cookie"] and "HttpOnly" in r.headers["set-cookie"]
                assert c.get("/docs").status_code==404
                assert c.get("/api/live/status").status_code==200
                assert c.post("/api/benchmark",json={}).status_code==404
                assert c.post("/api/live/start",json={},headers={"Origin":"https://wrong.example.test"}).status_code==403
                assert c.post("/api/simulator",json={"workers":3}).status_code==422
                r=c.post("/api/jobs/banker/start",json={"available":[1],"allocation":[[0]],"maximum":[[1]]},headers={"Origin":"https://demo.example.test"})
                assert r.status_code==200,r.text
                assert c.post("/api/jobs/"+r.json()["id"]+"/stop",json={}).status_code==200
        """)
        r=subprocess.run([sys.executable,"-c",code],env=env,capture_output=True,text=True,timeout=30)
        self.assertEqual(r.returncode,0,r.stdout+r.stderr)

if __name__=="__main__":
    unittest.main()
