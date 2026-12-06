"""1900 global map real-browser baseline and release regression. No application mutations through JS."""
import os,json,time
from pathlib import Path
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.support.ui import WebDriverWait
OUT=Path('browser-smoke-results');OUT.mkdir(exist_ok=True)
BASE=os.environ.get('ATLAS_TEST_URL','http://127.0.0.1:8765/')
baseline=os.environ.get('ATLAS_BASELINE')=='1'
opts=Options()
for a in ('--headless=new','--no-sandbox','--disable-dev-shm-usage','--disable-gpu','--window-size=1780,1020'):opts.add_argument(a)
d=webdriver.Chrome(options=opts);w=WebDriverWait(d,150);js=d.execute_script
def shot(n):d.save_screenshot(str(OUT/('site-legend-'+n+'.png')))
def ready(y):
    d.get(BASE+'?year='+str(y))
    w.until(lambda _:js("return document.getElementById('workspace')?.dataset.atlasReady==='true'&&window.atlasStoryBridge.currentYear()===arguments[0]",y))
    time.sleep(.7)
def click(sel):d.find_element(By.CSS_SELECTOR,sel).click();time.sleep(.45)
def yr(y):
    e=d.find_element(By.ID,'jumpYear');e.send_keys(Keys.CONTROL,'a');e.send_keys(str(y),Keys.ENTER)
    w.until(lambda _:js('return window.atlasStoryBridge.currentYear()===arguments[0]',y));time.sleep(.5)
def state():
    return js("""const h=window.__historicOverlapHost,a=window.atlasDensityAudit(),legend=document.getElementById('atlasPersistentLegend'),map=document.getElementById('map');
    const rings=[...map.querySelectorAll('path.atlas-19c-site')].map(p=>{const b=p.getBoundingClientRect(),x=b.x+b.width/2,y=b.y+b.height/2,t=document.elementFromPoint(x,y);return {d:p.getAttribute('d'),stroke:p.getAttribute('stroke'),dash:p.getAttribute('stroke-dasharray'),fill:p.getAttribute('fill'),interactive:p.classList.contains('leaflet-interactive'),centerHit:t===p,visible:x>=0&&x<innerWidth&&y>=0&&y<innerHeight};});
    return {year:h.getYear(),zoom:window.atlasReadViewport().zoom,areaIds:h.visibleAreaFeatures().filter(r=>r.group==='nineteenthAreas').map(r=>r.feature.id).sort(),eligible:a.eligibleKeys,grouped:a.groupedKeys,hubs:a.hubCount,clusters:a.clusterCount,mode:window.atlasStoryBridge.activeEventWindow().mode,rings:rings,legendParent:legend.parentElement.className,legendAfterFacts:legend.previousElementSibling?.classList.contains('chapter-facts'),legendBeforeEvents:!!(legend.compareDocumentPosition(document.querySelector('.side-section-head'))&Node.DOCUMENT_POSITION_FOLLOWING),legendInMap:map.parentElement.contains(legend)}""")
def log(name,s):
    print(name,json.dumps({**s,'rings':len(s['rings']),'areaIds':len(s['areaIds']),'eligible':len(s['eligible']),'grouped':len(s['grouped'])},ensure_ascii=False),flush=True)
