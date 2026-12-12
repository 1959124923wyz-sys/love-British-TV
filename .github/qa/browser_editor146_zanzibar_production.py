#!/usr/bin/env python3
"""Production release candidate: actual static files, real native pointer events; no network interception."""
import json,os
from pathlib import Path
from urllib.parse import parse_qs,urlparse
from playwright.sync_api import sync_playwright
f=json.loads(Path('.github/qa/editor146-zanzibar-production-evidence.json').read_text(encoding='utf8'))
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
 def simultaneous(active,y):
    map_ready()
    p.evaluate("()=>{const m=window.__eighteenthSpatialHost.map;m.invalidateSize({pan:false});m.setView([10,0],3,{animate:false});}")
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
      assert '1913—1917年' in p.locator('#story-section-'+section_id).inner_text()
      assert_revised_section(section_id)
 def assert_revised_section(section_id):
    from east_africa_trade_browser_expectations import editorial
    import re
    v=next(q for q in editorial['sections'] if q['id']==section_id)
    body=p.locator('#story-section-'+section_id)
    # Freeze the two long-link display titles from the original chronology.
    # history-stories.js renders labels >22 characters as eventHeadline(item),
    # but retains the full source label in the button title and the exact event ID.
    short_titles={'E20-T048-CLOVE34':'丁香商品分级政策','E20-T048-DEC37':'丁香法令通过'}
    token=re.compile(r'\[\[([A-Za-z0-9-]+)\|([^\]\n]{1,90})\]\]')
    expected_paragraphs=[]
    for para in v['after']:
      rendered=p.evaluate("s=>window.AtlasReaderCopy.narrative(s)",para)
      assert rendered, (section_id,para)
      expected_paragraphs.append((rendered,token.sub(lambda m:short_titles.get(m[1],m[2]),rendered)))
    paragraphs=body.locator(':scope > p')
    assert paragraphs.count()==len(expected_paragraphs),(section_id,paragraphs.count(),len(expected_paragraphs))
    for i,(rendered,expected) in enumerate(expected_paragraphs):
      node=paragraphs.nth(i)
      links=node.locator('button.story-event-link[data-story-event]')
      expected_links=list(token.finditer(rendered))
      assert links.count()==len(expected_links),(section_id,i)
      for j,match in enumerate(expected_links):
        eid,label=match.groups()
        link=links.nth(j)
        assert link.get_attribute('data-story-event')==eid,(section_id,eid)
        assert link.get_attribute('title')==label,(section_id,eid,label)
        assert link.is_visible() and link.inner_text()==short_titles.get(eid,label),(section_id,eid,link.inner_text())
        if eid in short_titles:
          print('PASS EXACT SHORT EVENT LABEL',section_id,eid,link.inner_text(),flush=True)
      assert node.inner_text()==expected,(section_id,i,expected,node.inner_text())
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
 def story_return(r,y):
    rid=r['id'];link=r['story_links'][0];story=link['story_id'];section_id=link['section_id']
    click(f'[data-long-route-id="{rid}"][data-long-route-story="{story}"][data-long-route-section="{section_id}"]')
    section(story,section_id,rid in ids)
    q=parse_qs(urlparse(p.url).query)
    assert q.get('route')==[rid] and q.get('section')==[section_id] and q.get('year')==[str(y)],q
    p.reload(wait_until='domcontentloaded');section(story,section_id,rid in ids)
    click('.major-story-header [data-story-return]');selected(rid,y)
 try:
    load(base,1913);before=p.evaluate("atlasStoryBridge.publicRouteAuditCatalog()")
    load(new,1913);after=p.evaluate("atlasStoryBridge.publicRouteAuditCatalog()")
    assert p.evaluate("matchMedia('(pointer:coarse)').matches")==touch
    from nigeria_palm_browser_expectations import checked_public_rows as palmrows,restore_catalog as palmrestore
    pid=palmrows(after,ctx.request.get(new+f['catalog_path']).json())
    after=[x for x in after if x['route']['id'] not in pid]
    assert [x for x in after if x['route']['id'] not in ids]==before
    assert {x['route']['id'] for x in after if x['route']['id'] in ids}==ids
    oldcat=ctx.request.get(base+f['catalog_path']).json()
    live=palmrestore(ctx.request.get(new+f['catalog_path']).json())
    assert [r for r in live['routes'] if r['id'] not in ids]==oldcat['routes']
    assert [s for s in live['sources'] if s['id'] not in {q['id'] for q in f['sources']}]==oldcat['sources']
    assert [r for r in live['routes'] if r['id'] in ids]==routes
    before_idx=ctx.request.get(base+'data/stories/serial/index.json').json()
    after_idx=ctx.request.get(new+'data/stories/serial/index.json').json()
    before_topic=next(t for t in before_idx['topics'] if t['id']==sid)
    assert before_topic['public_preview'] and before_topic['publication_review']=='not_submitted'
    assert [t for t in after_idx['topics'] if t['id']!=sid]==[t for t in before_idx['topics'] if t['id']!=sid]
    from east_africa_trade_browser_expectations import restore_article as eastrestore,restore_editorial,editorial
    current=ctx.request.get(new+f['article_path']).json()
    restore_editorial(current,True)
    approved=eastrestore(current)
    prior=ctx.request.get(base+f['article_path']).json()
    assert approved['sections']==prior['sections'] and approved['sources']==prior['sources']
    assert next(t for t in after_idx['topics'] if t['id']==sid)==f['approved_topic']
    for y in sorted({v for year in f['years'] for v in (year-1,year,year+1)}):
      load(new,y)
      for mode in ('showYearEventsOnly','showRollingFourYears','showDecadeEventsToYear'):
        click('#'+mode)
        for r in routes:
          rid=r['id'];expected=int(y in r['valid_years'])
          for attr in ('data-route-id','data-route-visual-id'):assert p.locator(f'#map [{attr}="{rid}"]').count()==expected,(y,mode,attr,rid)
          assert p.locator(f'#map [data-long-route-endpoint="{rid}"]').count()==expected*2
    def original_entry(url):
      load(url,f['origin_year'])
      click('#eventList [data-eid="'+f['origin_event']+'"]')
      p.wait_for_function("id=>atlasStoryBridge.selectedEventId()===id",arg=f['origin_event'])
      click('#dossierBody [data-story-open="'+sid+'"]')
      p.locator(f'.major-story-article[data-story-id="{sid}"]').wait_for(state='visible')
      reader=p.locator(f'.major-story-article[data-story-id="{sid}"]')
      text=reader.inner_text()
      public_copy(text)
      assert all(q in text for q in ('5月19日','防暴公告','非官方多数','1月12日','4月22日','25%','5,015 Tons'))
      assert reader.locator('[id^="story-section-e20-t048-"]').count()==12
      if url==new:
        assert p.evaluate("s=>window.AtlasReaderCopy.narrative(s)",editorial['lead']['after']) in text
        for v in editorial['sections']:assert_revised_section(v['id'])
        p.screenshot(path=str(out/f'editor146-{os.environ["ATLAS_DEVICE"]}-round2-original-entry.png'))
      return reader
    original_entry(base)
    for r in routes:assert p.locator('#story-section-'+ss+f' [data-long-route-jump="{r["id"]}"]').count()==0
    click('.major-story-header [data-story-return]')
    p.wait_for_function("id=>atlasStoryBridge.selectedEventId()===id",arg=f['origin_event'])
    print('PASS ordinary visitor unapproved original event -> revised story -> original event; no candidate route buttons',flush=True)
    # No old long-running line is active in 1913–17; explicitly verify real old line selection in its own year.
    old_route=next(r for r in live['routes'] if r['id']=='LR140-MALAYA-UK')
    load(new,1927)
    old_active=[r for r in live['routes'] if 1927 in r['valid_years']]
    assert old_route in old_active and not any(r['id'] in ids for r in old_active)
    assert all(p.locator(f'#map [data-route-id="{r["id"]}"]').count()==1 for r in old_active)
    hits,fr=simultaneous([old_route],1927)
    pointer(hits[0]);selected(old_route['id'],1927)
    print('PASS real old Malaya route pointer at 1927; no invented same-year clove overlap',flush=True)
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
      original_entry(new)
      click('#story-section-'+ss+f' [data-long-route-jump="{rid}"]')
      selected(rid,r['valid_years'][0])
      click('[data-story-back]');section(sid,ss,True)
      click('.major-story-header [data-story-return]')
      p.wait_for_function("()=>atlasStoryBridge.currentYear()===1948&&atlasStoryBridge.selectedEventId()==='E20-T048-STR48'")
      print('PASS ORIGINAL STORY TO MAP AND BACK TO SECTION AND EVENT',rid,flush=True)
    (out/f'editor146-{os.environ["ATLAS_DEVICE"]}.json').write_text(json.dumps(logs,indent=2))
    print('PASS production candidate native mouse/touch, same-screen candidate routes, exact 17 direction-year records, E20-T048 both directions and refresh in actual production catalog',flush=True)
 finally:
    try:ctx.close()
    finally:b.close()
