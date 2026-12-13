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
D=json.loads(Path('.github/qa/editor117-north-atlantic-evidence.json').read_text(encoding='utf-8'))
TARGET=os.environ['ATLAS_TARGET']
PREFIX='editor117-north-atlantic-'+TARGET
ROUTES={x['route']['id']:x['route'] for x in D['registry']}
DELTAS={x['route']['id']:x['delta'] for x in D['registry']}
ALL_IDS={'LR01','LR04-MADRAS','LR04-CALCUTTA','LR10','LR08','LR09','LR05','LR06','LR07','LR40','LR02','LR39','LR37','LR38'}
PUBLISHED=ALL_IDS-{'LR02','LR38'}
SELECTED={'LR39','LR37'}
YEARS=sorted({v for r in ROUTES.values() for y in r['valid_years'] for v in (y-1,y,y+1)}|{1640,1675,1676,1677,1690,1692})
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
# Exact separately fixed LR38 increment.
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
from rio_browser_expectations import checked_routes
from nauru_browser_expectations import checked_routes as checked_nauru_routes
from banaba_browser_expectations import checked_routes as checked_banaba_routes
from grenada_browser_expectations import checked_routes as checked_grenada_routes
_nauru_and_south=checked_nauru_routes(F['catalog'])
_banaba=checked_banaba_routes(F['catalog'])
_phosphate=_nauru_and_south[:1]+_banaba+_nauru_and_south[1:]
assert [r for r in F['catalog']['routes'] if r['id'] in {v['id'] for v in _phosphate}]==_phosphate
for _rio in checked_routes(F['catalog'])+_phosphate+checked_grenada_routes(F['catalog']):
    _rio_id=_rio['id'];ALL_IDS.add(_rio_id);SELECTED.add(_rio_id);PUBLISHED.add(_rio_id);ROUTES[_rio_id]=_rio
    YEARS=sorted(set(YEARS)|{v for y in _rio['valid_years'] for v in (y-1,y,y+1)})
