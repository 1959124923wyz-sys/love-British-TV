#!/usr/bin/env python3
"""Latest published main versus this candidate; real SVG pixels, mouse and simulated touch."""
import json, sys
from pathlib import Path
from playwright.sync_api import sync_playwright
from public_route_reader_expectations import public_facts, assert_public_route_copy
from route_continuity_expectations import FIXTURE, expected_display_geometry
from audit_historical_routes_batch03_water import coasts
MODE=sys.argv[1]; assert MODE in ('baseline','candidate')
PORT=8766 if MODE=='baseline' else 8765
OUT=Path('browser-smoke-results');OUT.mkdir(exist_ok=True)
def read(p):return json.loads(Path(p).read_text(encoding='utf-8'))
DOC=read('docs/research/ROUTE_CONTINUITY_GEOMETRY_20261207.json')
ROUTES=[r for i in range(2,19) for r in read(f'data/historical-routes-batch{i:02d}.json')['routes']]
for path,rid in [('data/atlas-1600-1609.json','R15-1608-HECTOR-QALANSIYAH-SURAT'),('data/stories/serial/chronology-1860-1869.json','R24-1860-TRURO-MADRAS-DURBAN'),('data/stories/serial/chronology-1970-1979.json','R29-1973-NORDVAER-PEROS-BANHOS-PORT-LOUIS')]:
    ROUTES.append(next(r for r in read(path)['routes'] if r['id']==rid))
assert len(ROUTES)==28 and len({r['id'] for r in ROUTES})==28
OLD=[read('data/atlas-1497-1500.json')['routes'][0],next(r for r in read('data/atlas-1600-1609.json')['routes'] if r['id']=='E6-R1602-LANCASTER-ACEH-BANTAM')]
DR=next(r for r in read('data/drake-circumnavigation-1577-1580.json')['routes'] if r['crosses_antimeridian'])
MASKS=coasts() if MODE=='candidate' else {}
def nested(g):return [g] if isinstance(g[0][0],(int,float)) else g
def centers(g):
    edges=[(a,b) for s in nested(g) for a,b in zip(s,s[1:])]
    return sorted(edges,key=lambda ab:(ab[0][0]-ab[1][0])**2+(ab[0][1]-ab[1][1])**2,reverse=True)
def drake_expected(route):
    import math
    coords=[]
    for lat,lon in route['coords']:
        if coords:
            while lon-coords[-1][1]>180:lon-=360
            while lon-coords[-1][1]<-180:lon+=360
        coords.append([lat,lon])
    line=[coords[0]]
    for a,b in zip(coords,coords[1:]):
        count=max(1,math.ceil(max(abs(b[0]-a[0]),abs(b[1]-a[1]))/8))
        line.extend([[a[0]+(b[0]-a[0])*j/count,a[1]+(b[1]-a[1])*j/count] for j in range(1,count+1)])
    return [[[lat,lon+off] for lat,lon in line] for off in [-360,0,360]]
