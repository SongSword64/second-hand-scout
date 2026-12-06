import unittest
from unittest.mock import patch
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
        obs["issues"]["2"] = "closed"
        self.assertEqual(m["observation"]["issues"]["2"], "open")
        obs["issues"]["2"] = "open"
        m=step(m,{"action":"claim","task":"work","actor":"worker"},1,obs)
        ev={"level":"packaged","revision":"sha","reference":"run","result":"fail"}
        m=step(m,{"action":"submit","task":"work","actor":"worker","evidence":[ev]},2)
        ev["result"] = "pass"
        self.assertEqual(m["tasks"][1]["evidence"][0]["result"], "fail")
        with self.assertRaises(ValueError): step(m,{"action":"accept","task":"work","actor":"reviewer"},3)
        for attestation in ({}, {"worker_stopped": "false"}, {"worker_stopped": 1},
                            {"worker_stopped": False}):
            with self.assertRaisesRegex(ValueError, "confirm prior worker stopped"):
                step(m, {"action": "requeue", "task": "work", "actor": "reviewer", **attestation}, 3)
        self.assertEqual(m["tasks"][1]["state"], "review")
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
    def test_slow_observation_expires(self):
        from factory_controller import observe
        now = 1

        def slow_api(*args):
            nonlocal now
            now = 62
            return {"sha": "head"}

        with patch("factory_controller.time.time", side_effect=lambda: now), \
             patch("factory_controller.gh", side_effect=slow_api), \
             patch("factory_controller.pages", return_value=[]), \
             patch("factory_controller.reviews", return_value=[]), \
             patch("factory_controller.ci", return_value=[]):
            observation = observe("owner/repo", "main", [])
        with self.assertRaisesRegex(ValueError, "fresh observation"):
            step({"tasks": []}, {"action": "plan"}, now, observation)

    def test_admit_normalizes_issue(self):
        proposal = {"id": "proposal", "issue": "#1", "scope": ["a"],
                    "criteria": ["verify"], "reason": "reason"}
        mission = {"controller": "reviewer", "tasks": [], "proposals": [proposal]}
        command = {"action": "admit", "task": "proposal", "actor": "reviewer", "reason": "test"}
        admitted = step(mission, command, 1)
        self.assertEqual(admitted["tasks"][0]["issue"], 1)
        self.assertTrue(admitted["tasks"][0]["approval_required"])
        proposal["issue"] = "#0"
        with self.assertRaisesRegex(ValueError, "invalid issue"):
            step(mission, command, 1)

    def test_acceptance_rejects_forged_hosted_evidence_and_pending_review(self):
        report = {"level": "integration", "revision": "head", "reference": "handwritten", "result": "pass"}
        task = {"id": "task", "state": "review", "pr": 4, "owner": "worker",
                "candidate_revision": "head", "required_levels": ["integration"], "evidence": [report]}
        mission = {"repo": "owner/repo", "controller": "reviewer", "tasks": [task]}
        finding = {"id": "summary:1", "updated_at": "a", "pr": 4}
        observation = {"repo": "owner/repo", "branch": "main", "revision": "head",
                       "observed_at": 1, "reviews": [finding], "integrated_prs": {"4": True}, "ci": []}
        command = {"action": "accept", "actor": "reviewer", "task": "task", "reason": "checked"}
        with self.assertRaisesRegex(ValueError, "outstanding review"):
            step(mission, command, 1, observation)
        disposal = dict(command, action="dispose", finding="summary:1", decision="no-op", reference="PR #4")
        mission = step(mission, disposal, 1, observation)
        mission = step(mission, disposal, 1, observation)
        self.assertEqual(len(mission["dispositions"]), 1)
        with self.assertRaisesRegex(ValueError, "conflicting disposition"):
            step(mission, dict(disposal, decision="existing-issue"), 1, observation)
        with self.assertRaisesRegex(ValueError, "missing candidate evidence"):
            step(mission, command, 1, observation)
        observation["ci"] = [dict(report, reference="authenticated run")]
        result = step(mission, command, 1, observation)
        self.assertEqual(result["tasks"][0]["evidence"][0]["reference"], "authenticated run")
        self.assertEqual(result["tasks"][0]["state"], "accepted")

    def test_backlog_requires_independence_and_rechecks_revision(self):
        task = {"id": "task", "issue": 49, "state": "review", "scope": ["a"], "owner": "worker"}
        m = {"controller": "reviewer", "tasks": [task]}
        observation = {"revision": "first", "observed_at": 1, "issues": {"49": "open"}}
        criteria = [{"status": "verified", "revision": "first", "task": "task",
                     "reviewer": "reviewer", "evidence": "CI"}]
        command = {"action": "backlog", "issue": 49, "criteria": criteria,
                   "actor": "reviewer", "reason": "reviewed evidence"}
        with self.assertRaisesRegex(ValueError, "independent reviewer"):
            step(dict(m, tasks=[dict(task, owner="reviewer")]), command, 1, observation)
        m = step(m, command, 1, observation)
        self.assertTrue(m["reconciliation"]["backlog"]["49"]["close_candidate"])
        m = step(m, {"action": "plan"}, 1, dict(observation, revision="second"))
        self.assertFalse(m["reconciliation"]["backlog"]["49"]["close_candidate"])
        self.assertEqual(m["reconciliation"]["backlog"]["49"]["remaining"][0]["status"], "actionable")
        self.assertEqual(m["acceptance_criteria"]["49"][0]["status"], "verified")

if __name__=="__main__": unittest.main()
