# Factory improvement protocol v0.1

## Before work
Read AGENTS.md, project constraints and lessons. Record intent, allowed resources, constraints, acceptance tests, expected output and baseline. Identify whether a known lesson applies; do not expand scope merely to improve a metric.

## Execute and learn
1. Preserve pre-change evidence (commit, issue, environment, reproducible symptom); sanitize inputs.
2. Form a falsifiable hypothesis. Reproduce defect if possible. Separate observed facts from inferred cause.
3. Make the smallest correction. Add a regression that fails before and passes after where feasible; otherwise record why and use an explicit alternative check.
4. Validate in appropriate layers: unit, fixture, actual Chrome, live authorized source, clean packaged install. Mark unrun tests as unrun. Check actual Git checkout and CI logs, not only API success.
5. Record outcome, time/cost if measured, human corrections, unresolved risks and what would disconfirm the conclusion.
6. Classify as project-specific, candidate reusable, or rejected. Candidate must name general mechanism, preconditions, risk and test.
7. Promote only via reviewed PR, versioned change, canary and rollback plan. Shared policy, permissions, evaluation and autonomy changes require human approval. Preserve a known-good baseline.
8. At the next relevant task, check whether the promoted lesson prevented recurrence. Reopen if evidence contradicts it. Archive stale lessons rather than erase provenance.

## Evidence and autonomy
Evidence ladder: hypothesis -> reproduced -> corrected locally -> independently verified -> repeated across projects. Do not promote merely because a single run passed. Shadow-run new agents or automation against the baseline before allowing writes. A reviewer independent of the implementation should check the acceptance criteria when available. Routine deterministic checks may run automatically; production publication, security policy, credentials and new external services remain explicitly approved. On repeated failure stop and escalate with logs and options rather than loop indefinitely.

## Review cadence
At each material defect, PR or release: short retrospective; no fabricated measurements. At milestones or after a second project: compare evidence and revise the shared backlog. No scheduled agent or data collection enabled by this document.
