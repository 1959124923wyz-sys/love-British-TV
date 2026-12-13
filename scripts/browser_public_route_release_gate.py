#!/usr/bin/env python3
"""Actual public-map catalog, visible SVG and hit stroke, all current routes.

Coordinates may prepare the viewport; selection uses real mouse/touch input.
The only test-side geometry mutations are isolated negative controls, restored
before normal navigation. Production geometry, source records and IDs are never
manufactured or modified to make a normal test pass.
"""
import json, math, os
from collections import defaultdict
from pathlib import Path
from playwright.sync_api import sync_playwright
from public_route_release_gate import segments, known_wrap
from public_reader_dom import SCAN, classify
from public_route_reader_expectations import all_case_expectations, assert_public_route_copy
FACTS=all_case_expectations()

OUT=Path('browser-smoke-results')
DOC=json.loads((OUT/'public-route-inventory-input.json').read_text(encoding='utf-8'))
REVIEWED=json.loads(Path('docs/research/ROUTE_CONTINUITY_GEOMETRY_20261207.json').read_text(encoding='utf-8'))['fixture']
REPORT=json.loads((OUT/'public-route-release-report.json').read_text(encoding='utf-8'))
BY_KEY=defaultdict(list)
for row in DOC['after']:BY_KEY[row['key']].append(row)
LEGACY={(r['path'],r['id']):r for r in DOC['before']}
AUDIT={(r['path'],r['id']):r for r in REPORT}
BASE_URL=os.environ.get('ATLAS_URL','http://127.0.0.1:8765/')
results=[]
copy_results=[]
evidence_results=[]
OVERLAP_GROUPS=(
    ('ch9-Essex-1574-Tyrone-Lifford','uls1574-essex-tyrone-lifford-scorch-direction'),
    ('ch9-Essex-1575-Carrick-Rathlin','uls1575-drake-carrickfergus-rathlin-assault'),
)
OVERLAP_IDS={rid for group in OVERLAP_GROUPS for rid in group}
def overlap_group(rid):
    return next(group for group in OVERLAP_GROUPS if rid in group)

