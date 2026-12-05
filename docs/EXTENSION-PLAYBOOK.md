# Reusable Chrome extension development playbook

Use this document and AGENTS.md as a starting point for future projects; replace project-specific rules. Official reference: https://developer.chrome.com/docs/extensions/ai/build-with-ai

## Local coding agent setup
Install Node.js and a current Chrome version. In a trusted terminal:
```sh
npx modern-web-guidance@latest install --choose
```
Select your agent and both chrome-extensions and modern-web-guidance. Review package provenance before execution; pin reviewed versions for repeatable automated environments. This interactive setup is local, not part of CI.

For Claude Code (project-scoped):
```sh
claude mcp add chrome-devtools --scope project -- npx chrome-devtools-mcp@latest --categoryExtensions
```
For Codex or another MCP client consult https://github.com/ChromeDevTools/chrome-devtools-mcp . Configure command npx, args -y, chrome-devtools-mcp@latest, --categoryExtensions. Prefer a dedicated test profile. For explicitly approved signed-in testing add --autoConnect, enable remote debugging at chrome://inspect/#remote-debugging, approve Chrome's session prompt, then disable when done. Do not connect a personal profile by default.

## Delivery pipeline
1. Intake: intent, resources, constraints, acceptance criteria; single purpose and data flow.
2. Design: review API compatibility, permissions, storage, threat model, accessibility, marketplace or other third-party terms.
3. Implement in small reviewable PRs; keep packaged MV3 code readable; avoid remote executable code.
4. Verify: unit regressions, mocked browser fixtures, real unpacked extension in clean Chrome, optional permissions granted/denied/revoked, worker restart, reload/migration, keyboard and contrast, performance, blocked network and missing data.
5. Report evidence: test scope, command, result, limitations, cost/time, residual risk. No invented results.
6. Package only runtime files; validate manifest and version, archive checksum and clean install. Tag v<manifest-version> after review.
7. Release gate: CHROMEWEBSTORE.md, privacy policy, asset rights, permission justification, third-party terms, screenshots, store account 2FA, human approval. Never auto-publish to Chrome Web Store.

References: https://developer.chrome.com/docs/extensions/develop/security-privacy/stay-secure ; https://developer.chrome.com/docs/webstore/program-policies/policies ; https://developer.chrome.com/docs/webstore/cws-dashboard-privacy .
