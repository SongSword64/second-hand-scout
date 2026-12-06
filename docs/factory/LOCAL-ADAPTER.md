# Supervised local adapter

This candidate depends on the controller in #49. The launcher runs one operator-approved read-only Codex task in a dedicated branch and worktree at the observed integration revision. The local account controls the ledger, the checkout, the worktree parent and the prompt. Use a trusted checkout and write the prompt locally from the accepted scope and criteria. Review provenance and worker access before invoking the CLI.

1. Review and integrate #49, then confirm its exact-revision push CI. Set finite mission attempts and a deadline, a worker lease, and a task execution budget between 0 and 900 seconds. Record explicit approval with `approve`. Verify the Codex login and available account budget.
2. Use a clean checkout of the observed repository and an operator-owned worktree parent outside that checkout. Run `python scripts/factory_local.py LEDGER TASK CONTROLLER CHECKOUT WORKTREES CANCEL_FILE PROMPT_FILE` in the foreground. Supply a fresh cancellation path and observe the run.
3. Create the cancel file or interrupt the foreground launcher to stop the worker. On Windows the launcher assigns the gated worker to a kill-on-close Job Object before the worker can start Codex. On POSIX it terminates the original process group. An unexpected launch or cleanup error escalates.
4. Confirm the process tree stopped before releasing the reservation. Review the recorded result, elapsed time, attempt count, branch and worktree. A worker exit is operational evidence. The independent reviewer still needs revision-bound acceptance evidence. Requeue only after confirming the previous worker stopped and deciding what should be retried. Preserve the isolated worktree for inspection until recovery is complete.

The adapter bounds elapsed time and attempts and discards model output. Tokens and cost remain unmeasured and require separate operator budget verification. The OS boundaries do not isolate a hostile local account or repository. Integration must verify the approved CLI build, credential scope, local configuration, sandbox behavior and termination on the target host. Keep this candidate in supervised validation pending those checks.

## Evidence for #50

The installed Windows Codex CLI reported an existing ChatGPT login. Fixture workers exercised real Windows process creation, timeouts, cancellation and exit handling. Ledger tests cover actor ownership, exclusive scope, attempt accounting, escalation and recovery. Authentication and fixture process evidence do not establish an actual Codex task run. The first approved task and independent review remain outstanding.
