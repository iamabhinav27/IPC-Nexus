import time
import unittest
import psutil
from fastapi.testclient import TestClient
from web_api import app

class LiveSimulatorTests(unittest.TestCase):
    def test_transports_and_cleanup(self):
        with TestClient(app) as client:
            for mechanism in ("pipe", "queue", "shared"):
                with self.subTest(mechanism=mechanism):
                    response=client.post("/api/live/start",json={"workers":4,"mechanism":mechanism})
                    self.assertEqual(response.status_code,200,response.text)
                    initial=response.json()
                    pids=[r["pid"] for r in initial["records"]]
                    self.assertEqual(len(set(pids)),4)
                    self.assertEqual(client.post("/api/live/start",json={}).status_code,409)
                    self.assertEqual(client.post("/api/simulator",json={}).status_code,409)
                    deadline=time.monotonic()+15
                    while time.monotonic()<deadline:
                        data=client.get("/api/live/status").json()
                        if data["count"]>0 and all(r["cpu"] is not None for r in data["records"]): break
                        time.sleep(.2)
                    self.assertGreater(data["count"],0)
                    self.assertGreater(data["throughput"],0)
                    self.assertTrue(all(r["memory"]>0 for r in data["records"]))
                    self.assertTrue(all(r["pid"] in pids for r in data["records"]))
                    self.assertTrue(any(e.get("kind")=="delivery" for e in data["events"]))
                    cursor=client.get("/api/live/status",params={"session":data["session"],"after":data["last_id"]}).json()
                    self.assertTrue(all(e["id"]>data["last_id"] for e in cursor["events"]))
                    self.assertFalse(client.post("/api/live/stop").json()["running"])
                    self.assertFalse(any(psutil.pid_exists(p) for p in pids))
    def test_deadlock_continues_other_workers(self):
        with TestClient(app) as client:
            self.assertEqual(client.post("/api/live/start",json={"mechanism":"pipe","deadlock":True}).status_code,422)
            self.assertEqual(client.post("/api/live/start",json={"workers":3,"mechanism":"shared","deadlock":True}).status_code,422)
            self.assertEqual(client.post("/api/live/start",json={"workers":5,"mechanism":"shared","deadlock":True}).status_code,200)
            deadline=time.monotonic()+18
            while time.monotonic()<deadline:
                data=client.get("/api/live/status").json()
                if data["blocked"]==[2,3] and data["count"]>0: break
                time.sleep(.2)
            self.assertEqual(data["blocked"],[2,3])
            self.assertIn("DEADLOCK",data["alert"])
            self.assertGreater(data["count"],0)
            self.assertTrue(all(e["src"] not in (2,3) and e["dst"] not in (2,3) for e in data["events"] if e.get("kind")=="delivery"))
            pids=[r["pid"] for r in data["records"]]
        self.assertFalse(any(psutil.pid_exists(p) for p in pids))

if __name__=="__main__":
    unittest.main()
