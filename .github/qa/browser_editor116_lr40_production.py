#!/usr/bin/env python3
"""Real disk-loaded candidate and baseline on separate HTTP origins; no response interception."""
import json,os,traceback
from pathlib import Path
from lr02_period_browser_compat import restore_catalog as restore_lr02_catalog, restore_public_rows as restore_lr02_public_rows, visible_candidate as lr02_visible, candidate as verify_lr02_candidate
from urllib.parse import parse_qs,urlparse
from playwright.sync_api import sync_playwright
BASE=os.environ.get('ATLAS_URL','http://127.0.0.1:8765/')
BASELINE=os.environ.get('ATLAS_BASELINE_URL','http://127.0.0.1:8766/')
OUT=Path('browser-smoke-results');OUT.mkdir(exist_ok=True)
D=json.loads(Path('.github/qa/editor115-lr40-candidate.json').read_text(encoding='utf-8'))
TARGET='LR40'
PREFIX='editor116-lr40-production'
ROUTES={r['id']:r for r in D['catalog']['routes']}
DELTAS={'LR40':{**D['article_delta'],'route_id':'LR40'}}
ALL_IDS={'LR01','LR04-MADRAS','LR04-CALCUTTA','LR10','LR08','LR09','LR05','LR06','LR07','LR40','LR02'}
PUBLISHED=ALL_IDS-{'LR02'}
NORTH=json.loads(Path('.github/qa/editor117-north-atlantic-evidence.json').read_text(encoding='utf-8'))
for row in NORTH['registry']:
    ROUTES[row['route']['id']]=row['route'];DELTAS[row['route']['id']]=row['delta']
ALL_IDS|={'LR39','LR37','LR38'}
PUBLISHED|={'LR39','LR37'}
SELECTED={'LR40','LR39','LR37'}
YEARS=[1689,1690,1691,1692]
RESULTS=[]
FAILURES=[]
d=DELTAS[TARGET]
F={'catalog':json.loads(Path('data/long-running-routes.json').read_text(encoding='utf-8')),'articles':{d['article_file']:json.loads(Path(d['article_file']).read_text(encoding='utf-8'))}}
RAW_CATALOG=F['catalog']
assert RAW_CATALOG==verify_lr02_candidate()
F['catalog']=restore_lr02_catalog(RAW_CATALOG)
# LR02 is a separately fixed increment absent from this historical baseline.
LR02=json.loads(Path('.github/qa/editor123-lr02-fixed-evidence.json').read_text(encoding='utf-8'))
lr02_rows=[r for r in F['catalog']['routes'] if r['id']=='LR02']
if lr02_rows:
    assert lr02_rows==[LR02['route']]
    assert [s for s in F['catalog']['sources'] if s['id'] in {q['id'] for q in LR02['sources']}]==LR02['sources']
    SELECTED.add('LR02');PUBLISHED.add('LR02');ROUTES['LR02']=LR02['route']
    YEARS=sorted(set(YEARS)|{1836,1837,1838,1839})
# LR38 is an exact independent candidate increment, never an old baseline route.
LR38=json.loads(Path('.github/qa/editor128-lr38-fixed-evidence.json').read_text(encoding='utf-8'))['registry'][0]
if any(r['id']=='LR38' for r in F['catalog']['routes']):
    assert [r for r in F['catalog']['routes'] if r['id']=='LR38']==[LR38['route']]
    assert [s for s in F['catalog']['sources'] if s['id'] in {q['id'] for q in LR38['sources']}]==LR38['sources']
    SELECTED.add('LR38');PUBLISHED.add('LR38');ROUTES['LR38']=LR38['route']
    YEARS=sorted(set(YEARS)|{1763,1769,1775,1776,1783,1784,1794,1795})
# Exact separately fixed Lisbon increment; original baselines never contained it.
import hashlib
_lisbon_raw=Path('.github/qa/editor129-lisbon-evidence.json').read_bytes()
assert hashlib.sha1(b'blob '+str(len(_lisbon_raw)).encode()+b'\0'+_lisbon_raw).hexdigest()=='089d144f9ac7ad59b3cd34e2493936cc56e767e7'
LISBON=json.loads(_lisbon_raw)['registry'][0]
_lisbon_rows=[r for r in F['catalog']['routes'] if r['id']=='LR38-LISBON']
if _lisbon_rows:
    assert _lisbon_rows==[LISBON['route']]
    assert [s for s in F['catalog']['sources'] if s['id'] in {q['id'] for q in LISBON['sources']}]==LISBON['sources']
    ALL_IDS.add('LR38-LISBON')
    SELECTED.add('LR38-LISBON');PUBLISHED.add('LR38-LISBON');ROUTES['LR38-LISBON']=LISBON['route']
    YEARS=sorted(set(YEARS)|{1792,1793,1794,1819,1820,1821,1833,1834,1835})
