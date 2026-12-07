"""Reader journey against the exact deployed base and candidate. No mocked fetch or JS clicks/focus."""
import json,os,time,traceback
from pathlib import Path
from playwright.sync_api import sync_playwright,TimeoutError as PWTimeout

OUT=Path("browser-smoke-results")
OUT.mkdir(exist_ok=True)
BASE="http://127.0.0.1:8766/"
CANDIDATE="http://127.0.0.1:8765/"
LIVE="https://1959124923wyz-sys.github.io/love-British-TV/"
NATAL="E19-T03-INDIAN-INDENTURE-PLANTATION-LABOUR-1834-1899"
NATAL_EVENTS={"E19-T03-1860-TRURO","E19-T03-1860-BELVEDERE"}
GAMBIA="E20-T054-GAMBIA-GROUNDNUT-TAX-LABOUR-1900-1965"
GAMBIA_EVENTS={"E20-T054-UNION29","E20-T054-STR29"}
records=[]
def report(label,**details):
    records.append({"check":label,**details})
    print(label,json.dumps(details,ensure_ascii=False),flush=True)
def shot(p,name):
    p.screenshot(path=str(OUT/f"reader-journey-{name}.png"))
def ready(p,y=1497):
    p.wait_for_function("""y=>document.getElementById('workspace')?.dataset.atlasReady==='true'&&atlasStoryBridge.currentYear()===y&&window.HistoryStories?.isLinkedEvent({id:'E19-T03-1860-TRURO'},'event')""",arg=y,timeout=240000)
def year(p):return p.evaluate("atlasStoryBridge.currentYear()")
def selected(p,eid):
    p.wait_for_function("eid=>atlasStoryBridge.selectedEventId()===eid",arg=eid,timeout=30000)
def visible(p,sel):
    return p.locator(sel).first.is_visible()
def focus_matches(p,sel):
    return p.evaluate("sel=>document.activeElement?.matches(sel)",sel)
def focus_state(p):
    return p.evaluate("""()=>{const e=document.activeElement;return {id:e?.id,tag:e?.tagName,article:!!e?.closest('.major-story-article'),panel:e?.closest('#dossier')?'dossier':e?.closest('#sidebar')?'sidebar':'',inert:!!e?.closest('[inert]')}}""")
def reach(p,sel,back=False,limit=400):
    for n in range(limit+1):
        if focus_matches(p,sel):return n
        p.keyboard.press("Shift+Tab" if back else "Tab")
    raise AssertionError(("keyboard cannot reach",sel,focus_state(p)))
def click(p,sel,touch=False):
    l=p.locator(sel).first
    l.tap() if touch else l.click()
def new_page(browser,w,h,touch=False):
    ctx=browser.new_context(viewport={"width":w,"height":h},has_touch=touch,is_mobile=False)
    p=ctx.new_page();p.set_default_timeout(30000)
    return ctx,p
def layout_ok(p):
    return p.evaluate("""()=>{const h=document.querySelector('.masthead').getBoundingClientRect(),r=document.getElementById('atlasTopicFinderOpen')?.getBoundingClientRect(),e=document.getElementById('mobileEventsToggle').getBoundingClientRect();return !!r&&r.left>=h.left&&r.right<=h.right+1&&(!e.width||r.right<=e.left+1)&&document.documentElement.scrollWidth<=innerWidth+1;}""")
def open_story(p,topic,touch=False,keyboard=False):
    sel=f'#dossierBody [data-story-open="{topic}"]'
    if keyboard:
        reach(p,sel);p.keyboard.press("Enter")
    else:click(p,sel,touch)
    p.locator(f'.major-story-article[data-story-id="{topic}"]').wait_for(state="visible",timeout=60000)
def read_section(p,topic,name,touch=False,keyboard=False):
    sec=p.locator("#story-section-T03-20" if topic==NATAL else "#story-section-e20-t054-1")
    sec.wait_for()
    if keyboard:
        # The keyboard reader retains focus after the actual activation.
        p.wait_for_function("!!document.activeElement?.closest('.major-story-article')")
        # Use normal Tab stops to reach a real in-text event in the first section.
        target=sec.locator("button[data-story-event]").first
        if target.count():
            eid=target.get_attribute("data-story-event")
            reach(p,f'#{sec.get_attribute("id")} button[data-story-event="{eid}"]')
        else:
            p.keyboard.press("PageDown")
    else:sec.scroll_into_view_if_needed()
    assert sec.inner_text().strip(),name
    report("READ_SECTION",case=name,section=sec.get_attribute("id"),chars=len(sec.inner_text()),scroll=p.locator("#dossierBody").evaluate("(e)=>e.scrollTop"))
    shot(p,name+"-reading")
