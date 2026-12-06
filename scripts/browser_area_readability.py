#!/usr/bin/env python3
"""Real Chromium, fixed test camera only; all dossier/toggle interactions are actual input.
Run baseline and candidate on the same historical frames, or live independently.
"""
import os,json,time,hashlib
from pathlib import Path
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.support.ui import WebDriverWait
OUT=Path('browser-smoke-results');OUT.mkdir(exist_ok=True)
BASE=os.environ.get('ATLAS_TEST_URL','http://127.0.0.1:8765/')
MODE=os.environ.get('ATLAS_AREA_MODE','candidate')
op=Options()
for flag in ('--headless=new','--no-sandbox','--disable-dev-shm-usage','--disable-gpu','--window-size=1780,1020'):op.add_argument(flag)
d=webdriver.Chrome(options=op);w=WebDriverWait(d,150)
js=d.execute_script
def shot(n):d.save_screenshot(str(OUT/('area-'+MODE+'-'+n+'.png')))
def ready(y):
    d.get(BASE+'?year='+str(y))
    w.until(lambda _:js("return document.getElementById('workspace')?.dataset.atlasReady==='true'&&window.atlasStoryBridge?.currentYear()===arguments[0]&&!!window.__historicOverlapHost",y))
    if 1700<=y<1800:
        w.until(lambda _:js("return window.eighteenthBatch37Spatial?.getAudit().loaded&&window.eighteenthBatch38Spatial?.getAudit().loaded&&window.eighteenthEditor37FiveAB?.getAudit().loaded"))
    if MODE!='baseline':
        w.until(lambda _:js("return typeof window.atlasAreaReadabilityAudit==='function'&&Array.isArray(window.atlasAreaReadabilityAudit().locators)"))
    time.sleep(1.0)
def frame(lat,lng,z):
    js("window.__historicOverlapHost.map.setView([arguments[0],arguments[1]],arguments[2],{animate:false});",lat,lng,z)
    w.until(lambda _:js("return window.atlasReadViewport().zoom===arguments[0]",z))
    if MODE!='baseline':w.until(lambda _:js("return window.atlasAreaReadabilityAudit().zoom===arguments[0]",z))
    time.sleep(.75)
def snapshot():
    return js("""
    const map=window.__historicOverlapHost.map,root=map.getContainer(),viewport=root.getBoundingClientRect();
    const sig=[],strokes=[],palette=new Set(Object.values(window.AtlasMapColors.families).map(x=>x.toLowerCase()));
    const a=window.atlasAreaReadabilityAudit?.()||null;
    map.eachLayer(l=>{
      if(!(l instanceof L.Polygon)||l.options.interactive===false)return;
      const raw=JSON.stringify(l.getLatLngs());let hash=2166136261;
      for(let i=0;i<raw.length;i++)hash=Math.imul(hash^raw.charCodeAt(i),16777619);
      sig.push([l.feature?.id||'',hash>>>0,raw.length,l.options.color,l.options.dashArray||'',l.options.fill,l.options.fillOpacity]);
      const n=l.getElement?.();
      if(!n||!palette.has(String(l.options.color).toLowerCase()))return;
      const rect=n.getBoundingClientRect();
      if(rect.width<1||rect.height<1||rect.right<viewport.left||rect.left>viewport.right||rect.top>viewport.bottom||rect.bottom<viewport.top)return;
      const style=getComputedStyle(n);
      strokes.push({color:l.options.color,dash:n.getAttribute('stroke-dasharray')||'',alpha:Number(style.strokeOpacity),width:parseFloat(style.strokeWidth),rawWidth:l.options.weight,rawAlpha:l.options.opacity,fill:Number(style.fillOpacity),readable:n.classList.contains('atlas-readable-boundary'),crowded:n.classList.contains('atlas-readable-crowded')});
    });
    const density=window.atlasDensityAudit?.();
    return {year:window.atlasStoryBridge.currentYear(),zoom:map.getZoom(),geometry:sig.sort((a,b)=>JSON.stringify(a).localeCompare(JSON.stringify(b))),strokes,
      events:density?.eligibleKeys||[],grouped:density?.groupedKeys||[],locators:a?.locators||[],readable:a?.readable||0,crowded:a?.crowded||0,
      markerCount:root.querySelectorAll('.atlas-small-area-locator').length,
      warnings:window.AtlasPublicCopyGuard?.visibleWarnings?.()||[]};
    """)
