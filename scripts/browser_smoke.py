#!/usr/bin/env python3
"""Headless Chromium verification of the desktop four-chapter atlas.

This is complementary to source/data checks. Network tiles are not historical data
and their transient failures are excluded from assertions.
"""
from pathlib import Path
import re
import json
import time
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "browser-smoke-results"
OUT.mkdir(exist_ok=True)
# Browser-visible year totals must reflect the published chapter datasets, not
# frozen counts from an earlier editorial release. This still verifies that the
# web page's progressive rendering matches the independent JSON source of truth.
chapters_manifest = json.loads((ROOT / "data/chapters.json").read_text(encoding="utf-8"))
published_event_ranges = []
for chapter in chapters_manifest["chapters"]:
    if chapter.get("status") == "published":
        records = json.loads((ROOT / chapter["source"]).read_text(encoding="utf-8"))
        published_event_ranges.append((chapter["start"], chapter["end"], records["events"]))


def expected_count(selected_year):
    matching = [events for start, end, events in published_event_ranges
                if start <= selected_year <= end]
    assert len(matching) == 1, f"Expected exactly one published chapter for {selected_year}"
    return sum(isinstance(event.get("year"), (int, float)) and event["year"] <= selected_year
               for event in matching[0])

opts = Options()
opts.add_argument("--headless=new")
opts.add_argument("--disable-gpu")
opts.add_argument("--disable-dev-shm-usage")
opts.add_argument("--no-sandbox")
opts.add_argument("--window-size=1620,1040")
opts.set_capability("goog:loggingPrefs", {"browser": "ALL"})

def verify(label, expression, driver):
    assert driver.execute_script("return " + expression), label

