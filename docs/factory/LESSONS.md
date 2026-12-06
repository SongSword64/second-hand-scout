# Factory lesson register

Status vocabulary: observed, candidate, verified, promoted, superseded. Historical product reports are not independent live verification.

| ID | Trigger / lesson | Reusable control | Evidence / status |
|---|---|---|---|
| F001 | Amazon selector returned cart Subtotal: selector lists follow DOM order, not written priority. | Explicit priority sequence and negative fixtures; structured attributes first. | Historical v0.2 report; candidate. |
| F002 | Marketplace URL formats and redirect hosts differ. | Adapter contract tests using sanitized real examples; test redirect permission grant/denial; do not broaden host access unnecessarily. | KSL path and Craigslist redirect reports; candidate. |
| F003 | Closing popup lost search state; variants share pages. | Persistent side panel, keyed drafts, explicit refresh, navigation/migration regression. | Historical v0.4–0.7 reports; candidate. |
| F004 | Unknown distance or shipping obscures price. | Typed missing values and separate price/estimated total; never turn missing into zero; test uncertainty. | Historical v0.7–0.9 reports; candidate. |
| F005 | Direct HTML requests may not contain JS-rendered or authenticated listings. | Explicit unsupported/blocked status; user-opened page fallback; authorized access only; bounded retries. | v0.9 README; candidate. |
| F006 | Mocked browser passes cover behavior with synthetic data. | Record mocked Chromium, clean-profile MV3 installation, and authorized live integration as distinct evidence. Exercise permission and lifecycle cases independently. | [PR #10](https://github.com/SongSword64/second-hand-scout/pull/10) verified the packaged Chromium smoke test. Chrome DevTools MCP also installed the extension in isolated Chrome. Live marketplace access remains unverified. Controls verified in SecondHandScout. |
| F007 | The initial runner could not fetch the event SHA-256 object, so all tests were skipped. | Fetch the named event ref, verify that HEAD equals the event SHA before running code, and fail on mismatch. | [Initial failure](https://github.com/SongSword64/second-hand-scout/actions/runs/47566838375) and [passing hosted run](https://github.com/SongSword64/second-hand-scout/actions/runs/47574457346). The correction worked in SecondHandScout. The original runner-side cause remains unconfirmed. |
| F008 | Release ZIPs must include referenced assets and licensing notices. Windows separators initially failed manifest asset validation. | Allowlist runtime files, use forward slashes for ZIP member names, check referenced assets, verify the checksum and install in a clean profile. | [PR #10](https://github.com/SongSword64/second-hand-scout/pull/10) fixed Windows path handling. [PR #11](https://github.com/SongSword64/second-hand-scout/pull/11) passed hosted packaging and clean installation with the SVG included. Controls verified in SecondHandScout. |

Promotion requires reproducible evidence, a generic regression or explicit verification method, a second-project/canary check where appropriate and human review. Do not relabel candidates as verified solely on a retrospective claim.

| F009 | Post-merge review identified uncovered controller invariants. | Preserve observation start time, snapshot inputs, verify review pagination and require affirmative stop attestation in regression coverage. | PR #43 post-merge review and local synthetic regression suite. Candidate. |
