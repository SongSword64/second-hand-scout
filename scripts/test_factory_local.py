"""Local fixture workers exercise real process supervision without model calls."""
from pathlib import Path
import sys
import tempfile
import time
import unittest

from factory_local import authorization, run_process
from factory_controller import step


class LocalTests(unittest.TestCase):
    def test_process_exit_timeout_and_cancellation(self):
        worker = [sys.executable, "-I", "-c", "import time; time.sleep(30)"]
        with tempfile.TemporaryDirectory() as tmp:
            cwd = Path(tmp)
            heartbeats = []
            heartbeat = lambda: heartbeats.append(time.monotonic())
            result = run_process(worker, cwd, "fixture", time.monotonic() + 0.7,
                                 0.1, heartbeat, lambda: False)
            self.assertEqual(result, ("timed-out", None))
            self.assertGreaterEqual(len(heartbeats), 1)
            result = run_process(worker, cwd, "fixture", time.monotonic() + 5,
                                 0.1, heartbeat, lambda: len(heartbeats) >= 1)
            self.assertEqual(result, ("cancelled", None))
            result = run_process([sys.executable, "-I", "-c", "raise SystemExit(3)"],
                                 cwd, "fixture", time.monotonic() + 5,
                                 0.1, heartbeat, lambda: False)
            self.assertEqual(result, ("failed", 3))

    def test_authorization_ownership_accounting_and_quarantine(self):
        task = {"id": "task", "state": "ready", "scope": ["scripts"], "approval_required": True}
        mission = {"controller": "owner", "remaining_attempts": 2, "tasks": [task]}
        with self.assertRaisesRegex(ValueError, "explicit controller approval"):
            authorization(mission, "task", "owner")
        approval = {"action": "approve", "task": "task", "actor": "owner", "reason": "fixture"}
        mission = step(mission, approval, 1)
        self.assertEqual(authorization(mission, "task", "owner")["state"], "ready")
        observation = {"revision": "fixture", "observed_at": 1, "issues": {"None": "open"}}
        mission = step(mission, {"action": "claim", "task": "task", "actor": "worker"}, 1, observation)
        result = {"action": "worker-result", "task": "task", "actor": "worker",
                  "status": "cancelled", "elapsed_seconds": 1.5, "exit_code": None, "branch": "factory/test"}
        with self.assertRaisesRegex(ValueError, "claimed worker"):
            step(mission, dict(result, actor="impostor"), 3)
        mission = step(mission, result, 3)
        self.assertEqual(mission["tasks"][0]["state"], "stale")
        self.assertEqual(mission["resources"][0]["elapsed_seconds"], 1.5)
        self.assertEqual(mission["remaining_attempts"], 1)
        with self.assertRaisesRegex(ValueError, "confirm prior worker stopped"):
            step(mission, {"action": "requeue", "task": "task", "actor": "owner"}, 4)


if __name__ == "__main__":
    unittest.main()
