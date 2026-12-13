#!/usr/bin/env python3
"""Real HTTP production candidate and unchanged baseline; physical SVG click/tap, no interception."""
import json,os
from pathlib import Path
from lr02_period_browser_compat import restore_catalog as restore_lr02_catalog, restore_public_rows as restore_lr02_public_rows
from urllib.parse import parse_qs,urlparse
from playwright.sync_api import sync_playwright
from caribbean_browser_expectations import checked_public_rows,check_negative_controls
f=json.loads(Path('.github/qa/editor139-caribbean-evidence.json').read_text(encoding='utf8'))
base='http://127.0.0.1:8766/';new='http://127.0.0.1:8765/';out=Path('browser-smoke-results');out.mkdir(exist_ok=True)
PIXEL="""([id,a,b])=>{const h=document.querySelector('#map [data-route-id="'+id+'"]'),rect=document.querySelector('#map').getBoundingClientRect(),m=window.__eighteenthSpatialHost.map,z=m.getZoom();if(!h||!h.getScreenCTM())return null;const x=m.project(a,z),y=m.project(b,z);for(const f of [.5,.4,.6,.3,.7,.2,.8]){const pos=m.latLngToContainerPoint(m.unproject([x.x+(y.x-x.x)*f,x.y+(y.y-x.y)*f],z)),xx=Math.round(rect.left+pos.x),yy=Math.round(rect.top+pos.y);if(xx<=rect.left+8||xx>=rect.right-8||yy<=rect.top+8||yy>=rect.bottom-8||document.elementFromPoint(xx,yy)!==h)continue;const q=h.ownerSVGElement.createSVGPoint();q.x=xx;q.y=yy;if(h.isPointInStroke(q.matrixTransform(h.getScreenCTM().inverse())))return {x:xx,y:yy};}return null;}"""
PAIR="""([id,expected,a,b])=>{const m=window.__eighteenthSpatialHost.map,h=document.querySelector('[data-route-id="'+id+'"]'),v=document.querySelector('[data-route-visual-id="'+id+'"]');if(!h||!v)return false;let hg,vg,layer;m.eachLayer(l=>{const e=l.getElement?.();if(e===h)hg=l.getLatLngs();if(e===v){vg=l.getLatLngs();layer=l;}});const arr=x=>x.map(y=>y.map(p=>[p.lat,p.lng]));if(!hg||!vg||!layer||JSON.stringify(arr(hg))!==JSON.stringify(expected)||JSON.stringify(arr(vg))!==JSON.stringify(expected)||h.getAttribute('d')!==v.getAttribute('d')||!v.getAttribute('stroke-dasharray')||layer.options.smoothFactor!==0)return false;const z=m.getZoom(),x=m.project(a,z),y=m.project(b,z),o=m.getPixelOrigin(),p=L.point((x.x+y.x)/2-o.x,(x.y+y.y)/2-o.y);let best=Infinity;for(const s of layer._parts||[])for(let i=1;i<s.length;i++)best=Math.min(best,L.LineUtil.pointToSegmentDistance(p,s[i-1],s[i]));return best<=2;}"""
touch=os.environ['ATLAS_DEVICE']=='touch'
with sync_playwright() as pw:
 b=pw.chromium.launch(headless=True,args=['--no-sandbox'])
 ctx=b.new_context(viewport={'width':1780,'height':1020},has_touch=touch,is_mobile=False)
 p=ctx.new_page();p.set_default_timeout(30000)
 def click(sel):
    e=p.locator(sel).first;e.tap() if touch else e.click()
 def load(url,y,params=''):
    p.goto(url+'?year='+str(y)+params,wait_until='domcontentloaded',timeout=90000)
    p.wait_for_function("y=>document.getElementById('workspace').dataset.atlasReady==='true'&&atlasStoryBridge.currentYear()===y",arg=y,timeout=90000)
 def selected(route,y):
    p.wait_for_function("([id,y])=>atlasStoryBridge.selectedEventId()===id&&atlasStoryBridge.currentYear()===y",arg=[route,y])
    assert p.locator(f'#map [data-route-id="{route}"]').count()==1
 def map_ready():
    if p.locator('#resetDossier').is_visible():click('#resetDossier')
    p.wait_for_function("()=>!document.querySelector('.map-stage').inert")
 sid=f['routes'][0]['story_links'][0]['story_id']
 def physical(a,z,target,geometry=None,fit=True):
    map_ready()
    if fit:p.evaluate("([a,b])=>{const m=window.__eighteenthSpatialHost.map;m.invalidateSize({pan:false});m.fitBounds(L.latLngBounds([a,b]),{maxZoom:9,padding:[120,120],animate:false});}",[a,z])
    if geometry:p.wait_for_function(PAIR,arg=[target,geometry,a,z])
    q=None
    for _ in range(60):
      p.wait_for_function("()=>!window.__eighteenthSpatialHost.map._animatingZoom&&!window.__eighteenthSpatialHost.map._panAnim?._inProgress")
      one=p.evaluate(PIXEL,[target,a,z]);p.wait_for_timeout(100);two=p.evaluate(PIXEL,[target,a,z])
      if one and one==two:q=two;break
    assert q,(target,a,z,'topmost physical SVG pixel absent')
    return q
 def pointer(q):
    p.touchscreen.tap(q['x'],q['y']) if touch else p.mouse.click(q['x'],q['y'])
 def section(x):
    ss=x['section_id']
    p.locator(f'.major-story-article[data-story-id="{sid}"]').wait_for(state='visible')
    p.wait_for_function("s=>{const b=document.getElementById('dossierBody').getBoundingClientRect(),e=document.getElementById('story-section-'+s)?.getBoundingClientRect();return e&&e.top<=b.bottom&&e.bottom>b.top;}",arg=ss)
    assert all(t in p.locator('#story-section-'+ss).inner_text() for t in x['paragraphs'])
 try:
    ids={r['id'] for r in f['routes']}
    load(base,1845);before=p.evaluate("atlasStoryBridge.publicRouteAuditCatalog()")
    load(new,1845);after=restore_lr02_public_rows(p.evaluate("atlasStoryBridge.publicRouteAuditCatalog()"))
    assert p.evaluate("matchMedia('(pointer:coarse)').matches")==touch
    from joint_898_browser_expectations import checked_public_rows as joint_rows
    all_new=joint_rows(after,restore_lr02_catalog(ctx.request.get(new+'data/long-running-routes.json').json()))
    from gambia_browser_expectations import checked_public_rows as gambia_rows
    gambia_ids=gambia_rows(after,restore_lr02_catalog(ctx.request.get(new+'data/long-running-routes.json').json()))
    from ceylon_tea_browser_expectations import checked_public_rows as ceylon_rows
    ceylon_ids=ceylon_rows(after,restore_lr02_catalog(ctx.request.get(new+'data/long-running-routes.json').json()))
    from barbados_sugar_browser_expectations import checked_public_rows as bb_rows
    bb_ids=bb_rows(after,restore_lr02_catalog(ctx.request.get(new+'data/long-running-routes.json').json()))
    assert len(all_new-gambia_ids-ceylon_ids-bb_ids)==10 and (gambia_ids|ceylon_ids|bb_ids)<=all_new and ids<=all_new-gambia_ids-ceylon_ids-bb_ids
    assert [x for x in after if x['route']['id'] not in all_new]==before
    from australia_phosphate_browser_expectations import restore_article as restore_au, f as au
    phosphate_paths={t['path'] for t in au['articles']}
    assert phosphate_paths=={'data/stories/serial/e20-t083-banaba-phosphate-1900-1997.json','data/stories/serial/e20-t084-nauru-phosphate-1906-1994.json'}
    for path in ('data/stories/serial/e19-t02-liberated-africans-apprenticeship-1800-1875.json','data/stories/serial/e20-t083-banaba-phosphate-1900-1997.json','data/stories/serial/e20-t084-nauru-phosphate-1906-1994.json'):
      actual=ctx.request.get(new+path).json()
      expected=ctx.request.get(base+path).json()
      # The fixed Caribbean baseline already includes all five NZ lines.
      # Only the precisely registered LR87 increment is reversible here.
      assert (restore_au(actual) if path in phosphate_paths else actual)==expected,path
      print('PASS EXACT ORIGINAL ARTICLE',path,flush=True)
    from grenada_browser_expectations import checked_public_rows as grenada_rows
    from south_phosphate_browser_expectations import checked_public_rows as south_rows
    prior_catalog=ctx.request.get(base+'data/long-running-routes.json').json()
    current_catalog=restore_lr02_catalog(ctx.request.get(new+'data/long-running-routes.json').json())
    assert grenada_rows(before,prior_catalog)==grenada_rows(after,current_catalog)=={'LR75-SIERRA-LEONE-GRENADA','LR76-ST-HELENA-GRENADA'}
    assert south_rows(before,prior_catalog)==south_rows(after,current_catalog)=={'LR138-NAURU-LYTTELTON','LR138-NAURU-PORT-CHALMERS','LR138-BANABA-LYTTELTON'}
    catalog=restore_lr02_catalog(ctx.request.get(new+'data/long-running-routes.json').json())
    observed=[x for x in after if x['route']['id'] in ids]
    (out/f'editor139-caribbean-{os.environ["ATLAS_DEVICE"]}-actual-catalog.json').write_text(json.dumps(observed,ensure_ascii=False,indent=2))
    print('ACTUAL PUBLIC ROWS',[(x['route']['id'],x['year'],x['mode']) for x in observed],flush=True)
    assert checked_public_rows(after,catalog)==ids
    check_negative_controls(after,catalog)
    for path in ('data/historical-routes-batch04.json','data/historical-routes-batch08.json'):
      assert ctx.request.get(new+path).json()==ctx.request.get(base+path).json()
    for y in (1838,1839,1845,1846,1847,1848,1857,1858,1859,1860,1861,1862,1872,1873,1874):
      load(new,y)
      for mode in ('showYearEventsOnly','showRollingFourYears','showDecadeEventsToYear'):
        click('#'+mode)
        for r in f['routes']:
          rid=r['id'];n=int(y in r['valid_years'])
          for attr in ('data-route-id','data-route-visual-id'):assert p.locator(f'#map [{attr}="{rid}"]').count()==n,(rid,y,mode,attr)
          assert p.locator(f'#map [data-long-route-endpoint="{rid}"]').count()==n*2

    # Same physical frame: do not accept isolated hitboxes or intercepted clicks.
    # Each candidate must have its own topmost stroke pixel alongside the others.
    byid={r['id']:r for r in catalog['routes']}
    for path in ('data/historical-routes-batch04.json','data/historical-routes-batch08.json'):
      byid.update({r['id']:r for r in ctx.request.get(new+path).json()['routes']})
    cases=[
      (1838,['LR139-CALCUTTA-GUIANA','B08-1838-HESPERUS-CALCUTTA-DEMERARA'],[([9,-52],6),([17,89],6),([7,-50],5)]),
      (1845,['LR139-CALCUTTA-TRINIDAD','LR139-CALCUTTA-GUIANA','LR139-MADRAS-GUIANA','B04-1845-FUTTLE-ROZACK-CALCUTTA-TRINIDAD'],[([-26,-10],5),([-25,-10],4),([-31,3],5)]),
      (1858,['LR139-CALCUTTA-TRINIDAD','LR139-CALCUTTA-GUIANA','LR139-MADRAS-TRINIDAD'],[([-36,15],5),([-25,-10],5),([-32,0],4)]),
      (1860,['LR139-MADRAS-TRINIDAD','LR04-MADRAS','LR04-CALCUTTA'],[([-24,49],5),([-15,64],5),([-24,55],4)]),
    ]
    def frame():
      return p.evaluate("()=>{const m=window.__eighteenthSpatialHost.map,c=m.getCenter(),s=m.getSize();return {center:[c.lat,c.lng],zoom:m.getZoom(),size:[s.x,s.y]};}")
    def points_in_frame(targets):
      points={}
      for rid in targets:
        for seg in byid[rid]['segments']:
          for a,z in zip(seg,seg[1:]):
            q=p.evaluate(PIXEL,[rid,a,z])
            if q:
              points[rid]=q;break
          if rid in points:break
      return points
    def coexist_pixels(targets,view):
      map_ready()
      p.evaluate("([c,z])=>{const m=window.__eighteenthSpatialHost.map;m.invalidateSize({pan:false});m.setView(c,z,{animate:false});}",view)
      for _ in range(15):
        p.wait_for_function("()=>!window.__eighteenthSpatialHost.map._animatingZoom&&!window.__eighteenthSpatialHost.map._panAnim?._inProgress")
        before_frame=frame();a=points_in_frame(targets);p.wait_for_timeout(100);z=points_in_frame(targets);after_frame=frame()
        if before_frame==after_frame and a==z and len(z)==len(targets) and len({(v['x'],v['y']) for v in z.values()})==len(targets):
          return z,after_frame
      return None
    coexist=[]
    for y,targets,views in cases:
      load(new,y);click('#showYearEventsOnly')
      assert all(p.locator(f'#map [data-route-id="{rid}"]').count()==1 for rid in targets),(y,targets)
      chosen=None
      for view in views:
        if coexist_pixels(targets,view):
          chosen=view;break
      assert chosen,(y,targets,'no common stable physical frame')
      for rid in targets:
        load(new,y);click('#showYearEventsOnly')
        result=coexist_pixels(targets,chosen)
        assert result,(y,rid,'common frame lost')
        pixels,actual_frame=result
        assert points_in_frame(targets)==pixels,(y,rid,'physical hit changed before click')
        pointer(pixels[rid]);selected(rid,y)
        coexist.append({'year':y,'id':rid,'pixels':pixels,'frame':actual_frame})
        (out/f'editor139-caribbean-{os.environ["ATLAS_DEVICE"]}-coexist.json').write_text(json.dumps(coexist,indent=2))
        print('PASS COEXIST PHYSICAL',y,rid,pixels[rid],flush=True)
    events={'T03-6':(1838,'E19-GUI-1838-INDENTURE-ARRIVAL'),'T03-8':(1839,'E19-GUI-1839-INDENTURE-SUSPENSION'),'T03-9':(1845,'E19-MIG-TT-1845-ARRIVAL'),'T03-10':(1846,'E19-MIG-TT-1846-MASTERS')}
    logs=[]
    for r in f['routes']:
      rid=r['id'];pts=r['segments'][0]
      for l in r['story_links']:
        y=l['year'];ss=l['section_id'];x=next(v for v in f['deltas'] if v['section_id']==ss)
        load(new,y)
        for i in (0,len(pts)-2):
          q=physical(pts[i],pts[i+1],rid,r['segments']);pointer(q);selected(rid,y)
          assert p.locator(f'#map [data-long-route-endpoint="{rid}"]').count()==2
          click(f'[data-long-route-id="{rid}"][data-long-route-story="{sid}"][data-long-route-section="{ss}"]');section(x)
          params=parse_qs(urlparse(p.url).query);assert params.get('route')==[rid] and params.get('section')==[ss] and params.get('year')==[str(y)],params
          if i==0:
            p.reload(wait_until='domcontentloaded');section(x)
          click('.major-story-header [data-story-return]');selected(rid,y)
          logs.append({'route':rid,'year':y,'section':ss,'edge':i,'pointer':q})
          (out/f'editor139-caribbean-{os.environ["ATLAS_DEVICE"]}.json').write_text(json.dumps(logs,indent=2))
        ey,eid=events[ss];load(new,ey,'&story='+sid+'&event='+eid)
        p.locator(f'.major-story-article[data-story-id="{sid}"]').wait_for(state='visible')
        click('#story-section-'+ss+f' [data-long-route-jump="{rid}"]');selected(rid,y)
        click('[data-story-back]');section(x)
        p.screenshot(path=str(out/f'editor139-caribbean-{os.environ["ATLAS_DEVICE"]}-{rid}-{y}.png'))
        print('PASS BOTH DIRECTIONS',rid,ss,y,flush=True)
    (out/f'editor139-caribbean-{os.environ["ATLAS_DEVICE"]}.json').write_text(json.dumps(logs,indent=2))
 finally:
    try:ctx.close()
    finally:b.close()