def key(k):ActionChains(d).send_keys(k).perform()
try:
    ready(1900);s=state();log('GLOBAL 1900',s);shot('global-1900')
    assert s['mode']=='rolling4' and s['zoom']<=4
    assert s['eligible']==s['grouped'] and s['areaIds']
    if baseline:
        print('BASELINE RINGS',json.dumps(s['rings'][:8]),flush=True)
        from collections import Counter
        print('BASELINE STROKES',dict(Counter(x['stroke'] for x in s['rings'])),'center hits',sum(x['centerHit'] for x in s['rings']),flush=True)
        assert s['rings'] and s['legendInMap']
    else:
        assert not s['rings'] and s['legendAfterFacts'] and s['legendBeforeEvents'] and not s['legendInMap'],s
    expected=s
    click('#mapLayerTerritory');a=state();log('EVENT ONLY',a);assert not a['rings'] and not a['areaIds'] and a['eligible']==s['eligible']
    click('#mapLayerTerritory');a=state();assert a['areaIds']==s['areaIds']
    click('#mapLayerEvents');a=state();log('TERRITORY ONLY',a);assert not a['eligible'] and a['areaIds']==s['areaIds']
    if not baseline:assert not a['rings']
    click('#mapLayerTerritory');a=state();log('BOTH OFF',a);assert not a['rings'] and not a['eligible'] and not a['areaIds']
    click('#mapLayerTerritory');click('#mapLayerEvents')
    for y in (1899,1901,1900):
        yr(y);a=state();log('YEAR '+str(y),a);assert a['eligible']==a['grouped'] and a['areaIds']
        if not baseline:assert not a['rings']
    # Preserve data in artifact for exact before/after comparisons.
    (OUT/'site-legend-state.json').write_text(json.dumps(expected,ensure_ascii=False))
    if baseline:
        # Try clicking the empty center of an exposed hollow circle, then its painted edge.
        sample=js("""const p=[...document.querySelectorAll('path.atlas-19c-site')].find(p=>{const b=p.getBoundingClientRect();return b.x>300&&b.right<innerWidth-50&&b.y>100&&b.bottom<innerHeight-240&&document.elementFromPoint(b.x+b.width/2,b.y+b.height/2)!==p});if(!p)return null;const b=p.getBoundingClientRect(),r=b.width/2,cx=b.x+r,cy=b.y+b.height/2;for(let i=0;i<360;i+=3){const t=i*Math.PI/180,x=cx+r*Math.cos(t),y=cy+r*Math.sin(t);if(document.elementFromPoint(x,y)===p)return {cx,cy,x,y,stroke:p.getAttribute('stroke')};}return null;""")
        print('BASELINE HOLLOW HIT SAMPLE',sample,flush=True)
        if sample:
            ActionChains(d).move_by_offset(sample['cx'],sample['cy']).click().perform();time.sleep(.4)
            print('BASELINE center dossier',js("return !document.getElementById('workspace').classList.contains('dossier-collapsed')"),flush=True)
        print('BASELINE COMPLETE',flush=True)
    else:
        # Zoom using actual keyboard on map: retain all named locations at local scale.
        d.find_element(By.ID,'map').send_keys(Keys.ADD,Keys.ADD,Keys.ADD,Keys.ADD)
        w.until(lambda _:js('return window.atlasReadViewport().zoom>=7'));time.sleep(.8)
        a=state();log('LOCAL 1900',a);assert a['rings'] and all(x['fill']!='none' for x in a['rings'])
        shot('local-1900')
        # Site click target is a filled SVG point; verify real mouse hit at an unoccluded center.
        hit=js("""return [...document.querySelectorAll('path.atlas-19c-site')].map(p=>{const b=p.getBoundingClientRect(),x=b.x+b.width/2,y=b.y+b.height/2;return document.elementFromPoint(x,y)===p?{x,y}:null}).find(Boolean)||null""")
        if not hit:
            # Keyboard zoom centered on current map may not be near a site: use a known existing site via map pan in regression only.
            print('LOCAL no exposed center in current viewport',flush=True)
        else:
            ActionChains(d).move_by_offset(hit['x'],hit['y']).click().perform()
            w.until(lambda _:js("return !document.getElementById('workspace').classList.contains('dossier-collapsed')"))
            print('PASS mouse local site dossier',d.find_element(By.CSS_SELECTOR,'#dossierBody h2').text,flush=True)
            shot('local-site-dossier')
        print('PASS global circle suppression, data/aggregation conservation, legend order and four switch states',flush=True)
except Exception:
    shot('failure');raise
finally:d.quit()
