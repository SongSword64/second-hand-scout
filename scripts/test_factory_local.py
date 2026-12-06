"""Local fixture workers exercise real process supervision without model calls."""
import json
import os
import signal
import subprocess
from contextlib import redirect_stderr
from io import StringIO
from pathlib import Path
import sys
import tempfile
import time
import unittest
from unittest.mock import MagicMock, Mock, patch

from factory_local import TerminationRequested, authorization, request_termination, run_process, supervise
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

    def test_failed_cleanup_does_not_wait_without_a_timeout(self):
        process = MagicMock()
        process.poll.return_value = 0
        process.wait.side_effect = subprocess.TimeoutExpired("fixture", 5)
        end_tree = "factory_windows_job.Job" if os.name == "nt" else "factory_local.os.killpg"
        with patch("factory_local.subprocess.Popen", return_value=process) as spawn, patch(end_tree):
            with self.assertRaises(subprocess.TimeoutExpired):
                run_process(["fixture"], Path.cwd(), None, time.monotonic() + 3, 0, None, lambda: False)
        process.wait.assert_called_once_with(timeout=5)
        process.__exit__.assert_not_called()
        self.assertIsNone(spawn.call_args.kwargs["stderr"])

    def test_interrupt_during_launch_keeps_child_handle_for_cleanup(self):
        process = MagicMock()

        def interrupted_launch(*args, **kwargs):
            signal.raise_signal(signal.SIGINT)
            return process

        end_group = "factory_local.os.killpg" if os.name == "posix" else "factory_windows_job.Job"
        with patch("factory_local.subprocess.Popen", side_effect=interrupted_launch), patch(end_group) as stop:
            with self.assertRaises(TerminationRequested):
                run_process(["fixture"], Path.cwd(), None, time.monotonic() + 3, 0, None, lambda: False)
        if os.name == "posix":
            stop.assert_called_once_with(process.pid, signal.SIGKILL)
        else:
            process.kill.assert_called_once()
        process.wait.assert_called_once_with(timeout=5)

    def test_interrupt_during_cleanup_waits_for_termination(self):
        process = MagicMock()
        process.poll.return_value = 0
        interrupted = lambda *args, **kwargs: signal.raise_signal(signal.SIGINT)
        end_group = "factory_local.os.killpg" if os.name == "posix" else "factory_windows_job.Job"
        with patch("factory_local.subprocess.Popen", return_value=process), patch(end_group) as stop:
            if os.name == "posix":
                stop.side_effect = interrupted
            else:
                stop.return_value.stop.side_effect = interrupted
            with self.assertRaises(TerminationRequested):
                run_process(["fixture"], Path.cwd(), None, time.monotonic() + 3, 0, None, lambda: False)
        process.wait.assert_called_once_with(timeout=5)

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
        temporarily_locked_until = []

        def mutate(path, command):
            action = command["action"]
            if action in tries:
                tries[action] += 1
                if action == "heartbeat" and temporarily_locked_until and time.monotonic() < temporarily_locked_until[0]:
                    raise FileExistsError("temporary lock")
                if tries[action] == 1:
                    apply(path, {"action": "record", "version": command["version"]})
                    raise VersionConflict("concurrent update")
            return apply(path, command, observer=observer)

        def worker(argv, cwd, prompt, deadline, interval, heartbeat, cancelled):
            temporarily_locked_until.append(time.monotonic() + 0.5)
            self.assertFalse(heartbeat())
            temporarily_locked_until.clear()
            self.assertTrue(heartbeat())
            return "completed", 0

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            ledger = root / "ledger.json"
            ledger.write_text(json.dumps(mission), encoding="utf-8")
            factory = Mock(return_value=["fixture"])
            setup = Mock(return_value=("completed", 0))
            with patch("factory_local.git", return_value="https://github.com/owner/repo"):
                started = time.monotonic()
                result = supervise(ledger, "task", "owner", root, root / "trees", root / "cancel",
                                   "fixture", command_factory=factory, process_runner=worker,
                                   setup_runner=setup, mutate=mutate)
            self.assertEqual(setup.call_args.args[0][:3], ["git", "worktree", "add"])
            self.assertGreater(setup.call_args.args[3], started)
            self.assertLessEqual(setup.call_args.args[3], started + 3)
            self.assertEqual(result["status"], "completed")
            self.assertGreaterEqual(tries["heartbeat"], 2)
            self.assertEqual(tries["worker-result"], 2)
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

        for expected, interrupt_claim in (("timed-out", False), ("cancelled", False), ("cancelled", True)):
            with self.subTest(expected=expected, during_claim=interrupt_claim), tempfile.TemporaryDirectory() as temporary:
                root = Path(temporary)
                ledger = root / "ledger.json"
                ledger.write_text(json.dumps(mission), encoding="utf-8")
                runner = Mock(side_effect=lambda *args: request_termination(None, None))

                setup = Mock(return_value=("timed-out" if expected == "timed-out" else "completed", None))

                def mutate(path, command):
                    result = apply(path, command, observer=observer)
                    if command["action"] == "claim" and interrupt_claim:
                        signal.raise_signal(signal.SIGINT)
                    return result

                with patch("factory_local.git", return_value="https://github.com/owner/repo"):
                    result = supervise(ledger, "task", "owner", root, root / "trees", root / "cancel",
                                       "fixture", command_factory=lambda: ["fixture"], process_runner=runner,
                                       setup_runner=setup, mutate=mutate)
                self.assertEqual(result["status"], expected)
                self.assertEqual(setup.call_count, int(not interrupt_claim))
                self.assertEqual(runner.call_count, int(expected == "cancelled" and not interrupt_claim))
                saved = json.loads(ledger.read_text(encoding="utf-8"))
                self.assertEqual(saved["tasks"][0]["worker_result"]["status"], expected)
                self.assertEqual(saved["tasks"][0]["state"], "stale")

    def test_terminal_result_can_be_replayed_after_ledger_write_failure(self):
        task = {"id": "task", "issue": 50, "scope": ["a"], "state": "ready",
                "approval_required": False, "approval": {"actor": "owner"}, "execution_seconds": 2}
        mission = {"version": 0, "controller": "owner", "remaining_attempts": 1,
                   "lease_seconds": 15, "repo": "owner/repo", "tasks": [task]}
        observer = lambda *_: {"repo": "owner/repo", "branch": "main", "observed_at": time.time(),
                                "revision": "fixture", "issues": {"50": "open"}}

        def mutate(path, command):
            if command["action"] == "worker-result":
                raise OSError("ledger write failed")
            return apply(path, command, observer=observer)

        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            ledger = root / "ledger.json"
            ledger.write_text(json.dumps(mission), encoding="utf-8")
            with patch("factory_local.git", return_value="https://github.com/owner/repo"), redirect_stderr(StringIO()):
                with self.assertRaisesRegex(OSError, "ledger write failed"):
                    supervise(ledger, "task", "owner", root, root / "trees", root / "cancel",
                              "fixture", command_factory=lambda: ["fixture"],
                              process_runner=lambda *args: ("completed", 0),
                              setup_runner=lambda *args: ("completed", 0), mutate=mutate)
            pending, = root.glob("ledger.json.*.pending.json")
            result = json.loads(pending.read_text(encoding="utf-8"))
            self.assertEqual(result["status"], "completed")
            saved = apply(ledger, result)
            self.assertEqual(saved["tasks"][0]["state"], "stale")
            self.assertEqual(saved["resources"][0]["elapsed_seconds"], result["elapsed_seconds"])

if __name__ == "__main__":
    unittest.main()
