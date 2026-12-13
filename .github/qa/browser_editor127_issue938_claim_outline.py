#!/usr/bin/env python3
"""#938: real desktop mouse and desktop touch; compare original and candidate."""
import json, os, math
from pathlib import Path
from collections import Counter
from PIL import Image
from playwright.sync_api import sync_playwright

BASE=os.environ.get('ATLAS_BASE_URL','http://127.0.0.1:8766/')
NEW=os.environ.get('ATLAS_URL','http://127.0.0.1:8765/')
OUT=Path('browser-smoke-results/issue938');OUT.mkdir(parents=True,exist_ok=True)
DATA=Path('data/seventeenth-century-expansive-colonial-claims-1600-1699.geojson')
FEATURES={f['id']:f for f in json.loads(DATA.read_text())['features']}
RETIRED=set(json.loads(Path('data/seventeenth-century-editor43-5ai-localized-geometries-1600-1699.geojson').read_text())['metadata']['unique_original_source_ids'])
IDS=['claim-nova-scotia-scottish-1621','claim-northern-acadia-scots-1629']
WIDE=([37,-72],4); CLOSE=([46,-64.5],6)
key=lambda rid:'colonialClaims:'+rid
AUDIT="()=>window.historicOverlapDossier.getAudit()"
ROWS="""()=>window.__historicOverlapHost.visibleAreaFeatures().filter(x=>x.group==='colonialClaims'&&x.layer.getElement?.()?.classList.contains('atlas-17c-expansive-claim')).map(x=>({id:x.feature.id,feature:x.feature}))"""
FRAME="""()=>{const m=window.__historicOverlapHost.map,c=m.getCenter(),s=m.getSize(),r=m.getContainer().getBoundingClientRect();return {center:[c.lat,c.lng],zoom:m.getZoom(),size:[s.x,s.y],rect:[r.x,r.y,r.width,r.height]}}"""
SETTLED="""()=>{const m=window.__historicOverlapHost.map,c=m.getContainer(),s=m.getSize(),w=document.getElementById('workspace');return !m._animatingZoom&&!m._panAnim?._inProgress&&s.x===c.clientWidth&&s.y===c.clientHeight&&!w.getAnimations({subtree:true}).some(a=>a.transitionProperty==='grid-template-columns'&&a.playState==='running')}"""
STATE="""id=>{
 const q=window.__historicOverlapHost.visibleAreaFeatures().find(x=>x.group==='colonialClaims'&&x.feature.id===id&&x.layer.getElement?.()?.classList.contains('atlas-17c-expansive-claim'));
 if(!q)return null;
 const e=q.layer.getElement(),s=getComputedStyle(e),b=e.getBoundingClientRect();
 return {feature:q.feature,weight:parseFloat(s.strokeWidth),opacity:parseFloat(s.strokeOpacity),dash:s.strokeDasharray,stroke:s.stroke,fill:s.fill,fillOpacity:parseFloat(s.fillOpacity),display:s.display,visibility:s.visibility,pointer:s.pointerEvents,pane:getComputedStyle(e.closest('.leaflet-pane')).zIndex,d:e.getAttribute('d'),bbox:[b.x,b.y,b.width,b.height],layerWeight:q.layer.options.weight,layerOpacity:q.layer.options.opacity,layerDash:q.layer.options.dashArray,layerFillOpacity:q.layer.options.fillOpacity,density:['wide','regional','local'].find(k=>document.getElementById('map').classList.contains('atlas-density-'+k)),hovered:e.matches(':hover'),strokeAttr:e.getAttribute('stroke'),opacityAttr:e.getAttribute('stroke-opacity'),fillOpacityAttr:e.getAttribute('fill-opacity'),dashAttr:e.getAttribute('stroke-dasharray')};
}"""
HIT="""([id,overlap])=>{
 const m=window.__historicOverlapHost.map,records=window.__historicOverlapHost.visibleAreaFeatures();
 const e=records.find(x=>x.group==='colonialClaims'&&x.feature.id===id)?.layer.getElement?.();
 if(!e||!e.getScreenCTM())return null;
 const others=overlap.map(i=>records.find(x=>x.group==='colonialClaims'&&x.feature.id===i)?.layer.getElement?.());
 if(others.some(x=>!x||!x.getScreenCTM()))return null;
 const b=e.getBoundingClientRect(),r=m.getContainer().getBoundingClientRect();
 const inside=(el,x,y)=>{const p=el.ownerSVGElement.createSVGPoint();p.x=x;p.y=y;return el.isPointInFill(p.matrixTransform(el.getScreenCTM().inverse()))};
 let candidates=[];
 for(let x=Math.ceil(Math.max(b.left,r.left+10));x<Math.min(b.right,r.right-10);x+=3)
 for(let y=Math.ceil(Math.max(b.top,r.top+10));y<Math.min(b.bottom,r.bottom-10);y+=3){
   if(document.elementFromPoint(x,y)!==e||!inside(e,x,y)||!others.every(o=>inside(o,x,y)))continue;
   candidates.push({x,y,d:Math.hypot(x-b.left-b.width/2,y-b.top-b.height/2)});
 }
 candidates.sort((a,b)=>a.d-b.d);
 if(!candidates.length)return null;const {x,y}=candidates[0];return {x,y};
}"""
SAMPLES="""id=>{
 const q=window.__historicOverlapHost.visibleAreaFeatures().find(x=>x.group==='colonialClaims'&&x.feature.id===id);
 const e=q?.layer.getElement?.(),r=document.getElementById('map').getBoundingClientRect();
 if(!e||!e.getScreenCTM())return [];
 const n=e.getTotalLength(),mat=e.getScreenCTM(),out=new Map();
 for(let t=1;t<n;t+=1){
  const a=e.getPointAtLength(t);if(!e.isPointInStroke(a))continue;
  const b=a.matrixTransform(mat),x=Math.round(b.x),y=Math.round(b.y);
  if(x<r.left+10||x>r.right-10||y<r.top+10||y>r.bottom-10||document.elementFromPoint(x,y)!==e)continue;
  out.set(x+','+y,[x,y]);
 }
 return [...out.values()];
}"""
GLOW="""id=>{
 const m=window.__historicOverlapHost.map,out=[];
 m.eachLayer(l=>{const e=l.getElement?.();if(!e?.isConnected||!e.classList.contains('atlas-18c-overlap-glow'))return;
  const s=getComputedStyle(e);out.push({id:l.feature?.id,geometry:l.feature?.geometry,d:e.getAttribute('d'),stroke:s.stroke,weight:parseFloat(s.strokeWidth),opacity:parseFloat(s.strokeOpacity),dash:s.strokeDasharray,fill:s.fill,visible:e.getBoundingClientRect().width>0&&e.getBoundingClientRect().height>0});
 });return out;
}"""
def expected(y,giant=False):
 return {rid for rid,f in FEATURES.items() if rid not in RETIRED and f['properties']['start_year']<=y<=f['properties']['end_year'] and (giant or f['properties']['map_presentation']!='optional_maximal_paper_claim')}

