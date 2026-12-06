# Chrome Web Store submission dossier — draft, not approved

Product: SecondHandScout. Version: 0.9.0. Single purpose: help shoppers compare an Amazon product with secondhand listings and estimated acquisition costs. Category candidate: Shopping. Short description: Find it used before you buy it new. Compare Amazon products with secondhand marketplaces.

The packaged Chromium smoke covers extension initialization and local draft persistence in a clean profile. Live marketplace access and release authorization require separate evidence.

The marketplace authorization list is empty in this build. Selected marketplaces can still show manually opened search links, including the eBay sold search. Opening a link sends the search criteria to that marketplace through normal browser navigation and does not request extension host access. Marketplace permission prompts, automated collection, cached listing results and the in-extension eBay sold sample require both packaged authorization and local user selection. Automated retrieval and matching are exercised with synthetic responses. A release that meets the automatic retrieval requirement needs documented access for at least one adapter.

## Permission justifications (manifest 0.9.0)
| Permission | Purpose / review |
|---|---|
| activeTab | Temporary access to user-selected page for extraction. Verify still necessary alongside optional host access. |
| scripting | Run packaged product/listing extractors in authorized pages. |
| storage | Keep preferences, product drafts, results, feedback and estimates locally. |
| sidePanel | Persistent comparison interface. |
| tabs | Observe Amazon navigation and identify active page; audit whether narrower access suffices. |
| https://www.amazon.com/* | Optional product identification and navigation tracking. |
| https://classifieds.ksl.com/* | Optional KSL search and rendered-page extraction. |
| https://www.facebook.com/* | Optional Marketplace search and rendered-page extraction; restrict scope in code, review policy. |
| https://*.craigslist.org/* | Optional regional Craigslist search and redirects. |
| https://www.craigslist.org/* | Optional redirect destination; audit redundancy with wildcard. |
| https://craigslist.org/* | Optional bare-domain redirect destination; audit redundancy with wildcard. |
| https://www.ebay.com/* | Optional listing and sold-price searches. |

## Data flow and draft disclosures
The extension reads Amazon product information when it has page access and keeps drafts, comparisons, preferences, cached results and feedback in Chrome's local storage. When a shopper opens a manual search link, the marketplace receives the query and any location filters included in that URL as part of ordinary browser navigation. The marketplace may use its own cookies on that page.

Where automated collection is enabled, direct listing requests omit credentials and the referrer. Listing thumbnails are a separate network path and still require review before retrieval is enabled. The current build has an empty retrieval allowlist. SecondHandScout has no developer backend, telemetry or external AI service.

The packaged Chromium smoke test verifies clean installation and the manual flow. The mocked browser fixture verifies the direct-fetch privacy options with synthetic listings. Marketplace requests and thumbnail behavior still require authorized live validation. See [the hosted manual-flow and package run](https://github.com/SongSword64/second-hand-scout/actions/runs/47578728685).

Privacy policy URL: pending reviewed and published policy. Dashboard Limited Use certification: pending owner review. Remote hosted code: no remote executable code intended; verify packaged code, fetch parsing, CSP and dependencies. Third-party data: CC BY 4.0 ZIP subset, see README. Software license undecided.

## Review checklist (blocking)
- [ ] Verify each permission against actual code and remove redundant/broad access.
- [ ] Review marketplace terms and authorization for automated requests; disable unsupported sources if necessary.
- [ ] Audit XSS, unsafe URLs, message boundaries, network and cookie behavior, storage retention/deletion.
- [ ] Test actual MV3 extension in Chrome, permissions and redirects, real marketplace failures and fallback.
- [ ] Publish accurate privacy policy and complete dashboard data disclosures.
- [ ] Verify trademark/asset rights and choose software license.
- [ ] Prepare screenshots, icons, listing copy, support contact and reviewer test instructions.
- [ ] Owner confirms 2FA, developer account and submission approval.
- [ ] Review current store policies and package; submit manually, no automatic store upload.

Official references: https://developer.chrome.com/docs/extensions/ai/build-with-ai ; https://developer.chrome.com/docs/webstore/program-policies/policies ; https://developer.chrome.com/docs/webstore/cws-dashboard-privacy .

## Readiness review — 2026-12-05 (proposed changes, not yet merged)
- Direct fetch now omits credentials and referrer; this does not authorize collection or guarantee authenticated results. Remote thumbnails and user-opened pages have separate network behavior. Fixture asserts direct fetch options; CI and live browser verification outstanding.
- Runtime ZIP packaging now includes icons/scout.svg and checks local script/image/stylesheet references. Build and clean install remain unverified.
- Meta states unauthorized automation violates its terms: https://about.fb.com/news/2021/04/how-we-combat-scraping/ . Craigslist explicitly restricts copying/collection and aggregation: https://www.craigslist.org/about/terms.of.use/en . eBay requires express permission for automated access: https://www.ebay.com/help/policies/member-behaviour-policies/user-agreement?id=4259 . KSL Classifieds terms: https://www.ksl.com/article/50077580/ksl-classifieds-terms-of-use ; general terms still require review. No source authorization established; user-opened collection is not inherently exempt.
- Release gate: before submission, document authorization for each automated adapter or disable both direct and rendered-page extraction for that source. Preserve manually opened search links and notebook as a possible reduced-scope release; review Amazon extraction separately. Do not represent this build as submission-ready.
- Initial CI checkout failed before testing (run 47566838375); exact Git revision must be independently retrievable. No unverified fallback checkout.
- Next security work: validate persisted/candidate URLs before display, restrict network destinations and redirects, minimize permissions, implement complete local reset with concurrent-write tests, verify no unrelated page reads and audit image requests. Draft privacy policy after scope decision; owner approves disclosure and release.
