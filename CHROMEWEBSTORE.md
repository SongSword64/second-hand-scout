# Chrome Web Store submission dossier — draft, not approved

Product: SecondHandScout. Version: 0.9.0. Single purpose: help shoppers compare an Amazon product with secondhand listings and estimated acquisition costs. Category candidate: Shopping. Short description: Find it used before you buy it new. Compare Amazon products with secondhand marketplaces.

The packaged Chromium smoke covers extension initialization and local draft persistence in a clean profile. Live marketplace access and release authorization require separate evidence.

Amazon product extraction checks for a supported HTTPS product URL before requesting script injection. The injected function checks the actual document against the expected product before reading page content. The panel discards results when the active tab or product changes during the read.

Notebook and cached listing destinations are validated before display as links. Missing or invalid destinations appear as text. Product links use canonical Amazon URLs and marketplace listing links omit query parameters and fragments.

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

Where automated collection is enabled, direct listing requests omit credentials and the referrer. Result cards do not load remote thumbnails. Optional visual matching requires user opt-in and explicitly approved image origins for both the Amazon reference and the listing source. Image requests omit credentials and the referrer, stop on redirects and cap the response body at 1 MiB. The current retrieval and image allowlists are empty. SecondHandScout has no developer backend, telemetry or external AI service.

The packaged Chromium smoke test verifies clean installation and the manual flow. The mocked browser fixture verifies the direct-fetch privacy options with synthetic listings. Marketplace requests and thumbnail behavior still require authorized live validation. See [the hosted manual-flow and package run](https://github.com/SongSword64/second-hand-scout/actions/runs/47578728685).

Privacy policy URL: pending reviewed and published policy. Dashboard Limited Use certification: pending owner review. Remote hosted code: no remote executable code intended; verify packaged code, fetch parsing, CSP and dependencies. Third-party data: CC BY 4.0 ZIP subset, see README. Software license undecided.

Clear all local data deletes notebook entries, saved drafts, cached comparisons, preferences, feedback and distance overrides from the current Chrome profile. The extension retains only an anonymous reset marker to prevent older panels from restoring deleted data. Granted Chrome host permissions can be revoked through Chrome's extension settings.

Panels opening during a reset wait for deletion to finish before loading local data. An interrupted reset resumes on the next panel opening before any saved data is displayed. Stored bare-domain Amazon product links are normalized to the HTTPS www.amazon.com destination. Live extraction remains scoped to the approved HTTPS host.

## Draft reviewer walkthrough

1. Start Chrome with a clean profile. Install the review build and click the SecondHandScout toolbar icon to open its side panel.
2. Enter a product name, ZIP code and marketplace region. Select KSL Classifieds and clear eBay. Confirm the search links reflect the selection. Click a selected link to open the site's normal search. The panel asks for no marketplace host access in the manual search flow.
3. Enter a listing price and save a notebook entry. Close and reopen the panel and confirm that the entry and marketplace selections persist. Remove the test entry when finished.
4. Update this walkthrough for the final release candidate with each authorized retrieval path, its permissions and an approved way for reviewers to verify results. The current development package supports the manual flow with an empty retrieval allowlist.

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
- Direct fetch omits credentials and referrer. The mocked Chromium fixture verifies those options. Remote thumbnails and user-opened pages have separate network behavior. Live marketplace authorization and verification remain open.
- Runtime ZIP packaging includes icons/scout.svg and checks local script/image/stylesheet references. Draft PR #17 passed the packaged installation smoke test in hosted Chromium.
- Meta states unauthorized automation violates its terms: https://about.fb.com/news/2021/04/how-we-combat-scraping/ . Craigslist explicitly restricts copying/collection and aggregation: https://www.craigslist.org/about/terms.of.use/en . eBay requires express permission for automated access: https://www.ebay.com/help/policies/member-behaviour-policies/user-agreement?id=4259 . KSL Classifieds terms: https://www.ksl.com/article/50077580/ksl-classifieds-terms-of-use ; general terms still require review. No source authorization established; user-opened collection is not inherently exempt.
- Release gate: before submission, document authorization for each automated adapter or disable both direct and rendered-page extraction for that source. Preserve manually opened search links and notebook as a possible reduced-scope release; review Amazon extraction separately. Do not represent this build as submission-ready.
- Initial CI checkout failed before testing (run 47566838375); exact Git revision must be independently retrievable. No unverified fallback checkout.
- Direct marketplace collection validates the requested adapter, HTTPS host and search path before fetching. It stops on redirects and offers the normal search link as a fallback. Direct Craigslist collection asks for the selected regional host only. Craigslist's automatic redirect behavior remains unverified and must be evaluated with an authorized endpoint before enabling retrieval.
- Remaining security work includes minimizing permissions. Verify approved image origins and formats before enabling visual matching. Finalize the privacy policy after the release scope is decided.
