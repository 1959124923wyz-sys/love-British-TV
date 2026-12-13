#!/usr/bin/env python3
"""Actual desktop mouse and simulated touch, fixed baseline and candidate; no intercepted requests."""
import json,os
import bengal_jute_browser_expectations as jute
from pathlib import Path
from lr02_period_browser_compat import restore_catalog as restore_lr02_catalog, restore_public_rows as restore_lr02_public_rows
from urllib.parse import parse_qs,urlparse
from playwright.sync_api import sync_playwright
f=json.loads(Path('.github/qa/editor147-hbc-fur-evidence.json').read_text(encoding='utf8'))
r=f['routes'][0];rid=r['id'];sid=f['story_id'];oldid=f['legacy_id']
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
 def load(url,y):
    p.goto(url+'?year='+str(y),wait_until='domcontentloaded',timeout=90000)
    p.wait_for_function("y=>document.getElementById('workspace').dataset.atlasReady==='true'&&atlasStoryBridge.currentYear()===y",arg=y,timeout=90000)
 def selected(id,y):
    p.wait_for_function("([id,y])=>atlasStoryBridge.selectedEventId()===id&&atlasStoryBridge.currentYear()===y",arg=[id,y])
    if id==rid:
      assert p.locator(f'#map [data-route-id="{rid}"]').count()==1
      assert p.locator(f'#map [data-long-route-endpoint="{rid}"]').count()==2
 def section(s,check=True):
    p.locator(f'.major-story-article[data-story-id="{sid}"]').wait_for(state='visible')
    p.wait_for_function("s=>{const b=document.getElementById('dossierBody').getBoundingClientRect(),e=document.getElementById('story-section-'+s)?.getBoundingClientRect();return e&&e.top<=b.bottom&&e.bottom>b.top;}",arg=s)
    if check:
      assert all(q in p.locator('#story-section-'+s).inner_text() for q in next(v for v in f['deltas'] if v['section_id']==s)['paragraphs'])
 def entry(url,e):
    load(url,e['year']);click('#eventList [data-eid="'+e['event']+'"]');selected(e['event'],e['year'])
    click('#dossierBody [data-story-open="'+sid+'"]')
    p.locator(f'.major-story-article[data-story-id="{sid}"]').wait_for(state='visible')
 def map_ready():
    if p.locator('#resetDossier').is_visible():click('#resetDossier')
    p.wait_for_function("()=>!document.querySelector('.map-stage').inert")
 def hits(y,side,with_old):
    map_ready()
    if not touch:p.mouse.move(5,5)
    a,z=(r['segments'][0][:2] if side==0 else r['segments'][0][-2:])
    oa,oz=oldsegments[side]
    center=[(a[0]+z[0]+oa[0]+oz[0])/4,(a[1]+z[1]+oa[1]+oz[1])/4]
    for zoom in (6,7,5,8):
      p.evaluate("([c,z])=>{const m=window.__eighteenthSpatialHost.map;m.invalidateSize({pan:false});m.setView(c,z,{animate:false});}",[center,zoom])
      for _ in range(12):
        p.wait_for_function("()=>!window.__eighteenthSpatialHost.map._animatingZoom&&!window.__eighteenthSpatialHost.map._panAnim?._inProgress")
        q=p.evaluate(PIXEL,[rid,a,z]);oq=p.evaluate(PIXEL,[oldid,oa,oz]) if with_old else None
        p.wait_for_timeout(100)
        if q and (not with_old or (oq and oq!=q)) and q==p.evaluate(PIXEL,[rid,a,z]) and (not with_old or oq==p.evaluate(PIXEL,[oldid,oa,oz])) and p.evaluate(PAIR,[rid,r['segments'],a,z]):
          return q,oq
    raise AssertionError(('no stable topmost physical pixels',y,side,with_old,q,oq))
 def archive(y):
    selected(rid,y)
    body=p.locator('#dossierBody')
    assert 'Nonsuch' in body.inner_text() and 'Wivenhoe' in body.inner_text()
    detail=body.locator('details.source-details').filter(has=p.locator('summary',has_text='跨年多船记录'))
    assert detail.count()==1
    if not detail.evaluate('e=>e.open'):
      el=detail.locator('summary');el.tap() if touch else el.click()
    rows=detail.locator('li').all_text_contents()
    assert len(rows)==2
    assert all(str(o['year'])+'年 · '+o['vessel'] in row and o['source_id'] in row and p.evaluate("x=>window.AtlasReaderCopy.routeLocator(x)",o['locator']) in row for o,row in zip(r['observations'],rows)),rows
 def route_story(y,s):
    click(f'[data-long-route-id="{rid}"][data-long-route-story="{sid}"][data-long-route-section="{s}"]');section(s)
    q=parse_qs(urlparse(p.url).query);assert q.get('route')==[rid] and q.get('section')==[s] and q.get('year')==[str(y)],q
    p.reload(wait_until='domcontentloaded');section(s)
    click('.major-story-header [data-story-return]');selected(rid,y)
 try:
    oldcat=ctx.request.get(base+f['catalog_path']).json();live_raw=restore_lr02_catalog(ctx.request.get(new+f['catalog_path']).json());live=jute.restore_catalog(live_raw)
    assert len(oldcat['routes'])==65 and len(live['routes'])==66
    assert [q for q in live['routes'] if q['id']!=rid]==oldcat['routes']
    assert [q for q in live['sources'] if q['id'] not in {s['id'] for s in f['sources']}]==oldcat['sources']
    oldraw=ctx.request.get(base+f['legacy_path']).json();assert oldraw==ctx.request.get(new+f['legacy_path']).json()
    oldsegments=[[[52.5,-79.65],[53.2,-79.7]],[[51.65,2.8],[51.62,1.95]]]
    for e in f['origin_entries']:
      entry(base,e);assert p.locator(f'#story-section-{e["section"]} [data-long-route-jump="{rid}"]').count()==0
      click('.major-story-header [data-story-return]');selected(e['event'],e['year']);print('PASS BASE ORIGINAL ENTRY',e,flush=True)
    load(base,1669);before=p.evaluate("atlasStoryBridge.publicRouteAuditCatalog()")
    load(new,1669);after=restore_lr02_public_rows(p.evaluate("atlasStoryBridge.publicRouteAuditCatalog()"))
    assert p.evaluate("matchMedia('(pointer:coarse)').matches")==touch
    jid=jute.checked_public_rows(after,live_raw)
    assert [q for q in after if q['route']['id']!=rid and q['route']['id'] not in jid]==before
    for y in (1668,1669,1670,1671,1672):
      load(new,y)
      for mode in ('showYearEventsOnly','showRollingFourYears','showDecadeEventsToYear'):
        click('#'+mode);expected=int(y in f['years'])
        for attr in ('data-route-id','data-route-visual-id'):assert p.locator(f'#map [{attr}="{rid}"]').count()==expected,(y,mode,attr)
        assert p.locator(f'#map [data-long-route-endpoint="{rid}"]').count()==expected*2
    for y in f['years']:
      load(new,y)
      for side in (0,1):
        q,oq=hits(y,side,y==1669)
        p.screenshot(path=str(out/f'editor147-hbc-{os.environ["ATLAS_DEVICE"]}-{y}-{side}.png'))
        if oq:
          pointer(oq);selected(oldid,y)
          q,_=hits(y,side,True)
        pointer(q);archive(y)
        print('PASS REAL NATIVE ROUTE PIXELS',y,side,q,oq,flush=True)
      for l in r['story_links']:
        if l['year']==y:route_story(y,l['section_id'])
    for e in f['origin_entries']:
      entry(new,e);click(f'#story-section-{e["section"]} [data-long-route-jump="{rid}"]');archive(e['route_year'])
      click('[data-story-back]');section(e['section']);click('.major-story-header [data-story-return]');selected(e['event'],e['year'])
      print('PASS ORIGINAL EVENT/STORY/MAP/RETURN',e,flush=True)
    print('PASS all LR69',os.environ['ATLAS_DEVICE'],'physical clicks, same-view Nonsuch coexistence, section reload and original event returns',flush=True)
 finally:
    ctx.close();b.close()
