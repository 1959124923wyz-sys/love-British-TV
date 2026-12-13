#!/usr/bin/env python3
"""#939: real, separate disk-served before/after. No response interception, forced clicks or layer hiding."""
import json,os,traceback
from pathlib import Path
from urllib.parse import parse_qs,urlparse
from playwright.sync_api import sync_playwright
from editor129_939_copy_expectations import f,restore_catalog
OUT=Path('browser-smoke-results');OUT.mkdir(exist_ok=True)
BASE='http://127.0.0.1:8766/';NEW='http://127.0.0.1:8765/'
TOUCH=os.environ.get('ATLAS_DEVICE')=='touch'
TARGET=os.environ['ATLAS_TARGET'];e=next(q for q in f['entries'] if q['id']==TARGET)
PREFIX='editor129-939-'+TARGET+'-'+('touch' if TOUCH else 'mouse')
PIXEL="""([id,a,b])=>{const h=document.querySelector('#map [data-route-id="'+id+'"]'),rect=document.querySelector('#map').getBoundingClientRect(),m=window.__eighteenthSpatialHost.map,z=m.getZoom();if(!h||!h.getScreenCTM())return null;const x=m.project(a,z),y=m.project(b,z);for(const f of [.5,.4,.6,.3,.7,.2,.8]){const pos=m.latLngToContainerPoint(m.unproject([x.x+(y.x-x.x)*f,x.y+(y.y-x.y)*f],z)),xx=Math.round(rect.left+pos.x),yy=Math.round(rect.top+pos.y);if(xx<=rect.left+8||xx>=rect.right-8||yy<=rect.top+8||yy>=rect.bottom-8||document.elementFromPoint(xx,yy)!==h)continue;const q=h.ownerSVGElement.createSVGPoint();q.x=xx;q.y=yy;if(h.isPointInStroke(q.matrixTransform(h.getScreenCTM().inverse())))return {x:xx,y:yy};}return null;}"""
PAIR="""([id,expected,a,b])=>{const m=window.__eighteenthSpatialHost.map,h=document.querySelector('[data-route-id="'+id+'"]'),v=document.querySelector('[data-route-visual-id="'+id+'"]');if(!h||!v)return false;let hg,vg,layer;m.eachLayer(l=>{const e=l.getElement?.();if(e===h)hg=l.getLatLngs();if(e===v){vg=l.getLatLngs();layer=l;}});const arr=x=>x.map(y=>y.map(p=>[p.lat,p.lng]));if(!hg||!vg||!layer||JSON.stringify(arr(hg))!==JSON.stringify(expected)||JSON.stringify(arr(vg))!==JSON.stringify(expected)||h.getAttribute('d')!==v.getAttribute('d')||!v.getAttribute('stroke-dasharray')||layer.options.smoothFactor!==0)return false;const z=m.getZoom(),x=m.project(a,z),y=m.project(b,z),o=m.getPixelOrigin(),p=L.point((x.x+y.x)/2-o.x,(x.y+y.y)/2-o.y);let best=Infinity;for(const s of layer._parts||[])for(let i=1;i<s.length;i++)best=Math.min(best,L.LineUtil.pointToSegmentDistance(p,s[i-1],s[i]));return best<=2;}"""
END="""([id,i])=>{const h=document.querySelector('#map [data-long-route-endpoint="'+id+'"][data-endpoint-index="'+i+'"]'),m=document.querySelector('#map').getBoundingClientRect();if(!h||!h.getScreenCTM())return null;const r=h.getBoundingClientRect(),inv=h.getScreenCTM().inverse(),c=[];for(let y=Math.ceil(r.top);y<=Math.floor(r.bottom);y++)for(let x=Math.ceil(r.left);x<=Math.floor(r.right);x++){if(x<=m.left+1||x>=m.right-1||y<=m.top+1||y>=m.bottom-1||document.elementFromPoint(x,y)!==h)continue;const q=h.ownerSVGElement.createSVGPoint();q.x=x;q.y=y;const z=q.matrixTransform(inv);if(h.isPointInFill(z)||h.isPointInStroke(z))c.push({x,y,d:(x-r.left-r.width/2)**2+(y-r.top-r.height/2)**2});}c.sort((a,b)=>a.d-b.d);return c.length?{x:c[0].x,y:c[0].y}:null;}"""
FRAME="""()=>{const m=window.__eighteenthSpatialHost.map,c=m.getCenter(),r=m.getContainer().getBoundingClientRect(),v=m.getSize();return {year:atlasStoryBridge.currentYear(),center:[c.lat,c.lng],zoom:m.getZoom(),rect:[r.x,r.y,r.width,r.height],size:[v.x,v.y]};}"""
with sync_playwright() as pw:
 b=pw.chromium.launch(headless=True,args=['--no-sandbox'])
 ctx=b.new_context(viewport={'width':1780,'height':1020},has_touch=TOUCH,is_mobile=False)
 p=ctx.new_page();p.set_default_timeout(30000)
 results=[]
 def click(sel):
    loc=p.locator(sel).first;loc.tap() if TOUCH else loc.click()
 def point(q):
    p.touchscreen.tap(q['x'],q['y']) if TOUCH else p.mouse.click(q['x'],q['y'])
 def ready(y):
    p.wait_for_function("y=>document.getElementById('workspace').dataset.atlasReady==='true'&&atlasStoryBridge.currentYear()===y",arg=y,timeout=90000)
 def load(url,y,tail=''):
    p.goto(url+'?year='+str(y)+tail,wait_until='domcontentloaded',timeout=90000);ready(y)
 def reset():
    if p.locator('#resetDossier').is_visible():click('#resetDossier')
    p.wait_for_function("()=>!document.querySelector('.map-stage').inert")
 def camera(center,zoom):
    reset()
    if not TOUCH:p.mouse.move(5,5)
    p.evaluate("([c,z])=>{const m=window.__eighteenthSpatialHost.map;m.invalidateSize({pan:false});m.setView(c,z,{animate:false});}",[center,zoom])
    p.wait_for_timeout(250)
 def stable(js,args):
    for _ in range(25):
      p.wait_for_function("()=>!window.__eighteenthSpatialHost.map._animatingZoom&&!window.__eighteenthSpatialHost.map._panAnim?._inProgress")
      q=p.evaluate(js,args);p.wait_for_timeout(120)
      if q and q==p.evaluate(js,args):return q
    return None
 def selected(r,y):
    p.wait_for_function("([id,y])=>atlasStoryBridge.selectedEventId()===id&&atlasStoryBridge.currentYear()===y",arg=[r['id'],y])
    assert p.locator(f'#map [data-long-route-endpoint="{r["id"]}"]').count()==2
 def card(r,y,phase,check_details=True):
    selected(r,y)
    body=p.locator('#dossierBody')
    assert body.locator('h2').inner_text()==r['name']
    assert r['date_label'] in body.locator('.dossier-kicker').inner_text()
    ps=body.locator(':scope > p').all_text_contents()
    assert len(ps)>=2 and ps[0]==r['note'] and ps[1]==r['exploitation_mechanism'],(phase,ps)
    for text in ps[:2]:assert text in body.inner_text()
    if phase=='after':
      assert e['before']['note'] not in body.inner_text() and e['before']['exploitation_mechanism'] not in body.inner_text()
    if not check_details:return
    details=body.locator('details.source-details').filter(has=p.locator('summary',has_text='同期记录'))
    assert details.count()==1
    if not details.evaluate('e=>e.open'):
      el=details.locator('summary');el.tap() if TOUCH else el.click()
    rows=details.locator('li').all_text_contents()
    assert len(rows)==len(r['annual_records'])
    for o,row in zip(r['annual_records'],rows):
      assert str(o['year'])+'年' in row and str(o['value']) in row and o['locator'] in row and o['source_id'] in row,(phase,row,o)
    refs=body.locator('details.source-details').filter(has=p.locator('summary',has_text='历史文献与详细考证'))
    assert refs.count()==1
    if not refs.evaluate('e=>e.open'):
      el=refs.locator('summary');el.tap() if TOUCH else el.click()
    assert refs.locator('a.source-link').count()==len(r['source_ids'])
    cat=ctx.request.get((NEW if phase=='after' else BASE)+f['catalog_path']).json()
    expected=[next(s['url'] for s in cat['sources'] if s['id']==sid) for sid in r['source_ids']]
    assert refs.locator('a.source-link').evaluate_all("els=>els.map(e=>e.getAttribute('href'))")==expected
 def story_roundtrip(r,y,refresh=False):
    l=r['story_links'][0];rid=r['id'];sid=l['story_id'];sec=l['section_id']
    click(f'[data-long-route-id="{rid}"][data-long-route-story="{sid}"][data-long-route-section="{sec}"]')
    p.locator(f'.major-story-article[data-story-id="{sid}"]').wait_for(state='visible')
    p.wait_for_function("s=>{const b=document.getElementById('dossierBody').getBoundingClientRect(),e=document.getElementById('story-section-'+s)?.getBoundingClientRect();return e&&e.top<=b.bottom&&e.bottom>b.top;}",arg=sec)
    q=parse_qs(urlparse(p.url).query);assert q.get('route')==[rid] and q.get('section')==[sec] and q.get('year')==[str(y)]
    if refresh:
      p.reload(wait_until='domcontentloaded');ready(y)
      p.locator(f'.major-story-article[data-story-id="{sid}"]').wait_for(state='visible')
    click('.major-story-header [data-story-return]');selected(r,y)
 def match_frame(a,z):
    assert a['year']==z['year'] and a['zoom']==z['zoom'] and a['rect']==z['rect'] and a['size']==z['size']
    assert all(abs(x-y)<0.03 for x,y in zip(a['center'],z['center'])),(a,z)
 def main_hit(r,y,phase,prior=None):
    rid=r['id'];pts=r['segments'][0];i=(len(pts)-2)//2;a,z=pts[i:i+2]
    center=[(a[0]+z[0])/2,(a[1]+z[1])/2]
    q=None
    for zoom in ([prior['zoom']] if prior else [4,3,5,6]):
      camera(prior['center'] if prior else center,zoom)
      q=stable(PIXEL,[rid,a,z])
      if q and p.evaluate(PAIR,[rid,r['segments'],a,z]):break
      q=None
    assert q,('no physical stroke',phase,rid)
    frame=p.evaluate(FRAME)
    if prior:match_frame(prior,frame)
    if not TOUCH:
      p.mouse.move(q['x'],q['y'])
      p.wait_for_timeout(200)
      tips=p.locator('.leaflet-tooltip:visible').all_text_contents()
      assert any(r['name'] in s for s in tips),('hover title',tips)
    point(q);card(r,y,phase,False)
    p.screenshot(path=str(OUT/f'{PREFIX}-{y}-{phase}-first-screen.png'))
    card(r,y,phase)
    p.screenshot(path=str(OUT/f'{PREFIX}-{y}-{phase}-details.png'))
    story_roundtrip(r,y,True);card(r,y,phase,False)
    return frame,q
 def endpoints(r,y,phase):
    out=[]
    for i,c in enumerate(r['coords']):
      q=None
      for z in (5,6,7,8,9):
        camera(c,z);q=stable(END,[r['id'],i])
        if q:break
      assert q,('endpoint not physically clickable',r['id'],i,y)
      point(q);card(r,y,phase,False);story_roundtrip(r,y)
      out.append({'endpoint':i,'pointer':q,'zoom':z})
    return out
 try:
    old=ctx.request.get(BASE+f['catalog_path']);new=ctx.request.get(NEW+f['catalog_path'])
    assert old.ok and new.ok and restore_catalog(new.json())==old.json()
    year=e['before']['year'];frames={}
    for phase,url,r in [('before',BASE,e['before']),('after',NEW,e['after'])]:
      load(url,year);assert p.evaluate("matchMedia('(pointer:coarse)').matches")==TOUCH
      frame,q=main_hit(r,year,phase,frames.get('before'))
      frames[phase]=frame
      ends=endpoints(r,year,phase)
      results.append({'phase':phase,'year':year,'frame':frame,'line_pointer':q,'endpoints':ends,'details':True,'roundtrip_refresh':True})
      if phase=='after':
        for y in r['valid_years']:
          if y!=year:load(url,y);main_hit(r,y,'after')
        # Real original article entry, then existing section jump and return.
        l=r['story_links'][0];load(url,1699,'&story='+l['story_id']+'&event=1690S-E103')
        p.locator(f'.major-story-article[data-story-id="{l["story_id"]}"]').wait_for(state='visible')
        click(f'#story-section-{l["section_id"]} [data-long-route-jump="{r["id"]}"]');selected(r,l['year'])
        click('[data-story-back]');p.locator(f'.major-story-article[data-story-id="{l["story_id"]}"]').wait_for(state='visible')
    print('PASS #939',TARGET,os.environ.get('ATLAS_DEVICE'),json.dumps(results,ensure_ascii=False),flush=True)
 except Exception:
    traceback.print_exc()
    try:p.screenshot(path=str(OUT/f'{PREFIX}-failure.png'),timeout=5000)
    except Exception:pass
    raise
 finally:
    (OUT/f'{PREFIX}-results.json').write_text(json.dumps(results,ensure_ascii=False,indent=2))
    ctx.close();b.close()
