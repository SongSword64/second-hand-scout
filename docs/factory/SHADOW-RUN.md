# Reconciliation and shadow-run candidate

Run from a trusted terminal with an existing authenticated GitHub CLI:
`python scripts/factory_reconcile.py OWNER/REPO --branch main`.
Read-only; no new credentials, permissions, writes or paid services. The report is bounded to the latest 100 merged PRs and 100 matching runs. API errors fail the command. Ancestry is conservative: squash/rebase or nonancestor merges require content verification. Independently review unresolved comments, current code and backlog before creating issues. No automatic disposition or merge.

Evidence ingestion accepts only successful push runs for the exact integrated revision with the expected successful job steps. It does not infer live authorization or test coverage beyond those steps. Verify workflow provenance and artifact checksum independently before release. Resource summaries aggregate observed values only and show missing counts; collect locally, never upload private records.

Shadow run: designate a human controller and a separate reviewer. For each task, record the proposed next task, actual human choice, reason for differences, elapsed time, measured resources and accepted outcome. Exercise conflicting scopes, stale heartbeat, rejected evidence, dependency failure, exhausted budget and approval-required work. Verify no writes or agent dispatch occur from reconciliation. Compare accepted outcomes and human intervention with manual baseline. Do not promote until reviewed and repeated on a second project.

Remaining: authenticated dispatch adapter, durable cross-machine coordination, review-comment disposition automation and actual shadow-run evidence. The existing local store is not a distributed lock. Agent dispatch requires an available authorized execution interface; never simulate a heartbeat or claim an agent is running without observation.
