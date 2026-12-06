"""Public visitor touch audit; no review flags, injected UI, or synthetic DOM click.
Map setView only positions the camera. Every selection uses the real touchscreen.
"""
import os,json,traceback,math
from pathlib import Path
from playwright.sync_api import sync_playwright
BASE=os.environ.get('ATLAS_TEST_URL','https://1959124923wyz-sys.github.io/love-British-TV/')
OUT=Path('browser-smoke-results');OUT.mkdir(exist_ok=True)
results=[]
def home(p,year,lat,lng,z):
    p.goto(BASE+'?year='+str(year),wait_until='domcontentloaded',timeout=90000)
    p.wait_for_function("(y)=>document.getElementById('workspace')?.dataset.atlasReady==='true'&&atlasStoryBridge.currentYear()===y&&typeof atlasAreaReadabilityAudit==='function'&&!!atlasDensityAudit()",arg=year,timeout=150000)
    if year==1750:p.wait_for_function("eighteenthBatch37Spatial?.getAudit().loaded&&eighteenthBatch38Spatial?.getAudit().loaded&&eighteenthEditor37FiveAB?.getAudit().loaded")
    p.wait_for_function("matchMedia('(pointer:coarse)').matches&&navigator.maxTouchPoints>0&&!document.querySelector('.map-stage').inert")
    p.evaluate("([a,b,z])=>__historicOverlapHost.map.setView([a,b],z,{animate:false})",[lat,lng,z])
    p.wait_for_function("z=>atlasAreaReadabilityAudit().zoom===z",arg=z)
    p.wait_for_timeout(900)
    assert p.evaluate("innerWidth===document.documentElement.clientWidth")
    assert 'review' not in p.url
def inventory(p):
    return p.evaluate("""()=>{
      const map=__historicOverlapHost.map,rect=map.getContainer().getBoundingClientRect(),a=atlasAreaReadabilityAudit();
      const point=e=>{const r=e.getBoundingClientRect(),x=r.x+r.width/2,y=r.y+r.height/2,h=document.elementFromPoint(x,y);
        return {x,y,w:r.width,h:r.height,inMap:x>=rect.left&&x<=rect.right&&y>=rect.top&&y<=rect.bottom,
          hit:e.contains(h),top:h?.closest('.leaflet-marker-icon')?.className||h?.tagName||'',topLabel:h?.closest('.leaflet-marker-icon')?.getAttribute('aria-label')||'',text:e.getAttribute('aria-label')||e.textContent};};
      const locators=a.locators.map(g=>{const e=[...document.querySelectorAll('.atlas-small-area-locator')].find(e=>e.dataset.atlasLocatorKey===g.key);return e?{...g,...point(e)}:g});
      const events=[...document.querySelectorAll('#map .atlas-aggregate,#map .map-pin')].map(e=>({...point(e),aggregate:e.classList.contains('atlas-aggregate'),important:e.classList.contains('key')||e.classList.contains('tier-3')}));
      return {locators,events,map:{x:rect.x,y:rect.y,w:rect.width,h:rect.height},density:atlasDensityAudit().eligibleKeys,grouped:atlasDensityAudit().groupedKeys};
    }""")
def shot(p,name):p.screenshot(path=str(OUT/(name+'.png')))
def tap(p,t):p.touchscreen.tap(t['x'],t['y']);p.wait_for_timeout(450)
def reset(p):
    if p.locator('#resetDossier').is_visible():p.locator('#resetDossier').tap(timeout=6000)
    p.wait_for_function("!document.querySelector('.map-stage').inert")
    p.wait_for_timeout(450)
