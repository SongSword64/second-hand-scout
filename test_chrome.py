"""Smoke-test the packaged extension using real Chromium extension APIs."""
import json
import tempfile
from time import monotonic
from pathlib import Path
from zipfile import ZipFile

from playwright.sync_api import expect, sync_playwright


def wait_for_extension_state(page, predicate):
    """Poll using direct evaluation to preserve the packaged extension's CSP."""
    deadline = monotonic() + 10
    while monotonic() < deadline:
        if page.evaluate(predicate):
            return
        page.wait_for_timeout(25)
    raise AssertionError(f"Timed out waiting for extension state: {predicate}")


def check_worker_restart(browser, page, worker_url):
    """Observe a real MV3 worker stop and restart in the isolated profile."""
    session = browser.new_cdp_session(page)
    versions = {}

    def remember_versions(event):
        for version in event["versions"]:
            if version["scriptURL"] == worker_url:
                versions[version["versionId"]] = version["runningStatus"]

    def wait_for_status(status):
        deadline = monotonic() + 10
        while monotonic() < deadline:
            matches = [version_id for version_id, state in versions.items() if state == status]
            if matches:
                return matches[0]
            page.wait_for_timeout(25)
        raise AssertionError(f"Extension worker did not reach {status}: {versions}")

    try:
        session.on("ServiceWorker.workerVersionUpdated", remember_versions)
        session.send("ServiceWorker.enable")
        version_id = wait_for_status("running")
        session.send("ServiceWorker.stopWorker", {"versionId": version_id})
        wait_for_status("stopped")
        session.send("ServiceWorker.startWorker", {"scopeURL": worker_url.rsplit("/", 1)[0] + "/"})
        wait_for_status("running")
    finally:
        session.detach()

