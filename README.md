# SecondHandScout v0.9.0

<img src="icons/scout-128.png" alt="SecondHandScout logo" width="96">

**Find it used before you buy it new.**

SecondHandScout opens secondhand marketplace searches and saves manual price comparisons in the Chrome side panel. The 0.9.0 manual-search candidate keeps automated listing retrieval and image matching disabled.

## Try the candidate

1. Extract the ZIP into a folder and open a clean Chrome profile.
2. Go to `chrome://extensions`, enable **Developer mode**, and use **Load unpacked** to select the folder containing `manifest.json`. To update an existing unpacked installation and retain its local data, keep the same folder and reload the extension.
3. Click the SecondHandScout toolbar icon. Enter a product yourself or open a supported Amazon product. With Chrome's permission, SecondHandScout can read product details as a starting point. **Refresh product / enable Amazon tracking** may request optional access to `https://www.amazon.com/*`.
4. Enter your ZIP code and marketplace region, set the radius, and select the marketplaces you want. Open a single link or use **Open all searches**. Chrome opens those pages only when you click, without granting marketplace access to the extension.
5. Record a listing price and any extras in the local notebook. Complete purchases directly on the marketplace.

Use **Clear all local data** to delete drafts, notebook entries, preferences, and any cached data from earlier builds. Use Chrome's extension settings to revoke optional Amazon access. See [the draft Store dossier](CHROMEWEBSTORE.md) for the candidate disclosure and reviewer walkthrough.

## Verification

Run `node test.cjs` and `python test_browser.py` for unit and mocked browser coverage. Synthetic authorization in the browser fixture exercises dormant retrieval logic. It does not enable retrieval in the package. Build with `python scripts/package.py`, compare LF/CRLF builds with `python scripts/test_package.py`, and run `python test_chrome.py` for the offline installed-extension smoke. Browser fixtures use Python Playwright and Chromium. The offline smoke does not exercise native permission prompts or live marketplace pages.

## Data attribution

`geo.js` uses a small subset of ZIP centroid coordinates from ReadyAPIs-com/curated-us-zips, https://github.com/ReadyAPIs-com/curated-us-zips (CC BY 4.0, https://creativecommons.org/licenses/by/4.0/). Coordinates were extracted from https://raw.githubusercontent.com/ReadyAPIs-com/curated-us-zips/f9eb7daabdade9b2a9f3cbc80327a5c152fc82d3/data/us-zips.csv; adapted into a small local lookup table, with city estimates averaged from the included centroids. No external geocoding requests. Not exact addresses, seller coordinates or a routing database.

## Project status and licensing

Experimental public development preview; not affiliated with Amazon, KSL, Meta, Craigslist or eBay. Marketplace access and terms can change. Use only where permitted and verify prices, condition, location, shipping and availability directly before purchasing. No Chrome Web Store release yet. The project software license has not yet been selected; public source availability does not itself grant general reuse rights. The third-party ZIP data retains its own CC BY 4.0 terms above, including attribution to Ready APIs and upstream SimpleMaps (https://simplemaps.com/data/us-zips).
