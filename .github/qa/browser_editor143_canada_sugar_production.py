#!/usr/bin/env python3
"""Actual 81-route baseline versus 85-route candidate. Native desktop mouse/touch."""
import json,os
import malaya_additional_markets_browser_expectations as malaya_more
from canada_sugar_browser_expectations import restore_article,checked_public_rows
from pathlib import Path
from lr02_period_browser_compat import restore_catalog as restore_lr02_catalog, restore_public_rows as restore_lr02_public_rows
from urllib.parse import parse_qs,urlparse
from playwright.sync_api import sync_playwright
f=json.loads(Path('.github/qa/editor143-canada-sugar-evidence.json').read_text(encoding='utf8'))
routes=f['routes'];ids=set(f['route_ids']);entries={v['story_id']:v for v in f['origin_entries']}
base='http://127.0.0.1:8766/';new='http://127.0.0.1:8765/'
out=Path('browser-smoke-results');out.mkdir(exist_ok=True)
PIXEL="""([id,a,b])=>{const h=document.querySelector('#map [data-route-id="'+id+'"]'),rect=document.querySelector('#map').getBoundingClientRect(),m=window.__eighteenthSpatialHost.map,z=m.getZoom();if(!h||!h.getScreenCTM())return null;const x=m.project(a,z),y=m.project(b,z);for(const f of [.5,.4,.6,.3,.7,.2,.8]){const pos=m.latLngToContainerPoint(m.unproject([x.x+(y.x-x.x)*f,x.y+(y.y-x.y)*f],z)),xx=Math.round(rect.left+pos.x),yy=Math.round(rect.top+pos.y);if(xx<=rect.left+8||xx>=rect.right-8||yy<=rect.top+8||yy>=rect.bottom-8||document.elementFromPoint(xx,yy)!==h)continue;const q=h.ownerSVGElement.createSVGPoint();q.x=xx;q.y=yy;if(h.isPointInStroke(q.matrixTransform(h.getScreenCTM().inverse())))return {x:xx,y:yy};}return null;}"""
PAIR="""([id,expected,a,b])=>{const m=window.__eighteenthSpatialHost.map,h=document.querySelector('[data-route-id="'+id+'"]'),v=document.querySelector('[data-route-visual-id="'+id+'"]');if(!h||!v)return false;let hg,vg,layer;m.eachLayer(l=>{const e=l.getElement?.();if(e===h)hg=l.getLatLngs();if(e===v){vg=l.getLatLngs();layer=l;}});const arr=x=>x.map(y=>y.map(p=>[p.lat,p.lng]));if(!hg||!vg||!layer||JSON.stringify(arr(hg))!==JSON.stringify(expected)||JSON.stringify(arr(vg))!==JSON.stringify(expected)||h.getAttribute('d')!==v.getAttribute('d')||!v.getAttribute('stroke-dasharray')||layer.options.smoothFactor!==0)return false;const z=m.getZoom(),x=m.project(a,z),y=m.project(b,z),o=m.getPixelOrigin(),p=L.point((x.x+y.x)/2-o.x,(x.y+y.y)/2-o.y);let best=Infinity;for(const s of layer._parts||[])for(let i=1;i<s.length;i++)best=Math.min(best,L.LineUtil.pointToSegmentDistance(p,s[i-1],s[i]));return best<=2;}"""

