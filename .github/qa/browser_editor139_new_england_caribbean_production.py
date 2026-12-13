#!/usr/bin/env python3
"""Actual 95-route baseline and 98-route candidate, desktop mouse/simulated touch, no injected data."""
import json,os,copy
from pathlib import Path
from lr02_period_browser_compat import restore_catalog as restore_lr02_catalog, restore_public_rows as restore_lr02_public_rows
from urllib.parse import parse_qs,urlparse
from playwright.sync_api import sync_playwright
f=json.loads(Path('.github/qa/editor139-new-england-caribbean-evidence.json').read_text(encoding='utf8'))
routes={r['id']:r for r in f['routes']};ids=set(routes);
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
    el=p.locator(sel).first;el.tap() if touch else el.click()
 def point(q):
    p.touchscreen.tap(q['x'],q['y']) if touch else p.mouse.click(q['x'],q['y'])
 def load(url,y,tail=''):
    p.goto(url+'?year='+str(y)+tail,wait_until='domcontentloaded',timeout=90000)
    p.wait_for_function("y=>document.getElementById('workspace').dataset.atlasReady==='true'&&atlasStoryBridge.currentYear()===y",arg=y,timeout=90000)
 def selected(rid,y):
    p.wait_for_function("([id,y])=>atlasStoryBridge.selectedEventId()===id&&atlasStoryBridge.currentYear()===y",arg=[rid,y])
 def article(r):
    l=r['story_links'][0];return next(t for t in f['articles'] if t['story_id']==l['story_id'])
 def section(r):
    t=article(r);sid=t['story_id'];s=t['deltas'][0]['section_id']
    p.locator(f'.major-story-article[data-story-id="{sid}"]').wait_for(state='visible')
    p.wait_for_function("s=>{const b=document.getElementById('dossierBody').getBoundingClientRect(),e=document.getElementById('story-section-'+s)?.getBoundingClientRect();return e&&e.top<=b.bottom&&e.bottom>b.top;}",arg=s)
    assert all(para in p.locator('#story-section-'+s).inner_text() for para in t['deltas'][0]['paragraphs'])
 def entry(url,r):
    t=article(r);e=t['origin_entry'];sid=t['story_id'];load(url,e['year'])
    click('#eventList [data-eid="'+e['event']+'"]');selected(e['event'],e['year'])
    click('#dossierBody [data-story-open="'+sid+'"]')
    p.locator(f'.major-story-article[data-story-id="{sid}"]').wait_for(state='visible')
 def return_event(r):
    e=article(r)['origin_entry'];click('.major-story-header [data-story-return]');selected(e['event'],e['year'])
 def map_ready():
    if p.locator('#resetDossier').is_visible():click('#resetDossier')
    p.wait_for_function("()=>!document.querySelector('.map-stage').inert")
 def settle():
    p.wait_for_function("()=>!window.__eighteenthSpatialHost.map._animatingZoom&&!window.__eighteenthSpatialHost.map._panAnim?._inProgress")
 def pixel(r,a,z):
    q=p.evaluate(PIXEL,[r['id'],a,z])
    return q if q and p.evaluate(PAIR,[r['id'],r['segments'],a,z]) else None
 def stable(rs,center,zoom,side=None):
    map_ready()
    if not touch:p.mouse.move(5,5)
    p.evaluate("([c,z])=>{const m=window.__eighteenthSpatialHost.map;m.invalidateSize({pan:false});m.setView(c,z,{animate:false});}",[center,zoom])
    def hits():
      ans=[]
      for r in rs:
        pts=r['segments'][0];edges=list(zip(pts,pts[1:]))
        if side is not None:edges=[edges[0 if side==0 else -1]]
        q=None
        for a,z in edges:
          q=pixel(r,a,z)
          if q:break
        ans.append(q)
      return ans
    for _ in range(30):
      settle();q=hits();p.wait_for_timeout(100)
      if all(q) and len({(v['x'],v['y']) for v in q})==len(q) and q==hits():return q
    return None
 def archive(r,y):
    selected(r['id'],y)
    assert p.locator(f'#map [data-long-route-endpoint="{r["id"]}"]').count()==2
    if r['id'] not in ids:return
    detail=p.locator('#dossierBody details.source-details').filter(has=p.locator('summary',has_text='同期记录'))
    assert detail.count()==1
    if not detail.evaluate('e=>e.open'):
      el=detail.locator('summary');el.tap() if touch else el.click()
    rows=detail.locator('li').all_text_contents()
    assert len(rows)==len(r['annual_records'])
    for o,row in zip(r['annual_records'],rows):
      assert str(o['year'])+'年' in row and o['source_id'] in row,row
      if o['kind']=='trade_confirmed':assert o['value'] is None and o['unit'] in row and 'null' not in row,row
      elif o['kind']=='port_arrivals':assert str(o['value'])+'条到港记录' in row,row
      else:assert str(o['value'])+' '+o['unit'] in row,row
 def route_story(r,y,refresh=False):
    rid=r['id'];l=r['story_links'][0];s=l['section_id'];sid=l['story_id']
    click(f'[data-long-route-id="{rid}"][data-long-route-story="{sid}"][data-long-route-section="{s}"]');section(r)
    q=parse_qs(urlparse(p.url).query);assert q.get('route')==[rid] and q.get('section')==[s] and q.get('year')==[str(y)],q
    if refresh:p.reload(wait_until='domcontentloaded');section(r)
    click('.major-story-header [data-story-return]');selected(rid,y)
 def same_view(y,rs):
    load(new,y);click('#showYearEventsOnly')
    for zoom in (5,6,4,7,3):
      q=stable(rs,[28,-69],zoom)
      if q:break
    else:raise AssertionError(('no separately selectable topmost physical pixels',y,[r['id'] for r in rs]))
    for i,r in enumerate(rs):
      q=stable(rs,[28,-69],zoom);assert q
      point(q[i]);archive(r,y)
    p.screenshot(path=str(out/f'editor139-new-england-{os.environ["ATLAS_DEVICE"]}-{y}-same-view.png'))
    print('PASS SAME VIEW DISTINCT NATIVE CLICKS',y,[r['id'] for r in rs],flush=True)
 try:
    from new_england_caribbean_browser_expectations import restore_article,checked_public_rows
    oldcat=ctx.request.get(base+f['catalog_path']).json();live=restore_lr02_catalog(ctx.request.get(new+f['catalog_path']).json())
    import lr26_indigo_browser_expectations as indigo
    live_raw=live;live=indigo.restore_catalog(live_raw)
    assert len(oldcat['routes'])==95 and len(live['routes'])==98
    assert len(oldcat['sources'])==292 and len(live['sources'])==297
    assert live['routes']==oldcat['routes']+f['routes'] and live['sources']==oldcat['sources']+f['sources']
    assert ctx.request.get(new+'data/stories/serial/index.json').json()==ctx.request.get(base+'data/stories/serial/index.json').json()
    for t in f['articles']:assert restore_article(ctx.request.get(new+t['path']).json())==ctx.request.get(base+t['path']).json()
    for r in routes.values():
      entry(base,r);assert p.locator(f'[data-long-route-jump="{r["id"]}"]').count()==0;return_event(r)
      entry(new,r);return_event(r)
    load(base,1686);before=p.evaluate("atlasStoryBridge.publicRouteAuditCatalog()")
    load(new,1686);after=restore_lr02_public_rows(p.evaluate("atlasStoryBridge.publicRouteAuditCatalog()"))
    assert p.evaluate("matchMedia('(pointer:coarse)').matches")==touch
    extra=indigo.checked_public_rows(after,live_raw);after=[q for q in after if q['route']['id'] not in extra]
    assert checked_public_rows(after,live)==ids
    assert [q for q in after if q['route']['id'] not in ids]==before
    for y in (1660,1661,1662,1673,1674,1675,1685,1686,1687,1688,1689):
      load(new,y)
      for mode in ('showYearEventsOnly','showRollingFourYears','showDecadeEventsToYear'):
        click('#'+mode)
        for r in f['routes']:
          ex=int(y in r['valid_years']);rid=r['id']
          for attr in ('data-route-id','data-route-visual-id'):assert p.locator(f'#map [{attr}="{rid}"]').count()==ex,(y,mode,rid,attr)
          assert p.locator(f'#map [data-long-route-endpoint="{rid}"]').count()==2*ex
    for y in (1686,1688):same_view(y,[r for r in f['routes'] if y in r['valid_years']])
    for r in routes.values():
      rid=r['id'];l=r['story_links'][0];s=l['section_id']
      for y in r['valid_years']:
        load(new,y)
        for side in (0,1):
          pts=r['segments'][0];a,z=(pts[:2] if side==0 else pts[-2:]);center=[(a[0]+z[0])/2,(a[1]+z[1])/2]
          for zoom in (5,6,4,7,3):
            q=stable([r],center,zoom,side)
            if q:break
          else:raise AssertionError(('missing shore pixel',rid,y,side))
          point(q[0]);archive(r,y)
          p.screenshot(path=str(out/f'editor139-new-england-{os.environ["ATLAS_DEVICE"]}-{rid}-{y}-{side}.png'))
        route_story(r,y,True)
      entry(new,r);click(f'#story-section-{s} [data-long-route-jump="{rid}"]');archive(r,l['year'])
      click('[data-story-back]');section(r);return_event(r)
      print('PASS BOTH SHORES, ALL EVIDENCED YEARS, ARTICLE ROUND TRIP AND REFRESH',rid,flush=True)
    print('PASS three LR41–43 routes',os.environ['ATLAS_DEVICE'],flush=True)
 finally:
    ctx.close();b.close()
