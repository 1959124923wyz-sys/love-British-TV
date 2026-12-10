#!/usr/bin/env python3
"""Actual 81-route baseline versus 85-route candidate. Native desktop mouse/touch."""
import json,os
from canada_sugar_browser_expectations import restore_article,checked_public_rows
from pathlib import Path
from urllib.parse import parse_qs,urlparse
from playwright.sync_api import sync_playwright
f=json.loads(Path('.github/qa/editor143-canada-sugar-evidence.json').read_text(encoding='utf8'))
routes=f['routes'];ids=set(f['route_ids']);entries={v['story_id']:v for v in f['origin_entries']}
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
 def pointer(q):
    p.touchscreen.tap(q['x'],q['y']) if touch else p.mouse.click(q['x'],q['y'])
 def load(url,y,tail=''):
    p.goto(url+'?year='+str(y)+tail,wait_until='domcontentloaded',timeout=90000)
    p.wait_for_function("y=>document.getElementById('workspace').dataset.atlasReady==='true'&&atlasStoryBridge.currentYear()===y",arg=y,timeout=90000)
 def selected(rid,y):
    p.wait_for_function("([id,y])=>atlasStoryBridge.selectedEventId()===id&&atlasStoryBridge.currentYear()===y",arg=[rid,y])
 def map_ready():
    if p.locator('#resetDossier').is_visible():click('#resetDossier')
    p.wait_for_function("()=>!document.querySelector('.map-stage').inert")
 def frame():
    return p.evaluate("()=>{const m=window.__eighteenthSpatialHost.map,c=m.getCenter(),s=m.getSize();return {center:[c.lat,c.lng],zoom:m.getZoom(),size:[s.x,s.y],year:atlasStoryBridge.currentYear()}}")
 def stable(targets,center,zoom):
    map_ready()
    if not touch:p.mouse.move(5,5)
    p.evaluate("([c,z])=>{const m=window.__eighteenthSpatialHost.map;m.invalidateSize({pan:false});m.setView(c,z,{animate:false});}",[center,zoom])
    def hits():return [p.evaluate(PIXEL,[r['id'],a,z]) for r,a,z in targets]
    for _ in range(30):
      p.wait_for_function("()=>!window.__eighteenthSpatialHost.map._animatingZoom&&!window.__eighteenthSpatialHost.map._panAnim?._inProgress")
      a=hits();fa=frame();p.wait_for_timeout(100);b=hits();fb=frame()
      if all(a) and a==b and fa==fb and len({(v['x'],v['y']) for v in a})==len(a) and all(p.evaluate(PAIR,[r['id'],r['segments'],x,z]) for r,x,z in targets):return a,fb
    return None
 def hit(r,y,side):
    a,z=(r['segments'][0][:2] if side==0 else r['segments'][0][-2:]);center=[(a[0]+z[0])/2,(a[1]+z[1])/2]
    for zoom in (5,6,4,3,7):
      q=stable([(r,a,z)],center,zoom)
      if q:
        pointer(q[0][0]);selected(r['id'],y);return q[0][0]
    raise AssertionError(('no native shore pixel',r['id'],y,side))
 def section(l):
    sid,s=l['story_id'],l['section_id']
    p.locator(f'.major-story-article[data-story-id="{sid}"]').wait_for(state='visible')
    p.wait_for_function("s=>{const b=document.getElementById('dossierBody').getBoundingClientRect(),e=document.getElementById('story-section-'+s)?.getBoundingClientRect();return e&&e.top<=b.bottom&&e.bottom>b.top;}",arg=s)
    text=p.locator('#story-section-'+s).inner_text()
    for para in next(v for a in f['articles'] for v in a['deltas'] if v['section_id']==s)['paragraphs']:assert para in text,(s,text)
 def entry(url,sid):
    e=entries[sid];load(url,e['year']);click('#eventList [data-eid="'+e['event']+'"]');selected(e['event'],e['year'])
    click('#dossierBody [data-story-open="'+sid+'"]');p.locator(f'.major-story-article[data-story-id="{sid}"]').wait_for(state='visible')
 def return_event(sid):
    e=entries[sid];click('.major-story-header [data-story-return]');selected(e['event'],e['year'])
 def archive(r,y):
    rid=r['id'];selected(rid,y);assert p.locator(f'#map [data-long-route-endpoint="{rid}"]').count()==2
    detail=p.locator('#dossierBody details.source-details').filter(has=p.locator('summary',has_text='同期记录'));assert detail.count()==1
    if not detail.evaluate('e=>e.open'):
      el=detail.locator('summary');el.tap() if touch else el.click()
    rows=detail.locator('li').all_text_contents();assert len(rows)==len(r['annual_records'])
    for o,row in zip(r['annual_records'],rows):assert str(o['year'])+'年' in row and str(o['value']) in row and o['unit'] in row and o['source_id'] in row,row
 def route_story(r,y,l):
    rid=r['id'];sid=l['story_id'];s=l['section_id']
    click(f'[data-long-route-id="{rid}"][data-long-route-story="{sid}"][data-long-route-section="{s}"]');section(l)
    q=parse_qs(urlparse(p.url).query);assert q.get('route')==[rid] and q.get('section')==[s] and q.get('year')==[str(y)],q
    p.reload(wait_until='domcontentloaded');section(l);click('.major-story-header [data-story-return]');selected(rid,y)
 def same_view(y):
    load(new,y);click('#showYearEventsOnly')
    # One unchanged viewport, each of the four original regional corridor strokes
    # must have a distinct topmost real hit pixel. No layer disabling.
    targets=[(r,*r['segments'][0][i:i+2]) for r,i in zip(routes,(2,2,4,2))]
    for zoom in (5,4,6,3):
      q=stable(targets,[27,-61],zoom)
      if q:break
    else:raise AssertionError(('no stable four-route view',y))
    hits,fr=q
    assert len(hits)==4 and len({(x['x'],x['y']) for x in hits})==4
    p.screenshot(path=str(out/f'editor143-canada-sugar-{os.environ["ATLAS_DEVICE"]}-{y}-four.png'))
    for i,r in enumerate(routes):
      again=stable(targets,[27,-61],zoom);assert again and again[0]==hits,(again,q)
      af=again[1];assert all(af[k]==fr[k] for k in ('zoom','size','year')),(af,fr)
      assert p.evaluate("([a,b,z])=>{const m=window.__eighteenthSpatialHost.map;return m.project(a,z).distanceTo(m.project(b,z))<=1}",[af['center'],fr['center'],fr['zoom']]),(af,fr)
      for other in routes:
        assert p.locator(f'#map [data-route-id="{other["id"]}"]').count()==1
        assert p.locator(f'#map [data-long-route-endpoint="{other["id"]}"]').count()==2
      pointer(hits[i]);archive(r,y)
      print('PASS FOUR COEXISTENCE NATIVE CLICK',y,r['id'],hits[i],flush=True)
    print('PASS SAME VIEW FOUR DISTINCT NATIVE CLICKS',y,[r['id'] for r in routes],flush=True)
 try:
    oldcat=ctx.request.get(base+f['catalog_path']).json();live=ctx.request.get(new+f['catalog_path']).json()
    assert len(oldcat['routes'])==81 and len(live['routes'])==85
    assert len(oldcat['sources'])==272 and len(live['sources'])==275
    assert live['routes']==oldcat['routes']+routes and live['sources']==oldcat['sources']+f['sources']
    assert ctx.request.get(base+'data/stories/serial/index.json').body()==ctx.request.get(new+'data/stories/serial/index.json').body()
    for a in f['articles']:
      oldstory=ctx.request.get(base+a['path']).json();story=ctx.request.get(new+a['path']).json()
      assert restore_article(story)==oldstory
      entry(base,a['story_id']);assert all(p.locator(f'[data-long-route-jump="{rid}"]').count()==0 for rid in ids);return_event(a['story_id'])
      print('PASS unchanged baseline real story entry',a['story_id'],flush=True)
    load(base,1935);before=p.evaluate("atlasStoryBridge.publicRouteAuditCatalog()");load(new,1935);after=p.evaluate("atlasStoryBridge.publicRouteAuditCatalog()")
    assert p.evaluate("matchMedia('(pointer:coarse)').matches")==touch
    assert [q for q in after if q['route']['id'] not in ids]==before
    assert [q for q in after if q['route']['id'] in ids]==[{'year':r['year'],'mode':'rolling4','route':r} for r in sorted(routes,key=lambda r:r['year'])]
    for y in (1934,1935,1936,1937):
      load(new,y)
      for mode in ('showYearEventsOnly','showRollingFourYears','showDecadeEventsToYear'):
        click('#'+mode)
        for r in routes:
          rid=r['id'];ex=int(y in r['valid_years'])
          for attr in ('data-route-id','data-route-visual-id'):assert p.locator(f'#map [{attr}="{rid}"]').count()==ex,(y,mode,rid,attr)
          assert p.locator(f'#map [data-long-route-endpoint="{rid}"]').count()==2*ex
    for y in (1935,1936):same_view(y)
    for r in routes:
      rid=r['id']
      for y in r['valid_years']:
        load(new,y)
        for side in (0,1):
          hit(r,y,side);archive(r,y);p.screenshot(path=str(out/f'editor143-canada-sugar-{os.environ["ATLAS_DEVICE"]}-{rid}-{y}-{side}.png'))
          for l in r['story_links']:route_story(r,y,l)
      for l in r['story_links']:
        entry(new,l['story_id']);click(f'#story-section-{l["section_id"]} [data-long-route-jump="{rid}"]');archive(r,l['year'])
        click('[data-story-back]');section(l);return_event(l['story_id'])
      print('PASS BOTH SHORES, OBSERVED YEARS, ORIGINAL SECTIONS AND REFRESH',rid,flush=True)
    # The original five sugar and three East Africa routes stay in the actual
    # public catalog with exact objects, source IDs and original story links.
    for r in oldcat['routes']:
      if r['id'] not in f['preserved_ids']:continue
      assert next(q for q in live['routes'] if q['id']==r['id'])==r
      assert [s for s in live['sources'] if s['id'] in r['source_ids']]==[s for s in oldcat['sources'] if s['id'] in r['source_ids']]
      load(new,r['year']);hit(r,r['year'],0)
      l=r['story_links'][0]
      click(f'[data-long-route-id="{r["id"]}"][data-long-route-story="{l["story_id"]}"][data-long-route-section="{l["section_id"]}"]')
      p.locator(f'.major-story-article[data-story-id="{l["story_id"]}"]').wait_for(state='visible')
      click('.major-story-header [data-story-return]');selected(r['id'],r['year'])
      print('PASS PRESERVED ORIGINAL ROUTE READER',r['id'],flush=True)
    print('PASS 81 old routes, 4 new Canada sugar routes; 2 years, 2 shores, 4 independent story round trips',flush=True)
 finally:
    ctx.close();b.close()