# The old Jamaica routes share a physical stem; record the actual native
# hit stack at precisely the same seven sample fractions as PIXEL.
SHORE_TRACE="""([ids,a,b])=>{const rect=document.querySelector('#map').getBoundingClientRect(),m=window.__eighteenthSpatialHost.map,z=m.getZoom(),x=m.project(a,z),y=m.project(b,z);return [.5,.4,.6,.3,.7,.2,.8].map(f=>{const pos=m.latLngToContainerPoint(m.unproject([x.x+(y.x-x.x)*f,x.y+(y.y-x.y)*f],z)),xx=Math.round(rect.left+pos.x),yy=Math.round(rect.top+pos.y),top=document.elementFromPoint(xx,yy);return {fraction:f,x:xx,y:yy,top:top?.getAttribute('data-route-id')||null,topTag:top?.tagName||null,stack:document.elementsFromPoint(xx,yy).map(e=>e.getAttribute('data-route-id')).filter(Boolean),stroke:ids.map(id=>{const h=document.querySelector('#map [data-route-id="'+id+'"]');if(!h||!h.getScreenCTM())return false;const q=h.ownerSVGElement.createSVGPoint();q.x=xx;q.y=yy;return h.isPointInStroke(q.matrixTransform(h.getScreenCTM().inverse()));})};});}"""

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
 def legacy_reader(r,y):
    rid=r['id'];l=r['story_links'][0];sid=l['story_id'];sec=l['section_id']
    click(f'[data-long-route-id="{rid}"][data-long-route-story="{sid}"][data-long-route-section="{sec}"]')
    p.locator(f'.major-story-article[data-story-id="{sid}"]').wait_for(state='visible')
    p.wait_for_function("s=>{const b=document.getElementById('dossierBody').getBoundingClientRect(),e=document.getElementById('story-section-'+s)?.getBoundingClientRect();return e&&e.top<=b.bottom&&e.bottom>b.top;}",arg=sec)
    q=parse_qs(urlparse(p.url).query);assert q.get('route')==[rid] and q.get('section')==[sec] and q.get('year')==[str(y)],q
    click('.major-story-header [data-story-return]');selected(rid,y)
 def old_frame_equal(a,b):
    assert all(a[k]==b[k] for k in ('year','zoom','size')),(a,b)
    assert p.evaluate("([a,b,z])=>{const m=window.__eighteenthSpatialHost.map;return m.project(a,z).distanceTo(m.project(b,z))<=1}",[a['center'],b['center'],a['zoom']]),(a,b)
 def old_trace(url,active):
    y=1754;load(url,y);click('#showRollingFourYears')
    names=[r['id'] for r in active]
    r=active[0];a,z=r['segments'][0][:2];center=[(a[0]+z[0])/2,(a[1]+z[1])/2]
    assert len(active)==3 and r['id']=='LR143-JAMAICA-BRISTOL'
    assert all(q['segments'][0][:7]==r['segments'][0][:7] for q in active)
    records=[]
    for zoom in (5,6,4,3,7):
      map_ready()
      if not touch:p.mouse.move(5,5)
      p.evaluate("([c,z])=>{const m=window.__eighteenthSpatialHost.map;m.invalidateSize({pan:false});m.setView(c,z,{animate:false});}",[center,zoom])
      for _ in range(30):
        p.wait_for_function("()=>!window.__eighteenthSpatialHost.map._animatingZoom&&!window.__eighteenthSpatialHost.map._panAnim?._inProgress")
        one=p.evaluate(SHORE_TRACE,[names,a,z]);fa=frame();p.wait_for_timeout(100)
        two=p.evaluate(SHORE_TRACE,[names,a,z]);fb=frame()
        if one==two and fa==fb:break
      else:raise AssertionError(('unstable original shore diagnostic',url,zoom))
      assert all(p.locator(f'#map [data-route-id="{rid}"]').count()==1 for rid in names)
      assert all(p.locator(f'#map [data-long-route-endpoint="{rid}"]').count()==2 for rid in names)
      assert all(p.evaluate(PAIR,[q['id'],q['segments'],a,z]) for q in active)
      assert any(all(t['stroke']) and t['top'] in names[1:] for t in two),(url,zoom,two)
      records.append(dict(zoom=zoom,frame=fb,samples=two,bristol_pixel=p.evaluate(PIXEL,[r['id'],a,z])))
      print('ORIGINAL SHARED STEM TOPMOST',url,y,zoom,json.dumps(records[-1],ensure_ascii=False),flush=True)
    return records
 def compare_old_stem(active):
    traces=[old_trace(url,active) for url in (base,new)]
    for a,b in zip(*traces):
      old_frame_equal(a['frame'],b['frame'])
      assert a['zoom']==b['zoom']
      # Compare actual topmost route IDs and exact geometric stroke membership
      # rather than treating the common stem as a unique Bristol hit target.
      for x,z in zip(a['samples'],b['samples']):
        assert abs(x['x']-z['x'])<=1 and abs(x['y']-z['y'])<=1,(x,z)
        assert {k:x[k] for k in ('fraction','top','stack','stroke')}=={k:z[k] for k in ('fraction','top','stack','stroke')},(x,z)
      assert bool(a['bristol_pixel'])==bool(b['bristol_pixel']),(a,b)
    (out/f'editor143-canada-sugar-{os.environ["ATLAS_DEVICE"]}-1754-shared-stem.json').write_text(json.dumps(dict(baseline=traces[0],candidate=traces[1]),ensure_ascii=False,indent=2))
    print('PASS BASELINE AND CANDIDATE SHARED STEM TOPMOST COMPARISON',flush=True)
 def legacy_same_view(active,y):
    # Use the exact already-proven #905 Jamaica specialist camera and
    # reverse edge search, including every other active long-running route.
    map_ready()
    if not touch:p.mouse.move(5,5)
    p.evaluate("()=>{const m=window.__eighteenthSpatialHost.map;m.invalidateSize({pan:false});m.setView([40,-32],4,{animate:false});}")
    def pixels():
      result=[]
      for r in active:
        found=None
        edges=list(zip(r['segments'][0],r['segments'][0][1:]))
        for i in reversed(range(len(edges))):
          a,z=edges[i];q=p.evaluate(PIXEL,[r['id'],a,z])
          if q and p.evaluate(PAIR,[r['id'],r['segments'],a,z]):
            found=dict(id=r['id'],edge=i,pixel=q);break
        result.append(found)
      return result
    for _ in range(60):
      p.wait_for_function("()=>!window.__eighteenthSpatialHost.map._animatingZoom&&!window.__eighteenthSpatialHost.map._panAnim?._inProgress")
      one=pixels();fa=frame();p.wait_for_timeout(100);two=pixels();fb=frame()
      if all(one) and one==two and fa==fb and fb['year']==y and len({(q['pixel']['x'],q['pixel']['y']) for q in two})==len(active):
        assert pixels()==two and frame()==fb
        for r in active:
          assert p.locator(f'#map [data-route-id="{r["id"]}"]').count()==1
          assert p.locator(f'#map [data-route-visual-id="{r["id"]}"]').count()==1
          assert p.locator(f'#map [data-long-route-endpoint="{r["id"]}"]').count()==2
        return two,fb
    raise AssertionError((y,'old routes lack simultaneous native pixels',one,two))
 def preserve_jamaica(r,y,active):
    records=[]
    for label,url in (('baseline',base),('candidate',new)):
      load(url,y);click('#showRollingFourYears')
      hits,fr=legacy_same_view(active,y)
      q=next(q for q in hits if q['id']==r['id'])
      assert q['edge']>=6,(r['id'],q,'Jamaica shared stem is not a unique route target')
      p.screenshot(path=str(out/f'editor143-canada-sugar-{os.environ["ATLAS_DEVICE"]}-{label}-{y}-{r["id"]}.png'))
      pointer(q['pixel']);selected(r['id'],y);legacy_reader(r,y)
      records.append(dict(frame=fr,hits=hits,clicked=q))
      print('PASS OLD JAMAICA NATIVE CLICK AND READER',label,y,r['id'],json.dumps(q),flush=True)
    a,b=records;old_frame_equal(a['frame'],b['frame'])
    for x,z in zip(a['hits'],b['hits']):
      assert (x['id'],x['edge'])==(z['id'],z['edge']),(x,z)
      assert all(abs(x['pixel'][k]-z['pixel'][k])<=1 for k in ('x','y')),(x,z)
    (out/f'editor143-canada-sugar-{os.environ["ATLAS_DEVICE"]}-{r["id"]}-comparison.json').write_text(json.dumps(dict(baseline=a,candidate=b),ensure_ascii=False,indent=2))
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
    oldcat=ctx.request.get(base+f['catalog_path']).json();live_raw=restore_lr02_catalog(ctx.request.get(new+f['catalog_path']).json());live=malaya_more.restore_catalog(live_raw)
    assert len(oldcat['routes'])==81 and len(live['routes'])==85
    assert len(oldcat['sources'])==272 and len(live['sources'])==275
    assert live['routes']==oldcat['routes']+routes and live['sources']==oldcat['sources']+f['sources']
    assert ctx.request.get(base+'data/stories/serial/index.json').body()==ctx.request.get(new+'data/stories/serial/index.json').body()
    for a in f['articles']:
      oldstory=ctx.request.get(base+a['path']).json();story=ctx.request.get(new+a['path']).json()
      assert restore_article(story)==oldstory
      entry(base,a['story_id']);assert all(p.locator(f'[data-long-route-jump="{rid}"]').count()==0 for rid in ids);return_event(a['story_id'])
      print('PASS unchanged baseline real story entry',a['story_id'],flush=True)
    load(base,1935);before=p.evaluate("atlasStoryBridge.publicRouteAuditCatalog()");load(new,1935);after=restore_lr02_public_rows(p.evaluate("atlasStoryBridge.publicRouteAuditCatalog()"))
    assert p.evaluate("matchMedia('(pointer:coarse)').matches")==touch
    extra=malaya_more.checked_public_rows(after,live_raw);after=[q for q in after if q['route']['id'] not in extra]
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
    # Diagnose the previous 1754 failure against the actual unchanged baseline.
    compare_old_stem([r for r in oldcat['routes'] if 1754 in r['valid_years']])
    # The original five sugar and three East Africa routes stay in the actual
    # public catalog with exact objects, source IDs and original story links.
    for r in oldcat['routes']:
      if r['id'] not in f['preserved_ids']:continue
      assert next(q for q in live['routes'] if q['id']==r['id'])==r
      assert [s for s in live['sources'] if s['id'] in r['source_ids']]==[s for s in oldcat['sources'] if s['id'] in r['source_ids']]
      if r['id'].startswith('LR143-JAMAICA-'):
        active=[q for q in oldcat['routes'] if r['year'] in q['valid_years']]
        assert active==[q for q in live['routes'] if r['year'] in q['valid_years']]
        preserve_jamaica(r,r['year'],active)
      else:
        load(new,r['year']);hit(r,r['year'],0)
        legacy_reader(r,r['year'])
      print('PASS PRESERVED ORIGINAL ROUTE READER',r['id'],flush=True)
    print('PASS 81 old routes, 4 new Canada sugar routes; 2 years, 2 shores, 4 independent story round trips',flush=True)
 finally:
    ctx.close();b.close()
