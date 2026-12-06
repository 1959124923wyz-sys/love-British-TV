#!/usr/bin/env python3
"""Actual Chrome pixels on existing public map pins, no application source changes."""
import os, json, time, io, re
from pathlib import Path
from collections import Counter
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.common.action_chains import ActionChains
from PIL import Image, ImageChops
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'browser-smoke-results'/'event-icon-audit'
OUT.mkdir(parents=True,exist_ok=True)
BASE=os.environ.get('ATLAS_TEST_URL','http://127.0.0.1:8765/').rstrip('/')+'/'
MODE=os.environ.get('ATLAS_ICON_MODE','baseline')
APPROVED={c['code'] for c in json.loads((ROOT/'data/icon-categories.json').read_text())['categories']}
# Select actual public records by region and invalid original symbol, not the
# user's unknown screenshot date. These are independent reproducible examples.
REGIONS={
 'west-africa':lambda e:-22<=e['lng']<=16 and -5<=e['lat']<=25,
 'south-asia':lambda e:60<=e['lng']<=99 and 4<=e['lat']<=35,
 'west-pacific':lambda e:105<=e['lng']<=180 and -35<=e['lat']<=24,
}
CANDIDATES={key:[] for key in REGIONS}
for file in sorted((ROOT/'data/stories/serial').glob('chronology-1[89][0-9][0-9]-*.json')):
    for e in json.loads(file.read_text())['events']:
        if not isinstance(e.get('lat'),(int,float)) or not isinstance(e.get('lng'),(int,float)):continue
        if not e.get('icon_code') or e['icon_code'] in APPROVED or e.get('category') in ('claim','status'):continue
        for region,inside in REGIONS.items():
            if inside(e):CANDIDATES[region].append(e)
# Select sparse or isolated events first, prioritizing independent examples
# from early published datasets rather than a specific alleged screenshot.
PREFERRED={'west-africa':['E19-T33-1851-LAGOS-ATTACK','E20-T049-SOKOTO','E19-T33-1897-BIDA'],
           'south-asia':['E19-T37-1867-BOMBAY-DEPART','E19-KAN-1859-TRIAL','E19-T22-1879-NAGA-DEMAND'],
           'west-pacific':['E19-FIJ-1874-CESSION','E19-T29-1890-B51-E02','E19-T46-1868-FLYING-FOAM-ORDERS']}
opts=Options()
for arg in ('--headless=new','--no-sandbox','--disable-dev-shm-usage','--disable-gpu','--window-size=1780,1020','--force-device-scale-factor=1'):opts.add_argument(arg)
d=webdriver.Chrome(options=opts);w=WebDriverWait(d,120);js=d.execute_script
def ready(y):
    d.get(BASE+'?year='+str(y))
    w.until(lambda _:js("return document.getElementById('workspace')?.dataset.atlasReady==='true'&&window.atlasStoryBridge?.currentYear()===arguments[0]",y))
    time.sleep(.4)
def view(lat,lng,z):
    # Use existing read-only QA host's Leaflet camera only; do not change
    # renderer, records, grouping, event selection, or SVG attributes.
    js("window.__historicOverlapHost.map.setView([arguments[0],arguments[1]],arguments[2],{animate:false})",lat,lng,z)
    time.sleep(.45)
def find_pin(e):
    return js("""const item=arguments[0],map=window.__historicOverlapHost.map;
        const expected=map.latLngToContainerPoint([item.lat,item.lng]),mr=map.getContainer().getBoundingClientRect();
        return [...document.querySelectorAll('#map .leaflet-marker-icon .map-pin.atlas-new-this-year')].find(p=>{
            const r=p.getBoundingClientRect();
            return p.getAttribute('aria-label')?.startsWith(item.name+' · ')&&Math.hypot(r.x+r.width/2-mr.x-expected.x,r.y+r.height/2-mr.y-expected.y)<12;
        })||null;""",e)
