#!/usr/bin/env python3
"""Actual approved candidate and restored main: no injected publication state."""
import argparse,json,time
from pathlib import Path
from urllib.parse import urlparse,parse_qs,urlencode
from urllib.request import urlopen
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.common.exceptions import NoSuchElementException,StaleElementReferenceException
P=argparse.ArgumentParser();P.add_argument('--candidate',default='http://127.0.0.1:8765/');P.add_argument('--rollback',default='http://127.0.0.1:8766/');args=P.parse_args()
C=args.candidate;B=args.rollback
assert all(urlparse(u).hostname=='127.0.0.1' for u in (C,B))
TOPIC='E18-T05-GARIFUNA-STVINCENT-WAR-DEPORTATION-1763-1797'
ROATAN='E18C-GAR-1797-APR-ROATAN-ARRIVE';TRUJILLO='E18C-GAR-1797-TRUJILLO-REBUILD';BAL='E18C-GAR-1796-BALICEAUX-MASS-DETENTION'
PREVIEW='data/stories/serial/preview-18c-index.json';DATA='data/stories/serial/chronology-preview-garifuna-1763-1797.json'
out=Path('browser-smoke-results');out.mkdir(exist_ok=True)
def load(u,p):
    with urlopen(u+p,timeout=30) as res:return json.load(res)
def browser():
    opts=Options()
    for f in ('--headless=new','--no-sandbox','--disable-dev-shm-usage','--disable-gpu','--window-size=1780,1020'):opts.add_argument(f)
    return webdriver.Chrome(options=opts)
def js(d,s,*a):return d.execute_script(s,*a)
def wait(d,f,t=150):return WebDriverWait(d,t).until(f)
def click(d,s):
    def hit(_):
        try:
            e=d.find_element(By.CSS_SELECTOR,s)
            js(d,"arguments[0].scrollIntoView({block:'center',inline:'nearest',behavior:'instant'})",e)
            return e if e.is_displayed() and e.is_enabled() and js(d,"const b=arguments[0],r=b.getBoundingClientRect(),h=document.elementFromPoint(r.x+r.width/2,r.y+r.height/2);return !!h&&(h===b||b.contains(h))",e) else False
        except (NoSuchElementException,StaleElementReferenceException):return False
    wait(d,hit,60).click()
def ready(d,y):
    wait(d,lambda _:js(d,"return document.getElementById('workspace')?.dataset.atlasReady==='true'&&window.atlasStoryBridge?.currentYear()===arguments[0]&&window.HistoryStories?.isLinkedEvent({id:'1650S-E121'},'event')",y))
def article(d):
    wait(d,lambda _:js(d,"return document.querySelector('.major-story-article')?.dataset.storyId===arguments[0]&&!!document.querySelector('[data-story-share]')&&document.querySelectorAll('.major-story-article .story-section').length===26",TOPIC))
    assert len(d.find_elements(By.CSS_SELECTOR,'.major-story-article .story-event-link'))==23
def same_link(u,e):
    assert parse_qs(urlparse(u).query)=={'year':['1797'],'story':[TOPIC],'event':[e]},u
    assert urlparse(u).path==urlparse(C).path
def pos(d):
    return js(d,"""const b=document.getElementById('dossierBody'),t=b.getBoundingClientRect().top+b.clientTop,s=[...b.querySelectorAll('.story-section')].find(n=>{const r=n.getBoundingClientRect();return r.top<=t+2&&r.bottom>t+2});return {scroll:b.scrollTop,section:s?.id||null,offset:s?t-s.getBoundingClientRect().top:0}""")
def ret(d,e):
    click(d,'.major-story-header [data-story-return]')
    wait(d,lambda _:js(d,"return window.atlasStoryBridge.selectedEventId()===arguments[0]&&window.atlasStoryBridge.currentYear()===1797&&!document.querySelector('.major-story-article')",e))
    assert parse_qs(urlparse(d.current_url).query)=={'year':['1797']}
