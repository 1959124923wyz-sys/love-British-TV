#!/usr/bin/env python3
"""Desktop test: historical geography envelopes are actually visible and dated."""
from pathlib import Path
import json, os
mode=os.environ.get('EDITOR113_MODE','candidate')
baseline=mode=='baseline'
assert mode in ('baseline','candidate')
port=8766 if baseline else 8765
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
root=Path(__file__).resolve().parents[1]
out=root/'browser-smoke-results';out.mkdir(exist_ok=True)
source=json.loads((root/'data/seventeenth-century-editor43-5ai-localized-geometries-1600-1699.geojson').read_text(encoding='utf-8'))
regional=json.loads((root/'data/seventeenth-century-regional-studies-1600-1699.geojson').read_text(encoding='utf-8'))
replaced={id for id in source['metadata']['unique_original_source_ids'] if id.startswith('17c-')}
def retired_in(y):
    return sum(f['id'] in replaced and f['properties']['start_year']<=y<=f['properties']['end_year']
               for f in regional['features'])

opts=Options()
for arg in ('--headless=new','--disable-gpu','--no-sandbox','--disable-dev-shm-usage','--window-size=1780,1020'):
    opts.add_argument(arg)
browser=webdriver.Chrome(options=opts)
wait=WebDriverWait(browser,50)
def js(s,*args):return browser.execute_script(s,*args)
def year(y):
    browser.get(f'http://127.0.0.1:{port}/?year='+str(y))
    wait.until(lambda d:js("return document.getElementById('bigYear')?.textContent===String(arguments[0])",y))
    if y>=1600: wait.until(lambda d:js("return document.querySelectorAll('#map .atlas-17c-evidence-cue').length>0"))
def count(cls):
    return js("return document.querySelectorAll('#map path.'+arguments[0]).length",cls)
def assert_shapes(n_area,n_link):
    y=int(js("return document.getElementById('bigYear').textContent"))
    source_native_count=n_area-retired_in(y)
    assert source_native_count>=0,(y,n_area,retired_in(y))
    wait.until(lambda d:count('atlas-17c-regional-area')==source_native_count and count('atlas-17c-regional-link')==n_link)
    if js("return window.atlasReadViewport().zoom<5"):
        assert count('atlas-17c-regional-zoom-hint')==source_native_count,"low-zoom original source studies must retain their dated non-metric cues"
    assert js("return [...document.querySelectorAll('#map path.atlas-17c-regional-area')].every(el=>el.getAttribute('stroke-dasharray')!==null||el.style.strokeDasharray!=='')"),'area should be dashed'
