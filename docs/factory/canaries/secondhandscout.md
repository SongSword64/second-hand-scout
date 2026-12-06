# SecondHandScout backlog canary — 2026-12-05

Published baseline: PR #28 merged; run 47601015836 passed. GitHub search returned 12 open issues and no open PRs. Local Codex state is unknown. This is a bounded six-task planning snapshot, not an authoritative mission ledger. Issue #23 is the proposed next task because deletion correctness is P0 and independent of marketplace approval. The #9 dependency is a conservative scope-serialization choice for this exercise, not a product dependency. Issues #1 (offline), #2, #5 and #7 are omitted from this bounded trial, not considered complete. One attempt is a synthetic budget, not owner authorization to execute.

Expected planner output: task 23, dispatch disabled. Hosted regression checks that expectation. This is not independent outcome evidence: the same author encoded the priority and expected result. To complete the canary, obtain Codex's independently selected next task, timestamp, rationale and published evidence; record divergence, accepted outcome and measured intervention. If #23 already has local work, do not duplicate it. No live dispatch, external requests, issue mutations or product changes. Unknown measurements remain unknown.

Run locally: python scripts/factory_shadow.py docs/factory/canaries/secondhandscout-ledger.json --now 0
