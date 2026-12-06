import unittest
from factory_proposals import rank,divergence,intervention
class ProposalTests(unittest.TestCase):
    def test_advisory_and_priority(self):
        m={"remaining_attempts":1,"tasks":[{"id":"low","state":"ready","scope":["a"],"risk":"low"},{"id":"high","state":"ready","scope":["b"],"risk":"high"},{"id":"blocked","state":"ready","scope":["c"],"risk":"critical","approval_required":True}]}
        p={"id":"new","issue":"#1","rationale":"offline slice","acceptance":"packaged test","risk":"critical","scope":["tests"]}
        out=rank(m,[p],0)
        self.assertEqual(out["eligible"],["high","low"])
        self.assertEqual(out["proposals"][0]["status"],"pending-admission")
        self.assertEqual(len(m["tasks"]),3)
        self.assertFalse(out["dispatch_enabled"])
        with self.assertRaises(ValueError): rank(m,[p,p],0)
    def test_observation(self):
        self.assertEqual(divergence("23","1","reasonable-alternative","offline test")["actual"],"1")
        self.assertEqual(intervention([{"category":"relay"}])["relay"]["unknown_duration"],1)
if __name__=="__main__": unittest.main()
