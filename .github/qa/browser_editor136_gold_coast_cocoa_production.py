import json,os
from pathlib import Path
from lr02_period_browser_compat import restore_catalog as restore_lr02_catalog, restore_public_rows as restore_lr02_public_rows
from urllib.parse import parse_qs,urlparse
from playwright.sync_api import sync_playwright
f=json.loads(Path('.github/qa/editor136-gold-coast-cocoa-evidence.json').read_text())
sid=f['routes'][0]['story_links'][0]['story_id'];ss=f['section_id'];ids=f['route_ids']
base='http://127.0.0.1:8766/';new='http://127.0.0.1:8765/'
out=Path('browser-smoke-results');out.mkdir(exist_ok=True)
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
 def selected(rid,y):
    p.wait_for_function("([id,y])=>atlasStoryBridge.selectedEventId()===id&&atlasStoryBridge.currentYear()===y",arg=[rid,y])
    assert p.locator(f'#map [data-route-id="{rid}"]').count()==1
 def section():
    p.locator(f'.major-story-article[data-story-id="{sid}"]').wait_for(state='visible')
    p.wait_for_function("s=>{const b=document.getElementById('dossierBody').getBoundingClientRect(),e=document.getElementById('story-section-'+s)?.getBoundingClientRect();return e&&e.top<=b.bottom&&e.bottom>b.top;}",arg=ss)
    assert all(t in p.locator('#story-section-'+ss).inner_text() for t in f['paragraphs'])
 def hit(r,i,y):
    rid=r['id'];a,z=r['segments'][0][i:i+2]
    if p.locator('#resetDossier').is_visible():click('#resetDossier')
    p.wait_for_function("()=>!document.querySelector('.map-stage').inert")
    p.evaluate("([a,b])=>{const m=window.__eighteenthSpatialHost.map;m.invalidateSize({pan:false});m.fitBounds(L.latLngBounds([a,b]),{maxZoom:9,padding:[120,120],animate:false});}",[a,z])
    p.wait_for_function(PAIR,arg=[rid,r['segments'],a,z])
    q=None
    for _ in range(60):
      p.wait_for_function("()=>!window.__eighteenthSpatialHost.map._animatingZoom&&!window.__eighteenthSpatialHost.map._panAnim?._inProgress")
      one=p.evaluate(PIXEL,[rid,a,z]);p.wait_for_timeout(100);two=p.evaluate(PIXEL,[rid,a,z])
      if one and one==two:q=two;break
    assert q,(rid,i,y,'physical topmost SVG pixel absent')
    p.touchscreen.tap(q['x'],q['y']) if touch else p.mouse.click(q['x'],q['y'])
    selected(rid,y)
    assert p.locator(f'#map [data-long-route-endpoint="{rid}"]').count()==2
    rows=p.locator('#dossierBody details.source-details').filter(has=p.locator('summary',has_text='同期记录')).locator('li').all_text_contents()
    assert len(rows)==4 and all(str(o['year'])+'年 · '+str(o['value'])+' '+o['unit'] in row and o['source_id'] in row and o['locator'] in row for o,row in zip(r['annual_records'],rows)),rows
    click(f'[data-long-route-id="{rid}"][data-long-route-story="{sid}"][data-long-route-section="{ss}"]')
    section();qurl=parse_qs(urlparse(p.url).query)
    assert qurl.get('route')==[rid] and qurl.get('section')==[ss] and qurl.get('year')==[str(y)],qurl
    click('.major-story-header [data-story-return]');selected(rid,y)
    return q
 try:
    load(base,1929);before=p.evaluate("atlasStoryBridge.publicRouteAuditCatalog()")
    load(new,1929);after=restore_lr02_public_rows(p.evaluate("atlasStoryBridge.publicRouteAuditCatalog()"))
    assert p.evaluate("matchMedia('(pointer:coarse)').matches")==touch
    from gold_coast_cocoa_browser_expectations import checked_public_rows
    live=restore_lr02_catalog(ctx.request.get(new+'data/long-running-routes.json').json())
    assert checked_public_rows(after,live)==set(ids)
    from joint_898_browser_expectations import checked_public_rows as joint_rows
    all_new=joint_rows(after,live)
    from gambia_browser_expectations import checked_public_rows as gambia_rows
    gambia_ids=gambia_rows(after,live)
    from ceylon_tea_browser_expectations import checked_public_rows as ceylon_rows
    ceylon_ids=ceylon_rows(after,live)
    from barbados_sugar_browser_expectations import checked_public_rows as bb_rows
    bb_ids=bb_rows(after,live)
    assert len(all_new-gambia_ids-ceylon_ids-bb_ids)==10 and (gambia_ids|ceylon_ids|bb_ids)<=all_new and set(ids)<=all_new-gambia_ids-ceylon_ids-bb_ids
    assert [x for x in after if x['route']['id'] not in all_new]==before
    from south_phosphate_browser_expectations import checked_public_rows as south_rows, f as south
    old_catalog=ctx.request.get(base+'data/long-running-routes.json').json()
    assert south_rows(before,old_catalog)==set(south['route_ids'])
    assert south_rows(after,live)==set(south['route_ids'])
    assert ctx.request.get(new+'data/historical-routes-batch05.json').json()==ctx.request.get(base+'data/historical-routes-batch05.json').json()
    assert ctx.request.get(new+f['article_file']).json()==json.loads(Path(f['article_file']).read_text())
    for y in (1926,1927,1928,1929,1930,1931):
      load(new,y)
      for mode in ('showYearEventsOnly','showRollingFourYears','showDecadeEventsToYear'):
        click('#'+mode)
        for r in f['routes']+south['routes']:
          rid=r['id'];expected=int(y in r['valid_years'])
          for attr in ('data-route-id','data-route-visual-id'):
            assert p.locator(f'#map [{attr}="{rid}"]').count()==expected,(rid,y,mode,attr)
          assert p.locator(f'#map [data-long-route-endpoint="{rid}"]').count()==expected*2
    # Four distinct topmost route pixels in the same unchanged camera frame.
    coexist=[]
    def map_ready():
      if p.locator('#resetDossier').is_visible():click('#resetDossier')
      p.wait_for_function("()=>!document.querySelector('.map-stage').inert")
    def frame():
      return p.evaluate("()=>{const m=window.__eighteenthSpatialHost.map,c=m.getCenter(),s=m.getSize(),b=m.getContainer().getBoundingClientRect();return {year:atlasStoryBridge.currentYear(),center:[c.lat,c.lng],zoom:m.getZoom(),size:[s.x,s.y],rect:[b.x,b.y,b.width,b.height]};}")
    def pair_pixels():
      hits=[]
      for route in f['routes']:
        found=None
        pts=route['segments'][0]
        for a,z in reversed(list(zip(pts,pts[1:]))):
          found=p.evaluate(PIXEL,[route['id'],a,z])
          if found and p.evaluate(PAIR,[route['id'],route['segments'],a,z]):break
          found=None
        hits.append(found)
      return hits
    def physical_pair(y):
      map_ready()
      p.evaluate("pts=>{const m=window.__eighteenthSpatialHost.map;m.invalidateSize({pan:false});m.fitBounds(L.latLngBounds(pts),{padding:[100,100],animate:false,maxZoom:6});}",[pt for r in f['routes'] for pt in r['segments'][0]])
      for _ in range(60):
        p.wait_for_function("()=>!window.__eighteenthSpatialHost.map._animatingZoom&&!window.__eighteenthSpatialHost.map._panAnim?._inProgress")
        a=pair_pixels();fa=frame();p.wait_for_timeout(100);bb=pair_pixels();fb=frame()
        if all(a) and a==bb and len({(q['x'],q['y']) for q in a})==len(ids) and fa==fb and fa['year']==y:return bb,fb
      raise AssertionError((y,'four same-frame distinct topmost pixels absent'))
    for y in (1927,1930):
      load(new,y)
      for idx,r in enumerate(f['routes']):
        rid=r['id'];q,fr=physical_pair(y);pos=q[idx]
        assert frame()==fr and pair_pixels()==q
        for other in ids:
          assert p.locator(f'#map [data-route-id="{other}"]').count()==1
          assert p.locator(f'#map [data-long-route-endpoint="{other}"]').count()==2
        p.screenshot(path=str(out/f'editor136-gold-coast-cocoa-coexist-{os.environ["ATLAS_DEVICE"]}-{y}-{rid}.png'))
        p.touchscreen.tap(pos['x'],pos['y']) if touch else p.mouse.click(pos['x'],pos['y'])
        selected(rid,y)
        click(f'[data-long-route-id="{rid}"][data-long-route-story="{sid}"][data-long-route-section="{ss}"]')
        section();query=parse_qs(urlparse(p.url).query)
        assert query.get('route')==[rid] and query.get('section')==[ss] and query.get('year')==[str(y)],query
        p.reload(wait_until='domcontentloaded');section()
        click('.major-story-header [data-story-return]');selected(rid,y)
        coexist.append(dict(year=y,route=rid,frame=fr,simultaneous_pixels=q,return_section=ss))
        print('PASS PHYSICAL COEXISTENCE RETURN',y,rid,flush=True)
    (out/f'editor136-gold-coast-cocoa-coexist-{os.environ["ATLAS_DEVICE"]}.json').write_text(json.dumps(coexist,indent=2))
    logs=[]
    for r in f['routes']:
      rid=r['id']
      for y in r['valid_years']:
        load(new,y)
        edges=range(len(r['segments'][0])-1) if y==r['year'] else (0,len(r['segments'][0])-2)
        for i in edges:logs.append(dict(route=rid,year=y,edge=i,pointer=hit(r,i,y)))
        p.screenshot(path=str(out/f'editor136-gold-coast-cocoa-{os.environ["ATLAS_DEVICE"]}-{rid}-{y}.png'))
      load(new,1946,'&story='+sid+'&event=E20-T052-CONST46')
      p.locator(f'.major-story-article[data-story-id="{sid}"]').wait_for(state='visible')
      click(f'#story-section-{ss} [data-long-route-jump="{rid}"]');selected(rid,r['year'])
      click('[data-story-back]');section()
      print('PASS BOTH DIRECTIONS',rid,flush=True)
    (out/f'editor136-gold-coast-cocoa-{os.environ["ATLAS_DEVICE"]}.json').write_text(json.dumps(logs,indent=2))
 finally:
    try:ctx.close()
    finally:b.close()
