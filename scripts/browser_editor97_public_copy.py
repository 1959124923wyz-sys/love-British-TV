#!/usr/bin/env python3
"""Actual Chrome desktop, ordinary entries, baseline/candidate; no data injection."""
import json, os, re, traceback
from pathlib import Path
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.common.exceptions import NoSuchElementException, StaleElementReferenceException

ROOT=Path(__file__).resolve().parents[1]
out=ROOT/'browser-smoke-results';out.mkdir(exist_ok=True)
m=json.loads((ROOT/'docs/qa/editor97-public-copy-1800-1999-exact-edits.json').read_text())
opts=Options()
for arg in ('--headless=new','--no-sandbox','--disable-dev-shm-usage','--disable-gpu','--window-size=1780,1020'):
    opts.add_argument(arg)
d=webdriver.Chrome(options=opts)
wait=WebDriverWait(d,75,ignored_exceptions=(NoSuchElementException,StaleElementReferenceException))
js=lambda q,*a:d.execute_script(q,*a)
registry=json.loads((ROOT/'data/stories/serial/index.json').read_text())['topics']
events={}
for p in (ROOT/'data/stories/serial').glob('chronology-*.json'):
    if re.fullmatch(r'chronology-(?:18|19)\d\d-(?:18|19)\d\d\.json',p.name):
        events.update({e['id']:e for e in json.loads(p.read_text())['events']})
articles={t['id']:json.loads((ROOT/t['article_file']).read_text()) for t in registry if t.get('article_file') in {e['path'] for e in m['edits'] if 'event_id' not in e}}
case_origins={
'E19-T05-MORANT-BAY-MARTIAL-LAW-CROWN-COLONY':'E19-T05-1865-OCT07-COURT-PROTEST',
'E19-T10-IRISH-FAMINE-EVICTIONS-ESTATES':'E19-IR-1847-QUARTER-ACRE-RULE',
'E19-T45-PALAWA-WAR-REMOVAL-REMAINS-1803-1878':'E19-RIS-FIRE',
'E20-T066-CHAGOS-FORCED-DISPLACEMENT-1964-1998':'E20-T066-REMOVE71',
'E20-T065-SEYCHELLES-PLANTATIONS-LABOUR-EXILE-1900-1976':'E20-T065-CROWN03',
'E20-T074-BRITISH-CHILD-MIGRATION-1902-1998':'E20-T074-MON02',
'E20-T081-FIJI-GIRMIT-SUGAR-LABOUR-1900-1920':'E20-T081-MILL03',
'E20-T099-COLONIAL-WITHDRAWAL-AND-MIGRATED-ARCHIVES-1957-1999':'E20-T099-MAL57',
"E20-T083-BANABA-PHOSPHATE-1900-1997":'E20-T083-ARRIVE45',
"E20-T084-NAURU-PHOSPHATE-1906-1994":'E20-T084-IND68'}
# Every additional amended article receives an ordinary event-entry browser visit.
for t in registry:
    if t['id'] in articles and t['id'] not in case_origins:
        ids=[e for e in t.get('event_ids',[]) if e in events]
        assert ids,t['id']
        case_origins[t['id']]=ids[0]
case_origins['E19-T31-EAST-AFRICA-COMPANY-PROTECTORATES-RAILWAY-1884-1899']='E19-T31-1893-C18-E01'
event_cases=['E19-T07-1806-A41-E04','E19-IR-1861-LETTERKENNY-RELIEF-APPEALS','E19-T36-1882-C09-E03','E20-T017-PEAK04','E20-T047-MERU52','E20-T103-ELEC','E19-T31-1893-C18-E01','E19-T08-1832-A11-E01','E19-T08-1840-A20-E01','E19-T08-1897-A20-E04']
def hit(selector):
    def ready(_):
        el=d.find_element(By.CSS_SELECTOR,selector)
        js("arguments[0].scrollIntoView({block:'center',inline:'nearest',behavior:'instant'})",el)
        ok=js("const b=arguments[0],r=b.getBoundingClientRect(),h=document.elementFromPoint(r.x+r.width/2,r.y+r.height/2);return !!h&&(h===b||b.contains(h))",el)
        return el if ok and el.is_enabled() else False
    return wait.until(ready)
def open_event(url,eid,topic=None):
    e=events[eid];year=e['year']
    d.get(url+'?year='+str(year))
    wait.until(lambda _:js("return document.getElementById('workspace')?.dataset.atlasReady==='true'&&window.atlasStoryBridge?.activeHasEvent(arguments[0])&&!!window.HistoryStories?.openStory",eid))
    if topic:
        wait.until(lambda _:js("return window.HistoryStories?.isLinkedEvent({id:arguments[0]},'event')",eid))
    # Same initial event opening used by existing desktop topic smoke; all subsequent
    # reading clicks use Selenium pointer and hit-test.
    js("window.atlasStoryBridge.openEvent(window.atlasStoryBridge.eventById(arguments[0]))",eid)
    wait.until(lambda _:js("return window.atlasStoryBridge.selectedEventId()===arguments[0]",eid))
def screenshot(tag):
    assert d.save_screenshot(str(out/('editor97-'+tag+'.png')))