def return_archive(p,eid,y,touch=False,keyboard=False):
    sel=".major-story-header [data-story-return]"
    if keyboard:reach(p,sel,back=True);p.keyboard.press("Enter")
    else:click(p,sel,touch)
    selected(p,eid)
    p.wait_for_function("y=>atlasStoryBridge.currentYear()===y",arg=y)
    assert not p.locator(".major-story-article").count()
def baseline(browser,url,name,w,h,touch=False,keyboard=False,live=False):
    ctx,p=new_page(browser,w,h,touch)
    try:
        try:
            p.goto(url,wait_until="domcontentloaded",timeout=90000)
            ready(p)
        except (PWTimeout,Exception) as exc:
            if not live:raise
            report("LIVE_UNAVAILABLE",error=str(exc)[:600],url=url)
            return
        assert not visible(p,"#atlasTopicFinderOpen")
        assert not visible(p,"#seventeenthEventSearch")
        shot(p,name+"-home")
        report("BASELINE_FIND",case=name,year=year(p),global_topic_entry=False,local_search_visible=False,viewport=[w,h],url=p.url)
        y=1929 if keyboard else 1860
        term="巴瑟斯特" if keyboard else "纳塔尔"
        eid="E20-T054-UNION29" if keyboard else "E19-T03-1860-TRURO"
        topic=GAMBIA if keyboard else NATAL
        if keyboard:
            reach(p,"#jumpYear");p.keyboard.press("ControlOrMeta+A");p.keyboard.type(str(y));p.keyboard.press("Enter")
        else:
            p.locator("#jumpYear").fill(str(y));p.locator("#jumpYear").press("Enter")
        p.wait_for_function("y=>atlasStoryBridge.currentYear()===y",arg=y)
        if w<=680 and not visible(p,"#seventeenthEventSearch"):click(p,"#mobileEventsToggle",touch)
        if keyboard:reach(p,"#seventeenthEventSearch");p.keyboard.insert_text(term)
        else:p.locator("#seventeenthEventSearch").fill(term)
        row=f'#eventList [data-eid="{eid}"]'
        if keyboard:reach(p,row);p.keyboard.press("Enter")
        else:click(p,row,touch)
        selected(p,eid)
        open_story(p,topic,touch,keyboard)
        read_section(p,topic,name,touch,keyboard)
        return_archive(p,eid,y,touch,keyboard)
        report("BASELINE_PATH_PASS",case=name,event=eid,year=year(p),focus=focus_state(p),requires_known_year=True)
        shot(p,name+"-return")
    finally:ctx.close()
def open_finder(p,touch=False,keyboard=False):
    if keyboard:reach(p,"#atlasTopicFinderOpen");p.keyboard.press("Enter")
    else:click(p,"#atlasTopicFinderOpen",touch)
    p.locator("#atlasTopicFinder[open]").wait_for()
    assert focus_matches(p,"#atlasTopicQuery")
def query(p,term,y=None,touch=False,keyboard=False):
    if keyboard:
        reach(p,"#atlasTopicQuery");p.keyboard.press("ControlOrMeta+A");p.keyboard.insert_text(term)
        reach(p,"#atlasTopicYear");p.keyboard.press("ControlOrMeta+A")
        if y is not None:p.keyboard.type(str(y))
        else:p.keyboard.press("Backspace")
        p.keyboard.press("Enter")
    else:
        p.locator("#atlasTopicQuery").fill(term)
        p.locator("#atlasTopicYear").fill("" if y is None else str(y))
        click(p,"#atlasTopicSearch",touch)
    p.wait_for_function("document.getElementById('atlasTopicSearch')&&!document.getElementById('atlasTopicSearch').disabled")
