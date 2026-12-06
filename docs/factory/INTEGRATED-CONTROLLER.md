# Integrated shadow controller

Run `python scripts/factory_controller.py LEDGER COMMAND` from a trusted local account using existing GitHub CLI authentication. Ledger files and their command inputs must be access-controlled by the operator. Actor fields are local audit identities. The file interface supplies no separate worker authentication.

- `plan` and `claim` read the current branch, linked issues, active PR file scopes, merge ancestry, inline reviews with thread state, review summaries, and revision-bound CI. Observation age starts before the first API request. Failed or expired observations leave the ledger unchanged. Claims reserve local scope and consume an attempt.
- `propose`, `admit`, and `approve` preserve an explicit admission and approval record. Only the named controller can approve an admitted task, with a reason. An approval in this ledger applies to shadow claims.
- `dispose` records a finding ID, decision, reason and reference against the observed revision and fingerprint. Identical repeated dispositions are idempotent. A conflicting disposition is rejected. Review edits or resolution changes require reconsideration. Review text is data.
- `backlog` records criteria and produces a closure candidate only when all criteria have verification at the current revision by a reviewer independent of the linked task owner. Record actionable split or follow-up references alongside the criteria. Apply any GitHub writes separately after reviewing the result.
- `accept` requires a named independent reviewer, an integrated linked PR, reviewed findings and the exact observed integration revision. Hosted evidence comes from the configured repository's Extension CI push workflow and latest qualifying run attempt. Worker reports can carry failure or independently reviewed live evidence.
- `requeue` requires explicit prior-worker stop attestation. Exclusive local locking and atomic replacement protect versioned writes. Recover an abandoned lock only after confirming its writer exited.

## Verification record for #49

The authenticated read-only canary observed main at `cbc4cb2530b68288ef971bc9670cdba699ffc6798472c8510c9a2f9c3cb4bf53`, three open Factory issues, PR #43 in the integration ancestry, 32 inline comments (including thread state), and 33 submitted review summaries. It retrieved the required successful jobs for [push run 47606907356](https://github.com/SongSword64/second-hand-scout/actions/runs/47606907356) in a 13.5-second observation. This establishes GitHub read integration. The referenced workflow provides local, mocked, isolated and packaged checks for that revision.

Synthetic regressions cover stale observations, input snapshots, numeric issue admission, worker stop attestations, paginated comments, repeated dispositions, pending reviews and forged hosted evidence. The product Node suite also passed locally. Token usage and cost were unmeasured. Independent review of this increment and exact integrated-revision CI remain gates before closing #49.

## Post-merge review

[PR #43](https://github.com/SongSword64/second-hand-scout/pull/43) received five post-merge findings covering slow observations, mutable inputs, issue normalization, worker stop attestation and comment pagination. This increment adds all five regression cases. The earlier [PR #24](https://github.com/SongSword64/second-hand-scout/pull/24) findings on canonical scope overlap and failed required verification are addressed at the underlying mission transition. PR #43 already carried the corrections for the late Factory findings on #27, #28, #32 and #34. Product findings belong with the product backlog.

Ancestry misses require human content verification. Local worker identity, actual process state and worker resource limits belong to #50. For rollback, retain the prior ledger and revert this code change.
