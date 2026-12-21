import time
import unittest
from fastapi.testclient import TestClient
from web_api import app

class JobTests(unittest.TestCase):
    def test_live_all_routes(self):
        cases={
            "benchmark":{"workers":2,"messages":20,"payload":32},
            "deadlock":{"cycles":[2]},
            "banker":{"available":[3,3,2],"allocation":[[0,1,0],[2,0,0],[3,0,2],[2,1,1],[0,0,2]],"maximum":[[7,5,3],[3,2,2],[9,0,2],[2,2,2],[4,3,3]]},
            "inspector":{"workers":2,"mechanism":"queue","count":3},
            "buffer":{"items":8,"capacity":3},
            "race":{"workers":2,"iterations":10}
        }
        with TestClient(app) as client:
            for route,body in cases.items():
                with self.subTest(route=route):
                    response=client.post("/api/jobs/"+route+"/start",json=body)
                    self.assertEqual(response.status_code,200,response.text)
                    token=response.json()["id"]
                    deadline=time.monotonic()+45
                    observed=False
                    while time.monotonic()<deadline:
                        job=client.get("/api/jobs/"+token).json()
                        if job["status"]!="running": break
                        observed=observed or bool(job["events"] or job["state"])
                        time.sleep(.07)
                    self.assertEqual(job["status"],"complete",job)
                    self.assertTrue(observed)
                    self.assertTrue(job["result"])
                    if route=="buffer":
                        self.assertEqual(len(job["events"]),16)
                        self.assertEqual(job["result"]["final_occupancy"],0)
                    if route=="race":
                        self.assertEqual(job["result"]["synchronized"],20)
                    if route=="deadlock":
                        self.assertTrue(any(e["event"]=="RecoveryRequested" for e in job["events"]))
                    if route=="benchmark":
                        self.assertEqual(len(job["result"]["rows"]),3)
                    time.sleep(.1)
    def test_stop_and_navigation(self):
        with TestClient(app) as client:
            token=client.post("/api/jobs/buffer/start",json={"items":100,"capacity":4}).json()["id"]
            time.sleep(.35)
            self.assertEqual(client.post("/api/jobs/"+token+"/stop").status_code,200)
            for _ in range(150):
                job=client.get("/api/jobs/"+token).json()
                if job["status"]!="running":break
                time.sleep(.05)
            self.assertEqual(job["status"],"stopped")
            self.assertEqual(client.get("/labs/deadlock").status_code,200)
            self.assertEqual(client.get("/labs/invalid").status_code,404)