def candidate(browser,name,w,h,touch=False,keyboard=False):
    ctx,p=new_page(browser,w,h,touch)
    try:
        p.goto(CANDIDATE,wait_until="domcontentloaded",timeout=90000);ready(p)
        assert layout_ok(p),("masthead overflow",name)
        topic=GAMBIA if keyboard else NATAL
        term="冈比亚" if keyboard else "纳塔尔"
        y=1929 if keyboard else 1860
        eids=GAMBIA_EVENTS if keyboard else NATAL_EVENTS
        # Native Escape: no year or map movement, exact focus restoration.
        state=p.evaluate("atlasReadViewport()")
        open_finder(p,touch,keyboard)
        if keyboard:
            # One complete tab cycle stays inside native dialog (BODY can be transient).
            for _ in range(8):
                p.keyboard.press("Tab")
                assert p.evaluate("document.activeElement===document.body||!!document.activeElement.closest('#atlasTopicFinder')")
        p.keyboard.press("Escape")
        p.wait_for_function("!document.getElementById('atlasTopicFinder').open&&document.activeElement?.id==='atlasTopicFinderOpen'")
        assert year(p)==1497 and p.evaluate("atlasReadViewport()")==state
        assert focus_matches(p,"#atlasTopicFinderOpen")
        open_finder(p,touch,keyboard)
        # Unknown date is the key improvement: discover the topic from the opening year.
        query(p,term,touch=touch,keyboard=keyboard)
        result=f'[data-atlas-finder-topic="{topic}"]'
        p.locator(result).wait_for()
        discovered=p.locator(result).get_attribute("data-atlas-finder-year")
        assert year(p)==1497
        shot(p,name+"-discover")
        report("CROSS_ERA_DISCOVERY",case=name,term=term,entry_year=discovered,unchanged_year=year(p))
        # Date refinement must keep all resulting anchors in that exact year.
        query(p,term,y,touch,keyboard)
        p.locator(result).wait_for()
        assert all(int(v)==y for v in p.locator("[data-atlas-finder-year]").evaluate_all("(es)=>es.map(e=>e.dataset.atlasFinderYear)"))
        eid=p.locator(result).get_attribute("data-atlas-finder-event")
        assert eid in eids,(name,eid)
        if keyboard:reach(p,result);p.keyboard.press("Enter")
        else:click(p,result,touch)
        selected(p,eid)
        p.locator("#atlasTopicFinder[open]").wait_for(state="hidden")
        assert year(p)==y
        if keyboard:p.wait_for_function("document.activeElement?.matches('#dossierBody h2')")
        open_story(p,topic,touch,keyboard)
        read_section(p,topic,name,touch,keyboard)
        # Cancel the finder while reading: article and scroll position must survive.
        if keyboard:
            reach(p,"#atlasTopicFinderOpen",back=True)
            # Tab navigation itself may scroll; measure the actual opening state.
            reading_scroll=p.locator("#dossierBody").evaluate("(e)=>e.scrollTop")
            p.keyboard.press("Enter")
        else:
            reading_scroll=p.locator("#dossierBody").evaluate("(e)=>e.scrollTop")
            click(p,"#atlasTopicFinderOpen",touch)
        p.locator("#atlasTopicFinder[open]").wait_for()
        if keyboard:p.keyboard.press("Escape")
        else:click(p,"#atlasTopicFinderClose",touch)
        p.wait_for_function("!document.getElementById('atlasTopicFinder').open&&document.activeElement?.id==='atlasTopicFinderOpen'")
        assert year(p)==y and visible(p,f'.major-story-article[data-story-id="{topic}"]')
        p.wait_for_function("s=>Math.abs(document.getElementById('dossierBody').scrollTop-s)<=4",arg=reading_scroll)
        report("CANCEL_PRESERVES_READING",case=name,year=y,scroll=reading_scroll)
        if w<=680:
            scroll=p.locator("#dossierBody").evaluate("(e)=>e.scrollTop")
            click(p,"#atlasMobilePeekMap",touch)
            p.locator("#atlasMobileResumeDossier").wait_for(state="visible")
            click(p,"#atlasMobileResumeDossier",touch)
            p.locator(".major-story-article").wait_for(state="visible")
            p.wait_for_function("s=>Math.abs(document.getElementById('dossierBody').scrollTop-s)<=4",arg=scroll)
        if keyboard:
            # The finder returns to the masthead, so re-enter the article by forward Tab.
            reach(p,".major-story-header [data-story-return]")
            p.keyboard.press("Enter")
            selected(p,eid)
            assert year(p)==y and not p.locator(".major-story-article").count()
        else:return_archive(p,eid,y,touch,keyboard)
        # Continue browsing from the existing archive without reconstructing the article.
        if keyboard:reach(p,"#atlasTopicFinderOpen",back=True);p.keyboard.press("Enter")
        else:click(p,"#atlasTopicFinderOpen",touch)
        assert p.locator("#atlasTopicQuery").input_value()==term
        assert p.locator("#atlasTopicYear").input_value()==str(y)
        assert p.locator(result).count()==1
        # Empty result and invalid dates never move the active historical frame.
        if not keyboard:
            query(p,"ZZZZZZ-NO-TOPIC",y,touch)
            assert p.locator(".atlas-topic-result").count()==0 and year(p)==y
            query(p,"纳塔尔",2000,touch)
            assert p.locator(".atlas-topic-result").count()==0 and year(p)==y
            assert "1497" in p.locator("#atlasTopicStatus").inner_text()
            query(p,"鸦片",None,touch)
            assert not p.locator('[data-atlas-finder-topic="E19-OPIUM-TRADE-CRISIS"]').count()
            # Second meaningful destination, exact event/region and same reader path.
            other=GAMBIA if topic==NATAL else NATAL
            term2="冈比亚" if topic==NATAL else "纳塔尔"
            y2=1929 if topic==NATAL else 1860
            query(p,term2,y2,touch)
            next_result=f'[data-atlas-finder-topic="{other}"]'
            p.locator(next_result).wait_for()
            eid2=p.locator(next_result).get_attribute("data-atlas-finder-event")
            click(p,next_result,touch);selected(p,eid2)
            assert year(p)==y2
            report("CONTINUED_EXPLORING",case=name,from_event=eid,to_event=eid2,year=y2)
        else:
            p.keyboard.press("Escape")
            p.wait_for_function("!document.getElementById('atlasTopicFinder').open&&document.activeElement?.id==='atlasTopicFinderOpen'")
            assert year(p)==y and p.evaluate("atlasStoryBridge.selectedEventId()")==eid
            assert p.locator("#atlasTopicQuery").input_value()==term
            assert p.locator("#atlasTopicYear").input_value()==str(y)
            assert focus_matches(p,"#atlasTopicFinderOpen")
            report("CONTINUED_EXPLORING",case=name,year=y,focus=focus_state(p),retained_query=True)
        shot(p,name+"-continue")
        report("CANDIDATE_PATH_PASS",case=name,first_event=eid,viewport=[w,h],touch=touch,keyboard=keyboard)
    except Exception:
        shot(p,name+"-failure");raise
    finally:ctx.close()

