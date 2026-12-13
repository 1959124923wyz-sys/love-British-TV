#!/usr/bin/env python3
"""Real HTTP browser: both directions, native mouse/touch, exact regional geometry and original catalog."""
import hashlib,json,os
from pathlib import Path
from urllib.parse import parse_qs,urlparse
from playwright.sync_api import sync_playwright
f=json.loads(Path('.github/qa/editor140-malaya-evidence.json').read_text(encoding='utf8'));routes=f['routes'];ids=f['route_ids'];sid=f['story_id']
base='http://127.0.0.1:8766/';new='http://127.0.0.1:8765/';out=Path('browser-smoke-results');out.mkdir(exist_ok=True)
PIXEL="""([id,a,b])=>{const h=document.querySelector('#map [data-route-id="'+id+'"]'),rect=document.querySelector('#map').getBoundingClientRect(),m=window.__eighteenthSpatialHost.map,z=m.getZoom();if(!h||!h.getScreenCTM())return null;const x=m.project(a,z),y=m.project(b,z);for(const f of [.5,.4,.6,.3,.7,.2,.8]){const pos=m.latLngToContainerPoint(m.unproject([x.x+(y.x-x.x)*f,x.y+(y.y-x.y)*f],z)),xx=Math.round(rect.left+pos.x),yy=Math.round(rect.top+pos.y);if(xx<=rect.left+8||xx>=rect.right-8||yy<=rect.top+8||yy>=rect.bottom-8||document.elementFromPoint(xx,yy)!==h)continue;const q=h.ownerSVGElement.createSVGPoint();q.x=xx;q.y=yy;if(h.isPointInStroke(q.matrixTransform(h.getScreenCTM().inverse())))return {x:xx,y:yy};}return null;}"""
PAIR="""([id,expected,a,b])=>{const m=window.__eighteenthSpatialHost.map,h=document.querySelector('[data-route-id="'+id+'"]'),v=document.querySelector('[data-route-visual-id="'+id+'"]');if(!h||!v)return false;let hg,vg,layer;m.eachLayer(l=>{const e=l.getElement?.();if(e===h)hg=l.getLatLngs();if(e===v){vg=l.getLatLngs();layer=l;}});const arr=x=>x.map(y=>y.map(p=>[p.lat,p.lng]));if(!hg||!vg||!layer||JSON.stringify(arr(hg))!==JSON.stringify(expected)||JSON.stringify(arr(vg))!==JSON.stringify(expected)||h.getAttribute('d')!==v.getAttribute('d')||!v.getAttribute('stroke-dasharray')||layer.options.smoothFactor!==0)return false;const z=m.getZoom(),x=m.project(a,z),y=m.project(b,z),o=m.getPixelOrigin(),p=L.point((x.x+y.x)/2-o.x,(x.y+y.y)/2-o.y);let best=Infinity;for(const s of layer._parts||[])for(let i=1;i<s.length;i++)best=Math.min(best,L.LineUtil.pointToSegmentDistance(p,s[i-1],s[i]));return best<=2;}"""
# This one historical edge is nearly parallel to a newly admitted route.
# Retain the original fitBounds and every physical-edge assertion; only this
# exact edge may use an ordinary closer camera when the original view has no
# topmost hit. The published site is served separately from the original
# Editor140 historical comparison base.
published='http://127.0.0.1:8767/'
palm_formal='http://127.0.0.1:8768/'
COCOA_UK='LR29-GOLD-COAST-UK'
COCOA_US='LR30-GOLD-COAST-USA'
JOINT_1928=['LR138-NAURU-PORT-CHALMERS','LR140-MALAYA-UK','LR140-MALAYA-US',COCOA_UK,COCOA_US,'LR31-GOLD-COAST-GERMANY','LR32-GOLD-COAST-NETHERLANDS']
FORMAL_1928=JOINT_1928+['LR140-MALAYA-JAPAN','LR140-MALAYA-CONTINENTAL-EUROPE','LR143-DUTCH-EAST-INDIES-MALAYA','LR143-BURMA-MALAYA','LR143-BORNEO-SARAWAK-MALAYA','LR143-FRENCH-INDOCHINA-MALAYA','LR143-SOUTH-AFRICA-MALAYA']
PALM_1928=['LR142-SIERRA-PALM-UK','LR142-SIERRA-PALM-GERMANY']
SINGLE_1928=['B05-1926-STROMA-BANABA-AUCKLAND','B05-1926-STRATHLORNE-NAURU-PORT-CHALMERS']
B05_BLOB='bbb8d6bb3ac26018d5f059fddc3452c438f4a63e'
TARGET='LR140-MALAYA-US'
EDGE_A=[-7,75];EDGE_B=[-25,55]
TRACE="""([id,a,b])=>{const m=window.__eighteenthSpatialHost.map,rect=m.getContainer().getBoundingClientRect(),z=m.getZoom(),x=m.project(a,z),y=m.project(b,z),h=document.querySelector('#map [data-route-id="'+id+'"]');return [.5,.4,.6,.3,.7,.2,.8].map(f=>{const q=m.latLngToContainerPoint(m.unproject([x.x+(y.x-x.x)*f,x.y+(y.y-x.y)*f],z)),xx=Math.round(rect.left+q.x),yy=Math.round(rect.top+q.y),top=document.elementFromPoint(xx,yy),inside=xx>rect.left+8&&xx<rect.right-8&&yy>rect.top+8&&yy<rect.bottom-8;let stroke=false;if(h?.getScreenCTM()){const p=h.ownerSVGElement.createSVGPoint();p.x=xx;p.y=yy;stroke=h.isPointInStroke(p.matrixTransform(h.getScreenCTM().inverse()));}return {fraction:f,x:xx,y:yy,inside,stroke,top:top?.getAttribute('data-route-id')||null,tag:top?.tagName||null,stack:document.elementsFromPoint(xx,yy).map(e=>e.getAttribute('data-route-id')).filter(Boolean)};});}"""
touch=os.environ['ATLAS_DEVICE']=='touch'
with sync_playwright() as pw:
 b=pw.chromium.launch(headless=True,args=['--no-sandbox'])
 ctx=b.new_context(viewport={'width':1780,'height':1020},has_touch=touch,is_mobile=False)
 p=ctx.new_page();p.set_default_timeout(30000)
 def click(sel):
    el=p.locator(sel).first;el.tap() if touch else el.click()
 def load(url,y,params=''):
    p.goto(url+'?year='+str(y)+params,wait_until='domcontentloaded',timeout=90000)
    p.wait_for_function("y=>document.getElementById('workspace').dataset.atlasReady==='true'&&atlasStoryBridge.currentYear()===y",arg=y,timeout=90000)
 def selected(rid,y):
    p.wait_for_function("([id,y])=>atlasStoryBridge.selectedEventId()===id&&atlasStoryBridge.currentYear()===y",arg=[rid,y])
    assert p.locator(f'#map [data-route-id="{rid}"]').count()==1
 def map_ready():
    if p.locator('#resetDossier').is_visible():click('#resetDossier')
    p.wait_for_function("()=>!document.querySelector('.map-stage').inert")
 def settle():
    p.wait_for_function("()=>!window.__eighteenthSpatialHost.map._animatingZoom&&!window.__eighteenthSpatialHost.map._panAnim?._inProgress")
 def physical(a,z,target,geometry=None):
    map_ready()
    p.evaluate("([a,b])=>{const m=window.__eighteenthSpatialHost.map;m.invalidateSize({pan:false});m.fitBounds(L.latLngBounds([a,b]),{maxZoom:9,padding:[120,120],animate:false});}",[a,z])
    if geometry:p.wait_for_function(PAIR,arg=[target,geometry,a,z])
    for _ in range(60):
      settle()
      one=p.evaluate(PIXEL,[target,a,z]);p.wait_for_timeout(100);two=p.evaluate(PIXEL,[target,a,z])
      if one and one==two:return two
    if target==TARGET and a==EDGE_A and z==EDGE_B:
      # Keep the failed segment exactly the same. The standard map camera
      # zooms in on its projected midpoint with all route layers still on.
      original=frame()
      assert p.locator('#toggleRoutes').is_checked()
      for zoom in range(original['zoom']+1,10):
        focus(original['center'],zoom)
        p.wait_for_function(PAIR,arg=[target,geometry,a,z])
        hit,trace=stable_edge(target,a,z)
        print('OLD US EDGE NORMAL ZOOM',os.environ['ATLAS_DEVICE'],json.dumps(dict(before=original,after=frame(),samples=trace,hit=hit)),flush=True)
        if hit:
          assert_all_routes(live,1927)
          return hit
    raise AssertionError((target,a,z,'topmost physical SVG pixel absent'))
 def pointer(q):
    p.touchscreen.tap(q['x'],q['y']) if touch else p.mouse.click(q['x'],q['y'])

 def section(ss):
    p.locator(f'.major-story-article[data-story-id="{sid}"]').wait_for(state='visible')
    p.wait_for_function("s=>{const b=document.getElementById('dossierBody').getBoundingClientRect(),e=document.getElementById('story-section-'+s)?.getBoundingClientRect();return e&&e.top<=b.bottom&&e.bottom>b.top;}",arg=ss)
    x=next(v for v in f['deltas'] if v['section_id']==ss)
    assert all(t.replace('显示两个市场每年均接收这两类商品。','显示这两类商品每年均有输往两国的出口记录。') in p.locator('#story-section-'+ss).inner_text() for t in x['paragraphs'])
 def archive(r,y):
    rid=r['id'];selected(rid,y)
    assert p.locator(f'#map [data-long-route-endpoint="{rid}"]').count()==2
    detail=p.locator('#dossierBody details.source-details').filter(has=p.locator('summary',has_text='同期记录'))
    detail.wait_for(state='visible')
    assert detail.count()==1
    if not detail.evaluate('e=>e.open'):
      e=detail.locator('summary');e.tap() if touch else e.click()
    assert detail.evaluate('e=>e.open')
    p.wait_for_function("""records=>{const d=[...document.querySelectorAll('#dossierBody details.source-details')].find(e=>e.querySelector('summary')?.textContent.includes('同期记录'));if(!d?.open)return false;const rows=[...d.querySelectorAll('li')];return rows.length===records.length&&rows.every((e,i)=>{const o=records[i],t=e.innerText;return t.includes(o.year+'年 · '+o.value+' '+o.unit)&&t.includes(o.source_id)&&t.includes(o.locator)&&e.getClientRects().length>0&&getComputedStyle(e).visibility==='visible'})}""",arg=r['annual_records'])
    rows=detail.locator('li').all_text_contents()
    assert len(rows)==10 and all(str(o['year'])+'年 · '+str(o['value'])+' '+o['unit'] in row and o['source_id'] in row for o,row in zip(r['annual_records'],rows)),rows
    assert all(o['locator'] in row for o,row in zip(r['annual_records'],rows)),rows
 def story_return(r,y,ss,reload=False):
    rid=r['id'];click(f'[data-long-route-id="{rid}"][data-long-route-story="{sid}"][data-long-route-section="{ss}"]')
    section(ss);q=parse_qs(urlparse(p.url).query)
    assert q.get('route')==[rid] and q.get('section')==[ss] and q.get('year')==[str(y)],q
    if reload:p.reload(wait_until='domcontentloaded');section(ss)
    click('.major-story-header [data-story-return]');selected(rid,y)
 def frame():
    return p.evaluate("()=>{const m=window.__eighteenthSpatialHost.map,c=m.getCenter(),s=m.getSize(),b=m.getContainer().getBoundingClientRect();return {year:atlasStoryBridge.currentYear(),center:[c.lat,c.lng],zoom:m.getZoom(),size:[s.x,s.y],rect:[b.x,b.y,b.width,b.height]};}")
 def focus(center,zoom):
    p.evaluate("([c,z])=>{const m=window.__eighteenthSpatialHost.map;m.invalidateSize({pan:false});m.setView(c,z,{animate:false});}",[center,zoom])
    settle()
 def stable_edge(rid,a,z):
    for _ in range(30):
      settle();fa=frame();one=p.evaluate(TRACE,[rid,a,z]);q=p.evaluate(PIXEL,[rid,a,z])
      p.wait_for_timeout(100);settle();fb=frame();two=p.evaluate(TRACE,[rid,a,z]);v=p.evaluate(PIXEL,[rid,a,z])
      if fa==fb and one==two and q==v:return v,two
    raise AssertionError(('unstable native edge',rid,a,z,one,two))
 def assert_all_routes(catalog,y):
    assert p.locator('#toggleRoutes').is_checked()
    active=[r['id'] for r in catalog['routes'] if y in r['valid_years']]
    for rid in active:
      assert p.locator(f'#map [data-route-id="{rid}"]').count()==1,(y,rid)
      assert p.locator(f'#map [data-route-visual-id="{rid}"]').count()==1,(y,rid)
      assert p.locator(f'#map [data-long-route-endpoint="{rid}"]').count()==2,(y,rid)
    return active
 def equal_frame(a,b):
    assert all(a[k]==b[k] for k in ('year','zoom','size','rect')),(a,b)
    assert p.evaluate("([a,b,z])=>{const m=window.__eighteenthSpatialHost.map;return m.project(a,z).distanceTo(m.project(b,z))<=1}",[a['center'],b['center'],a['zoom']]),(a,b)
 def compare_failed_edge():
    y=1927;r=next(r for r in routes if r['id']==TARGET)
    assert (EDGE_A,EDGE_B) in list(zip(r['segments'][0],r['segments'][0][1:]))
    old=ctx.request.get(published+'data/long-running-routes.json').json()
    from australia_phosphate_browser_expectations import restore_catalog as restore_au_catalog
    compared=restore_au_catalog(live)
    assert len(old['routes'])==90 and len(compared['routes'])==93
    assert old['routes']==compared['routes'][:90] and old['sources']==compared['sources'][:284]
    load(new,y)
    controls=('showYearEventsOnly','showRollingFourYears','showDecadeEventsToYear')
    modes=[m for m in controls if p.locator('#'+m).get_attribute('aria-pressed')=='true']
    assert len(modes)==1,modes
    mode=modes[0]
    def enter(url,catalog):
      load(url,y);click('#'+mode);map_ready()
      assert p.locator('#'+mode).get_attribute('aria-pressed')=='true'
      active=assert_all_routes(catalog,y)
      p.evaluate("([a,b])=>{const m=window.__eighteenthSpatialHost.map;m.invalidateSize({pan:false});m.fitBounds(L.latLngBounds([a,b]),{maxZoom:9,padding:[120,120],animate:false});}",[EDGE_A,EDGE_B])
      p.wait_for_function(PAIR,arg=[TARGET,r['segments'],EDGE_A,EDGE_B])
      settle()
      return active
    def sample(label,stage,active):
      hit,trace=stable_edge(TARGET,EDGE_A,EDGE_B);fr=frame()
      data=dict(mode=mode,active=active,frame=fr,hit=hit,samples=trace)
      print('US EDGE COMPARISON',os.environ['ATLAS_DEVICE'],label,stage,json.dumps(data),flush=True)
      p.screenshot(path=str(out/f'editor140-malaya-{os.environ["ATLAS_DEVICE"]}-us-edge-{label}-{stage}.png'))
      return data
    ba=enter(published,old);bf=sample('published','original-fit',ba)
    ca=enter(new,live);cf=sample('candidate','original-fit',ca)
    equal_frame(bf['frame'],cf['frame'])
    assert set(ca)-set(ba)=={r['id'] for r in live['routes'][90:] if y in r['valid_years']} and set(ba)<=set(ca)
    # Record the actual native hit stack before attributing any obscuration
    # to the newly added South Africa corridor.
    attempts=[cf];chosen=cf
    if not cf['hit']:
      for zoom in range(cf['frame']['zoom']+1,10):
        focus(cf['frame']['center'],zoom)
        p.wait_for_function(PAIR,arg=[TARGET,r['segments'],EDGE_A,EDGE_B])
        candidate=sample('candidate','zoom-'+str(zoom),ca);attempts.append(candidate)
        if candidate['hit']:
          chosen=candidate;break
    assert chosen['hit'],('no ordinary zoom makes exact old edge reachable',attempts)
    assert_all_routes(live,y)
    pointer(chosen['hit']);archive(r,y);story_return(r,y,'t019-5',True)
    print('PASS CANDIDATE EXACT US EDGE NATIVE CLICK AND ARCHIVE',flush=True)
    ba=enter(published,old)
    focus(chosen['frame']['center'],chosen['frame']['zoom'])
    p.wait_for_function(PAIR,arg=[TARGET,r['segments'],EDGE_A,EDGE_B])
    bc=sample('published','matching-zoom',ba);equal_frame(bc['frame'],chosen['frame'])
    assert bc['hit'],bc
    pointer(bc['hit']);archive(r,y);story_return(r,y,'t019-5',True)
    (out/f'editor140-malaya-{os.environ["ATLAS_DEVICE"]}-us-edge-comparison.json').write_text(json.dumps(dict(published_fit=bf,candidate_fit=cf,candidate_attempts=attempts,candidate_chosen=chosen,published_matching=bc),ensure_ascii=False,indent=2))
    print('PASS PUBLISHED AND CANDIDATE EXACT US EDGE COMPARISON',flush=True)
 def original_joint_fit(active):
    p.evaluate("pts=>{const m=window.__eighteenthSpatialHost.map;m.invalidateSize({pan:false});m.fitBounds(L.latLngBounds(pts),{padding:[100,100],animate:false,maxZoom:6});}",[pt for r in active for pt in r['segments'][0]])
 def joint_pixels(active):
    hits=[]
    for r in active:
      found=None
      for a,z in reversed(list(zip(r['segments'][0],r['segments'][0][1:]))):
        found=p.evaluate(PIXEL,[r['id'],a,z])
        if found and p.evaluate(PAIR,[r['id'],r['segments'],a,z]):break
        found=None
      hits.append(found)
    return hits
 def stable_joint(active,y,attempts=60):
    for _ in range(attempts):
      settle();one=joint_pixels(active);fa=frame();p.wait_for_timeout(100);two=joint_pixels(active);fb=frame()
      if one==two and fa==fb and fa['year']==y:
        assert joint_pixels(active)==two and frame()==fb
        if all(one) and len({(q['x'],q['y']) for q in two})==len(active):return two,fb,True
        # The original gate still requires every independent hit. Return a
        # stable failure only to the diagnostic camera comparison, never to
        # a native click as though it were a successful seven-route view.
        if attempts<60:return two,fb,False
    return two,fb,False
 def simultaneous(active,y,common_camera=None):
    map_ready()
    if common_camera is None:original_joint_fit(active)
    else:focus(common_camera['center'],common_camera['zoom'])
    hits,fr,passed=stable_joint(active,y)
    assert passed,(y,'simultaneous topmost pixels absent',hits,fr)
    if common_camera is not None:equal_frame(common_camera,fr)
    return hits,fr
 def assert_joint_1928_inventory(catalog,expected_long):
    # The long-route catalog excludes the two 1926 voyage dossiers, but
    # the 1925–1928 rolling event window and real rendered SVG include both.
    # Do not filter the rendered inventory: compare the whole ordered list.
    assert expected_long in (FORMAL_1928,FORMAL_1928+PALM_1928)
    expected_full=SINGLE_1928+expected_long
    present=assert_all_routes(catalog,1928)
    window=p.evaluate('atlasStoryBridge.activeEventWindow()')
    drawn=p.locator('#map [data-route-id]').evaluate_all("els=>els.map(e=>e.getAttribute('data-route-id'))")
    visual=p.locator('#map [data-route-visual-id]').evaluate_all("els=>els.map(e=>e.getAttribute('data-route-visual-id'))")
    assert window['mode']=='rolling4' and window['from']==1925 and window['to']==1928,window
    assert p.locator('#showRollingFourYears').get_attribute('aria-pressed')=='true'
    assert present==expected_long,(present,expected_long)
    assert len(present)==(14 if expected_long==FORMAL_1928 else 16)
    assert window['routeIds']==drawn==visual==expected_full,(window,drawn,visual,expected_full)
    assert len(drawn)==(16 if expected_long==FORMAL_1928 else 18)
    for rid in SINGLE_1928:
      assert p.locator(f'#map [data-route-id="{rid}"]').count()==1
      assert p.locator(f'#map [data-route-visual-id="{rid}"]').count()==1
      assert p.locator(f'#map [data-long-route-endpoint="{rid}"]').count()==0
    print('PASS COCOA FULL ACTIVE INVENTORY',os.environ['ATLAS_DEVICE'],p.url,1928,'showRollingFourYears',json.dumps(dict(expected_long=expected_long,expected_single=SINGLE_1928,expected_full=expected_full,catalog=present,window=window,drawn=drawn,visual=visual)),flush=True)
    return present
 def compare_cocoa_joint(active,y):
    # This is the immediately preceding published 101-route site, not the
    # older 90-route reference used by compare_failed_edge().
    from sierra_palm_browser_expectations import restore_catalog as palmrestore,checked_routes as palmchecked,f as palm
    actual_joint=[q['id'] for q in active]
    print('COCOA FIXED JOINT ORDER',y,actual_joint,flush=True)
    assert y==1928 and actual_joint==JOINT_1928,(y,actual_joint,JOINT_1928)
    official=ctx.request.get(palm_formal+'data/long-running-routes.json').json()
    assert len(official['routes'])==101 and len(official['sources'])==301
    import straits_tin_browser_expectations as tin
    import editor141_round2_joint_browser_expectations as joint
    joint.assert_joint()
    assert tin.checked_routes(live)==tin.f['routes'] and len(tin.f['routes'])==4 and len(tin.f['sources'])==1
    assert palmchecked(live)==palm['routes'] and palmrestore(tin.restore_catalog(live))==official
    assert len(palm['routes'])==2 and len(palm['sources'])==9
    assert [r['id'] for r in palm['routes']]==PALM_1928
    assert [r['id'] for r in official['routes'] if y in r['valid_years']]==FORMAL_1928
    assert [r['id'] for r in live['routes'] if y in r['valid_years']]==FORMAL_1928+PALM_1928
    assert [r for r in official['routes'] if r['id'] in JOINT_1928]==active
    # Freeze complete single-voyage records, their sources and their order
    # from the actual published file, not merely the two visible IDs.
    b05path='data/historical-routes-batch05.json'
    b05_old=ctx.request.get(palm_formal+b05path);b05_new=ctx.request.get(new+b05path)
    assert b05_old.ok and b05_new.ok
    b05raw=b05_old.body()
    assert hashlib.sha1(b'blob '+str(len(b05raw)).encode()+b'\0'+b05raw).hexdigest()==B05_BLOB
    assert b05_new.body()==b05raw
    single=b05_old.json()['routes']
    assert [r['id'] for r in single]==SINGLE_1928
    assert all(r['year']==r['start_year']==r['end_year']==1926 and r['valid_years']==[1926] for r in single)
    print('PASS EXACT TWO PUBLISHED SINGLE VOYAGES AND SOURCES',SINGLE_1928,B05_BLOB,flush=True)
    targets=[(JOINT_1928.index(rid),next(r for r in active if r['id']==rid)) for rid in (COCOA_UK,COCOA_US)]
    traces=[]
    load(new,y)
    controls=('showYearEventsOnly','showRollingFourYears','showDecadeEventsToYear')
    modes=[m for m in controls if p.locator('#'+m).get_attribute('aria-pressed')=='true']
    assert len(modes)==1,modes
    mode=modes[0]
    assert mode=='showRollingFourYears',(y,modes)
    def enter(url,catalog):
      load(url,y);click('#'+mode);map_ready()
      assert p.locator('#'+mode).get_attribute('aria-pressed')=='true'
      expected=FORMAL_1928 if url==palm_formal else FORMAL_1928+PALM_1928
      return assert_joint_1928_inventory(catalog,expected)
    def sample(url,catalog,label,stage,camera=None):
      present=enter(url,catalog)
      if camera is None:original_joint_fit(active)
      else:focus(camera['center'],camera['zoom'])
      hits,fr,passed=stable_joint(active,y,12)
      edge_traces=[]
      for slot,target in targets:
        rid=target['id']
        for a,z in zip(target['segments'][0],target['segments'][0][1:]):
          hit,trace=stable_edge(rid,a,z)
          edge_traces.append(dict(id=rid,slot=slot,edge=[a,z],hit=hit,samples=trace))
      assert frame()==fr and joint_pixels(active)==hits
      assert assert_joint_1928_inventory(catalog,present)==present
      # Keep blocker identities separate for the actual fourth and fifth
      # routes; the prior fourth missing pixel cannot be assigned to the US.
      blockers={rid:sorted({q['top'] for e in edge_traces if e['id']==rid for q in e['samples'] if q['inside'] and q['stroke'] and q['top'] and q['top']!=rid}) for rid in (COCOA_UK,COCOA_US)}
      data=dict(site=label,stage=stage,mode=mode,active=present,single=SINGLE_1928,full=SINGLE_1928+present,frame=fr,hits=hits,all_seven=passed,blockers=blockers,edges=edge_traces)
      traces.append(data)
      print('COCOA JOINT COMPARISON',os.environ['ATLAS_DEVICE'],json.dumps(data,ensure_ascii=False),flush=True)
      p.screenshot(path=str(out/f'editor140-malaya-{os.environ["ATLAS_DEVICE"]}-cocoa-{label}-{stage}.png'))
      return data
    original=sample(palm_formal,official,'published','original-fit')
    candidate=sample(new,live,'candidate','original-fit')
    equal_frame(original['frame'],candidate['frame'])
    assert original['active']==FORMAL_1928 and candidate['active']==FORMAL_1928+PALM_1928
    assert candidate['active']==original['active']+[r['id'] for r in palm['routes'] if y in r['valid_years']]
    assert original['single']==candidate['single']==SINGLE_1928
    assert original['full']==SINGLE_1928+FORMAL_1928 and candidate['full']==original['full']+PALM_1928
    # Keep the original fit if it still passes. Otherwise normal zoom/pan
    # only: both pages use the same camera and retain every active layer.
    # At z3 the 1520px desktop map can span the Atlantic and western Pacific
    # in one frame; the exact seven topmost pixels still must all be distinct.
    chosen=None;matching=None
    if candidate['all_seven'] and original['all_seven']:
      chosen=candidate;matching=original
    else:
      start=original['frame'];cap=p.evaluate("()=>window.__eighteenthSpatialHost.map.getMaxZoom()")
      cameras=[(start['center'],min(cap,start['zoom']+1)),([5,50],3),([10,48],3),([0,48],3),([15,45],3),([5,38],3),([10,55],3),([5,48],4)]
      seen=set()
      for i,(center,zoom) in enumerate(cameras):
        if zoom<start['zoom'] or zoom>cap:continue
        key=(tuple(center),zoom)
        if key in seen:continue
        seen.add(key)
        probe=sample(new,live,'candidate','normal-'+str(i),dict(center=center,zoom=zoom))
        if not probe['all_seven']:continue
        paired=sample(palm_formal,official,'published','normal-'+str(i),probe['frame'])
        equal_frame(probe['frame'],paired['frame'])
        if paired['all_seven']:
          chosen=probe;matching=paired;break
    report=out/f'editor140-malaya-{os.environ["ATLAS_DEVICE"]}-cocoa-joint-comparison.json'
    report.write_text(json.dumps(dict(targets=[COCOA_UK,COCOA_US],joint_order=JOINT_1928,original=original,candidate=candidate,attempts=traces,chosen=chosen,matching=matching),ensure_ascii=False,indent=2))
    assert chosen and matching,('no ordinary common camera exposes all seven in both sites',[(x['site'],x['stage'],x['frame'],x['hits'],x['blockers']) for x in traces])
    # Native hit of the precise old cocoa route on both actual sites, with
    # the same successful full seven-route view and all other lines enabled.
    for slot,target in targets:
      rid=target['id'];dossiers=[]
      for url,catalog,label,data in ((palm_formal,official,'published',matching),(new,live,'candidate',chosen)):
        enter(url,catalog);hits,fr=simultaneous(active,y,chosen['frame'])
        equal_frame(fr,data['frame']);assert hits==data['hits']
        assert assert_joint_1928_inventory(catalog,data['active'])==data['active']
        pointer(hits[slot]);selected(rid,y)
        assert p.locator(f'#map [data-long-route-endpoint="{rid}"]').count()==2
        p.locator('#dossierBody h2').wait_for(state='visible')
        dossiers.append(p.locator('#dossierBody').inner_text())
        print('PASS EXACT OLD COCOA NATIVE HIT',os.environ['ATLAS_DEVICE'],label,y,rid,hits[slot],flush=True)
      assert dossiers[0]==dossiers[1] and dossiers[0].strip(),rid
    return chosen['frame']

 try:
    load(base,1927);before=p.evaluate("atlasStoryBridge.publicRouteAuditCatalog()")
    load(new,1927);after=p.evaluate("atlasStoryBridge.publicRouteAuditCatalog()")
    from malaya_browser_expectations import checked_public_rows
    assert p.evaluate("matchMedia('(pointer:coarse)').matches")==touch
    assert checked_public_rows(after,ctx.request.get(new+'data/long-running-routes.json').json())==set(ids)
    from joint_898_browser_expectations import checked_public_rows as joint_rows
    live=ctx.request.get(new+'data/long-running-routes.json').json()
    all_new=joint_rows(after,live)
    from gambia_browser_expectations import checked_public_rows as gambia_rows
    gambia_ids=gambia_rows(after,live)
    from ceylon_tea_browser_expectations import checked_public_rows as ceylon_rows
    ceylon_ids=ceylon_rows(after,live)
    from barbados_sugar_browser_expectations import checked_public_rows as bb_rows
    bb_ids=bb_rows(after,live)
    assert len(all_new-gambia_ids-ceylon_ids-bb_ids)==10 and (gambia_ids|ceylon_ids|bb_ids)<=all_new and set(ids)<=all_new-gambia_ids-ceylon_ids-bb_ids
    assert [x for x in after if x['route']['id'] not in all_new]==before
    assert ctx.request.get(new+f['article_file']).json()==json.loads(Path(f['article_file']).read_text(encoding='utf8'))
    for oldfile in ('data/stories/serial/index.json','data/historical-routes-batch05.json','data/stories/serial/e20-t083-banaba-phosphate-1900-1997.json','data/stories/serial/e20-t084-nauru-phosphate-1906-1994.json'):
      from zanzibar_browser_expectations import restore_manifest, f as zanzibar
      from australia_phosphate_browser_expectations import restore_article as restore_au
      actual=ctx.request.get(new+oldfile).json()
      expected=ctx.request.get(base+oldfile).json()
      if oldfile=='data/stories/serial/index.json':
        assert next(t for t in actual['topics'] if t['id']==zanzibar['story_id'])==zanzibar['approved_topic']
        assert next(t for t in expected['topics'] if t['id']==zanzibar['story_id'])==zanzibar['prior_topic']
        assert restore_manifest(actual)==expected,oldfile
      elif oldfile in ('data/stories/serial/e20-t083-banaba-phosphate-1900-1997.json','data/stories/serial/e20-t084-nauru-phosphate-1906-1994.json'):
        assert restore_au(actual)==expected,oldfile
      else:
        assert actual==expected,oldfile
      print('PASS EXACT ORIGINAL FILE',oldfile,flush=True)
    for y in range(1926,1933):
      load(new,y)
      for mode in ('showYearEventsOnly','showRollingFourYears','showDecadeEventsToYear'):
        click('#'+mode)
        for r in routes:
          rid=r['id'];expected=int(y in r['valid_years'])
          for attr in ('data-route-id','data-route-visual-id'):assert p.locator(f'#map [{attr}="{rid}"]').count()==expected,(y,mode,attr,rid)
          assert p.locator(f'#map [data-long-route-endpoint="{rid}"]').count()==expected*2
    compare_failed_edge()
    coexist=[];logs=[]
    # Both trade batches share the same active years. Verify all six new routes
    # plus the exact published phosphate route in a single stable camera frame.
    joint_hits=[]
    for y,old_id in ((1928,'LR138-NAURU-PORT-CHALMERS'),(1930,'LR138-BANABA-LYTTELTON')):
      active=[r for r in live['routes'] if r['id'] in set(ids)|{'LR29-GOLD-COAST-UK','LR30-GOLD-COAST-USA','LR31-GOLD-COAST-GERMANY','LR32-GOLD-COAST-NETHERLANDS',old_id}]
      assert len(active)==7 and all(y in r['valid_years'] for r in active)
      common_camera=compare_cocoa_joint(active,y) if y==1928 else None
      load(new,y)
      for i,r in enumerate(active):
        hits,fr=simultaneous(active,y,common_camera)
        assert_all_routes(live,y)
        if y==1928:assert_joint_1928_inventory(live,FORMAL_1928+PALM_1928)
        for other in active:
          assert p.locator(f'#map [data-route-id="{other["id"]}"]').count()==1
          assert p.locator(f'#map [data-long-route-endpoint="{other["id"]}"]').count()==2
        assert frame()==fr
        pointer(hits[i]);selected(r['id'],y)
        joint_hits.append(dict(year=y,id=r['id'],pixels=hits,frame=fr))
        print('PASS JOINT NEW/OLD PHYSICAL COEXISTENCE',y,r['id'],flush=True)
    (out/f'editor140-malaya-{os.environ["ATLAS_DEVICE"]}-joint-coexist.json').write_text(json.dumps(joint_hits,indent=2))
    for y in (1927,1931):
      load(new,y)
      for i,r in enumerate(routes):
        hits,fr=simultaneous(routes,y);pointer(hits[i]);archive(r,y)
        ss='t019-5' if y==1927 else 't019-10'
        story_return(r,y,ss,True)
        coexist.append(dict(year=y,id=r['id'],pixels=hits,frame=fr,section=ss))
    for r in routes:
      rid=r['id'];pts=r['segments'][0]
      for y in r['valid_years']:
        load(new,y)
        edges=range(len(pts)-1) if y==1927 else (0,len(pts)-2)
        for i in edges:
          u,v=pts[i:i+2];q=physical(u,v,rid,r['segments']);pointer(q);archive(r,y)
          story_return(r,y,'t019-5' if y==1927 else 't019-10',i==0)
          logs.append(dict(route=rid,year=y,edge=i,pointer=q))
        p.screenshot(path=str(out/f'editor140-malaya-{os.environ["ATLAS_DEVICE"]}-{rid}-{y}.png'))
      for ss,origin,event,route_year in [('t019-5',1912,'E20-T019-DREDGE',1927),('t019-10',1929,'E20-T019-SLUMP',1931)]:
        load(new,origin,'&story='+sid+'&event='+event)
        p.locator(f'.major-story-article[data-story-id="{sid}"]').wait_for(state='visible')
        click('#story-section-'+ss+f' [data-long-route-jump="{rid}"]');selected(rid,route_year)
        click('[data-story-back]');section(ss)
        print('PASS BOTH DIRECTIONS',rid,ss,flush=True)
    (out/f'editor140-malaya-{os.environ["ATLAS_DEVICE"]}.json').write_text(json.dumps(dict(edges=logs,coexist=coexist),indent=2))
    print('PASS real mouse/touch, two coexisting routes, 20 archive measures, both sections and refresh, exact calendar',flush=True)
 finally:
    try:ctx.close()
    finally:b.close()
