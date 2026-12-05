# Chrome Extension Factory — incubation charter

Status: incubating in SecondHandScout; not a separate executable factory yet.

Intent: repeatedly deliver useful, safe, maintainable browser extensions with decreasing human rework and cost while increasing the quality of outcomes. Human owns intent and accountability. Agents earn autonomy through demonstrated reliability rather than volume of activity.

Resources: version-controlled project history, official Chrome guidance, Modern Web Guidance, Chrome DevTools MCP, CI logs, sanitized fixtures, test evidence, issues, and human feedback. Constraints: no hidden telemetry, no personal data in public learning artifacts, no bypassing access restrictions, no unapproved scope/permission expansion, no automatic store publishing, and no autonomous modification of evaluation or approval rules.

Architecture: shared factory (scaffold, portable standards, CI, packaging, security/permission checks, evaluation and learning schema); project overlay (purpose, adapters, settings, policies, product-specific tests); evidence store (versioned task records and lessons). Maintain explicit versions for shared components; projects adopt updates through reviewed PRs, not silent propagation. Keep project-specific code and rules out of the generic template.

## Migration plan
1. Incubate and verify the baseline in SecondHandScout.
2. Extract minimal MV3 side-panel starter, optional permission wrapper, storage migration helper, portable tests and package builder. Use mock adapters rather than retail integrations.
3. Create an independent template repository after licensing and owner approval; validate clean checkout and install on a new project.
4. Run a second extension through the pipeline and compare outcomes with the baseline.
5. Propose reusable improvements from actual evidence; apply through canary projects, versioned releases and opt-in adoption.

Start with PROTOCOL.md, LESSONS.md, METRICS.md and TASK-RECORD.md. The factory must also test itself: use synthetic known defects and a clean-room bootstrap test; verify both acceptance and deliberate failure paths.
