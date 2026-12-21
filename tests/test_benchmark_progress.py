import time
import unittest
from fastapi.testclient import TestClient
from web_api import app

class BenchmarkProgressTests(unittest.TestCase):
    def test_progress(self):
        with TestClient(app) as client:
            response=client.post("/api/benchmark/start",json={"workers":2,"messages":20,"payload":32,"repeats":2})
            self.assertEqual(response.status_code,200,response.text)
            job=response.json()["id"]
            deadline=time.monotonic()+40
            counts=[]
            while time.monotonic()<deadline:
                state=client.get("/api/benchmark/status/"+job).json()
                counts.append(len(state["rows"]))
                if state["status"]!="running": break
                time.sleep(.05)
            self.assertEqual(state["status"],"complete",state)
            self.assertEqual(state["total"],6)
            self.assertEqual(len(state["rows"]),6)
            self.assertEqual(counts,sorted(counts))
            self.assertTrue(all(r["delivered_messages"]==40 for r in state["rows"]))
            self.assertEqual({r["mechanism"] for r in state["rows"]},{"pipe","queue","shared"})
            self.assertEqual(client.get("/api/benchmark/status/unknown").status_code,404)
