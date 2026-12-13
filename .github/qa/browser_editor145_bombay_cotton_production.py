#!/usr/bin/env python3
"""Production release candidate: actual static files, real native pointer events; no network interception."""
import json,os
from pathlib import Path
from lr02_period_browser_compat import restore_catalog as restore_lr02_catalog, restore_public_rows as restore_lr02_public_rows
from urllib.parse import parse_qs,urlparse
from playwright.sync_api import sync_playwright
f=json.loads(Path('.github/qa/editor145-bombay-cotton-evidence.json').read_text(encoding='utf8'))
routes=f['routes'];ids={r['id'] for r in routes};sid=f['story_id'];ss=f['section_id']
base='http://127.0.0.1:8766/';new='http://127.0.0.1:8765/' # base is the fixed reviewed preview; new is the actual production candidate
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
 def load(url,y,params=''):
    p.goto(url+'?year='+str(y)+params,wait_until='domcontentloaded',timeout=90000)
    p.wait_for_function("y=>document.getElementById('workspace').dataset.atlasReady==='true'&&atlasStoryBridge.currentYear()===y",arg=y,timeout=90000)
 def selected(rid,y):
    p.wait_for_function("([id,y])=>atlasStoryBridge.selectedEventId()===id&&atlasStoryBridge.currentYear()===y",arg=[rid,y])
    assert p.locator(f'#map [data-route-id="{rid}"]').count()==1
    assert p.locator(f'#map [data-long-route-endpoint="{rid}"]').count()==2
 def map_ready():
    if p.locator('#resetDossier').is_visible():click('#resetDossier')
    p.wait_for_function("()=>!document.querySelector('.map-stage').inert")
 def settle():
    p.wait_for_function("()=>!window.__eighteenthSpatialHost.map._animatingZoom&&!window.__eighteenthSpatialHost.map._panAnim?._inProgress")
 def frame():
    return p.evaluate("()=>{const m=window.__eighteenthSpatialHost.map,c=m.getCenter(),s=m.getSize(),b=m.getContainer().getBoundingClientRect();return {year:atlasStoryBridge.currentYear(),center:[c.lat,c.lng],zoom:m.getZoom(),size:[s.x,s.y],rect:[b.x,b.y,b.width,b.height]};}")
 def simultaneous(active,y,required):
    map_ready()
    if not touch:p.mouse.move(5,5)
    def pixels():
      hits=[]
      for r in required:
        found=None
        for a,z in reversed(list(zip(r['segments'][0],r['segments'][0][1:]))):
          found=p.evaluate(PIXEL,[r['id'],a,z])
          if found and p.evaluate(PAIR,[r['id'],r['segments'],a,z]):break
          found=None
        hits.append(found)
      return hits
    views=[([5,12],3),([5,20],2),([0,30],3),([12,-5],3),([-10,20],3),([18,5],3),([30,-10],4)]
    if len(required)==1:
      pts=required[0]['segments'][0]
      views.extend(([(a[0]+b[0])/2,(a[1]+b[1])/2],zoom) for a,b in zip(pts,pts[1:]) for zoom in (4,5,6))
    for center,zoom in views:
      p.evaluate("([c,z])=>{const m=window.__eighteenthSpatialHost.map;m.invalidateSize({pan:false});m.setView(c,z,{animate:false});}",[center,zoom])
      for _ in range(12):
        settle();one=pixels();fa=frame();p.wait_for_timeout(100);two=pixels();fb=frame()
        if all(one) and one==two and len({(q['x'],q['y']) for q in two})==len(required) and fa==fb and fa['year']==y:
          third=pixels();fc=frame()
          if third==two and fc==fb:
            return {r['id']:q for r,q in zip(required,two)},fb
          print('FRAME RECHECK',y,[r['id'] for r in required],two,third,fb,fc,flush=True)
    raise AssertionError((y,'simultaneous topmost pixels absent',[r['id'] for r in required],one,two))
 def pointer(q):
    p.touchscreen.tap(q['x'],q['y']) if touch else p.mouse.click(q['x'],q['y'])
 def section(story,section_id,check_new=False):
    p.locator(f'.major-story-article[data-story-id="{story}"]').wait_for(state='visible')
    p.wait_for_function("s=>{const b=document.getElementById('dossierBody').getBoundingClientRect(),e=document.getElementById('story-section-'+s)?.getBoundingClientRect();return e&&e.top<=b.bottom&&e.bottom>b.top;}",arg=section_id)
    if check_new:
      assert all(q in p.locator('#story-section-'+section_id).inner_text() for q in next(v for v in f['deltas'] if v['section_id']==section_id)['paragraphs'])
 def public_copy(text):
    assert all(x not in text for x in ('待独审','未取得','后续若取得','仍待账册','保护当局以紧急状态','本展把','不能把','尚未核查')),text
 def hover_copy(r,q,y):
    if touch or r['id'] not in ids:return
    # Real mouse on the already verified topmost route stroke.
    expected=p.evaluate("r=>({title:window.AtlasReaderCopy.routeTitle(r.name,r.id),summary:window.AtlasReaderCopy.routeNarrative(r).replace(/\\s+/g,' ').slice(0,56)})",r)
    assert expected['summary'] and r['note'][:12] in expected['summary']
    p.mouse.move(q['x'],q['y'])
    tooltip=p.locator('#map .leaflet-tooltip.atlas-hover').filter(has=p.locator('strong',has_text=expected['title']))
    tooltip.wait_for(state='visible')
    summary=tooltip.locator('.atlas-hover-summary').inner_text()
    assert summary==expected['summary'],(r['id'],summary,expected)
    public_copy(tooltip.inner_text())
    print('PASS actual hover copy',y,r['id'],flush=True)
 def archive(r,y):
    selected(r['id'],y)
    if r['id'] not in ids:return
    body=p.locator('#dossierBody')
    narrative=body.locator(':scope > p').first.inner_text()
    expected=p.evaluate("r=>window.AtlasReaderCopy.routeNarrative(r)",r)
    assert narrative==expected and r['note'][:12] in narrative,(r['id'],narrative,expected)
    public_copy(narrative)
    print('PASS actual archive introduction copy',y,r['id'],flush=True)
    detail=p.locator('#dossierBody details.source-details').filter(has=p.locator('summary',has_text='同期记录'))
    assert detail.count()==1
    if not detail.evaluate('e=>e.open'):
      e=detail.locator('summary');e.tap() if touch else e.click()
    rows=detail.locator('li').all_text_contents()
    public_copy(body.inner_text())
    assert len(rows)==len(r['annual_records'])
    assert all(str(o['year'])+'年 · '+(str(o['value'])+'条到港记录' if o['kind']=='port_arrivals' else str(o['value'])+' '+o['unit']) in row and o['source_id'] in row and p.evaluate("x=>window.AtlasReaderCopy.routeLocator(x)",o['locator']) in row for o,row in zip(r['annual_records'],rows)),rows
 def story_return(r,y,section_index=0):
    rid=r['id'];link=r['story_links'][section_index];story=link['story_id'];section_id=link['section_id']
    click(f'[data-long-route-id="{rid}"][data-long-route-story="{story}"][data-long-route-section="{section_id}"]')
    section(story,section_id,rid in ids)
    q=parse_qs(urlparse(p.url).query)
    assert q.get('route')==[rid] and q.get('section')==[section_id] and q.get('year')==[str(y)],q
    p.reload(wait_until='domcontentloaded');section(story,section_id,rid in ids)
    click('.major-story-header [data-story-return]');selected(rid,y)
 try:
    load(base,1863);before=p.evaluate("atlasStoryBridge.publicRouteAuditCatalog()")
    load(new,1863);after=restore_lr02_public_rows(p.evaluate("atlasStoryBridge.publicRouteAuditCatalog()"))
    assert p.evaluate("matchMedia('(pointer:coarse)').matches")==touch
    from bengal_jute_browser_expectations import checked_public_rows as juterows,restore_catalog as juterestore
    import hbc_fur_browser_expectations as hbc
    live_raw=restore_lr02_catalog(ctx.request.get(new+f['catalog_path']).json())
    jid=juterows(after,live_raw)|hbc.checked_public_rows(after,live_raw)
    after=[x for x in after if x['route']['id'] not in jid]
    assert [x for x in after if x['route']['id'] not in ids]==before
    assert {x['route']['id'] for x in after if x['route']['id'] in ids}==ids
    oldcat=ctx.request.get(base+f['catalog_path']).json();live=juterestore(hbc.restore_catalog(live_raw))
    assert len(oldcat['routes'])==63 and len(live['routes'])==65
    assert [r for r in live['routes'] if r['id'] not in ids]==oldcat['routes']
    assert [s for s in live['sources'] if s['id'] not in {q['id'] for q in f['sources']}]==oldcat['sources']
    assert [r for r in live['routes'] if r['id'] in ids]==routes
    assert ctx.request.get(new+'data/stories/serial/index.json').json()==ctx.request.get(base+'data/stories/serial/index.json').json()
    for y in (1862,1863,1864,1865,1866):
      load(new,y)
      for mode in ('showYearEventsOnly','showRollingFourYears','showDecadeEventsToYear'):
        click('#'+mode)
        for r in routes:
          rid=r['id'];expected=int(y in r['valid_years'])
          for attr in ('data-route-id','data-route-visual-id'):assert p.locator(f'#map [{attr}="{rid}"]').count()==expected,(y,mode,attr,rid)
          assert p.locator(f'#map [data-long-route-endpoint="{rid}"]').count()==expected*2
    def original_entry(url,e):
      load(url,e['year'])
      click('#eventList [data-eid="'+e['event']+'"]')
      p.wait_for_function("id=>atlasStoryBridge.selectedEventId()===id",arg=e['event'])
      click('#dossierBody [data-story-open="'+sid+'"]')
      p.locator(f'.major-story-article[data-story-id="{sid}"]').wait_for(state='visible')
    def original_event(e):
      p.wait_for_function("([y,id])=>atlasStoryBridge.currentYear()===y&&atlasStoryBridge.selectedEventId()===id",arg=[e['year'],e['event']])
    for e in f['origin_entries']:
      original_entry(base,e)
      for r in routes:assert p.locator('#story-section-'+e['section']+f' [data-long-route-jump="{r["id"]}"]').count()==0
      click('.major-story-header [data-story-return]');original_event(e)
      print('PASS BASE REAL ORIGINAL EVENT',e,flush=True)
    logs=[]
    for y in f['years']:
      active=[r for r in live['routes'] if y in r['valid_years']]
      assert [r['id'] for r in active if r['id'] not in ids]==f['old_active'][str(y)]
      load(new,y)
      for i,r in enumerate(active):
        required=active
        for other in active:
          assert p.locator(f'#map [data-route-id="{other["id"]}"]').count()==1
          assert p.locator(f'#map [data-long-route-endpoint="{other["id"]}"]').count()==2
        hits,fr=simultaneous(active,y,required)
        current=frame()
        if current!=fr:
          print('RECHECK FRAME',r['id'],fr,current,flush=True)
          hits,fr=simultaneous(active,y,required)
        assert frame()==fr,(r['id'],fr,frame())
        p.screenshot(path=str(out/f'editor145-cotton-{os.environ["ATLAS_DEVICE"]}-{y}-{r["id"]}.png'))
        hover_copy(r,hits[r['id']],y)
        pointer(hits[r['id']]);archive(r,y)
        story_return(r,y,0)
        if r['id'] in ids:
          for si in (1,2):story_return(r,y,si)
        logs.append(dict(year=y,id=r['id'],pixels=hits,frame=fr))
        print('PASS PHYSICAL COEXISTENCE AND REFRESH',y,r['id'],flush=True)
    for r in routes:
      for e in f['origin_entries']:
        rid=r['id'];original_entry(new,e)
        click('#story-section-'+e['section']+f' [data-long-route-jump="{rid}"]')
        selected(rid,e['route_year']);archive(r,e['route_year'])
        click('[data-story-back]');section(sid,e['section'],True)
        click('.major-story-header [data-story-return]');original_event(e)
        print('PASS ORIGINAL STORY TO MAP AND BACK TO SECTION AND EVENT',rid,e,flush=True)
    (out/f'editor145-cotton-{os.environ["ATLAS_DEVICE"]}.json').write_text(json.dumps(logs,indent=2))
    print('PASS Bombay cotton two routes, six measurements, all active old routes same viewport, three sections and original event return',flush=True)
 finally:
    try:ctx.close()
    finally:b.close()