def run(browser,origin,version,touch):
 device='touch' if touch else 'mouse'
 ctx=browser.new_context(viewport={'width':1780,'height':1020},has_touch=touch,is_mobile=False,device_scale_factor=1)
 p=ctx.new_page();p.set_default_timeout(30000)
 report={'version':version,'device':device,'default':{},'hover':{},'selected':{},'years':[],'similar':[]}
 stem=version+'-'+device
 def click(selector):
  el=p.locator(selector);assert el.count()==1,(selector,el.count())
  el.tap() if touch else el.click()
 def point(q):
  assert q
  (p.touchscreen.tap if touch else p.mouse.click)(q['x'],q['y'])
 def audit():return p.evaluate(AUDIT)
 def settle():
  p.wait_for_function(SETTLED)
  for _ in range(40):
   a=p.evaluate(FRAME);p.wait_for_timeout(100);b=p.evaluate(FRAME)
   if a==b:return b
  raise AssertionError(('unstable map frame',a,b))
 def ready(y):
  p.wait_for_function("y=>document.getElementById('workspace')?.dataset.atlasReady==='true'&&window.atlasStoryBridge?.currentYear()===y&&window.historicOverlapDossier?.getAudit()?.year===y",arg=y,timeout=120000)
 def load(y):
  p.goto(origin+'?year='+str(y),wait_until='domcontentloaded',timeout=120000);ready(y)
  p.wait_for_function("()=>window.historicOverlapDossier.getAudit().liveAreas>0")
  settle()
 def year(y,button=None):
  if button:click('#'+button)
  else:
   f=p.locator('#jumpYear');f.fill(str(y));f.press('Enter')
  ready(y);settle()
 def reset():
  if p.locator('#resetDossier').is_visible():click('#resetDossier')
  if not touch:p.mouse.move(10,10)
  settle()
 def camera(cam):
  p.evaluate("([c,z])=>{const m=window.__historicOverlapHost.map;m.stop();m.invalidateSize({pan:false});m.setView(c,z,{animate:false})}",list(cam))
  frame=settle();assert frame['zoom']==cam[1],frame
  return frame
 def snap(label):return p.screenshot(path=str(OUT/(stem+'-'+label+'.png')))
 def state(rid):
  x=p.evaluate(STATE,rid);assert x and x['feature']==FEATURES[rid],(rid,x)
  assert x['display']!='none' and x['visibility']=='visible' and x['pointer']!='none'
  return x
 def paint_contract(rid,x,hover=False):
  # Atlas52 !important density paint is the real SVG contract, independent
  # of Leaflet's presentation attributes. CSS and semantic palette remain fixed.
  z=p.evaluate("()=>window.__historicOverlapHost.map.getZoom()")
  density='wide' if z<=4 else 'regional' if z<=6 else 'local'
  assert x['density']==density and x['hovered']==hover,(rid,x,z,hover)
  expected_opacity,expected_fill=({'wide':(.94,.08),'regional':(.72,.04),'local':(1,.14)} if hover else
      {'wide':(.44,.016),'regional':(.72,.04),'local':(x['layerOpacity'],.055)})[density]
  assert abs(x['opacity']-expected_opacity)<.002 and abs(x['fillOpacity']-expected_fill)<.002,(rid,x,density,hover)
  assert abs(x['weight']-x['layerWeight'])<.002,(rid,x)
  assert x['dash']==('6px, 6px' if hover else '3px, 9px'),(rid,x)
  # Check actual paint and unchanged semantic family, not just a nonempty colour.
  color=p.evaluate("k=>window.AtlasMapColors.resolve(k)",FEATURES[rid]['properties']['display_class'])
  rgb=tuple(int(color[i:i+2],16) for i in (1,3,5))
  css='rgb(%d, %d, %d)'%rgb
  assert x['stroke']==x['fill']==css and x['strokeAttr'].lower()==color.lower(),(rid,x,css)
  assert x['pane']=='418' and x['pointer']=='auto' and x['d'],(rid,x)
  return x
 def base_style(rid):
  p.wait_for_timeout(180) # existing .12s CSS transition
  x=state(rid)
  assert x['layerWeight']==(0.85 if version=='baseline' else 1.5),(rid,x)
  assert x['layerOpacity']==(0.22 if version=='baseline' else 0.65),(rid,x)
  assert x['layerDash']=='3 9' and x['layerFillOpacity']==.055,(rid,x)
  assert x['dashAttr']=='3 9' and float(x['opacityAttr'])==x['layerOpacity'] and float(x['fillOpacityAttr'])==.055,(rid,x)
  return paint_contract(rid,x)
 def current_claims(y,giant=False):
  rows=p.evaluate(ROWS);actual={x['id'] for x in rows};want=expected(y,giant)
  assert len(actual)==len(rows) and actual==want,(y,sorted(want-actual),sorted(actual-want))
  assert all(x['feature']==FEATURES[x['id']] for x in rows)
  assert {r for r in IDS if r in actual}==({IDS[0]} if 1621<=y<=1628 else set(IDS) if 1629<=y<=1632 else set())
  return sorted(actual)
 def chosen(rid):
  p.wait_for_function("k=>window.historicOverlapDossier.getAudit().selected===k&&window.historicOverlapDossier.getAudit().focused===k",arg=key(rid))
  a=audit();assert a['open'] and a['glowCount']==2,a
  glow=p.evaluate(GLOW,rid)
  assert len(glow)==1 and glow[0]['id']==rid and glow[0]['geometry']==FEATURES[rid]['geometry'],(rid,glow)
  assert glow[0]['visible'] and glow[0]['d'] and glow[0]['opacity']>=.95 and glow[0]['dash']!='none' and glow[0]['fill']=='none',glow
  card=p.locator(f'[data-historic-overlap-id="{key(rid)}"].is-selected')
  assert card.count()==1 and card.locator('.atlas-18c-overlap-title').inner_text()==FEATURES[rid]['properties']['name']
  assert set(FEATURES[rid]['properties']['source_urls'])<=set(card.locator('a').evaluate_all("els=>els.map(x=>x.getAttribute('href'))"))
  return {'audit':a,'glow':glow[0]}
 try:
  load(1629)
  assert p.evaluate("matchMedia('(pointer:coarse)').matches")==touch
  assert not p.locator('#showDetailedClaimBoundaries').is_checked()
  assert not p.locator('#showMaximalPaperCharters').is_checked()
  current_claims(1629)
  for label,cam in [('wide',WIDE),('close',CLOSE)]:
   reset();frame=camera(cam)
   if label=='wide':
    assert p.evaluate("""()=>{const m=window.__historicOverlapHost.map,b=m.getSize();return [[25,-80],[45,-84],[40.7,-74],[46,-64]].every(ll=>{const p=m.latLngToContainerPoint(ll);return p.x>0&&p.x<b.x&&p.y>0&&p.y<b.y})}"""),frame
   info={rid:base_style(rid) for rid in IDS}
   for rid,x in info.items():assert x['d'] and x['bbox'][2]>0 and x['bbox'][3]>0,(rid,x)
   samples={rid:p.evaluate(SAMPLES,rid) for rid in IDS}
   file=OUT/(stem+'-1629-'+label+'-default.png');p.screenshot(path=str(file))
   im=Image.open(file).convert('RGB')
   report['default'][label]={'frame':frame,'states':info,'samples':{rid:{f'{x},{y}':im.getpixel((x,y)) for x,y in pos} for rid,pos in samples.items()}}
   for rid in IDS:
    reset();camera(cam)
    q=p.evaluate(HIT,[rid,[]]);assert q,(version,device,label,rid,'no topmost actual map pixel')
    if not touch:
     p.mouse.move(q['x'],q['y'])
     p.wait_for_function("""id=>{const r=window.__historicOverlapHost.visibleAreaFeatures().find(x=>x.feature.id===id&&x.group==='colonialClaims'),e=r?.layer.getElement?.();return e&&e.matches(':hover')&&r.layer.options.weight===2.8&&document.querySelector('.leaflet-tooltip.atlas-hover')}""",arg=rid)
     p.wait_for_timeout(180)
     h=state(rid);assert h['layerWeight']==2.8 and h['layerOpacity']==1 and h['layerDash']=='6 6' and h['layerFillOpacity']==.14
     assert h['dashAttr']=='6 6' and float(h['opacityAttr'])==1 and float(h['fillOpacityAttr'])==.14,(rid,h)
     paint_contract(rid,h,True)
     assert h['d']==info[rid]['d'],('hover changed geometry',rid)
     assert p.locator('.leaflet-tooltip.atlas-hover:visible').count()>=1
     report['hover'][label+'-'+rid]=h;snap('1629-'+label+'-'+rid+'-hover')
     p.mouse.move(10,10)
     p.wait_for_function("""([id,v])=>{const e=window.__historicOverlapHost.visibleAreaFeatures().find(x=>x.feature.id===id&&x.group==='colonialClaims')?.layer.getElement?.();return e&&Math.abs(parseFloat(getComputedStyle(e).strokeOpacity)-v)<.02}""",arg=[rid,info[rid]['opacity']])
     base_style(rid)
    q=p.evaluate(HIT,[rid,[]]);point(q)
    p.wait_for_function("k=>window.historicOverlapDossier.getAudit().selected===k",arg=key(rid))
    camera(cam);a=chosen(rid)
    report['selected'][label+'-'+rid]={'pixel':q,'frame':p.evaluate(FRAME),**a}
    snap('1629-'+label+'-'+rid+'-selected')
   # Real click in the geographic overlap of both claims, then the other card.
   reset();camera(cam)
   q=p.evaluate(HIT,[IDS[1],[IDS[0]]]);assert q,('shared interior not directly reachable',version,device,label)
   point(q);p.wait_for_function("keys=>keys.every(k=>window.historicOverlapDossier.getAudit().sourceRecordIds.includes(k))",arg=[key(x) for x in IDS])
   chosen(IDS[1])
   other=p.locator(f'[data-historic-overlap-id="{key(IDS[0])}"] [data-historic-open]')
   if not touch:
    other.hover()
    p.wait_for_function("k=>window.historicOverlapDossier.getAudit().focused===k",arg=key(IDS[0]))
    assert audit()['selected']==key(IDS[1])
    snap('1629-'+label+'-other-card-hover')
    p.mouse.move(10,10)
    p.wait_for_function("k=>window.historicOverlapDossier.getAudit().focused===k",arg=key(IDS[1]))
   other.tap() if touch else other.click()
   chosen(IDS[0]);snap('1629-'+label+'-other-card-selected')
  reset();year(1620)
  for y in range(1620,1634):
   if y!=1620:year(y,'nextYear')
   report['years'].append({'direction':'forward','year':y,'ids':current_claims(y)})
  for y in range(1633,1619,-1):
   if y!=1633:year(y,'prevYear')
   report['years'].append({'direction':'reverse','year':y,'ids':current_claims(y)})
  for y in (1620,1621,1628,1629,1632,1633):
   load(y);p.reload(wait_until='domcontentloaded');ready(y)
   report['years'].append({'direction':'refresh','year':y,'ids':current_claims(y)})
  # Keep an actual selected card across the upper end; no stale selected outline.
  load(1632);camera(CLOSE);point(p.evaluate(HIT,[IDS[1],[]]));chosen(IDS[1])
  year(1633,'nextYear');current_claims(1633)
  assert all(key(r) not in audit()['sourceRecordIds'] for r in IDS),audit()
  assert all(x['id'] not in IDS for x in p.evaluate(GLOW,'')),audit()
  year(1632,'prevYear');current_claims(1632)
  # Lower start of small claim while broad remains, selected object may refresh to broad.
  reset();year(1629);camera(CLOSE);point(p.evaluate(HIT,[IDS[1],[]]));chosen(IDS[1])
  year(1628,'prevYear');current_claims(1628)
  assert key(IDS[1]) not in audit()['sourceRecordIds'] and all(x['id']!=IDS[1] for x in p.evaluate(GLOW,'')),audit()
  year(1629,'nextYear');current_claims(1629)
  # Same renderer, other 17C regions. Exact data, computed stroke and actual dossier.
  for y,rid,cam in [(1629,'claim-newfoundland-island-1610',([49,-56],5)),(1629,'claim-virginia-crown-1625',([38,-79],6)),(1664,'claim-new-york-duke-1664',([43,-76],5)),(1681,'claim-pennsylvania-1681',([41,-78],6))]:
   load(y);current_claims(y);camera(cam);s=base_style(rid)
   q=p.evaluate(HIT,[rid,[]]);assert q,(version,device,rid,'no topmost actual pixel')
   point(q);camera(cam);a=chosen(rid)
   report['similar'].append({'year':y,'id':rid,'style':s,'pixel':q,'selected':a})
   snap(str(y)+'-'+rid+'-selected')
  # Existing optional max paper and detailed mode remain separate; no fill growth.
  load(1629)
  p.locator('#mapModeHelp > summary').click()
  click('#showDetailedClaimBoundaries')
  for rid in IDS:
   s=state(rid);assert s['layerWeight']==2.15 and s['layerOpacity']==.83 and s['layerDash']=='8 7',s
  click('#showDetailedClaimBoundaries')
  click('#showMaximalPaperCharters')
  current_claims(1629,True)
  for rid in expected(1629,True)-expected(1629):
   s=state(rid);assert s['layerWeight']==1.7 and s['layerOpacity']==.69 and s['layerDash']=='4 10' and s['fill']=='none',s
  click('#showMaximalPaperCharters');current_claims(1629)
  click('#mapLayerTerritory')
  p.wait_for_function("()=>!document.querySelector('path.atlas-17c-expansive-claim')")
  assert not audit()['open'] and audit()['glowCount']==0
  click('#mapLayerTerritory');current_claims(1629)
  report['passed']=True
  print('PASS',version,device,'native wide/close claims and alternate cards; 1620–1633 forward/reverse/refresh; other regions; layer controls',flush=True)
 except BaseException:
  snap('FAILURE');raise
 finally:
  (OUT/(stem+'-report.json')).write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
  ctx.close()
 return report

