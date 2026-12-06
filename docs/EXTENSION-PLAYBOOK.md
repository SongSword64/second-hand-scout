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

For reproducible isolated Codex testing, register the reviewed server version and start a fresh Codex session:

```text
codex mcp add chrome-devtools -- npx --yes chrome-devtools-mcp@1.15.0 --isolated --headless --categoryExtensions --no-usage-statistics --no-performance-crux
codex mcp get chrome-devtools
```

On Windows, Codex can also launch `node` with the absolute entry point of a verified local installation, avoiding a package download at startup. On December 5, 2026, the locally cached 1.15.0 server opened `about:blank` in an isolated headless session. A standalone stdio client without MCP roots can install only from a permitted directory such as the OS temp directory. Keep workspace access scoped when testing unpacked extensions.

Install the pinned fixture dependencies and run all local checks:

```text
python -m pip install playwright==1.58.0
python -m playwright install chromium
node test.cjs
python test_browser.py
python scripts/package.py
python test_chrome.py
```

The mocked fixture replaces marketplace responses and Chrome APIs. The packaged smoke uses a temporary Chromium profile and real extension APIs, with no marketplace traffic. Record live marketplace results separately and only test collection after verifying authorization.

For checkout incidents, save the failing run, event ref and expected object ID. Runs 47566838375 and 47568444578 failed before tests because checkout could not fetch the expected SHA-256 object by ID. A later local fetch of the PR merge ref and exact ID both resolved successfully. Fetch the event ref and fail before running code if the resolved commit differs from the event commit. A fresh successful hosted run is required to verify the fix.

Keep the adapter registry, packaged authorization and user preferences independent. Run the release package with its actual allowlist. Use fixture-only authorization to exercise the positive collection path, and hold fake responses open long enough to verify that deselection cancels both the active and sold requests. Record a blocked source as unavailable until its allowed endpoints, collection modes and terms are documented. Verify ZIP member names on Windows as well as Linux. Archive paths use forward slashes regardless of the build host.

When an extension offers manual search links and automated retrieval, exercise both with an empty retrieval allowlist. A user can open a selected search link without granting host permissions. With a mixed allowlist, verify that manual-only sources generate links and are excluded from requests, permission prompts and aggregated results.

Validate persisted destinations where they become clickable. Cover an allowed legacy record, a look-alike host, an embedded username, an unexpected path and a non-HTTPS scheme. Keep saved record details readable when their link is invalid.

Check the active tab URL before injection and the actual document URL before any DOM reads. An intervening navigation can invalidate the first check. Use an instrumented browser fixture for skipped injection and a document fixture that fails on any read when the URL no longer matches.

Test a full local-data reset with two panels open in one isolated profile. Serialize writes and reset across panels, and reject writes from panels initialized before the reset. Verify that cancelled resets preserve data, successful resets remove legacy keys, and a stale writer cannot restore deleted data.

Validate automated search destinations before fetching. Use manual redirect handling where the destination requires explicit approval, and test that the redirect response body is never read. Document canonical endpoints for authorized integrations that redirect. Keep user-clicked links available for ordinary browser navigation.

## Delivery pipeline
1. Intake: intent, resources, constraints, acceptance criteria; single purpose and data flow.
2. Design: review API compatibility, permissions, storage, threat model, accessibility, marketplace or other third-party terms.
3. Implement in small reviewable PRs; keep packaged MV3 code readable; avoid remote executable code.
4. Verify: unit regressions, mocked browser fixtures, real unpacked extension in clean Chrome, optional permissions granted/denied/revoked, worker restart, reload/migration, keyboard and contrast, performance, blocked network and missing data.
5. Report evidence: test scope, command, result, limitations, cost/time, residual risk. No invented results.
6. Package only runtime files; validate manifest and version, archive checksum and clean install. Tag v<manifest-version> after review.
7. Release gate: CHROMEWEBSTORE.md, privacy policy, asset rights, permission justification, third-party terms, screenshots, store account 2FA, human approval. Never auto-publish to Chrome Web Store.

References: https://developer.chrome.com/docs/extensions/develop/security-privacy/stay-secure ; https://developer.chrome.com/docs/webstore/program-policies/policies ; https://developer.chrome.com/docs/webstore/cws-dashboard-privacy .