# Check actual Leaflet layer objects and their actual clipped SVG d. The
# expectation comes from the separately enumerated on-disk route inventory.
PAIR_JS="""([id,g])=>{
  const m=window.__eighteenthSpatialHost.map;
  const find=attr=>{const a=[];m.eachLayer(l=>{if(l.getElement?.()?.isConnected&&l.getElement().getAttribute(attr)===id)a.push(l)});return a;};
  const hits=find('data-route-id'),visuals=find('data-route-visual-id');
  if(hits.length!==1||visuals.length!==1)return {ok:false,reason:'missing or duplicate visible/hit layer',hits:hits.length,visuals:visuals.length};
  const h=hits[0],v=visuals[0],he=h.getElement(),ve=v.getElement();
  const equal=(a,b)=>Array.isArray(b)&&b.length===2&&b.every(Number.isFinite)?
    Number.isFinite(a?.lat)&&Math.abs(a.lat-b[0])<1e-7&&Math.abs(a.lng-b[1])<1e-7:
    Array.isArray(a)&&Array.isArray(b)&&a.length===b.length&&a.every((x,i)=>equal(x,b[i]));
  if(!equal(h.getLatLngs(),g)||!equal(v.getLatLngs(),g))return {ok:false,reason:'visible/hit geographic geometry mismatch'};
  if(he.getAttribute('d')!==ve.getAttribute('d'))return {ok:false,reason:'visible/hit clipped SVG geometry mismatch'};
  if(!ve.getAttribute('stroke-dasharray')||getComputedStyle(he).pointerEvents==='none'||v.options.smoothFactor!==h.options.smoothFactor)
    return {ok:false,reason:'style or hit interaction contract changed'};
  return {ok:true,length:ve.getTotalLength(),zoom:m.getZoom(),smooth:v.options.smoothFactor,
    parts:(v._parts||[]).filter(p=>p.length>=2).map(s=>s.map(q=>{const a=m.layerPointToLatLng(q);return [a.lat,a.lng]}))};
}"""
MIDPOINT_JS="""([id,a,b])=>{
  const m=window.__eighteenthSpatialHost.map,z=m.getZoom(),x=m.project(a,z),y=m.project(b,z),origin=m.getPixelOrigin();
  const q=L.point((x.x+y.x)/2-origin.x,(x.y+y.y)/2-origin.y);let best=Infinity;
  m.eachLayer(l=>{if(l.getElement?.()?.getAttribute('data-route-visual-id')!==id)return;
    for(const s of l._parts||[])for(let i=1;i<s.length;i++)best=Math.min(best,L.LineUtil.pointToSegmentDistance(q,s[i-1],s[i]));});
  return Number.isFinite(best)?best:null;
}"""
PIXEL_JS="""id=>{
  const paths=[...document.querySelectorAll('#map .atlas-voyage-hit')],hit=paths.find(e=>e.getAttribute('data-route-id')===id);
  if(!hit)return null;
  const rect=document.getElementById('map').getBoundingClientRect(),m=hit.getScreenCTM(),len=hit.getTotalLength();
  if(!m||!len)return null;
  const geometries=new Map();window.__eighteenthSpatialHost.map.eachLayer(l=>{const e=l.getElement?.();if(e?.isConnected&&e.dataset.routeId)geometries.set(e,l.getLatLngs());});
  const keys=g=>{const parts=Array.isArray(g?.[0])?g:[g],out=new Set();
    for(const s of parts)for(let i=1;i<(s?.length||0);i++)out.add([JSON.stringify([s[i-1].lat,s[i-1].lng]),JSON.stringify([s[i].lat,s[i].lng])].sort().join('|'));return out;};
  const edges=new Map(paths.map(e=>[e,keys(geometries.get(e))]));
  const pairs=[['ch9-Essex-1574-Tyrone-Lifford','uls1574-essex-tyrone-lifford-scorch-direction'],['ch9-Essex-1575-Carrick-Rathlin','uls1575-drake-carrickfergus-rathlin-assault']];
  const compatible=(a,b)=>pairs.some(p=>p.includes(a.dataset.routeId)&&p.includes(b.dataset.routeId))||[...edges.get(a)].some(k=>edges.get(b).has(k));
  for(const f of [.5,.45,.55,.4,.6,.35,.65,.3,.7,.25,.75,.2,.8,.15,.85,.1,.9,.05,.95]){
    const pt=hit.getPointAtLength(len*f).matrixTransform(m),x=Math.round(pt.x),y=Math.round(pt.y);
    if(x<=rect.left+10||x>=rect.right-10||y<=rect.top+10||y>=rect.bottom-10)continue;
    const top=document.elementFromPoint(x,y);if(!paths.includes(top))continue;
    const choices=[top,...paths.filter(e=>e!==top&&compatible(top,e)&&e.getScreenCTM()&&(()=>{const q=e.ownerSVGElement.createSVGPoint();q.x=x;q.y=y;return e.isPointInStroke(q.matrixTransform(e.getScreenCTM().inverse()));})())].map(e=>e.dataset.routeId);
    if(!choices.includes(id))continue;
    if(choices.length>1)return {x,y,shared:true,top:top.dataset.routeId,choices};
    if(top===hit)return {x,y};
  }return null;
}"""

# A real topmost SVG stroke must cover the same pixel as BOTH original
# strokes. No arbitrary dossier button or invisible target qualifies.
SHARED_PIXEL_JS="""ids=>{
  const paths=ids.map(id=>[...document.querySelectorAll('#map .atlas-voyage-hit')].find(e=>e.getAttribute('data-route-id')===id));
  if(paths.some(e=>!e||!e.getScreenCTM()))return null;
  const hit=paths[0],len=hit.getTotalLength(),m=hit.getScreenCTM(),rect=document.getElementById('map').getBoundingClientRect();
  if(!len)return null;
  for(const f of [.5,.45,.55,.4,.6,.35,.65,.3,.7,.25,.75,.2,.8,.15,.85,.1,.9,.05,.95]){
    const pt=hit.getPointAtLength(len*f).matrixTransform(m),x=Math.round(pt.x),y=Math.round(pt.y);
    if(x<=rect.left+10||x>=rect.right-10||y<=rect.top+10||y>=rect.bottom-10)continue;
    const top=document.elementFromPoint(x,y);
    if(paths.includes(top)&&paths.every(e=>{
      const q=e.ownerSVGElement.createSVGPoint();q.x=x;q.y=y;
      return e.isPointInStroke(q.matrixTransform(e.getScreenCTM().inverse()));
    }))
      return {x,y,shared:true,top:top.getAttribute('data-route-id')};
  }
  return null;
}"""