def event_test(p,row,lat,lng):
    inv=inventory(p);assert inv['density']==inv['grouped']
    # Match each real displayed hub to the eligible historical events, using the
    # source record's projection and the existing zoom-specific grouping radius.
    choices=p.evaluate("""([lat,lng])=>{
      const map=__historicOverlapHost.map,r=map.getContainer().getBoundingClientRect(),d=atlasDensityAudit(),target=map.latLngToContainerPoint([lat,lng]);
      const events=d.eligibleKeys.filter(k=>k.startsWith('event:')).map(k=>atlasStoryBridge.eventById(k.slice(6))).filter(Boolean);
      const rows=[...document.querySelectorAll('#map .atlas-aggregate,#map .map-pin')].map(e=>{
        const b=e.getBoundingClientRect(),x=b.x+b.width/2,y=b.y+b.height/2,h=document.elementFromPoint(x,y);
        const members=events.map(v=>{const pt=map.latLngToContainerPoint([v.lat,v.lng]);return {id:v.id,name:v.name,title:HistoryHeadlines?.eventTitle?.(v)||v.name,level:v.significance?.level||1,d:Math.hypot(pt.x+r.x-x,pt.y+r.y-y)}}).sort((a,b)=>a.d-b.d);
        return {x,y,dist:Math.hypot(x-r.x-target.x,y-r.y-target.y),hit:e.contains(h),top:h?.closest('.leaflet-marker-icon')?.className||h?.tagName,aggregate:e.classList.contains('atlas-aggregate'),important:e.classList.contains('key')||e.classList.contains('tier-3'),label:e.getAttribute('aria-label'),nearest:members.slice(0,12)};
      }).filter(g=>g.x>r.left+20&&g.x<r.right-20&&g.y>r.top+20&&g.y<r.bottom-20&&g.important&&g.nearest[0]?.d<3);
      return rows.sort((a,b)=>a.dist-b.dist);
    }""",[lat,lng])
    row['event_candidates']=choices[:8]
    assert choices, 'fixture: no important event hub near viewport'
    t=choices[0];row['event_target']=t
    tap(p,t)
    if t['aggregate']:
        p.wait_for_selector('#dossierBody .cluster-entry',timeout=5000)
        buttons=p.locator('#dossierBody .cluster-entry').evaluate_all("es=>es.map(e=>({title:e.querySelector('strong')?.textContent,text:e.innerText}))")
        # A member must be uniquely matched to the actual displayed collection.
        possible=[e for e in t['nearest'] if e['level']==3 and sum(b['title']==e['title'] for b in buttons)==1]
        assert possible,('fixture: no exact level-three member in opened collection',buttons,t)
        expected=possible[0];row['event_expected']=expected
        p.locator('#dossierBody .cluster-entry').filter(has=p.get_by_text(expected['title'],exact=True)).tap(timeout=7000)
    else:
        expected=t['nearest'][0];row['event_expected']=expected
    p.wait_for_function("id=>atlasStoryBridge.selectedEventId()===id",arg=expected['id'],timeout=5000)
    row['event_selected']=p.evaluate('atlasStoryBridge.selectedEventId()')
    row['event_pass']=True
    shot(p,row['name']+'-event-selected')
