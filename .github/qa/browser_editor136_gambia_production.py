#!/usr/bin/env python3
"""Real HTTP browser: both directions, native mouse/touch, exact regional geometry and original catalog."""
import json,os,hashlib,re
from pathlib import Path
from urllib.parse import parse_qs,urlparse
from playwright.sync_api import sync_playwright
f=json.loads(Path('.github/qa/editor136-gambia-evidence.json').read_text(encoding='utf8'));routes=f['routes'];ids=f['route_ids'];sid=routes[0]['story_links'][0]['story_id']
prose_raw=Path('.github/qa/editor133-gambia-prose.json').read_bytes()
assert hashlib.sha1(b'blob '+str(len(prose_raw)).encode()+b'\0'+prose_raw).hexdigest()=='b242d0e04c68cbe3d4848acf3832e416599940af'
prose=json.loads(prose_raw)
article_raw=Path(prose['path']).read_bytes()
assert hashlib.sha1(b'blob '+str(len(article_raw)).encode()+b'\0'+article_raw).hexdigest()==prose['after_blob']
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
    # Preserve the original full-edge hit check first. If a neighbouring
    # 22px hit stroke masks the sampled positions, inspect the SAME edge
    # at legal closer zooms. Do not alter layers, hit order or route geometry.
    for _ in range(10):
      settle()
      one=p.evaluate(PIXEL,[target,a,z]);fa=frame();p.wait_for_timeout(100);two=p.evaluate(PIXEL,[target,a,z]);fb=frame()
      if one and one==two and fa==fb:return two
    initial=frame();attempts=[]
    cap=p.evaluate("()=>window.__eighteenthSpatialHost.map.getMaxZoom()")
    levels=sorted(set(min(cap,k) for k in (initial['zoom']+1,initial['zoom']+3,initial['zoom']+5,initial['zoom']+7,cap)))
    for level in levels:
      if level<=initial['zoom']:continue
      for fraction in (.5,.8,.2,.65,.35,.92,.08):
        # Project in the map's own CRS, then inspect a short window inside
        # the exact original segment. Its midpoint is visible even when
        # the whole edge is wider than the viewport.
        sub=p.evaluate("""([a,b,zoom,f])=>{const m=window.__eighteenthSpatialHost.map,x=m.project(a,zoom),y=m.project(b,zoom),dist=x.distanceTo(y);const w=Math.min(.075,180/Math.max(dist,1),f/2,(1-f)/2);const pos=t=>m.unproject([x.x+(y.x-x.x)*t,x.y+(y.y-x.y)*t],zoom);m.invalidateSize({pan:false});m.setView(pos(f),zoom,{animate:false});return [pos(f-w),pos(f+w)].map(q=>[q.lat,q.lng]);}""",[a,z,level,fraction])
        u,v=sub
        for _ in range(6):
          settle()
          # PAIR still checks exact whole-route geometry, hit/visual SVG
          # equality, dashed rendering and this visible subedge midpoint.
          if geometry and not p.evaluate(PAIR,[target,geometry,u,v]):
            p.wait_for_timeout(100);continue
          one=p.evaluate(PIXEL,[target,u,v]);fa=frame();p.wait_for_timeout(100);two=p.evaluate(PIXEL,[target,u,v]);fb=frame()
          if one and one==two and fa==fb:
            print('PASS SAME EDGE CLOSER PHYSICAL PIXEL',target,a,z,'zoom',fb['zoom'],'fraction',fraction,flush=True)
            return two
        attempts.append(dict(zoom=level,fraction=fraction,frame=frame()))
    p.screenshot(path=str(out/f'editor136-gambia-{os.environ["ATLAS_DEVICE"]}-{target}-edge-failure.png'))
    raise AssertionError((target,a,z,'topmost physical SVG pixel absent at all legal zoom probes',initial,attempts))
 def pointer(q):
    p.touchscreen.tap(q['x'],q['y']) if touch else p.mouse.click(q['x'],q['y'])

 def section(ss):
    p.locator(f'.major-story-article[data-story-id="{sid}"]').wait_for(state='visible')
    p.wait_for_function("s=>{const b=document.getElementById('dossierBody').getBoundingClientRect(),e=document.getElementById('story-section-'+s)?.getBoundingClientRect();return e&&e.top<=b.bottom&&e.bottom>b.top;}",arg=ss)
    x=next(v for v in f['deltas'] if v['section_id']==ss)
    q=next(v for v in prose['sections'] if v['id']==ss)
    assert all(t in q['before']['paragraphs'] for t in x['paragraphs'])
    body=p.locator('#story-section-'+ss)
    rows=body.locator(':scope > p').evaluate_all(r"""paragraphs=>paragraphs.map(p=>{const buttons=[...p.querySelectorAll('button[data-story-event]')].map(b=>{const label=b.title,id=b.dataset.storyEvent,ev=window.atlasStoryBridge.eventById(id),critical=/\d[\d,.]*\s*(?:名|人|艘|吨|镑|英镑|英里|亩|英亩|%|％)/.test(label),short=ev&&label.length>22&&!critical?(window.HistoryHeadlines?.eventTitle?.(ev)||ev.name||''):label;return {id,label,visible:b.textContent,expected:short};});const clone=p.cloneNode(true);for(const b of clone.querySelectorAll('button[data-story-event]'))b.replaceWith(document.createTextNode(b.title));return {text:clone.textContent,buttons};})""")
    assert len(rows)==len(q['after']['paragraphs'])
    for row,text in zip(rows,q['after']['paragraphs']):
      expected=re.sub(r'\[\[[^|]+\|([^\]]+)\]\]',r'\1',text)
      assert row['text']==expected,(ss,expected,row)
      assert [(b['id'],b['label']) for b in row['buttons']]==re.findall(r'\[\[([^|]+)\|([^\]]+)\]\]',text)
      assert all(b['visible'] and b['visible']==b['expected'] for b in row['buttons']),row
 def archive(r,y):
    rid=r['id'];selected(rid,y)
    assert p.locator(f'#map [data-long-route-endpoint="{rid}"]').count()==2
    detail=p.locator('#dossierBody details.source-details').filter(has=p.locator('summary',has_text='同期记录'))
    assert detail.count()==1
    if not detail.evaluate('e=>e.open'):
      e=detail.locator('summary');e.tap() if touch else e.click()
    assert detail.evaluate('e=>e.open')
    rows=detail.locator('li').all_text_contents()
    assert len(rows)==len(r['annual_records']) and all(str(o['year'])+'年 · '+str(o['value'])+' '+o['unit'] in row and o['source_id'] in row for o,row in zip(r['annual_records'],rows)),rows
    assert all(o['locator'] in row for o,row in zip(r['annual_records'],rows)),rows
 def story_return(r,y,ss,reload=False):
    rid=r['id'];click(f'[data-long-route-id="{rid}"][data-long-route-story="{sid}"][data-long-route-section="{ss}"]')
    section(ss);q=parse_qs(urlparse(p.url).query)
    assert q.get('route')==[rid] and q.get('section')==[ss] and q.get('year')==[str(y)],q
    if reload:p.reload(wait_until='domcontentloaded');section(ss)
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
    load(base,1931);before=p.evaluate("atlasStoryBridge.publicRouteAuditCatalog()")
    load(new,1931);after=p.evaluate("atlasStoryBridge.publicRouteAuditCatalog()")
    from gambia_browser_expectations import checked_public_rows
    live=ctx.request.get(new+'data/long-running-routes.json').json()
    assert p.evaluate("matchMedia('(pointer:coarse)').matches")==touch
    from barbados_sugar_browser_expectations import checked_public_rows as bb_rows, restore_catalog
    bb_ids=bb_rows(after,live)
    after=[x for x in after if x['route']['id'] not in bb_ids]
    live=restore_catalog(live)
    assert checked_public_rows(after,live)==set(ids)
    from ceylon_tea_browser_expectations import checked_public_rows as ceylon_rows, f as ceylon
    ceylon_ids=ceylon_rows(after,live)
    assert [x for x in after if x['route']['id'] not in set(ids)|ceylon_ids]==before
    oldcat=ctx.request.get(base+'data/long-running-routes.json').json()
    assert len(oldcat['routes'])==37 and len([r for r in live['routes'] if r['id'] not in ceylon_ids])==43
    assert [r for r in live['routes'] if r['id'] not in set(ids)|ceylon_ids]==oldcat['routes']
    assert [s for s in live['sources'] if s['id'] not in {q['id'] for q in f['sources']}|{q['id'] for q in ceylon['sources']}]==oldcat['sources']
    assert ctx.request.get(new+f['article_file']).json()==json.loads(Path(f['article_file']).read_text())
    for oldfile in ('data/stories/serial/index.json','data/historical-routes-batch05.json','data/stories/serial/e20-t052-gold-coast-mining-cocoa-1902-1957.json'):
      from zanzibar_browser_expectations import restore_manifest
      actual=ctx.request.get(new+oldfile).json()
      assert (restore_manifest(actual) if oldfile=='data/stories/serial/index.json' else actual)==ctx.request.get(base+oldfile).json()
    for y in range(1930,1938):
      load(new,y)
      for mode in ('showYearEventsOnly','showRollingFourYears','showDecadeEventsToYear'):
        click('#'+mode)
        for r in routes:
          rid=r['id'];expected=int(y in r['valid_years'])
          for attr in ('data-route-id','data-route-visual-id'):assert p.locator(f'#map [{attr}="{rid}"]').count()==expected,(y,mode,attr,rid)
          assert p.locator(f'#map [data-long-route-endpoint="{rid}"]').count()==expected*2
    coexist=[];logs=[]
    # No year has all six routes: verify every actually active subset, with
    # independently topmost physical pixels in one stable camera frame.
    for y,count in ((1931,4),(1932,3),(1934,5),(1936,5)):
      active=[r for r in routes if y in r['valid_years']]
      assert len(active)==count
      load(new,y)
      for i,r in enumerate(active):
        hits,fr=simultaneous(active,y)
        for other in active:
          assert p.locator(f'#map [data-route-id="{other["id"]}"]').count()==1
          assert p.locator(f'#map [data-long-route-endpoint="{other["id"]}"]').count()==2
        assert frame()==fr
        pointer(hits[i]);archive(r,y)
        story_return(r,y,'e20-t054-1',True)
        story_return(r,y,'e20-t054-5',True)
        coexist.append(dict(year=y,id=r['id'],pixels=hits,frame=fr))
        print('PASS PHYSICAL COEXISTENCE BOTH SECTIONS',y,r['id'],flush=True)
    for r in routes:
      rid=r['id'];pts=r['segments'][0]
      for y in r['valid_years']:
        load(new,y)
        edges=range(len(pts)-1) if y==r['year'] else (0,len(pts)-2)
        for i in edges:
          u,v=pts[i:i+2];q=physical(u,v,rid,r['segments']);pointer(q);archive(r,y)
          story_return(r,y,'e20-t054-1',i==0)
          logs.append(dict(route=rid,year=y,edge=i,pointer=q))
        p.screenshot(path=str(out/f'editor136-gambia-{os.environ["ATLAS_DEVICE"]}-{rid}-{y}.png'))
      for ss,origin,event in [('e20-t054-1',1900,'E20-T054-TRADE00'),('e20-t054-5',1931,'E20-T054-COOP31')]:
        load(new,origin,'&story='+sid+'&event='+event)
        p.locator(f'.major-story-article[data-story-id="{sid}"]').wait_for(state='visible')
        click('#story-section-'+ss+f' [data-long-route-jump="{rid}"]');selected(rid,r['year'])
        click('[data-story-back]');section(ss)
        print('PASS BOTH DIRECTIONS',rid,ss,flush=True)
    (out/f'editor136-gambia-{os.environ["ATLAS_DEVICE"]}.json').write_text(json.dumps(dict(edges=logs,coexist=coexist),indent=2))
    print('PASS real mouse/touch, six routes in their exact active subsets, 17 archive measures, both sections and refresh',flush=True)
 finally:
    try:ctx.close()
    finally:b.close()
