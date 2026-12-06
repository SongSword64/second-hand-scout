import copy
import unittest
from factory_shadow import propose,compare
from factory_mission import transition

class ShadowTests(unittest.TestCase):
    def test_shadow_and_stop(self):
        m={"version":2,"remaining_attempts":2,"deadline":100,"lease_seconds":5,"tasks":[
            {"id":"a","state":"ready","scope":["src"],"approval_required":True},
            {"id":"b","state":"ready","scope":["docs"]},
            {"id":"c","state":"ready","scope":["docs/sub"]},
            {"id":"d","state":"ready","scope":["tests"],"depends":["b"]}]}
        before=copy.deepcopy(m)
        p=propose(m,1)
        self.assertEqual(p["task"],"b")
        self.assertFalse(p["dispatch_enabled"])
        self.assertEqual(m,before)
        self.assertTrue(compare(p,"b",None)["agreement"])
        with self.assertRaises(ValueError): compare(p,"c",None)
        transition(m,"claim","b","worker",1)
        self.assertEqual(propose(m,2)["action"],"stop")
        transition(m,"stale","b","reviewer",7)
        self.assertEqual(propose(m,8)["action"],"stop")
        transition(m,"requeue","b","reviewer",9)
        self.assertEqual(propose(m,10)["task"],"b")
        self.assertEqual(propose(m,100)["action"],"stop")
if __name__=="__main__": unittest.main()
