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
            page = browser.new_page()
            errors = []
            page.on("pageerror", lambda error: errors.append(str(error)))
            page.goto(worker.url.rsplit("/", 1)[0] + "/popup.html")
            expect(page.locator("#status")).to_contain_text("Enter a product manually")
            expect(page.locator("#collectStatus")).to_contain_text("unavailable in this build")
            expect(page.locator("#collect")).to_be_disabled()
            expect(page.locator("#collectCurrent")).to_be_disabled()
            expect(page.locator("#all")).to_be_disabled()
            assert page.evaluate("async () => (await chrome.permissions.getAll()).origins.length") == 0
            page.locator("#query").fill("Fixture headphones")
            page.wait_for_function(
                "async () => (await chrome.storage.local.get('drafts')).drafts?.manual?.query === 'Fixture headphones'"
            )
            page.reload()
            expect(page.locator("#query")).to_have_value("Fixture headphones")
            assert not errors, errors
        finally:
            browser.close()
print("Packaged Chromium smoke passed: MV3 worker, panel initialization and local draft reload.")
