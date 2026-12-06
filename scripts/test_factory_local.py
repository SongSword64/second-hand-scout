"""Local fixture workers exercise real process supervision without model calls."""
import json
import subprocess
from pathlib import Path
import sys
import tempfile
import time
import unittest
from unittest.mock import Mock, patch

from factory_local import authorization, request_termination, run_process, supervise
from factory_controller import VersionConflict, apply, step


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
        mission["lease_seconds"] = 1
        mission = step(mission, {"action": "stale", "task": "task", "actor": "owner"}, 3)
        mission = step(mission, result, 3)
        self.assertEqual(mission["tasks"][0]["state"], "stale")
        with self.assertRaisesRegex(ValueError, "terminal result"):
            step(mission, result, 4)
        self.assertEqual(mission["resources"][0]["elapsed_seconds"], 1.5)
        self.assertEqual(mission["remaining_attempts"], 1)
        with self.assertRaisesRegex(ValueError, "confirm prior worker stopped"):
            step(mission, {"action": "requeue", "task": "task", "actor": "owner"}, 4)


    def test_contention_retries_and_setup_uses_remaining_budget(self):
        task = {"id": "task", "issue": 50, "scope": ["a"], "state": "ready",
                "approval_required": False, "approval": {"actor": "owner"}, "execution_seconds": 2}
        mission = {"version": 0, "controller": "owner", "remaining_attempts": 1,
                   "lease_seconds": 15, "repo": "owner/repo", "tasks": [task]}
        observer = lambda *_: {"repo": "owner/repo", "branch": "main", "observed_at": time.time(),
                                "revision": "fixture", "issues": {"50": "open"}}
        tries = {"heartbeat": 0, "worker-result": 0}

        def mutate(path, command):
            action = command["action"]
            if action in tries:
                tries[action] += 1
                if tries[action] == 1:
                    apply(path, {"action": "record", "version": command["version"]})
                    raise VersionConflict("concurrent update")
            return apply(path, command, observer=observer)

        def worker(argv, cwd, prompt, deadline, interval, heartbeat, cancelled):
            heartbeat()
            return "completed", 0

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            ledger = root / "ledger.json"
            ledger.write_text(json.dumps(mission), encoding="utf-8")
            factory = Mock(return_value=["fixture"])
            with patch("factory_local.git", side_effect=["https://github.com/owner/repo", ""]) as git:
                result = supervise(ledger, "task", "owner", root, root / "trees", root / "cancel",
                                   "fixture", command_factory=factory, process_runner=worker, mutate=mutate)
                self.assertGreater(git.call_args.kwargs["timeout"], 0)
                self.assertLessEqual(git.call_args.kwargs["timeout"], 2)
            self.assertEqual(result["status"], "completed")
            self.assertEqual(tries, {"heartbeat": 2, "worker-result": 2})
            self.assertEqual(len(json.loads(ledger.read_text())["resources"]), 1)
            for invalid in (float("inf"), 1.0, True, 0):
                ledger.write_text(json.dumps(dict(mission, remaining_attempts=invalid)), encoding="utf-8")
                with self.assertRaisesRegex(ValueError, "positive integer attempt"):
                    supervise(ledger, "task", "owner", root, root / "trees", root / "cancel",
                              "fixture", command_factory=factory)
            factory.assert_called_once()

    def test_setup_timeout_and_supervisor_termination_are_recorded(self):
        task = {"id": "task", "issue": 50, "scope": ["a"], "state": "ready",
                "approval_required": False, "approval": {"actor": "owner"}, "execution_seconds": 2}
        mission = {"version": 0, "controller": "owner", "remaining_attempts": 1,
                   "lease_seconds": 15, "repo": "owner/repo", "tasks": [task]}
        observer = lambda *_: {"repo": "owner/repo", "branch": "main", "observed_at": time.time(),
                                "revision": "fixture", "issues": {"50": "open"}}

        for expected in ("timed-out", "cancelled"):
            with self.subTest(expected=expected), tempfile.TemporaryDirectory() as temporary:
                root = Path(temporary)
                ledger = root / "ledger.json"
                ledger.write_text(json.dumps(mission), encoding="utf-8")
                runner = Mock(side_effect=lambda *args: request_termination(None, None))

                def git_stub(root, *args, timeout=30):
                    if args[0] == "remote":
                        return "https://github.com/owner/repo"
                    if expected == "timed-out":
                        raise subprocess.TimeoutExpired("git worktree", timeout)

                with patch("factory_local.git", side_effect=git_stub):
                    result = supervise(ledger, "task", "owner", root, root / "trees", root / "cancel",
                                       "fixture", command_factory=lambda: ["fixture"], process_runner=runner,
                                       mutate=lambda p, command: apply(p, command, observer=observer))
                self.assertEqual(result["status"], expected)
                self.assertEqual(runner.call_count, int(expected == "cancelled"))
                saved = json.loads(ledger.read_text(encoding="utf-8"))
                self.assertEqual(saved["tasks"][0]["worker_result"]["status"], expected)
                self.assertEqual(saved["tasks"][0]["state"], "stale")

if __name__ == "__main__":
    unittest.main()
