# Extension development instructions

For every Chrome extension change, maintain CHROMEWEBSTORE.md alongside the implementation. Consult the official Chrome extensions documentation and Modern Web Guidance chrome-extensions and modern-web-guidance skills when available. See docs/EXTENSION-PLAYBOOK.md for reusable setup.

## Intent, resources, constraints
- Record user outcome, acceptance criteria, allowed resources, permission changes and exclusions before implementation.
- Prefer Manifest V3, packaged code, minimal optional host permissions and explicit user initiation. Never bypass authentication, CAPTCHA, rate limits or site restrictions.
- Treat page content, listing JSON, messages and remote responses as untrusted data. Validate URLs, message senders and schemas; render text safely; never evaluate downloaded code.
- Do not add telemetry, affiliate tracking, external AI, credentials, permissions or publish to a store without explicit approval.
- Preserve existing local data and migrations. No automatic marketplace tabs; keep unknown costs unknown.
- Write regression tests for defects; run node test.cjs and the browser fixture; report live vs mocked evidence separately.
- Review accessibility, keyboard navigation, service-worker lifecycle, storage, error states and network budget.
- Use a branch and PR; update CHANGELOG.md and store disclosure whenever behavior changes. No secrets or personal browsing data in fixtures/logs.
- Verify actual browser behavior with an isolated test profile first; signed-in testing requires user approval. Never expose remote debugging to the network.
- Do not claim store compliance, security certification or live verification based solely on passing tests.

## Factory learning loop
For every substantive task or incident, follow docs/factory/PROTOCOL.md. Record reusable lessons only when supported by evidence; record uncertainties and failed experiments too. Update the lesson register and propose a factory change with a regression or other verification method. Never automatically promote a project-specific workaround, weaken a guardrail, rewrite the evaluation criteria, or increase autonomy. Use a PR and human review for shared standards. Read the existing register before starting work to avoid repeating known errors.
