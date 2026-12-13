#!/usr/bin/env python3
"""Real HTTP production candidate and unchanged baseline; physical SVG click/tap, no interception."""
import json,os
from pathlib import Path
from urllib.parse import parse_qs,urlparse
from playwright.sync_api import sync_playwright
f=json.loads(Path('.github/qa/editor132-bombay-evidence.json').read_text(encoding='utf8'));r=f['route'];rid=r['id'];d=f['deltas'];pts=r['segments'][0]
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
 def hit(i,y):
    a,z=pts[i:i+2];map_ready()
    p.evaluate("([a,b])=>{const m=window.__eighteenthSpatialHost.map;m.invalidateSize({pan:false});m.fitBounds(L.latLngBounds([a,b]),{maxZoom:9,padding:[120,120],animate:false});}",[a,z])
    p.wait_for_function(PAIR,arg=[rid,r['segments'],a,z])
    q=None
    for _ in range(60):
      p.wait_for_function("()=>!window.__eighteenthSpatialHost.map._animatingZoom&&!window.__eighteenthSpatialHost.map._panAnim?._inProgress")
      one=p.evaluate(PIXEL,[rid,a,z]);p.wait_for_timeout(100);two=p.evaluate(PIXEL,[rid,a,z])
      if one and one==two:q=two;break
    assert q,(i,y,'physical topmost SVG pixel absent')
    p.touchscreen.tap(q['x'],q['y']) if touch else p.mouse.click(q['x'],q['y'])
    selected(rid,y)
    assert p.locator(f'#map [data-long-route-endpoint="{rid}"]').count()==2
    rows=p.locator('#dossierBody details.source-details').filter(has=p.locator('summary',has_text='跨年多船记录')).locator('li').all_text_contents()
    assert len(rows)==2 and all(str(o['year'])+'年 · '+o['vessel'] in row and o['source_id'] in row for o,row in zip(r['observations'],rows)),rows
    return q
 def section(x):
    sid=r['story_links'][0]['story_id'];ss=x['section_id']
    p.locator(f'.major-story-article[data-story-id="{sid}"]').wait_for(state='visible')
    p.wait_for_function("s=>{const b=document.getElementById('dossierBody').getBoundingClientRect(),e=document.getElementById('story-section-'+s)?.getBoundingClientRect();return e&&e.top<=b.bottom&&e.bottom>b.top;}",arg=ss)
    assert all(t in p.locator('#story-section-'+ss).inner_text() for t in x['paragraphs'])
 def story_return(x,y):
    sid=r['story_links'][0]['story_id'];ss=x['section_id']
    click(f'[data-long-route-id="{rid}"][data-long-route-story="{sid}"][data-long-route-section="{ss}"]')
    section(x);q=parse_qs(urlparse(p.url).query);assert q.get('route')==[rid] and q.get('section')==[ss] and q.get('year')==[str(y)],q
    click('.major-story-header [data-story-return]');selected(rid,y)
 try:
    load(base,1834,'&route='+rid)
    assert not p.locator(f'#map [data-route-id="{rid}"]').count()
    before=p.evaluate("atlasStoryBridge.publicRouteAuditCatalog()")
    base_catalog=ctx.request.get(base+'data/long-running-routes.json').json()
    load(new,1834)
    assert p.evaluate("matchMedia('(pointer:coarse)').matches")==touch
    after=p.evaluate("atlasStoryBridge.publicRouteAuditCatalog()")
    candidate_catalog=ctx.request.get(new+'data/long-running-routes.json').json()
    # LR02's four-source, 1831–1838 operating-period increment is an approved
    # exact delta. Compare it separately; all other original audit rows remain frozen.
    import hashlib
    lr02_raw=Path('.github/qa/editor149-lr02-period-increment.json').read_bytes()
    assert hashlib.sha1(b'blob '+str(len(lr02_raw)).encode()+b'\0'+lr02_raw).hexdigest()=='3b47b9fe41b283c2f37d732b5a555d6cba2c67d2'
    lr02_fixture=json.loads(lr02_raw)
    old_lr02=next(x for x in base_catalog['routes'] if x['id']=='LR02')
    new_lr02=next(x for x in candidate_catalog['routes'] if x['id']=='LR02')
    assert old_lr02==lr02_fixture['original_route'] and new_lr02==lr02_fixture['incremented_route']
    assert [x for x in candidate_catalog['sources'] if x['id'] in lr02_fixture['source_ids']]==lr02_fixture['sources']
    old_rows=[x for x in before if x['route']['id']=='LR02']
    new_rows=[x for x in after if x['route']['id']=='LR02']
    assert len(old_rows)==len(new_rows)==1,(len(old_rows),len(new_rows))
    assert old_rows[0]['year']==1837 and old_rows[0]['mode']=='rolling4'
    assert old_rows[0]['route']==old_lr02
    period=new_lr02['operating_periods'][0]
    expected_projection={**new_lr02,'_operating_period':period,'_display_year':1831,
                         'date_label':'1831年 · 经营时期','note':period['narrative']}
    assert new_rows[0]=={'year':1831,'mode':'rolling4','route':expected_projection}
    lr02_ids={'LR02-PERIOD-FAROOQUI','LR02-PERIOD-GUPTA','LR02-PERIOD-ZHENG-5','LR02-PERIOD-ZHENG-6'}
    assert [x['id'] for x in candidate_catalog['sources'] if x['id'] in lr02_ids]==[
        'LR02-PERIOD-FAROOQUI','LR02-PERIOD-GUPTA','LR02-PERIOD-ZHENG-5','LR02-PERIOD-ZHENG-6']
    assert period['start_year']==1831 and period['end_year']==1838
    assert new_lr02['valid_years']==[1837,1838]
    import hashlib
    raw=Path('.github/qa/editor134-madras-evidence.json').read_bytes()
    assert hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()=='9398bc728fa6cbc46a3aae48d0d19901f758a96d'
    mad=json.loads(raw);mid=mad['route']['id']
    extra=[x for x in after if x['route']['id']==mid]
    if extra:
      assert extra==[{'year':1844,'mode':'rolling4','route':mad['route']}]
      assert [s for s in ctx.request.get(new+'data/long-running-routes.json').json()['sources'] if s['id'] in {q['id'] for q in mad['sources']}]==mad['sources']
    from rio_browser_expectations import checked_public_rows
    rio_ids=checked_public_rows(after,ctx.request.get(new+'data/long-running-routes.json').json())
    assert [x for x in after if x['route']['id'] not in ({rid,mid,'LR02'}|rio_ids)]==[x for x in before if x['route']['id']!='LR02']
    assert [x['route'] for x in after if x['route']['id']==rid]==[r]
    assert ctx.request.get(new+'data/long-running-routes.json').json()==json.loads(Path('data/long-running-routes.json').read_text(encoding='utf8'))
    assert ctx.request.get(new+f['article_file']).json()==json.loads(Path(f['article_file']).read_text(encoding='utf8'))
    for y in (1833,1834,1835,1838,1839,1842,1843,1844,1860,1910):
      load(new,y)
      for mode in ('showYearEventsOnly','showRollingFourYears','showDecadeEventsToYear'):
        click('#'+mode)
        expected=int(y in r['valid_years'])
        for attr in ('data-route-id','data-route-visual-id'):
          assert p.locator(f'#map [{attr}="{rid}"]').count()==expected,(y,mode,attr)
        assert p.locator(f'#map [data-long-route-endpoint="{rid}"]').count()==expected*2
        assert p.locator('#map [data-route-id="LR11-CALCUTTA-MAURITIUS"]').count()==int(y in (1834,1843))
        assert p.locator('#map [data-route-id="LR11-MADRAS-MAURITIUS"]').count()==int(bool(extra) and y in (1844,1865))
        if y==1834:assert p.locator('#map [data-route-id="LR38-LISBON"]').count()==1
        if y==1860:assert all(p.locator(f'#map [data-route-id="{x}"]').count()==1 for x in ('LR04-MADRAS','LR04-CALCUTTA'))

    cal=json.loads(Path('.github/qa/editor131-mauritius-evidence.json').read_text(encoding='utf8'))['route']
    assert next(q for q in before if q['route']['id']==cal['id'])['route']==cal
    coexist=[]
    for x in d:
      y=x['route_year'];load(new,y);map_ready()
      def frame():
        return p.evaluate("()=>{const m=window.__eighteenthSpatialHost.map,c=m.getCenter(),s=m.getSize(),b=m.getContainer().getBoundingClientRect();return {center:[c.lat,c.lng],zoom:m.getZoom(),size:[s.x,s.y],rect:[b.x,b.y,b.width,b.height]};}")
      def pair_pixels():
        hits=[]
        for route in (r,cal):
          found=None
          for a,z in zip(route['segments'][0],route['segments'][0][1:]):
            found=p.evaluate(PIXEL,[route['id'],a,z])
            if found and p.evaluate(PAIR,[route['id'],route['segments'],a,z]):break
            found=None
          hits.append(found)
        return hits
      def physical_pair():
        p.evaluate("pts=>{const m=window.__eighteenthSpatialHost.map;m.invalidateSize({pan:false});m.fitBounds(L.latLngBounds(pts),{padding:[100,100],animate:false,maxZoom:6});}",pts+cal['segments'][0])
        for _ in range(60):
          p.wait_for_function("()=>!window.__eighteenthSpatialHost.map._animatingZoom&&!window.__eighteenthSpatialHost.map._panAnim?._inProgress")
          a=pair_pixels();fa=frame();p.wait_for_timeout(100);bb=pair_pixels();fb=frame()
          if all(a) and a==bb and a[0]!=a[1] and fa==fb:return bb,fb
        raise AssertionError((y,'both same-frame distinct topmost pixels absent'))
      q,fr=physical_pair()
      for route,idx in ((r,0),(cal,1)):
        target=route['id'];pos=q[idx]
        assert pair_pixels()==q
        p.touchscreen.tap(pos['x'],pos['y']) if touch else p.mouse.click(pos['x'],pos['y'])
        selected(target,y)
        sid=x['section_id'];story=r['story_links'][0]['story_id']
        click(f'[data-long-route-id="{target}"][data-long-route-story="{story}"][data-long-route-section="{sid}"]')
        section(x);query=parse_qs(urlparse(p.url).query);assert query.get('route')==[target] and query.get('section')==[sid] and query.get('year')==[str(y)]
        p.reload(wait_until='domcontentloaded');section(x)
        click('.major-story-header [data-story-return]');selected(target,y)
        coexist.append({'year':y,'route':target,'frame':fr,'simultaneous_pixels':q,'return_section':sid})
        print('PASS PHYSICAL COEXISTENCE RETURN',y,target,flush=True)
        map_ready();q,fr=physical_pair()
    (out/f'editor132-bombay-coexist-{os.environ["ATLAS_DEVICE"]}.json').write_text(json.dumps(coexist,indent=2))
    logs=[]
    for x in d:
      y=x['route_year'];load(new,y)
      for i in range(len(pts)-1):
        q=hit(i,y);story_return(x,y);logs.append({'year':y,'edge':i,'pointer':q})
      load(new,x['event_year'],'&story='+r['story_links'][0]['story_id']+'&event='+x['event'])
      p.locator(f'.major-story-article[data-story-id="{r["story_links"][0]["story_id"]}"]').wait_for(state='visible')
      assert all(t in p.locator('#story-section-'+x['section_id']).inner_text() for t in x['paragraphs'])
      # Original article links can start at the top of a long chapter; a physical
      # click scrolls to the actual existing section control, then return must
      # restore that exact section (and the route roundtrip above must too).
      print('ORDINARY STORY JUMP',x['section_id'],x['event_year'],y,flush=True)
      click('#story-section-'+x['section_id']+f' [data-long-route-jump="{rid}"]');selected(rid,y)
      click('[data-story-back]');section(x)
      print('PASS BOTH DIRECTIONS',x['section_id'],y,flush=True)
      p.screenshot(path=str(out/f'editor132-bombay-{os.environ["ATLAS_DEVICE"]}-{y}.png'))
    (out/f'editor132-bombay-{os.environ["ATLAS_DEVICE"]}.json').write_text(json.dumps(logs,indent=2))
    print('PASS real SVG physical edges, both original story links and returns, year modes, old routes',flush=True)
 finally:
    try:ctx.close()
    finally:b.close()
