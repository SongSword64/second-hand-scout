# Supervised local adapter

This candidate depends on the controller in #49. The launcher runs one operator-approved read-only Codex task in a dedicated branch and worktree at the observed integration revision. The local account controls the ledger, the checkout, the worktree parent and the prompt. Use a trusted checkout and write the prompt locally from the accepted scope and criteria. Review provenance and worker access before invoking the CLI.

1. Review and integrate #49, then confirm its exact-revision push CI. Set finite mission attempts and a deadline, a worker lease, and a task execution budget between 0 and 900 seconds. The lease must cover the worktree setup budget (up to 30 seconds) plus one second. Record explicit approval with `approve`. Verify the Codex login and available account budget.
2. Use a clean checkout with an HTTPS GitHub `origin` matching the ledger and an operator-owned worktree parent outside that checkout. Fetch the mission branch before running setup so the observed revision is available locally. Git setup diagnostics appear on the foreground terminal. Run `python scripts/factory_local.py LEDGER TASK CONTROLLER CHECKOUT WORKTREES CANCEL_FILE PROMPT_FILE` in the foreground. Supply a fresh cancellation path and observe the run.
3. Create the cancel file or interrupt the foreground launcher to stop the worker. On POSIX, SIGTERM to the foreground launcher also triggers cleanup. A force-killed POSIX launcher requires operator recovery. On Windows the launcher assigns both worktree setup and Codex to separate kill-on-close Job Objects before either program can start. On POSIX it terminates the original process group. An unexpected launch or cleanup error escalates.
4. Confirm the process tree stopped before releasing the reservation. Review the recorded result, elapsed time, attempt count, branch and worktree. A worker exit is operational evidence. The independent reviewer still needs revision-bound acceptance evidence. Requeue only after confirming the previous worker stopped and deciding what should be retried. Preserve the isolated worktree for inspection until recovery is complete. If the terminal result cannot be committed, the launcher preserves it in a worker-specific `.pending.json` beside the ledger. After the ledger is writable and before requeue, confirm the process stopped and the pending worker still owns the task. Refresh the pending command's version from the ledger and apply it with `factory_controller.py`. A duplicate result cannot add a second resource record.

The adapter bounds elapsed time and attempts and discards model output. Tokens and cost remain unmeasured and require separate operator budget verification. The OS boundaries do not isolate a hostile local account or repository. Integration must verify the approved CLI build, credential scope, local configuration, sandbox behavior and termination on the target host. Keep this candidate in supervised validation pending those checks.

## Initial ledger

For a supervised example, start with a new ledger using a current open issue, an approved scope and a short operator-written prompt. Set a future mission deadline when the run must stop at an absolute time. This example permits one 60-second task with a lease that also covers checkout.

```json
{
  "version": 0,
  "repo": "SongSword64/second-hand-scout",
  "branch": "main",
  "controller": "operator",
  "remaining_attempts": 1,
  "lease_seconds": 35,
  "tasks": [{
    "id": "read-canary",
    "issue": 50,
    "state": "ready",
    "scope": ["docs/factory/README.md"],
    "approval_required": true,
    "execution_seconds": 60
  }]
}
```

Apply an approval command using the controller and verify the version increments before launch. A new invocation requires a ready task and an unused attempt. Keep ledger, prompt and cancel paths outside the worktree.

## Evidence for #50

The installed Windows Codex CLI reported an existing ChatGPT login. Fixture workers exercised real Windows process creation, timeouts, cancellation and exit handling. Ledger tests cover actor ownership, exclusive scope, attempt accounting, escalation and recovery. The supervised Windows canary used the installed Codex CLI and an existing ChatGPT login. It claimed the single allowed attempt at merge revision c395db8a14d85f094f0bcdb1f3e4041c8f79c52eed9d6f8153d60434736ec12c, created a separate worktree, reported three observed-process heartbeats, and exited 0 after 11.8 seconds. The checkout was clean after exit and the task reservation remained quarantined. The output was discarded, so this verifies the execution path and process lifecycle. Independent acceptance review is outstanding.
