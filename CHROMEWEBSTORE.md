# Chrome Web Store submission dossier — draft, not approved

**SecondHandScout 0.9.0** is a manual-search release candidate for owner review. Its purpose is to help shoppers open secondhand searches and save price comparisons. The proposed category is Shopping.

The packaged Chromium smoke covers extension initialization, local draft persistence, manual single-link and bulk tab creation, and an observed MV3 worker stop and restart in a clean, offline profile. It verifies that the panel restores saved data after restart and that bulk opening follows the saved marketplace selection without host grants. Live marketplace access and release authorization require separate evidence.

Amazon product extraction checks for a supported HTTPS product URL before requesting script injection. The injected function checks the actual document against the expected product before reading page content. The panel discards results when the active tab or product changes during the read.

Notebook and cached listing destinations are validated before display as links. Missing or invalid destinations appear as text. Product links use canonical Amazon URLs and marketplace listing links omit query parameters and fragments.

The marketplace authorization list is empty in this build. Selected marketplaces can still show manually opened search links, including the eBay sold search. Opening a link sends the search criteria to that marketplace through normal browser navigation and does not request extension host access. Marketplace permission prompts, automated collection, cached listing results and the in-extension eBay sold sample require both packaged authorization and local user selection. Automated retrieval and matching are exercised with synthetic responses. A release that meets the automatic retrieval requirement needs documented access for at least one adapter.

Manual search is available without Amazon host access. Choosing manual mode preserves separate Amazon drafts and pauses automatic import until an explicit import. An optional reference price is stored locally separately from notebook listing prices.

Search presets are mutually exclusive radio controls; editing the query selects Custom search. Amazon import labels reflect optional host access. Variant toggles precede the query and keep the detected attribute values.

## Permission justifications (manifest 0.9.0)
| Permission | Purpose / review |
|---|---|
| activeTab | Temporary page access after a toolbar click. The extractor checks that the active tab is a supported Amazon product before reading it. |
| scripting | Run the packaged Amazon extractor when the toolbar click or optional host grant allows it. |
| storage | Keep preferences, product drafts, results, feedback and estimates locally. |
| sidePanel | Persistent comparison interface. |
| tabs | Identify whether the active tab is an Amazon product before requesting site access or running extraction. Observe tab navigation while the panel is open. |
| https://www.amazon.com/* | Optional product identification and navigation tracking. |

The current manifest declares no marketplace host permissions. The manual-search build emphasizes normal search links, hides automated retrieval controls and explains that automatic matching awaits authorized marketplace access. Enabling an authorized retrieval adapter requires reviewing and explicitly approving the narrow optional host permissions it needs. User-clicked search links use ordinary browser navigation.

Where retrieval is enabled, an automatic comparison checks for existing access and skips the request if access is missing. A manual comparison may request access. If access is declined, the user can still open the site's normal search link.

The mocked browser fixture also holds both kinds of permission decision open while a marketplace selection changes. It verifies cancellation, no outgoing listing requests or tabs, and no stale denial status after the decision returns.

## Data flow and draft disclosures
The extension reads Amazon product information when it has page access and keeps drafts, comparisons, preferences, cached results and feedback in Chrome's local storage. When a shopper opens a manual search link, the marketplace receives the query and any location filters included in that URL as part of ordinary browser navigation. The marketplace may use its own cookies on that page.

Where automated collection is enabled, direct listing requests omit credentials and the referrer. Result cards do not load remote thumbnails. Optional visual matching requires user opt-in and explicitly approved image origins for both the Amazon reference and the listing source. Image requests omit credentials and the referrer, stop on redirects and cap the response body at 1 MiB. The current retrieval and image allowlists are empty. SecondHandScout has no developer backend, telemetry or external AI service.

