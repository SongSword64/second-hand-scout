# Factory lesson register

Status vocabulary: observed, candidate, verified, promoted, superseded. Historical product reports are not independent live verification.

| ID | Trigger / lesson | Reusable control | Evidence / status |
|---|---|---|---|
| F001 | Amazon selector returned cart Subtotal: selector lists follow DOM order, not written priority. | Explicit priority sequence and negative fixtures; structured attributes first. | Historical v0.2 report; candidate. |
| F002 | Marketplace URL formats and redirect hosts differ. | Adapter contract tests using sanitized real examples; test redirect permission grant/denial; do not broaden host access unnecessarily. | KSL path and Craigslist redirect reports; candidate. |
| F003 | Closing popup lost search state; variants share pages. | Persistent side panel, keyed drafts, explicit refresh, navigation/migration regression. | Historical v0.4–0.7 reports; candidate. |
| F004 | Unknown distance or shipping obscures price. | Typed missing values and separate price/estimated total; never turn missing into zero; test uncertainty. | Historical v0.7–0.9 reports; candidate. |
| F005 | Direct HTML requests may not contain JS-rendered or authenticated listings. | Explicit unsupported/blocked status; user-opened page fallback; authorized access only; bounded retries. | v0.9 README; candidate. |
| F006 | Mocked browser passes do not prove real extension or marketplace behavior. | Evidence ladder, clean-profile real MV3 tests, permission and lifecycle cases; explicit unrun gates. | test_browser.py and issue #1; observed. |
| F007 | Initial CI run failed during checkout: remote could not find event commit SHA after three attempts. All subsequent steps skipped. | Verify remote Git ref/checkout independently after API writes. Fail closed on revision mismatch; never silently check out latest branch instead. Investigate connector/API vs runner visibility; rerun exact revision only once reachable. | [Run 47566838375](https://github.com/SongSword64/second-hand-scout/actions/runs/47566838375), job 145820402390, 2026-12-05. Observed; cause not established; unresolved. |
| F008 | Public packaging risks exposing personal defaults, secrets or third-party data without notice. | Allowlisted runtime package, credential/privacy review, provenance and license notice, checksums; clean install. | v0.9 branded build and scripts/package.py; candidate, CI unverified. |

Promotion requires reproducible evidence, a generic regression or explicit verification method, a second-project/canary check where appropriate and human review. Do not relabel candidates as verified solely on a retrospective claim.
