"""HTTP integration tests against real engines. Run with python -m unittest discover -s tests -p test_web_api.py."""
import unittest
from fastapi.testclient import TestClient
from web_api import app

class WebApiTests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)
    def post(self, url, body):
        response = self.client.post("/api/" + url, json=body)
        self.assertEqual(response.status_code, 200, response.text)
        return response.json()
    def test_health(self):
        self.assertEqual(self.client.get("/api/health").json()["status"],"ok")
    def test_simulator_all_transports(self):
        for mechanism in ("pipe","queue","shared"):
            with self.subTest(mechanism=mechanism):
                data = self.post("simulator",{"mechanism":mechanism,"workers":2,"src":0,"dst":1,"data":"testing"})
                self.assertEqual(data["messages"][0]["data"],"testing")
    def test_inspector_buffer(self):
        data = self.post("inspector",{"mechanism":"shared","workers":2,"src":0,"dst":1,"data":"pending","receive":False,"count":2})
        self.assertEqual(data["before"]["inboxes"][1]["pending_count"],2)
        self.assertEqual(data["messages"],[])
    def test_benchmark(self):
        data = self.post("benchmark",{"workers":2,"messages":10,"payload":16,"repeats":1})
        self.assertEqual(len(data["rows"]),3)
        self.assertTrue(all(row["delivered_messages"]==20 for row in data["rows"]))
    def test_deadlock(self):
        data = self.post("deadlock",{"cycles":[2,3]})
        self.assertEqual(len(data["detected_components"]),2)
        self.assertEqual(data["remaining_blocked"],[])
    def test_banker(self):
        data=self.post("banker",{"available":[3,3,2],"allocation":[[0,1,0],[2,0,0],[3,0,2],[2,1,1],[0,0,2]],"maximum":[[7,5,3],[3,2,2],[9,0,2],[2,2,2],[4,3,3]],"operation":"request","pid":1,"values":[1,0,2]})
        self.assertTrue(data["operation_result"]["granted"])
        self.assertTrue(data["safety"]["safe"])
    def test_buffer(self):
        data=self.post("buffer",{"items":12,"capacity":3})
        self.assertEqual(len(data["consumed"]),12)
        self.assertEqual(data["final_occupancy"],0)
    def test_race(self):
        data=self.post("race",{"workers":4,"iterations":10})
        self.assertEqual(data["synchronized"],40)
        self.assertGreater(data["lost_updates"],0)
    def test_validation(self):
        response=self.client.post("/api/simulator",json={"workers":2,"src":0,"dst":9})
        self.assertEqual(response.status_code,422)

if __name__=="__main__":
    unittest.main()
