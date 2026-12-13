#!/usr/bin/env python3
"""Real HTTP browser: both directions, native mouse/touch, exact regional geometry and original catalog."""
import json,os
import sierra_palm_browser_expectations as exact
from pathlib import Path
from urllib.parse import parse_qs,urlparse
from playwright.sync_api import sync_playwright
f=json.loads(Path('.github/qa/editor142-sierra-palm-kernels-evidence.json').read_text(encoding='utf8'));routes=f['routes'];ids=f['route_ids'];sid=f['story_id']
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

 def section(ss):
    p.locator(f'.major-story-article[data-story-id="{sid}"]').wait_for(state='visible')
    p.wait_for_function("s=>{const b=document.getElementById('dossierBody').getBoundingClientRect(),e=document.getElementById('story-section-'+s)?.getBoundingClientRect();return e&&e.top<=b.bottom&&e.bottom>b.top;}",arg=ss)
    x=next(v for v in f['deltas'] if v['section_id']==ss)
    body=p.locator('#story-section-'+ss)
    expected=[p.evaluate('s=>window.AtlasReaderCopy.narrative(s)',t) for t in x['paragraphs']]
    assert body.locator(':scope > p').all_inner_texts()[-len(expected):]==expected,(ss,expected,body.inner_text())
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
    assert all(p.evaluate('s=>window.AtlasReaderCopy.routeLocator(s)',o['locator']) in row for o,row in zip(r['annual_records'],rows)),rows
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
    # Preserve the original Atlantic common camera for the long-running corridor.
    for center,zoom in [([29,-18],3),([29,-18],4),([36,-18],4),([18,-18],4),([40,-15],5)]:
      p.evaluate("([c,z])=>{const m=window.__eighteenthSpatialHost.map;m.invalidateSize({pan:false});m.setView(c,z,{animate:false});}",[center,zoom])
      for _ in range(12):
        settle();one=pixels();fa=frame();p.wait_for_timeout(100);two=pixels();fb=frame()
        if all(one) and one==two and len({(q['x'],q['y']) for q in two})==len(active) and fa==fb and fa['year']==y:
          assert pixels()==two and frame()==fb
          return two,fb
      print('SAME VIEW CAMERA PROBE',y,center,zoom,one,two,flush=True)
    raise AssertionError((y,'simultaneous topmost pixels absent',one,two))

 def same_frame(a,b):
    assert all(a[k]==b[k] for k in ('year','zoom','size','rect')),(a,b)
    assert p.evaluate("([a,b,z])=>{const m=window.__eighteenthSpatialHost.map;return m.project(a,z).distanceTo(m.project(b,z))<=1;}",[a['center'],b['center'],a['zoom']]),(a,b)
 def entry(y,event,url,ss):
    load(url,y)
    click(f'#eventList [data-eid="{event}"]')
    p.wait_for_function("([id,y])=>atlasStoryBridge.selectedEventId()===id&&atlasStoryBridge.currentYear()===y",arg=[event,y])
    source=p.locator(f'#dossierBody [data-story-open="{sid}"][data-story-source="{event}"]')
    assert source.count()==1,(url,event,sid)
    source.tap() if touch else source.click()
    p.locator(f'.major-story-article[data-story-id="{sid}"]').wait_for(state='visible')
    p.wait_for_function("()=>!document.getElementById('workspace').getAnimations().some(a=>a.transitionProperty==='grid-template-columns'&&a.playState==='running')")
    state=p.evaluate("""s=>{const b=document.getElementById('dossierBody'),a=b.querySelector('.major-story-article'),e=b.querySelector('#story-section-'+s),v=b.getBoundingClientRect(),r=e?.getBoundingClientRect();return {story:a?.dataset.storyId,selected:atlasStoryBridge.selectedEventId(),year:atlasStoryBridge.currentYear(),container:b.id,overflow:getComputedStyle(b).overflowY,scroll:b.scrollTop,scrollable:b.scrollHeight>b.clientHeight,sectionExists:Boolean(e),inView:Boolean(r&&r.top<=v.bottom&&r.bottom>v.top)}}""",ss)
    q=parse_qs(urlparse(p.url).query)
    assert q.get('story')==[sid] and q.get('event')==[event] and q.get('year')==[str(y)] and 'section' not in q and 'route' not in q,(url,q)
    assert state['story']==sid and state['selected']=='' and state['year']==y and state['container']=='dossierBody' and state['scrollable'] and state['sectionExists'],state
    print('ORDINARY EVENT ENTRY',url,event,ss,json.dumps(state,ensure_ascii=False),flush=True)
    return state
 def reading_position(ss,rid):
    return p.evaluate("""([s,id])=>{const b=document.getElementById('dossierBody'),sec=b.querySelector('#story-section-'+s),btn=sec?.querySelector('[data-long-route-jump="'+id+'"]'),v=b.getBoundingClientRect(),r=sec?.getBoundingClientRect(),k=btn?.getBoundingClientRect(),top=v.top+b.clientTop;return {scroll:b.scrollTop,sectionTop:r?r.top-top:null,buttonTop:k?k.top-top:null,buttonVisible:Boolean(k&&k.top>=top&&k.bottom<=top+b.clientHeight),story:b.querySelector('.major-story-article')?.dataset.storyId}}""",[ss,rid])
 def assert_position(ss,rid,original):
    p.wait_for_function("""([s,id,o])=>{const b=document.getElementById('dossierBody'),sec=b.querySelector('#story-section-'+s),btn=sec?.querySelector('[data-long-route-jump="'+id+'"]');if(!btn)return false;const top=b.getBoundingClientRect().top+b.clientTop,r=sec.getBoundingClientRect(),k=btn.getBoundingClientRect();return Math.abs(b.scrollTop-o.scroll)<=2&&Math.abs(r.top-top-o.sectionTop)<=2&&Math.abs(k.top-top-o.buttonTop)<=2&&k.top>=top&&k.bottom<=top+b.clientHeight}""",arg=[ss,rid,original])
    section(ss)
    state=reading_position(ss,rid)
    assert state['story']==sid and state['buttonVisible'],state
    return state
 def from_story(r,ss,y,event,route_year):
    # Compare real event buttons on both actual sites before scrolling. An
    # ordinary event opens the whole article at its beginning, not a section.
    old=entry(y,event,base,ss)
    assert all(p.locator(f'#story-section-{ss} [data-long-route-jump="{rid}"]').count()==0 for rid in ids)
    now=entry(y,event,new,ss)
    assert all(old[k]==now[k] for k in ('story','selected','year','container','overflow','scroll','scrollable','sectionExists')),(old,now)
    assert old['scroll']==0 and now['scroll']==0,(old,now)
    rid=r['id']
    button=p.locator(f'#story-section-{ss} [data-long-route-jump="{rid}"]')
    assert button.count()==1 and button.get_attribute('data-long-route-year')==str(route_year)
    # Scroll the actual existing reader button into view, as a reader does.
    # Do not navigate to a section URL or call a reader/route bridge to open it.
    button.scroll_into_view_if_needed()
    section(ss)
    original=reading_position(ss,rid)
    assert original['story']==sid and original['scroll']>0 and original['buttonVisible'],original
    button.tap() if touch else button.click()
    archive(r,route_year)
    click('[data-story-back]')
    returned=assert_position(ss,rid,original)
    q=parse_qs(urlparse(p.url).query)
    assert q.get('story')==[sid] and q.get('event')==[event] and q.get('year')==[str(y)] and 'route' not in q,q
    p.reload(wait_until='domcontentloaded')
    refreshed=assert_position(ss,rid,original)
    p.wait_for_function("y=>atlasStoryBridge.currentYear()===y",arg=y)
    print('PASS EVENT ENTRY SCROLL ROUTE RETURN REFRESH',os.environ['ATLAS_DEVICE'],rid,ss,event,json.dumps(dict(before=original,returned=returned,refreshed=refreshed),ensure_ascii=False),flush=True)
    click('.major-story-header [data-story-return]')
    p.wait_for_function('([id,y])=>atlasStoryBridge.selectedEventId()===id&&atlasStoryBridge.currentYear()===y',arg=[event,y])
 try:
    import straits_tin_browser_expectations as other_batch
    import editor141_round2_joint_browser_expectations as joint
    response=ctx.request.get(new+f['catalog_path']);assert response.ok
    joint.catalog_before_tin(response.body())
    oldcat=ctx.request.get(base+f['catalog_path']).json();full=response.json()
    assert len(full['routes'])==107 and len(full['sources'])==311
    live=other_batch.restore_catalog(full)
    assert len(live['routes'])==103 and len(live['sources'])==310
    assert len(oldcat['routes'])==101 and len(live['routes'])==103
    assert len(oldcat['sources'])==301 and len(live['sources'])==301+len(f['sources'])
    assert live['routes']==oldcat['routes']+routes and live['sources']==oldcat['sources']+f['sources']
    assert exact.restore_catalog(live)==oldcat
    oldarticle=ctx.request.get(base+f['article_file']).json();article=ctx.request.get(new+f['article_file']).json()
    assert exact.restore_article(article)==oldarticle and len(article['sections'])==12
    for path in ('data/stories/serial/index.json','data/stories/serial/chronology-1930-1939.json','data/stories/serial/chronology-1950-1959.json'):
      assert ctx.request.get(base+path).body()==ctx.request.get(new+path).body()
    load(base,1926);before=p.evaluate("atlasStoryBridge.publicRouteAuditCatalog()")
    load(new,1926);after=p.evaluate("atlasStoryBridge.publicRouteAuditCatalog()")
    assert p.evaluate("matchMedia('(pointer:coarse)').matches")==touch
    other_ids=other_batch.checked_public_rows(after,full)
    assert other_ids==set(other_batch.f['route_ids'])
    assert exact.checked_public_rows(after,full)==set(ids)
    assert [q for q in after if q['route']['id'] not in set(ids)|other_ids]==before
    def drawn():
      return p.evaluate("""()=>Array.from(document.querySelectorAll('#map [data-route-id]')).map(e=>({id:e.getAttribute('data-route-id'),d:e.getAttribute('d')}))""")
    def view():
      map_ready();p.evaluate("()=>{const m=window.__eighteenthSpatialHost.map;m.invalidateSize({pan:false});m.setView([30,-19],3,{animate:false});}");settle();return frame()
    modes={'showYearEventsOnly':'year','showRollingFourYears':'rolling4','showDecadeEventsToYear':'decade'}
    for y in range(1925,1930):
      for mode,mode_name in modes.items():
        load(base,y);click('#'+mode);oldfr=view();ow=p.evaluate("atlasStoryBridge.activeEventWindow()");oldrows=drawn()
        load(new,y);click('#'+mode);newfr=view();nw=p.evaluate("atlasStoryBridge.activeEventWindow()");newrows=drawn()
        same_frame(oldfr,newfr)
        assert nw['mode']==ow['mode']==mode_name and nw['to']==ow['to']==y
        assert nw['routeIds']==ow['routeIds']+(ids if y in f['years'] else []),(y,mode,ow,nw)
        assert [q for q in newrows if q['id'] not in ids]==oldrows,(y,mode)
        for rid in ids:
          want=int(y in f['years'])
          for attr in ('data-route-id','data-route-visual-id'):assert p.locator(f'#map [{attr}="{rid}"]').count()==want,(y,rid,attr)
          assert p.locator(f'#map [data-long-route-endpoint="{rid}"]').count()==2*want
        print('PASS OLD WINDOW AND SVG',y,mode,ow['routeIds'],flush=True)
    coexist=[];shores=[]
    for y in f['years']:
      load(new,y);click('#showYearEventsOnly')
      initial=None
      for i,r in enumerate(routes):
        rid=r['id']
        hits,fr=simultaneous(routes,y)
        if initial is None:initial=(hits,fr)
        else:
          same_frame(initial[1],fr)
          assert hits==initial[0],(y,hits,initial[0])
        for rr in [q for q in full['routes'] if y in q['valid_years']]:
          assert p.locator(f'#map [data-route-id="{rr["id"]}"]').count()==1
          assert p.locator(f'#map [data-long-route-endpoint="{rr["id"]}"]').count()==2
        p.screenshot(path=str(out/f'editor142-sierra-palm-{os.environ["ATLAS_DEVICE"]}-{y}-{rid}-coexist.png'))
        pointer(hits[i]);archive(r,y);story_return(r,y,'e20-t053-1',True)
        coexist.append(dict(year=y,id=rid,hits=hits,frame=fr))
        print('PASS SAME VIEW INDEPENDENT NATIVE HIT AND REFRESH',y,rid,hits[i],flush=True)
      for r in routes:
        rid=r['id'];pts=r['segments'][0]
        for side,(a,z) in enumerate(((pts[0],pts[1]),(pts[-2],pts[-1]))):
          hit=physical(a,z,rid,r['segments']);pointer(hit);archive(r,y)
          story_return(r,y,'e20-t053-1',True)
          shores.append(dict(year=y,id=rid,side=side,hit=hit))
          print('PASS NATIVE SHORE STROKE',y,rid,side,flush=True)
    for r in routes:
      for e in f['origin_entries']:from_story(r,e['section_id'],e['year'],e['event'],e['route_year'])
    iron=next(r for r in oldcat['routes'] if r['id']==f['protected_existing_route'])
    assert next(r for r in live['routes'] if r['id']==iron['id'])==iron
    for url in (base,new):
      load(url,1958);click('#showYearEventsOnly')
      pts=iron['segments'][0];hit=physical(pts[0],pts[1],iron['id'],iron['segments']);pointer(hit);selected(iron['id'],1958)
      assert p.locator(f'#map [data-long-route-endpoint="{iron["id"]}"]').count()==2
      for l in iron['story_links']:
        assert p.locator(f'[data-long-route-id="{iron["id"]}"][data-long-route-story="{sid}"][data-long-route-section="{l["section_id"]}"]').count()==1
    (out/f'editor142-sierra-palm-{os.environ["ATLAS_DEVICE"]}.json').write_text(json.dumps(dict(coexist=coexist,shores=shores),indent=2))
    print('PASS six direction-years, two routes separately clickable in common view, both shores, original 1939 event and refresh; original iron still clickable',flush=True)
 finally:
    ctx.close();b.close()
