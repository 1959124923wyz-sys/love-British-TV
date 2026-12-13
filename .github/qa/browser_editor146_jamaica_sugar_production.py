#!/usr/bin/env python3
"""Production release candidate: actual static files, real native pointer events; no network interception."""
import json,os
from pathlib import Path
from lr02_period_browser_compat import restore_catalog as restore_lr02_catalog, restore_public_rows as restore_lr02_public_rows
from urllib.parse import parse_qs,urlparse
from playwright.sync_api import sync_playwright
f=json.loads(Path('.github/qa/editor146-jamaica-sugar-evidence.json').read_text(encoding='utf8'))
routes=f['routes'];ids={r['id'] for r in routes};sid='E6-T08';ss='law-1696'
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
 def simultaneous(active,y):
    map_ready()
    p.evaluate("()=>{const m=window.__eighteenthSpatialHost.map;m.invalidateSize({pan:false});m.setView([40,-32],4,{animate:false});}")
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
 def pointer(q):
    p.touchscreen.tap(q['x'],q['y']) if touch else p.mouse.click(q['x'],q['y'])
 def section(story,section_id,check_new=False):
    p.locator(f'.major-story-article[data-story-id="{story}"]').wait_for(state='visible')
    p.wait_for_function("s=>{const b=document.getElementById('dossierBody').getBoundingClientRect(),e=document.getElementById('story-section-'+s)?.getBoundingClientRect();return e&&e.top<=b.bottom&&e.bottom>b.top;}",arg=section_id)
    if check_new:
      assert all(t in p.locator('#story-section-'+section_id).inner_text() for t in f['paragraphs'])
 def public_copy(text):
    assert '账中所列为选定个船或庄园糖货记录' not in text,text
    assert '80 puncheons' not in text and '1790年同页Hampden' not in text,text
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
    assert len(rows)==len(r['annual_records'])
    assert all(str(o['year'])+'年 · '+(str(o['value'])+'条到港记录' if o['kind']=='port_arrivals' else str(o['value'])+' '+o['unit']) in row and o['source_id'] in row and o['locator'] in row for o,row in zip(r['annual_records'],rows)),rows
 def story_return(r,y):
    rid=r['id'];link=r['story_links'][0];story=link['story_id'];section_id=link['section_id']
    click(f'[data-long-route-id="{rid}"][data-long-route-story="{story}"][data-long-route-section="{section_id}"]')
    section(story,section_id,rid in ids)
    q=parse_qs(urlparse(p.url).query)
    assert q.get('route')==[rid] and q.get('section')==[section_id] and q.get('year')==[str(y)],q
    p.reload(wait_until='domcontentloaded');section(story,section_id,rid in ids)
    click('.major-story-header [data-story-return]');selected(rid,y)
 try:
    load(base,1754);before=p.evaluate("atlasStoryBridge.publicRouteAuditCatalog()")
    load(new,1754);after=restore_lr02_public_rows(p.evaluate("atlasStoryBridge.publicRouteAuditCatalog()"))
    assert p.evaluate("matchMedia('(pointer:coarse)').matches")==touch
    from zanzibar_browser_expectations import checked_public_rows as zrows,restore_catalog as zrestore,restore_manifest as zmanifest
    zid=zrows(after,restore_lr02_catalog(ctx.request.get(new+f['catalog_path']).json()))
    after=[x for x in after if x['route']['id'] not in zid]
    assert [x for x in after if x['route']['id'] not in ids]==before
    assert {x['route']['id'] for x in after if x['route']['id'] in ids}==ids
    oldcat=ctx.request.get(base+f['catalog_path']).json()
    live=zrestore(restore_lr02_catalog(ctx.request.get(new+f['catalog_path']).json()))
    assert [r for r in live['routes'] if r['id'] not in ids]==oldcat['routes']
    assert [s for s in live['sources'] if s['id'] not in {q['id'] for q in f['sources']}]==oldcat['sources']
    assert [r for r in live['routes'] if r['id'] in ids]==[{**r,'publication_review':'approved'} for r in routes]
    assert zmanifest(ctx.request.get(new+'data/stories/serial/index.json').json())==ctx.request.get(base+'data/stories/serial/index.json').json()
    for y in sorted({v for year in f['years'] for v in (year-1,year,year+1)}):
      load(new,y)
      for mode in ('showYearEventsOnly','showRollingFourYears','showDecadeEventsToYear'):
        click('#'+mode)
        for r in routes:
          rid=r['id'];expected=int(y in r['valid_years'])
          for attr in ('data-route-id','data-route-visual-id'):assert p.locator(f'#map [{attr}="{rid}"]').count()==expected,(y,mode,attr,rid)
          assert p.locator(f'#map [data-long-route-endpoint="{rid}"]').count()==expected*2
    load(base,1696,'&story='+sid+'&event=1690S-E090')
    p.locator(f'.major-story-article[data-story-id="{sid}"]').wait_for(state='visible')
    assert p.locator('#story-section-'+ss).count()==1
    for r in routes:assert p.locator('#story-section-'+ss+f' [data-long-route-jump="{r["id"]}"]').count()==0
    logs=[]
    for y in f['years']:
      active=[r for r in live['routes'] if y in r['valid_years']]
      assert [r['id'] for r in active if r['id'] not in ids]==f['old_active'][str(y)]
      load(new,y)
      for i,r in enumerate(active):
        hits,fr=simultaneous(active,y)
        for other in active:
          assert p.locator(f'#map [data-route-id="{other["id"]}"]').count()==1
          assert p.locator(f'#map [data-long-route-endpoint="{other["id"]}"]').count()==2
        assert frame()==fr
        p.screenshot(path=str(out/f'editor146-{os.environ["ATLAS_DEVICE"]}-{y}-{r["id"]}.png'))
        hover_copy(r,hits[i],y)
        pointer(hits[i]);archive(r,y);story_return(r,y)
        logs.append(dict(year=y,id=r['id'],pixels=hits,frame=fr))
        print('PASS PHYSICAL COEXISTENCE AND REFRESH',y,r['id'],flush=True)
    for r in routes:
      rid=r['id']
      load(new,1696,'&story='+sid+'&event=1690S-E090')
      p.locator(f'.major-story-article[data-story-id="{sid}"]').wait_for(state='visible')
      click('#story-section-'+ss+f' [data-long-route-jump="{rid}"]')
      selected(rid,r['valid_years'][0])
      click('[data-story-back]');section(sid,ss,True)
      click('.major-story-header [data-story-return]')
      p.wait_for_function("()=>atlasStoryBridge.currentYear()===1696&&atlasStoryBridge.selectedEventId()==='1690S-E090'")
      print('PASS ORIGINAL STORY TO MAP AND BACK TO SECTION AND EVENT',rid,flush=True)
    (out/f'editor146-{os.environ["ATLAS_DEVICE"]}.json').write_text(json.dumps(logs,indent=2))
    print('PASS production candidate native mouse/touch, same-screen new routes and LR38, 12 direction-year records, E6-T08 both directions and refresh',flush=True)
 finally:
    try:ctx.close()
    finally:b.close()