def pixels(pin):
    # Differential screenshot: hide ONLY the glyph in the live DOM for one
    # measurement, then restore it immediately. A painted glyph changes
    # actual screenshot pixels; a missing SVG symbol changes none.
    g=pin.find_element(By.CSS_SELECTOR,'svg.atlas-glyph')
    info=js("""const g=arguments[0],r=g.getBoundingClientRect(),u=g.querySelector('use'),s=getComputedStyle(g);
        let box=null;try{const b=u.getBBox();box=[b.x,b.y,b.width,b.height]}catch(e){}
        return {href:u.getAttribute('href'),rect:[r.left,r.top,r.right,r.bottom],bbox:box,color:s.color,visibility:s.visibility,display:s.display,opacity:s.opacity,topmost:!!document.elementFromPoint(r.x+r.width/2,r.y+r.height/2)?.closest('.map-pin')};""",g)
    x0,y0,x1,y1=map(round,info['rect'])
    assert x1>x0 and y1>y0,info
    assert info['topmost'],info
    before=Image.open(io.BytesIO(d.get_screenshot_as_png())).convert('RGB').crop((x0,y0,x1,y1))
    prior=js("const g=arguments[0],old=g.style.visibility;g.style.visibility='hidden';return old;",g)
    try:
        hidden=Image.open(io.BytesIO(d.get_screenshot_as_png())).convert('RGB').crop((x0,y0,x1,y1))
    finally:js("arguments[0].style.visibility=arguments[1]",g,prior)
    diff=ImageChops.difference(before,hidden)
    # Ignore tiny antialias noise; count pixels with real visible change.
    count=sum(max(rgb)>12 for rgb in diff.getdata())
    return {**info,'painted_pixels':count},before
def inspect(e,region):
    if not js("return !!window.atlasStoryBridge.eventById(arguments[0])",e['id']):return None
    for zoom in (4,6,8,10):
        view(e['lat'],e['lng'],zoom)
        pin=find_pin(e)
        if pin is None:continue
        info,crop=pixels(pin)
        code=info['href'].split('#')[-1]
        info.update(region=region,id=e['id'],year=e['year'],name=e['name'],category=e['category'],raw=e['icon_code'],resolved=code,zoom=zoom,url=d.current_url)
        print('PIN',json.dumps(info,ensure_ascii=False),flush=True)
        crop.resize((160,160)).save(OUT/f'{MODE}-{region}-glyph.png')
        d.save_screenshot(str(OUT/f'{MODE}-{region}-map.png'))
        # Real pointer click opens this exact source event.
        pin.click()
        w.until(lambda _:js("return window.atlasStoryBridge.selectedEventId()===arguments[0]",e['id']))
        assert js("return window.atlasStoryBridge.currentYear()")==e['year']
        print('CLICK PASS',e['id'],flush=True)
        return info
    return None
def cluster_check():
    ready(1900)
    a=js("return window.atlasDensityAudit()")
    assert a['eligibleKeys']==a['groupedKeys']
    clusters=js("""return [...document.querySelectorAll('#map .atlas-aggregate')].map(p=>({n:p.querySelector('strong')?.textContent,aria:p.getAttribute('aria-label')}))""")
    assert clusters and all(c['n'] and c['n'].isdigit() and int(c['n'])>1 for c in clusters),clusters
    print('AGGREGATE',json.dumps({'year':1900,'hubs':a['hubCount'],'clusterCount':a['clusterCount'],'clusters':clusters,'eligible':a['eligibleKeys']},ensure_ascii=False),flush=True)
    # Real aggregate click must still open the original collection and a child.
    # The 1900 global sample contains a nine-item hub (not a singleton).
    def find_hub():
        return js("return [...document.querySelectorAll('#map .atlas-aggregate')].find(p=>p.querySelector('strong')?.textContent.trim()==='9')||null")
    hub=find_hub()
    assert hub is not None,clusters
    # Leaflet retains off-viewport markers in the DOM. Centre the unchanged
    # map camera on the actual rendered hub, then reacquire it for a real click.
    centre=js("""const p=arguments[0],r=p.getBoundingClientRect(),m=window.__historicOverlapHost.map,mr=m.getContainer().getBoundingClientRect();
      const ll=m.containerPointToLatLng([r.x+r.width/2-mr.x,r.y+r.height/2-mr.y]);return [ll.lat,ll.lng,m.getZoom()]""",hub)
    view(*centre)
    hub=find_hub()
    assert hub is not None
    assert js("""const p=arguments[0],r=p.getBoundingClientRect();return p.contains(document.elementFromPoint(r.x+r.width/2,r.y+r.height/2))""",hub)
    d.save_screenshot(str(OUT/f'{MODE}-aggregate-map.png'))
    hub.click()
    w.until(lambda _:len(d.find_elements(By.CSS_SELECTOR,'#dossierBody .cluster-entry'))==9)
    entries=d.find_elements(By.CSS_SELECTOR,'#dossierBody .cluster-entry')
    labels=[x.find_element(By.CSS_SELECTOR,'strong').get_attribute('textContent') for x in entries]
    d.save_screenshot(str(OUT/f'{MODE}-aggregate-collection.png'))
    entries[0].click()
    w.until(lambda _:bool(js("return window.atlasStoryBridge.selectedEventId()")))
    child=js("return window.atlasStoryBridge.selectedEventId()")
    assert 'event:'+child in a['eligibleKeys'] and js("return window.atlasStoryBridge.currentYear()")==1900
    print('AGGREGATE CLICK PASS',child,flush=True)
    return {'eligibleKeys':a['eligibleKeys'],'groupedKeys':a['groupedKeys'],'hubCount':a['hubCount'],'clusterCount':a['clusterCount'],'clusters':clusters,'collectionLabels':labels,'firstChild':child}