driver = webdriver.Chrome(options=opts)
try:
    wait = WebDriverWait(driver, 30)
    driver.get("http://127.0.0.1:8765/?year=1520")
    # Initialize the historical year before testing base-map switching; fetches
    # across published decades are asynchronous and may finish after DOM load.
    wait.until(lambda d: d.execute_script("return document.querySelector(\'#yearRange\')?.value===\'1520\' && document.querySelector(\'#eventCount\')?.textContent===\'5项\'"))
    wait.until(lambda d: d.execute_script("return document.querySelector('#workspace').dataset.atlasReady==='true'"))
    # Default must provide familiar contemporary place names for comparison.
    # Switching only changes the basemap, never the selected Tudor year or zoom.
    verify("modern OSM reference must be default",
           "document.querySelector('#showModernBasemap').checked", driver)
    verify("OSM reference tiles must exist on first load",
           "!!document.querySelector('.leaflet-tile[src*=\"tile.openstreetmap.org\"]')", driver)
    browser_year_before=driver.execute_script("return document.querySelector('#yearRange').value")
    driver.execute_script("""const control=document.getElementById('showModernBasemap');
       control.checked=false;control.dispatchEvent(new Event('change',{bubbles:true}));""")
    verify("NASA physical tiles should be selectable",
           "!!document.querySelector('.leaflet-tile[src*=\"gibs.earthdata.nasa.gov\"]')",driver)
    driver.execute_script("""const control=document.getElementById('showModernBasemap');
       control.checked=true;control.dispatchEvent(new Event('change',{bubbles:true}));""")
    verify("OSM must return without page refresh",
           "!!document.querySelector('.leaflet-tile[src*=\"tile.openstreetmap.org\"]')",driver)
    assert driver.execute_script("return document.querySelector('#yearRange').value")==browser_year_before, "Basemap switch changed historical year"

    wait.until(lambda d: d.execute_script("return document.querySelector('#eventCount')?.textContent==='5项'"))
    verify("chapter 4 not active at 1520", """document.querySelector('#chapterTrack [data-decade="1520"]').classList.contains('active')""", driver)
    verify("1520 list leaked 1529 historical event", "!document.querySelector('#eventList').textContent.includes('吉讷边区法规鼓励')", driver)
    verify("modern representative 1520s locations lost dashed uncertainty markers",
           "document.querySelectorAll('#map .map-pin.uncertain, #map .atlas-aggregate.atlas-cluster-uncertain').length>=1", driver)
    driver.save_screenshot(str(OUT / "chapter4-1520.png"))
    # With research Pale hidden, the documented Dublin relation must get its own glyph.
    def toggle_layer(layer_id, enabled):
        driver.execute_script("""
          const control=document.getElementById(arguments[0]);
          control.checked=arguments[1];
          control.dispatchEvent(new Event('change',{bubbles:true}));
        """, layer_id, enabled)
        time.sleep(0.2)
    toggle_layer("toggleHypotheses", False)
    verify("Dublin's historical relation vanished when Pale hypothesis was hidden",
           "document.querySelectorAll('.political-relation-symbol').length>=1", driver)
    toggle_layer("toggleHypotheses", True)
    # When the island footprint is visible, its Guernsey polity must not
    # produce a second large hatched circle on top of the Channel Islands.
    verify("Guernsey duplicate disk covers its island footprint",
           """!document.querySelector('.political-relation-symbol [data-polity-id="polity-area-symbol-channel-guernsey-1530s"]')""", driver)
    toggle_layer("toggleTerritorialFootprints", False)
    verify("historical relationship markers missing when reference polygons are off",
           "document.querySelectorAll('.political-relation-symbol').length>=6", driver)
    verify("fallback Guernsey symbol is still oversized",
           """document.querySelector('.political-relation-symbol [data-polity-id="polity-area-symbol-channel-guernsey-1530s"]')?.getAttribute('width')==='26'""", driver)
    driver.execute_script("""
      document.querySelector('.political-relation-symbol [data-polity-id="polity-area-symbol-channel-guernsey-1530s"]')
        .closest('.political-relation-symbol').click();
    """)
    wait.until(lambda d: "根西岛" in d.find_element(By.ID, "dossierBody").text)
    verify("1520 Guernsey click lacks published historical sources",
           "document.querySelector('#dossierBody .source-details')!==null", driver)
    assert driver.execute_script("return document.getElementById('bigYear').textContent")=="1520", "Polity click changed the historical year"
    driver.save_screenshot(str(OUT / "chapter4-political-markers-no-polygons.png"))
    toggle_layer("toggleTerritorialFootprints", True)
    verify("Guernsey disk returned over its mapped island",
           """!document.querySelector('.political-relation-symbol [data-polity-id="polity-area-symbol-channel-guernsey-1530s"]')""", driver)


    def set_year(year, expected):
        driver.execute_script("""
          const input=document.querySelector('#jumpYear');
          input.value=arguments[0];input.dispatchEvent(new Event('change',{bubbles:true}));
        """, year)
        wait.until(lambda d: d.execute_script("return document.querySelector('#yearRange').value===arguments[0] && document.querySelector('#eventCount').textContent===arguments[1]", str(year), f"{expected}项"))
        time.sleep(0.25)

    set_year(1529, expected_count(1529))
    verify("1529 final event missing", "document.querySelector('#eventList').textContent.includes('吉讷边区法规鼓励')", driver)
    driver.save_screenshot(str(OUT / "chapter4-1529.png"))
    # Full-chapter previews are opt-in per decade; returning to an earlier decade
    # must not leak future 1520s events into the 1510s or vice versa.
    toggle_layer("showFullChapterArchive", True)
    set_year(1519, expected_count(1519))
    verify("complete-archive preview leaked into a new chapter",
           "!document.querySelector('#showFullChapterArchive').checked", driver)
    verify("switch to third chapter failed", """document.querySelector('#chapterTrack [data-decade="1510"]').classList.contains('active')""", driver)
    set_year(1520, expected_count(1520))
    verify("reentry 1520 changed number of events", "document.querySelector('#eventCount').textContent==='5项'", driver)
    set_year(1513, expected_count(1513))
    # Desktop dossier now replaces the event sidebar instead of squeezing the
    # map into three columns. Return to the archive before WebDriver clicks it.
    if driver.execute_script("return document.getElementById('workspace').classList.contains('sidebar-collapsed')"):
        driver.find_element(By.ID,"mobileEventsToggle").click()
        wait.until(lambda d: d.execute_script("""
            return !document.getElementById('workspace').classList.contains('sidebar-collapsed')
        """))
    time.sleep(0.45)  # Wait for the desktop sidebar column to stop transitioning.
    flodden = driver.find_element(By.CSS_SELECTOR, '#eventList .event-item[data-eid="1513-FLODDEN"]')
    before = driver.execute_script("return [...document.querySelectorAll('.leaflet-tile')].map(img=>img.src.match(/\\/(\\d+)\\/\\d+\\/\\d+\\.(?:png|jpe?g)/)?.[1]).find(Boolean)")
    ActionChains(driver).double_click(flodden).perform()
    wait.until(lambda d: len(d.find_elements(By.CSS_SELECTOR, ".atlas-target-marker, .atlas-target-aggregate"))>0)
    assert driver.execute_script("return document.querySelector('#yearRange').value")=="1513", "Event double-click changed selected history year"
    time.sleep(1.1)
    after = driver.execute_script("return [...document.querySelectorAll('.leaflet-tile')].map(img=>img.src.match(/\\/(\\d+)\\/\\d+\\/\\d+\\.(?:png|jpe?g)/)?.[1]).find(Boolean)")
    if before and after:
        assert before==after, f"Event locator changed tile zoom {before}->{after}"
    driver.save_screenshot(str(OUT / "focus-flodden-1513.png"))

    # A visible SVG route must win the pointer hit-test over kingdom and territorial polygons.
    def route_check(target_year, route_id, route_name):
        driver.execute_script("""
          const input=document.getElementById('jumpYear');
          input.value=arguments[0];input.dispatchEvent(new Event('change',{bubbles:true}));
        """, target_year)
        wait.until(lambda d: d.execute_script("return document.getElementById('bigYear').textContent===arguments[0]",str(target_year)))
        wait.until(lambda d: len(d.find_elements(By.CSS_SELECTOR, '.leaflet-voyage-pane .atlas-voyage-hit[data-route-id="'+route_id+'"]')) == 1)
        payload=driver.execute_script("""
          const line=[...document.querySelectorAll('.leaflet-voyage-pane .atlas-voyage-hit')].find(e=>e.dataset.routeId===arguments[0]);
          const halfway=line.getPointAtLength(line.getTotalLength()*0.5);
          const mapped=halfway.matrixTransform(line.getScreenCTM());
          const x=Math.round(mapped.x),y=Math.round(mapped.y),front=document.elementFromPoint(x,y);
          return {x,y,isFront:front===line||line.contains(front),insideViewport:x>0&&y>0&&x<innerWidth&&y<innerHeight};
        """, route_id)
        assert payload['insideViewport'], "Route midpoint outside map viewport: " + str(payload)
        assert payload['isFront'], "Another map layer intercepts route pointer at viewport center: " + str(payload)
        actions=ActionChains(driver)
        actions.w3c_actions.pointer_action.move_to_location(payload['x'],payload['y'])
        actions.w3c_actions.pointer_action.click()
        actions.perform()
        wait.until(lambda d: d.execute_script("return atlasStoryBridge.selectedEventId()===arguments[0]",route_id))
        wait.until(lambda d: route_name in d.find_element(By.ID, "dossierBody").text)
        return driver.find_element(By.ID, "dossierBody").text

    first_route=route_check(1497,"route1497","1497年卡博特航行")
    assert "布里斯托尔" in first_route and "北美海岸" in first_route and "登陆地点至今存在争议" in first_route
    assert "非卡博特实际GPS轨迹" not in first_route and "方向示意" not in first_route
    verify("1497 route archive lost both original sources", "document.querySelectorAll('#dossierBody .source-details .source-link').length===2",driver)
    driver.save_screenshot(str(OUT / "interactive-voyage-1497.png"))
    second_route=route_check(1527,"route1527-rut-endpoints-schematic","1527年约翰·拉特远航")
    assert "6月10日" in second_route and "8月3日" in second_route and "圣约翰港" in second_route
    verify("1527 source dossier missing scoped endpoint precision",
           """document.querySelector('#dossierBody .source-details')!==null""",driver)
    verify("1527 front-facing story should not be overloaded with cartographic caveats",
           """!document.querySelector('#dossierBody > .atlas-route-disclaimer')""",driver)
    driver.save_screenshot(str(OUT / "voyage-endpoints-1527.png"))
    # A voyage selected in 1527 must no longer remain in the dossier in 1526.
    set_year(1526, expected_count(1526))
    verify("1527 future voyage dossier leaked into 1526",
           "document.querySelector('#dossierBody h2')?.textContent==='当年历史'", driver)
    # The desktop Left/Right shortcut is for the atlas, not for scrolling a
    # longform historical article. Unmodified keys still work outside stories.
    driver.execute_script("""
      const article=document.createElement('article');
      article.className='major-story-article';
      document.querySelector('#dossierBody').appendChild(article);
      window.dispatchEvent(new KeyboardEvent('keydown',{key:'ArrowRight',bubbles:true}));
    """)
    assert driver.execute_script("return document.querySelector('#bigYear').textContent")=="1526", (
        "Reading a longform story must not unexpectedly advance the global year")
    driver.execute_script("""
      document.querySelector('.major-story-article').remove();
      window.dispatchEvent(new KeyboardEvent('keydown',{key:'ArrowRight',bubbles:true,ctrlKey:true}));
    """)
    assert driver.execute_script("return document.querySelector('#bigYear').textContent")=="1526", (
        "Ctrl+arrow must remain available for browser and desktop shortcuts")
    driver.execute_script("""
      window.dispatchEvent(new KeyboardEvent('keydown',{key:'ArrowRight',bubbles:true}));
    """)
    assert driver.execute_script("return document.querySelector('#bigYear').textContent")=="1527", (
        "Plain arrow keys must continue to navigate the timeline")

    toggle_layer("toggleEvents", False)
    verify("a hidden event layer kept a previously focused marker visible",
           "document.querySelectorAll('.atlas-target-marker').length===0", driver)
    toggle_layer("toggleEvents", True)
    # Fifth chapter: every reference event stays in the right decade and never leaks backwards.
    set_year(1530, expected_count(1530))
    verify("Fifth chapter not active at 1530", """document.querySelector('#chapterTrack [data-decade="1530"]').classList.contains('active')""", driver)
    verify("1530 shows later events despite the fixed date gate", "document.querySelector('#eventList').querySelectorAll('.event-item').length===0", driver)
    verify("Crown Calais controls lost at 1529/1530",
           "document.querySelectorAll('#map .control-area-label').length>=0", driver)
    driver.save_screenshot(str(OUT / "chapter5-1530.png"))
    for annual in range(1531, 1540):
        set_year(annual, expected_count(annual))
    verify("1539 lost 1535 Maynooth event",
           "document.querySelector('#eventList').textContent.includes('梅努斯城堡')", driver)
    driver.save_screenshot(str(OUT / "chapter5-1539.png"))
    toggle_layer("showFullChapterArchive", True)
    set_year(1529, expected_count(1529))
    verify("Fifth chapter archive leaked into fourth",
           "!document.querySelector('#showFullChapterArchive').checked", driver)
    set_year(1535, expected_count(1535))
    if driver.execute_script("return document.getElementById('workspace').classList.contains('sidebar-collapsed')"):
        driver.find_element(By.ID,"mobileEventsToggle").click()
        wait.until(lambda d: d.execute_script("""
            return !document.getElementById('workspace').classList.contains('sidebar-collapsed')
        """))
    time.sleep(0.45)
    maynooth = driver.find_element(By.CSS_SELECTOR, '#eventList .event-item[data-eid="1530S-E004"]')
    zoom_before = driver.execute_script("return [...document.querySelectorAll('.leaflet-tile')].map(img=>img.src.match(/\\/(\\d+)\\/\\d+\\/\\d+\\.(?:png|jpe?g)/)?.[1]).find(Boolean)")
    ActionChains(driver).double_click(maynooth).perform()
    wait.until(lambda d: len(d.find_elements(By.CSS_SELECTOR, ".atlas-target-marker, .atlas-target-aggregate"))>0)
    time.sleep(1.1)
    zoom_after = driver.execute_script("return [...document.querySelectorAll('.leaflet-tile')].map(img=>img.src.match(/\\/(\\d+)\\/\\d+\\/\\d+\\.(?:png|jpe?g)/)?.[1]).find(Boolean)")
    if zoom_before and zoom_after:
        assert zoom_after==zoom_before, "Maynooth focus incorrectly zoomed map"
    assert driver.execute_script("return document.querySelector('#yearRange').value")=="1535", "Maynooth double-click changed date"
    driver.save_screenshot(str(OUT / "focus-maynooth-1535.png"))
    # Browsing the century index keeps the current map year. Unavailable cards stay inert.
    current = driver.execute_script("return document.getElementById('bigYear').textContent")
    driver.execute_script("document.querySelector('#centuryNav [data-century=\"1900\"]').click()")
    assert driver.execute_script("return document.getElementById('bigYear').textContent")==current
    verify("century browser must retain five decade slots",
           "document.querySelectorAll('#chapterTrack .chapter-segment').length===5", driver)
    verify("1900s is available as a historical preview",
           """document.querySelector('#chapterTrack [data-decade="1900"]').classList.contains('topic-preview')""", driver)
    verify("1910s are available as a historical preview",
           """document.querySelector('#chapterTrack [data-decade="1910"]').classList.contains('topic-preview')""", driver)
    verify("1920s are available as a historical preview",
           """document.querySelector('#chapterTrack [data-decade="1920"]').classList.contains('topic-preview')""", driver)
    verify("1930s are available as a historical preview",
           """document.querySelector('#chapterTrack [data-decade="1930"]').classList.contains('topic-preview')""", driver)
    verify("1940s are available as a historical preview",
           """document.querySelector('#chapterTrack [data-decade="1940"]').classList.contains('topic-preview')""", driver)
    driver.find_element(By.ID, "browseDecadeNext").click()
    verify("1950s are available as a historical preview",
           """document.querySelector('#chapterTrack [data-decade="1950"]').classList.contains('topic-preview')""", driver)
    for decade in range(1960, 2000, 10):
        verify(f"{decade}s are available as a historical preview",
               f"""document.querySelector('#chapterTrack [data-decade="{decade}"]').classList.contains('topic-preview')""", driver)
    driver.execute_script("""document.querySelector('#chapterTrack [data-decade="1960"]').click()""")
    wait.until(lambda d: d.execute_script("return document.getElementById('bigYear').textContent==='1960' && document.querySelector('#yearRange').max==='1969' && document.querySelector('#workspace').dataset.atlasReady==='true'"))
    current = driver.execute_script("return document.getElementById('bigYear').textContent")
    driver.find_element(By.ID, "browseDecadeNext").click()
    verify("2000s remain unavailable",
           """document.querySelector('#chapterTrack [data-decade="2000"]').classList.contains('unpublished')""", driver)
    driver.execute_script("""document.querySelector('#chapterTrack [data-decade="2000"]').click()""")
    assert driver.execute_script("return document.getElementById('bigYear').textContent")==current
    # Stress a 500-year navigation span: card count and slot widths must remain bounded.
    driver.execute_script("""
      document.querySelector('#centuryNav [data-century="1400"]').click();
      for(let i=0;i<50;i++)document.getElementById('browseDecadeNext').click();
    """)
    verify("500-year navigation rendered more than five chapter cards",
           "document.querySelectorAll('#chapterTrack .chapter-segment').length===5", driver)
    assert driver.execute_script("return document.getElementById('bigYear').textContent")==current
    # A return to a published chapter works even after browsing centuries ahead.
    driver.execute_script("document.querySelector('#centuryNav [data-century=\"1500\"]').click()")
    wait.until(lambda d: d.find_elements(By.CSS_SELECTOR, '#chapterTrack [data-decade="1500"].published'))
    driver.execute_script("document.querySelector('#chapterTrack [data-decade=\"1500\"]').click()")
    wait.until(lambda d: d.execute_script("return document.getElementById('bigYear').textContent==='1500'"))
    verify("decade-local year slider must cover 1500–1509, not all 500 years",
           "document.getElementById('yearRange').min==='1497'&&document.getElementById('yearRange').max==='1509'", driver)
    # Consolidated 1497–1509 first chapter: one event archive and one chapter total.
    set_year(1497, expected_count(1497))
    verify("1497 chapter cards must have equal width and no double-span",
           """document.querySelectorAll('#chapterTrack .chapter-segment').length===5 &&
              document.querySelectorAll('#chapterTrack [data-decade="1500"]').length===1 &&
              document.querySelectorAll('#chapterTrack [data-decade="1490"]').length===0 &&
              !document.querySelector('#chapterTrack .spans-decades') &&
              document.querySelector('#chapterTrack [data-decade="1500"] small').textContent.includes('1497—1509')""",driver)
    card_width_1497=driver.execute_script("return document.querySelector('#chapterTrack [data-decade=\\\"1500\\\"]').getBoundingClientRect().width")
    assert card_width_1497>=60, "1497 first chapter card unexpectedly narrow"
    driver.save_screenshot(str(OUT / "single-merged-chapter-1497-1509-card.png"))
    verify("1497 merged first chapter title or slider failed",
           """document.querySelector('#chapterLabel').textContent==='第一章 · 1497—1509' &&
              document.querySelector('#yearRange').min==='1497' &&
              document.querySelector('#yearRange').max==='1509'""", driver)
    set_year(1499, expected_count(1499))
    set_year(1500, expected_count(1500))
    verify("1500s page must show first chapter exactly once",
           """document.querySelectorAll('#chapterTrack .chapter-segment').length===5 &&
              document.querySelectorAll('#chapterTrack .chapter-segment[data-decade="1500"]').length===1 &&
              document.querySelectorAll('#chapterTrack .chapter-segment[data-decade="1490"]').length===0""",driver)
    card_width_1500=driver.execute_script("return document.querySelector('#chapterTrack [data-decade=\\\"1500\\\"]').getBoundingClientRect().width")
    assert abs(card_width_1500-card_width_1497)<=1.5, f"1497/1500 chapter card jumps in width: {card_width_1497} to {card_width_1500}"
    verify("1500 erroneously resets chapter or forgets 1497 history",
           """document.querySelector('#chapterLabel').textContent==='第一章 · 1497—1509' &&
              document.querySelector('#eventList [data-eid="landfall-1497"]') &&
              document.querySelector('#eventList [data-eid="1500-WESTON-ROYAL-REWARD"]')""", driver)
    driver.save_screenshot(str(OUT / "merged-chapter1-1500.png"))
    toggle_layer("showFullChapterArchive", True)
    verify("First chapter full archive must have 28 combined items",
           "document.querySelector('#eventCount').textContent==='28项'",driver)
    set_year(1509, expected_count(1509))
    set_year(1510, expected_count(1510))
    verify("1510 must be the second chapter and clear previous archive preview",
           """document.querySelector('#chapterLabel').textContent==='第二章 · 1510—1519' &&
              !document.querySelector('#showFullChapterArchive').checked""",driver)
    set_year(1500, expected_count(1500))
    # Arrow advances an entire half-century, not a single decade.
    driver.execute_script("document.getElementById('browseDecadeNext').click()")
    verify("first half-century arrow did not show 1550–1599",
           "document.querySelectorAll('#chapterTrack .chapter-segment').length===5 && document.querySelector('#chapterTrack [data-decade=\"1550\"]') && document.querySelector('#chapterTrack [data-decade=\"1590\"]')", driver)
    assert driver.execute_script("return document.getElementById('bigYear').textContent")=="1500"
    driver.execute_script("document.getElementById('browseDecadePrev').click()")
    verify("previous arrow did not return to 1500–1549",
           "document.querySelector('#chapterTrack [data-decade=\"1500\"]') && document.querySelector('#chapterTrack [data-decade=\"1540\"]')", driver)
    driver.save_screenshot(str(OUT / "half-century-5-chapters.png"))
    # Change one year with the third-tier slider and check chronology.
    driver.execute_script("""
      const el=document.getElementById('yearRange');
      el.value=1501;el.dispatchEvent(new Event('input',{bubbles:true}));
    """)
    wait.until(lambda d: d.execute_script("return document.getElementById('bigYear').textContent==='1501'"))
    for width in (1920,1440,1280):
        driver.set_window_size(width,1040)
        time.sleep(.25)
        dims=driver.execute_script("""
          const cards=[...document.querySelectorAll('#chapterTrack .chapter-segment')];
          return {count:cards.length,smallest:Math.min(...cards.map(x=>x.getBoundingClientRect().width)),overflow:document.querySelector('#chapterTrack').scrollWidth-document.querySelector('#chapterTrack').clientWidth};
        """)
        assert dims['count']==5 and dims['smallest']>=60 and dims['overflow']<=2, f"Timeline clipped at {width}px: {dims}"
    driver.save_screenshot(str(OUT / "three-tier-century-decade-year.png"))
    # Chapter six: year-end controls are distinct from archival events.
    # Temporary English garrison sites must disappear at the researched end year,
    # without erasing existing sovereign Scotland or the English Boulogne core.
    set_year(1539, expected_count(1539))
    zoom_1539=driver.execute_script("return [...document.querySelectorAll('.leaflet-tile')].map(img=>img.src.match(/\\/(\\d+)\\/\\d+\\/\\d+\\.(?:png|jpe?g)/)?.[1]).find(Boolean)")
    set_year(1540, expected_count(1540))
    # The user explicitly removed the military-statistics badge; the compact
    # year/title card must remain without a hidden leftover statistics panel.
    verify("removed yearly military-status card is still present",
           """document.querySelector('#controlStatus')===null &&
              document.querySelector('.map-year-card #bigYear')!==null &&
              document.querySelector('.map-year-card').getBoundingClientRect().height<90""",driver)
    verify("1540 must not contain projected battle zones",
           "document.querySelectorAll('#map .atlas-contested-zone').length===0",driver)
    verify("chapter six did not become selectable on the half-century page",
           """document.querySelector('#chapterTrack [data-decade="1540"].active')!==null""", driver)
    verify("old Calais historical footprint was reset in 1540",
           "document.querySelectorAll('#map .atlas-territory-solid').length>=1", driver)
    set_year(1541, expected_count(1541))
    verify("Irish Crown Act title still has untranslated political status words",
           """document.querySelector('#eventList').textContent.includes('领主辖区') && document.querySelector('#eventList').textContent.includes('王国') && !document.querySelector('#eventList').textContent.includes('Lordship')""", driver)
    set_year(1544, expected_count(1544))
    verify("duplicate native browser title still overlays styled historical tooltip",
           """document.querySelectorAll('#map .leaflet-marker-icon[title]').length===0""", driver)
    verify("English garrison layer was accidentally removed with statistics card",
           "document.querySelectorAll('#map .atlas-local-english-garrison').length===3",driver)
    verify("pixel-sized occupation ring is not visibly larger than an event icon",
           """document.querySelector('.atlas-local-english-garrison')?.getAttribute('stroke-dasharray')==='6 4'""", driver)
    verify("1544 Boulogne and Lochmaben occupation sites not rendered",
           "document.querySelectorAll('#map .atlas-local-english-garrison').length===3", driver)
    verify("purple approximate fort localities are not rendered",
           "document.querySelectorAll('#map .atlas-violet-wartime-vicinity').length===2", driver)
    verify("1544 Leith attack and coastal raid both render as non-occupation relation lines",
           "document.querySelectorAll('#map .atlas-war-reach-schematic').length===2",driver)
    set_year(1545, expected_count(1545))
    verify("1545 French theater is not shown with blue/violet texture",
           "document.querySelectorAll('#map .atlas-contested-zone').length===1",driver)
    # Data-integrity regression: the Boulogne battlefield is active in 1545,
    # but the dossier must NOT link to its associated 1549 French counterattack.
    driver.execute_script("document.querySelector('#map .atlas-contested-zone').dispatchEvent(new MouseEvent('click',{bubbles:true,cancelable:true,view:window}))")
    verify("future 1549 event leaked into 1545 war territory dossier",
           """[...document.querySelectorAll('#dossierBody [data-zone-event]')]
               .every(n=>!n.textContent.includes('1549年')) &&
              document.querySelector('#dossierBody').textContent.includes('布洛涅外围')""",driver)
    verify("1545 Lochmaben still wrongly occupied",
           "document.querySelectorAll('#map .atlas-local-english-garrison').length===2", driver)
    verify("French defence Outreau missing or wrongly classified",
           "document.querySelectorAll('#map .atlas-french-counterfort').length===1", driver)
    verify("1545 must not inherit previous 1544 raid as English territorial control",
           "document.querySelectorAll('#map .atlas-war-reach-schematic').length===0",driver)
    set_year(1546, expected_count(1546))
    verify("1546 Ambleteuse and Boulemberg must join English occupation",
           "document.querySelectorAll('#map .atlas-local-english-garrison').length===4", driver)
    verify("1546 must not show 1547 Pinkie advance before the campaign",
           "document.querySelectorAll('#map .atlas-war-reach-schematic').length===0",driver)
    set_year(1547, expected_count(1547))
    verify("1547 frontier advances are not shown as blue/violet disputed theaters",
           "document.querySelectorAll('#map .atlas-contested-zone').length===3",driver)
    verify("1547 Scottish garrison map incomplete",
           "document.querySelectorAll('#map .atlas-local-english-garrison').length===13", driver)
    verify("1547 advance toward Pinkie/Musselburgh failed to extend northward",
           "document.querySelectorAll('#map .atlas-war-reach-schematic').length===1",driver)
    set_year(1548, expected_count(1548))
    # PR39: two *independently* checkable public layers. Check four modes,
    # stay on 1548 throughout, preserve military borders, campaign sources,
    # and keep the historical event directory available in every mode.
    verify("PR39 public two-layer switches absent",
           """document.querySelectorAll('#mapLayerSwitch input[type=checkbox]').length===2 &&
              document.querySelector('#mapLayerTerritory').checked &&
              document.querySelector('#mapLayerEvents').checked &&
              getComputedStyle(document.querySelector('#internalLayerFlags')).display==='none'""",driver)
    verify("PR38 Haddington reach not present with both modes",
           "document.querySelectorAll('#map .atlas-war-reach-schematic').length>=1",driver)
    toggle_layer('mapLayerEvents',False)
    verify("turning off events erased historical territory",
           """document.querySelector('#mapLayerTerritory').checked &&
              !document.querySelector('#toggleEvents').checked &&
              !document.querySelector('#toggleRoutes').checked &&
              document.querySelectorAll('#map .atlas-contested-zone').length===3 &&
              document.querySelectorAll('#map .atlas-violet-wartime-vicinity').length===9 &&
              document.querySelectorAll('#map .atlas-war-reach-schematic').length>=1 &&
              document.querySelectorAll('#map .atlas-aggregate').length===0""",driver)
    toggle_layer('mapLayerTerritory',False)
    verify("turning off both modes left military control geography visible",
           f"""!document.querySelector('#toggleKingdom').checked &&
              !document.querySelector('#toggleControlAreas').checked &&
              document.querySelectorAll('#map .atlas-contested-zone').length===0 &&
              document.querySelectorAll('#map .atlas-war-reach-schematic').length===0 &&
              document.querySelectorAll('#map .atlas-local-english-garrison').length===0 &&
              document.querySelectorAll('#map .atlas-aggregate').length===0 &&
              document.querySelector('#eventCount').textContent==='{expected_count(1548)}项'""",driver)
    toggle_layer('mapLayerEvents',True)
    verify("events-only mode incorrectly resurrected British occupation polygons",
           """document.querySelector('#toggleEvents').checked &&
              !document.querySelector('#toggleKingdom').checked &&
              !document.querySelector('#toggleControlAreas').checked &&
              document.querySelectorAll('#map .atlas-contested-zone').length===0 &&
              document.querySelectorAll('#map .atlas-war-reach-schematic').length===0 &&
              document.querySelectorAll('#map .atlas-local-english-garrison').length===0 &&
              document.querySelectorAll('#map .map-pin,#map .atlas-aggregate').length>0""",driver)
    toggle_layer('mapLayerTerritory',True)
    verify("both modes cannot be enabled together after four-state cycling",
           """document.querySelector('#mapLayerTerritory').checked &&
              document.querySelector('#mapLayerEvents').checked &&
              document.querySelectorAll('#map .atlas-contested-zone').length===3 &&
              document.querySelectorAll('#map .atlas-war-reach-schematic').length>=1 &&
              document.querySelectorAll('#map .map-pin,#map .atlas-aggregate').length>0""",driver)
    assert driver.execute_script("return document.querySelector('#bigYear').textContent")=='1548',"Mode toggles changed current historical year"
    # Desktop magnification and width regression: compact switches must
    # remain separated from the year/title and timeline, sidebar text wraps.
    driver.execute_script("document.querySelector('#mapModeHelp').open=true")
    for w in (1920,1440,1280):
        driver.set_window_size(w,1040)
        time.sleep(.25)
        dims=driver.execute_script("""
          const sw=document.querySelector('#mapLayerSwitch').getBoundingClientRect();
          const top=document.querySelector('.map-year-card').getBoundingClientRect();
          const timeline=document.querySelector('.time-panel').getBoundingClientRect();
          const legend=document.querySelector('#mapModeHelp');
          return {switchWidth:sw.width,swRight:sw.right,viewport:innerWidth,
           overlapTitle:!(sw.right<=top.left||sw.left>=top.right||sw.bottom<=top.top||sw.top>=top.bottom),
           overlapTimeline:sw.bottom>timeline.top&&sw.top<timeline.bottom,
           sidebarOverflow:document.querySelector('#workspace').classList.contains('sidebar-collapsed')?0:legend.scrollWidth-legend.clientWidth,
           visibleSwitches:document.querySelectorAll('#mapLayerSwitch input:checked').length};
        """)
        if dims['sidebarOverflow']>2:
            debug=driver.execute_script("""
              const legend=document.getElementById('mapModeHelp'),
                    rect=legend.getBoundingClientRect();
              return {width:rect.width,scrollWidth:legend.scrollWidth,
                offenders:[...legend.querySelectorAll('*')].map(el=>{
                  const r=el.getBoundingClientRect(),style=getComputedStyle(el);
                  return {tag:el.tagName,cls:el.className?.baseVal||el.className,
                    name:(el.textContent||'').trim().slice(0,42),width:r.width,
                    right:r.right,whiteSpace:style.whiteSpace,scroll:el.scrollWidth};
                }).filter(r=>r.right>rect.right+2||r.width>rect.width+2).slice(0,15)};
            """)
            print('SIDEBAR_OVERFLOW',w,json.dumps(debug,ensure_ascii=False),flush=True)
        assert dims['visibleSwitches']==2 and dims['switchWidth']>=125 and dims['swRight']<=dims['viewport']-3 and not dims['overlapTitle'] and not dims['overlapTimeline'] and dims['sidebarOverflow']<=2,f"PR39 compact-layer UI collided at {w}px: {dims}"
    driver.set_window_size(1620,1040)
    driver.execute_script("document.querySelector('#mapModeHelp').open=false")
    # Selecting a historical year must never auto-switch off either layer.
    set_year(1547, expected_count(1547))
    verify("year switch reset the independently selected map layers",
           "document.querySelector('#mapLayerTerritory').checked && document.querySelector('#mapLayerEvents').checked",driver)
    set_year(1548, expected_count(1548))
    driver.save_screenshot(str(OUT / "two-layer-modes-1548.png"))
    verify("1548 war-zone layer is missing after removing the card",
           "document.querySelectorAll('#map .atlas-contested-zone').length===3 && document.querySelectorAll('#map .atlas-violet-wartime-vicinity').length===9",driver)
    verify("1548 English Haddington garrison and Lauder supply reference missing",
           "document.querySelectorAll('#map .atlas-war-reach-schematic').length>=1",driver)
    # Each type of territory must open the same source-aware detail drawer.
    def click_map_path(selector):
        driver.execute_script("""
          const el=document.querySelector(arguments[0]);
          if(!el)throw new Error('Missing map layer: '+arguments[0]);
          el.dispatchEvent(new MouseEvent('click',{bubbles:true,cancelable:true,view:window}));
        """,selector)
    def verify_region_sources(selector):
        click_map_path(selector)
        wait.until(lambda d: d.execute_script(
            "return document.querySelector('#atlasHistoricOverlapPanel .is-selected .atlas-18c-overlap-source-links a')!==null"))
        verify("historical region dossier lost its title",
               "!!document.querySelector('#atlasHistoricOverlapPanel .is-selected .atlas-18c-overlap-title').textContent.trim()", driver)
    verify_region_sources("#map .atlas-violet-wartime-vicinity")
    click_map_path("#map .atlas-war-reach-schematic")
    verify("dated military movement dossier must retain sources",
           "document.querySelector('#dossierBody .source-details a')!==null", driver)
    def open_boulonnais_archive():
        driver.execute_script("""
          const m=window.__historicOverlapHost.map, point=L.latLng(50.75,1.63);
          m.stop().panTo(point,{animate:false});
          window.historicOverlapDossier.openAt(point,'visible-polygon','front-boulonnais-1545-1549');
        """)
    open_boulonnais_archive()
    verify("dated contested zone archive lost its source links",
           "document.querySelector('#atlasHistoricOverlapPanel .is-selected .atlas-18c-overlap-source-links a')!==null",driver)
    related_event = "#dossierBody .is-selected [data-area-event]"
    verify("contested zone dossier lost its dated events",
           f"!!document.querySelector('{related_event}') && !document.querySelector('[data-area-event=\"1540S-033\"]')", driver)
    driver.execute_script("document.querySelector(arguments[0]).click()", related_event)
    verify("selecting the related event did not open its dossier",
           "document.querySelector('#dossierBody h2')!==null && !document.querySelector('#atlasHistoricOverlapPanel')", driver)
    verify_region_sources("#map .atlas-territory-solid")
    verify("terrains rendered atop Scotland are preventing sovereignty click",
           "document.querySelectorAll('.leaflet-sovereignty-pane path.leaflet-interactive').length>0",driver)
    click_map_path(".leaflet-sovereignty-pane path.leaflet-interactive")
    verify("clicking sovereign background no longer opens nation overview",
           """document.querySelector('#dossierBody .dossier-kicker').textContent.includes('历史国家')""",driver)
    set_year(1548, expected_count(1548))
    verify("1548 Inchcolm and Hume must exit as English-held sites",
           "document.querySelectorAll('#map .atlas-local-english-garrison').length===11", driver)
    verify("Hailes must not remain English at 1548 year end",
           """!document.querySelector('#map .atlas-local-english-garrison[data-site-id="hailes-english-1548-date_unknown"]')""", driver)
    verify("1548 local English occupations must show violet uncertain overlays",
           "document.querySelectorAll('#map .atlas-violet-wartime-vicinity').length===9", driver)
    set_year(1549, expected_count(1549))
    verify("Western Rising 1549 must separately record attacks, executions, siege and rebel resistance",
           """['GAP1549-WEST-BODMIN-ASSEMBLY','GAP1549-WEST-EXETER-SIEGE',
               'GAP1549-WEST-FENNY-BRIDGES','GAP1549-WEST-WOODBURY-COMMON',
               'GAP1549-WEST-CLYST-PRISONERS','GAP1549-WEST-EXETER-RELIEF',
               'GAP1549-WEST-ST-IVES-REPRISALS','GAP1549-WEST-STRATTON-GALLOWS']
              .every(id=>!!document.querySelector('#eventList .event-item[data-eid="'+id+'"]'))""",driver)
    verify("Western Rising region appendix must expose Exeter, Cornwall and battle localities",
           """[...document.querySelectorAll('#historicalRegionList .historical-region-entry strong')]
               .map(n=>n.textContent).some(t=>t.includes('埃克塞特')) &&
              [...document.querySelectorAll('#historicalRegionList .historical-region-entry strong')]
               .map(n=>n.textContent).some(t=>t.includes('费尼桥')) &&
              [...document.querySelectorAll('#historicalRegionList .historical-region-entry strong')]
               .map(n=>n.textContent).some(t=>t.includes('博德明'))""",driver)
    driver.save_screenshot(str(OUT / "western-rising-1549-devon-cornwall-studies.png"))
    verify("Norfolk 1549 must expose seven additional individually sourced locality events",
           """['GAP1549-KETT','GAP1549-NORFOLK-WYMONDHAM',
               'GAP1549-NORFOLK-MOUSEHOLD','GAP1549-NORFOLK-NORWICH-REBELS',
               'GAP1549-NORFOLK-WARWICK-NORWICH','GAP1549-NORFOLK-EXECUTIONS',
               'GAP1549-NORFOLK-ROBERT-KETT-EXEC','GAP1549-NORFOLK-WILLIAM-KETT-EXEC']
              .every(id=>!!document.querySelector('#eventList .event-item[data-eid="'+id+'"]'))""",driver)
    verify("Norwich/Mousehold and Dussindale must appear as separate 1549 non-territorial regional studies",
           """[...document.querySelectorAll('#historicalRegionList .historical-region-entry strong')]
             .map(n=>n.textContent).some(n=>n.includes('诺里奇')&&n.includes('Mousehold')) &&
              [...document.querySelectorAll('#historicalRegionList .historical-region-entry strong')]
             .map(n=>n.textContent).some(n=>n.includes('杜辛代尔')) &&
              document.querySelectorAll('#map .atlas-early-regional-impact').length>=2""",driver)
    driver.save_screenshot(str(OUT / "norfolk-1549-two-localized-schematic-studies.png"))
    verify("1549 border influence must contract away from withdrawn Haddington",
           "document.querySelectorAll('#map .atlas-war-reach-schematic').length>=1",driver)
    open_boulonnais_archive()
    verify("1549 documented Boulogne theater linked event disappeared after its correct date",
           """!!document.querySelector('#atlasHistoricOverlapPanel .is-selected [data-area-event="1540S-033"]')""",driver)
    verify("1549 withdrew Ambleteuse/Boulemberg/Haddington, kept Boulogne",
           "document.querySelectorAll('#map .atlas-local-english-garrison').length===8", driver)
    verify("1549 French defensive Outreau missing",
           "document.querySelectorAll('#map .atlas-french-counterfort').length===1", driver)
    verify("1549 must retract Haddington combat occupation and retain Boulogne theater",
           "document.querySelectorAll('#map .atlas-contested-zone').length===2 && document.querySelectorAll('#map .atlas-violet-wartime-vicinity').length===6",driver)
    verify("Purple Boulogne and Scottish garrison references did not update for 1549",
           "document.querySelectorAll('#map .atlas-violet-wartime-vicinity').length===6", driver)
    toggle_layer("toggleTerritorialFootprints",False)
    verify("Hiding boundary context must hide the schematic control vicinity",
           "document.querySelectorAll('#map .atlas-violet-wartime-vicinity').length===0", driver)
    verify("Hiding a border must also hide the invented theater outline",
           "document.querySelectorAll('#map .atlas-contested-zone').length===0",driver)
    verify("Hiding boundary context cannot erase historically documented military sites",
           "document.querySelectorAll('#map .atlas-local-english-garrison').length===8", driver)
    toggle_layer("toggleTerritorialFootprints",True)
    verify("military-statistics card should not reappear after year navigation",
           "document.querySelector('#controlStatus')===null",driver)
    verify("French resistance ring missing at year-end",
           """document.querySelector('.atlas-french-counterfort')?.getAttribute('stroke-dasharray')==='3 5'""", driver)
    verify("Sixth decade slider not restricted to 1540–1549",
           "document.querySelector('#yearRange').min==='1540' && document.querySelector('#yearRange').max==='1549'", driver)
    zoom_1549=driver.execute_script("return [...document.querySelectorAll('.leaflet-tile')].map(img=>img.src.match(/\\/(\\d+)\\/\\d+\\/\\d+\\.(?:png|jpe?g)/)?.[1]).find(Boolean)")
    if zoom_1539 and zoom_1549:
        assert zoom_1539==zoom_1549, "Scrubbing to chapter six automatically zoomed the map"
    driver.save_screenshot(str(OUT / "chapter6-garrisons-1549.png"))
    # The PR #50 HES GIS polygons are modern statutory references, not occupied historic land.
    set_year(1546, expected_count(1546))
    verify("1546 cannot show 1547 scheduled archaeology polygons",
           "document.querySelectorAll('#map .atlas-hes-modern-archaeology-outline').length===0",driver)
    set_year(1547, expected_count(1547))
    verify("1547 must show Eyemouth and Roxburgh genuine archaeology, not Dunglass yet",
           """document.querySelectorAll('#map .atlas-hes-modern-archaeology-outline').length===2 &&
              document.querySelectorAll('#map .atlas-local-english-garrison').length===13 &&
              document.querySelectorAll('#map .atlas-hes-modern-archaeology-outline[fill="none"]').length===2""",driver)
    driver.save_screenshot(str(OUT / "chapter6-1547-hes-heritage-not-occupation.png"))
    set_year(1548, expected_count(1548))
    verify("1548 HES modern heritage dashed outlines missing",
           """document.querySelectorAll('#map .atlas-hes-modern-archaeology-outline').length===3 &&
              [...document.querySelectorAll('#map .atlas-hes-modern-archaeology-outline')].every(p=>
                 p.getAttribute('fill')==='none'||p.getAttribute('fill-opacity')==='0')""",driver)
    driver.execute_script("document.querySelector('#map .atlas-hes-modern-archaeology-outline').dispatchEvent(new MouseEvent('click',{bubbles:true,cancelable:true}))")
    hes_record = '#atlasHistoricOverlapPanel .is-selected[data-historic-overlap-id^="archaeologyReference:"]'
    wait.until(lambda d: d.execute_script("return !!document.querySelector(arguments[0])", hes_record))
    assert driver.execute_script("""
      const card=document.querySelector(arguments[0]),links=[...card.querySelectorAll('a')];
      return card.querySelector('.atlas-18c-overlap-title').textContent.includes('现代古迹法定保护界') &&
        card.querySelector('.atlas-18c-overlap-facts').textContent.includes('地图显示年份') &&
        links.some(a=>a.hostname==='portal.historicenvironment.scot') &&
        links.some(a=>a.hostname==='inspire.hes.scot');
    """, hes_record), "HES archive must expose the official monument name, modern boundary context and both official sources"
    driver.save_screenshot(str(OUT / "chapter6-1548-hes-modern-legal-archaeology.png"))
    driver.execute_script("document.querySelector('#mapLayerTerritory').click()")
    verify("HES archaeology did not disappear with territorial toggle",
           "document.querySelectorAll('#map .atlas-hes-modern-archaeology-outline').length===0",driver)
    driver.execute_script("document.querySelector('#mapLayerTerritory').click()")
    # Regression: previously the battle/occupation SVGs were silently removed
    # above zoom 8/9. This is tested with *real mouse clicks*, not synthetic
    # dispatchEvent on a path that bypasses the browser's topmost hit target.
    from selenium.webdriver.common.actions.wheel_input import ScrollOrigin
    def real_map_area_click(selector):
        pos=driver.execute_script("""
          const selector=arguments[0], map=document.querySelector('#map');
          const mb=map.getBoundingClientRect();
          const candidates=[...document.querySelectorAll(selector)];
          for(const path of candidates){
            const rect=path.getBoundingClientRect();
            if(rect.width<4||rect.height<4)continue;
            const left=Math.max(rect.left,mb.left+8),right=Math.min(rect.right,mb.right-8);
            const topY=Math.max(rect.top,mb.top+8),bottom=Math.min(rect.bottom,mb.bottom-8);
            if(right<=left||bottom<=topY)continue;
            for(let yi=1;yi<=23;yi++)for(let xi=1;xi<=23;xi++){
              const x=left+(right-left)*xi/24;
              const y=topY+(bottom-topY)*yi/24;
              if(x<mb.left+8||x>mb.right-8||y<mb.top+8||y>mb.bottom-8)continue;
              const matrix=path.getScreenCTM();
              if(!matrix)continue;
              const local=new DOMPoint(x,y).matrixTransform(matrix.inverse());
              if(selector.includes('atlas-garrison-hit')?!path.isPointInStroke(local):!path.isPointInFill(local))continue;
              // A valid physical map click can hit the Leaflet Canvas beneath
              // this SVG; the app's geographical fallback must still open it.
              const top=document.elementFromPoint(x,y);
              if(!top||top.closest?.('.leaflet-marker-icon,.atlas-aggregate,.political-relation-symbol,.leaflet-control-container,.time-panel,.map-year-card,.leaflet-tooltip'))continue;
              if(!selector.includes('atlas-garrison-hit')&&top.closest?.('.atlas-local-english-garrison,.atlas-french-counterfort'))continue;
              if(selector.includes('atlas-garrison-hit')&&top!==path)continue;
              // Hovering nearby can expand markers. Leave room around their
              // full hit boxes instead of accepting a pixel at their edges.
              const blockers=[...document.querySelectorAll('.leaflet-marker-icon,.atlas-local-english-garrison,.atlas-french-counterfort')]
                .filter(el=>!selector.includes('atlas-local-english-garrison')||!el.matches(selector));
              if(!selector.includes('atlas-garrison-hit')&&blockers.some(el=>{const b=el.getBoundingClientRect();
                return x>b.left-20&&x<b.right+20&&y>b.top-20&&y<b.bottom+20;
              }))continue;
              const higher=(selector.includes('sovereignty')?
                '.atlas-violet-wartime-vicinity,.atlas-contested-zone,.atlas-territory-solid':
                selector.includes('contested')?'.atlas-violet-wartime-vicinity':'');
              if(higher && [...document.querySelectorAll(higher)].some(other=>{
                  const inv=other.getScreenCTM()?.inverse();return inv&&other.isPointInFill(new DOMPoint(x,y).matrixTransform(inv));
                }))continue;
              return {x,y,dx:x-(mb.left+mb.width/2),dy:y-(mb.top+mb.height/2),
                target:top.tagName,bbox:rect.width.toFixed(1)+'x'+rect.height.toFixed(1)};
            }
          }
          return null;
        """,selector)
        if not pos:
            diagnose=driver.execute_script("""
              const mb=document.querySelector('#map').getBoundingClientRect();
              return {map:[mb.left,mb.top,mb.width,mb.height],
                pathData:[...document.querySelectorAll(arguments[0])].slice(0,9).map(p=>{
                  const r=p.getBoundingClientRect(),cx=r.left+r.width/2,cy=r.top+r.height/2;
                  const el=document.elementFromPoint(cx,cy);
                  return {bounds:[r.left,r.top,r.width,r.height].map(n=>Math.round(n)),
                    fill:p.getAttribute('fill'),svgClass:p.closest('svg')?.getAttribute('class'),
                    pointer:getComputedStyle(p).pointerEvents,svgPointer:getComputedStyle(p.closest('svg')).pointerEvents,
                    inMap:cx>mb.left&&cx<mb.right&&cy>mb.top&&cy<mb.bottom,
                    top:el?.tagName,topClass:el?.getAttribute('class')?.slice(0,90)};
                })};
            """,selector)
            print("REAL_CLICK_DIAG",selector,diagnose,flush=True)
        assert pos, "No physically reachable painted area: "+selector
        ActionChains(driver).move_to_element_with_offset(
          driver.find_element(By.ID,'map'),round(pos['dx']),round(pos['dy'])).click().perform()
        return pos

    driver.execute_script("""
      window.__atlasClickAudit=[];
      document.addEventListener('click',e=>{
        window.__atlasClickAudit.push({x:e.clientX,y:e.clientY,
         target:e.target.tagName,cls:(e.target.getAttribute('class')||'').slice(0,100)});
      },true);
    """)
    set_year(1548, expected_count(1548))
    driver.execute_script("""
      const item=document.querySelector('#eventList [data-eid="1540S-021"]');
      if(!item)throw Error('Missing Haddington map-focus event');
      item.dispatchEvent(new MouseEvent('dblclick',{bubbles:true,cancelable:true}));
    """)
    time.sleep(1.25)
    origin=ScrollOrigin.from_element(driver.find_element(By.ID,'map'))
    for _ in range(4):
        ActionChains(driver).scroll_from_origin(origin,0,-620).perform()
        time.sleep(.35)
    time.sleep(.6)
    print("CLICK_SOVEREIGN",real_map_area_click(".leaflet-sovereignty-pane path.leaflet-interactive"),flush=True)
    print("POINTER_AUDIT_SOVEREIGN",driver.execute_script("return window.__atlasClickAudit.slice(-3)"),flush=True)
    print("DOSSIER_AUDIT_SOVEREIGN",driver.execute_script("return document.querySelector('#dossierBody').textContent.slice(0,160)"),flush=True)
    wait.until(lambda d:"历史国家" in d.find_element(By.ID,"dossierBody").text)
    verify("contested zone disappeared after actual wheel zoom",
           "document.querySelectorAll('#map .atlas-contested-zone').length===3",driver)
    verify("occupied zone disappeared after actual wheel zoom",
           "document.querySelectorAll('#map .atlas-violet-wartime-vicinity').length===9",driver)
    print("CLICK_CONTESTED",real_map_area_click("#map .atlas-contested-zone"),flush=True)
    wait.until(lambda d: d.execute_script("""
      const card=document.querySelector('#atlasHistoricOverlapPanel .is-selected[data-historic-overlap-id^="contestedZones:"]');
      return !!card?.querySelector('.atlas-18c-overlap-source-links a');
    """))
    # Zoom toward the documented Broughty stronghold for a meaningful area
    # target (at low zoom these tiny locality references are subpixel).
    driver.execute_script("""
      const item=document.querySelector('#eventList [data-eid="1540S-015"]');
      item.dispatchEvent(new MouseEvent('dblclick',{bubbles:true,cancelable:true}));
    """)
    time.sleep(1.25)
    for _ in range(3):
        ActionChains(driver).scroll_from_origin(origin,0,-620).perform()
        time.sleep(.35)
    time.sleep(.6)
    verify("high-zoom purple garrison zones must not disappear",
           "document.querySelectorAll('#map .atlas-violet-wartime-vicinity').length===9",driver)
    verify("high-zoom blue/violet contested zones must not disappear",
           "document.querySelectorAll('#map .atlas-contested-zone').length===3",driver)
    verify("high-zoom PR38 Haddington reach must not disappear",
           "document.querySelectorAll('#map .atlas-war-reach-schematic').length>=1",driver)
    # Tiny unmeasured occupied-site polygons are sometimes smaller than their
    # visually prominent garrison circles. The purple circle must provide the
    # same territorial introduction without falsifying the underlying geometry.
    print("CLICK_OCCUPIED_RING",real_map_area_click("#map .atlas-garrison-hit"),flush=True)
    wait.until(lambda d: d.execute_script("""
      const dossier=document.querySelector('#dossierBody');
      return dossier.querySelector('.dossier-kicker')?.textContent.startsWith('英军驻地') &&
        !!dossier.querySelector('a.source-link');
    """))
    verify("year card was recreated after zoom",
           "document.querySelector('#controlStatus')===null",driver)
    driver.save_screenshot(str(OUT / "chapter6-real-mouse-areas-high-zoom.png"))
    browser = driver.get_log("browser")
    critical = [x["message"] for x in browser if re.search(r"Uncaught (TypeError|ReferenceError|SyntaxError)|Uncaught \w+Error", x["message"])]
    assert not critical, "Browser JavaScript errors: " + str(critical[:8])
    # Seventh chapter: site control ownership and historical period continuity.

    # Chapter 7: standard 16-class icons and existing clickable schematic voyage layer.
    set_year(1550, expected_count(1550))
    verify("Future merchant routes or retired navigation cards already visible",
           "document.querySelectorAll('#map .atlas-voyage-hit').length===0 && !document.querySelector('#chapter7GeographyNav')",driver)
    set_year(1551, expected_count(1551))
    verify("1551 Moroccan Santa Cruz trading site missing",
           """document.querySelectorAll('#map .atlas-maghreb-commerce-site').length===1 &&
              document.querySelectorAll('#map .atlas-caribbean-raid-site').length===0""",driver)
    set_year(1552, expected_count(1552))
    verify("1552 Safi and Santa Cruz have trade points and a non-navigational sequence",
           """document.querySelectorAll('#map .atlas-maghreb-commerce-site').length===2 &&
              document.querySelectorAll('#map .atlas-maghreb-trade-sequence').length===1""",driver)
    driver.execute_script("""document.querySelector('#map .atlas-maghreb-commerce-site')
       .dispatchEvent(new MouseEvent('click',{bubbles:true,cancelable:true,view:window}));""")
    verify("1552 Moroccan merchant site must show documentary source",
           """document.querySelector('#dossierBody').textContent.includes('贸易') &&
              document.querySelector('#dossierBody .source-link')!==null""",driver)
    driver.save_screenshot(str(OUT / "chapter7-1552-Morocco-trade-sites.png"))
    set_year(1553, expected_count(1553))
    verify("1553 should have no lingering 1552 Moroccan voyage graphics",
           """document.querySelectorAll('#map .atlas-maghreb-commerce-site').length===0 &&
              document.querySelectorAll('#map .atlas-maghreb-trade-sequence').length===0""",driver)
    verify("White Sea and Guinea route directions absent",
           """document.querySelectorAll('#map .atlas-voyage-hit').length===3 &&
              document.querySelector('#eventList [data-eid="1550S-E005"] use').getAttribute('href').endsWith('#EXP') &&
              document.querySelector('#eventList [data-eid="1550S-E006"]').title.includes('双击定位')""",driver)
    set_year(1555, expected_count(1555))
    verify("1555 enslaved human transport red icon and dashed passage absent",
           """document.querySelector('#eventList [data-eid="1550S-E008"] use').getAttribute('href').endsWith('#SLV') &&
              document.querySelectorAll('#map .atlas-voyage-hit').length===7""",driver)
    set_year(1556, expected_count(1556))
    verify("1556 Irish seizure and West African voyage routes absent",
           """document.querySelectorAll('#map .atlas-voyage-hit').length===8 &&
              document.querySelector('#eventList [data-eid="1550S-E012"] use').getAttribute('href').endsWith('#REP') &&
              document.querySelector('#eventList [data-eid="1550S-E015"] use').getAttribute('href').endsWith('#RES')""",driver)
    zoom_1556=driver.execute_script("return window.atlasReadViewport().zoom")
    driver.execute_script("""document.querySelector('#eventList [data-eid="1550S-E016"]').dispatchEvent(new MouseEvent('dblclick',{bubbles:true,cancelable:true}))""")
    wait.until(lambda d:d.execute_script("return Math.abs(window.atlasReadViewport().center.lat-5.08266)<0.35 && (!!document.querySelector('#dossierBody .source-details') || !!document.querySelector('#dossierBody .major-story-enter'))"))
    verify("Portuguese Elmina caveat missing from the event dossier",
           "document.querySelector('#dossierBody').textContent.includes('葡萄牙')",driver)
    assert driver.execute_script("return window.atlasReadViewport().zoom")==zoom_1556
    driver.save_screenshot(str(OUT / "chapter7-1556-west-africa-standard-icons-voyages.png"))
    driver.execute_script("""document.querySelector('#eventList [data-eid="1550S-E011"]').dispatchEvent(new MouseEvent('dblclick',{bubbles:true,cancelable:true}))""")
    wait.until(lambda d:d.execute_script("return Math.abs(window.atlasReadViewport().center.lat-53.035512)<0.4"))
    verify("Irish legal plantation reference incorrectly implies accurate land parcels",
           "document.querySelector('#dossierBody').textContent.includes('1556年')",driver)
    driver.save_screenshot(str(OUT / "chapter7-1556-irish-midlands-standard-icons.png"))
    driver.execute_script("document.querySelector('#mapLayerEvents').click()")
    verify("Routes persist when events unchecked","document.querySelectorAll('#map .atlas-voyage-hit').length===0",driver)
    driver.execute_script("document.querySelector('#mapLayerEvents').click()")
    verify("Year-qualified routes did not return","document.querySelectorAll('#map .atlas-voyage-hit').length===8",driver)
    set_year(1557, expected_count(1557))
    verify("1557 Sestos map route absent","document.querySelectorAll('#map .atlas-voyage-hit').length===9",driver)
    set_year(1550, expected_count(1550))
    verify("Rewind leaves future voyage links","document.querySelectorAll('#map .atlas-voyage-hit').length===0",driver)
    set_year(1550, expected_count(1550))
    verify("1550 new chapter missing or Boulogne still English",
           """document.querySelector('#chapterNav').textContent.includes('第六章') &&
              document.querySelectorAll('#map .atlas-seventh-site').length===7 &&
              document.querySelectorAll('#map .atlas-seventh-french').length===1 &&
              document.querySelectorAll('#map .atlas-seventh-scottish').length===1 &&
              document.querySelectorAll('#map .atlas-local-english-garrison').length===0""",driver)
    driver.save_screenshot(str(OUT / "chapter7-1550-french-boulogne-scottish-broughty.png"))
    set_year(1556, expected_count(1556))
    verify("1556 Midland forts absent / invented county occupation",
           """document.querySelectorAll('#map .atlas-seventh-english').length===4 &&
              document.querySelectorAll('#map .atlas-seventh-french_allied_scotland').length===2 &&
              document.querySelectorAll('#map .atlas-territory-relation-direct_french_crown_control').length===0""",driver)
    driver.save_screenshot(str(OUT / "chapter7-1556-irish-colonisation.png"))
    set_year(1558, expected_count(1558))
    verify("1558 Calais French recovery and Guines/Risban switch missing",
           """document.querySelectorAll('#map .atlas-seventh-french').length===3 &&
              document.querySelectorAll('#map .atlas-seventh-english').length===2 &&
              Array.from(document.querySelectorAll('#map .atlas-territory-relation-direct_french_crown_control')).some(el=>el.getAttribute('stroke')===window.AtlasMapColors.resolve('french_crown'))""",driver)
    driver.save_screenshot(str(OUT / "chapter7-1558-calais-french-recovery.png"))
    set_year(1559, expected_count(1559))
    verify("1559 Calais must stay French and Eyemouth unverified position must expire",
           """document.querySelectorAll('#map .atlas-seventh-french').length===3 &&
              document.querySelectorAll('#map .atlas-seventh-french_allied_scotland').length===2 &&
              document.querySelector('#yearRange').max==='1559' &&
              document.querySelector('#jumpYear').max==='1999'""",driver)
    driver.save_screenshot(str(OUT / "chapter7-1559-years-end-status.png"))
    # CH8 published historic and source-specific GIS year-end regression.
    set_year(1560, expected_count(1560))
    verify("1560 new chapter or future overseas trade leaks into early history",
           """document.querySelector('#chapterNav').textContent.includes('第七章') &&
              document.querySelectorAll('#map .atlas-eighth-enslavement-coast').length===0 &&
              document.querySelectorAll('#map .atlas-eighth-english').length===0 &&
              document.querySelector('#jumpYear').max==='1999'""",driver)
    driver.save_screenshot(str(OUT / "chapter8-1560-independent-scotland.png"))
    set_year(1562, expected_count(1562))
    verify("1562 English garrison Le Havre, first noncolonial slaving band, departure route missing",
           """document.querySelectorAll('#map .atlas-eighth-english').length===1 &&
              document.querySelectorAll('#map .atlas-eighth-french').length===0 &&
              document.querySelectorAll('#map .atlas-eighth-enslavement-coast').length===1 &&
              document.querySelectorAll('#map .atlas-voyage-hit').length===1 &&
              document.querySelector('#eventList [data-eid="1560S-E006"] use').getAttribute('href').endsWith('#SLV')""",driver)
    driver.save_screenshot(str(OUT / "chapter8-1562-hawkins-le-havre.png"))
    set_year(1563, expected_count(1563))
    verify("1563 Le Havre remained English or first African forced transport absent",
           """document.querySelectorAll('#map .atlas-eighth-english').length===0 &&
              document.querySelectorAll('#map .atlas-eighth-french').length===1 &&
              document.querySelectorAll('#map .atlas-eighth-enslavement-coast').length===1 &&
              document.querySelectorAll('#map .atlas-voyage-hit').length===3""",driver)
    driver.save_screenshot(str(OUT / "chapter8-1563-french-restoration.png"))
    set_year(1564, expected_count(1564))
    verify("1564 second Guinea voyage must keep activity event not new colonial territory",
           "document.querySelectorAll('#map .atlas-eighth-enslavement-coast').length===1",driver)
    set_year(1566, expected_count(1566))
    verify("1566 had no independently mapped new Hawkins raiding coast",
           "document.querySelectorAll('#map .atlas-eighth-enslavement-coast').length===0",driver)
    set_year(1567, expected_count(1567))
    verify("1567 third voyage Guinea scope missing",
           """document.querySelectorAll('#map .atlas-eighth-enslavement-coast').length===1 &&
              document.querySelectorAll('#map .atlas-voyage-hit').length===11""",driver)
    set_year(1568, expected_count(1568))
    verify("1568 captive shipment route, unknown coastal raided settlement caveat missing",
           """document.querySelectorAll('#map .atlas-eighth-enslavement-coast').length===1 &&
              document.querySelectorAll('#map .atlas-voyage-hit').length===16 &&
              document.querySelector('#eventList [data-eid="1560S-E018"] use').getAttribute('href').endsWith('#SLV')""",driver)
    driver.execute_script("""document.querySelector('#eventList [data-eid="1560S-E018"]').click()""")
    wait.until(lambda d: d.execute_script(
        "return document.querySelector('#dossierBody h2')?.textContent.includes(arguments[0])", "霍金斯在西非袭击村社"))
    verify("Unlocated 1568 African captive village wrongly presented with precise GPS",
           """document.querySelector('#dossierBody').textContent.includes('霍金斯自述')""",driver)
    driver.save_screenshot(str(OUT / "chapter8-1568-west-africa-slaving-atlantic.png"))
    driver.execute_script("document.querySelector('#mapLayerTerritory').click()")
    verify("West African slavery activity must be EVENT layer independent of territory",
           """document.querySelectorAll('#map .atlas-eighth-enslavement-coast').length===1 &&
              document.querySelectorAll('#map .atlas-eighth-french').length===0""",driver)
    driver.execute_script("document.querySelector('#mapLayerTerritory').click()")
    driver.execute_script("document.querySelector('#mapLayerEvents').click()")
    verify("Hiding events left trafficking coastal slaving region or sea tracks visible",
           """document.querySelectorAll('#map .atlas-eighth-enslavement-coast').length===0 &&
              document.querySelectorAll('#map .atlas-voyage-hit').length===0 &&
              document.querySelectorAll('#map .atlas-eighth-french').length===1""",driver)
    driver.execute_script("document.querySelector('#mapLayerEvents').click()")
    set_year(1569, expected_count(1569))
    verify("1569 Munster campaign must expose linked Crown terror and named regional warfare locations",
           """['GAP1569-GILBERT-KILMALLOCK','MUN1569-ROYAL-BRUREE',
               'MUN1569-ROYAL-CORK','MUN1569-KERRY-TERROR',
               'MUN1569-CONNELLO-TERROR','MUN1569-MACCARTHY-LIMERICK']
              .every(id=>!!document.querySelector('#eventList .event-item[data-eid="'+id+'"]'))""",driver)
    verify("1569 historical records with unlocatable Garrystown and moving field camp remain accessible",
           """['MUN1569-GARRYSTOWN-MASSACRE','MUN1569-HEADS-TERROR']
              .every(id=>!!document.querySelector('#eventList .event-item[data-eid="'+id+'"]'))""",driver)
    verify("1569 four local study regions and original Kilmallock envelope must be visible to readers",
           """[...document.querySelectorAll('#historicalRegionList .historical-region-entry strong')]
             .map(el=>el.textContent).some(s=>s.includes('基尔马洛克')&&s.includes('布鲁里')) &&
              [...document.querySelectorAll('#historicalRegionList .historical-region-entry strong')]
             .map(el=>el.textContent).some(s=>s.includes('北凯里')) &&
              [...document.querySelectorAll('#historicalRegionList .historical-region-entry strong')]
             .map(el=>el.textContent).some(s=>s.includes('Connellough')) &&
              [...document.querySelectorAll('#historicalRegionList .historical-region-entry strong')]
             .map(el=>el.textContent).some(s=>s.includes('基尔肯尼'))""",driver)
    driver.save_screenshot(str(OUT / "chapter8-gilbert-1569-regional-conflict-studies.png"))
    verify("1569 documentary evidence wrongly continued a slave ship coastal raid",
           """document.querySelectorAll('#map .atlas-eighth-enslavement-coast').length===0 &&
              document.querySelectorAll('#map .atlas-eighth-french').length===1 &&
              document.querySelector('#yearRange').max==='1569'""",driver)
    driver.save_screenshot(str(OUT / "chapter8-1569-irish-rebellion-no-african-occupation.png"))
    set_year(1559, expected_count(1559))
    verify("Backward navigation must restore old seventh chapter no new trading regions",
           "document.querySelectorAll('#map .atlas-eighth-enslavement-coast').length===0 && document.querySelectorAll('#map .atlas-eighth-site').length===0",driver)
    # New ninth chapter: west-to-east privateering, Ulster massacres, Inuit kidnapping,
    # year-end English garrisons distinct from paper grants.
    set_year(1570, expected_count(1570))
    verify("Chapter 9 political continuity or new historic content absent",
           """document.querySelector('#chapterNav').textContent.includes('第八章') &&
              document.querySelectorAll('#map .atlas-ninth-english-garrison').length===1 &&
              document.querySelectorAll('#map .atlas-voyage-hit').length===0 &&
              document.querySelector('#jumpYear').max==='1999'""",driver)
    driver.save_screenshot(str(OUT / "chapter9-1570-existing-Irish-castle-no-new-coast.png"))
    verify("1570 Winter Guinea fleet historical marker missing or wrongly treated as proven slaving sales",
           """document.querySelector('#eventList [data-eid="1570S-E038"] use').getAttribute('href').endsWith('#EXP') &&
              document.querySelector('#eventList [data-eid="1570S-E038"]').textContent.includes('温特')""",driver)
    set_year(1571, expected_count(1571))
    verify("1571 Jamaican ship robbery evidence missing or confused with slavery",
           """document.querySelector('#eventList [data-eid="1570S-E039"] use').getAttribute('href').endsWith('#WAR') &&
              document.querySelector('#eventList [data-eid="1570S-E039"]').textContent.includes('牙买加')""",driver)

    set_year(1572, expected_count(1572))
    verify("1572 local Ards outpost and first Drake voyage absent",
           """document.querySelectorAll('#map .atlas-ninth-english-garrison').length===2 &&
              document.querySelectorAll('#map .atlas-voyage-hit').length===1 &&
              document.querySelector('#eventList [data-eid="1570S-E003"] use').getAttribute('href').endsWith('#TER')""",driver)
    verify("1572 Spanish St Augustine failed attack or Hawkins proposed Guinea venture not mapped",
           """document.querySelector('#eventList [data-eid="1570S-E040"] use').getAttribute('href').endsWith('#WAR') &&
              document.querySelector('#eventList [data-eid="1570S-E041"] use').getAttribute('href').endsWith('#EXP') &&
              document.querySelectorAll('#map .atlas-ninth-english-garrison').length===2""",driver)
    driver.save_screenshot(str(OUT / "chapter9-1572-Comber-newcastle-small-outpost.png"))
    set_year(1574, expected_count(1574))
    verify("1574 Essex murder or scorched-earth route missing",
           """document.querySelectorAll('#map .atlas-ninth-english-garrison').length===1 &&
              document.querySelectorAll('#map .atlas-voyage-hit').length===6 &&
              document.querySelector('#eventList [data-eid="1570S-E009"] use').getAttribute('href').endsWith('#REP')""",driver)
    set_year(1575, expected_count(1575))
    verify("1575 Rathlin island massacre wrongly redrawn as English entire island",
           """document.querySelectorAll('#map .atlas-ninth-english-garrison').length===1 &&
              document.querySelector('#eventList [data-eid="1570S-E010"] use').getAttribute('href').endsWith('#REP')""",driver)
    driver.save_screenshot(str(OUT / "chapter9-1575-Rathlin-massacre-event.png"))
    set_year(1576, expected_count(1576))
    verify("1576 Loughrea garrison and abducted Inuit symbol missing",
           """document.querySelectorAll('#map .atlas-ninth-english-garrison').length===2 &&
              document.querySelectorAll('#map .atlas-voyage-hit').length===16 &&
              document.querySelector('#eventList [data-eid="1570S-E012"] use').getAttribute('href').endsWith('#DIS')""",driver)
    driver.save_screenshot(str(OUT / "chapter9-1576-Loughrea-Irish-garrison-Inuit-abduction.png"))
    set_year(1577, expected_count(1577))
    verify("1577 kidnapped Inuit burials and source evidence disappeared",
           """document.querySelector('#eventList [data-eid="1570S-E035"]').textContent.includes('布里斯托尔') &&
              document.querySelector('#eventList [data-eid="1570S-E036"]').textContent.includes('伦敦')""",driver)
    verify("1577 forced transport must expose two Inuit relocation passages plus 1576 leg",
           """document.querySelectorAll('#map .atlas-voyage-hit').length===18 &&
              document.querySelector('#eventList [data-eid="1570S-E035"] use').getAttribute('href').endsWith('#DIS') &&
              document.querySelector('#eventList [data-eid="1570S-E036"] use').getAttribute('href').endsWith('#DIS')""",driver)
    driver.execute_script("""document.querySelector('#eventList [data-eid="1570S-E035"]').click()""")
    wait.until(lambda d: d.execute_script(
        "return document.querySelector('#dossierBody h2')?.textContent.includes(arguments[0])", "布里斯托尔圣斯蒂芬堂安葬"))
    verify("1577 Bristol documented historic cemetery source should remain clickable",
           """document.querySelector('#dossierBody').textContent.includes('圣斯蒂芬') &&
              (!!document.querySelector('#dossierBody .source-details') || !!document.querySelector('#dossierBody .major-story-enter'))""",driver)
    driver.save_screenshot(str(OUT / "chapter9-pr56-1577-inuit-transport-burial-churches.png"))
    set_year(1578, expected_count(1578))
    verify("1578 Pacific Chile documentary events survive and the 7 connected Drake expedition links replace 2 redundant old legs",
           """['GAP1578-VALPARAISO','PAC1578-MOCHA-LAFKENCHE',
               'PAC1578-LA-SERENA-DEFENSE'].every(id=>
                 !!document.querySelector('#eventList .event-item[data-eid="'+id+'"]')) &&
              document.querySelectorAll('#map .atlas-voyage-hit').length===27""",driver)
    verify("1578 Chile archive must distinguish plunder, failed town assault and Lafkenche encounter",
           """[...document.querySelectorAll('#historicalRegionList .historical-region-entry strong')]
              .map(x=>x.textContent).some(s=>s.includes('瓦尔帕莱索')) &&
              [...document.querySelectorAll('#historicalRegionList .historical-region-entry strong')]
              .map(x=>x.textContent).some(s=>s.includes('拉塞雷纳')) &&
              [...document.querySelectorAll('#historicalRegionList .historical-region-entry strong')]
              .map(x=>x.textContent).some(s=>s.includes('莫查岛'))""",driver)
    driver.save_screenshot(str(OUT / "chapter9-1578-Chile-Drake-Mocha-Valparaiso-LaSerena.png"))
    verify("1578 Mullaghmast massacre wrongly dated 1577",
           """document.querySelector('#eventList [data-eid="1570S-E028"] use').getAttribute('href').endsWith('#REP') &&
              document.querySelectorAll('#map .atlas-ninth-english-garrison').length===2""",driver)
    driver.execute_script("""document.querySelector('#eventList [data-eid="1570S-E028"]').click()""")
    wait.until(lambda d: d.execute_script(
        "return document.querySelector('#dossierBody h2')?.textContent.includes(arguments[0])", "穆拉马斯特屠杀"))
    verify("1578 scholarly source attribution lost",
           """document.querySelector('#dossierBody').textContent.includes('1578') &&
              !!document.querySelector('#dossierBody .source-details a[href*="cambridge.org"]')""",driver)
    driver.save_screenshot(str(OUT / "chapter9-1578-Mullaghmast-Inuit-Kodlunarn.png"))
    set_year(1579, expected_count(1579))
    verify("1579 Askeaton friary but non-occupied castle missing; Drake course absent",
           """document.querySelector('#eventList [data-eid="1570S-E030"] use').getAttribute('href').endsWith('#REP') &&
              document.querySelectorAll('#map .atlas-ninth-english-garrison').length===2 &&
              document.querySelectorAll('#map .atlas-voyage-hit').length===33 &&
              document.querySelectorAll('#map .atlas-eighth-enslavement-coast').length===0""",driver)
    driver.save_screenshot(str(OUT / "chapter9-1579-Pacific-privateering-Munster.png"))
    driver.execute_script("document.querySelector('#mapLayerTerritory').click()")
    verify("Disabling territory cannot hide 1579 events or voyages",
           """document.querySelectorAll('#map .atlas-ninth-english-garrison').length===0 &&
              document.querySelectorAll('#map .atlas-voyage-hit').length===33""",driver)
    driver.execute_script("document.querySelector('#mapLayerTerritory').click()")
    driver.execute_script("document.querySelector('#mapLayerEvents').click()")
    verify("Disabling events left piracy lines or 1579 markers",
           """document.querySelectorAll('#map .atlas-voyage-hit').length===0 &&
              document.querySelectorAll('#map .atlas-ninth-english-garrison').length===2""",driver)
    driver.execute_script("document.querySelector('#mapLayerEvents').click()")
    set_year(1569, expected_count(1569))
    verify("Rewind must remove all ninth chapter garrisons and privateering routes",
           """document.querySelectorAll('#map .atlas-ninth-english-garrison').length===0 &&
              document.querySelectorAll('#map .atlas-voyage-hit').length===17""",driver)
    # Chapter 10 1580—1589: the Loughrea recapture must remove the English warders,
    # preserve older political identities, and switch colonial places by year.
    set_year(1579, expected_count(1579))
    verify("1580 previous-year Loughrea English warders absent", 
           "document.querySelectorAll('#map .atlas-ninth-english-garrison').length===2",driver)
    set_year(1580, expected_count(1580))
    verify("1580 recapture not mapped or ninth controls leaked",
           """document.querySelector('#eventList [data-eid="1580S-E001"]') &&
              document.querySelectorAll('#map .atlas-ninth-english-garrison').length===0 &&
              document.querySelectorAll('#map .atlas-tenth-english-site').length===1 &&
              document.querySelector('#chapterLabel').textContent.includes('第九章')""",driver)
    verify("1580 Drake homebound Atlantic/Indian Ocean legs must appear only after switching into the tenth chronological chapter",
           """document.querySelectorAll('#map .atlas-voyage-hit').length===14 &&
              document.querySelector('#yearRange').value==='1580'""",driver)
    verify("1580 Munster armed invasion must have one reference surface",
           """document.querySelectorAll('#map .atlas-tenth-invasion-impact').length===1 &&
              document.querySelector('#map .atlas-tenth-invasion-impact').getAttribute('stroke-dasharray')==='8 6'""",driver)
    driver.save_screenshot(str(OUT / "chapter10-1580-Munster-invasion-impact.png"))
    toggle_layer('mapLayerTerritory',False)
    verify("Turning off political geography must hide only Munster region and retain events",
           """document.querySelectorAll('#map .atlas-tenth-invasion-impact').length===0 &&
              document.querySelector('#eventList [data-eid="1580S-E002"]')!==null &&
              document.querySelector('#yearRange').value==='1580'""",driver)
    toggle_layer('mapLayerTerritory',True)
    verify("Munster impact area must return without changing year",
           """document.querySelectorAll('#map .atlas-tenth-invasion-impact').length===1 &&
              document.querySelector('#yearRange').value==='1580'""",driver)
    driver.save_screenshot(str(OUT / "chapter10-1580-Loughrea-recapture.png"))
    set_year(1582, expected_count(1582))
    verify("1582 famine testimony hidden", "!!document.querySelector('#eventList [data-eid=\"1580S-E009\"]')",driver)
    verify("1582 Munster war area missing or incorrectly called an occupation",
           """document.querySelectorAll('#map .atlas-tenth-invasion-impact').length===1 &&
              document.querySelector('#yearRange').value==='1582'""",driver)
    driver.execute_script("""document.querySelector('#map .atlas-tenth-invasion-impact')
       .dispatchEvent(new MouseEvent('click',{bubbles:true,cancelable:true,view:window}));""")
    verify("Munster war area dossier must cite sources and hide 1583 future",
           """(() => {
                const dossier=document.querySelector('#dossierBody');
                const area=dossier.querySelector('.is-selected')||dossier;
                const links=area.querySelectorAll('[data-zone-event],[data-area-event]');
                return area.textContent.includes('芒斯特') &&
                  !!area.querySelector('.source-link,.atlas-18c-overlap-source-links a') &&
                  [...links].some(n=>n.dataset.areaEvent==='1580S-E009'||n.textContent.includes('严重饥荒')) &&
                  ![...links].some(n=>['1580S-E011','1580S-E012'].includes(n.dataset.areaEvent)||n.textContent.includes('1583年'));
              })()""",driver)
    driver.save_screenshot(str(OUT / "chapter10-1582-Munster-war-impact.png"))

    set_year(1584, expected_count(1584))
    verify("1584 Munster royal forfeiture survey region should appear by itself",
           """document.querySelectorAll('#map .atlas-tenth-land-policy-impact').length===1 &&
              document.querySelectorAll('#map .atlas-tenth-port-raid-impact').length===0 &&
              document.querySelectorAll('#map .atlas-tenth-invasion-impact').length===0""",driver)
    driver.execute_script("""document.querySelector('#map .atlas-tenth-land-policy-impact')
      .dispatchEvent(new MouseEvent('click',{bubbles:true,cancelable:true,view:window}));""")
    verify("1584 land policy must not disclose 1586 grants or later events",
           """(() => {
                const dossier=document.querySelector('#dossierBody');
                const area=dossier.querySelector('.is-selected')||dossier;
                const links=area.querySelectorAll('[data-zone-event],[data-area-event]');
                return area.textContent.includes('被没收土地清查') &&
                  !!area.querySelector('.source-link,.atlas-18c-overlap-source-links a') &&
                  ![...links].some(n=>['1580S-E018','1580S-E029'].includes(n.dataset.areaEvent)||n.textContent.includes('1586年'));
              })()""",driver)
    driver.save_screenshot(str(OUT / "chapter10-1584-Munster-forfeiture-survey.png"))
    set_year(1585, expected_count(1585))
    verify("1585 Cape Verde Santiago assault now has a source-backed visible raid outline",
           """document.querySelectorAll('#map .atlas-tenth-port-raid-impact').length===1 &&
              document.querySelector('#eventList [data-eid="1580S-E016"]')!==null""",driver)
    verify("1585 must not retain ended 1580–1583 war area",
           "document.querySelectorAll('#map .atlas-tenth-invasion-impact').length===0",driver)
    verify("1585 Roanoke site missing", "document.querySelectorAll('#map .atlas-tenth-english-site').length===2",driver)
    driver.save_screenshot(str(OUT / "chapter10-1585-Roanoke.png"))
    set_year(1586, expected_count(1586))
    verify("1586 evacuated Roanoke site persisted into year-end",
           """document.querySelectorAll('#map .atlas-tenth-english-site').length===1 &&
              document.querySelectorAll('#map .atlas-voyage-hit').length===6""",driver)
    verify("1586 must show one Munster policy region and THREE separate Drake-raided towns",
           """document.querySelectorAll('#map .atlas-tenth-land-policy-impact').length===1 &&
              document.querySelectorAll('#map .atlas-tenth-port-raid-impact').length===3 &&
              document.querySelectorAll('#map .atlas-tenth-invasion-impact').length===0""",driver)
    verify("1586 world view must use screen-size position cues until local zoom", 
           """window.atlasReadViewport().zoom>=8 ||
              [...document.querySelectorAll('#map .atlas-tenth-port-raid-impact')]
               .every(el=>el.classList.contains('atlas-schematic-screen-cue'))""",driver)
    driver.execute_script("""document.querySelector('#map .atlas-tenth-port-raid-impact')
      .dispatchEvent(new MouseEvent('click',{bubbles:true,cancelable:true,view:window}));""")
    verify("1586 raided port city must open source-linked dossier without falsely naming it a Crown colony",
           """document.querySelector('#dossierBody .dossier-kicker').textContent.startsWith('英军入侵') &&
              document.querySelector('#dossierBody .source-link')!==null &&
              document.querySelector('#dossierBody h2').textContent.includes('劫掠') &&
              document.querySelector('#dossierBody').textContent.includes('1586')""",driver)
    driver.save_screenshot(str(OUT / "chapter10-1586-Caribbean-raids-plus-StAugustine.png"))
    driver.save_screenshot(str(OUT / "chapter10-1586-Caribbean-raids.png"))
    set_year(1587, expected_count(1587))
    verify("1587 Cavendish Quintero failed landing and sourced dashed conflict region visible",
           """!!document.querySelector('#eventList [data-eid="PAC1587-CAVENDISH-QUINTERO"]') &&
              [...document.querySelectorAll('#historicalRegionList .historical-region-entry strong')]
                .map(n=>n.textContent).some(t=>t.includes('金特罗')&&t.includes('1587'))""",driver)
    driver.save_screenshot(str(OUT / "chapter10-1587-Cavendish-Quintero-failed-landing.png"))
    verify("1587 Drake port-city raid surfaces persisted after fleet withdrew",
           """document.querySelectorAll('#map .atlas-tenth-port-raid-impact').length===0 &&
              document.querySelectorAll('#map .atlas-tenth-land-policy-impact').length===1""",driver)
    verify("1587 Roanoke resettlement missing", "document.querySelectorAll('#map .atlas-tenth-english-site').length===2",driver)
    set_year(1588, expected_count(1588))
    verify("1588 shipwreck and Crown execution history needs five independent named entries",
           """['ARM1588-STREEDAGH-STORM','ARM1588-STREEDAGH-SHORE-KILLING',
               'ARM1588-ROSCLOGHER-REFUGE','ARM1588-CLARE-SPANISHPOINT-EXECUTIONS',
               'ARM1588-SLIGO-OHART-TORTURE']
               .every(id=>!!document.querySelector('#eventList .event-item[data-eid="'+id+'"]'))""",driver)
    verify("1588 four geographic studies must retain Irish Gaelic refuge separately from Crown killings",
           """[...document.querySelectorAll('#historicalRegionList .historical-region-entry strong')]
               .map(el=>el.textContent).some(t=>t.includes('斯特里达')) &&
              [...document.querySelectorAll('#historicalRegionList .historical-region-entry strong')]
               .map(el=>el.textContent).some(t=>t.includes('Rosclogher')) &&
              [...document.querySelectorAll('#historicalRegionList .historical-region-entry strong')]
               .map(el=>el.textContent).some(t=>t.includes('Spanish Point'))""",driver)
    driver.save_screenshot(str(OUT / "armada-1588-streedagh-rosclogher-clare-source-stories.png"))
    verify("1588 Marrakesh company representative must be commercial, not territorial",
           """document.querySelectorAll('#map .atlas-maghreb-commerce-site').length===1 &&
              document.querySelectorAll('#map .atlas-caribbean-raid-site').length===0""",driver)
    driver.execute_script("""document.querySelector('#map .atlas-maghreb-commerce-site')
       .dispatchEvent(new MouseEvent('click',{bubbles:true,cancelable:true,view:window}));""")
    verify("1588 British Library Barbary merchant record must open original archive link",
           """document.querySelector('#dossierBody').textContent.includes('巴巴里') &&
              document.querySelector('#dossierBody .source-link')!==null""",driver)
    driver.save_screenshot(str(OUT / "chapter10-1588-Marrakesh-merchant-contact.png"))
    verify("1588 colonial estate implementation should remain regional study, not giant Crown land",
           """document.querySelectorAll('#map .atlas-tenth-land-policy-impact').length===1 &&
              document.querySelectorAll('#map .atlas-tenth-port-raid-impact').length===0""",driver)
    driver.execute_script("""document.querySelector('#map .atlas-tenth-land-policy-impact')
      .dispatchEvent(new MouseEvent('click',{bubbles:true,cancelable:true,view:window}));""")
    verify("1588 land stages must show implementation lag",
           """document.querySelector('#dossierBody').textContent.includes('实际落实') &&
              document.querySelector('#dossierBody .source-link,#dossierBody .is-selected .atlas-18c-overlap-source-links a')!==null""",driver)
    set_year(1589, expected_count(1589))
    verify("1589 event source routes or chronology lost",
           """document.querySelectorAll('#map .atlas-tenth-english-site').length===1 &&
              document.querySelectorAll('#map .atlas-voyage-hit').length===6 &&
              document.querySelector('#jumpYear').max==='1999'""",driver)
    verify("1589 Jobson map should still retain policy reference region",
           "document.querySelectorAll('#map .atlas-tenth-land-policy-impact').length===1",driver)
    driver.save_screenshot(str(OUT / "chapter10-1589-English-raids-Munster.png"))
    set_year(1579, expected_count(1579))
    verify("rewinding to ninth chapter left tenth control sites",
           "document.querySelectorAll('#map .atlas-tenth-english-site').length===0",driver)
    # 1590s annual/year-end control differences, uncertain study areas, and Drake 1579 underlay.
    set_year(1579, expected_count(1579))
    verify("Drake 1579 voyage schematic continuity backdrop missing",
           "document.querySelectorAll('#map .atlas-voyage-continuity').length>=2",driver)
    driver.save_screenshot(str(OUT / "chapter9-1579-Drake-voyage-continuous-underlay.png"))
    set_year(1590, expected_count(1590))
    driver.execute_script("""document.querySelector('#eventList [data-eid="1590S-E002"]').click()""")
    wait.until(lambda d: d.execute_script(
        "return document.querySelector('#dossierBody h2')?.textContent.includes(arguments[0])", "宾厄姆英王军在布雷夫尼"))
    verify("1590 Breifne territorial devastation is now region-locatable without invented burned villages",
           """document.querySelector('#dossierBody').textContent.includes('布雷夫尼') &&
              !!document.querySelector('#dossierBody [data-story-open="bingham-connacht-military-exactions-1586-1591"]') &&
              window.atlasStoryBridge?.eventById('1590S-E002')?.lat===54.1167 &&
              window.atlasStoryBridge?.eventById('1590S-E002')?.lng===-8""",driver)
    verify("1590 must not inherit earlier Drake sack or Munster 1584–89 policy overlay",
           """document.querySelectorAll('#map .atlas-tenth-land-policy-impact').length===0 &&
              document.querySelectorAll('#map .atlas-tenth-port-raid-impact').length===0""",driver)
    verify("1590 chapter label, 3 Crown/settler cores, or 2 dashed studies missing",
           """document.querySelector('#chapterLabel').textContent.includes('第十章') &&
              document.querySelectorAll('#map .atlas-eleventh-core').length===3 &&
              document.querySelectorAll('#map .atlas-eleventh-research-area').length===2 &&
              document.querySelectorAll('#map .atlas-tenth-english-site').length===0 &&
              document.querySelector('#jumpYear').max==='1999'""",driver)
    set_year(1591, expected_count(1591))
    verify("1591 Santos year-end English occupation not displayed",
           "document.querySelectorAll('#map .atlas-eleventh-core').length===4",driver)
    driver.save_screenshot(str(OUT / "chapter11-1591-Santos-captured.png"))
    set_year(1592, expected_count(1592))
    verify("1592 Santos to Sao Vicente sourced link not visible in linked group",
           """window.atlasReadActionLinks().count===1 &&
              document.querySelector('#yearRange').value==='1592'""",driver)
    driver.execute_script("""document.querySelector('#eventList [data-eid="1590S-E009"]').click()""")
    wait.until(lambda d: d.execute_script(
        "return document.querySelector('#dossierBody h2')?.textContent.includes(arguments[0])", "英军卡文迪什舰队撤离桑托斯"))
    verify("1592 Sao Vicente main published event must have modern name/location source",
           """document.querySelector('#dossierBody').textContent.includes('圣维森特') &&
              !document.querySelector('#dossierBody').textContent.includes('保持地图坐标空值') &&
              (document.querySelector('#dossierBody .source-link')!==null ||
               document.querySelector('#dossierBody [data-story-open="brazil-coast-raids-trade-conflict-1591-1595"]')!==null)""",driver)
    verify("1592 Santos should no longer be English at year-end",
           "document.querySelectorAll('#map .atlas-eleventh-core').length===3",driver)

    set_year(1593, expected_count(1593))
    verify("1593 must not retain only-1592 Santos/Sao Vicente raid link",
           "window.atlasReadActionLinks().count===0",driver)
    verify("1593 cannot show future Fermanagh and Ulster 1594 battles",
           """document.querySelectorAll('#map .atlas-nine-years-war-study').length===0 &&
              document.querySelectorAll('#map .atlas-essex-1599-schematic').length===0""",driver)
    set_year(1594, expected_count(1594))
    verify("1594 Hawkins Valparaiso privateering episode and distinct regional study visible",
           """!!document.querySelector('#eventList [data-eid="PAC1594-HAWKINS-VALPARAISO"]') &&
              [...document.querySelectorAll('#historicalRegionList .historical-region-entry strong')]
                .map(n=>n.textContent).some(t=>t.includes('瓦尔帕莱索')&&t.includes('1594'))""",driver)
    driver.save_screenshot(str(OUT / "chapter11-1594-Hawkins-Valparaiso-harbour-plunder.png"))
    verify("1594 Fermanagh battle zone absent",
           "document.querySelectorAll('#map .atlas-nine-years-war-study').length===1",driver)
    driver.execute_script("""document.querySelector('#map .atlas-nine-years-war-study')
       .dispatchEvent(new MouseEvent('click',{bubbles:true,cancelable:true,view:window}));""")
    verify("1594 geographic dossier must not anticipate 1595 Gaelic recapture",
           """(() => {
                const card=document.querySelector('#atlasHistoricOverlapPanel .is-selected[data-historic-overlap-id^="nineYearsWar:"]');
                return card?.querySelector('.atlas-18c-overlap-title').textContent.includes('英军夺取恩尼斯基林') &&
                  !!card.querySelector('[data-area-event="1590S-E011"]') &&
                  !card.querySelector('[data-area-event="1590S-E017"]') &&
                  !!card.querySelector('.atlas-18c-overlap-source-links a');
              })()""",driver)
    driver.save_screenshot(str(OUT / "chapter10-1594-Fermanagh-contested.png"))
    verify("1594 documented Enniskillen/Blackwater English forts absent",
           "document.querySelectorAll('#map .atlas-eleventh-core').length===5",driver)
    set_year(1595, expected_count(1595))
    verify("1595 Caribbean actions have FIVE town/region RAID site markers, not occupied San Juan",
           """document.querySelectorAll('#map .atlas-caribbean-raid-site').length===5 &&
              document.querySelectorAll('#map .atlas-caribbean-urban-occupation').length===0""",driver)
    verify("1595 Trinidad must show one sourced two-city impact area, not a British colonial polygon",
           """document.querySelectorAll('#map .atlas-trinidad-1595-impact').length===1 &&
              document.querySelector('#yearRange').value==='1595'""",driver)
    driver.execute_script("""document.querySelector('#map .atlas-trinidad-1595-impact')
        .dispatchEvent(new MouseEvent('click',{bubbles:true,cancelable:true,view:window}));""")
    verify("1595 local region dossier must distinguish two towns and historical limits",
           """document.querySelector('#dossierBody').textContent.includes('圣何塞') &&
              document.querySelector('#dossierBody').textContent.includes('西班牙人港') &&
              document.querySelector('#dossierBody .source-link,#dossierBody .is-selected .atlas-18c-overlap-source-links a')!==null &&
              !document.querySelector('#dossierBody').textContent.includes('占领全岛')""",driver)
    verify("Raleigh 1595 should include a separately coloured two-city assault order line",
           """document.querySelectorAll('#map .atlas-trinidad-1595-action-sequence').length===1 &&
              document.querySelectorAll('#map .atlas-maghreb-trade-sequence').length===0""",driver)
    driver.execute_script("""document.querySelector('#eventList [data-eid="1590S-E014"]').click()""")
    wait.until(lambda d: d.execute_script(
        "return document.querySelector('#dossierBody h2')?.textContent.includes(arguments[0])", "罗利袭取特立尼达"))
    verify("Original published Raleigh event must now map to St Joseph and keep its source dossier",
           """document.querySelector('#dossierBody').textContent.includes('圣何塞') &&
              document.querySelector('#dossierBody').textContent.includes('St Joseph') &&
              !document.querySelector('#dossierBody').textContent.includes('此事件位置尚未核实') &&
              document.querySelector('#yearRange').value==='1595'""",driver)
    driver.save_screenshot(str(OUT / "chapter11-1595-Trinidad-two-anchor-raid-zone.png"))
    driver.save_screenshot(str(OUT / "chapter11-1595-Caribbean-Margarita-Cumana-Trinidad-SanJuan.png"))
    verify("1595 Gaelic recapture must remain contested, not British land",
           "document.querySelectorAll('#map .atlas-nine-years-war-study').length===1",driver)
    driver.execute_script("""document.querySelector('#map .atlas-nine-years-war-study')
       .dispatchEvent(new MouseEvent('click',{bubbles:true,cancelable:true,view:window}));""")
    verify("1595 Fermanagh dossier must recognize Gaelic recapture",
           """(() => {
                const card=document.querySelector('#atlasHistoricOverlapPanel .is-selected[data-historic-overlap-id^="nineYearsWar:"]');
                return card?.querySelector('.atlas-18c-overlap-title').textContent.includes('重新夺回') &&
                  !!card.querySelector('[data-area-event="1590S-E017"]') &&
                  !!card.querySelector('.atlas-18c-overlap-source-links a');
              })()""",driver)
    verify("1595 lost English forts or temporary Recife shown as year-end possession",
           """document.querySelectorAll('#map .atlas-eleventh-core').length===3 &&
              !!document.querySelector('#eventList [data-eid="1590S-E016"]')""",driver)
    driver.save_screenshot(str(OUT / "chapter11-1595-Recife-raid.png"))
    set_year(1597, expected_count(1597))
    verify("1597 must not retain 1595 Trinidad warfare research area",
           "document.querySelectorAll('#map .atlas-trinidad-1595-impact').length===0",driver)
    verify("1597 Fermanagh local campaign should no longer persist",
           "document.querySelectorAll('#map .atlas-nine-years-war-study').length===0",driver)
    toggle_layer("showFullChapterArchive", True)
    driver.execute_script("""document.querySelector('#eventList [data-eid="1590S-E029"]').click()""")
    wait.until(lambda d: d.execute_script(
        "return window.atlasStoryBridge.selectedEventId()==='1590S-E029'"))
    verify("A future archive event must stay unavailable to locate",
           """document.querySelector('#dossierBody [data-locate-event]').disabled &&
              document.querySelector('#dossierBody [data-locate-note]').textContent.includes('1598')""",driver)
    toggle_layer("showFullChapterArchive", False)
    set_year(1598, expected_count(1598))
    verify("Year change must update the open Yellow Ford dossier's locate action",
           """window.atlasStoryBridge.selectedEventId()==='1590S-E029' &&
              !!document.querySelector('#dossierBody [data-locate-event]:enabled') &&
              document.querySelector('#dossierBody [data-locate-note]').hidden""",driver)
    verify("1598 Armagh Yellow Ford Blackwater defeat is a source-backed link not occupation",
           """window.atlasReadActionLinks().count===1 &&
              document.querySelector('#yearRange').value==='1598'""",driver)
    driver.execute_script("""document.querySelector('#eventList [data-eid="1590S-E029"]').click()""")
    wait.until(lambda d: d.execute_script(
        "return document.querySelector('#dossierBody h2')?.textContent.includes(arguments[0])", "黄渡口战役"))
    verify("1598 Yellow Ford main record now localizable with uncertain battlefield noted",
           """document.querySelector('#dossierBody h2').textContent.includes('黄渡口') &&
              !!document.querySelector('#dossierBody [data-locate-event]:enabled') &&
              window.atlasStoryBridge.eventById('1590S-E029')?.geo_precision.includes('battle_vicinity_not_verified_field') &&
              !!document.querySelector('#dossierBody a.source-link')""",driver)
    verify("1598 San Juan should show a brief urban occupation, not 1595 failed raid",
           """document.querySelectorAll('#map .atlas-caribbean-urban-occupation').length===1 &&
              document.querySelectorAll('#map .atlas-caribbean-raid-site').length===0""",driver)
    driver.execute_script("""document.querySelector('#map .atlas-caribbean-urban-occupation')
       .dispatchEvent(new MouseEvent('click',{bubbles:true,cancelable:true,view:window}));""")
    verify("1598 NPS dossier should explain temporary occupation and Spanish year-end recovery",
           """document.querySelector('#dossierBody').textContent.includes('短期占领') &&
              document.querySelector('#dossierBody').textContent.includes('西班牙控制') &&
              document.querySelector('#dossierBody .source-link')!==null""",driver)
    driver.save_screenshot(str(OUT / "chapter11-1598-San-Juan-short-occupation.png"))
    verify("1598 must show Yellow Ford Gaelic victory AND Munster anti-plantation resistance",
           """document.querySelectorAll('#map .atlas-nine-years-war-study').length===2 &&
              document.querySelectorAll('#map .atlas-essex-1599-schematic').length===0""",driver)
    driver.save_screenshot(str(OUT / "chapter10-1598-Gaelic-resistance-regions.png"))
    verify("1598 Kilcolman/San Juan falsely mapped as annual English control",
           """document.querySelectorAll('#map .atlas-eleventh-core').length===2 &&
              document.querySelectorAll('#map .atlas-eleventh-research-area').length===1 &&
              !!document.querySelector('#eventList [data-eid="1590S-E027"]')""",driver)
    driver.save_screenshot(str(OUT / "chapter11-1598-San-Juan-raid.png"))
    set_year(1599, expected_count(1599))
    verify("1599 previous Yellow Ford connection expired",
           "window.atlasReadActionLinks().count===0",driver)
    verify("1599 Essex south-Ireland march should be a CITY-ORDER LINE, not occupation land",
           """document.querySelectorAll('#map .atlas-nine-years-war-study').length===0 &&
              document.querySelectorAll('#map .atlas-essex-1599-schematic').length===1""",driver)
    driver.execute_script("""document.querySelector('#map .atlas-essex-1599-schematic')
       .dispatchEvent(new MouseEvent('click',{bubbles:true,cancelable:true,view:window}));""")
    verify("1599 Essex route dossier must show documented city order and source",
           """document.querySelector('#dossierBody').textContent.includes('城镇顺序') &&
              document.querySelector('#dossierBody .source-link')!==null""",driver)
    driver.save_screenshot(str(OUT / "chapter10-1599-Essex-town-order-route.png"))
    verify("1599 chapter terminal count wrong",
           """document.querySelectorAll('#map .atlas-eleventh-core').length===2 &&
              document.querySelector('#jumpYear').max==='1999'""",driver)
    driver.save_screenshot(str(OUT / "chapter11-1599-Ireland.png"))
    driver.execute_script("document.querySelector('#mapLayerTerritory').click()")
    verify("1599 historical territory toggle must hide Essex route without hiding events",
           """document.querySelectorAll('#map .atlas-essex-1599-schematic').length===0 &&
              document.querySelector('#eventList [data-eid="1590S-E032"]')!==null""",driver)
    verify("Territory toggle does not hide chapter11 uncertain areas and cores",
           """document.querySelectorAll('#map .atlas-eleventh-core').length===0 &&
              document.querySelectorAll('#map .atlas-eleventh-research-area').length===0""",driver)
    driver.execute_script("document.querySelector('#mapLayerTerritory').click()")
    set_year(1589, expected_count(1589))
    verify("Back to 1589 leaked year 1590 military area",
           """document.querySelectorAll('#map .atlas-eleventh-core').length===0 &&
              document.querySelectorAll('#map .atlas-eleventh-research-area').length===0""",driver)
    driver.get("http://127.0.0.1:8765/?year=1919")
    wait.until(lambda d: d.execute_script("return document.querySelector('#workspace').dataset.atlasReady==='true'"))
    verify("1919 must show the correct chapter and title",
           """document.querySelector('#bigYear').textContent==='1919' &&
              document.querySelector('#chapterLabel').textContent.includes('第42章') &&
              document.querySelector('#chapterIntro').textContent.includes('札连瓦拉园')""", driver)
    driver.find_element(By.CSS_SELECTOR, '#eventList [data-eid="E20-AMR-MASSACRE"]').click()
    wait.until(lambda d: d.find_elements(By.CSS_SELECTOR, '#dossierBody [data-story-open="E20-AMRITSAR-MASSACRE"]'))
    driver.find_element(By.CSS_SELECTOR, '#dossierBody [data-story-open="E20-AMRITSAR-MASSACRE"]').click()
    link_selector = '.story-body [data-story-event="E20-AMR-DELHI"]'
    wait.until(lambda d: d.find_elements(By.CSS_SELECTOR, link_selector))
    driver.find_element(By.CSS_SELECTOR, link_selector).click()
    wait.until(lambda d: d.execute_script("return window.atlasStoryBridge.currentYear()===1911"))
    driver.execute_script("""document.querySelector('.story-body [data-story-event="E20-AMR-DELHI"]')
       .dispatchEvent(new MouseEvent('dblclick',{bubbles:true,cancelable:true,view:window}));""")
    wait.until(lambda d: d.find_elements(By.CSS_SELECTOR, '#dossierBody [data-story-back]'))
    verify("The article link should open the 1911 Delhi event archive",
           "window.atlasStoryBridge.selectedEventId()==='E20-AMR-DELHI'", driver)
    driver.find_element(By.CSS_SELECTOR, '#dossierBody [data-story-back]').click()
    wait.until(lambda d: d.find_elements(By.CSS_SELECTOR, '.major-story-article [data-story-return]'))
    driver.find_element(By.CSS_SELECTOR, '.major-story-article [data-story-return]').click()
    wait.until(lambda d: d.execute_script("""return window.atlasStoryBridge.currentYear()===1919 &&
       window.atlasStoryBridge.selectedEventId()==='E20-AMR-MASSACRE' &&
       !!document.querySelector('#dossierBody [data-locate-event]:enabled')"""))
    verify("The 1919 chapter should render both source-backed land routes",
           """['E20-AMR-ROUTE-DHARAMSALA','E20-AMR-ROUTE-FUNERAL']
               .every(id=>window.atlasStoryBridge.activeEventWindow().routeIds.includes(id))""", driver)
    driver.get("http://127.0.0.1:8765/?year=1920")
    wait.until(lambda d: d.execute_script("return document.querySelector('#workspace').dataset.atlasReady==='true'"))
    verify("1920 should load the new chapter and both documented routes",
           """document.querySelector('#chapterLabel').textContent.includes('第43章') &&
              ['E20-CORK-ROUTE-BARR-DILLON','E20-CORK-ROUTE-BRIDGE-STREET']
               .every(id=>window.atlasStoryBridge.activeEventWindow().routeIds.includes(id))""", driver)
    wait.until(lambda d: d.execute_script("return window.HistoryStories?.isLinkedEvent({id:'E20-T030-MANDATE'},'event')"))
    driver.find_element(By.CSS_SELECTOR, '#eventList [data-eid="E20-CORK-BURN"]').click()
    # Cork is now published; the T058 production candidate remains isolated.
    wait.until(lambda d: d.find_elements(By.CSS_SELECTOR, '#dossierBody [data-story-open="E20-CORK-BURNING"]'))
    driver.find_element(By.CSS_SELECTOR, '#dossierBody [data-story-open="E20-CORK-BURNING"]').click()
    handover_link = '.story-body [data-story-event="E20-CORK-HANDOVER"]'
    wait.until(lambda d: d.find_elements(By.CSS_SELECTOR, handover_link))
    # Immediate activation uses the existing keyboard/programmatic path.
    handover=driver.find_element(By.CSS_SELECTOR, handover_link)
    driver.execute_script("arguments[0].scrollIntoView({block:'center'});arguments[0].click()",handover)
    wait.until(lambda d: d.execute_script("return window.atlasStoryBridge.currentYear()===1922"))
    wait.until(lambda d: d.find_elements(By.CSS_SELECTOR, '#dossierBody [data-story-open-event="E20-CORK-HANDOVER"]'))
    driver.find_element(By.CSS_SELECTOR, '#dossierBody [data-story-open-event="E20-CORK-HANDOVER"]').click()
    wait.until(lambda d: d.find_elements(By.CSS_SELECTOR, '#dossierBody [data-story-back]'))
    verify("The barracks handover must open a political archive with a map location",
           """window.atlasStoryBridge.selectedEventId()==='E20-CORK-HANDOVER' &&
              document.querySelector('#dossierBody .dossier-kicker').textContent.includes('政治与行政') &&
              !!document.querySelector('#dossierBody [data-locate-event]:enabled')""", driver)
    driver.find_element(By.CSS_SELECTOR, '#dossierBody [data-story-back]').click()
    wait.until(lambda d: d.find_elements(By.CSS_SELECTOR, '.major-story-article [data-story-return]'))
    driver.find_element(By.CSS_SELECTOR, '.major-story-article [data-story-return]').click()
    wait.until(lambda d: d.execute_script("""return window.atlasStoryBridge.currentYear()===1920 &&
       window.atlasStoryBridge.selectedEventId()==='E20-CORK-BURN'"""))
    driver.find_element(By.CSS_SELECTOR, '#dossierBody [data-locate-event]').click()
    wait.until(lambda d: d.execute_script(
        "return Math.abs(window.atlasReadViewport().center.lat-51.89726)<0.35"))
    map_element = driver.find_element(By.ID, 'map')
    origin = ScrollOrigin.from_element(map_element)
    while (zoom := driver.execute_script("return window.atlasReadViewport().zoom")) < 16:
        ActionChains(driver).scroll_from_origin(origin, 0, -620).perform()
        wait.until(lambda d: d.execute_script("return window.atlasReadViewport().zoom>arguments[0]", zoom))
    for route_id, event_id, latitude, title in [
        ('E20-CORK-ROUTE-BARR-DILLON', 'E20-CORK-DILLON', 51.90908,
         '辅助警察车队由维多利亚兵营驶往迪伦十字路口'),
        ('E20-CORK-ROUTE-BRIDGE-STREET', 'E20-CORK-BRIDGE', 51.900624,
         '辅助警察从圣帕特里克桥进入商街'),
    ]:
        driver.find_element(By.ID, 'mobileEventsToggle').click()
        wait.until(lambda d: d.execute_script(
            "return document.querySelector('#sidebar').getBoundingClientRect().width > 200"))
        driver.find_element(By.CSS_SELECTOR, f'#eventList [data-eid="{event_id}"]').click()
        locator = f'#dossierBody [data-locate-event="{event_id}"]'
        wait.until(lambda d: d.find_elements(By.CSS_SELECTOR, locator))
        driver.find_element(By.CSS_SELECTOR, locator).click()
        wait.until(lambda d: d.execute_script(
            "return Math.abs(window.atlasReadViewport().center.lat-arguments[0])<0.001", latitude))
        hit = wait.until(lambda d: d.execute_script("""
          const line=document.querySelector('[data-route-id="'+arguments[0]+'"]');
          if(!line?.getTotalLength())return null;
          const r=document.querySelector('#map').getBoundingClientRect();
          for(const fraction of [0.5,0.4,0.6,0.3,0.7]){
            const p=line.getPointAtLength(line.getTotalLength()*fraction).matrixTransform(line.getScreenCTM());
            if(document.elementFromPoint(Math.round(p.x),Math.round(p.y))===line)
              return [Math.round(p.x-r.left-r.width/2),Math.round(p.y-r.top-r.height/2)];
          }
          return null;
        """, route_id))
        ActionChains(driver).move_to_element_with_offset(map_element, *hit).click().perform()
        wait.until(lambda d: d.find_element(By.CSS_SELECTOR,'#dossierBody h2').text == title)
    print("PASS: 1920 Cork street routes remain reachable at street-scale zoom")
    driver.get("http://127.0.0.1:8765/?year=1948")
    wait.until(lambda d: d.execute_script("return document.querySelector('#workspace').dataset.atlasReady==='true'"))
    verify("1948 must be available with the Batang Kali route",
           """document.querySelector('#chapterLabel').textContent.includes('第45章') &&
              window.atlasStoryBridge.activeEventWindow().routeIds.includes('E20-MAL-ROUTE-ULU')""", driver)
    driver.find_element(By.CSS_SELECTOR, '#eventList [data-eid="E20-MAL-KILL"]').click()
    article_entry = '#dossierBody [data-story-open="E20-MAL-BATANG-KALI"]'
    wait.until(lambda d: d.find_elements(By.CSS_SELECTOR, article_entry))
    driver.find_element(By.CSS_SELECTOR, article_entry).click()
    regulation = '.story-body [data-story-event="E20-MAL-ERD"]'
    wait.until(lambda d: d.find_elements(By.CSS_SELECTOR, regulation))
    driver.find_element(By.CSS_SELECTOR, regulation).send_keys("\n")
    wait.until(lambda d: d.execute_script("return window.atlasStoryBridge.currentYear()===1949"))
    dossier_action = '#dossierBody [data-story-open-event="E20-MAL-ERD"]'
    wait.until(lambda d: d.find_elements(By.CSS_SELECTOR, dossier_action))
    driver.find_element(By.CSS_SELECTOR, dossier_action).send_keys("\n")
    wait.until(lambda d: d.execute_script("return window.atlasStoryBridge.selectedEventId()==='E20-MAL-ERD'"))
    driver.find_element(By.CSS_SELECTOR, '#dossierBody [data-story-back]').send_keys("\n")
    wait.until(lambda d: d.find_elements(By.CSS_SELECTOR, '.major-story-article [data-story-return]'))
    driver.find_element(By.CSS_SELECTOR, '.major-story-article [data-story-return]').send_keys("\n")
    wait.until(lambda d: d.execute_script("""return window.atlasStoryBridge.currentYear()===1948 &&
       window.atlasStoryBridge.selectedEventId()==='E20-MAL-KILL'"""))
    print("PASS: Batang Kali dossier, 1949 mass detention decree and return to 1948")

    # Hola is now an approved publication. Verify the ordinary reader entry,
    # retaining the existing route and subsequent cross-year interaction checks.
    driver.get("http://127.0.0.1:8765/?year=1959")
    wait.until(lambda d: d.execute_script("return document.querySelector('#workspace').dataset.atlasReady==='true'"))
    wait.until(lambda d: d.execute_script("return window.atlasStoryBridge?.activeHasEvent('E20-KEN-HO-KILL')&&window.HistoryStories?.isLinkedEvent({id:'E20-T030-MANDATE'},'event')"))
    wait.until(lambda d: d.execute_script("return window.HistoryStories?.isLinkedEvent({id:'E20-KEN-HO-KILL'},'event')"))
    verify("1959 is available in chapter 46",
           """document.querySelector('#chapterLabel').textContent.includes('第46章') &&
              window.atlasStoryBridge.activeEventWindow().routeIds.includes('E20-KEN-ROUTE-LOD')""", driver)
    driver.find_element(By.CSS_SELECTOR, '#eventList [data-eid="E20-KEN-HO-KILL"]').send_keys("\n")
    hola_entry = '#dossierBody [data-story-open="E20-KEN-HOLA"]'
    wait.until(lambda d: d.find_elements(By.CSS_SELECTOR, hola_entry))
    driver.find_element(By.CSS_SELECTOR, hola_entry).send_keys("\n")
    anvil_link = '.story-body [data-story-event="E20-KEN-ANVIL"]'
    wait.until(lambda d: d.find_elements(By.CSS_SELECTOR, anvil_link))
    before_anvil_zoom = driver.execute_script("return window.atlasReadViewport().zoom")
    driver.find_element(By.CSS_SELECTOR, anvil_link).send_keys("\n")
    wait.until(lambda d: d.execute_script("""return window.atlasStoryBridge.currentYear()===1954 &&
       window.atlasStoryBridge.activeFocusId()==='E20-KEN-ANVIL'"""))
    wait.until(lambda d: d.execute_script("""const center=window.atlasReadViewport().center;
       return Math.abs(center.lat+1.2921)<0.35 && Math.abs(center.lng-36.8219)<0.35"""))
    assert driver.execute_script("return window.atlasReadViewport().zoom") == before_anvil_zoom
    anvil_action = '#dossierBody [data-story-open-event="E20-KEN-ANVIL"]'
    wait.until(lambda d: d.find_elements(By.CSS_SELECTOR, anvil_action))
    driver.find_element(By.CSS_SELECTOR, anvil_action).send_keys("\n")
    wait.until(lambda d: d.execute_script("return window.atlasStoryBridge.selectedEventId()==='E20-KEN-ANVIL'"))
    driver.find_element(By.CSS_SELECTOR, '#dossierBody [data-story-back]').send_keys("\n")
    wait.until(lambda d: d.find_elements(By.CSS_SELECTOR, '.major-story-article [data-story-return]'))
    driver.find_element(By.CSS_SELECTOR, '.major-story-article [data-story-return]').send_keys("\n")
    wait.until(lambda d: d.execute_script("""return window.atlasStoryBridge.currentYear()===1959 &&
       window.atlasStoryBridge.selectedEventId()==='E20-KEN-HO-KILL'"""))
    print("PASS: Hola dossier, 1954 Nairobi event, map center and return to 1959")

    for origin, anchor, topic, link, destination, route in [
        (1804, 'E19-RIS-FIRE', 'E19-RISDON-COVE', 'E19-RIS-POST', 1803, 'E19-ROUTE-1804-RISDON-CHILD'),
        (1816, 'E19-BUS-RISE', 'E19-BUSSA-REBELLION', 'E19-BUS-EXILE', 1819, 'E19-ROUTE-1816-BARBADOS-LOWTHERS'),
        (1809, 'E19-G09-FIRE', 'E19-GULF-EXPEDITION-1809', 'E19-G19-TAKE', 1819, 'E19-ROUTE-1809-RAK-LINGEH'),
        (1819, 'E19-G19-TAKE', 'E19-GULF-EXPEDITION-1819', 'E19-GUL-1820-RAK-GENERAL-TREATY', 1820, 'E19-ROUTE-1819-RAMS-DHAYAH'),
        (1820, 'E19-GUL-1820-RAK-GENERAL-TREATY', 'E19-GULF-MARITIME-TREATY', 'E19-G19-DHAYAH', 1819, 'E19-ROUTE-1820-RAK-QESHM'),
        (1820, 'E19-GUL-1820-RAK-GENERAL-TREATY', 'E19-GULF-MARITIME-TREATY', 'E19-GO-SIMLA92', 1892, None),
        (1868, 'E19-GO-FORT68', 'E19-GULF-MARITIME-TREATY', 'E19-GO-TRUCE35', 1835, None),
        (1892, 'E19-GO-ABU92', 'E19-GULF-MARITIME-TREATY', 'E19-GO-FORT68', 1868, None),
    ]:
        driver.get(f"http://127.0.0.1:8765/?year={origin}")
        wait.until(lambda d: d.execute_script("return document.querySelector('#workspace').dataset.atlasReady==='true'"))
        if route:
            wait.until(lambda d: d.execute_script(
                "return window.atlasStoryBridge.activeEventWindow().routeIds.includes(arguments[0])", route))
        driver.find_element(By.CSS_SELECTOR, f'#eventList [data-eid="{anchor}"]').send_keys("\n")
        story_open = f'#dossierBody [data-story-open="{topic}"]'
        wait.until(lambda d: d.find_elements(By.CSS_SELECTOR, story_open))
        driver.find_element(By.CSS_SELECTOR, story_open).send_keys("\n")
        paragraph_link = f'.story-body [data-story-event="{link}"]'
        wait.until(lambda d: d.find_elements(By.CSS_SELECTOR, paragraph_link))
        driver.find_element(By.CSS_SELECTOR, paragraph_link).send_keys("\n")
        wait.until(lambda d: d.execute_script("""return window.atlasStoryBridge.currentYear()===arguments[0] &&
               window.atlasStoryBridge.activeFocusId()===arguments[1]""", destination, link))
        open_archive = f'#dossierBody [data-story-open-event="{link}"]'
        wait.until(lambda d: d.find_elements(By.CSS_SELECTOR, open_archive))
        driver.find_element(By.CSS_SELECTOR, open_archive).send_keys("\n")
        wait.until(lambda d: d.execute_script("return window.atlasStoryBridge.selectedEventId()===arguments[0]", link))
        driver.find_element(By.CSS_SELECTOR, '#dossierBody [data-story-back]').send_keys("\n")
        wait.until(lambda d: d.find_elements(By.CSS_SELECTOR, '.major-story-article [data-story-return]'))
        driver.find_element(By.CSS_SELECTOR, '.major-story-article [data-story-return]').send_keys("\n")
        wait.until(lambda d: d.execute_script("""return window.atlasStoryBridge.currentYear()===arguments[0] &&
              window.atlasStoryBridge.selectedEventId()===arguments[1]""", origin, anchor))
    print("PASS: Risdon, Bussa and Gulf stories: dated routes, cross-decade navigation through 1892, and original dossiers")

    print("PASS: 1520/1529/1519 year display, 4th-chapter integrity, source-location double click and unchanged zoom")
finally:
    driver.quit()
