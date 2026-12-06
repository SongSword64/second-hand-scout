"""One manually supervised, read-only Codex invocation in an isolated worktree."""
import argparse
from contextlib import contextmanager
import json
import math
import os
from pathlib import Path
import shutil
import signal
import subprocess
import sys
import threading
import tempfile
import time
import uuid

from factory_controller import VersionConflict, apply


class TerminationRequested(BaseException):
    pass


def request_termination(signum, frame):
    raise TerminationRequested()


def git(root, *args, timeout=30):
    return subprocess.check_output(["git", "-C", str(root), *args],
                                   encoding="utf-8", timeout=timeout).strip()


def authorization(ledger, task_id, controller):
    task = next(task for task in ledger["tasks"] if task["id"] == task_id)
    approval = task.get("approval", {})
    if (controller != ledger["controller"] or approval.get("actor") != controller
            or task.get("approval_required") is not False):
        raise ValueError("explicit controller approval required")
    return task


@contextmanager
def defer_interrupts():
    received = []
    handlers = {}
    try:
        if threading.current_thread() is threading.main_thread():
            signals = (signal.SIGINT, signal.SIGTERM) if os.name == "posix" else (signal.SIGINT,)
            for signum in signals:
                handlers[signum] = signal.signal(signum, lambda *args: received.append(True))
        yield received
    finally:
        for signum, original in handlers.items():
            signal.signal(signum, original)


def run_process(argv, cwd, prompt, deadline, interval, heartbeat, cancelled):
    windows = os.name == "nt"
    payload = prompt.encode("utf-8") if prompt is not None else b""
    if windows:
        from factory_windows_job import Job
        # Gate the worker until the job contains its parent process.
        gate = (
            "import subprocess, sys; data = sys.stdin.buffer.read(); "
            "sys.exit(subprocess.run(sys.argv[1:], input=data[1:]).returncode) "
            "if data else sys.exit(1)"
        )
        argv = [sys.executable, "-I", "-c", gate, *argv]
        payload = b"1" + payload

    # Setup diagnostics stay on the operator's terminal and never enter the ledger.
    stderr = None if prompt is None else subprocess.DEVNULL
    with defer_interrupts() as interrupted:
        child = subprocess.Popen(argv, cwd=cwd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL,
                                 stderr=stderr, start_new_session=not windows)
        job = None
        try:
            if interrupted:
                raise TerminationRequested()
            if windows:
                job = Job(child)
            try:
                child.stdin.write(payload)
                child.stdin.close()
            except BrokenPipeError:
                pass

            next_heartbeat = time.monotonic()
            while not interrupted:
                now = time.monotonic()
                result = child.poll()
                if result is not None:
                    return ("completed" if result == 0 else "failed"), result
                if cancelled():
                    return "cancelled", None
                if now >= deadline:
                    return "timed-out", None
                if heartbeat is not None and now >= next_heartbeat:
                    renewed = heartbeat()
                    next_heartbeat = time.monotonic() + (interval if renewed is not False else 0.1)
                time.sleep(min(0.1, max(0, deadline - time.monotonic())))
        finally:
            try:
                if job is not None:
                    job.stop()
                elif windows:
                    # Assignment failed and the worker never received its gate.
                    child.kill()
                else:
                    try:
                        os.killpg(child.pid, signal.SIGKILL)
                    except ProcessLookupError:
                        pass
            finally:
                try:
                    child.stdin.close()
                except BrokenPipeError:
                    pass
                child.wait(timeout=5)
            if interrupted:
                raise TerminationRequested()



def codex_command():
    executable = shutil.which("codex")
    if executable is None:
        raise RuntimeError("Codex CLI is unavailable")
    result = subprocess.run([executable, "login", "status"], stdout=subprocess.DEVNULL,
                            stderr=subprocess.DEVNULL, timeout=15, check=False)
    if result.returncode:
        raise RuntimeError("the local Codex CLI is not authenticated")
    return [executable, "exec", "--ephemeral", "--ignore-user-config",
            "-c", 'web_search="disabled"', "--sandbox", "read-only", "-"]