def locator_test(p,row,label=None,multi=False):
    inv=inventory(p);row['locators']=inv['locators'];row['events']=inv['events']
    rows=[g for g in inv['locators'] if g.get('inMap') and (not label or any(label in n for n in g['labels'])) and (not multi or g['count']>1)]
    assert rows,('fixture: no locator for case',label,multi)
    # Choose the same published visible group; keep hit ownership diagnostics.
    t=sorted(rows,key=lambda g:(not g.get('clearOfSymbols',False),not g.get('hit',False),-g['count']))[0]
    row['locator_target']=t;shot(p,row['name']+'-before')
    tap(p,t)
    if t['count']>1:
        menu=p.locator('.atlas-locator-menu')
        menu.wait_for(state='visible',timeout=5000)
        names=menu.locator('button').all_text_contents()
        assert names==t['labels'],(names,t['labels'])
        # Do not allow Playwright to scroll the entire page or change camera to
        # bring an inaccessible popup into view. Test real on-screen touch.
        box=menu.bounding_box();row['menu_box']=box
        row['menu_buttons']=menu.locator('button').evaluate_all("""es=>es.map(e=>{
          const r=e.getBoundingClientRect(),x=r.x+r.width/2,y=r.y+r.height/2;
          return {label:e.textContent,x,y,w:r.width,h:r.height,hit:e.contains(document.elementFromPoint(x,y))};
        })""")
        shot(p,row['name']+'-menu')
        candidates=[b for b in row['menu_buttons'] if b['hit'] and (not label or label in b['label'])]
        assert candidates,('no tappable matching menu row',row['menu_buttons'])
        b=candidates[0];expected=b['label'];row['locator_expected']=expected
        tap(p,b)
        menu.wait_for(state='detached',timeout=5000)
    else:expected=t['labels'][0];row['locator_expected']=expected
    p.wait_for_function("!document.getElementById('workspace').classList.contains('dossier-collapsed')&&!!document.querySelector('#dossierBody h2')",timeout=5000)
    content=p.locator('#dossierBody').inner_text();row['locator_dossier']=content[:1400]
    # Exact source name or its leading title, not merely any open dossier.
    first=expected.split('｜')[0].split(' · ')[0]
    assert expected in content or first in content,('wrong locator record',expected,content[:500])
    row['locator_pass']=True;shot(p,row['name']+'-locator-selected')
def menu_edge_test(p,session,row,index):
    inv=inventory(p)
    group=next(g for g in inv['locators'] if g.get('inMap') and g.get('hit') and g['count']==7 and any('迪克斯科夫' in x for x in g['labels']))
    row['locator_target']=group
    tap(p,group)
    menu=p.locator('.atlas-locator-menu');menu.wait_for(state='visible',timeout=5000)
    assert menu.locator('button').all_text_contents()==group['labels']
    expected=group['labels'][index];row['locator_expected']=expected
    def state():
        return menu.evaluate("""(m,index)=>{
          const e=m.querySelectorAll('button')[index<0?m.querySelectorAll('button').length-1:index],b=e.getBoundingClientRect(),r=m.getBoundingClientRect(),map=document.querySelector('#map').getBoundingClientRect();
          const x=b.x+b.width/2,y=b.y+b.height/2;
          const sc=m.closest('.leaflet-popup-scrolled')||m.closest('#dossierBody')||m; const sr=sc.getBoundingClientRect();
          const hit=e.contains(document.elementFromPoint(x,y));
          const points=[...m.querySelectorAll('button')].map(e=>{const b=e.getBoundingClientRect(),x=b.x+b.width/2,y=b.y+b.height/2;return {x,y,hit:e.contains(document.elementFromPoint(x,y))}})
          return {x,y,hit,scrollTop:sc.scrollTop,scrollHeight:sc.scrollHeight,clientHeight:sc.clientHeight,points,scrollRect:{x:sr.x,y:sr.y,w:sr.width,h:sr.height},map:{x:map.x,y:map.y,w:map.width,h:map.height},menu:{x:r.x,y:r.y,w:r.width,h:r.height}};
        }""",index)
    row['edge_initial']=state();shot(p,row['name']+'-initial-menu')
    if os.environ.get('REQUIRE_COMPACT_DOSSIER')=='1':
        assert menu.evaluate("m=>m.closest('#dossierBody')!==null && [...m.querySelectorAll('button')].every(b=>b.getBoundingClientRect().height>=44)")
        assert p.evaluate("document.querySelector('.map-stage').inert"),'underlying map must not be interactive while selecting a record'
    # Swipe inside a visible menu row, never programmatically scroll it.
    for n in range(6):
        st=state()
        if st['hit']:break
        visible=[q for q in st['points'] if q['hit']]
        if not visible:break
        q=visible[len(visible)//2];direction=1 if index==0 else -1
        x=q['x'];y=q['y']
        # Move within the available map, with real touch events.
        amount=min(125,max(15,st['scrollRect']['h']/3))
        session.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':x,'y':y,'id':0}]})
        for k in range(1,8):
            yy=max(st['scrollRect']['y']+5,min(st['scrollRect']['y']+st['scrollRect']['h']-5,y+direction*amount*k/7))
            session.send('Input.dispatchTouchEvent',{'type':'touchMove','touchPoints':[{'x':x,'y':yy,'id':0}]})
            p.wait_for_timeout(45)
        session.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]})
        p.wait_for_timeout(500)
        if not menu.is_visible():break
    if menu.is_visible():
        row['edge_after']=state();shot(p,row['name']+'-after-swipes')
        assert row['edge_after']['hit'],('target row remains outside touchable menu after swipes',expected,row['edge_initial'],row['edge_after'])
        tap(p,row['edge_after'])
        menu.wait_for(state='detached',timeout=5000)
        p.wait_for_function("!document.getElementById('workspace').classList.contains('dossier-collapsed')&&!!document.querySelector('#dossierBody h2')",timeout=5000)
        content=p.locator('#dossierBody').inner_text();row['locator_dossier']=content[:1400]
        first=expected.split('｜')[0].split(' · ')[0]
        assert expected in content or first in content,('wrong locator record',expected,content[:500])
        assert not p.locator('.atlas-locator-menu').count(),'selection must replace chooser with original dossier'
        row['locator_pass']=True
        shot(p,row['name']+'-selected')
    else:raise AssertionError('menu dismissed during touch scrolling')

