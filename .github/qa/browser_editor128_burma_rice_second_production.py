#!/usr/bin/env python3
"""Actual 76-route baseline and 78-route candidate, desktop mouse/simulated touch, no injected data."""
import json,os,copy
import burma_rice_reader_copy_browser_expectations as reader_copy
import east_africa_trade_browser_expectations as east
from pathlib import Path
from urllib.parse import parse_qs,urlparse
from playwright.sync_api import sync_playwright
f=json.loads(Path('.github/qa/editor128-burma-rice-second-evidence.json').read_text(encoding='utf8'))
routes={r['id']:r for r in f['routes']};ids=set(routes);sid=f['story_id']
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
 def section(s,check=True):
    p.locator(f'.major-story-article[data-story-id="{sid}"]').wait_for(state='visible')
    p.wait_for_function("s=>{const b=document.getElementById('dossierBody').getBoundingClientRect(),e=document.getElementById('story-section-'+s)?.getBoundingClientRect();return e&&e.top<=b.bottom&&e.bottom>b.top;}",arg=s)
    if check and not reader_copy.assert_section(p,s):
      for para in next(v for v in f['deltas'] if v['section_id']==s)['paragraphs']:
        assert para in p.locator('#story-section-'+s).inner_text(),s
 def entry(url):
    e=f['origin_entry'];load(url,e['year']);click('#eventList [data-eid="'+e['event']+'"]');selected(e['event'],e['year'])
    click('#dossierBody [data-story-open="'+sid+'"]')
    p.locator(f'.major-story-article[data-story-id="{sid}"]').wait_for(state='visible')
    assert p.locator('.major-story-article [data-story-event]').count()>=13
 def return_event():
    click('.major-story-header [data-story-return]');selected(f['origin_entry']['event'],f['origin_entry']['year'])
 def map_ready():
    if p.locator('#resetDossier').is_visible():click('#resetDossier')
    p.wait_for_function("()=>!document.querySelector('.map-stage').inert")
 def stable(targets,zoom,center):
    map_ready()
    if not touch:p.mouse.move(5,5)
    p.evaluate("([c,z])=>{const m=window.__eighteenthSpatialHost.map;m.invalidateSize({pan:false});m.setView(c,z,{animate:false});}",[center,zoom])
    for _ in range(25):
      p.wait_for_function("()=>!window.__eighteenthSpatialHost.map._animatingZoom&&!window.__eighteenthSpatialHost.map._panAnim?._inProgress")
      q=[p.evaluate(PIXEL,[rid,a,z]) for rid,a,z in targets]
      p.wait_for_timeout(100)
      if all(q) and len({(v['x'],v['y']) for v in q})==len(q) and q==[p.evaluate(PIXEL,[rid,a,z]) for rid,a,z in targets]:return q
    return None
 def hit(r,y,side):
    a,z=(r['segments'][0][:2] if side==0 else r['segments'][0][-2:])
    center=[(a[0]+z[0])/2,(a[1]+z[1])/2]
    for zoom in (5,6,4,3,7):
      q=stable([(r['id'],a,z)],zoom,center)
      if q and p.evaluate(PAIR,[r['id'],r['segments'],a,z]):
        point(q[0]);selected(r['id'],y);return q[0]
    raise AssertionError(('no stable shore pixel',r['id'],y,side))
 def archive(r,y):
    rid=r['id'];selected(rid,y)
    assert p.locator(f'#map [data-long-route-endpoint="{rid}"]').count()==2
    detail=p.locator('#dossierBody details.source-details').filter(has=p.locator('summary',has_text='同期记录'))
    assert detail.count()==1
    if not detail.evaluate('e=>e.open'):
      el=detail.locator('summary');el.tap() if touch else el.click()
    rows=detail.locator('li').all_text_contents()
    assert len(rows)==len(r['annual_records'])
    for o,row in zip(r['annual_records'],rows):
      assert str(o['year'])+'年' in row and o['unit'] in row and o['source_id'] in row,row
      if o['kind']=='trade_confirmed':assert o['value'] is None and 'null' not in row and 'None' not in row,row
      else:assert str(o['value']) in row,row
 def route_story(r,y,s,refresh=False):
    rid=r['id'];click(f'[data-long-route-id="{rid}"][data-long-route-story="{sid}"][data-long-route-section="{s}"]');section(s)
    q=parse_qs(urlparse(p.url).query);assert q.get('route')==[rid] and q.get('section')==[s] and q.get('year')==[str(y)],q
    if refresh:p.reload(wait_until='domcontentloaded');section(s)
    click('.major-story-header [data-story-return]');selected(rid,y)
 def same_view(y,rs,side,center):
    load(new,y);click('#showYearEventsOnly')
    targets=[(r['id'],*(r['segments'][0][:2] if side==0 else r['segments'][0][-2:])) for r in rs]
    for zoom in (5,6,4,7,3):
      q=stable(targets,zoom,center)
      if q and all(p.evaluate(PAIR,[r['id'],r['segments'],a,z]) for r,(_,a,z) in zip(rs,targets)):break
    else:raise AssertionError(('no independently selectable shared-view strokes',y,targets))
    p.screenshot(path=str(out/f'editor128-burma-second-{os.environ["ATLAS_DEVICE"]}-{y}-same-view.png'))
    for i,r in enumerate(rs):
      q=stable(targets,zoom,center);assert q
      point(q[i]);selected(r['id'],y)
      if r['id'] in ids:archive(r,y)
    print('PASS SAME VIEW DISTINCT NATIVE CLICKS',y,[r['id'] for r in rs],flush=True)
 try:
    oldcat=ctx.request.get(base+f['catalog_path']).json();live_raw=ctx.request.get(new+f['catalog_path']).json();live=east.restore_catalog(live_raw)
    assert len(oldcat['routes'])==76 and len(live['routes'])==78
    assert live['routes']==oldcat['routes']+f['routes'] and live['sources']==oldcat['sources']+f['sources']
    oldstory=ctx.request.get(base+f['article_path']).json();story=ctx.request.get(new+f['article_path']).json()
    restored=reader_copy.restore_article(story);assert len(restored['sections'])==15
    for delta in f['deltas']:
      s=next(s for s in restored['sections'] if s['id']==delta['section_id'])
      for k in ('paragraphs','source_keys'):
        assert s[k][-len(delta[k]):]==delta[k];del s[k][-len(delta[k]):]
    assert restored['sources'][-len(f['article_sources']):]==f['article_sources'];del restored['sources'][-len(f['article_sources']):]
    assert restored['topic_source_claims'][-len(f['claims']):]==f['claims'];del restored['topic_source_claims'][-len(f['claims']):]
    assert restored==oldstory
    entry(base);assert all(p.locator(f'[data-long-route-jump="{rid}"]').count()==0 for rid in ids);return_event()
    print('PASS ORIGINAL BASE T011 EVENT -> ARTICLE -> EVENT',flush=True)
    entry(new);return_event()
    load(base,1918);before=p.evaluate("atlasStoryBridge.publicRouteAuditCatalog()")
    load(new,1918);after=p.evaluate("atlasStoryBridge.publicRouteAuditCatalog()")
    assert p.evaluate("matchMedia('(pointer:coarse)').matches")==touch
    extra=east.checked_public_rows(after,live_raw);after=[q for q in after if q['route']['id'] not in extra]
    assert [q for q in after if q['route']['id'] not in ids]==before
    assert [q for q in after if q['route']['id'] in ids]==[{'year':r['year'],'mode':'rolling4','route':r} for r in sorted(f['routes'],key=lambda r:r['year'])]
    for y in (1913,1914,1915,1916,1917,1918,1919):
      load(new,y)
      for mode in ('showYearEventsOnly','showRollingFourYears','showDecadeEventsToYear'):
        click('#'+mode)
        for rid,r in routes.items():
          ex=int(y in r['valid_years'])
          for attr in ('data-route-id','data-route-visual-id'):assert p.locator(f'#map [{attr}="{rid}"]').count()==ex,(y,mode,rid,attr)
          assert p.locator(f'#map [data-long-route-endpoint="{rid}"]').count()==2*ex
    same_view(1918,list(routes.values()),0,[14.5,94.5])
    for rid,r in routes.items():
      for y in r['valid_years']:
        load(new,y)
        for side in (0,1):
          hit(r,y,side);archive(r,y)
          p.screenshot(path=str(out/f'editor128-burma-second-{os.environ["ATLAS_DEVICE"]}-{rid}-{y}-{side}.png'))
        route_story(r,y,'t011-1',refresh=True)
      entry(new);click(f'#story-section-t011-1 [data-long-route-jump="{rid}"]');archive(r,r['year'])
      click('[data-story-back]');section('t011-1');return_event()
      for y in (1915,1916,1919):
        load(new,y,'&route='+rid+'&story='+sid+'&section=t011-1')
        assert p.locator(f'#map [data-route-id="{rid}"]').count()==0
        assert p.locator('.major-story-article').count()==0
      print('PASS BOTH SHORES, EVERY OBSERVED YEAR, ORIGINAL T011-1 AND REFRESH',rid,flush=True)
    # Old four routes are still physically clickable with their original years and sources.
    for r in oldcat['routes']:
      if r['id'] not in ('LR128-BURMA-RICE-INDIA','LR128-BURMA-RICE-UK','LR128-BURMA-RICE-HONG-KONG','LR128-BURMA-RICE-DUTCH-EAST-INDIES'):continue
      load(new,r['year']);hit(r,r['year'],0);archive(r,r['year'])
      click(f'[data-long-route-id="{r["id"]}"][data-long-route-story="{sid}"][data-long-route-section="t011-1"]')
      section('t011-1');click('.major-story-header [data-story-return]');selected(r['id'],r['year'])
      entry(new);click(f'#story-section-t011-1 [data-long-route-jump="{r["id"]}"]');archive(r,r['year'])
      click('[data-story-back]');section('t011-1');return_event()
      print('PASS REVISED T011-1 ORIGINAL EVENT -> ROUTE -> ARTICLE -> EVENT',r['id'],flush=True)
    print('PASS all six Burma markets',os.environ['ATLAS_DEVICE'],flush=True)
 finally:
    ctx.close();b.close()