with sync_playwright() as pw:
    browser=pw.chromium.launch(headless=True,args=["--no-sandbox","--disable-dev-shm-usage"])
    failures=[]
    cases=[
        ("baseline-desktop",lambda:baseline(browser,BASE,"baseline-desktop",1440,900)),
        ("baseline-narrow",lambda:baseline(browser,BASE,"baseline-narrow",640,850)),
        ("baseline-keyboard",lambda:baseline(browser,BASE,"baseline-keyboard",1440,900,keyboard=True)),
        ("candidate-desktop",lambda:candidate(browser,"candidate-desktop",1440,900)),
        ("candidate-narrow",lambda:candidate(browser,"candidate-narrow",640,850)),
        ("candidate-keyboard",lambda:candidate(browser,"candidate-keyboard",1440,900,keyboard=True)),
        ("candidate-touch",lambda:candidate(browser,"candidate-touch",390,844,touch=True)),
        ("live-desktop",lambda:baseline(browser,LIVE,"live-desktop",1440,900,live=True)),
    ]
    try:
        for name,fn in cases:
            try:fn()
            except Exception as exc:
                failures.append(name)
                report("FAIL",case=name,error=str(exc)[:1000])
                traceback.print_exc()
    finally:
        browser.close()
        (OUT/"reader-journey-results.json").write_text(json.dumps({"records":records,"failures":failures},ensure_ascii=False,indent=2),encoding="utf-8")
    assert not failures,failures