import hashlib
_mu_raw=Path('.github/qa/editor131-mauritius-evidence.json').read_bytes()
assert hashlib.sha1(b'blob '+str(len(_mu_raw)).encode()+b'\0'+_mu_raw).hexdigest()=='308bc8951f5677019ec46752695f6be8e7a2bd44'
MU=json.loads(_mu_raw); _mu_id=MU['route']['id']
_mu_rows=[r for r in F['catalog']['routes'] if r['id']==_mu_id]
if _mu_rows:
    assert _mu_rows==[MU['route']]
    assert [s for s in F['catalog']['sources'] if s['id'] in {q['id'] for q in MU['sources']}]==MU['sources']
    ALL_IDS.add(_mu_id);SELECTED.add(_mu_id);PUBLISHED.add(_mu_id);ROUTES[_mu_id]=MU['route']
    YEARS=sorted(set(YEARS)|{1833,1834,1835,1839,1842,1843,1844})
import hashlib
_bom_raw=Path('.github/qa/editor132-bombay-evidence.json').read_bytes()
assert hashlib.sha1(b'blob '+str(len(_bom_raw)).encode()+b'\0'+_bom_raw).hexdigest()=='711f033a4f82f9f3248b1a2a90a1f9cf626c6834'
BOM=json.loads(_bom_raw); _bom_id=BOM['route']['id']
_bom_rows=[r for r in F['catalog']['routes'] if r['id']==_bom_id]
if _bom_rows:
    assert _bom_rows==[BOM['route']]
    assert [s for s in F['catalog']['sources'] if s['id'] in {q['id'] for q in BOM['sources']}]==BOM['sources']
    ALL_IDS.add(_bom_id);SELECTED.add(_bom_id);PUBLISHED.add(_bom_id);ROUTES[_bom_id]=BOM['route']
    YEARS=sorted(set(YEARS)|{1833,1834,1835,1838,1839,1842,1843,1844})
_mad_raw=Path('.github/qa/editor134-madras-evidence.json').read_bytes()
assert hashlib.sha1(b'blob '+str(len(_mad_raw)).encode()+b'\0'+_mad_raw).hexdigest()=='9398bc728fa6cbc46a3aae48d0d19901f758a96d'
MAD=json.loads(_mad_raw); _mad_id=MAD['route']['id']
_mad_rows=[r for r in F['catalog']['routes'] if r['id']==_mad_id]
if _mad_rows:
    assert _mad_rows==[MAD['route']]
    assert [s for s in F['catalog']['sources'] if s['id'] in {q['id'] for q in MAD['sources']}]==MAD['sources']
    ALL_IDS.add(_mad_id);SELECTED.add(_mad_id);PUBLISHED.add(_mad_id);ROUTES[_mad_id]=MAD['route']
    YEARS=sorted(set(YEARS)|{1842,1843,1844,1845,1864,1865,1866,1889})
from rio_browser_expectations import checked_rio_routes
from joint_898_browser_expectations import checked_routes as checked_caribbean_routes
from nauru_browser_expectations import checked_routes as checked_nauru_routes
from banaba_browser_expectations import checked_routes as checked_banaba_routes
# The Nauru helper checks its original Auckland record followed by the South
# Island increment. The independently checked Banaba–Auckland record was
# published between them; keep that exact catalog order in the calendar.
_nauru_and_south=checked_nauru_routes(F['catalog'])
_banaba=checked_banaba_routes(F['catalog'])
_phosphate=_nauru_and_south[:1]+_banaba+_nauru_and_south[1:]
assert [r for r in F['catalog']['routes'] if r['id'] in {v['id'] for v in _phosphate}]==_phosphate
from grenada_browser_expectations import checked_routes as checked_grenada_routes
# Keep the independently validated release groups in their exact catalog order:
# Rio, Auckland/South Island, Grenada, then Editor139 Caribbean. This is the
# activeEventWindow order (not the anchor-year order of publicRouteAuditCatalog).
for _rio in checked_rio_routes(F['catalog'])+_phosphate+checked_grenada_routes(F['catalog'])+checked_caribbean_routes(F['catalog']):
    _rio_id=_rio['id'];ALL_IDS.add(_rio_id);SELECTED.add(_rio_id);PUBLISHED.add(_rio_id);ROUTES[_rio_id]=_rio
    YEARS=sorted(set(YEARS)|{v for y in _rio['valid_years'] for v in (y-1,y,y+1)})
