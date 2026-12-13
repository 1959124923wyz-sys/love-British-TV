#!/usr/bin/env python3
"""Open one un-migrated LR01 card by a real map click and compare old production UI."""
import difflib,os
from pathlib import Path
from playwright.sync_api import sync_playwright

BASE=os.environ.get('ATLAS_BASE_URL','http://127.0.0.1:8766/')
NEW=os.environ.get('ATLAS_NEW_URL','http://127.0.0.1:8765/')
OUT=Path('browser-smoke-results');OUT.mkdir(exist_ok=True)
PIXEL="""([id,a,b])=>{const h=document.querySelector('#map [data-route-id="'+id+'"]'),rect=document.querySelector('#map').getBoundingClientRect(),m=window.__eighteenthSpatialHost.map,z=m.getZoom();if(!h||!h.getScreenCTM())return null;const x=m.project(a,z),y=m.project(b,z);for(const f of [.5,.4,.6,.3,.7,.2,.8]){const pos=m.latLngToContainerPoint(m.unproject([x.x+(y.x-x.x)*f,x.y+(y.y-x.y)*f],z)),xx=Math.round(rect.left+pos.x),yy=Math.round(rect.top+pos.y);if(xx<=rect.left+8||xx>=rect.right-8||yy<=rect.top+8||yy>=rect.bottom-8||document.elementFromPoint(xx,yy)!==h)continue;const q=h.ownerSVGElement.createSVGPoint();q.x=xx;q.y=yy;if(h.isPointInStroke(q.matrixTransform(h.getScreenCTM().inverse())))return {x:xx,y:yy};}return null;}"""
def normalize(s):return '\n'.join(x.strip() for x in s.splitlines() if x.strip())
with sync_playwright() as pw:
 b=pw.chromium.launch(headless=True,args=['--no-sandbox'])
 try:
  ctx=b.new_context(viewport={'width':1780,'height':1020},has_touch=False,is_mobile=False)
  p=ctx.new_page();p.set_default_timeout(30000)
  results={}
  for label,url in [('original',BASE),('candidate',NEW)]:
   p.goto(url+'?year=1831',wait_until='domcontentloaded',timeout=90000)
   p.wait_for_function("()=>document.getElementById('workspace').dataset.atlasReady==='true'&&atlasStoryBridge.currentYear()===1831",timeout=90000)
   p.wait_for_function("()=>document.querySelector('#map [data-route-id=\"LR01\"]')")
   route=p.evaluate("()=>atlasStoryBridge.longRoute('LR01',1831)")
   assert route and route['valid_years']==[1830,1831,1832],(label,route)
   a,z=route['segments'][0][0:2]
   p.evaluate("([a,z])=>{const m=window.__eighteenthSpatialHost.map;m.invalidateSize({pan:false});m.fitBounds(L.latLngBounds([a,z]),{padding:[120,120],maxZoom:9,animate:false});}",[a,z])
   p.wait_for_function(PIXEL,arg=['LR01',a,z],timeout=30000)
   q=p.evaluate(PIXEL,['LR01',a,z]);assert q,(label,'no real SVG click target')
   p.mouse.click(q['x'],q['y'])
   p.wait_for_function("()=>atlasStoryBridge.selectedEventId()==='LR01'",timeout=20000)
   p.locator('#dossierBody h2').wait_for(state='visible')
   p.wait_for_timeout(300)
   text=p.locator('#dossierBody').inner_text()
   html=p.locator('#dossierBody').inner_html()
   assert '孟加拉鸦片输华贸易走廊' in text
   assert '经营时期：待复核' not in text,(label,text)
   p.screenshot(path=str(OUT/f'editor149-lr01-{label}-real-click.png'))
   results[label]={'text':normalize(text),'html':html,'pixel':q,'title':p.locator('#dossierBody h2').inner_text()}
  if results['original']['text']!=results['candidate']['text']:
   diff='\n'.join(difflib.unified_diff(results['original']['text'].splitlines(),results['candidate']['text'].splitlines(),fromfile='original LR01 card',tofile='candidate LR01 card',lineterm=''))
   raise AssertionError('Unmigrated LR01 visible card differs from original:\n'+diff)
  assert results['original']['title']==results['candidate']['title']
  print('PASS actual pointer opened LR01 on original and candidate; normalized dossier text identical; no invented period placeholder',flush=True)
 finally:b.close()