with sync_playwright() as pw:
    browser=pw.chromium.launch(headless=True,args=['--no-sandbox','--disable-dev-shm-usage'])
    for width,height in [(390,844),(320,568)]:
        cases=[('gold-event',1750,5.1,-1.3,4,'event'),('hudson-event',1750,43,-71,4,'event'),('gold-locator',1750,5.1,-1.3,5,'multi'),('island',1900,-15.95,-5.72,3,'island'),('gold-menu-first',1750,5.1,-1.3,5,'first'),('gold-menu-last',1750,5.1,-1.3,5,'last')]
        if width==320:
            cases.extend((f'gold-menu-row-{i+1}',1750,5.1,-1.3,5,i) for i in range(1,6))
        for kind,year,lat,lng,z,which in cases:
            ctx=browser.new_context(viewport={'width':width,'height':height},is_mobile=True,has_touch=True,device_scale_factor=2)
            p=ctx.new_page();session=ctx.new_cdp_session(p);session.send('Emulation.setTouchEmulationEnabled',{'enabled':True,'maxTouchPoints':5})
            row={'name':f'{kind}-{width}x{height}','url':BASE,'viewport':[width,height],'year':year}
            try:
                home(p,year,lat,lng,z)
                row['initial']=inventory(p)
                if which=='event':event_test(p,row,lat,lng)
                elif which in ('first','last') or isinstance(which,int):menu_edge_test(p,session,row,0 if which=='first' else -1 if which=='last' else which)
                else:locator_test(p,row,label='圣赫勒拿' if which=='island' else None,multi=which=='multi')
                row['status']='pass'
            except Exception as e:
                row['status']='fail';row['error']=str(e);traceback.print_exc()
                shot(p,row['name']+'-failure')
            finally:
                row['final_url']=p.url
                print('TOUCH RESULT',json.dumps({k:v for k,v in row.items() if k not in ('initial','locators','events','event_candidates','locator_dossier')},ensure_ascii=False),flush=True)
                results.append(row);ctx.close()
    browser.close()
(OUT/'narrow-locator-touch-results.json').write_text(json.dumps(results,ensure_ascii=False,indent=2))
assert all(r['status']=='pass' for r in results),[(r['name'],r.get('error')) for r in results if r['status']!='pass']