def report(name):
    a=snapshot()
    assert a['events']==a['grouped'],(name,'event cluster changed')
    assert not a['warnings'],(name,a['warnings'])
    if MODE!='baseline':
        assert a['markerCount']==len(a['locators'])
        assert all(x['count']>0 and len(x['labels'])==x['count'] for x in a['locators'])
    a['geometryHash']=hashlib.sha256(json.dumps(a.pop('geometry'),ensure_ascii=False,separators=(',',':')).encode()).hexdigest()
    print('AREA FRAME',name,json.dumps({k:v for k,v in a.items() if k not in ('strokes','events','grouped','locators')},ensure_ascii=False),flush=True)
    shot(name);return a
def click(sel):
    d.find_element(By.CSS_SELECTOR,sel).click();time.sleep(.35)
def toggle(id):
    click('#'+id)
    w.until(lambda _:js("return !!window.atlasAreaReadabilityAudit?.()",id))
def target(label=None,multiple=False):
    return js("""
    const a=window.atlasAreaReadabilityAudit(),root=document.getElementById('map'),rect=root.getBoundingClientRect();
    for(const row of a.locators){
      if(arguments[0]&&!row.labels.some(s=>s.includes(arguments[0])))continue;
      if(arguments[1]&&row.count<2)continue;
      const el=[...root.querySelectorAll('.atlas-small-area-locator')].find(x=>x.dataset.atlasLocatorKey===row.key);
      if(!el)continue;
      const b=el.getBoundingClientRect(),x=b.x+b.width/2,y=b.y+b.height/2;
      if(x<rect.left+20||x>rect.right-20||y<rect.top+20||y>rect.bottom-20)continue;
      if(!el.contains(document.elementFromPoint(x,y)))continue;
      return {...row,x,y};
    }
    return null;
    """,label,multiple)
def mouse(t):
    for typ in ('mouseMoved','mousePressed','mouseReleased'):
        e={'type':typ,'x':round(t['x']),'y':round(t['y'])}
        if typ!='mouseMoved':e.update(button='left',clickCount=1)
        d.execute_cdp_cmd('Input.dispatchMouseEvent',e)
def menu_or_dossier(t,keyboard=False,expected=None):
    if t['count']>1:
        w.until(lambda _:js("return document.querySelectorAll('.atlas-locator-menu button').length===arguments[0]",t['count']))
        assert js("return [...document.querySelectorAll('.atlas-locator-menu button')].map(x=>x.textContent)")==t['labels']
        if keyboard:assert js("return document.activeElement?.matches('.atlas-locator-menu button')")
        choices=d.find_elements(By.CSS_SELECTOR,'.atlas-locator-menu button')
        btn=next((e for e in choices if expected and expected in e.text),choices[0])
        if keyboard:btn.send_keys(Keys.ENTER)
        else:btn.click()
    w.until(lambda _:js("return !document.getElementById('workspace').classList.contains('dossier-collapsed')&&!!document.querySelector('#dossierBody h2')"))
    if expected:
        assert expected in js("return document.getElementById('dossierBody').innerText"),(expected,js("return document.getElementById('dossierBody').innerText")[:500])
    if keyboard:w.until(lambda _:js("return document.activeElement?.matches('#dossierBody h2')"))
    print('PASS locator original dossier',t['labels'],flush=True)
    if js("return !!document.getElementById('resetDossier')"):click('#resetDossier')
    time.sleep(.6)
