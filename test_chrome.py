"""Smoke-test the packaged extension using real Chromium extension APIs."""
import json
import tempfile
from pathlib import Path
from zipfile import ZipFile

from playwright.sync_api import expect, sync_playwright

root = Path(__file__).resolve().parent
version = json.loads((root / "manifest.json").read_text(encoding="utf-8"))["version"]
with tempfile.TemporaryDirectory(prefix="second-hand-scout-") as directory:
    extension = Path(directory) / "extension"
    with ZipFile(root / "dist" / f"second-hand-scout-v{version}.zip") as archive:
        archive.extractall(extension)
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch_persistent_context(
            Path(directory) / "profile",
            channel="chromium",
            args=[f"--disable-extensions-except={extension}", f"--load-extension={extension}"],
        )
        try:
            worker = browser.service_workers[0] if browser.service_workers else browser.wait_for_event("serviceworker")
            assert worker.evaluate("chrome.runtime.getManifest().version") == version
            worker.evaluate("""() => chrome.storage.local.set({records: [
                {id:'valid', source:'Valid saved product', title:'Fixture', price:9, total:9,
                 url:'https://www.amazon.com/dp/B0CNY1YVDD?tracking=example#test'},
                {id:'invalid', source:'Invalid saved destination', title:'Fixture', price:9, total:9,
                 url:'https://www.amazon.com.example.com/dp/B0CNY1YVDD'},
            ]})""")
            page = browser.new_page()
            errors = []
            page.on("pageerror", lambda error: errors.append(str(error)))
            page.goto(worker.url.rsplit("/", 1)[0] + "/popup.html")
            expect(page.locator("#status")).to_contain_text("Enter a product manually")
            expect(page.get_by_role("link", name="Valid saved product")).to_have_attribute(
                "href", "https://www.amazon.com/dp/B0CNY1YVDD"
            )
            expect(page.get_by_text("Invalid saved destination")).to_be_visible()
            expect(page.get_by_role("link", name="Invalid saved destination")).to_have_count(0)
            expect(page.locator("#collectStatus")).to_contain_text("unavailable in this build")
            expect(page.locator("#collect")).to_be_disabled()
            expect(page.locator("#collectCurrent")).to_be_disabled()
            expect(page.locator("#all")).to_be_disabled()
            assert page.evaluate("async () => (await chrome.permissions.getAll()).origins.length") == 0
            page.locator("#query").fill("Fixture headphones")
            page.get_by_role("textbox", name="ZIP code").fill("84003")
            page.get_by_role("textbox", name="Marketplace region (advanced)").fill("saltlakecity")
            expect(page.locator("#sites").get_by_role("link")).to_have_count(5)
            expect(page.locator("#all")).to_be_enabled()
            expect(page.locator("#collect")).to_be_disabled()
            assert len(browser.pages) == 2
            selected = page.locator("#marketplaces")
            selected.get_by_role("checkbox", name="eBay", exact=True).uncheck()
            expect(page.locator("#sites").get_by_role("link", name="eBay", exact=False)).to_have_count(0)
            page.wait_for_function(
                """async () => {
                    const saved = await chrome.storage.local.get(['drafts', 'selectedMarkets']);
                    return saved.drafts?.manual?.query === 'Fixture headphones'
                        && saved.selectedMarkets?.includes('KSL') && !saved.selectedMarkets.includes('eBay');
                }"""
            )
            page.reload()
            expect(page.locator("#query")).to_have_value("Fixture headphones")
            expect(selected.get_by_role("checkbox", name="eBay", exact=True)).not_to_be_checked()
            expect(page.locator("#sites").get_by_role("link")).to_have_count(3)
            browser.route("https://classifieds.ksl.com/**", lambda route: route.fulfill(body="Synthetic search page"))
            link = page.locator("#sites").get_by_role("link", name="KSL Classifieds")
            expected_url = link.get_attribute("href")
            with browser.expect_page() as opened:
                link.click()
            opened.value.wait_for_url(expected_url)
            assert page.evaluate("async () => (await chrome.permissions.getAll()).origins.length") == 0
            other_panel = browser.new_page()
            other_panel.goto(page.url)
            expect(other_panel.locator("#query")).to_have_value("Fixture headphones")
            worker.evaluate("() => chrome.storage.local.set({legacyData: 'fixture'})")
            page.once("dialog", lambda dialog: dialog.dismiss())
            clear = page.get_by_role("button", name="Clear all local data")
            clear.click()
            assert worker.evaluate("async () => (await chrome.storage.local.get('legacyData')).legacyData") == "fixture"
            page.once("dialog", lambda dialog: dialog.accept())
            clear.click()
            expect(page.locator("#status")).to_contain_text("Local data cleared")
            expect(other_panel.locator("#status")).to_contain_text("Local data cleared")
            await_stale_write = "() => writeLocal({records:[{title:'Stale panel write'}]})"
            other_panel.evaluate(await_stale_write)
            assert worker.evaluate("async () => Object.keys(await chrome.storage.local.get(null))") == ["resetGeneration"]
            other_panel.reload()
            expect(other_panel.locator("#query")).to_have_value("")
            expect(other_panel.locator("#marketplaces").get_by_role("checkbox", name="eBay")).to_be_checked()
            assert not errors, errors
        finally:
            browser.close()
print("Packaged Chromium smoke passed: MV3 worker, persistent marketplace filters and manual navigation with retrieval disabled.")
