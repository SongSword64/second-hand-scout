# SecondHandScout v0.9.0

<img src="icons/scout-128.png" alt="SecondHandScout logo" width="96">

**Find it used before you buy it new.**

SecondHandScout is an experimental Chrome Manifest V3 extension for comparing Amazon products with secondhand marketplace listings. Local-only storage; no paid API, backend or LLM. Marketplace requests and displayed thumbnails still contact their original websites.

## Installation

1. Extract the release ZIP and replace the files in your existing unpacked extension directory (the directory containing `manifest.json`). Keep that directory to preserve Chrome's extension identity and existing local data.
2. Visit `chrome://extensions`, turn on Developer mode if needed, and reload SecondHandScout. For a new installation, use Load unpacked.
3. Open an Amazon product and click the toolbar icon. Use Refresh product to grant Amazon tracking access if needed.
4. Enter your ZIP, radius, and regional marketplace slug (e.g. `saltlakecity`); new installations have no preset ZIP or region. Existing preferences are retained when you reload the same unpacked directory.
5. Click Find best matches across marketplaces and grant the requested optional marketplace host access. Craigslist access includes regional, www and bare-domain hosts because searches redirect.
6. Open individual results using Show listing. The separate manual marketplace links and Open all searches still open tabs when explicitly clicked.

## Changes in v0.9

- Find best matches uses direct requests from the extension page; it never creates search tabs. Parses inert HTML and JSON already present in the response, without executing remote scripts. No CAPTCHA bypass, authentication bypass, or background crawler. Site-specific direct responses may be empty or blocked, especially Facebook; open a search manually and use Read results from an already-open marketplace page to read the rendered page. This fallback does not open a tab.
- Craigslist requests the wildcard and both bare and www hosts up front. Actual redirected host is used for extraction. Facebook price extraction uses dedicated price markup, standalone price lines, and embedded listing JSON (when present). Price and distance are independent. Multiple ambiguous prices remain unknown.
- Price badges: green negative percentage means less than Amazon; red positive percentage means more; neutral for equal cost. Prefer estimated acquisition-cost comparison, otherwise clearly mark price-only savings. Unknown eBay shipping prevents computing delivered savings. Estimates do not determine condition, authenticity or deal quality.
- Automatic distance uses a marketplace-reported miles-away value, or a small bundled offline ZIP/city centroid table covering 31 Wasatch Front ZIPs. Centroid distance is straight-line, not road distance, and can be substantially wrong. Same-city or unsupported locations remain unknown rather than defaulting to zero. Override with actual one-way driving miles. Marketplace location filters are not independently verified. Distances are saved per search ZIP and listing URL; legacy distance overrides are still recognized.
- Progressive search relaxation: original query, brand/type, similar type, and then without selected variation terms if needed; deduplicated and capped at five attempts per source. Only relax for clear empty-result evidence or readable but insufficiently matching titles; stop on blocked/unreadable responses. Each broadened listing shows the query used. Disable under Comparison settings.
- Specification evidence: compare explicit numeric capacity, memory, screen size and other supported unit tokens in titles with Amazon attributes. Penalizes conflicting mentions; not a full functional-equivalence check.
- Optional thumbnail comparison (off by default): grayscale 64-bit difference hash for up to five already-ranked listings per source. Similarity is a weak visual tie-breaker, not proof of identity. Cross-origin image access may prevent hashing; no images are uploaded to a third-party service. Does not retrieve listings absent from title-based search.
- Historical sold-price sample (on by default): one eBay sold-filter search, median of up to five readable dated sold listings with model/likely match. Display sample size; no inference from asking prices on active listings. Displayed sold price may differ from accepted offer. Excludes tax/shipping and is not an appraisal.
- Feedback: Useful match, Not relevant, Purchased labels stored locally per ASIN/listing. Helpful/irrelevant feedback affects future ranking for that same listing and product. No global learning or model training.
- Cache: 15 minutes per product and search signature (query, ZIP, radius, settings, variations and feedback). Refresh matches ignores cache. Failed/empty responses can be cached; use refresh to retry.
- Existing Amazon tracking, variation settings, manual notebook, eBay shipping, five-result expansion and cost preferences are retained. Old closeTabs preference is ignored. No new required Chrome permission; optional Craigslist access may need approval again.

## Tests

Run `node test.cjs`: 118 regression assertions (94 prior + 24 new). `node --check` validates all JS files. Optional `python test_browser.py` runs a Chromium fixture with mocked Chrome APIs and marketplace responses (requires Python Playwright and `/usr/bin/chromium`). It verifies four source cards, positive/negative savings badges, eBay shipping, sold sample, no automatic tab creation and cache reuse. Neither test validates live marketplace access or Chrome's actual permission prompts. Live tests are necessary before relying on the integrations.

## Data attribution

`geo.js` uses a small subset of ZIP centroid coordinates from ReadyAPIs-com/curated-us-zips, https://github.com/ReadyAPIs-com/curated-us-zips (CC BY 4.0, https://creativecommons.org/licenses/by/4.0/). Coordinates were extracted from https://raw.githubusercontent.com/ReadyAPIs-com/curated-us-zips/f9eb7daabdade9b2a9f3cbc80327a5c152fc82d3/data/us-zips.csv; adapted into a small local lookup table, with city estimates averaged from the included centroids. No external geocoding requests. Not exact addresses, seller coordinates or a routing database.

## Project status and licensing

Experimental public development preview; not affiliated with Amazon, KSL, Meta, Craigslist or eBay. Marketplace access and terms can change. Use only where permitted and verify prices, condition, location, shipping and availability directly before purchasing. No Chrome Web Store release yet. The project software license has not yet been selected; public source availability does not itself grant general reuse rights. The third-party ZIP data retains its own CC BY 4.0 terms above, including attribution to Ready APIs and upstream SimpleMaps (https://simplemaps.com/data/us-zips).