# Reject any reordering of a registered increment; keep the browser comparison
# below exact, including old routeIds, rows and eventKeys.
assert [r['id'] for r in F['catalog']['routes'] if r['id'] in SELECTED]==[rid for rid in ROUTES if rid in SELECTED]
LIVE={'routes':[r for r in F['catalog']['routes'] if r['id'] not in SELECTED]}
OLD_IDS={r['id'] for r in LIVE['routes']}
assert OLD_IDS==PUBLISHED-SELECTED
assert [r for r in F['catalog']['routes'] if r['id']=='LR40']==[{**ROUTES['LR40'],'publication_review':'approved'}]
# Only two independently reviewed T048 titles may differ from the old reader.
# Dates, priority tags and the actual year-window boundaries stay explicit.
from zanzibar_browser_expectations import checked_routes as checked_zanzibar_routes
T048_ACTIVE=bool(checked_zanzibar_routes(F['catalog']))
T048_TITLES={
    'E20-T048-PROT37':(1937,'1937—1938年','印度商界停业与丁香贸易抵制','印度商界停业与跨境丁香抵制','印度商界停业与跨境丁香抵制'),
    # The current reader strips only a 16xx year prefix; 1961 remains part of the title.
    'E20-T048-EL61':(1961,'1961年','地方选举产生立法会议多数席位','1961年选举与两委员会非官方多数','1961年选举与两委员会非官方多数'),
}
T048_WINDOWS={rid:{f'{event_year}-showYearEventsOnly',
                   *(f'{y}-showRollingFourYears' for y in range(event_year,event_year+4)),
                   *(f'{y}-showDecadeEventsToYear' for y in range(event_year,event_year//10*10+10))}
              for rid,(event_year,*_) in T048_TITLES.items()}
assert {rid:len(keys) for rid,keys in T048_WINDOWS.items()}=={'E20-T048-PROT37':8,'E20-T048-EL61':14}
if T048_ACTIVE:
    # Keep every original route year and add all affected calendar windows
    # plus before/after negatives, including the rolling cross-decade boundary.
    YEARS=sorted(set(YEARS)|set(range(1936,1942))|set(range(1960,1971)))

def expected_t048_rows(key,rows):
    """Exact leaf copy and only the EL61 title-sort move; never use candidate rows as expectations."""
    out=[row[:] for row in rows]
    year=int(key.split('-')[0])
    for rid,(event_year,date,old_title,new_name,new_title) in T048_TITLES.items():
        positions=[i for i,row in enumerate(out) if row[0]==rid]
        assert len(positions)==int(key in T048_WINDOWS[rid]),(key,rid,'old event-window membership',positions)
        if not positions:continue
        i=positions[0]
        suffix=' 本年新 关键' if year==event_year else ' 关键'
        assert out[i]==[rid,date+old_title+suffix],(key,rid,out[i])
        if rid=='E20-T048-PROT37':
            assert i>0 and i+1<len(out) and [r[0] for r in out[i-1:i+2]]==['E20-T032-EXILE',rid,'E20-T074-LAW37'],(key,'PROT37 original order')
            out[i][1]=date+new_title+suffix
        else:
            # renderEventList sorts the original year/priority cohort by raw name
            # with localeCompare('zh'). The new numeric prefix precedes the two
            # original preceding T055 rows, and changes no other relative order.
            assert i>=2 and [r[0] for r in out[i-2:i+1]]==['E20-T055-C61VOTEN','E20-T055-NORTH61',rid],(key,'EL61 original order')
            out.pop(i)
            out.insert(i-2,[rid,date+new_title+suffix])
    return out

PIXEL="""([id,a,b])=>{const h=document.querySelector('#map [data-route-id="'+id+'"]'),rect=document.querySelector('#map').getBoundingClientRect(),m=window.__eighteenthSpatialHost.map,z=m.getZoom();if(!h||!h.getScreenCTM())return null;const x=m.project(a,z),y=m.project(b,z);for(const f of [.5,.4,.6,.3,.7,.2,.8]){const pos=m.latLngToContainerPoint(m.unproject([x.x+(y.x-x.x)*f,x.y+(y.y-x.y)*f],z)),xx=Math.round(rect.left+pos.x),yy=Math.round(rect.top+pos.y);if(xx<=rect.left+8||xx>=rect.right-8||yy<=rect.top+8||yy>=rect.bottom-8||document.elementFromPoint(xx,yy)!==h)continue;const q=h.ownerSVGElement.createSVGPoint();q.x=xx;q.y=yy;if(h.isPointInStroke(q.matrixTransform(h.getScreenCTM().inverse())))return {x:xx,y:yy};}return null;}"""
PAIR="""([id,expected,a,b])=>{const m=window.__eighteenthSpatialHost.map,h=document.querySelector('[data-route-id="'+id+'"]'),v=document.querySelector('[data-route-visual-id="'+id+'"]');if(!h||!v)return false;let hg,vg,layer;m.eachLayer(l=>{const e=l.getElement?.();if(e===h)hg=l.getLatLngs();if(e===v){vg=l.getLatLngs();layer=l;}});const arr=x=>x.map(y=>y.map(p=>[p.lat,p.lng]));if(!hg||!vg||!layer||JSON.stringify(arr(hg))!==JSON.stringify(expected)||JSON.stringify(arr(vg))!==JSON.stringify(expected)||h.getAttribute('d')!==v.getAttribute('d')||!v.getAttribute('stroke-dasharray')||layer.options.smoothFactor!==0)return false;const z=m.getZoom(),x=m.project(a,z),y=m.project(b,z),o=m.getPixelOrigin(),p=L.point((x.x+y.x)/2-o.x,(x.y+y.y)/2-o.y);let best=Infinity;for(const s of layer._parts||[])for(let i=1;i<s.length;i++)best=Math.min(best,L.LineUtil.pointToSegmentDistance(p,s[i-1],s[i]));return best<=2;}"""
FRAME="""()=>{const m=window.__eighteenthSpatialHost.map,c=m.getCenter();return {year:atlasStoryBridge.currentYear(),lat:c.lat,lng:c.lng,zoom:m.getZoom()};}"""
def run(browser,touch):
    name='desktop-touch' if touch else 'desktop-mouse'
    ctx=browser.new_context(viewport={'width':1780,'height':1020},has_touch=touch,is_mobile=False)
    p=ctx.new_page();p.set_default_timeout(30000)
    current='boot'
    active_base=BASELINE
    fulfilled=set()
    def observed(response):
        if response.url.startswith(BASE) and response.status==200:
            path=urlparse(response.url).path.lstrip('/')
            if path=='data/long-running-routes.json':fulfilled.add('catalog')
            elif path in F['articles']:fulfilled.add(path)
    p.on('response',observed)
    p.on('console',lambda msg: print(name,'CONSOLE',msg.text,flush=True) if msg.type=='warning' and 'Long-running routes withheld' in msg.text else None)
    print('START LR40',name,flush=True)
    def click(sel):
        loc=p.locator(sel).first
        loc.tap() if touch else loc.click()
    def point(q):
        p.touchscreen.tap(q['x'],q['y']) if touch else p.mouse.click(q['x'],q['y'])
    def ready(y):
        p.wait_for_function("y=>document.getElementById('workspace').dataset.atlasReady==='true'&&atlasStoryBridge.currentYear()===y",arg=y,timeout=90000)
    def load(y,params=''):
        p.goto(active_base+'?year='+str(y)+params,wait_until='domcontentloaded',timeout=90000);ready(y)
    def map_ready():
        if p.locator('#resetDossier').is_visible():click('#resetDossier')
        p.wait_for_function("!document.querySelector('.map-stage').inert")
        p.wait_for_timeout(250)
    def jump(y):
        map_ready();f=p.locator('#jumpYear');f.fill(str(y));f.press('Enter');ready(y)
    def selected(rid,y):
        p.wait_for_function("([id,y])=>atlasStoryBridge.selectedEventId()===id&&atlasStoryBridge.currentYear()===y",arg=[rid,y])
        assert p.locator(f'#map [data-route-id="{rid}"]').count()==1
        assert p.locator(f'#map [data-long-route-endpoint="{rid}"]').count()==2
        observations=p.locator('#dossierBody details.source-details').filter(has=p.locator('summary',has_text='同期记录'))
        assert observations.count()==1
        assert p.locator('#dossierBody summary',has_text='跨年多船记录').count()==0
        rows=observations.locator('li').all_text_contents()
        assert len(rows)==2 and '1690年 · 57条到港记录' in rows[0] and '1691年 · 78条到港记录' in rows[1],(name,rid,rows)
        assert '9月25日至12月25日' in rows[0] and all('CO 33/13' in row and 'E111-07' in row for row in rows),rows
        assert '缺段' not in p.locator('#dossierBody').inner_text()
    def article(d):
        p.locator(f'.major-story-article[data-story-id="{d["story_id"]}"]').wait_for(state='visible')
    def section(d):
        p.wait_for_function("""s=>{const b=document.getElementById('dossierBody').getBoundingClientRect(),e=document.getElementById('story-section-'+s)?.getBoundingClientRect();return e&&e.top<=b.bottom&&e.bottom>b.top;}""",arg=d['section_id'])
        body=p.locator('#story-section-'+d['section_id']).inner_text()
        assert all(para in body for para in d['append_paragraphs']), (name,d['route_id'],'proposed paragraphs missing')
    def open_story(rid,y):
        d=DELTAS[rid]
        click(f'[data-long-route-id="{rid}"][data-long-route-story="{d["story_id"]}"][data-long-route-section="{d["section_id"]}"]')
        article(d);section(d)
        q=parse_qs(urlparse(p.url).query)
        assert q.get('route')==[rid] and q.get('section')==[d['section_id']] and q.get('year')==[str(y)],q
    def view(a,b):
        p.evaluate("""([a,b])=>{const m=window.__eighteenthSpatialHost.map;m.invalidateSize({pan:false});m.fitBounds(L.latLngBounds([a,b]),{maxZoom:9,padding:[120,120],animate:false});}""",[a,b])
        p.wait_for_timeout(220)
    def hit_edge(rid,i,y):
        r=ROUTES[rid];pts=r['segments'][0];a,b=pts[i:i+2]
        map_ready();view(a,b)
        p.wait_for_function(PAIR,arg=[rid,r['segments'],a,b])
        # Synchronous predicate plus two stable topmost pixel samples; bounded, no async Promise.
        q=None
        for _ in range(60):
            p.wait_for_function("()=>!window.__eighteenthSpatialHost.map._animatingZoom&&!window.__eighteenthSpatialHost.map._panAnim?._inProgress",timeout=30000)
            one=p.evaluate(PIXEL,[rid,a,b]);p.wait_for_timeout(100)
            two=p.evaluate(PIXEL,[rid,a,b])
            if one and one==two:q=two;break
        assert q,(rid,i,'no stable physically clickable pixel')
        ll=p.evaluate("""q=>{const m=window.__eighteenthSpatialHost.map,b=m.getContainer().getBoundingClientRect(),v=m.containerPointToLatLng([q.x-b.left,q.y-b.top]);return [v.lat,v.lng];}""",q)
        point(q);selected(rid,y)
        return {'edge':i,'pointer':q,'actual_latlng':ll}
    def hit_endpoint(rid,i,y):
        r=ROUTES[rid];pts=r['segments'][0];a,b=pts[:2] if i==0 else pts[-2:]
        map_ready();view(a,b)
        loc=p.locator(f'[data-long-route-endpoint="{rid}"][data-endpoint-index="{i}"]')
        loc.wait_for(state='visible')
        q=loc.evaluate("""e=>{const b=e.getBoundingClientRect(),x=b.x+b.width/2,y=b.y+b.height/2;return document.elementFromPoint(x,y)===e?{x,y}:null;}""")
        assert q,(name,rid,i,'endpoint not physically clickable');point(q);selected(rid,y)
    try:
        # Unapproved candidates must have no entry in the actual, un-intercepted baseline.
        current='production negative shares'
        for rid,d in DELTAS.items():
            if rid!=TARGET:continue
            y=ROUTES[rid]['story_links'][0]['year']
            load(y,'&route='+rid)
            assert not p.locator(f'#map [data-route-id="{rid}"]').count()
            assert p.evaluate("id=>atlasStoryBridge.selectedEventId()!==id",rid)
            load(y,'&route='+rid+'&story='+d['story_id']+'&section='+d['section_id'])
            p.wait_for_timeout(350)
            assert not p.locator('.major-story-article').count()
        old_catalog=p.evaluate("atlasStoryBridge.publicRouteAuditCatalog()")
        old_ids={x['route']['id'] for x in old_catalog}
        assert not SELECTED&old_ids and OLD_IDS<=old_ids
        baseline_data=ctx.request.get(BASELINE+'data/long-running-routes.json')
        assert baseline_data.status==200 and baseline_data.json()['routes']==LIVE['routes']
        def named_markup():
            el=p.locator('#dossierBody details.source-details').filter(has=p.locator('summary',has_text='跨年多船记录'))
            assert el.count()==1
            return el.inner_html()
        old_markup={}
        for old in LIVE['routes']:
            rid=old['id'];load(old['valid_years'][0],'&route='+rid)
            p.wait_for_function("id=>atlasStoryBridge.selectedEventId()===id",arg=rid)
            old_markup[rid]=named_markup()
        def old_snapshot():
            return sorted(p.locator('#map [data-route-id]').evaluate_all("els=>els.map(e=>e.dataset.routeId)"))
        old_frames={}
        for y in sorted({1774,1775,1832,1860,1898,*ROUTES[TARGET]['valid_years']}):
            jump(y);click('#showYearEventsOnly');old_frames[y]=old_snapshot()
        assert 'R02-1774-1775-AFRICA-NEW-CALABAR-ST-KITTS' in old_frames[1774]
        assert 'LR01' in old_frames[1832] and {'LR04-MADRAS','LR04-CALCUTTA'}<=set(old_frames[1860])
        def calendar_frames():
            frames={}
            for year in YEARS:
                jump(year)
                for mode in ('showYearEventsOnly','showRollingFourYears','showDecadeEventsToYear'):
                    click('#'+mode);map_ready()
                    audit=p.evaluate("window.atlasDensityAudit?.()||null")
                    assert audit and audit['eligibleKeys']==audit['groupedKeys'],(year,mode,audit)
                    ids=p.evaluate("window.atlasStoryBridge.activeEventWindow()?.routeIds||[]")
                    rows=p.locator('#eventList [data-eid]').evaluate_all("es=>es.map(e=>[e.dataset.eid,e.textContent.trim()])")
                    frames[f'{year}-{mode}']={'rows':rows,'routeIds':ids,'eventKeys':audit['eligibleKeys']}
            return frames
        old_calendar=calendar_frames()
        (OUT/f'{PREFIX}-{name}-baseline-calendar.json').write_text(json.dumps(old_calendar,ensure_ascii=False,indent=2),encoding='utf-8')
        current='actual candidate HTTP files'
        active_base=BASE
        for path,expected in [('data/long-running-routes.json',RAW_CATALOG),*F['articles'].items()]:
            response=ctx.request.get(BASE+path)
            assert response.status==200 and response.json()==expected,path
        load(1764)
        assert p.evaluate("matchMedia('(pointer:coarse)').matches")==touch
        actual=restore_lr02_public_rows(p.evaluate("atlasStoryBridge.publicRouteAuditCatalog()"))
        cat={x['route']['id'] for x in actual}
        assert set(ROUTES)<=cat and OLD_IDS<=cat and not (ALL_IDS-PUBLISHED)&cat
        assert [x for x in actual if x['route']['id'] not in ROUTES]==old_catalog,'old public route catalog changed'
        assert 'catalog' in fulfilled,fulfilled
        for rid,y in [('LR05',1750),('LR06',1744),('LR07',1708),('LR08',1680),('LR09',1700),('LR02',1839),('LR40',1690)]:
            if rid in PUBLISHED and not (rid=='LR02' and y==1839):continue
            load(y,'&route='+rid)
            assert p.locator(f'#map [data-route-id="{rid}"]').count()==0
            assert p.evaluate('id=>atlasStoryBridge.selectedEventId()!==id',rid)
        load(1764)
        for y,expected in old_frames.items():
            jump(y);click('#showYearEventsOnly');actual=old_snapshot()
            added=sorted(rid for rid,r in ROUTES.items() if lr02_visible(r,y))
            assert sorted(actual)==sorted(expected+added+(['LR02'] if 'LR02' in OLD_IDS and 1831<=y<=1836 else [])),(name,y,expected,added,actual)
        current='exact LR40 calendar delta'
        actual_calendar=calendar_frames()
        (OUT/f'{PREFIX}-{name}-candidate-calendar.json').write_text(json.dumps(actual_calendar,ensure_ascii=False,indent=2),encoding='utf-8')
        assert set(actual_calendar)==set(old_calendar) and len(old_calendar)==len(YEARS)*3
        if T048_ACTIVE:
            for rid,(event_year,date,old_title,new_name,new_title) in T048_TITLES.items():
                decade=event_year//10*10
                path=f'data/stories/serial/chronology-{decade}-{decade+9}.json'
                for origin,title in ((BASELINE,old_title),(BASE,new_name)):
                    response=ctx.request.get(origin+path)
                    assert response.status==200,(origin,path)
                    records=[e for e in response.json()['events'] if e['id']==rid]
                    assert len(records)==1 and (records[0]['year'],records[0]['date_label'],records[0]['name'],records[0]['significance']['level'])==(event_year,date,title,6),(origin,rid,records)
                assert T048_WINDOWS[rid]<=set(old_calendar),(name,rid,'missing calendar window')
        t048_hits={rid:[] for rid in T048_TITLES}
        for key,old in old_calendar.items():
            year=int(key.split('-')[0])
            assert not SELECTED.intersection(old['routeIds']),(name,key,old)
            added=[rid for rid,r in ROUTES.items() if lr02_visible(r,year)]
            expected={**old,'routeIds':old['routeIds']+added}
            if T048_ACTIVE:
                expected['rows']=expected_t048_rows(key,old['rows'])
            assert actual_calendar[key]==expected,(name,key,expected,actual_calendar[key])
            if T048_ACTIVE:
                for rid,windows in T048_WINDOWS.items():
                    if key in windows:
                        before=next(i for i,row in enumerate(old['rows']) if row[0]==rid)
                        after=next(i for i,row in enumerate(expected['rows']) if row[0]==rid)
                        t048_hits[rid].append(key)
                        print('PASS EXACT T048 CALENDAR ROW',name,key,rid,'index',before,'->',after,flush=True)
            print('PASS EXACT LR40 CALENDAR',name,key,'added',added,flush=True)
        if T048_ACTIVE:
            assert {rid:set(keys) for rid,keys in t048_hits.items()}==T048_WINDOWS
            print('PASS T048 EXACT COMPLETE WINDOWS',name,{rid:len(keys) for rid,keys in t048_hits.items()},'all frames',len(old_calendar),flush=True)
        for old in LIVE['routes']:
            y=old['valid_years'][0];rid=old['id'];link=old['story_links'][0]
            load(y,'&route='+rid)
            p.wait_for_function("id=>atlasStoryBridge.selectedEventId()===id",arg=rid)
            assert named_markup()==old_markup[rid],('old named dossier changed',rid)
            click(f'[data-long-route-id="{rid}"][data-long-route-story="{link["story_id"]}"][data-long-route-section="{link["section_id"]}"]')
            p.locator(f'.major-story-article[data-story-id="{link["story_id"]}"]').wait_for(state='visible')
            click('.major-story-header [data-story-return]')
            p.wait_for_function("id=>atlasStoryBridge.selectedEventId()===id",arg=rid)
        print('PASS LR40 PRODUCTION ISOLATION AND OLD ROUTES',name,len(old_catalog),flush=True)
        for y in YEARS:
            current='year '+str(y);jump(y)
            for mode in ('showYearEventsOnly','showRollingFourYears','showDecadeEventsToYear'):
                click('#'+mode)
                expected={rid for rid,r in ROUTES.items() if lr02_visible(r,y)}
                for attr in ('data-route-id','data-route-visual-id'):
                    actual=set(p.locator(f'#map [{attr}]').evaluate_all("(els,attr)=>els.map(e=>e.getAttribute(attr))",attr))&set(ROUTES)
                    assert actual==expected,(name,y,mode,attr,actual,expected)
                actual=p.locator('#map [data-long-route-endpoint]').evaluate_all("els=>els.map(e=>e.dataset.longRouteEndpoint)")
                assert all(actual.count(rid)==2*int(rid in expected) for rid in ROUTES)
        print('PASS LR40 YEAR MODES',name,len(YEARS)*3,flush=True)
        for rid,r in ROUTES.items():
            if rid!=TARGET:continue
            current=rid;d=DELTAS[rid];y=r['story_links'][0]['year'];pts=r['segments'][0];jump(y)
            # Every edge must retain the source geometry, clipped midpoint and identical hit stroke.
            for a,b in zip(pts,pts[1:]):
                view(a,b);p.wait_for_function(PAIR,arg=[rid,r['segments'],a,b])
            print('PASS LR40 EDGES',name,rid,len(pts)-1,flush=True)
            clicks=[]
            for observed in r['valid_years']:
                jump(observed);hit_edge(rid,(len(pts)-2)//2,observed);open_story(rid,observed);click('.major-story-header [data-story-return]');selected(rid,observed)
            jump(y)
            for i in sorted({0,(len(pts)-2)//2,len(pts)-2}):
                clicks.append(hit_edge(rid,i,y));open_story(rid,y);click('.major-story-header [data-story-return]');selected(rid,y)
            for i in (0,1):
                hit_endpoint(rid,i,y);open_story(rid,y);click('.major-story-header [data-story-return]');selected(rid,y)
            hit_edge(rid,(len(pts)-2)//2,y)
            assert parse_qs(urlparse(p.url).query).get('route')==[rid]
            p.reload(wait_until='domcontentloaded');ready(y);selected(rid,y);frame=p.evaluate(FRAME)
            open_story(rid,y);p.reload(wait_until='domcontentloaded');ready(y);article(d);section(d)
            click('.major-story-header [data-story-return]');selected(rid,y)
            now=p.evaluate(FRAME);assert now['zoom']==frame['zoom'] and abs(now['lat']-frame['lat'])<.4 and abs(now['lng']-frame['lng'])<.4,(frame,now)
            # Open from the ordinary, originally published article's dated event.
            load(d['ordinary_story_year'],'&story='+d['story_id']+'&event='+d['ordinary_story_event']);article(d)
            click('#story-section-'+d['section_id']+f' [data-long-route-jump="{rid}"]');selected(rid,y)
            click('[data-story-back]');article(d);section(d)
            # Share on an observed-year gap must fail.
            for bad in (1689,1692):
                load(bad,'&route='+rid+'&story='+d['story_id']+'&section='+d['section_id']);assert not p.locator('.major-story-article').count()
                assert p.locator(f'#map [data-route-id="{rid}"]').count()==0
            load(y,'&route='+rid+'&story='+d['story_id']+'&section=invalid');assert not p.locator('.major-story-article').count()
            load(y);hit_edge(rid,(len(pts)-2)//2,y);p.screenshot(path=str(OUT/f'{PREFIX}-{name}-{rid}-archive.png'))
            open_story(rid,y);p.screenshot(path=str(OUT/f'{PREFIX}-{name}-{rid}-section.png'))
            assert fulfilled=={'catalog',*F['articles']},fulfilled
            RESULTS.append({'device':name,'id':rid,'status':'PASS','fixture_only':False,'physical_edges':len(pts)-1,'actual_clicks':clicks,'endpoint_clicks':2,'year_modes':len(YEARS)*3,'refresh_return':True,'ordinary_story_jump':True})
            print('PASS LR40 PRODUCTION',name,rid,flush=True)
    except Exception:
        print('FAILED LR40',name,current,flush=True)
        traceback.print_exc()
        try:p.screenshot(path=str(OUT/f'{PREFIX}-{name}-failure.png'),timeout=5000)
        except Exception as diagnostic:print('SCREENSHOT DIAGNOSTIC FAILED (original exception preserved)',repr(diagnostic),flush=True)
        raise
    finally:
        try:ctx.close()
        except Exception as diagnostic:print('CONTEXT CLOSE DIAGNOSTIC',repr(diagnostic),flush=True)
        (OUT/f'{PREFIX}-browser-{name}.json').write_text(json.dumps(RESULTS,ensure_ascii=False,indent=2),encoding='utf-8')
with sync_playwright() as p:
    browser=p.chromium.launch(headless=True,args=['--no-sandbox'])
    try:
        mode=os.environ.get('ATLAS_DEVICE','both')
        assert mode in ('both','mouse','touch')
        modes=(False,True) if mode=='both' else (mode=='touch',)
        for touch in modes:
            try:run(browser,touch)
            except Exception as exc:
                traceback.print_exc()
                FAILURES.append({'device':'desktop-touch' if touch else 'desktop-mouse','error':repr(exc)})
    finally:
        browser.close()
        (OUT/f'{PREFIX}-failures-{mode}.json').write_text(json.dumps(FAILURES,ensure_ascii=False,indent=2),encoding='utf-8')
    assert not FAILURES,FAILURES
    assert len(RESULTS)==len(modes) and all(x['id']==TARGET for x in RESULTS),RESULTS
