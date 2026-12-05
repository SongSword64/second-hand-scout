# Outcome and learning measures

Purpose: measure whether the factory helps a person ship a useful, reliable extension with less rework, not maximize agent output. No targets or telemetry are enabled.

| Signal | Definition / interpretation |
|---|---|
| Outcome acceptance | User-confirmed acceptance against predeclared intent; record partial and rejected outcomes. |
| Human effort | Active human minutes and number of substantive corrections per accepted task, when measured. |
| Lead time | Elapsed intake-to-accepted result; distinguish waiting from execution. |
| Resource cost | Actual API/CI spend and run time when observable; unknown is not zero. |
| Escaped defect | Defect discovered after an acceptance gate, categorized by severity and test layer. |
| Recurrence | Same causal mechanism reappearing after a lesson was promoted; link evidence. |
| Verification coverage | Required evidence layers actually executed, not number of assertions. |
| Reuse | Shared component used successfully in independent project without bespoke repair. |
| User value | Qualitative usefulness and actual outcome; for SecondHandScout, verified relevant results and purchasing decisions, not raw listing volume. |

Compare similar tasks, disclose sample size and confounders; prefer medians/ranges and case narratives over composite scores. Avoid Goodhart effects: no optimizing test count, commits, agent hours, raw matches, or speed at expense of truth, privacy, usefulness or maintainability. Security and user constraints are guardrails, not tradeable scores. Keep missing data explicit. Do not add instrumentation without approval. Baseline: historical development reports claim 118 assertions and a mocked fixture; live validation remains outstanding. Initial CI failed before tests (see LESSONS). No measured human-effort or cost baseline yet.
