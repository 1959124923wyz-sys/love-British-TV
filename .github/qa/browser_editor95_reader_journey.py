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
    assert p.locator("#atlasTopicFinderOpen").count()==1 and p.locator("#atlasTopicFinder").count()==1
    assert not p.evaluate("AtlasPublicCopyGuard.visibleWarnings().length")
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
        # First visit with no matching place, then recover with a real query.
        query(p,"ZZZZZZ-NO-TOPIC",touch=touch,keyboard=keyboard)
        assert p.locator(".atlas-topic-result").count()==0
        assert "没有匹配" in p.locator("#atlasTopicStatus").inner_text()
        assert year(p)==1497 and p.evaluate("atlasReadViewport()")==state
        shot(p,name+"-first-no-result")
        query(p,term,2000,touch,keyboard)
        assert p.locator(".atlas-topic-result").count()==0
        assert "1497" in p.locator("#atlasTopicStatus").inner_text()
        assert year(p)==1497 and p.evaluate("atlasReadViewport()")==state
        report("FIRST_VISIT_NO_RESULT_RECOVERY",case=name,year=1497,viewport_unchanged=True)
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


# Paired, counted keyboard paths with the identical event and article.
# Counts are real Playwright key activations, not a predicted minimum: a Tab,
# Shift+Tab, Enter, Escape or Ctrl+A is one gesture; inserting a text field
# is one text-entry gesture regardless of text length (IME not simulated).
class KeysJourney:
    def __init__(self,p,case):
        self.p=p;self.case=case;self.actions=[]
    def key(self,k):
        self.p.keyboard.press(k);self.actions.append(k)
    def text(self,s):
        self.p.keyboard.insert_text(s);self.actions.append("text-entry")
    def reach(self,sel,back=False):
        for _ in range(801):
            if focus_matches(self.p,sel):return
            self.key("Shift+Tab" if back else "Tab")
        raise AssertionError(("cannot reach",sel,focus_state(self.p)))
    def replace(self,s):
        self.key("ControlOrMeta+A");self.text(str(s))
    def counts(self,phase,start):
        actions=self.actions[start:]
        report("KEYBOARD_STEPS",case=self.case,phase=phase,gestures=len(actions),
               tabs=actions.count("Tab")+actions.count("Shift+Tab"),
               text_entries=actions.count("text-entry"),actions=actions)
        return len(self.actions)