for i,e in enumerate((ROATAN,TRUJILLO)):
    d=browser()
    try:
        d.get(C+'?year=1797');ready(d,1797)
        click(d,'#eventList [data-eid="'+e+'"]')
        wait(d,lambda _:js(d,'return window.atlasStoryBridge.selectedEventId()===arguments[0]',e))
        selector='#dossierBody [data-story-open="'+TOPIC+'"]'
        wait(d,lambda _:len(d.find_elements(By.CSS_SELECTOR,selector))==1)
        click(d,selector);article(d);same_link(d.current_url,e)
        if i==0:
            p=urlparse(C)
            d.execute_cdp_cmd('Browser.grantPermissions',{'origin':p.scheme+'://'+p.netloc,'permissions':['clipboardReadWrite','clipboardSanitizedWrite']})
        else:
            js(d,"Object.defineProperty(navigator,'clipboard',{configurable:true,value:{writeText:()=>Promise.reject(new Error('test denial'))}})")
        click(d,'[data-story-share]');wait(d,lambda _:js(d,"return !document.querySelector('[data-story-share-status]').hidden"),20)
        if i==0:
            assert '已复制' in d.find_element(By.CSS_SELECTOR,'[data-story-share-status]').text
            link=d.execute_async_script("const done=arguments[0];navigator.clipboard.readText().then(done,e=>done(String(e)))")
        else:
            f=d.find_element(By.CSS_SELECTOR,'[data-story-share-url]');assert f.is_displayed();link=f.get_attribute('value')
        same_link(link,e)
        d.save_screenshot(str(out/f'garifuna-release-{i}-share.png'))
        # Real nested geography navigation and return to the original 1797 dossier.
        click(d,'.story-geography-guide [data-story-index-event="'+BAL+'"]')
        wait(d,lambda _:js(d,"return window.atlasStoryBridge.currentYear()===1796&&window.atlasStoryBridge.activeFocusId()===arguments[0]",BAL))
        click(d,'.story-geography-guide [data-story-open-event="'+BAL+'"]')
        wait(d,lambda _:js(d,'return window.atlasStoryBridge.selectedEventId()===arguments[0]',BAL))
        click(d,'[data-story-back]');article(d);ret(d,e)
    finally:d.quit()
    # Real copied URL in a fresh Chrome profile; native reload, not synthetic pagehide.
    d=browser()
    try:
        d.get(link);ready(d,1797);article(d);time.sleep(.4);assert pos(d)['scroll']<=2,pos(d)
        section='story-section-gar-1797-apr-roatan-arrive' if i==0 else 'story-section-gar-1797-trujillo-rebuild'
        js(d,"const b=document.getElementById('dossierBody'),s=document.getElementById(arguments[0]);b.scrollTop+=s.getBoundingClientRect().top-b.getBoundingClientRect().top-b.clientTop+32",section)
        wait(d,lambda _:pos(d)['section']==section,10);before=pos(d)
        assert before['scroll']>200
        d.refresh();ready(d,1797);article(d);wait(d,lambda _:pos(d)['section']==section,10);time.sleep(.4)
        after=pos(d);assert abs(before['offset']-after['offset'])<=10,(before,after)
        same_link(d.current_url,e);d.save_screenshot(str(out/f'garifuna-release-{i}-reload.png'))
        assert js(d,"return sessionStorage.getItem('atlas.reader.reload.v1')===null")
        ret(d,e)
        print('PASS actual candidate: copy/fallback, fresh visitor top, native same-tab section reload, cross-year guide and exact original return',e,before,after,flush=True)
    finally:d.quit()
# Compare all other registered preview entries on each of three visitor modes.
rows=load(B,PREVIEW)['stories'];assert rows==load(C,PREVIEW)['stories']
targets=[{'id':x['id'],'event':x['event_ids'][0]} for x in rows if x['id']!=TOPIC]
sentinel=next(x['event'] for x in targets if x['id'].startswith('E18-T24-'))
review_sentinel=next(x['event'] for x in targets if x['id'].startswith('E18-T06-'))
points=[{k:e[k] for k in ('id','year','lat','lng')} for e in load(C,DATA)['events']]
def snapshot(base,approved):
    d=browser();res={}
    try:
        for q in ('','&review18c=1','&review19c=1'):
            d.get(base+'?year=1797'+q);ready(d,1797)
            wait(d,lambda _:js(d,"return window.HistoryStories.isLinkedEvent({id:arguments[0]},'event')",sentinel))
            if q:wait(d,lambda _:js(d,"return window.HistoryStories.isLinkedEvent({id:arguments[0]},'event')",review_sentinel))
            res[q]=js(d,"""return arguments[0].map(t=>({id:t.id,count:(window.HistoryStories.eventLinkMarkup({id:t.event},'event').split('data-story-open="'+t.id+'"').length-1)}))""",targets)
            for e in (ROATAN,TRUJILLO):
                assert js(d,"return window.atlasStoryBridge.activeHasEvent(arguments[0])",e)
                count=js(d,"""return window.HistoryStories.eventLinkMarkup({id:arguments[0]},'event').split('data-story-open="'+arguments[1]+'"').length-1""",e,TOPIC)
                assert count==(1 if approved or q else 0),(q,e,count)
            assert js(d,"""return arguments[0].map(p=>{const x=window.atlasStoryBridge.eventById(p.id);return x&&{id:x.id,year:x.year,lat:x.lat??null,lng:x.lng??null}})""",points)==points
            print('PASS preview registration and runtime point comparison',base,q or 'ordinary',len(targets),'other topics',flush=True)
        return res
    finally:d.quit()
assert snapshot(C,True)==snapshot(B,False),'another preview registration changed'
# After actual restoration to main, the old copied URLs must not open T05.
for e in (ROATAN,TRUJILLO):
    d=browser()
    try:
        d.get(B+'?'+urlencode({'year':1797,'story':TOPIC,'event':e}));ready(d,1797)
        wait(d,lambda _:js(d,"return window.HistoryStories.isLinkedEvent({id:arguments[0]},'event')",sentinel))
        time.sleep(1.0);assert not d.find_elements(By.CSS_SELECTOR,'.major-story-article,[data-story-share]')
        assert not js(d,"return window.HistoryStories.isLinkedEvent({id:arguments[0]},'event')",e)
        click(d,'#eventList [data-eid="'+e+'"]')
        wait(d,lambda _:js(d,'return window.atlasStoryBridge.selectedEventId()===arguments[0]',e))
        assert not d.find_elements(By.CSS_SELECTOR,'#dossierBody [data-story-open="'+TOPIC+'"]')
        print('PASS actual rollback: prior share rejected, event still available, ordinary article blocked',e,flush=True)
    finally:d.quit()
print('APPROVED_CANDIDATE_BROWSER_PASS_NOT_LIVE; no simulated approval or deployment',flush=True)
