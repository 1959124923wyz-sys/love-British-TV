#!/usr/bin/env python3
"""Real HTTP production candidate and unchanged baseline; physical SVG click/tap, no interception."""
import json,os
from pathlib import Path
from lr02_period_browser_compat import restore_catalog as restore_lr02_catalog, restore_public_rows as restore_lr02_public_rows
from urllib.parse import parse_qs,urlparse
from playwright.sync_api import sync_playwright
f=json.loads(Path('.github/qa/editor138-south-phosphate-evidence.json').read_text(encoding='utf8'));routes=f['routes'];ids=f['route_ids']
ban=json.loads(Path('.github/qa/editor135-banaba-evidence.json').read_text(encoding='utf-8'));auckland=f['auckland_routes']+[ban['route']]
base='http://127.0.0.1:8766/';new='http://127.0.0.1:8765/';out=Path('browser-smoke-results');out.mkdir(exist_ok=True)
PIXEL="""([id,a,b])=>{const h=document.querySelector('#map [data-route-id="'+id+'"]'),rect=document.querySelector('#map').getBoundingClientRect(),m=window.__eighteenthSpatialHost.map,z=m.getZoom();if(!h||!h.getScreenCTM())return null;const x=m.project(a,z),y=m.project(b,z);for(const f of [.5,.4,.6,.3,.7,.2,.8]){const pos=m.latLngToContainerPoint(m.unproject([x.x+(y.x-x.x)*f,x.y+(y.y-x.y)*f],z)),xx=Math.round(rect.left+pos.x),yy=Math.round(rect.top+pos.y);if(xx<=rect.left+8||xx>=rect.right-8||yy<=rect.top+8||yy>=rect.bottom-8||document.elementFromPoint(xx,yy)!==h)continue;const q=h.ownerSVGElement.createSVGPoint();q.x=xx;q.y=yy;if(h.isPointInStroke(q.matrixTransform(h.getScreenCTM().inverse())))return {x:xx,y:yy};}return null;}"""
PAIR="""([id,expected,a,b])=>{const m=window.__eighteenthSpatialHost.map,h=document.querySelector('[data-route-id="'+id+'"]'),v=document.querySelector('[data-route-visual-id="'+id+'"]');if(!h||!v)return false;let hg,vg,layer;m.eachLayer(l=>{const e=l.getElement?.();if(e===h)hg=l.getLatLngs();if(e===v){vg=l.getLatLngs();layer=l;}});const arr=x=>x.map(y=>y.map(p=>[p.lat,p.lng]));if(!hg||!vg||!layer||JSON.stringify(arr(hg))!==JSON.stringify(expected)||JSON.stringify(arr(vg))!==JSON.stringify(expected)||h.getAttribute('d')!==v.getAttribute('d')||!v.getAttribute('stroke-dasharray')||layer.options.smoothFactor!==0)return false;const z=m.getZoom(),x=m.project(a,z),y=m.project(b,z),o=m.getPixelOrigin(),p=L.point((x.x+y.x)/2-o.x,(x.y+y.y)/2-o.y);let best=Infinity;for(const s of layer._parts||[])for(let i=1;i<s.length;i++)best=Math.min(best,L.LineUtil.pointToSegmentDistance(p,s[i-1],s[i]));return best<=2;}"""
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
    raise AssertionError((target,a,z,'topmost physical SVG pixel absent'))
 def pointer(q):
    p.touchscreen.tap(q['x'],q['y']) if touch else p.mouse.click(q['x'],q['y'])
 def delta(r):
    link=r['story_links'][0]
    return next(v for t in f['articles'] for v in t['deltas'] if v['story_id']==link['story_id'] and v['section_id']==link['section_id'])
 def section(x):
    ss=x['section_id'];sid=x['story_id']
    p.locator(f'.major-story-article[data-story-id="{sid}"]').wait_for(state='visible')
    p.wait_for_function("s=>{const b=document.getElementById('dossierBody').getBoundingClientRect(),e=document.getElementById('story-section-'+s)?.getBoundingClientRect();return e&&e.top<=b.bottom&&e.bottom>b.top;}",arg=ss)
    assert all(t in p.locator('#story-section-'+ss).inner_text() for t in x['paragraphs'])
 def archive(r,y):
    rid=r['id'];selected(rid,y)
    assert p.locator(f'#map [data-long-route-endpoint="{rid}"]').count()==2
    rows=p.locator('#dossierBody details.source-details').filter(has=p.locator('summary',has_text='跨年多船记录')).locator('li').all_text_contents()
    assert len(rows)==len(r['observations']) and all(str(o['year'])+'年 · '+o['vessel'] in row for o,row in zip(r['observations'],rows)),rows
    assert all(o['locator'] in row for o,row in zip(r['observations'],rows)),rows
 def story_return(r,y,reload=False):
    x=delta(r);ss=x['section_id'];sid=x['story_id'];rid=r['id']
    click(f'[data-long-route-id="{rid}"][data-long-route-story="{sid}"][data-long-route-section="{ss}"]')
    section(x);q=parse_qs(urlparse(p.url).query)
    assert q.get('route')==[rid] and q.get('section')==[ss] and q.get('year')==[str(y)],q
    if reload:
      p.reload(wait_until='domcontentloaded');section(x)
    click('.major-story-header [data-story-return]');selected(rid,y)
 def frame():
    return p.evaluate("()=>{const m=window.__eighteenthSpatialHost.map,c=m.getCenter(),s=m.getSize(),b=m.getContainer().getBoundingClientRect();return {year:atlasStoryBridge.currentYear(),center:[c.lat,c.lng],zoom:m.getZoom(),size:[s.x,s.y],rect:[b.x,b.y,b.width,b.height]};}")
 def simultaneous(active,y):
    map_ready()
    p.evaluate("pts=>{const m=window.__eighteenthSpatialHost.map;m.invalidateSize({pan:false});m.fitBounds(L.latLngBounds(pts),{padding:[100,100],animate:false,maxZoom:6});}",[pt for r in active for pt in r['segments'][0]])
    def pixels():
      hits=[]
      for r in active:
        found=None
        for a,z in reversed(list(zip(r['segments'][0],r['segments'][0][1:]))):
          found=p.evaluate(PIXEL,[r['id'],a,z])
          if found and p.evaluate(PAIR,[r['id'],r['segments'],a,z]):break
          found=None
        hits.append(found)
      return hits
    for _ in range(60):
      settle();one=pixels();fa=frame();p.wait_for_timeout(100);two=pixels();fb=frame()
      if all(one) and one==two and len({(q['x'],q['y']) for q in two})==len(active) and fa==fb and fa['year']==y:
        assert pixels()==two and frame()==fb
        return two,fb
    raise AssertionError((y,'simultaneous topmost pixels absent',one,two))
 try:
    load(base,1925);before=p.evaluate("atlasStoryBridge.publicRouteAuditCatalog()")
    load(new,1925);after=restore_lr02_public_rows(p.evaluate("atlasStoryBridge.publicRouteAuditCatalog()"))
    from south_phosphate_browser_expectations import checked_public_rows
    assert p.evaluate("matchMedia('(pointer:coarse)').matches")==touch
    assert checked_public_rows(after,restore_lr02_catalog(ctx.request.get(new+'data/long-running-routes.json').json()))==set(ids)
    from grenada_browser_expectations import checked_public_rows as grenada_rows
    grenada_ids=grenada_rows(after,restore_lr02_catalog(ctx.request.get(new+'data/long-running-routes.json').json()))
    from joint_898_browser_expectations import checked_public_rows as car_rows
    car_ids=car_rows(after,restore_lr02_catalog(ctx.request.get(new+'data/long-running-routes.json').json()))
    assert [x for x in after if x['route']['id'] not in (set(ids)|grenada_ids|car_ids)]==before
    from banaba_browser_expectations import checked_public_rows as banaba_rows
    assert banaba_rows(before,ctx.request.get(base+'data/long-running-routes.json').json())=={ban['route']['id']}
    assert banaba_rows(after,restore_lr02_catalog(ctx.request.get(new+'data/long-running-routes.json').json()))=={ban['route']['id']}
    assert ctx.request.get(new+'data/historical-routes-batch05.json').json()==ctx.request.get(base+'data/historical-routes-batch05.json').json()
    for t in f['articles']:assert ctx.request.get(new+t['path']).json()==json.loads(Path(t['path']).read_text(encoding='utf8'))
    for y in (1924,1925,1926,1927,1928,1929,1930,1931,1933,1934,1935,1936):
      load(new,y)
      for mode in ('showYearEventsOnly','showRollingFourYears','showDecadeEventsToYear'):
        click('#'+mode)
        for r in routes+auckland:
          rid=r['id'];expected=int(y in r['valid_years'])
          for attr in ('data-route-id','data-route-visual-id'):assert p.locator(f'#map [{attr}="{rid}"]').count()==expected,(y,mode,attr,rid)
          assert p.locator(f'#map [data-long-route-endpoint="{rid}"]').count()==expected*2
        if y==1926:
          for r in f['legacy_routes']:assert p.locator(f'#map [data-route-id="{r["id"]}"]').count()==1
    coexist=[]
    for y in (1925,1926):
      active=[r for r in routes+auckland if y in r['valid_years']]
      load(new,y)
      for i,r in enumerate(active):
        hits,fr=simultaneous(active,y);pointer(hits[i]);selected(r['id'],y)
        if r['id'] in ids:archive(r,y);story_return(r,y,True)
        elif r['id']==ban['route']['id']:
          x=dict(next(v for v in ban['deltas'] if v['route_year']==y),story_id=r['story_links'][0]['story_id'])
          click(f'[data-long-route-id="{r["id"]}"][data-long-route-story="{x["story_id"]}"][data-long-route-section="{x["section_id"]}"]');section(x)
          p.reload(wait_until='domcontentloaded');section(x)
          click('.major-story-header [data-story-return]');selected(r['id'],y)
        coexist.append(dict(year=y,id=r['id'],pixels=hits,frame=fr))
    for legacy in f['legacy_routes']:
      load(new,1926);rid=legacy['id'];a,z=legacy['segments'][0][1:3]
      pointer(physical(a,z,rid));selected(rid,1926)
      assert ('Strathlorne' if 'STRATHLORNE' in rid else 'Stroma') in p.locator('#dossierBody').inner_text()
      print('PASS ORIGINAL 1926 VOYAGE',rid,flush=True)
    logs=[]
    for r in routes:
      rid=r['id'];pts=r['segments'][0];x=delta(r)
      for y in r['valid_years']:
        load(new,y)
        edges=range(len(pts)-1) if y==r['year'] else (0,len(pts)-2)
        for i in edges:
          a,z=pts[i:i+2];q=physical(a,z,rid,r['segments']);pointer(q);archive(r,y);story_return(r,y,i==0)
          logs.append(dict(route=rid,year=y,edge=i,pointer=q))
        p.screenshot(path=str(out/f'editor138-south-phosphate-{os.environ["ATLAS_DEVICE"]}-{rid}-{y}.png'))
      load(new,x['event_year'],'&story='+x['story_id']+'&event='+x['event'])
      p.locator(f'.major-story-article[data-story-id="{x["story_id"]}"]').wait_for(state='visible')
      assert all(t in p.locator('#story-section-'+x['section_id']).inner_text() for t in x['paragraphs'])
      click('#story-section-'+x['section_id']+f' [data-long-route-jump="{rid}"]');selected(rid,x['route_year'])
      click('[data-story-back]');section(x)
      print('PASS BOTH DIRECTIONS',rid,x['section_id'],flush=True)
    (out/f'editor138-south-phosphate-{os.environ["ATLAS_DEVICE"]}.json').write_text(json.dumps(dict(edges=logs,coexist=coexist),indent=2))
    print('PASS real mouse/touch physical geometry, simultaneous old/new, archive and article return, exact calendar',flush=True)
 finally:
    try:ctx.close()
    finally:b.close()
