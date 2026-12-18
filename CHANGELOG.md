# Changelog

## 0.9.1
- Lead with manual marketplace searches and explain that automatic price matching awaits authorized access.
- Use accessible radio search presets, position variant options before the query, and label Amazon import according to access.
- Make manual searches explicit and independent of Amazon import, with a separate optional reference price.

## 0.9.0 manual-search release preparation
- Include the owner-approved MPL-2.0 software license and keep the geographic data notice separate.
- Align the extension description and setup guide with the manual-search candidate.
- Hide automated retrieval controls in builds without an authorized adapter.
- Make release ZIPs and checksum files independent of checkout line endings and compression libraries.
- Explain when an automatic comparison lacks host access and when a user declines manual access.
- Enforce the marketplace response size limit while reading the response, before parsing listing HTML.
- Remove marketplace host permissions from the build with no authorized retrieval adapters. Manual search links remain available.
- Resume interrupted local-data deletion before restoring any saved state.
- Stop passive listing thumbnail loads and restrict optional visual matching to approved image origins.
- Prevent panels opening during a local reset from restoring deleted data, and support legacy HTTPS Amazon product links in saved comparisons.
- Restrict automated marketplace requests to the selected adapter's search endpoints, request only the needed hosts, and stop on redirects.
- Add a confirmed reset for all extension data stored in the current Chrome profile.
- Check the active tab and document before reading an Amazon product.
- Validate saved product and marketplace listing links before making them clickable.
- Keep manually opened marketplace search links available independently of automated retrieval. Marketplace selections filter both.
- Gate marketplace links and collection on packaged authorization and user selection. Stop in-flight comparisons when the selection changes.
- Pin CI actions, verify checkout against the event commit, and smoke-test the runtime ZIP in isolated Chromium.
- Establish CI, runtime-only packaging, contribution and agent guidance, and store readiness checklist.

## 0.9.0
- Branded SecondHandScout development preview.
- Direct marketplace searches without automatic tabs; manual rendered-page fallback.
- Craigslist redirect permissions, Facebook price extraction, shipping-aware comparisons, price badges.
- Approximate regional distance, progressive relaxation, specification evidence, optional image matching, sold-price sample, local feedback and caching.
- Removed preset personal location; retained data attribution.
- 118 unit assertions and mocked Chromium fixture reported passing in initial release; live marketplace compatibility not established.

## 0.8 and earlier
- Amazon product tracking, structured identity and variants, saved drafts, side panel, marketplace comparison, eBay shipping, expanded ranking and estimated acquisition costs.