def parts_for(row):
    parts=segments(row['geometry'])
    # Keep all three world copies for the actual browser pair check; for normal
    # representative views use the physical middle copy. The seam sides get
    # their own actual viewport checks separately.
    return [parts[1]] if known_wrap(row,parts) else parts

def best_edges(parts):
    return sorted([(a,b) for s in parts for a,b in zip(s,s[1:]) if a!=b],
                  key=lambda ab:math.hypot(ab[0][0]-ab[1][0],ab[0][1]-ab[1][1]),reverse=True)

def run(browser,mobile):
    device='touch390x844' if mobile else 'desktop1780x1020'
    ctx=browser.new_context(viewport={'width':390,'height':844} if mobile else {'width':1780,'height':1020},
                            is_mobile=mobile,has_touch=mobile,device_scale_factor=2 if mobile else 1)
    p=ctx.new_page();p.set_default_timeout(20000)
    current='boot'
    copy_bad=[]
    def scan_copy(rid,view):
        # Reuse the actual current page, not a second route-catalog traversal.
        rows=p.evaluate(SCAN)
        expected_surface={'hover':('map-bubble',),'archive':('dossier',),'expanded':('dossier',),'legend':('legend',)}[view]
        found=[x for x in rows if x['surface'] in expected_surface]
        failures=[]
        for x in found:
            surface='route-hover' if view=='hover' else 'route-dossier' if view in ('archive','expanded') else 'legend'
            if classify(x['value'],surface):failures.append(x)
        if failures:copy_bad.extend({'route':rid,'view':view,**x} for x in failures)
        copy_results.append({'device':device,'route':rid,'view':view,'rows':len(found),'violations':failures})
        return len(found)
    def click(selector):
        loc=p.locator(selector).first
        loc.tap() if mobile else loc.click()
    def ensure_map():
        if p.locator('#resetDossier').is_visible():click('#resetDossier')
        if mobile and p.locator('#mobileEventsToggle').get_attribute('aria-expanded')=='true':click('#mobileEventsToggle')
        p.wait_for_function("!document.querySelector('.map-stage').inert&&document.querySelector('#map').getBoundingClientRect().height>160")
    def ensure_sidebar():
        if p.locator('#resetDossier').is_visible():click('#resetDossier')
        if mobile and p.locator('#mobileEventsToggle').get_attribute('aria-expanded')=='false':click('#mobileEventsToggle')
        p.wait_for_function("!document.getElementById('sidebar').inert&&!document.getElementById('workspace').classList.contains('sidebar-collapsed')")
    def ready(y):
        p.wait_for_function("(y)=>document.getElementById('workspace')?.dataset.atlasReady==='true'&&window.atlasStoryBridge?.currentYear()===y",arg=y,timeout=240000)
    def jump(y,mode):
        ensure_map()
        if p.evaluate('atlasStoryBridge.currentYear()')!=y:
            f=p.locator('#jumpYear');f.fill(str(y));f.press('Enter');ready(y)
        if y>=1600 and p.evaluate("atlasStoryBridge.activeEventWindow()?.mode")!=mode:
            ensure_sidebar()
            click({'rolling4':'#showRollingFourYears','year':'#showYearEventsOnly','decade':'#showDecadeEventsToYear'}[mode])
            p.wait_for_function("mode=>atlasStoryBridge.activeEventWindow()?.mode===mode",arg=mode)
            ensure_map()
    def view(a,b,z):
        ensure_map()
        p.evaluate("""([a,b,z])=>{const m=window.__eighteenthSpatialHost.map;m.invalidateSize({pan:false});
          z=Math.min(z,m.getMaxZoom());const x=m.project(a,z),y=m.project(b,z);
          m.setView(m.unproject([(x.x+y.x)/2,(x.y+y.y)/2],z),z,{animate:false});}""",[a,b,z])
        p.wait_for_timeout(180)
    def assert_pair(rid,g,edge=None):
        state=p.evaluate(PAIR_JS,[rid,g])
        assert state.get('ok'),(device,rid,state.get('reason'),state)
        assert state['length']>0 and state['parts'],(device,rid,'empty clipped route',state)
        if edge:
            delta=p.evaluate(MIDPOINT_JS,[rid,*edge])
            assert delta is not None and delta<=2,(device,rid,'clipped edge midpoint missing',edge,delta)
        return state
    def zoom_for(a,b):
        span=max(abs(b[0]-a[0]),abs(b[1]-a[1]),1e-7)
        return max(3,min(15,math.ceil(math.log2(360*65/(256*span)))))
    def negative_pointer(rid,g):
        # One actual visible/hit layer pair, deliberate mismatch, same
        # assertion as the release gate, then full restoration.
        old=p.evaluate("""id=>{let hit;window.__eighteenthSpatialHost.map.eachLayer(l=>{if(l.getElement?.()?.getAttribute('data-route-id')===id)hit=l});
           const a=hit.getLatLngs();const convert=v=>Array.isArray(v)?v.map(convert):[v.lat,v.lng];
           const original=convert(a);hit.setLatLngs([[48,2],[48,3]]);return original;}""",rid)
        try:
            try:assert_pair(rid,g)
            except AssertionError as e:
                assert 'geographic geometry mismatch' in str(e),str(e)
                print('NEGATIVE_BLOCKED actual hit geographic mismatch',device,rid,flush=True)
            else:raise AssertionError('Detached click coordinates passed')
        finally:
            p.evaluate("""([id,g])=>{window.__eighteenthSpatialHost.map.eachLayer(l=>{if(l.getElement?.()?.getAttribute('data-route-id')===id)l.setLatLngs(g)})}""",[rid,old])
        assert_pair(rid,g)
        old_d=p.evaluate("""id=>{const e=[...document.querySelectorAll('#map .atlas-voyage-hit')].find(e=>e.getAttribute('data-route-id')===id);const d=e.getAttribute('d');e.setAttribute('d','M1 1L2 2');return d;}""",rid)
        try:
            try:assert_pair(rid,g)
            except AssertionError as e:
                assert 'clipped SVG geometry mismatch' in str(e),str(e)
                print('NEGATIVE_BLOCKED actual clipped SVG mismatch',device,rid,flush=True)
            else:raise AssertionError('Detached click SVG passed')
        finally:
            p.evaluate("""([id,d])=>{const e=[...document.querySelectorAll('#map .atlas-voyage-hit')].find(e=>e.getAttribute('data-route-id')===id);e.setAttribute('d',d);}""",[rid,old_d])
        assert_pair(rid,g)
    def select_pixel(rid,q,row):
        if not mobile:
            p.mouse.move(q['x'],q['y']);p.wait_for_timeout(230)
            assert scan_copy(rid,'hover')>0,(rid,'reader hover missing')
        if mobile:p.touchscreen.tap(q['x'],q['y'])
        else:p.mouse.click(q['x'],q['y'])
        if q.get('shared'):
            # The actual map click must open the existing archive collection.
            # Both options must be reachable by actual mouse/touch selection.
            choices=p.locator('#dossierBody button.cluster-entry[data-route-choice]')
            choices.first.wait_for(state='visible')
            expected=q.get('choices') or list(overlap_group(rid))
            assert sorted(choices.evaluate_all("els=>els.map(e=>e.dataset.routeChoice)"))==sorted(expected),(device,rid,'shared menu does not expose every intersected archival route',expected)
            assert all(choices.nth(i).is_visible() for i in range(len(expected)))
            click(f'#dossierBody button[data-route-choice="{rid}"]')
        p.wait_for_function("id=>atlasStoryBridge.selectedEventId()===id",arg=rid)
        p.locator('#dossierBody h2').wait_for(state='visible')
        p.wait_for_timeout(80)
        assert scan_copy(rid,'archive')>0,(rid,'reader archive empty')
        for summary in p.locator('#dossierBody details:not([open]) > summary').all():
            if summary.is_visible():summary.click();scan_copy(rid,'expanded')
        body=p.locator('#dossierBody').inner_text()
        expected=FACTS.get(rid,{'facts':set(),'urls':set()})
        assert_public_route_copy(body)
        for fact in sorted(expected['facts']):assert fact in body,(rid,'historical reader fact lost',fact)
        actual_urls=p.locator('#dossierBody .source-list a.source-link').evaluate_all("els=>els.map(e=>e.getAttribute('href'))")
        for url in sorted(expected['urls']):assert url in actual_urls,(rid,'historical source link lost',url)
        unresolved=[]
        for source_id,urls in row['source_urls_by_id']:
            if not urls:unresolved.append(source_id);continue
            assert any(url in actual_urls for url in urls),(rid,'registered source missing from archive',source_id,urls)
        evidence_results.append({'device':device,'route':rid,'historical_anchors':len(expected['facts']),'registered_sources':len(row['source_urls_by_id']),'visible_links':len(actual_urls),'unresolved_source_ids':unresolved})
        ensure_map()
    try:
        p.goto(BASE_URL+'?year=1603',wait_until='domcontentloaded',timeout=90000);ready(1603)
        assert p.evaluate("matchMedia('(pointer:coarse)').matches")==mobile
        # Retain the political legend and existing settings layout, but no route disclaimer.
        ensure_sidebar()
        legend=p.locator('#atlasPersistentLegend .atlas-legend-certainty')
        assert legend.is_visible() and '大致界线、声索或尚无定论的范围' in legend.inner_text()
        assert scan_copy('legend','legend')>0
        p.locator('#mapModeHelp summary').scroll_into_view_if_needed()
        if p.locator('#mapModeHelp').get_attribute('open') is None:click('#mapModeHelp summary')
        help_text=p.locator('#mapModeHelp .map-mode-help-body')
        assert help_text.is_visible() and '大致界线、声索或尚无定论的范围' in help_text.inner_text()
        assert scan_copy('legend-expanded','legend')>0
        p.screenshot(path=str(OUT/f'public-route-{device}-legend.png'))
        click('#mapModeHelp summary');ensure_map()
        catalog=p.evaluate("""()=>atlasStoryBridge.publicRouteAuditCatalog().map(x=>({...x,key:JSON.stringify([x.route.id,x.route.coords,x.route.segments||null,x.route.source_ids||[]])}))""")
        assert catalog and len({x['key'] for x in catalog})==len(catalog)
        public_keys={x['key'] for x in catalog}
        intended={x['key'] for x in DOC['after'] if x['route_only']}
        assert intended<=public_keys,('Public route-only dossier absent from real loaded public catalog',sorted(intended-public_keys))
        missing=public_keys-BY_KEY.keys()
        assert not missing,('Runtime public route has no discovered audited data record',list(missing))
        print('PUBLIC_CATALOG',device,len(catalog),'all data records',len(DOC['after']),flush=True)
        # Store actual public catalog separately from conservative all-data audit.
        (OUT/f'public-route-{device}-catalog.json').write_text(json.dumps(catalog,ensure_ascii=False,indent=2),encoding='utf-8')
        # Before/during/after the original exact-year and cumulative gates.
        # Check actual renderer hit AND visible SVG IDs (not just the catalog).
        for y,expected in [
            (1497,{'route1497'}),(1498,{'route1497','route1498'}),(1499,{'route1497','route1498'}),
            (1511,set()),(1512,{'KILDARE1512-ATHLONE-ROSCOMMON-AXIS'}),
            (1513,{'FR1513-THEROUANNE-TOURNAI-ADVANCE'}),(1514,set()),
            (1515,set()),(1516,{'KILDARE1516-KILLYBEGS-SLIGO-SHIP'}),(1517,set())]:
            jump(y,'rolling4')
            for attr in ('data-route-id','data-route-visual-id'):
                actual=p.locator(f'#map [{attr}]').evaluate_all("(els,attr)=>els.map(e=>e.getAttribute(attr))",attr)
                # New recurring routes may use the same early frames; retain exact old
                # expectations and independently add only explicit observed-year records.
                recurring={row['id'] for row in DOC['after'] if row['route'].get('route_scope')=='long-running' and y in row['route'].get('valid_years',[])}
                assert len(actual)==len(expected|recurring) and set(actual)==expected|recurring,(device,y,attr,actual,expected|recurring)
            print('PUBLIC_ROUTE_YEAR_BOUNDARY',device,y,sorted(expected),flush=True)
        # The overlapping legacy routes remain absent before 1574 and retain
        # the original cumulative eligibility after their recorded year.
        for y,expected in [(1573,set()),(1574,set(OVERLAP_GROUPS[0])),(1575,OVERLAP_IDS),(1576,OVERLAP_IDS)]:
            jump(y,'rolling4')
            for attr in ('data-route-id','data-route-visual-id'):
                actual=p.locator(f'#map [{attr}]').evaluate_all("(els,attr)=>els.map(e=>e.getAttribute(attr))",attr)
                assert set(actual).intersection(OVERLAP_IDS)==expected,(device,y,attr,actual)
            print('PUBLIC_ROUTE_OVERLAP_YEAR',device,y,sorted(expected),flush=True)
        ordered=sorted(catalog,key=lambda x:(x['route']['id']!='B06-1603-LANCASTER-BANTAM-DOWNS',x['year'],x['mode'],x['route']['id']))
        for i,entry in enumerate(ordered):
            current=rid=entry['route']['id']
            candidates=BY_KEY[entry['key']]
            row=candidates[0];g=row['geometry']
            assert all(x['geometry']==g for x in candidates),(rid,'ambiguous display geometry')
            assert all((x['path'],x['id']) in AUDIT for x in candidates),rid
            jump(entry['year'],entry['mode'])
            physical=parts_for(row);edges=best_edges(physical)
            assert edges,(rid,'empty physical path')
            # For a seam route the middle copy may straddle -180. Test two
            # separate actual views around the date line as well as the ordinary edge.
            a,b=edges[0];z=zoom_for(a,b)
            view(a,b,z);state=assert_pair(rid,g,(a,b))
            explicit_sea=row['route'].get('travel_mode') in ('sea','mixed')
            if explicit_sea and any(len(s)>2 for s in physical):
                assert state['smooth']==0,(rid,'water geometry simplification enabled')
            if i==0:negative_pointer(rid,g)
            # Every physical part must remain present at a suitable zoom, even
            # if another part is clipped off screen. New/changed and reviewed
            # geometries get every edge checked, not just one convenient point.
            changed=any((x['path'],x['id']) not in LEGACY or x['fingerprint']!=LEGACY[(x['path'],x['id'])]['fingerprint']
                        or x['geometry']!=LEGACY[(x['path'],x['id'])]['geometry'] for x in candidates)
            checked=edges if changed else [best_edges([s])[0] for s in physical if best_edges([s])]
            for aa,bb in checked:
                zz=min(15,max(5,zoom_for(aa,bb)+1))
                view(aa,bb,zz);assert_pair(rid,g,(aa,bb))
            # Real pointer selection; vary view and zoom to avoid unrelated
            # marker overlap rather than bypassing the actual hit target.
            clicked=None
            for aa,bb in edges[:10]:
                zz=zoom_for(aa,bb)
                for qz in sorted({zz,min(15,zz+2),min(17,zz+4)}):
                    view(aa,bb,qz);assert_pair(rid,g,(aa,bb))
                    q=p.evaluate(SHARED_PIXEL_JS,list(overlap_group(rid))) if rid in OVERLAP_IDS else p.evaluate(PIXEL_JS,rid)
                    if q:
                        select_pixel(rid,q,row);clicked={**q,'zoom':p.evaluate('atlasReadViewport().zoom')};break
                if clicked:break
            assert clicked,(device,rid,'no real direct pointer or verified shared stroke at any reviewed view')
            if rid in OVERLAP_IDS:
                assert clicked.get('shared') and clicked.get('top') in overlap_group(rid),(device,rid,'overlap menu was not exercised')
                print('PUBLIC_ROUTE_SHARED_POINTER',device,rid,clicked,flush=True)
            if known_wrap(row,segments(g)):
                for lon in (-179,179):
                    seam_edges=[(aa,bb) for aa,bb in best_edges(segments(g)) if min(aa[1],bb[1])<=lon<=max(aa[1],bb[1])]
                    assert seam_edges,(rid,'missing world copy',lon)
                    aa,bb=seam_edges[0];view(aa,bb,4);assert_pair(rid,g,(aa,bb))
                    q=p.evaluate(PIXEL_JS,rid);assert q,(rid,lon,'seam click unavailable');select_pixel(rid,q,row)
            results.append({'device':device,'id':rid,'year':entry['year'],'mode':entry['mode'],
                            'parts':len(physical),'checked_edges':len(checked),'clicked':clicked})
            print('PUBLIC_ROUTE_REAL_POINTER',device,rid,entry['year'],'parts',len(physical),'checked',len(checked),flush=True)
        assert len([x for x in results if x['device']==device])==len(catalog)
        # Real layer hide/restore, not injected DOM data: first reviewed route.
        target=next(x for x in catalog if x['route']['id']=='B06-1603-LANCASTER-BANTAM-DOWNS')
        jump(target['year'],target['mode']);row=BY_KEY[target['key']][0];rid=row['id'];g=row['geometry'];a,b=best_edges(parts_for(row))[0]
        view(a,b,4);assert_pair(rid,g,(a,b))
        click('label[for="mapLayerEvents"]')
        p.wait_for_function("!document.getElementById('toggleRoutes').checked&&document.querySelectorAll('#map .atlas-voyage-hit').length===0")
        click('label[for="mapLayerEvents"]')
        p.wait_for_function("id=>document.getElementById('toggleRoutes').checked&&!![...document.querySelectorAll('#map .atlas-voyage-hit')].find(e=>e.getAttribute('data-route-id')===id)",arg=rid)
        assert_pair(rid,g,(a,b));q=p.evaluate(PIXEL_JS,rid);assert q;select_pixel(rid,q,row)
        print('PUBLIC_ROUTE_EVIDENCE',device,'archives',sum(x['device']==device for x in evidence_results),'historical_anchors',sum(x['historical_anchors'] for x in evidence_results if x['device']==device),'registered_sources',sum(x['registered_sources'] for x in evidence_results if x['device']==device),'unresolved',[(x['route'],x['unresolved_source_ids']) for x in evidence_results if x['device']==device and x['unresolved_source_ids']],flush=True)
        print('PUBLIC_ROUTE_COPY',device,'archives',sum(x['view']=='archive' for x in copy_results if x['device']==device),'hover',sum(x['view']=='hover' and x['rows']>0 for x in copy_results if x['device']==device),'violations',len(copy_bad),flush=True)
        assert not copy_bad,('Public route reader copy leaked',copy_bad[:15])
        print('PASS PUBLIC ROUTES',device,len(catalog),'negative controls, restored click and legend',flush=True)
    except Exception:
        print('FAILED PUBLIC ROUTE',device,current,flush=True)
        p.screenshot(path=str(OUT/f'public-route-{device}-failure.png'));raise
    finally:
        ctx.close()
        (OUT/'public-route-pointer-results.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf-8')
        (OUT/'public-route-evidence-results.json').write_text(json.dumps(evidence_results,ensure_ascii=False,indent=2),encoding='utf-8')
        (OUT/'public-route-reader-copy-results.json').write_text(json.dumps(copy_results,ensure_ascii=False,indent=2),encoding='utf-8')

def main():
    # Only scheduling/output location changes. The complete run() remains identical.
    import argparse
    global OUT
    parser=argparse.ArgumentParser()
    parser.add_argument('--device',choices=('serial','desktop','touch'),default='serial')
    parser.add_argument('--output-dir',type=Path,default=OUT)
    args=parser.parse_args()
    OUT=args.output_dir
    OUT.mkdir(parents=True,exist_ok=True)
    with sync_playwright() as pw:
        browser=pw.chromium.launch(headless=True,args=['--no-sandbox','--disable-dev-shm-usage'])
        try:
            if args.device in ('serial','desktop'):run(browser,False)
            if args.device in ('serial','touch'):run(browser,True)
        finally:browser.close()

if __name__=='__main__':main()
