import unittest
import tempfile
import json
from pathlib import Path
from factory_controller import step,apply

class ControllerTests(unittest.TestCase):
    def test_lifecycle(self):
        m={"controller":"reviewer","remaining_attempts":2,"lease_seconds":5,"tasks":[{"id":"closed","issue":23,"state":"ready","scope":["a"]},{"id":"work","issue":2,"state":"ready","scope":["b"],"candidate_revision":"sha","required_levels":["packaged"]}]}
        obs={"revision":"mainsha","observed_at":1,"issues":{"23":"closed","2":"open"}}
        m=step(m,{"action":"plan"},1,obs)
        self.assertEqual(m["plan"]["eligible"],["work"])
        self.assertEqual(m["tasks"][0]["state"],"ready")
        with self.assertRaises(ValueError): step(m,{"action":"plan"},62,obs)
        m=step(m,{"action":"claim","task":"work","actor":"worker"},1,obs)
        ev={"level":"packaged","revision":"sha","reference":"run","result":"fail"}
        m=step(m,{"action":"submit","task":"work","actor":"worker","evidence":[ev]},2)
        with self.assertRaises(ValueError): step(m,{"action":"accept","task":"work","actor":"reviewer"},3)
        m=step(m,{"action":"requeue","task":"work","actor":"reviewer","worker_stopped":True},3)
        m=step(m,{"action":"claim","task":"work","actor":"worker"},4,obs)
        ev["result"]="pass"
        m=step(m,{"action":"submit","task":"work","actor":"worker","evidence":[ev]},5)
        m=step(m,{"action":"accept","task":"work","actor":"reviewer"},6)
        self.assertEqual(m["tasks"][1]["state"],"accepted")
    def test_persistence(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"ledger.json"
            p.write_text(json.dumps({"version":0,"repo":"owner/repo","tasks":[],"remaining_attempts":1}))
            apply(p,{"version":0,"action":"record","interventions":[{"category":"relay"}]})
            self.assertEqual(json.loads(p.read_text())["intervention_summary"]["relay"]["count"],1)
            with self.assertRaises(ValueError): apply(p,{"version":0,"action":"record"})
if __name__=="__main__": unittest.main()