def paired_keyboard(browser,url,name,finder=False):
    ctx,p=new_page(browser,1440,900)
    k=KeysJourney(p,name)
    origin="E20-T054-UNION29"
    other="E20-T054-DEV49"
    topic=GAMBIA
    def story_entry(t):
        return f'#dossierBody [data-story-open="{t}"]'
    def story_open(t):
        k.reach(story_entry(t));k.key("Enter")
        p.locator(f'.major-story-article[data-story-id="{t}"]').wait_for(state="visible",timeout=60000)
        p.wait_for_function("!!document.activeElement?.closest('.major-story-article')")
    def search_entry(t,e,y,term,again=False):
        if finder:
            k.reach("#atlasTopicFinderOpen",back=again);k.key("Enter")
            p.locator("#atlasTopicFinder[open]").wait_for()
            assert focus_matches(p,"#atlasTopicQuery")
            k.replace(term);k.reach("#atlasTopicYear");k.replace(y);k.key("Enter")
            result=f'[data-atlas-finder-topic="{t}"][data-atlas-finder-event="{e}"][data-atlas-finder-year="{y}"]'
            p.locator(result).wait_for()
            k.reach(result);k.key("Enter")
            p.wait_for_function("!document.getElementById('atlasTopicFinder').open")
        else:
            if again:
                k.reach("#resetDossier",back=True);k.key("Enter")
            k.reach("#jumpYear");k.replace(y);k.key("Enter")
            p.wait_for_function("y=>atlasStoryBridge.currentYear()===y",arg=y)
            k.reach("#seventeenthEventSearch");k.replace(term)
            row=f'#eventList [data-eid="{e}"]'
            p.locator(row).wait_for(state="visible")
            k.reach(row);k.key("Enter")
        selected(p,e);assert year(p)==y
        p.wait_for_function("document.activeElement?.matches('#dossierBody h2')")
    def read_first():
        sec=p.locator("#story-section-e20-t054-1")
        target=sec.locator("button[data-story-event]").first
        assert target.count()
        eid=target.get_attribute("data-story-event")
        k.reach(f'#story-section-e20-t054-1 button[data-story-event="{eid}"]')
        assert sec.inner_text().strip()
        assert p.locator("#dossierBody").evaluate("(e)=>e.scrollTop")>0
        return sec
    def exit_story(e,y,t):
        k.reach(".major-story-header [data-story-return]",back=True);k.key("Enter")
        selected(p,e)
        p.wait_for_function("y=>atlasStoryBridge.currentYear()===y",arg=y)
        p.wait_for_function("!document.querySelector('.major-story-article')")
        assert focus_matches(p,story_entry(t))
    try:
        p.goto(url,wait_until="domcontentloaded",timeout=90000);ready(p)
        shot(p,name+"-home")
        assert visible(p,"#atlasTopicFinderOpen")==finder
        search_entry(topic,origin,1929,"巴瑟斯特")
        shot(p,name+"-event")
        mark=k.counts("first-event",0)
        story_open(topic)
        mark=k.counts("archive-to-article",mark)
        sec=read_first()
        shot(p,name+"-read-section")
        mark=k.counts("article-to-section",mark)
        # Keyboard reaches the same real geography link on both versions.
        guide=f'.story-geography-guide [data-story-index-event="{other}"]'
        k.reach(guide,back=True);k.key("Enter")
        p.wait_for_function("atlasStoryBridge.currentYear()===1949&&atlasStoryBridge.activeFocusId()==='E20-T054-DEV49'")
        assert focus_matches(p,guide)
        k.reach(f'.story-geography-guide [data-story-open-event="{other}"]');k.key("Enter")
        selected(p,other)
        k.reach("[data-story-back]");k.key("Enter")
        p.locator(f'.major-story-article[data-story-id="{topic}"]').wait_for()
        p.wait_for_function("sel=>document.activeElement?.matches(sel)",arg=guide)
        shot(p,name+"-resume-anchor")
        report("KEYBOARD_CHILD_RESUME",case=name,event=other,year=year(p),exact_focus=True,scroll=p.locator("#dossierBody").evaluate("(e)=>e.scrollTop"))
        mark=k.counts("section-child-archive-resume",mark)
        exit_story(origin,1929,topic)
        shot(p,name+"-exit")
        mark=k.counts("article-to-origin",mark)
        # Reopen the exact same article from its original entry and reach the same
        # section. This is ordinary re-entry, distinct from the child-anchor resume.
        story_open(topic);read_first()
        shot(p,name+"-reopen")
        mark=k.counts("reopen-and-read",mark)
        exit_story(origin,1929,topic)
        mark=k.counts("second-exit",mark)
        # Do not stop at a second search dialog: actually open a different article.
        search_entry(NATAL,"E19-T03-1860-TRURO",1860,"纳塔尔",again=True)
        mark=k.counts("continue-second-event",mark)
        story_open(NATAL)
        p.locator("#story-section-T03-20").wait_for()
        shot(p,name+"-second-article")
        mark=k.counts("second-event-to-article",mark)
        report("PAIRED_KEYBOARD_PASS",case=name,total_gestures=mark,final_year=year(p),final_topic=NATAL)
    except Exception:
        report("PAIRED_KEYBOARD_DIAGNOSTIC",case=name,focus=focus_state(p),year=year(p),actions=k.actions)
        try:shot(p,name+"-failure")
        except Exception:pass
        raise
    finally:ctx.close()

def natal_calendar(browser,url,name):
    # Actual year-control and time-window clicks. No mutations of data or bridge.
    ctx,p=new_page(browser,1440,900)
    try:
        p.goto(url,wait_until="domcontentloaded",timeout=90000);ready(p)
        madras={1860,1864,1878,1896,1897,1898}
        calcutta={1860,1864,1874,1878,1884,1896,1897,1898,1899}
        for y in (1859,1860,1861,1863,1864,1865,1871,1874,1878,1884,1896,1897,1898,1899,1900):
            p.locator("#jumpYear").fill(str(y));p.locator("#jumpYear").press("Enter")
            p.wait_for_function("y=>atlasStoryBridge.currentYear()===y",arg=y)
            expected=({"LR04-MADRAS"} if y in madras else set())|({"LR04-CALCUTTA"} if y in calcutta else set())
            for button,mode in (("#showYearEventsOnly","year"),("#showRollingFourYears","rolling4"),("#showDecadeEventsToYear","decade")):
                click(p,button)
                audit=p.evaluate("atlasStoryBridge.activeEventWindow()")
                actual=[x for x in audit["routeIds"] if x.startswith("LR04-")]
                assert audit["mode"]==mode and len(actual)==len(expected) and set(actual)==expected,(name,y,mode,actual,expected)
            report("NATAL_EXACT_YEAR",case=name,year=y,modes=3,ids=sorted(expected))
        shot(p,name+"-1900")
    finally:ctx.close()


