#!/usr/bin/env python3
"""Real HTTP browser: both directions, native mouse/touch, exact regional geometry and original catalog."""
import json,os,hashlib,subprocess
from pathlib import Path
from urllib.parse import parse_qs,urlparse
from playwright.sync_api import sync_playwright
f=json.loads(Path('.github/qa/editor125-lr26-evidence.json').read_text(encoding='utf8'));routes=f['routes'];ids=f['route_ids'];sid=f['story_id']
copy_raw=Path('.github/qa/editor131-t17-copy.json').read_bytes()
assert hashlib.sha1(b'blob '+str(len(copy_raw)).encode()+b'\0'+copy_raw).hexdigest()=='8be4151d0b1ec55792ccd1b4b61513d70dc6b755'
copy_edit=json.loads(copy_raw)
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
    p.wait_for_function("y=>document.getElementById('workspace').dataset.atlasReady==='true'&&atlasStoryBridge.currentYear()===y",arg=y,timeout=90000);settle()
 def selected(rid,y):
    p.wait_for_function("([id,y])=>atlasStoryBridge.selectedEventId()===id&&atlasStoryBridge.currentYear()===y",arg=[rid,y])
    assert p.locator(f'#map [data-route-id="{rid}"]').count()==1
 def map_ready():
    if p.locator('#resetDossier').is_visible():click('#resetDossier')
    p.wait_for_function("()=>!document.querySelector('.map-stage').inert");settle()
 def settle():
    # The route dossier changes the grid width. A motion-free Leaflet map
    # may still hold its pre-transition size; wait for the real layout and
    # its own resize handler to finish before sampling camera or pixels.
    p.wait_for_function("""()=>{const m=window.__eighteenthSpatialHost.map,w=document.getElementById('workspace'),c=m.getContainer(),s=m.getSize();return !m._animatingZoom&&!m._panAnim?._inProgress&&!w.getAnimations({subtree:true}).some(a=>a.transitionProperty==='grid-template-columns'&&a.playState==='running')&&s.x===c.clientWidth&&s.y===c.clientHeight}""")
    for _ in range(30):
      a=frame();p.wait_for_timeout(100);b=frame()
      if a==b and b['size']==[round(b['rect'][2]),round(b['rect'][3])]:return
    raise AssertionError(('map frame did not settle',a,b))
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
    p.screenshot(path=str(out/f'editor125-lr26-{os.environ["ATLAS_DEVICE"]}-{target}-edge-failure.png'))
    raise AssertionError((target,a,z,'topmost physical SVG pixel absent at all legal zoom probes',initial,attempts))
 def pointer(q):
    p.touchscreen.tap(q['x'],q['y']) if touch else p.mouse.click(q['x'],q['y'])

 def section(ss):
    p.locator(f'.major-story-article[data-story-id="{sid}"]').wait_for(state='visible')
    p.wait_for_function("s=>{const b=document.getElementById('dossierBody').getBoundingClientRect(),e=document.getElementById('story-section-'+s)?.getBoundingClientRect();return e&&e.top<=b.bottom&&e.bottom>b.top;}",arg=ss)
    x=next(v for v in f['deltas'] if v['section_id']==ss)
    assert all(t in p.locator('#story-section-'+ss).inner_text() for t in x['paragraphs'])
    edited=next(v for v in copy_edit['edits'] if v['section_id']==ss)
    body=p.locator('#story-section-'+ss).inner_text()
    assert all(t.split(']]',1)[-1] in body for t in edited['after']),('new prose missing',ss)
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
    assert p.locator('#dossierBody a').evaluate_all("(els,u)=>els.some(e=>e.getAttribute('href')===u)",f['scan']['url']), 'original page link missing'
 def story_return(r,y,ss,reload=False):
    settle();before=frame();rid=r['id'];click(f'[data-long-route-id="{rid}"][data-long-route-story="{sid}"][data-long-route-section="{ss}"]')
    section(ss);q=parse_qs(urlparse(p.url).query)
    assert q.get('route')==[rid] and q.get('section')==[ss] and q.get('year')==[str(y)],q
    if reload:p.reload(wait_until='domcontentloaded');section(ss)
    click('.major-story-header [data-story-return]');selected(rid,y);settle();after=frame()
    same_frame(before,after)
    print('PASS STABLE MAP RETURN',rid,y,ss,before,after,flush=True)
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
    for center,zoom in [([4,-23],3),([4,-23],4),([8,-24],4),([0,-30],4),([18,-27],3)]:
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
    # Check all eight rewritten sections via the normal published article.
    for edit in copy_edit['edits']:
      sec=p.locator('#story-section-'+edit['section_id'])
      body=sec.inner_text()
      assert all(t.split(']]',1)[-1] in body for t in edit['after']),edit['section_id']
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
 try:
    import straits_tin_browser_expectations as tin
    import sierra_palm_browser_expectations as palm
    oldcat=ctx.request.get(base+f['catalog_path']).json();live_raw=ctx.request.get(new+f['catalog_path']).json();live=palm.restore_catalog(tin.restore_catalog(live_raw))
    assert len(oldcat['routes'])==98 and len(live['routes'])==101
    assert len(oldcat['sources'])==297 and len(live['sources'])==301
    assert live['routes']==oldcat['routes']+routes
    assert live['sources']==oldcat['sources']+f['sources']
    oldarticle=ctx.request.get(base+f['article_file']).json();article=ctx.request.get(new+f['article_file']).json()
    import copy
    expected=copy.deepcopy(oldarticle)
    for delta in f['deltas']:
      sec=next(s for s in expected['sections'] if s['id']==delta['section_id'])
      sec['paragraphs']+=delta['paragraphs'];sec['source_keys']+=delta['source_keys']
    expected['sources']+=f['article_sources'];expected['topic_source_claims']+=f['claims']
    # Retain the complete #925 comparison, then apply only the fixed reader-copy leaves.
    published_raw=subprocess.check_output(['git','show',copy_edit['baseline']+':'+f['article_file']])
    assert hashlib.sha1(b'blob '+str(len(published_raw)).encode()+b'\0'+published_raw).hexdigest()==copy_edit['original_blob']
    assert expected==json.loads(published_raw)
    assert expected['lead']==copy_edit['lead']['before']
    expected['lead']=copy_edit['lead']['after']
    for edit in copy_edit['edits']:
      sec=next(s for s in expected['sections'] if s['id']==edit['section_id'])
      assert sec['paragraphs'][:3]==edit['before']
      sec['paragraphs'][:3]=edit['after']
    assert article==expected and len(article['sections'])==12
    for name in ('data/stories/serial/index.json','data/stories/serial/chronology-1850-1859.json','data/stories/serial/chronology-1860-1869.json'):
      assert ctx.request.get(base+name).json()==ctx.request.get(new+name).json()
    load(base,1861);before=p.evaluate("atlasStoryBridge.publicRouteAuditCatalog()")
    load(new,1861);after=p.evaluate("atlasStoryBridge.publicRouteAuditCatalog()")
    assert p.evaluate("matchMedia('(pointer:coarse)').matches")==touch
    tin_ids=tin.checked_public_rows(after,live_raw)
    palm_ids=palm.checked_public_rows(after,live_raw)
    after=[q for q in after if q['route']['id'] not in tin_ids|palm_ids]
    assert [q for q in after if q['route']['id'] not in ids]==before
    assert [q['route'] for q in after if q['route']['id'] in ids]==routes
    modes={'showYearEventsOnly':'year','showRollingFourYears':'rolling4','showDecadeEventsToYear':'decade'}
    def view(center=[4,-23],zoom=3):
      map_ready();p.evaluate("([c,z])=>{const m=window.__eighteenthSpatialHost.map;m.invalidateSize({pan:false});m.setView(c,z,{animate:false});}",[center,zoom]);settle();return frame()
    def drawn():
      return p.evaluate("""()=>Array.from(document.querySelectorAll('#map [data-route-id]')).map(e=>({id:e.getAttribute('data-route-id'),d:e.getAttribute('d')}))""")
    def window():
      return p.evaluate("atlasStoryBridge.activeEventWindow()")
    def exact_counts(y):
      for rid in ids:
        want=int(y in f['years'])
        for attr in ('data-route-id','data-route-visual-id'):
          assert p.locator(f'#map [{attr}="{rid}"]').count()==want,(y,rid,attr)
        assert p.locator(f'#map [data-long-route-endpoint="{rid}"]').count()==2*want
    # Compare the entire visible old inventory and old SVG paths in every nearby
    # year and display mode, not only the newly added long routes.
    for y in range(1859,1865):
      for mode,mode_name in modes.items():
        load(base,y);click('#'+mode);oldfr=view();oldwindow=window();oldrows=drawn()
        assert oldwindow['mode']==mode_name and oldwindow['to']==y
        load(new,y);click('#'+mode);newfr=view();newwindow=window();newrows=drawn()
        same_frame(oldfr,newfr)
        assert newwindow['mode']==mode_name and newwindow['to']==y
        assert newwindow['routeIds']==oldwindow['routeIds']+(ids if y in f['years'] else []),(y,mode,oldwindow,newwindow)
        assert [q for q in newrows if q['id'] not in ids]==oldrows,(y,mode,oldrows,newrows)
        exact_counts(y)
        print('PASS OLD WINDOW AND SVG',y,mode,oldwindow['routeIds'],flush=True)
    coexist=[];edges=[];shore=[]
    for y in f['years']:
      oldactive=[q for q in oldcat['routes'] if y in q['valid_years']]
      assert [q['id'] for q in oldactive]==f['preserved_active'][str(y)]
      active=oldactive+routes
      # Baseline native old hits on the identical normal camera; candidate
      # checks the real same-frame topmost pixel for every old and new line.
      load(new,y);click('#showYearEventsOnly');hits,fr=simultaneous(active,y)
      for i,r in enumerate(active):
        rid=r['id'];load(new,y);click('#showYearEventsOnly')
        newhits,newfr=simultaneous(active,y);same_frame(fr,newfr)
        assert len(newhits)==len(active)
        exact_counts(y)
        assert all(p.locator(f'#map [data-route-id="{x["id"]}"]').count()==1 for x in active)
        p.screenshot(path=str(out/f'editor125-lr26-{os.environ["ATLAS_DEVICE"]}-{y}-{rid}-coexist.png'))
        pointer(newhits[i]);selected(rid,y)
        if rid in ids:
          archive(r,y);story_return(r,y,'T17-4',True);story_return(r,y,'T17-10',True)
        else:
          newtext=p.locator('#dossierBody').inner_text()
          load(base,y);click('#showYearEventsOnly');view(fr['center'],fr['zoom'])
          # Keep the same old edge and identical camera. A previously proven
          # candidate topmost pixel must still actually point at the old SVG.
          q=newhits[i]
          assert p.evaluate("([q,id])=>document.elementFromPoint(q.x,q.y)?.getAttribute('data-route-id')===id",[q,rid]),(y,rid,q)
          pointer(q);selected(rid,y)
          assert p.locator('#dossierBody').inner_text()==newtext,(y,rid)
        coexist.append(dict(year=y,id=rid,frame=fr,pixels=newhits))
        print('PASS ALL ACTIVE SAME VIEW NATIVE HIT',os.environ['ATLAS_DEVICE'],y,rid,flush=True)
      for r in routes:
        rid=r['id'];pts=r['segments'][0]
        # Every edge is really clicked in the first observation year; the
        # second independently tests both shores and one middle edge.
        for i in (range(len(pts)-1) if y==1861 else sorted({0,(len(pts)-2)//2,len(pts)-2})):
          load(new,y);click('#showYearEventsOnly')
          a,z=pts[i:i+2];q=physical(a,z,rid,r['segments']);pointer(q);archive(r,y)
          exact_counts(y)
          edges.append(dict(year=y,id=rid,edge=i,pointer=q))
          print('PASS EXACT ORIGINAL EDGE NATIVE',os.environ['ATLAS_DEVICE'],y,rid,i,flush=True)
        for side,(a,z) in enumerate(((pts[0],pts[1]),(pts[-2],pts[-1]))):
          load(new,y);click('#showYearEventsOnly');map_ready()
          # Zoom into the actual endpoint and keep all other layers enabled.
          p.evaluate("([a,b,side])=>{const m=window.__eighteenthSpatialHost.map;m.invalidateSize({pan:false});m.setView(side===0?a:b,9,{animate:false});}",[a,z,side]);settle()
          el=p.locator(f'#map [data-long-route-endpoint="{rid}"][data-endpoint-index="{side}"]')
          el.wait_for(state='visible')
          q=el.evaluate("""e=>{const b=e.getBoundingClientRect();for(const f of [.5,.3,.7])for(const g of [.5,.3,.7]){const x=b.x+b.width*f,y=b.y+b.height*g;if(document.elementFromPoint(x,y)===e)return {x,y};}return null;}""")
          assert q,(y,rid,side,'endpoint not topmost');pointer(q);archive(r,y)
          story_return(r,y,'T17-4' if side==0 else 'T17-10',True)
          shore.append(dict(year=y,id=rid,side=side,pointer=q))
          print('PASS REAL SHORE ENDPOINT',os.environ['ATLAS_DEVICE'],y,rid,side,flush=True)
    for r in routes:
      for e in f['origin_entries']:from_story(r,e['section_id'],e['year'],e['event'],e['route_year'])
    assert len(coexist)==9 and len(edges)==59 and len(shore)==12
    (out/f'editor125-lr26-{os.environ["ATLAS_DEVICE"]}.json').write_text(json.dumps(dict(coexist=coexist,edges=edges,shores=shore),indent=2))
    print('PASS 98 inherited routes, 3 new, 9 coexisting native hits, 59 edge clicks, 12 endpoints, 6 original reader entry roundtrips, refresh',flush=True)
 finally:
    ctx.close();b.close()