def supervise(ledger_path, task_id, controller, root, worktrees, cancel_file, prompt,
              *, command_factory=codex_command, process_runner=run_process, setup_runner=run_process,
              mutate=apply):
    # The launcher accepts an operator-written prompt, never content fetched
    # by the controller from a GitHub issue or review.
    if not prompt.strip() or len(prompt.encode("utf-8")) > 4096:
        raise ValueError("provide a nonempty local prompt of at most 4096 UTF-8 bytes")
    ledger_path = Path(ledger_path).resolve()
    root, worktrees, cancel_file = (Path(path).resolve() for path in (root, worktrees, cancel_file))
    ledger = json.loads(ledger_path.read_text(encoding="utf-8"))
    task = authorization(ledger, task_id, controller)
    limit = task.get("execution_seconds")
    lease = ledger.get("lease_seconds")
    attempts = ledger.get("remaining_attempts")
    if type(attempts) is not int or attempts <= 0:
        raise ValueError("positive integer attempt budget required")
    mission_deadline = ledger.get("deadline")
    if mission_deadline is not None and (type(mission_deadline) not in (int, float)
                                         or not math.isfinite(mission_deadline)):
        raise ValueError("finite mission deadline required")
    if (type(limit) not in (int, float) or not math.isfinite(limit) or not 0 < limit <= 900
            or type(lease) not in (int, float) or not math.isfinite(lease) or lease < 3):
        raise ValueError("set a positive task time budget up to 900 seconds and a lease of at least 3 seconds")
    if lease < min(limit, 30) + 1:
        raise ValueError("worker lease must cover the worktree setup budget plus one second")
    if cancel_file.exists():
        raise ValueError("cancellation already requested")
    remote = git(root, "remote", "get-url", "origin").lower().removesuffix(".git")
    if remote != "https://github.com/" + ledger["repo"].lower():
        raise ValueError("checkout origin does not match the mission repository")
    argv = command_factory()

    worker = "local-process-" + uuid.uuid4().hex
    branch = "factory/worker-" + worker.removeprefix("local-process-")
    path = worktrees / worker / root.name

    def change(action, retry_until=None, **fields):
        nonlocal ledger
        while True:
            if retry_until is not None:
                ledger = json.loads(ledger_path.read_text(encoding="utf-8"))
            try:
                ledger = mutate(ledger_path, {"version": ledger["version"], "action": action, **fields})
                return
            except (FileExistsError, VersionConflict):
                if retry_until is None or time.monotonic() >= retry_until:
                    raise
                time.sleep(min(0.05, max(0, retry_until - time.monotonic())))

    start = None
    status, code = "escalated", None

    def heartbeat():
        nonlocal lease_deadline
        now = time.monotonic()
        if now >= lease_deadline:
            raise TimeoutError("worker lease expired before heartbeat could be persisted")
        try:
            change("heartbeat", min(deadline, lease_deadline, now + 0.1), task=task_id, actor=worker)
        except (FileExistsError, VersionConflict):
            if time.monotonic() >= lease_deadline:
                raise
            return False
        held = next(task for task in ledger["tasks"] if task["id"] == task_id)
        lease_deadline = time.monotonic() + lease - (time.time() - held["heartbeat"])
        return True

    try:
        with defer_interrupts() as interrupted:
            change("claim", task=task_id, actor=worker)
            start = time.monotonic()
        if interrupted:
            raise TerminationRequested()
        deadline = start + limit
        if mission_deadline is not None:
            deadline = min(deadline, start + mission_deadline - time.time())
        if cancel_file.exists():
            status = "cancelled"
        elif time.monotonic() >= deadline:
            status = "timed-out"
        else:
            path.parent.mkdir(parents=True, exist_ok=False)
            revision = ledger["observation"]["revision"]
            setup_deadline = min(deadline, time.monotonic() + 30)
            status, code = setup_runner(
                ["git", "worktree", "add", "-b", branch, str(path), revision],
                root, None, setup_deadline, 0, None, cancel_file.exists,
            )
            if status == "timed-out" and setup_deadline < deadline:
                status = "escalated"
                raise TimeoutError("worktree setup exceeded 30 seconds")
            if status == "failed":
                status = "escalated"
                raise RuntimeError(f"worktree setup failed with exit code {code}")
            if status == "cancelled" or cancel_file.exists():
                status = "cancelled"
            elif status == "timed-out" or time.monotonic() >= deadline:
                status = "timed-out"
            else:
                status, code = "escalated", None
                current = json.loads(ledger_path.read_text(encoding="utf-8"))
                held = next(task for task in current["tasks"] if task["id"] == task_id)
                if held["state"] != "executing" or held["owner"] != worker:
                    raise RuntimeError("worker claim no longer active after setup")
                lease_remaining = lease - (time.time() - held["heartbeat"])
                if lease_remaining <= 0:
                    raise RuntimeError("worker lease expired during setup")
                lease_deadline = time.monotonic() + lease_remaining
                status, code = process_runner(argv, path, prompt, deadline,
                                              min(lease / 3, 5), heartbeat, cancel_file.exists)
    except (TerminationRequested, KeyboardInterrupt):
        status = "cancelled"
    finally:
        # An unexpected launch/control error keeps the reservation quarantined.
        if start is not None:
            with defer_interrupts():
                terminal = {"task": task_id, "actor": worker, "status": status, "exit_code": code,
                            "elapsed_seconds": time.monotonic() - start, "branch": branch}
                try:
                    change("worker-result", time.monotonic() + 2, **terminal)
                except (OSError, ValueError):
                    pending = ledger_path.with_name(f"{ledger_path.name}.{worker}.pending.json")
                    with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=ledger_path.parent,
                                                     delete=False) as stream:
                        json.dump({"version": ledger["version"], "action": "worker-result", **terminal}, stream)
                        stream.flush()
                        os.fsync(stream.fileno())
                    os.replace(stream.name, pending)
                    print(f"Worker result pending ledger recovery: {pending}", file=sys.stderr)
                    raise
    return {"status": status, "exit_code": code, "worktree": str(path), "branch": branch}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ledger")
    parser.add_argument("task")
    parser.add_argument("controller")
    parser.add_argument("checkout")
    parser.add_argument("worktrees")
    parser.add_argument("cancel_file")
    parser.add_argument("prompt_file")
    options = parser.parse_args()
    if os.name == "posix":
        signal.signal(signal.SIGTERM, request_termination)
    print(json.dumps(supervise(options.ledger, options.task, options.controller,
                               options.checkout, options.worktrees, options.cancel_file,
                               Path(options.prompt_file).read_text(encoding="utf-8")), indent=2))