def refresh_and_permissions(browser,url,name,finder=False,w=1440,h=900,touch=False):
    """Original share/refresh contract from a real search-selected article."""
    from urllib.parse import urlsplit,parse_qs,urlencode
    ctx,p=new_page(browser,w,h,touch)
    try:
        p.goto(url,wait_until="domcontentloaded",timeout=90000);ready(p)
        eid="E19-T03-1860-TRURO"
        if finder:
            open_finder(p,touch)
            query(p,"纳塔尔",None,touch)
            result=f'[data-atlas-finder-topic="{NATAL}"]'
            p.locator(result).wait_for()
            assert year(p)==1497
            assert p.locator(result).get_attribute("data-atlas-finder-year")=="1860"
            eid=p.locator(result).get_attribute("data-atlas-finder-event")
            assert eid in NATAL_EVENTS
            click(p,result,touch)
        else:
            p.locator("#jumpYear").fill("1860");p.locator("#jumpYear").press("Enter")
            p.wait_for_function("atlasStoryBridge.currentYear()===1860")
            if w<=680 and not visible(p,"#seventeenthEventSearch"):click(p,"#mobileEventsToggle",touch)
            p.locator("#seventeenthEventSearch").fill("纳塔尔")
            click(p,f'#eventList [data-eid="{eid}"]',touch)
        selected(p,eid)
        open_story(p,NATAL,touch)
        sec=p.locator("#story-section-T03-20");sec.scroll_into_view_if_needed()
        # Read at a nonzero scroll and preserve the real existing story URL.
        body=p.locator("#dossierBody")
        before=body.evaluate("(e)=>e.scrollTop")
        share=p.url;params=parse_qs(urlsplit(share).query)
        assert before>0 and params.get("story")==[NATAL] and params.get("event")==[eid] and params.get("year")==["1860"],(name,before,share)
        shot(p,name+"-before-refresh")
        p.reload(wait_until="domcontentloaded");ready(p,1860)
        p.locator(f'.major-story-article[data-story-id="{NATAL}"]').wait_for(state="visible",timeout=60000)
        p.wait_for_function("s=>Math.abs(document.getElementById('dossierBody').scrollTop-s)<=4",arg=before)
        shot(p,name+"-after-refresh")
        report("REFRESH_RESUMES_ARTICLE",case=name,event=eid,year=year(p),before=before,after=body.evaluate("(e)=>e.scrollTop"))
        return_archive(p,eid,1860,touch)
        # Actual published index entries must be kept separate from unapproved topics.
        if finder:
            open_finder(p,touch)
            assert p.locator("#atlasTopicQuery").input_value()=="" # query is session-page state, not a new persistence feature
            denied=[("鸦片","E19-OPIUM-TRADE-CRISIS"),("贝宁","E19-BENIN-PALACE-LOOTING"),("缅甸","E19-BURMA-THIRD-WAR"),("圆明园","E19-PEKING-LOOT-AND-CONVENTION")]
            for term,tid in denied:
                query(p,term,None,touch)
                assert not p.locator(f'[data-atlas-finder-topic="{tid}"]').count(),tid
                assert year(p)==1860
            click(p,"#atlasTopicFinderClose",touch)
            # Existing ordinary share URL must also reject unpublished records.
        p.goto(url+"?"+urlencode({"year":1839,"story":"E19-OPIUM-TRADE-CRISIS","event":"E19-OP-1839-PATNA-MONOPOLY"}),wait_until="domcontentloaded")
        ready(p,1839)
        assert not p.locator('.major-story-article[data-story-id="E19-OPIUM-TRADE-CRISIS"]').count()
        report("UNAPPROVED_STORY_BLOCKED",case=name,finder_queries=4 if finder else 0,direct_share=True)
    except Exception:
        try:shot(p,name+"-failure")
        except Exception:pass
        raise
    finally:ctx.close()


