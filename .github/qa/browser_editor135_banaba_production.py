#!/usr/bin/env python3
"""Real HTTP production candidate and unchanged baseline; physical SVG click/tap, no interception."""
import json,os
from pathlib import Path
from lr02_period_browser_compat import restore_catalog as restore_lr02_catalog, restore_public_rows as restore_lr02_public_rows
from urllib.parse import parse_qs,urlparse
from playwright.sync_api import sync_playwright
f=json.loads(Path('.github/qa/editor135-banaba-evidence.json').read_text(encoding='utf8'));r=f['route'];rid=r['id'];d=f['deltas'];pts=r['segments'][0]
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
 sid=r['story_links'][0]['story_id'];oldr=f['legacy_route'];oldid=oldr['id']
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
 diagnostics=[]
 forbidden=('未分列港口实卸量','PDF页图抓取失败','不是逐船或逐岛数字','同期船讯全文OCR复核','全文表格与HTML互核','不可将1927费率倒套','不是1926年船位证据','不是装船泊位','港内泊位未核')
 def check_source_links(scope,sources,story=False):
    details=scope.locator('details.story-sources') if story else scope.locator('details.source-details').filter(has=p.locator('summary',has_text='历史文献与详细考证'))
    assert details.count()==1
    summary=details.locator('summary')
    opened=details.get_attribute('open') is not None
    if not opened:
      summary.tap() if touch else summary.click()
    for src in sources:
      link=details.locator('a.source-link').filter(has_text=src['title'])
      label=src['label'] if story else src['publisher']+' · '+src['title']
      duplicates=[v for t in south['articles'] if t['story_id']==sid for v in t['article_sources'] if v['title']==src['title']] if story else []
      assert all(v['url']==src['url'] and v['label']==label for v in duplicates)
      assert link.count()==1+len(duplicates),(src['id'],link.count())
      for item in link.all():
        assert item.is_visible() and item.get_attribute('href')==src['url']
        assert label in item.inner_text(),(src['id'],item.inner_text())
    visible=details.inner_text()
    assert not any(v in visible for v in forbidden),visible
    if not opened:
      summary.tap() if touch else summary.click()
 def archive(y):
    selected(rid,y)
    assert p.locator(f'#map [data-long-route-endpoint="{rid}"]').count()==2
    rows=p.locator('#dossierBody details.source-details').filter(has=p.locator('summary',has_text='跨年多船记录')).locator('li').all_text_contents()
    assert len(rows)==2 and all(str(o['year'])+'年 · '+o['vessel'] in row for o,row in zip(r['observations'],rows)),rows
    assert all(o['locator'] in row for o,row in zip(r['observations'],rows)),rows
    assert '货物供奥克兰及旺加努伊' in p.locator('#dossierBody').inner_text()
 def reading_snapshot(ss,phase,y):
    state=p.evaluate("""s=>{const b=document.getElementById('dossierBody'),e=document.getElementById('story-section-'+s),a=b?.querySelector('.major-story-article'),r=b?.getBoundingClientRect(),t=e?.getBoundingClientRect(),focus=document.activeElement,top=r?r.top+b.clientTop:0;const active=[...(b?.querySelectorAll('.story-section')||[])].find(n=>{const q=n.getBoundingClientRect();return q.top<=top+2&&q.bottom>top+2});return {url:location.href,story:a?.dataset.storyId||null,year:window.atlasStoryBridge?.currentYear?.(),section:s,topSection:active?.id||null,scrollTop:b?.scrollTop,scrollHeight:b?.scrollHeight,clientHeight:b?.clientHeight,viewport:r?{top:r.top,bottom:r.bottom}:null,target:t?{top:t.top,bottom:t.bottom}:null,intersects:!!(r&&t&&t.top<=r.bottom&&t.bottom>r.top),focus:focus?{tag:focus.tagName,id:focus.id,role:focus.getAttribute('role'),text:focus.tagName==='SUMMARY'?focus.textContent.trim():null}:null,sourceOpen:!!a?.querySelector('details.story-sources')?.open};}""",ss)
    state.update(phase=phase,expectedYear=y)
    diagnostics.append(state)
    (out/f'editor135-banaba-reading-{os.environ["ATLAS_DEVICE"]}.json').write_text(json.dumps(diagnostics,indent=2,ensure_ascii=False))
    print('READING_POSITION',json.dumps(state,ensure_ascii=False),flush=True)
    return state
 def story_return(x,y,reload=False):
    ss=x['section_id']
    click(f'[data-long-route-id="{rid}"][data-long-route-story="{sid}"][data-long-route-section="{ss}"]')
    section(x)
    q=parse_qs(urlparse(p.url).query);assert q.get('route')==[rid] and q.get('section')==[ss] and q.get('year')==[str(y)],q
    if reload:
      before=reading_snapshot(ss,'anchor-before',y)
      p.reload(wait_until='domcontentloaded')
      try:
        section(x)
      finally:
        after=reading_snapshot(ss,'anchor-after',y)
      assert before['url']==after['url'],(before,after)
      assert after['intersects'],after
    click('.major-story-header [data-story-return]');selected(rid,y)
 try:
    load(base,1926);before=p.evaluate("atlasStoryBridge.publicRouteAuditCatalog()")
    load(new,1926);after=restore_lr02_public_rows(p.evaluate("atlasStoryBridge.publicRouteAuditCatalog()"))
    assert p.evaluate("matchMedia('(pointer:coarse)').matches")==touch
    from banaba_browser_expectations import checked_public_rows
    assert checked_public_rows(after,restore_lr02_catalog(ctx.request.get(new+'data/long-running-routes.json').json()))=={rid}
    from south_phosphate_browser_expectations import checked_public_rows as south_rows, restore_article, f as south
    south_ids=south_rows(after,restore_lr02_catalog(ctx.request.get(new+'data/long-running-routes.json').json()))
    from grenada_browser_expectations import checked_public_rows as grenada_rows
    grenada_ids=grenada_rows(after,restore_lr02_catalog(ctx.request.get(new+'data/long-running-routes.json').json()))
    from joint_898_browser_expectations import checked_public_rows as car_rows
    car_ids=car_rows(after,restore_lr02_catalog(ctx.request.get(new+'data/long-running-routes.json').json()))
    assert [x for x in after if x['route']['id'] not in ({rid}|south_ids|grenada_ids|car_ids)]==before
    from nauru_browser_expectations import checked_public_rows as nauru_rows, f as nau
    assert nauru_rows(before,ctx.request.get(base+'data/long-running-routes.json').json())=={nau['route']['id']}
    assert nauru_rows(after,restore_lr02_catalog(ctx.request.get(new+'data/long-running-routes.json').json()))=={nau['route']['id']}|south_ids
    assert restore_article(ctx.request.get(new+nau['article_file']).json())==ctx.request.get(base+nau['article_file']).json()
    assert [x for x in before if x['route']['id']==oldid]==[x for x in after if x['route']['id']==oldid] and any(x['route']['id']==oldid for x in before)
    assert ctx.request.get(new+'data/historical-routes-batch05.json').json()==ctx.request.get(base+'data/historical-routes-batch05.json').json()
    assert ctx.request.get(new+f['article_file']).json()==json.loads(Path(f['article_file']).read_text(encoding='utf8'))
    for y in (1924,1925,1926,1927,1928,1929,1930,1933,1934,1935):
      load(new,y)
      for mode in ('showYearEventsOnly','showRollingFourYears','showDecadeEventsToYear'):
        click('#'+mode)
        expected=int(y in r['valid_years'])
        for attr in ('data-route-id','data-route-visual-id'):assert p.locator(f'#map [{attr}="{rid}"]').count()==expected,(y,mode,attr)
        assert p.locator(f'#map [data-long-route-endpoint="{rid}"]').count()==expected*2
        nid=nau['route']['id'];nexpected=int(y in nau['route']['valid_years'])
        for attr in ('data-route-id','data-route-visual-id'):assert p.locator(f'#map [{attr}="{nid}"]').count()==nexpected,(nid,y,mode,attr)
        assert p.locator(f'#map [data-long-route-endpoint="{nid}"]').count()==nexpected*2
        if y==1926:assert p.locator(f'#map [data-route-id="{oldid}"]').count()==1
    # On 1926, both separate routes must expose actual distinct topmost pixels in one frame.
    def pair():
      a,z=pts[1:3];u,v=oldr['segments'][0][1:3]
      return [p.evaluate(PIXEL,[rid,a,z]),p.evaluate(PIXEL,[oldid,u,v])]
    def frame():
      return p.evaluate("()=>{const m=window.__eighteenthSpatialHost.map,c=m.getCenter(),s=m.getSize();return {center:[c.lat,c.lng],zoom:m.getZoom(),size:[s.x,s.y]};}")
    load(new,1926)
    coexist=[]
    for target in (rid,oldid):
      map_ready()
      p.evaluate("()=>{const m=window.__eighteenthSpatialHost.map;m.invalidateSize({pan:false});m.setView([-7.5,171.7],6,{animate:false});}")
      q=None
      for _ in range(60):
        a=pair();fa=frame();p.wait_for_timeout(100);z=pair();fz=frame()
        if all(a) and a==z and a[0]!=a[1] and fa==fz:q=z;break
      assert q,('both same-frame distinct pixels',target)
      assert pair()==q
      pointer(q[0] if target==rid else q[1]);selected(target,1926)
      if target==rid:archive(1926);story_return(d[0],1926,True)
      else:assert 'Stroma' in p.locator('#dossierBody').inner_text()
      coexist.append({'year':1926,'id':target,'pixels':q,'frame':fz})
    (out/f'editor135-banaba-coexist-{os.environ["ATLAS_DEVICE"]}.json').write_text(json.dumps(coexist,indent=2))
    logs=[]
    for x in d:
      y=x['route_year'];load(new,y)
      for i in range(len(pts)-1):
        a,z=pts[i:i+2];q=physical(a,z,rid,r['segments']);pointer(q);archive(y);story_return(x,y,i==0)
        logs.append({'year':y,'edge':i,'pointer':q})
      load(new,x['event_year'],'&story='+sid+'&event='+x['event'])
      p.locator(f'.major-story-article[data-story-id="{sid}"]').wait_for(state='visible')
      assert all(t in p.locator('#story-section-'+x['section_id']).inner_text() for t in x['paragraphs'])
      click('#story-section-'+x['section_id']+f' [data-long-route-jump="{rid}"]');selected(rid,y)
      click('[data-story-back]');section(x)
      p.screenshot(path=str(out/f'editor135-banaba-{os.environ["ATLAS_DEVICE"]}-{y}.png'))
      print('PASS BOTH DIRECTIONS',x['section_id'],y,flush=True)
    # Separate real reader-source interactions from the chapter-anchor refresh
    # regressions above. These clicks auto-scroll to the reference list, which
    # is a distinct reading position from the original route-linked chapter.
    for x in d:
      y=x['route_year'];ss=x['section_id'];load(new,y)
      a,z=pts[0:2];q=physical(a,z,rid,r['segments']);pointer(q);archive(y)
      scope=p.locator('#dossierBody')
      check_source_links(scope,f['sources'])
      visible=scope.inner_text()
      assert '78,560吨' in visible and not any(v in visible for v in forbidden),visible
      print('PASS public archive sources and fact-only copy',y,flush=True)
      click(f'[data-long-route-id="{rid}"][data-long-route-story="{sid}"][data-long-route-section="{ss}"]')
      section(x)
      before=reading_snapshot(ss,'sources-before',y)
      scope=p.locator(f'.major-story-article[data-story-id="{sid}"]')
      check_source_links(scope,f['article_sources'],True)
      assert not any(v in scope.inner_text() for v in forbidden)
      moved=reading_snapshot(ss,'sources-after-click',y)
      assert moved['url']==before['url'],(before,moved)
      # A deliberate visit to references changes the reading position. Verify
      # the actual saved reading offset on reload, not the original chapter.
      p.reload(wait_until='domcontentloaded')
      p.locator(f'.major-story-article[data-story-id="{sid}"]').wait_for(state='visible')
      try:
        p.wait_for_function("""v=>{const b=document.getElementById('dossierBody');return Math.abs(b.scrollTop-Math.min(v,b.scrollHeight-b.clientHeight))<=2;}""",arg=moved['scrollTop'])
      finally:
        restored=reading_snapshot(ss,'sources-after-reload',y)
      assert restored['url']==moved['url'],(moved,restored)
      assert restored['story']==sid and restored['year']==y,restored
      if moved['topSection'] is not None:assert restored['topSection']==moved['topSection'],(moved,restored)
      click('.major-story-header [data-story-return]');selected(rid,y)
      print('PASS public T083 source labels, links, actual reading position and original route return',ss,flush=True)
    (out/f'editor135-banaba-{os.environ["ATLAS_DEVICE"]}.json').write_text(json.dumps(logs,indent=2))
    print('PASS real SVG physical edges, old Stroma coexistence, both original story links and returns, year modes',flush=True)
 finally:
    try:ctx.close()
    finally:b.close()