def check_1610():
    year(1610)
    wait.until(lambda d:js("return document.getElementById('workspace')?.dataset.atlasReady==='true'"))
    assert_shapes(1,1 if baseline else 0)
    assert count('atlas-17c-5ai-referenced-event')>=2
    js("window.__eighteenthSpatialHost.map.setView([10,79],3,{animate:false})")
    wait.until(lambda d:js("return window.__eighteenthSpatialHost.map.getZoom()===3"))
    def layers():
        return js("""const m=window.__eighteenthSpatialHost.map;
            const rows={hector:[],masuli:[],relation:[]};
            m.eachLayer(l=>{
              const el=l.getElement?.();
              if(!el?.isConnected)return;
              const id=el.dataset.routeId||el.dataset.routeVisualId||l.feature?.id;
              if(id==='R15-1608-HECTOR-QALANSIYAH-SURAT'||
                 id==='17c-eic-surat-bantam-textiles-commercial-market-1610'){
                const row={geometry:l.getLatLngs().map(p=>[p.lat,p.lng]),stroke:el.getAttribute('stroke'),
                           path:el.getAttribute('d'),kind:el.dataset.routeId?'hit':el.dataset.routeVisualId?'visible':'relation'};
                rows[id.startsWith('R15')?'hector':'relation'].push(row);
              }
              if(el.classList.contains('atlas-17c-evidence-cue')&&l.getLatLng){
                const p=l.getLatLng();
                if(p.lat===16.18&&p.lng===81.13)
                  rows.masuli.push({at:[p.lat,p.lng],stroke:el.getAttribute('stroke'),path:el.getAttribute('d')});
              }
            });
            return rows;""")
    wait.until(lambda d:len(layers()['hector'])==2 and len(layers()['masuli'])>=1)
    rows=layers()
    print('EDITOR113_LAYERS',mode,json.dumps(rows,ensure_ascii=False),flush=True)
    assert {r['kind'] for r in rows['hector']}=={'hit','visible'},rows
    assert all(r['geometry']==[[12.68958,53.48709],[21.19594,72.83023]]
               and r['stroke']=='#A4A8AE' and r['path'] and r['path']!='M0 0' for r in rows['hector']),rows
    assert all(r['at']==[16.18,81.13] and r['path'] and r['path']!='M0 0' for r in rows['masuli']),rows
    if baseline:
        assert len(rows['relation'])==1 and rows['relation'][0]['geometry']==[[21.17,72.83],[-6.03,106.16]],rows
        assert rows['relation'][0]['stroke']=='#C49A48' and rows['relation'][0]['path'],rows
    else:
        assert rows['relation']==[],rows
    assert_shapes(1,1 if baseline else 0)
    browser.save_screenshot(str(out/f'editor7-regional-1610-{mode}.png'))
    event='#eventList [data-eid="1610S-E025"]'
    wait.until(lambda d:js("return !!document.querySelector(arguments[0])",event))
    browser.find_element('css selector',event).click()
    entry='#dossierBody .major-story-enter[data-story-open="E6-T12"]'
    wait.until(lambda d:js("return !!document.querySelector(arguments[0])",entry))
    browser.find_element('css selector',entry).click()
    wait.until(lambda d:js("return document.querySelector('.major-story-article')?.dataset.storyId==='E6-T12'"))
    rows['reader']='E6-T12'
    (out/f'editor7-regional-1610-{mode}.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2))
    if not baseline and (out/'editor7-regional-1610-baseline.json').exists():
        prior=json.loads((out/'editor7-regional-1610-baseline.json').read_text())
        for k in ('hector','masuli','reader'):
            # SVG coordinates depend on viewport/pixel rounding; geographic coordinates and style do not.
            def stable(v):
                return [{k:x[k] for k in x if k!='path'} for x in v] if isinstance(v,list) else v
            assert stable(rows[k])==stable(prior[k]),(k,prior[k],rows[k])
        print('PASS EDITOR113 paired 1610 actual public layers and existing reader',flush=True)
    print('PASS: 1610',mode,'Hector, Masulipatnam, EIC reader; relation count',len(rows['relation']),flush=True)

try:
    if baseline:
        check_1610()
        raise SystemExit(0)
    year(1609)
    assert_shapes(1,0)
    year(1613)
    assert_shapes(1,1)
    browser.save_screenshot(str(out/'editor7-regional-1613-ulster-corporate.png'))
    year(1616)
    assert_shapes(0,1)
    year(1622)
    assert_shapes(1,1)
    browser.save_screenshot(str(out/'editor7-regional-1622-persian-hormuz-qeshm.png'))
    check_1610()
    year(1629)
    assert_shapes(1,0) # replaced by two precise modern named Port-Royal site markers
    assert count('atlas-17c-5ai-referenced-event')>=2
    year(1635)
    assert_shapes(1,0)
    year(1649)
    assert_shapes(1,0)
    year(1650)
    assert_shapes(1,0)
    browser.save_screenshot(str(out/'editor7-regional-1650-irish-resistance.png'))
    year(1653)
    assert_shapes(3,0)
    assert count('atlas-17c-evidence-cue')>=2
    browser.save_screenshot(str(out/'editor7-regional-1653-three-county-survey-studies.png'))
    # Event layer and geography layer remain independent.
    js("""let x=document.getElementById('mapLayerEvents');x.checked=false;
          x.dispatchEvent(new Event('change',{bubbles:true}));""")
    assert_shapes(3,0)
    js("""let x=document.getElementById('mapLayerTerritory');x.checked=false;
          x.dispatchEvent(new Event('change',{bubbles:true}));""")
    assert_shapes(0,0)
    year(1658)
    assert_shapes(1,1) # one sourced Jamaica Rio Nuevo 1658 reader frame AND an unrelated evidenced Bengal trade line; no trade area polygon
    year(1690)
    assert_shapes(3,1) # Acadia: Phips Port-Royal transient raid reader box
    browser.save_screenshot(str(out/'editor7-regional-1690-boyne-battle.png'))
    year(1691)
    assert_shapes(1,0)
    year(1692)
    assert_shapes(0,0)
    year(1696)
    assert_shapes(3,0) # three original research boxes have been replaced by three event site points
    assert count('atlas-17c-5ai-referenced-event')>=3
    year(1599)
    assert count('atlas-17c-regional-area')==0
    assert js("return document.getElementById('eventCount').textContent!=='0项'")
    print('PASS: 1609/1613/1616/1622/1635/1649/1650/1653/1658/1690/1691 dashed-study year gates, independent map switches, 1599 retained')
except Exception:
    browser.save_screenshot(str(out/'editor7-regional-studies-failure.png'))
    raise
finally:
    browser.quit()
