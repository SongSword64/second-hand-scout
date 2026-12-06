import unittest
from factory_mission import eligible, transition

class MissionTests(unittest.TestCase):
    def setUp(self):
        self.m={"remaining_attempts":4,"lease_seconds":10,"tasks":[
            {"id":"a","state":"ready","scope":["src"],"required_levels":["packaged"],"candidate_revision":"abc"},
            {"id":"b","state":"ready","scope":["src/file"]},
            {"id":"c","state":"ready","scope":["docs"]},
            {"id":"d","state":"ready","scope":["other"],"approval_required":True}]}
    def test_conflict_and_independence(self):
        transition(self.m,"claim","a","executor",1)
        self.assertEqual([t["id"] for t in eligible(self.m)],["c"])
        transition(self.m,"submit","a","executor",2,[{"level":"packaged","revision":"abc","reference":"run","result":"pass"}])
        with self.assertRaises(ValueError): transition(self.m,"accept","a","executor",3)
        transition(self.m,"accept","a","reviewer",3)
        self.assertIn("b",[t["id"] for t in eligible(self.m)])
    def test_stale(self):
        transition(self.m,"claim","a","executor",1)
        transition(self.m,"stale","a","reviewer",12)
        self.assertNotIn("b",[t["id"] for t in eligible(self.m)])
        transition(self.m,"requeue","a","reviewer",13)
        self.assertIn("a",[t["id"] for t in eligible(self.m)])
    def test_wrong_revision(self):
        transition(self.m,"claim","a","executor",1)
        transition(self.m,"submit","a","executor",2,[{"level":"packaged","revision":"old","reference":"run","result":"pass"}])
        with self.assertRaises(ValueError): transition(self.m,"accept","a","reviewer",3)
if __name__=="__main__": unittest.main()