def capture(url,mode,topic,eid):
    open_event(url,eid,topic)
    if not topic:
        body=wait.until(lambda _:d.find_element(By.ID,'dossierBody'))
        screenshot(mode+'-'+eid)
        return {'text':body.text,'titles':js("return [...document.querySelectorAll('#dossierBody [title]')].map(e=>e.title)")}
    hit('[data-story-open="'+topic+'"]').click()
    selector='.major-story-article[data-story-id="'+topic+'"]'
    wait.until(lambda _:d.find_element(By.CSS_SELECTOR,selector).is_displayed())
    screenshot(mode+'-'+topic+'-article')
    article=d.find_element(By.CSS_SELECTOR,selector)
    record={'text':article.text,'anchors':js("return [...document.querySelectorAll('.major-story-article [data-story-event]')].map(e=>e.dataset.storyEvent)"),
        'guide':js("return document.querySelector('.story-geography-guide')?.innerText||''"),
        'headings':js("return [...document.querySelectorAll('.story-section h3')].map(e=>e.innerText)"),
        'preview':js("return document.querySelector('[data-public-preview]')?.innerText||''")}
    if record['guide']:
        hit('.story-geography-guide h3')
        screenshot(mode+'-'+topic+'-guide')
    hit(selector+' details.story-sources summary').click()
    wait.until(lambda _:d.find_element(By.CSS_SELECTOR,selector+' details.story-sources').get_dom_attribute('open') is not None)
    links=d.find_elements(By.CSS_SELECTOR,selector+' .source-list a.source-link')
    record['sources']=[{'label':x.text,'href':x.get_dom_attribute('href')} for x in links]
    if topic.startswith('E20-T066-'):
        source=next(x for x in links if 'Diego Garcia环礁' in x.text)
        js("arguments[0].scrollIntoView({block:'center',behavior:'instant'})",source)
    screenshot(mode+'-'+topic+'-sources')
    hit(selector+' header [data-story-return]').click()
    wait.until(lambda _:js("return window.atlasStoryBridge.selectedEventId()===arguments[0]",eid))
    record['returned']=True
    return record
base=os.environ.get('ATLAS_BASE_URL','http://127.0.0.1:8764/')
candidate=os.environ.get('ATLAS_TEST_URL','http://127.0.0.1:8765/')
cases=[(t,e) for t,e in case_origins.items() if t in articles]+[(None,e) for e in event_cases]
results=[];errors=[]
try:
    for topic,eid in cases:
        rec={'topic':topic,'event':eid,'year':events[eid]['year']}
        for mode,url in [('before',base),('after',candidate)]:
            try:
                rec[mode]=capture(url,mode,topic,eid)
            except Exception as exc:
                msg=mode+' '+str(topic or eid)+': '+repr(exc)
                errors.append(msg);rec[mode+'_error']=msg
                try:
                    screenshot(mode+'-'+str(topic or eid)+'-failure')
                except Exception as screenshot_error:
                    print('secondary screenshot failure:',repr(screenshot_error),flush=True)
                print(msg,flush=True)
        if 'before' in rec and 'after' in rec:
            try:
                a,b=rec['before'],rec['after']
                if topic:
                    assert a['anchors']==b['anchors'] and a['anchors'], 'body anchors differ'
                    assert [x['href'] for x in a['sources']]==[x['href'] for x in b['sources']]==[s['url'] for s in articles[topic]['sources']], 'source URLs differ'
                    assert a['returned'] and b['returned']
                    if topic.startswith('E20-T066-'):
                        assert any('NGA地名档案｜Diego Garcia环礁' in s['label'] and '既有T44' not in s['label'] for s in b['sources'])
                    if topic.startswith('E20-T081-'):
                        assert any('糖厂、移民证件与殖民公报' in h for h in b['headings'])
                    if topic.startswith('E19-T22-'):
                        assert '七千卢比赔款' in b['text'] and '每户两卢比年税' in b['text']
                    if topic.startswith('E19-T24-'):
                        assert '2月16日在威廉堡' in b['text'] and '灯塔工程' in b['text']
                    if topic.startswith('E20-T098-'):
                        assert '归还请求与源社群的行动' in b['headings'] and '如何读这张地图' not in b['headings']
                    if topic.startswith('E19-T08-'):
                        assert '1897年6月14日' in b['text'] and '五十年' in b['text'] and '不能直接取当今国境线' not in b['text']
                    if topic.startswith('E20-T047-'):
                        assert '梅鲁土地争议与托管责任' in b['headings'] and '阿鲁沙地图点与史料边界' not in b['headings']
                    if topic.startswith('E19-T06-'):
                        assert '1861年6月1日英方发布交接文告' in b['text']
                    if topic.startswith('E19-T31-'):
                        assert '今霍伊马一带' in b['text'] and '仅作为现代地理参照' not in b['text']
                    if topic.startswith('E19-T45-'):
                        assert '点位是既有地点参照' not in b['guide']
                    if topic.startswith('E19-T05-'):
                        assert '萨里郡' in b['guide'] and '金斯敦' in b['guide']
                else:
                    assert a['text'].strip() and b['text'].strip()
                    if eid=='E19-T31-1893-C18-E01':
                        assert '今霍伊马一带' in b['text'] and '仅作为现代地理参照' not in b['text']
                phrases=['下列地点仅作地理参照','地图上哪些信息能够核对','仅标地名不划边界','不绘假坐标','地图采用现代城市参照','此处标记莱特肯尼镇参考位置','本展不从选举数据倒推地方情况','各火点责任待核']
                rec['old_phrase_visibility']={p:{'before':p in a['text'],'after':p in b['text']} for p in phrases}
                assert not any(v['after'] for v in rec['old_phrase_visibility'].values())
                print('PASS editor97 desktop',topic or eid,flush=True)
            except Exception as exc:
                errors.append(str(topic or eid)+': '+repr(exc))
        results.append(rec)
        (out/'editor97-browser-evidence.json').write_text(json.dumps({'cases':results,'errors':errors},ensure_ascii=False,indent=2),encoding='utf-8')
finally:
    d.quit()
assert not errors,errors