def compare(before,after):
 for label in ('wide','close'):
  b,a=before['default'][label],after['default'][label]
  assert b['frame']==a['frame'],(label,b['frame'],a['frame'])
  for rid in IDS:
   x,y=b['states'][rid],a['states'][rid]
   assert all(x[k]==y[k] for k in ('feature','stroke','strokeAttr','dash','dashAttr','fill','fillOpacity','layerFillOpacity','fillOpacityAttr','d','pane','pointer','density','opacity','hovered')), (label,rid,x,y)
   assert (x['weight'],y['weight'])==(.85,1.5),(label,rid,x,y)
   print('ACTUAL_COMPUTED_PAINT',after['device'],label,rid,'stroke',x['stroke'],'density',x['density'],'weight',x['weight'],'->',y['weight'],'opacity',x['opacity'],'->',y['opacity'],'fill',x['fillOpacity'],'->',y['fillOpacity'],flush=True)
   common=set(b['samples'][rid])&set(a['samples'][rid])
   # Actual screenshot pixels, not a simulated SVG or nominal opacity.
   # Compare distance from the unchanged semantic blue stroke RGB.
   rgb=[int(v) for v in __import__('re').findall(r'\d+',x['stroke'])][:3]
   assert len(rgb)==3 and len(common)>=3,(label,rid,'insufficient common native stroke samples',len(common))
   dist=lambda v:math.dist(v,rgb)
   old=sum(dist(b['samples'][rid][k]) for k in common)/len(common)
   new=sum(dist(a['samples'][rid][k]) for k in common)/len(common)
   print('ACTUAL_SCREENSHOT_STROKE',after['device'],label,rid,'common pixels',len(common),'mean distance to stroke RGB',round(old,3),'->',round(new,3),flush=True)
   assert new<old,(label,rid,old,new)
 for k,x in before['hover'].items():
  y=after['hover'][k]
  assert all(x[n]==y[n] for n in ('feature','d','weight','opacity','stroke','fill','fillOpacity','dash','density','hovered','layerWeight','layerOpacity','layerDash','layerFillOpacity')), (k,x,y)
 for section in ('years',):
  assert before[section]==after[section],section
 for k,v in before['selected'].items():
  w=after['selected'][k];assert v['frame']==w['frame'],(k,'selected camera mismatch')
  assert v['glow']['geometry']==w['glow']['geometry'] and v['glow']['id']==w['glow']['id'],k
 print('PASS actual paired same-view outline pixels improve; geometry, selected camera and years preserved',after['device'],flush=True)

with sync_playwright() as pw:
 browser=pw.chromium.launch(headless=True,args=['--no-sandbox'])
 try:
  for touch in ((os.environ['ATLAS_DEVICE']=='touch',) if os.environ.get('ATLAS_DEVICE') in ('mouse','touch') else (False,True)):
   before=run(browser,BASE,'baseline',touch)
   after=run(browser,NEW,'candidate',touch)
   compare(before,after)
 finally:browser.close()