results={}
try:
    # The user supplied geographic examples, but not their exact years/zoom.
    # These are independently dated records present in the existing datasets.
    ready(1900);frame(-15.95,-5.72,3);results['atlantic-small-islands']=report('atlantic-small-islands')
    if MODE!='baseline':
        assert any('圣赫勒拿' in label for x in results['atlantic-small-islands']['locators'] for label in x['labels']),results['atlantic-small-islands']['locators']
        before=results['atlantic-small-islands']
        toggle('mapLayerEvents')
        w.until(lambda _:js("return window.atlasDensityAudit().eligibleKeys.length===0"))
        assert snapshot()['locators'],'event toggle must retain territory cues'
        t=w.until(lambda _:target('圣赫勒拿'))
        mouse(t);menu_or_dossier(t,expected='圣赫勒拿');shot('island-mouse')
        frame(-15.95,-5.72,3);t=w.until(lambda _:target('圣赫勒拿'))
        # Genuine Tab navigation. Test at desktop, not mobile layout.
        for i in range(400):
            if js("return document.activeElement?.dataset.atlasLocatorKey===arguments[0]",t['key']):break
            ActionChains(d).send_keys(Keys.TAB).perform()
        else:raise AssertionError('island locator unreachable by Tab')
        ActionChains(d).send_keys(Keys.ENTER).perform()
        menu_or_dossier(t,keyboard=True,expected='圣赫勒拿')
        frame(-15.95,-5.72,3);t=w.until(lambda _:target('圣赫勒拿'))
        # Chromium real input pipeline, simulated touch on desktop viewport.
        d.execute_cdp_cmd('Emulation.setTouchEmulationEnabled',{'enabled':True,'maxTouchPoints':1})
        d.execute_cdp_cmd('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':t['x'],'y':t['y']}]})
        d.execute_cdp_cmd('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]})
        menu_or_dossier(t,expected='圣赫勒拿')
        d.execute_cdp_cmd('Emulation.setTouchEmulationEnabled',{'enabled':False})
        toggle('mapLayerTerritory')
        w.until(lambda _:js("return window.atlasAreaReadabilityAudit().locators.length===0"))
        assert not snapshot()['events']
        toggle('mapLayerEvents')
        w.until(lambda _:js("return window.atlasDensityAudit().eligibleKeys.length>0"))
        assert not snapshot()['locators']
        toggle('mapLayerTerritory')
        w.until(lambda _:js("return window.atlasAreaReadabilityAudit().locators.length>0"))
        assert snapshot()['events']==before['events']
        print('PASS mouse, Tab/Enter, simulated touch, all four layer combinations',flush=True)
    frame(-15.95,-5.72,10);results['atlantic-island-local']=report('atlantic-island-local')
    if MODE!='baseline':assert not any('圣赫勒拿' in label for x in results['atlantic-island-local']['locators'] for label in x['labels']),'island locator must disappear when geometry is visible'
    ready(1750);frame(5.1,-1.3,5);results['gold-coast-regional']=report('gold-coast-regional')
    if MODE!='baseline':
        assert results['gold-coast-regional']['crowded']>0
        assert any(x['count']>1 and x['clearOfSymbols'] for x in results['gold-coast-regional']['locators']),results['gold-coast-regional']['locators']
        assert any(any(x['offset']) for x in results['gold-coast-regional']['locators']), 'dense coast needs collision avoidance'
        toggle('mapLayerEvents')
        t=w.until(lambda _:target(multiple=True));assert t['clearOfSymbols'];mouse(t)
        w.until(lambda _:js("return !!document.querySelector('.atlas-locator-menu')"))
        shot('gold-coast-record-list');menu_or_dossier(t)
        toggle('mapLayerEvents')
    frame(5.1,-1.3,9);results['gold-coast-local']=report('gold-coast-local')
    if MODE!='baseline':assert results['gold-coast-local']['crowded']==0
    frame(55,-75,4);results['hudson-east-coast']=report('hudson-east-coast')
    if MODE!='baseline':
        a=results['hudson-east-coast']['strokes']
        for color in ('#4b82be','#8055ad'):
            matches=[x for x in a if x['color'].lower()==color and x['dash'] and x['readable']]
            assert matches and all(x['alpha']>=.89 for x in matches),(color,matches)
    ready(1675);frame(38,-74,4);results['17c-atlantic']=report('17c-atlantic')
    ready(1547);frame(54,-2,5);results['16c-british-isles']=report('16c-british-isles')
    ready(1857);frame(25,80,4);results['19c-south-asia']=report('19c-south-asia')
    ready(1960);frame(-9,158,4);results['20c-pacific']=report('20c-pacific')
    if MODE!='baseline':
        assert sum(x['readable'] for x in results.values())>0
        assert any(results[x]['locators'] for x in ('17c-atlantic','16c-british-isles','19c-south-asia','20c-pacific'))
    print('PASS '+MODE+' 9 frames across 16C–20C',flush=True)
finally:
    (OUT/('area-'+MODE+'-state.json')).write_text(json.dumps(results,ensure_ascii=False,indent=2))
    d.quit()