try:
    try:
        ready(1900)
    except Exception as exc:
        print('ACCESS/BROWSER BOOT BLOCKER',BASE,repr(exc),flush=True)
        d.save_screenshot(str(OUT/f'{MODE}-access-blocker.png'))
        raise
    # Verify what deployment actually serves; symbol IDs are fetched from
    # exactly the same origin as the map, not assumed from the checkout.
    ids=d.execute_async_script("""const done=arguments[0];fetch('assets/atlas-icons.svg',{cache:'no-store'}).then(r=>{if(!r.ok)throw Error(r.status);return r.text()}).then(t=>done([...new DOMParser().parseFromString(t,'image/svg+xml').querySelectorAll('symbol')].map(s=>s.id)),e=>done({error:String(e)}))""")
    assert set(ids)==APPROVED,ids
    print('SPRITE',ids,'URL',d.current_url,flush=True)
    rows=[]
    for region,events in CANDIDATES.items():
        rank={x:i for i,x in enumerate(PREFERRED[region])}
        candidates=sorted(events,key=lambda e:(rank.get(e['id'],99),e['year'],e['id']))
        result=None
        for e in candidates[:15]:
            ready(e['year'])
            result=inspect(e,region)
            if result:break
        assert result,region+' no visible singleton found in recorded candidates'
        if MODE=='baseline':
            assert result['resolved'] not in APPROVED and result['painted_pixels']<=2,result
        else:
            assert result['resolved'] in APPROVED and result['painted_pixels']>=5,result
            assert result['bbox'][2]>0 and result['bbox'][3]>0,result
            expected={'E19-T33-1851-LAGOS-ATTACK':'WAR','E19-T37-1867-BOMBAY-DEPART':'WAR','E19-T29-1890-B51-E02':'ECO'}
            if result['id'] in expected:assert result['resolved']==expected[result['id']],result
        rows.append(result)
    cluster=cluster_check()
    if MODE=='candidate' and (OUT/'baseline.json').exists():
        baseline=json.loads((OUT/'baseline.json').read_text())
        assert cluster==baseline['aggregate'],'numeric aggregate membership/count changed'
        for old,new in zip(baseline['pins'],rows):
            assert (old['id'],old['year'],old['zoom'])==(new['id'],new['year'],new['zoom'])
            assert old['painted_pixels']<=2 and new['painted_pixels']>=5
        print('PASS exact before/after aggregate and same three singleton IDs',flush=True)
    (OUT/f'{MODE}.json').write_text(json.dumps({'base':BASE,'pins':rows,'aggregate':cluster},ensure_ascii=False,indent=2))
    print('PASS',MODE,'three actual regions, pixels and exact event click; numeric aggregate',flush=True)
finally:
    d.quit()
