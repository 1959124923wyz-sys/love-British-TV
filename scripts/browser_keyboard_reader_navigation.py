"""Desktop keyboard-only visitor journey. JS is read-only observation, never focus/click."""
import json,os,time
from pathlib import Path
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait

out=Path('browser-smoke-results');out.mkdir(exist_ok=True)
opts=Options()
for arg in ('--headless=new','--no-sandbox','--disable-dev-shm-usage','--disable-gpu','--window-size=1780,1020'):opts.add_argument(arg)
driver=webdriver.Chrome(options=opts);wait=WebDriverWait(driver,120);js=driver.execute_script
base=os.environ.get('ATLAS_TEST_URL','http://127.0.0.1:8765/')
origin='E20-T054-UNION29';other='E20-T054-DEV49';topic='E20-T054-GAMBIA-GROUNDNUT-TAX-LABOUR-1900-1965'
issues=[];hidden=set()
def key(*keys):
    ActionChains(driver).send_keys(*keys).perform()
def focus():
    return js("""const e=document.activeElement,w=document.getElementById('workspace');
      return {tag:e?.tagName,id:e?.id||'',cls:typeof e?.className==='string'?e.className:'',eid:e?.dataset?.eid||'',story:e?.dataset?.storyOpen||'',guide:e?.dataset?.storyIndexEvent||'',back:e?.hasAttribute('data-story-back'),ret:e?.hasAttribute('data-story-return'),panel:e?.closest('#sidebar')?'sidebar':e?.closest('#dossier')?'dossier':'',hidden:!!((e?.closest('#sidebar')&&w.classList.contains('sidebar-collapsed'))||(e?.closest('#dossier')&&w.classList.contains('dossier-collapsed')))}""")
def matches(sel):
    return js('return !!document.activeElement?.matches(arguments[0])',sel)
def record(name,ok,detail=None):
    print(('PASS ' if ok else 'REPRO ')+name,json.dumps(detail if detail is not None else focus(),ensure_ascii=False),flush=True)
    if not ok:issues.append(name)
def settle():time.sleep(.35)
def reach(sel,back=False,limit=700):
    for i in range(limit+1):
        if matches(sel):
            print('KEYBOARD reached',sel,'tabs',i,flush=True);return
        state=focus()
        if state['hidden']:hidden.add(state['panel'])
        if back:ActionChains(driver).key_down(Keys.SHIFT).send_keys(Keys.TAB).key_up(Keys.SHIFT).perform()
        else:key(Keys.TAB)
    raise AssertionError('Cannot reach '+sel+' focus='+repr(focus()))
def year():return js('return window.atlasStoryBridge.currentYear()')
def enter_year(y):
    reach('#jumpYear')
    ActionChains(driver).key_down(Keys.CONTROL).send_keys('a').key_up(Keys.CONTROL).send_keys(str(y),Keys.ENTER).perform()
    wait.until(lambda _:year()==y);settle()
def selected(eid):wait.until(lambda _:js('return window.atlasStoryBridge.selectedEventId()===arguments[0]',eid))
def shot(name):driver.save_screenshot(str(out/('keyboard-'+name+'.png')))
def story_ready():wait.until(lambda _:js("return !!document.querySelector('.major-story-article .story-geography-guide')"))
try:
    driver.get(base+'?year=1928')
    wait.until(lambda _:js("return document.getElementById('workspace')?.dataset.atlasReady==='true'&&window.HistoryStories?.isLinkedEvent({id:arguments[0]},'event')",origin))
    print('ENV',driver.capabilities.get('browserVersion'),js('return [innerWidth,innerHeight]'),driver.current_url,flush=True)
    enter_year(1928)
    record('direct year Enter retains focus',matches('#jumpYear'))
    reach('#yearRange');key(Keys.ARROW_RIGHT);wait.until(lambda _:year()==1929);settle()
    record('range ArrowRight changes year and retains focus',matches('#yearRange'),{'year':year(),'focus':focus()})
    reach('#map');before=js('return window.atlasReadViewport()');key(Keys.ARROW_RIGHT);settle();time.sleep(.5);after=js('return window.atlasReadViewport()')
    record('map ArrowRight pans without changing historical year',year()==1929 and before['center']!=after['center'],{'year':year(),'before':before,'after':after,'focus':focus()})
    if year()!=1929:enter_year(1929)
    reach('#seventeenthEventSearch');key('巴瑟斯特');settle()
    reach('#eventList [data-eid="'+origin+'"]');key(Keys.ENTER);selected(origin);settle()
    record('event Enter transfers focus into visible dossier',focus()['panel']=='dossier' and not focus()['hidden']);shot('event')
    reach('#dossierBody [data-story-open="'+topic+'"]');key(Keys.ENTER);story_ready();settle()
    record('story Enter transfers focus into article',js("return !!document.activeElement?.closest('.major-story-article')"));shot('story')
    reach('.story-geography-guide [data-story-index-event="'+other+'"]');key(Keys.ENTER)
    wait.until(lambda _:year()==1949 and js('return window.atlasStoryBridge.activeFocusId()===arguments[0]',other));settle()
    record('guide Enter keeps focus on cross-year anchor',matches('.story-geography-guide [data-story-index-event="'+other+'"]'))
    reach('.story-geography-guide [data-story-open-event="'+other+'"]');key(Keys.ENTER);selected(other);settle()
    record('child archive Enter transfers focus into visible dossier',focus()['panel']=='dossier' and not focus()['hidden']);shot('child')
    reach('[data-story-back]');key(Keys.ENTER);story_ready();settle()
    record('child return restores exact guide anchor',matches('.story-geography-guide [data-story-index-event="'+other+'"]'));shot('return-reading')
    reach('[data-story-return]',back=True);key(Keys.ENTER);selected(origin);wait.until(lambda _:year()==1929);settle()
    record('return to origin restores topic entry focus',matches('#dossierBody [data-story-open="'+topic+'"]'));shot('return-origin')
    reach('#resetDossier',back=True);key(Keys.ENTER);settle()
    record('close dossier restores visible event row or list control',focus()['panel']=='sidebar' and not focus()['hidden']);shot('close')
    # Walk one complete tab cycle after close, logging inaccessible collapsed-pane stops.
    start=focus()
    for _ in range(700):
        key(Keys.TAB);st=focus()
        if st['hidden']:hidden.add(st['panel'])
        if st==start:break
    record('no collapsed pane in keyboard tab order',not hidden,sorted(hidden))
    print('KEYBOARD RESULT',json.dumps({'issues':issues,'hidden':sorted(hidden)},ensure_ascii=False),flush=True)
    if issues:raise AssertionError('Reproduced keyboard problems: '+', '.join(issues))
except Exception:
    shot('failure');raise
finally:driver.quit()