def early_cross_century(browser):
    # Actual approved early-era story, then continue across to the twentieth century.
    ctx,p=new_page(browser,1440,900)
    try:
        p.goto(CANDIDATE,wait_until="domcontentloaded",timeout=90000);ready(p)
        open_finder(p)
        query(p,"卡博特",None)
        topic="cabot-bristol-atlantic-voyages-1496-1498"
        sel=f'[data-atlas-finder-topic="{topic}"]'
        p.locator(sel).wait_for()
        assert p.locator(sel).count()==1
        eid=p.locator(sel).get_attribute("data-atlas-finder-event")
        y=int(p.locator(sel).get_attribute("data-atlas-finder-year"))
        # Exact event-title match ranks ahead of topic-title-only matches.
        # The unknown-year result is the registered second departure, 1498.
        assert (eid,y)==("departure-1498",1498),(eid,y)
        assert year(p)==1497
        assert not p.evaluate("AtlasPublicCopyGuard.visibleWarnings().length")
        shot(p,"integrated-cabot-search")
        click(p,sel);selected(p,eid)
        assert year(p)==1498
        open_story(p,topic)
        assert p.locator(".major-story-article").inner_text().strip()
        assert not p.evaluate("AtlasPublicCopyGuard.visibleWarnings().length")
        shot(p,"integrated-cabot-reading")
        return_archive(p,eid,y)
        # Explicit 1497 refinement must still find an actual registered entry.
        open_finder(p)
        query(p,"卡博特",1497)
        p.locator(sel).wait_for()
        eid=p.locator(sel).get_attribute("data-atlas-finder-event")
        y=int(p.locator(sel).get_attribute("data-atlas-finder-year"))
        assert eid in {"patent-1496","bristol-sail-1497","landfall-1497","return-1497"} and y==1497,(eid,y)
        assert year(p)==1498
        shot(p,"integrated-cabot-1497-refine")
        click(p,sel);selected(p,eid)
        assert year(p)==1497
        open_story(p,topic)
        assert p.locator(".major-story-article").inner_text().strip()
        assert not p.evaluate("AtlasPublicCopyGuard.visibleWarnings().length")
        return_archive(p,eid,y)
        open_finder(p)
        query(p,"冈比亚",1929)
        sel=f'[data-atlas-finder-topic="{GAMBIA}"]'
        p.locator(sel).wait_for()
        eid=p.locator(sel).get_attribute("data-atlas-finder-event")
        assert eid in GAMBIA_EVENTS
        click(p,sel);selected(p,eid)
        open_story(p,GAMBIA)
        p.locator("#story-section-e20-t054-1").wait_for()
        assert year(p)==1929
        assert not p.evaluate("AtlasPublicCopyGuard.visibleWarnings().length")
        return_archive(p,eid,1929)
        report("INTEGRATED_EARLY_TO_MODERN_PASS",years=[1498,1497,1929],single_entry=True,reader_warnings=0)
    except Exception:
        try:shot(p,"integrated-cabot-failure")
        except Exception:pass
        raise
    finally:ctx.close()

with sync_playwright() as pw:
    browser=pw.chromium.launch(headless=True,args=["--no-sandbox","--disable-dev-shm-usage"])
    failures=[]
    cases=[
        ("paired-keyboard-baseline",lambda:paired_keyboard(browser,BASE,"paired-keyboard-baseline")),
        ("paired-keyboard-candidate",lambda:paired_keyboard(browser,CANDIDATE,"paired-keyboard-candidate",True)),
        ("calendar-baseline",lambda:natal_calendar(browser,BASE,"calendar-baseline")),
        ("calendar-candidate",lambda:natal_calendar(browser,CANDIDATE,"calendar-candidate")),
        ("early-cross-century",lambda:early_cross_century(browser)),
        ("refresh-baseline",lambda:refresh_and_permissions(browser,BASE,"refresh-baseline")),
        ("refresh-candidate",lambda:refresh_and_permissions(browser,CANDIDATE,"refresh-candidate",True)),
        ("refresh-narrow",lambda:refresh_and_permissions(browser,CANDIDATE,"refresh-narrow",True,640,850)),
        ("refresh-touch",lambda:refresh_and_permissions(browser,CANDIDATE,"refresh-touch",True,390,844,True)),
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