# Actual rendered layer and actual screen pixel; no dispatchEvent or manufactured DOM IDs.
LOOKUP="""()=>{const equal=(a,b)=>Array.isArray(b)&&b.length===2&&b.every(Number.isFinite)?Math.abs(a?.lat-b[0])<1e-7&&Math.abs(a?.lng-b[1])<1e-7:Array.isArray(a)&&Array.isArray(b)&&a.length===b.length&&a.every((x,i)=>equal(x,b[i]));
window.__qaRoute=(id,g,kind='atlas-voyage-hit')=>{const found=[];window.__eighteenthSpatialHost.map.eachLayer(l=>{if(l.options?.className!==kind||!l.getElement?.()?.isConnected||!equal(l.getLatLngs(),g))return;const actual=l.getElement().getAttribute('data-route-id');if(actual&&actual!==id)return;found.push(l);});return found.length===1?found[0]:null;};}"""
PIXEL="""([id,g])=>{const l=window.__qaRoute(id,g),e=l?.getElement();if(!e)return null;const box=document.getElementById('map').getBoundingClientRect(),m=e.getScreenCTM(),len=e.getTotalLength();if(!m||!len)return null;for(const f of [.5,.45,.55,.4,.6,.35,.65,.3,.7,.25,.75,.2,.8,.1,.9,.05,.95]){const pt=e.getPointAtLength(len*f).matrixTransform(m),x=Math.round(pt.x),y=Math.round(pt.y);if(x>box.left+15&&x<box.right-15&&y>box.top+15&&y<box.bottom-15&&document.elementFromPoint(x,y)===e)return {x,y};}return null;}"""
snap={}
def run(browser,mobile):
    device='touch390x844' if mobile else 'desktop1780x1020'
    ctx=browser.new_context(viewport={'width':390,'height':844} if mobile else {'width':1780,'height':1020},is_mobile=mobile,has_touch=mobile,device_scale_factor=2 if mobile else 1)
    p=ctx.new_page();p.set_default_timeout(20000)
    def click(sel):
        e=p.locator(sel).first
        e.tap() if mobile else e.click()
    def ensure_map():
        if p.locator('#resetDossier').is_visible():click('#resetDossier')
        if mobile and p.locator('#mobileEventsToggle').get_attribute('aria-expanded')=='true':click('#mobileEventsToggle')
        p.wait_for_function("!document.querySelector('.map-stage').inert&&document.querySelector('#map').getBoundingClientRect().height>160")
        p.wait_for_timeout(300)
    def ready(y):
        p.wait_for_function("(y)=>document.getElementById('workspace')?.dataset.atlasReady==='true'&&window.atlasStoryBridge?.currentYear()===y",arg=y,timeout=240000)
    def jump(y):
        ensure_map()
        if p.evaluate("atlasStoryBridge.currentYear()")!=y:
            f=p.locator('#jumpYear');f.fill(str(y));f.press('Enter');ready(y)
    def view(a,b,z):
        ensure_map()
        p.evaluate("""([a,b,z])=>{const map=window.__eighteenthSpatialHost.map;map.invalidateSize({pan:false});const x=map.project(a,z),y=map.project(b,z);map.setView(map.unproject([(x.x+y.x)/2,(x.y+y.y)/2],z),z,{animate:false});}""",[a,b,z])
        p.wait_for_function("z=>atlasReadViewport().zoom===z",arg=z)
        p.wait_for_timeout(400)
    def assert_svg(rid,g,water):
        state=p.evaluate("""([id,g])=>{const h=window.__qaRoute(id,g),v=window.__qaRoute(id,g,'atlas-voyage-schematic');if(!h||!v)return null;const map=window.__eighteenthSpatialHost.map,a=h.getElement(),b=v.getElement();return {id:a.getAttribute('data-route-id'),d:a.getAttribute('d'),same:a.getAttribute('d')===b.getAttribute('d'),dash:b.getAttribute('stroke-dasharray'),pointer:getComputedStyle(a).pointerEvents,parts:(v._parts||[]).filter(p=>p.length>=2).map(s=>s.map(q=>{const a=map.layerPointToLatLng(q);return [a.lat,a.lng]})),zoom:map.getZoom(),smooth:v.options.smoothFactor};}""",[rid,g])
        assert state and state['same'] and state['dash'] and state['pointer']!='none' and state['parts'],(rid,state)
        if MODE=='candidate':
            assert state['id']==rid,(rid,state)
            if water:
                assert state['smooth']==0,(rid,state)
                pixel=40075016.68557849/(256*2**state['zoom'])
                for name,mask in MASKS.items():
                    deep=mask.overlap_m(state['parts'],margin_m=1.5*pixel)
                    assert deep<1,(rid,name,deep,state['zoom'])
        return state
    def open_at(r,g,edges,zoom,tag,water=False):
        rid=r['id']
        for a,b in edges:
            view(a,b,zoom)
            q=p.evaluate(PIXEL,[rid,g])
            if q:break
        assert q,(rid,tag,device,'no actual unobstructed hit pixel')
        state=assert_svg(rid,g,water)
        if tag.startswith('join'):
            # Independently check the actual post-clipping path passes through
            # the midpoint of the new edge, not just a nearby old line.
            distance=p.evaluate("""([id,g,a,b])=>{const map=window.__eighteenthSpatialHost.map,l=window.__qaRoute(id,g,'atlas-voyage-schematic'),z=map.getZoom(),x=map.project(a,z),y=map.project(b,z),origin=map.getPixelOrigin(),q=L.point((x.x+y.x)/2-origin.x,(x.y+y.y)/2-origin.y);let best=Infinity;for(const s of l._parts||[])for(let i=1;i<s.length;i++)best=Math.min(best,L.LineUtil.pointToSegmentDistance(q,s[i-1],s[i]));return best;}""",[rid,g,a,b])
            assert distance<=2,(rid,tag,'new edge missing after clipping',distance)
        if mobile:p.touchscreen.tap(q['x'],q['y'])
        else:p.mouse.click(q['x'],q['y'])
        p.wait_for_function("id=>atlasStoryBridge.selectedEventId()===id",arg=rid)
        p.locator('#dossierBody h2').wait_for(state='visible')
        body=p.locator('#dossierBody').inner_text()
        if MODE=='candidate':
            assert body.strip(),rid
            assert_public_route_copy(body)
        assert p.locator('#dossierBody .source-details').count()==1,(rid,body)
        click('#dossierBody .source-details summary')
        assert p.locator('#dossierBody .source-details .source-link').count()>0,rid
        print('REAL_POINTER',MODE,device,rid,tag,'zoom',state['zoom'],'parts',len(nested(g)),flush=True)
        if rid in FIXTURE or rid==DR['id'] or tag=='restored':
            p.screenshot(path=str(OUT/f'route92-{MODE}-{device}-{rid}-{tag}.png'))
        ensure_map()
    def snapshot(y):
        rows=p.locator('#eventList [data-eid]').evaluate_all("es=>es.map(e=>[e.dataset.eid,e.textContent.trim()])")
        ids=p.evaluate("window.atlasStoryBridge.activeEventWindow()?.routeIds||[]")
        audit=p.evaluate("window.atlasDensityAudit?.()||null")
        assert audit and audit['eligibleKeys']==audit['groupedKeys'],audit
        snap[device+'-'+str(y)]={'rows':rows,'routes':ids,'eventKeys':audit['eligibleKeys']}
    try:
        p.goto(f'http://127.0.0.1:{PORT}/?year=1603',wait_until='domcontentloaded',timeout=90000);ready(1603)
        assert p.evaluate("matchMedia('(pointer:coarse)').matches")==mobile
        p.evaluate(LOOKUP)
        # Put the reported regression first; all other new and selected old IDs follow.
        order=sorted(ROUTES,key=lambda r:(r['id']!='B06-1603-LANCASTER-BANTAM-DOWNS',r['year'],r['id']))
        for r in order+OLD:
            rid=r['id'];y=r['year'];jump(y)
            g=expected_display_geometry(r,MODE)
            p.wait_for_function("([id,g])=>!!window.__qaRoute(id,g)",arg=[rid,g])
            # Compare snapshots from the same baseline geographic view, not
            # the differing viewport left by the previous joined route.
            a0,b0=centers(r.get('segments') or r['coords'])[0]
            view(a0,b0,3)
            snapshot(y)
            # Actual world/region-scale click for every reviewed route in both viewports.
            open_at(r,g,centers(g),3,'overview',rid in FIXTURE)
            if rid in FIXTURE and MODE=='candidate':
                # Every newly connected edge: inspect at regional zoom; ensure the
                # centerline exists and can select the SAME dossier, not an event.
                old_edges={(tuple(a),tuple(b)) for seg in FIXTURE[rid]['before'] for a,b in zip(seg,seg[1:])}
                added=[(a,b) for seg in FIXTURE[rid]['after'] for a,b in zip(seg,seg[1:]) if (tuple(a),tuple(b)) not in old_edges]
                assert added,rid
                for i,(a,b) in enumerate(added):open_at(r,g,[(a,b)],6,f'join{i}',True)
            if rid in ('B06-1603-LANCASTER-BANTAM-DOWNS',OLD[0]['id']):
                click('label[for="mapLayerEvents"]')
                p.wait_for_function("!document.getElementById('toggleRoutes').checked&&document.querySelectorAll('#map .atlas-voyage-hit').length===0")
                click('label[for="mapLayerEvents"]')
                p.wait_for_function("([id,g])=>document.getElementById('toggleRoutes').checked&&!!window.__qaRoute(id,g)",arg=[rid,g])
                open_at(r,g,centers(g),3,'restored',rid in FIXTURE)
        # Existing Drake antimeridian route must still be selectable either side.
        jump(DR['year']);g=drake_expected(DR)
        p.wait_for_function("([id,g])=>!!window.__qaRoute(id,g)",arg=[DR['id'],g])
        for lon in [-179,179]:
            near=[(a,b) for a,b in centers(g) if min(a[1],b[1])<=lon<=max(a[1],b[1])]
            assert near,lon
            open_at(DR,g,near,4,'seam'+str(lon))
        view(DR['coords'][0],DR['coords'][0],3)
        snapshot(DR['year'])
        print('PASS',MODE,device,'28 routes, old controls and both seam sides',flush=True)
    except Exception:
        p.screenshot(path=str(OUT/f'route92-{MODE}-{device}-failure.png'));raise
    finally:ctx.close()
with sync_playwright() as pw:
    browser=pw.chromium.launch(headless=True,args=['--no-sandbox','--disable-dev-shm-usage'])
    try:run(browser,False);run(browser,True)
    finally:browser.close()
file=OUT/f'route92-{MODE}-calendar.json';file.write_text(json.dumps(snap,ensure_ascii=False,indent=2),encoding='utf-8')
if MODE=='candidate':
    assert snap==json.loads((OUT/'route92-baseline-calendar.json').read_text(encoding='utf-8')),'Current main calendar, route IDs/order or event eligibility changed'
    print('PASS exact latest-main calendar and original route/event IDs/order',flush=True)
