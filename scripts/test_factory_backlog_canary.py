import json
import unittest
from pathlib import Path
from factory_shadow import propose, compare

class BacklogCanary(unittest.TestCase):
    def test_snapshot(self):
        p=Path(__file__).resolve().parents[1]/"docs/factory/canaries/secondhandscout-ledger.json"
        m=json.loads(p.read_text())
        result=propose(m,0)
        self.assertEqual(result["task"],"23")
        self.assertFalse(result["dispatch_enabled"])
        self.assertFalse(compare(result,None,"Actual worker selection not observed")["execution_observed"])
if __name__=="__main__": unittest.main()