LIVE={'routes':[r for r in F['catalog']['routes'] if r['id'] not in SELECTED]}
OLD_IDS={r['id'] for r in LIVE['routes']}
assert OLD_IDS==PUBLISHED-SELECTED
for rid in SELECTED:
    assert [r for r in F['catalog']['routes'] if r['id']==rid]==[{**ROUTES[rid],'publication_review':'approved'}]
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
    print('START EDITOR117',name,flush=True)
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
        r=ROUTES[rid]
        annual=r.get('evidence_kind')=='annual_directional_records'
        summary='同期记录' if annual else '跨年多船记录'
        opposite='跨年多船记录' if annual else '同期记录'
        observations=p.locator('#dossierBody details.source-details').filter(has=p.locator('summary',has_text=summary))
        assert observations.count()==1
        assert p.locator('#dossierBody summary',has_text=opposite).count()==0
        rows=observations.locator('li').all_text_contents()
        evidence=r['annual_records'] if annual else r['observations']
        assert len(rows)==len(evidence),(name,rid,rows)
        for row,o in zip(rows,evidence):
            expected=str(o['year'])+'年 · '+(str(o['value'])+'条到港记录' if annual else o['vessel'])
            assert expected in row and o['source_id'] in row,(name,rid,row,expected)
            if annual:assert 'CO 33/13' in row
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
    # Inspect the actual SVG cue, not just its center; retain physical topmost
    # and rendered path checks. No forced clicks, layer hiding or DOM mutation.
    endpoint_evidence=[]
    def endpoint_scan(rid,i):
        return p.evaluate("""([rid,i])=>{
          const m=window.__eighteenthSpatialHost.map,e=document.querySelector('#map [data-long-route-endpoint="'+rid+'"][data-endpoint-index="'+i+'"]');
          if(!e||!e.getScreenCTM())return {zoom:m.getZoom(),missing:true,pointer:null};
          const b=e.getBoundingClientRect(),rect=m.getContainer().getBoundingClientRect(),cx=b.x+b.width/2,cy=b.y+b.height/2;
          const describe=t=>({tag:t.tagName,id:t.id||null,cls:t.getAttribute('class'),route:t.getAttribute('data-route-id'),endpoint:t.getAttribute('data-long-route-endpoint'),index:t.getAttribute('data-endpoint-index')});
          const inv=e.getScreenCTM().inverse();
          function inside(x,y){
            if(x<=rect.left+1||x>=rect.right-1||y<=rect.top+1||y>=rect.bottom-1||document.elementFromPoint(x,y)!==e)return false;
            const q=e.ownerSVGElement.createSVGPoint();q.x=x;q.y=y;
            const pt=q.matrixTransform(inv);
            return e.isPointInFill(pt)||e.isPointInStroke(pt);
          }
          const candidates=[];
          for(let y=Math.ceil(b.top);y<=Math.floor(b.bottom);y++)for(let x=Math.ceil(b.left);x<=Math.floor(b.right);x++){
            if(!inside(x,y))continue;
            let score=0;
            for(let dy=-1;dy<=1;dy++)for(let dx=-1;dx<=1;dx++)if(inside(x+dx,y+dy))score++;
            candidates.push({x,y,score,distance:(x-cx)**2+(y-cy)**2});
          }
          candidates.sort((a,b)=>b.score-a.score||a.distance-b.distance||a.y-b.y||a.x-b.x);
          const best=candidates[0],c=m.getCenter();
          return {zoom:m.getZoom(),center:[c.lat,c.lng],bbox:[b.x,b.y,b.width,b.height],centerTopmost:document.elementFromPoint(cx,cy)===e,
            centerStack:document.elementsFromPoint(cx,cy).slice(0,8).map(describe),available:candidates.length,
            pointer:best?{x:best.x,y:best.y}:null,neighborPixels:best?.score||0};
        }""",[rid,i])
    def stable_endpoints(targets):
        last=[]
        for _ in range(4):
            p.wait_for_function("()=>!window.__eighteenthSpatialHost.map._animatingZoom&&!window.__eighteenthSpatialHost.map._panAnim?._inProgress")
            first=[endpoint_scan(rid,i) for rid,i in targets]
            p.wait_for_timeout(120)
            last=[endpoint_scan(rid,i) for rid,i in targets]
            if all(a.get('pointer') and a['pointer']==b.get('pointer') and a['bbox']==b.get('bbox') and a['zoom']==b.get('zoom') for a,b in zip(first,last)):
                return last,True
        return last,False
    def normal_view(center,zoom):
        p.evaluate("""([center,zoom])=>{const m=window.__eighteenthSpatialHost.map;m.setView(center,zoom,{animate:false});}""",[center,zoom])
        p.wait_for_timeout(250)
    def endpoint_attempt(targets,stage):
        scans,ok=stable_endpoints(targets)
        row={'stage':stage,'targets':targets,'stable':ok,'scans':scans}
        endpoint_evidence.append(row)
        print('ENDPOINT PHYSICAL HIT AUDIT',name,json.dumps(row,ensure_ascii=False),flush=True)
        return scans,ok
    def hit_endpoint(rid,i,y):
        r=ROUTES[rid];pts=r['segments'][0];a,b=pts[:2] if i==0 else pts[-2:]
        map_ready();view(a,b)
        loc=p.locator(f'[data-long-route-endpoint="{rid}"][data-endpoint-index="{i}"]')
        loc.wait_for(state='visible')
        targets=[(rid,i)]
        scans,ok=endpoint_attempt(targets,'original-edge-fit')
        if not ok:
            # Use the ordinary map camera to separate the offshore cue from nearby
            # historical markers; the full rendered map and both routes stay on.
            initial=p.evaluate("()=>window.__eighteenthSpatialHost.map.getZoom()")
            maximum=p.evaluate("()=>window.__eighteenthSpatialHost.map.getMaxZoom()")
            for z in range(initial+1,maximum+1):
                normal_view(pts[0] if i==0 else pts[-1],z)
                scans,ok=endpoint_attempt(targets,'normal-zoom-'+str(z))
                if ok:break
        assert ok,(name,rid,i,'endpoint has no stable topmost rendered pixel',scans)
        q=scans[0]['pointer'];point(q);selected(rid,y)
        return {'endpoint':i,'pointer':q,'zoom':scans[0]['zoom']}
    def coexist_1691():
        # Both separately identified Barbados cues must be visible and clickable
        # in ONE common viewport, with no visibility or z-order changes.
        y=1691;jump(y);click('#showYearEventsOnly');map_ready()
        targets=[('LR39',1),('LR40',1)]
        r39=ROUTES['LR39'];r40=next(r for r in LIVE['routes'] if r['id']=='LR40')
        ends=[r39['coords'][1],r40['coords'][1]]
        center=[sum(v[k] for v in ends)/2 for k in (0,1)]
        view(*ends)
        start=p.evaluate("()=>window.__eighteenthSpatialHost.map.getZoom()")
        maximum=p.evaluate("()=>window.__eighteenthSpatialHost.map.getMaxZoom()")
        scans,ok=endpoint_attempt(targets,'coexist-original')
        if not ok:
            for z in range(start+1,maximum+1):
                normal_view(center,z);scans,ok=endpoint_attempt(targets,'coexist-zoom-'+str(z))
                if ok:break
        assert ok,(name,'1691 no shared viewport with both physically selectable cues',scans)
        frame=p.evaluate(FRAME)
        assert frame['year']==1691
        assert all(p.locator(f'#map [data-route-id="{rid}"]').count()==1 for rid,_ in targets)
        assert scans[0]['pointer']!=scans[1]['pointer']
        p.screenshot(path=str(OUT/f'{PREFIX}-{name}-1691-both-endpoints.png'))
        selections=[]
        for rid,i in targets:
            map_ready();normal_view([frame['lat'],frame['lng']],frame['zoom'])
            both,ok=endpoint_attempt(targets,'coexist-before-'+rid)
            assert ok and p.evaluate(FRAME)==frame,(name,rid,'shared camera changed',both)
            q=both[0 if rid=='LR39' else 1]['pointer']
            point(q)
            p.wait_for_function("([id,y])=>atlasStoryBridge.selectedEventId()===id&&atlasStoryBridge.currentYear()===y",arg=[rid,y])
            assert p.locator(f'#map [data-route-id="{rid}"]').count()==1
            assert p.locator(f'#map [data-long-route-endpoint="{rid}"]').count()==2
            if rid=='LR39':
                selected(rid,y);open_story(rid,y);click('.major-story-header [data-story-return]');selected(rid,y)
            else:
                assert named_markup(rid)==old_markup[rid]
                link=r40['story_links'][0]
                click(f'[data-long-route-id="{rid}"][data-long-route-story="{link["story_id"]}"][data-long-route-section="{link["section_id"]}"]')
                p.locator(f'.major-story-article[data-story-id="{link["story_id"]}"]').wait_for(state='visible')
                p.wait_for_function("s=>{const b=document.getElementById('dossierBody').getBoundingClientRect(),e=document.getElementById('story-section-'+s)?.getBoundingClientRect();return e&&e.top<=b.bottom&&e.bottom>b.top;}",arg=link['section_id'])
                assert parse_qs(urlparse(p.url).query).get('route')==[rid]
                click('.major-story-header [data-story-return]')
                p.wait_for_function("([id,y])=>atlasStoryBridge.selectedEventId()===id&&atlasStoryBridge.currentYear()===y",arg=[rid,y])
                assert named_markup(rid)==old_markup[rid]
            selections.append({'id':rid,'pointer':q,'year':y,'story_return':True})
        print('PASS 1691 SAME VIEW LR39 LR40 PHYSICAL ENDPOINTS AND STORY RETURNS',name,json.dumps(selections),flush=True)
        return {'frame':frame,'selections':selections}
    def coexist_1698():
        # The two Newfoundland cues share the exact same geographic anchor.
        # Their separate rendered offshore strokes must remain independently
        # selectable in one actual map view; never move the shared coordinates.
        y=1698;jump(y);click('#showYearEventsOnly');map_ready()
        a=ROUTES['LR37']['segments'][0];b=ROUTES['LR39']['segments'][0]
        assert a[-1]==b[0]
        targets=[('LR37',a[-2],a[-1]),('LR39',b[0],b[1])]
        view(a[-2],b[1])
        frame=p.evaluate(FRAME)
        assert frame['year']==y
        def both_pixels():
            for rid,u,v in targets:
                p.wait_for_function(PAIR,arg=[rid,ROUTES[rid]['segments'],u,v])
            points=None
            for _ in range(30):
                p.wait_for_function("()=>!window.__eighteenthSpatialHost.map._animatingZoom&&!window.__eighteenthSpatialHost.map._panAnim?._inProgress")
                first=[p.evaluate(PIXEL,[rid,u,v]) for rid,u,v in targets]
                p.wait_for_timeout(120)
                second=[p.evaluate(PIXEL,[rid,u,v]) for rid,u,v in targets]
                if all(first) and first==second and first[0]!=first[1]:points=second;break
            assert points,(name,'1698 separate real strokes not independently clickable',frame)
            assert all(p.locator(f'#map [data-route-id="{rid}"]').count()==1 for rid in ('LR37','LR39','LR08'))
            assert not p.locator('#map [data-route-id="LR40"]').count()
            return points
        both_pixels()
        p.screenshot(path=str(OUT/f'{PREFIX}-{name}-1698-both-strokes.png'))
        selections=[]
        for j,(rid,u,v) in enumerate(targets):
            map_ready();normal_view([frame['lat'],frame['lng']],frame['zoom'])
            q=both_pixels()[j]
            assert p.evaluate(FRAME)==frame
            point(q);selected(rid,y);open_story(rid,y);click('.major-story-header [data-story-return]');selected(rid,y)
            selections.append({'id':rid,'pointer':q,'year':y,'story_return':True})
        print('PASS 1698 SAME VIEW LR37 LR39 PHYSICAL STROKES AND STORY RETURNS; LR08 retained',name,json.dumps(selections),flush=True)
        return {'frame':frame,'selections':selections}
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
        def named_markup(rid):
            el=p.locator('#dossierBody details.source-details').filter(has=p.locator('summary',has_text='同期记录' if rid=='LR40' else '跨年多船记录'))
            assert el.count()==1
            return el.inner_html()
        old_markup={}
        for old in LIVE['routes']:
            rid=old['id'];load(old['valid_years'][0],'&route='+rid)
            p.wait_for_function("id=>atlasStoryBridge.selectedEventId()===id",arg=rid)
            old_markup[rid]=named_markup(rid)
        def old_snapshot():
            return sorted(p.locator('#map [data-route-id]').evaluate_all("els=>els.map(e=>e.dataset.routeId)"))
        old_frames={}
        for y in sorted({1774,1775,1832,1860,1898,*ROUTES[TARGET]['valid_years']}):
            jump(y);click('#showYearEventsOnly');old_frames[y]=old_snapshot()
        assert 'R02-1774-1775-AFRICA-NEW-CALABAR-ST-KITTS' in old_frames[1774]
        assert 'LR01' in old_frames[1832] and {'LR04-MADRAS','LR04-CALCUTTA'}<=set(old_frames[1860])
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
        for rid,y in [('LR05',1750),('LR06',1744),('LR07',1708),('LR08',1680),('LR09',1700),('LR02',1839),('LR40',1690),('LR38',1676),('LR37',1676)]:
            if rid in PUBLISHED and not (rid=='LR02' and y==1839):continue
            load(y,'&route='+rid)
            assert p.locator(f'#map [data-route-id="{rid}"]').count()==0
            assert p.evaluate('id=>atlasStoryBridge.selectedEventId()!==id',rid)
        load(1764)
        for y,expected in old_frames.items():
            jump(y);click('#showYearEventsOnly');actual=old_snapshot()
            added=sorted(rid for rid,r in ROUTES.items() if lr02_visible(r,y))
            assert sorted(actual)==sorted(expected+added+(['LR02'] if 'LR02' in OLD_IDS and 1831<=y<=1836 else [])),(name,y,expected,added,actual)
        for old in LIVE['routes']:
            y=old['valid_years'][0];rid=old['id'];link=old['story_links'][0]
            load(y,'&route='+rid)
            p.wait_for_function("id=>atlasStoryBridge.selectedEventId()===id",arg=rid)
            assert named_markup(rid)==old_markup[rid],('old named dossier changed',rid)
            click(f'[data-long-route-id="{rid}"][data-long-route-story="{link["story_id"]}"][data-long-route-section="{link["section_id"]}"]')
            p.locator(f'.major-story-article[data-story-id="{link["story_id"]}"]').wait_for(state='visible')
            click('.major-story-header [data-story-return]')
            p.wait_for_function("id=>atlasStoryBridge.selectedEventId()===id",arg=rid)
        print('PASS EDITOR117 PRODUCTION ISOLATION AND OLD ROUTES',name,len(old_catalog),flush=True)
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
                joint={'LR37':[1680,1698],'LR39':[1684,1691,1697,1698],'LR40':[1690,1691],'LR08':[1675,1680,1697,1698,1708,1714]}
                for rid,ys in joint.items():
                    assert p.locator(f'#map [data-route-id="{rid}"]').count()==int(y in ys),(name,y,mode,rid)
                    assert p.locator(f'#map [data-route-visual-id="{rid}"]').count()==int(y in ys)
                    assert actual.count(rid)==2*int(y in ys)
        print('PASS EDITOR117 YEAR MODES',name,len(YEARS)*3,flush=True)
        for rid,r in ROUTES.items():
            if rid!=TARGET:continue
            current=rid;d=DELTAS[rid];y=r['story_links'][0]['year'];pts=r['segments'][0];jump(y)
            # Every edge must retain the source geometry, clipped midpoint and identical hit stroke.
            for a,b in zip(pts,pts[1:]):
                view(a,b);p.wait_for_function(PAIR,arg=[rid,r['segments'],a,b])
            print('PASS EDITOR117 EDGES',name,rid,len(pts)-1,flush=True)
            clicks=[]
            for observed in r['valid_years']:
                jump(observed);hit_edge(rid,(len(pts)-2)//2,observed);open_story(rid,observed);click('.major-story-header [data-story-return]');selected(rid,observed)
            jump(y)
            for i in sorted({0,(len(pts)-2)//2,len(pts)-2}):
                clicks.append(hit_edge(rid,i,y));open_story(rid,y);click('.major-story-header [data-story-return]');selected(rid,y)
            endpoint_clicks=[]
            for i in (0,1):
                endpoint_clicks.append(hit_endpoint(rid,i,y));open_story(rid,y);click('.major-story-header [data-story-return]');selected(rid,y)
            coexist=coexist_1691() if rid=='LR39' else None
            joint_1698=coexist_1698() if rid=='LR37' else None
            jump(y)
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
            for bad in sorted({r['valid_years'][0]-1,r['valid_years'][-1]+1,*([1690,1692] if rid=='LR39' else [1640,1675,1676,1677])}):
                load(bad,'&route='+rid+'&story='+d['story_id']+'&section='+d['section_id']);assert not p.locator('.major-story-article').count()
                assert p.locator(f'#map [data-route-id="{rid}"]').count()==0
            load(y,'&route='+rid+'&story='+d['story_id']+'&section=invalid');assert not p.locator('.major-story-article').count()
            load(y);hit_edge(rid,(len(pts)-2)//2,y);p.screenshot(path=str(OUT/f'{PREFIX}-{name}-{rid}-archive.png'))
            open_story(rid,y);p.screenshot(path=str(OUT/f'{PREFIX}-{name}-{rid}-section.png'))
            assert fulfilled=={'catalog',*F['articles']},fulfilled
            RESULTS.append({'device':name,'id':rid,'status':'PASS','fixture_only':False,'physical_edges':len(pts)-1,'actual_clicks':clicks,'endpoint_clicks':2,'endpoint_pointers':endpoint_clicks,'coexist_1691':coexist,'coexist_1698':joint_1698,'year_modes':len(YEARS)*3,'refresh_return':True,'ordinary_story_jump':True})
            print('PASS EDITOR117 PRODUCTION',name,rid,flush=True)
    except Exception:
        print('FAILED EDITOR117',name,current,flush=True)
        traceback.print_exc()
        try:p.screenshot(path=str(OUT/f'{PREFIX}-{name}-failure.png'),timeout=5000)
        except Exception as diagnostic:print('SCREENSHOT DIAGNOSTIC FAILED (original exception preserved)',repr(diagnostic),flush=True)
        raise
    finally:
        try:ctx.close()
        except Exception as diagnostic:print('CONTEXT CLOSE DIAGNOSTIC',repr(diagnostic),flush=True)
        (OUT/f'{PREFIX}-endpoint-audit-{name}.json').write_text(json.dumps(endpoint_evidence,ensure_ascii=False,indent=2),encoding='utf-8')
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
