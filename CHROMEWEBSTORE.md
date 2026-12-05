# Chrome Web Store submission dossier — draft, not approved

Product: SecondHandScout. Version: 0.9.0. Single purpose: help shoppers compare an Amazon product with secondhand listings and estimated acquisition costs. Category candidate: Shopping. Short description: Find it used before you buy it new. Compare Amazon products with secondhand marketplaces.

The packaged Chromium smoke covers extension initialization and local draft persistence in a clean profile. Live marketplace access and release authorization require separate evidence.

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
Reads product page content/URL, product attributes and variants, prices, listing links/images, user-entered ZIP/radius and preferences. Stores comparison/cache/feedback data locally in Chrome. Sends search terms and location filters to selected marketplaces; direct requests and thumbnails may disclose IP, browser/network metadata and applicable session information to those sites. No developer backend, telemetry or LLM currently documented. Verify implementation, cookie behavior, retention and deletion before declaring dashboard categories. Data from marketplace pages must be limited to single purpose; no sale or unrelated use. Do not claim zero data sharing.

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
