# Mission coordination (candidate v0.1)

Extends PROTOCOL.md; does not supersede approval boundaries. Human review and a shadow-run canary are required before enabling autonomous writes.

## Ownership and continuation
Use GitHub issues as the durable coordination record. A single designated controller serializes claims and state transitions; agents must not treat separate local ledger copies as distributed locks. Record task ID, owner, branch, scope paths, dependencies, acceptance criteria, allowed resources, candidate revision and approval gates. Separate product and factory scopes. After submission, select another eligible independent task; stop when no eligible tasks remain, the deadline or attempt budget expires, or human authority is needed. Never interpret missing published activity as inactivity.

The local Python module implements eligibility and transitions, not a persistent scheduler or Codex launcher. Run python scripts/test_factory_mission.py for regression tests. The read-only CLI accepts a JSON ledger and prints eligible task IDs. A controller must persist transitions atomically, authenticate actors and enforce human approval outside the module. A stale heartbeat quarantines scope; independently confirm the former worker stopped before requeue. Do not automatically retry a live worker.

## Evidence and reconciliation
For each merged PR inspect its actual base and merge revision. Verify inclusion in the integration branch (git merge-base --is-ancestor MERGE_SHA main; for squash/rebase compare intended changes and tests). Review unresolved comments against current code and open PRs; disposition each as fixed, obsolete, rejected with rationale, or linked follow-up. Deduplicate issues. Run full CI on the integrated candidate, not merely its constituents. Record exact revision, command, run URL, result and limitations. Evidence levels: unit, mocked, isolated, packaged, live authorized, integration. An independent reviewer checks required levels and candidate revision; no live authorization inferred from mocks.

## Resource and learning record
Record elapsed time, attempts, measured token/cost if available, human judgment vs mechanical interventions, rework and accepted outcomes. Unknown values remain null. Keep sensitive records local; public issues contain sanitized summaries only. No new telemetry, paid services, permission expansion or automatic release. Compare outcomes in a shadow-run and second-project canary before promotion; rollback by reverting this candidate PR. Reconcile findings into the existing lesson register under PROTOCOL.md.

## Remaining implementation gates
Persistent single-writer controller, authenticated agent dispatch, GitHub reconciliation automation and automated CI evidence ingestion are not implemented by this candidate. Do not claim unattended execution. Use manual coordination until these mechanisms are independently validated.