The packaged Chromium smoke test verifies clean installation and the manual flow. The mocked browser fixture verifies the direct-fetch privacy options with synthetic listings. Marketplace requests and thumbnail behavior still require authorized live validation. See [the hosted manual-flow and package run](https://github.com/SongSword64/second-hand-scout/actions/runs/47578728685).

Privacy policy URL: pending reviewed and published policy. Dashboard Limited Use certification: pending owner review. Remote hosted code: no remote executable code intended; verify packaged code, fetch parsing, CSP and dependencies. The extension software is licensed under [MPL-2.0](LICENSE), and the third-party ZIP subset retains its separate CC BY 4.0 terms.

The package contains LICENSE, SOFTWARE-NOTICE.txt and DATA-NOTICE.txt. The data notice records the verified upstream CSV revision and checksum. All 31 included ZIP codes, city names and coordinate pairs matched that source. Branding and icon rights still require owner confirmation.

The release packager writes consistent line endings and archive metadata for runtime text while preserving PNG bytes. It stores the small runtime files without compression so different zlib versions produce the same archive bytes. CI compares packages built from LF and CRLF checkouts before uploading the checksummed ZIP.

Clear all local data deletes notebook entries, saved drafts, cached comparisons, preferences, feedback and distance overrides from the current Chrome profile. The extension retains only an anonymous reset marker to prevent older panels from restoring deleted data. Granted Chrome host permissions can be revoked through Chrome's extension settings.

Panels opening during a reset wait for deletion to finish before loading local data. An interrupted reset resumes on the next panel opening before any saved data is displayed. Stored bare-domain Amazon product links are normalized to the HTTPS www.amazon.com destination. Live extraction remains scoped to the approved HTTPS host.

## Draft reviewer walkthrough

1. Start Chrome with a clean profile. Install the review build and click the SecondHandScout toolbar icon to open its side panel.
2. Enter a product name, ZIP code and marketplace region. Select KSL Classifieds and clear eBay. Confirm the search links reflect the selection. Click a selected link to open the site's normal search. The panel asks for no marketplace host access in the manual search flow.
3. Enter a listing price and save a notebook entry. Close and reopen the panel and confirm that the entry and marketplace selections persist. Use **Clear all local data** to remove the example data, then reopen the panel to verify defaults.
4. For the optional Amazon path, open a supported Amazon product in the clean profile. Use **Refresh product / enable Amazon tracking** to request access to Amazon. Check that the permission dialog identifies only Amazon, and that manual entry remains available if access is declined. Revoke the grant in Chrome's extension settings. Native grant, denial, revocation, and live page extraction are outside the automated offline smoke.

## Draft privacy policy for the manual-search build

This text describes the current build with marketplace retrieval and image matching disabled. It is a draft for owner review.

### What SecondHandScout reads and saves

When Chrome allows access to an Amazon product tab, SecondHandScout reads product details such as its URL, title, identifier, displayed price, options and specifications. The local product draft can also contain the product image URL. This build does not fetch that image. SecondHandScout uses product details to build searches and help you compare costs. If you enable Amazon tracking, the extension can update the product when you navigate to another supported Amazon product tab while the side panel is open.

SecondHandScout saves information in the current Chrome profile. This includes your search drafts, selected marketplaces, ZIP code and region, comparison entries, cost settings and distance overrides. Older installations may also retain marketplace results and matching feedback from development builds. The extension does not send this local history to its developer.

### When information leaves Chrome

When you click a search link or **Open all searches**, Chrome opens the marketplace websites you selected. Each selected marketplace can receive the query and any location filters included in its search URL, plus information ordinarily sent during browser navigation such as your IP address or cookies for that site. The marketplace handles that visit under its own privacy policy. Purchases and marketplace accounts are handled on the marketplace itself.

If you choose **Copy diagnostics**, the extension copies the displayed product diagnostics to your clipboard. You can inspect that text before sharing it. This build has no developer backend, analytics, affiliate tracking or external AI service.

### Deleting data and changing access

Use **Clear all local data** in the side panel to remove saved drafts, preferences, comparison entries and any older cached results from this Chrome profile. If a reset is interrupted, opening the panel resumes it. Chrome stores a reset marker so an already-open panel cannot restore deleted data. The reset leaves browser history, site cookies and Chrome permission grants in place. To revoke optional Amazon access, use Chrome's extension settings.

Before publishing the policy, confirm the release operator and support contact, review the exact submitted package, complete the Developer Dashboard disclosure and publish a stable policy URL. If authorized retrieval, image matching or a backend is added, revise this text to describe the actual data transfers, recipients and retention before enabling the feature.

## Draft store listing for the manual-search build

**Short description** — Open secondhand marketplace searches and save manual price comparisons in a local notebook.

**Description** — Search secondhand marketplaces from the Chrome side panel. Use an Amazon product as your starting point or enter a search term yourself. Choose the marketplaces you want, then open a search link to browse that site. Save prices and estimated costs in the notebook to compare options before you buy. Purchases stay on the marketplace.

Candidate screenshots from the installed extension with synthetic entries and networking disabled. Review scope and branding before approving these assets for submission.

- [Choose marketplaces and open searches](docs/store-draft/manual-search.jpg)
- [Save a local price comparison](docs/store-draft/local-notebook.jpg)

## Review checklist (blocking)
- [ ] Verify each permission against actual code and remove redundant/broad access.
- [ ] Review marketplace terms and authorization for automated requests; disable unsupported sources if necessary.
- [ ] Audit XSS, unsafe URLs, message boundaries, network and cookie behavior, storage retention/deletion.
- [ ] Test actual MV3 extension in Chrome, permissions and redirects, real marketplace failures and fallback.
- [ ] Publish accurate privacy policy and complete dashboard data disclosures.
- [x] Record the owner's MPL-2.0 software license decision and include the license and notices in the package.
- [ ] Verify trademark and asset rights before distribution.
- [ ] Prepare screenshots, icons, listing copy, support contact and reviewer test instructions.
- [ ] Owner confirms 2FA, developer account and submission approval.
- [ ] Review current store policies and package; submit manually, no automatic store upload.

Official references: https://developer.chrome.com/docs/extensions/ai/build-with-ai ; https://developer.chrome.com/docs/webstore/program-policies/policies ; https://developer.chrome.com/docs/webstore/cws-dashboard-privacy .

## Retrieval constraints and prior verification
- Direct fetch omits credentials and referrer. The mocked Chromium fixture verifies those options. Remote thumbnails and user-opened pages have separate network behavior. Live marketplace authorization and verification remain open.
- Runtime ZIP packaging includes icons/scout.svg and checks local script/image/stylesheet references. Draft PR #17 passed the packaged installation smoke test in hosted Chromium.
- Meta states unauthorized automation violates its terms: https://about.fb.com/news/2021/04/how-we-combat-scraping/ . Craigslist explicitly restricts copying/collection and aggregation: https://www.craigslist.org/about/terms.of.use/en . eBay requires express permission for automated access: https://www.ebay.com/help/policies/member-behaviour-policies/user-agreement?id=4259 . KSL Classifieds terms: https://www.ksl.com/article/50077580/ksl-classifieds-terms-of-use ; general terms still require review. No source authorization established; user-opened collection is not inherently exempt.
- Release gate: before submission, document authorization for each automated adapter or disable both direct and rendered-page extraction for that source. Preserve manually opened search links and notebook as a possible reduced-scope release; review Amazon extraction separately. Do not represent this build as submission-ready.
- Initial CI checkout failed before testing (run 47566838375); exact Git revision must be independently retrievable. No unverified fallback checkout.
- Direct marketplace collection validates the requested adapter, HTTPS host and search path before fetching. It stops on redirects and offers the normal search link as a fallback. Direct Craigslist collection asks for the selected regional host only. Craigslist's automatic redirect behavior remains unverified and must be evaluated with an authorized endpoint before enabling retrieval.
- Direct collection cancels response bodies that exceed 12 MB of decoded bytes before sending HTML to the parser. Verify authorized endpoints and approved image origins before enabling those features. Finalize the privacy policy after the release scope is decided.