root = Path(__file__).resolve().parent
version = json.loads((root / "manifest.json").read_text(encoding="utf-8"))["version"]
with tempfile.TemporaryDirectory(prefix="second-hand-scout-") as directory:
    extension = Path(directory) / "extension"
    with ZipFile(root / "dist" / f"second-hand-scout-v{version}.zip") as archive:
        assert archive.read("LICENSE").startswith(b"Mozilla Public License Version 2.0\n")
        assert b"mozilla.org/MPL/2.0/" in archive.read("SOFTWARE-NOTICE.txt")
        assert b"creativecommons.org/licenses/by/4.0/" in archive.read("DATA-NOTICE.txt")
        archive.extractall(extension)
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch_persistent_context(
            Path(directory) / "profile",
            channel="chromium",
            args=[
                f"--disable-extensions-except={extension}", f"--load-extension={extension}",
                "--host-resolver-rules=MAP * ~NOTFOUND",
            ],
        )
        try:
            browser.set_offline(True)
            worker = browser.service_workers[0] if browser.service_workers else browser.wait_for_event("serviceworker")
            assert worker.evaluate("chrome.runtime.getManifest().version") == version
            assert worker.evaluate("chrome.runtime.getManifest().optional_host_permissions") == ["https://www.amazon.com/*"]
            assert worker.evaluate("chrome.runtime.getManifest().host_permissions ?? []") == []
            worker.evaluate("""() => chrome.storage.local.set({records: [
                {id:'valid', source:'Valid saved product', title:'Fixture', price:9, total:9,
                 url:'https://amazon.com/dp/B0CNY1YVDD?tracking=example#test'},
                {id:'invalid', source:'Invalid saved destination', title:'Fixture', price:9, total:9,
                 url:'https://www.amazon.com.example.com/dp/B0CNY1YVDD'},
            ]})""")
            page = browser.new_page()
            errors = []
            page.on("pageerror", lambda error: errors.append(str(error)))
            page.goto(worker.url.rsplit("/", 1)[0] + "/popup.html")
            expect(page.locator("#status")).to_contain_text("Enter a product manually")
            assert page.evaluate("() => releaseMarkets.length === 0 && Object.keys(imageOrigins).length === 0")
            expect(page.get_by_role("link", name="Valid saved product")).to_have_attribute(
                "href", "https://www.amazon.com/dp/B0CNY1YVDD"
            )
            expect(page.get_by_text("Invalid saved destination")).to_be_visible()
            expect(page.get_by_role("link", name="Invalid saved destination")).to_have_count(0)
            expect(page.locator("#collectStatus")).to_contain_text("Automatic price matching is not enabled")
            expect(page.get_by_role("heading", name="Search secondhand marketplaces")).to_be_visible()
            expect(page.locator("#listingRetrieval")).to_be_hidden()
            expect(page.locator("#clearCandidates")).to_be_hidden()
            expect(page.get_by_role("heading", name="Comparable listings")).to_have_count(0)
            expect(page.get_by_role("heading", name="Price comparison notebook")).to_be_visible()
            expect(page.locator("#collect")).to_be_disabled()
            expect(page.locator("#collectCurrent")).to_be_disabled()
            assert page.locator("#imageMatch").locator("..").evaluate("(label) => label.hidden")
            expect(page.locator("#all")).to_be_disabled()
            assert page.evaluate("async () => (await chrome.permissions.getAll()).origins.length") == 0
            page.get_by_role("button", name="Start manual search (no Amazon access needed)").click()
            page.locator("#query").fill("Fixture headphones")
            page.locator("#referencePrice").fill("125")
            page.get_by_role("textbox", name="ZIP code").fill("84003")
            page.get_by_role("textbox", name="Marketplace region (advanced)").fill("saltlakecity")
            expect(page.locator("#sites").get_by_role("link")).to_have_count(5)
            expect(page.locator("#all")).to_be_enabled()
            expect(page.locator("#collect")).to_be_disabled()
            assert len(browser.pages) == 2
            selected = page.locator("#marketplaces")
            selected.get_by_role("checkbox", name="eBay", exact=True).uncheck()
            expect(page.locator("#sites").get_by_role("link", name="eBay", exact=False)).to_have_count(0)
            wait_for_extension_state(
                page,
                """async () => {
                    const saved = await chrome.storage.local.get(['drafts', 'selectedMarkets']);
                    return saved.drafts?.manual?.query === 'Fixture headphones'
                        && saved.selectedMarkets?.includes('KSL') && !saved.selectedMarkets.includes('eBay');
                }"""
            )
            check_worker_restart(browser, page, worker.url)
            page.reload()
            expect(page.locator("#query")).to_have_value("Fixture headphones")
            expect(page.locator("#referencePrice")).to_have_value("125")
            expect(selected.get_by_role("checkbox", name="eBay", exact=True)).not_to_be_checked()
            expect(page.locator("#sites").get_by_role("link")).to_have_count(3)
            assert len(browser.pages) == 2
            page.evaluate("""() => {
                const create = chrome.tabs.create.bind(chrome.tabs);
                window.openedSearches = [];
                chrome.tabs.create = async options => {
                    const tab = await create(options);
                    window.openedSearches.push({id:tab.id,url:options.url,active:tab.active});
                    return tab;
                };
            }""")
            link = page.locator("#sites").get_by_role("link", name="KSL Classifieds")
            expected_url = link.get_attribute("href")
            with browser.expect_page() as opened:
                link.click()
            wait_for_extension_state(page, "() => window.openedSearches.length === 1")
            assert page.evaluate("window.openedSearches[0].url") == expected_url
            opened.value.close()
            existing_tabs = {tab["id"] for tab in page.evaluate("() => chrome.tabs.query({})")}
            expected_urls = page.locator("#sites a").evaluate_all("links => links.map(link => link.href)")
            page.get_by_role("button", name="Open all searches").click()
            wait_for_extension_state(page, "() => window.openedSearches.length === 4")
            searches = page.evaluate("window.openedSearches.slice(1)")
            assert sorted(tab["url"] for tab in searches) == sorted(expected_urls)
            assert all(not tab["active"] for tab in searches)
            search_ids = {tab["id"] for tab in searches}
            assert {tab["id"] for tab in page.evaluate("() => chrome.tabs.query({})")} - existing_tabs == search_ids
            page.evaluate("(ids) => chrome.tabs.remove(ids)", list(search_ids))
            assert page.evaluate("async () => (await chrome.permissions.getAll()).origins.length") == 0
            other_panel = browser.new_page()
            other_panel.goto(page.url)
            expect(other_panel.locator("#query")).to_have_value("Fixture headphones")
            page.evaluate("() => chrome.storage.local.set({legacyData: 'fixture'})")
            page.once("dialog", lambda dialog: dialog.dismiss())
            clear = page.get_by_role("button", name="Clear all local data")
            clear.click()
            assert page.evaluate("async () => (await chrome.storage.local.get('legacyData')).legacyData") == "fixture"
            page.evaluate("""() => {
                const remove = chrome.storage.local.remove.bind(chrome.storage.local);
                chrome.storage.local.remove = async keys => {
                    chrome.storage.local.remove = remove;
                    await new Promise(resolve => { window.finishReset = resolve; });
                    return remove(keys);
                };
            }""")
            page.once("dialog", lambda dialog: dialog.accept())
            clear.click()
            wait_for_extension_state(page, "() => typeof window.finishReset === 'function'")
            assert page.evaluate("""async () => {
                const saved = await chrome.storage.local.get(null);
                return Boolean(saved.resetGeneration) && saved.legacyData === 'fixture';
            }""")
            opening_panel = browser.new_page()
            opening_panel.goto(page.url)
            wait_for_extension_state(opening_panel, """async () => (await navigator.locks.query()).pending
                .some(lock => lock.name === 'second-hand-scout-storage')""")
            expect(opening_panel.locator("#status")).to_contain_text("Reading current page")
            page.evaluate("window.finishReset()")
            expect(page.locator("#status")).to_contain_text("Local data cleared")
            expect(other_panel.locator("#status")).to_contain_text("Local data cleared")
            assert page.locator("main > [hidden]").evaluate_all(
                "elements => elements.length > 0 && elements.every(element => getComputedStyle(element).display === 'none')"
            )
            page.keyboard.press("Tab")
            assert page.evaluate("!document.activeElement.closest('main > [hidden]')")
            await_stale_write = "() => writeLocal({records:[{title:'Stale panel write'}]})"
            other_panel.evaluate(await_stale_write)
            expect(opening_panel.locator("#query")).to_have_value("")
            expect(opening_panel.locator("#records .record")).to_have_count(0)
            expect(opening_panel.locator("#marketplaces").get_by_role("checkbox", name="eBay")).to_be_checked()
            opening_panel.locator("#query").fill("Fresh draft")
            wait_for_extension_state(opening_panel, """async () => {
                const saved = await chrome.storage.local.get(null);
                return saved.drafts?.manual?.query === 'Fresh draft' && !('legacyData' in saved) && !('records' in saved);
            }""")
            other_panel.reload()
            expect(other_panel.locator("#query")).to_have_value("Fresh draft")
            expect(other_panel.locator("#marketplaces").get_by_role("checkbox", name="eBay")).to_be_checked()
            other_panel.evaluate("() => { chrome.storage.local.remove = async () => { throw Error('Fixture interrupted reset'); }; }")
            other_panel.once("dialog", lambda dialog: dialog.accept())
            other_panel.get_by_role("button", name="Clear all local data").click()
            expect(other_panel.locator("#status")).to_contain_text("Could not finish clearing")
            assert page.evaluate("""async () => {
                const saved = await chrome.storage.local.get(null);
                return saved.resetPending === true && saved.drafts?.manual?.query === 'Fresh draft';
            }""")
            expect(opening_panel.locator("#status")).to_contain_text("Local data reset started")
            opening_panel.evaluate("() => writeLocal({records:[{title:'Late writer'}]})")
            recovery_panel = browser.new_page()
            recovery_panel.goto(page.url)
            expect(recovery_panel.locator("#status")).to_contain_text("Enter a product manually")
            expect(recovery_panel.locator("#query")).to_have_value("")
            expect(opening_panel.locator("#status")).to_contain_text("Local data cleared")
            assert page.evaluate("""async () => {
                const saved = await chrome.storage.local.get(null);
                return !saved.resetPending && !saved.records && !saved.drafts?.manual?.query;
            }""")
            assert not errors, errors
        finally:
            browser.close()
print("Packaged Chromium smoke passed: MV3 worker restart, persistent filters and manual navigation with retrieval disabled.")
