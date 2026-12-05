"""Measure an atlas checkout served over HTTP using Chromium and Python Playwright.

Run against both checkouts with the same browser and server configuration.
Each sample uses a fresh browser context. Output is JSON Lines.
"""
import argparse
import json
import shutil
from statistics import median

from playwright.sync_api import sync_playwright


def sample(browser, url, mobile):
    context = browser.new_context(
        viewport={"width": 390 if mobile else 1440, "height": 844 if mobile else 900},
        is_mobile=mobile, has_touch=mobile,
    )
    try:
        page = context.new_page()
        diagnostics = []
        page.on("pageerror", lambda error: diagnostics.append(str(error)))
        page.on("requestfailed", lambda req: diagnostics.append([req.failure, req.url]))
        page.on("response", lambda res: diagnostics.append([res.status, res.url]) if res.status >= 400 else None)
        page.on("console", lambda msg: diagnostics.append([msg.type, msg.text]) if msg.type in ("warning", "error") else None)
        page.add_init_script("""performance.setResourceTimingBufferSize(1000);
          new MutationObserver(() => {
            if (!window.firstEvents && document.querySelector('#eventList [data-eid]'))
              window.firstEvents = performance.now();
          }).observe(document, {childList:true, subtree:true});""")
        page.goto(url, wait_until="domcontentloaded")
        page.locator('[data-atlas-ready="true"]').wait_for(timeout=90000)
        result = page.evaluate("""() => {
          const data = performance.getEntriesByType('resource').filter(r => r.name.includes('/data/'));
          const chapter = data.find(r => r.name.endsWith('/atlas-1497-1509.json'));
          return {first_events_ms: window.firstEvents,
            earlier_data_requests: data.filter(r => r.startTime < chapter.startTime).length,
            menu_height: document.querySelector('#mobileEventsToggle').offsetHeight};
        }""")
        field = page.locator("#jumpYear")
        field.fill("1692")
        field.press("Enter")
        page.wait_for_function("document.querySelector('#bigYear').textContent === '1692'")
        first_row = page.locator("#eventList [data-eid]").first.element_handle()
        result["filter_ms"] = page.evaluate("""async () => {
          const samples = [];
          for (let i = 0; i < 6; i++) {
            const start = performance.now();
            document.querySelector('#mapLayerEvents').click();
            await Promise.resolve();
            samples.push(performance.now() - start);
          }
          return samples.sort((a,b) => a-b)[3];
        }""")

        result["archive_row_retained"] = first_row.evaluate("e => e.isConnected")

        def activate(selector):
            control = page.locator(selector).first
            if mobile:
                control.tap()
            else:
                control.click()

        layer = 'label[for="mapLayerEvents"]'
        activate(layer)
        assert page.evaluate("atlasDensityAudit().qualifiedRecords") == 0
        activate(layer)
        density = page.evaluate("atlasDensityAudit()")
        assert density["eligibleKeys"] and density["eligibleKeys"] == density["groupedKeys"]
        # Leaflet's keyboard zoom keeps the same geographic center and selected year.
        page.locator("#map").focus()
        page.keyboard.press("+")
        page.wait_for_function("z => atlasDensityAudit().zoom > z", arg=density["zoom"])
        zoomed = page.evaluate("atlasDensityAudit()")
        assert zoomed["year"] == 1692 and zoomed["eligibleKeys"] == zoomed["groupedKeys"]
        if page.locator("#workspace").evaluate("e => e.classList.contains('sidebar-collapsed')"):
            activate("#mobileEventsToggle")
        activate('#eventList [data-eid="E6-GLENCOE-1692"]')
        activate('#dossierBody .major-story-enter')
        page.wait_for_function("document.querySelectorAll('.major-story-article .story-section').length === 9")
        activate('[data-story-return]')
        page.locator('.major-story-enter').first.wait_for()
        result["scan_ms"] = median(page.evaluate("""() => Array.from({length:5}, () => {
          const start = performance.now();
          AtlasPublicCopyGuard.scan(document.body);
          return performance.now() - start;
        })"""))
        assert page.evaluate("AtlasPublicCopyGuard.visibleWarnings().length") == 0
        result.update(mobile=mobile, diagnostics=diagnostics)
        return result
    finally:
        context.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("url")
    parser.add_argument("--rounds", type=int, default=3)
    parser.add_argument("--chromium", default=shutil.which("chromium"))
    args = parser.parse_args()
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(executable_path=args.chromium)
        for _ in range(args.rounds):
            for mobile in (False, True):
                print(json.dumps(sample(browser, args.url, mobile), ensure_ascii=False), flush=True)
        browser.close()
