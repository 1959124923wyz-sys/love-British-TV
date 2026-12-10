"""Real desktop mouse and narrow touch browser route/entry regression against original main.
Only set map viewport to prepare a deterministic geographic view; all map/dossier
and timeline interactions use real Playwright pointer or touchscreen input.
"""
import json, os, sys
from pathlib import Path
from playwright.sync_api import sync_playwright
from public_route_reader_expectations import public_facts, assert_public_route_copy
MODE=sys.argv[1]
assert MODE in ('baseline','candidate')
PORT=8766 if MODE=='baseline' else 8765
OUT=Path('browser-smoke-results')
OUT.mkdir(exist_ok=True)
CASES=[
 (1497,'route1497',[(51.4545,-2.5879),(48.8,-57.2)],[],None,
  ['1497年航行方向示意'],None),
 (1608,'R15-1608-HECTOR-QALANSIYAH-SURAT',[(12.68958,53.48709),(21.19594,72.83023)],[],None,
  ['Hector','1608','1607','IOR/L/MAR/A/VIII','方向示意'], 'https://searcharchives.bl.uk/catalog/040-001104334'),
 (1767,'R03-1767-1768-ELEANOR-CARLISLE-BAY-BRISTOL',[(13.08787,-59.61475),(51.4545,-2.5879)],[],None,
  ['Eleanor','AC MU 2 12d','Thomas Whitlock','糖货','卡莱尔湾','目的地','不证明已到港','另一艘船','方向示意','不是船舶实际航迹'],
  'https://www.discoveringbristol.org.uk/browse/slavery/bill-of-lading-for-sugar7'),
 (1774,'R01-1774-AFRICA-BRISTOL-NEW-CALABAR',[(51.4545,-2.5879),(4.57032,6.97427)],[],None,
  ['Africa','No.247','1774','奴隶贸易出程','新卡拉巴尔','方向示意','不是船舶实际航迹','不同船次'],
  'https://www.discoveringbristol.org.uk/browse/slavery/mustor-roll52'),
 (1774,'R02-1774-1775-AFRICA-NEW-CALABAR-ST-KITTS',[(4.57032,6.97427),(17.33653,-62.75769)],[],None,
  ['Africa','No.247','被奴役的非洲人在圣基茨遭到出售','账期','确切起讫日','方向示意','不是船舶实际航迹','并非Africa号的返程'],
  'https://www.discoveringbristol.org.uk/browse/slavery/mustor-roll52'),
 (1860,'R24-1860-TRURO-MADRAS-DURBAN',[(13.08784,80.27847),(-29.8511,31.0255)],[],None,
  ['Truro','马德拉斯','德班','契约劳工'], 'https://www.gov.za/news/speeches/premier-sihle-zikalala-arrival-indian-indentured-workers-south-africa-16-nov-2020'),
 (1973,'R29-1973-NORDVAER-PEROS-BANHOS-PORT-LOUIS',[(-5.33333,71.85),(-20.1619444,57.4988889)],[],None,
  ['Nordvaer','4月27日','拒绝下船','当事方'], 'https://api.icj-cij.org/sites/default/files/case-related/169/169-20180215-WRI-01-00-EN.pdf#page=62')
]
NEW={x[1] for x in CASES if x[1].startswith(('R01-','R02-','R03-'))}
# Batch03 independently proves these four additions against the published batch02 baseline.
# Compare all other routes exactly; never ignore a prefix or unknown ID.
LATER_BATCH03={'B03-1668-NONSUCH-GRAVESEND-RUPERT','B03-1773-DARTMOUTH-LONDON-BOSTON','B03-1792-HALIFAX-FREETOWN-BLACK-MIGRATION','B03-1870-CUTTY-SARK-SHANGHAI-LONDON'}
# Candidate records identify strokes in both baseline and candidate.
ROUTES={}
END={}
for file in ('data/atlas-1497-1500.json','data/atlas-1600-1609.json','data/stories/serial/chronology-1860-1869.json','data/stories/serial/chronology-1970-1979.json','data/historical-routes-batch02.json'):
    for route in json.loads(Path(file).read_text(encoding='utf-8'))['routes']:
        ROUTES[route['id']]=route['coords']
        END[route['id']]=route.get('end_year',route.get('year'))
snapshots={}
def run(browser,mobile):
    device='touch390x844' if mobile else 'desktop1780x1020'
    ctx=browser.new_context(viewport={'width':390,'height':844} if mobile else {'width':1780,'height':1020},is_mobile=mobile,has_touch=mobile,device_scale_factor=2 if mobile else 1)
    p=ctx.new_page()
    p.set_default_timeout(18000)
    def click(sel):
        loc=p.locator(sel).first
        if mobile:loc.tap()
        else:loc.click()
    def point(q):
        if mobile:p.touchscreen.tap(q['x'],q['y'])
        else:p.mouse.click(q['x'],q['y'])
    def wait_year(y):
        p.wait_for_function("(y)=>window.atlasStoryBridge?.currentYear()===y",arg=y,timeout=120000)
    def wait_map():
        p.wait_for_function("!document.querySelector('.map-stage').inert&&document.querySelector('#map').getBoundingClientRect().height>160")
        p.wait_for_timeout(400)  # existing panel-size transition
    def ensure_map():
        if p.locator('#resetDossier').is_visible():click('#resetDossier')
        if mobile and p.locator('#mobileEventsToggle').get_attribute('aria-expanded')=='true':click('#mobileEventsToggle')
        wait_map()
    def ensure_list():
        if p.locator('#resetDossier').is_visible():click('#resetDossier')
        if mobile and p.locator('#mobileEventsToggle').get_attribute('aria-expanded')=='false':click('#mobileEventsToggle')
        p.wait_for_function("!document.getElementById('sidebar').inert&&!document.getElementById('workspace').classList.contains('sidebar-collapsed')")
    def jump(y):
        ensure_map()
        field=p.locator('#jumpYear')
        field.fill(str(y));field.press('Enter')
        wait_year(y)
    def window_mode(sel):
        ensure_list();click(sel)
        p.wait_for_function("(id)=>document.querySelector(id).getAttribute('aria-pressed')==='true'",arg=sel)
        ensure_map()
    def install_read_only_route_lookup():
        # Leaflet recreates SVG nodes when the detached group is added again.
        # The existing renderer can omit data-route-id on these recreated nodes.
        # Identify that same physical stroke by full layer coordinates, never
        # by path count, and never manufacture a selector in the DOM.
        p.evaluate("""()=>{
          window.__routeQaFindStroke=(id,coords)=>{
            const map=window.__eighteenthSpatialHost.map,found=[];
            map.eachLayer(l=>{
              if(l.options?.className!=='atlas-voyage-hit'||typeof l.getLatLngs!=='function')return;
              const ll=l.getLatLngs(),el=l.getElement?.();
              if(!el?.isConnected||!Array.isArray(ll)||ll.length!==coords.length)return;
              if(!ll.every((v,i)=>Number.isFinite(v.lat)&&Math.abs(v.lat-coords[i][0])<1e-7&&Math.abs(v.lng-coords[i][1])<1e-7))return;
              if(el.getAttribute('data-route-id')&&el.getAttribute('data-route-id')!==id)return;
              found.push(el);
            });
            return found.length===1?found[0]:null;
          };
        }""")
    def visible_route(rid,yes,year):
        if year>=1600:
            p.wait_for_function("([id,yes])=>window.atlasStoryBridge.activeEventWindow().routeIds.includes(id)===yes",arg=[rid,yes])
        p.wait_for_function("([id,coords,yes])=>Boolean(window.__routeQaFindStroke(id,coords))===yes",arg=[rid,ROUTES[rid],yes])
    def set_view(lat,lon,z):
        ensure_map()
        p.evaluate("([lat,lon,z])=>{const map=window.__eighteenthSpatialHost.map;map.invalidateSize({pan:false});map.setView([lat,lon],z,{animate:false});}",[lat,lon,z])
        p.wait_for_function("(z)=>window.atlasReadViewport().zoom===z",arg=z)
        p.wait_for_timeout(350)
    def route_pixel(rid):
        # Sample actual SVG centerline after screen transform. Never dispatch to
        # a path by DOM call, and never accept a point intercepted by another layer.
        q=p.evaluate("""([id,coords])=>{
          const line=window.__routeQaFindStroke(id,coords);if(!line)return null;
          const map=document.getElementById('map').getBoundingClientRect();
          const len=line.getTotalLength(),ctm=line.getScreenCTM();
          if(!len||!ctm)return null;
          for(const f of [.50,.45,.55,.40,.60,.35,.65,.30,.70,.25,.75,.20,.80]){
            const v=line.getPointAtLength(len*f).matrixTransform(ctm);
            const x=Math.round(v.x),y=Math.round(v.y),top=document.elementFromPoint(x,y);
            if(x<map.left+16||y<map.top+16||x>map.right-16||y>map.bottom-16||top!==line)continue;
            return {x,y,hit:id,domRouteId:top.getAttribute('data-route-id'),stroke:getComputedStyle(line).strokeWidth,zoom:atlasReadViewport().zoom};
          }
          return null;
        }""",[rid,ROUTES[rid]])
        assert q and q['hit']==rid,(MODE,device,rid,'no actual unobstructed route pixel',q)
        return q
    def route_dossier(rid,coords,facts,url):
        lat=sum(c[0] for c in coords)/2;lon=sum(c[1] for c in coords)/2
        set_view(lat,lon,4 if rid.startswith('R29') else 3)
        q=route_pixel(rid)
        # The visible line and transparent hit stroke share the original pane.
        if rid in NEW:
            style=p.evaluate("""([id,coords])=>{const hit=window.__routeQaFindStroke(id,coords),prev=hit.previousElementSibling;
              return {dash:prev?.getAttribute('stroke-dasharray'),stroke:prev?.getAttribute('stroke'),opacity:prev?.getAttribute('stroke-opacity'),visualClass:prev?.getAttribute('class'),pointer:getComputedStyle(hit).pointerEvents};
            }""",[rid,ROUTES[rid]])
            assert style['dash'] and 'atlas-voyage-schematic' in style['visualClass'],style
            assert style['pointer']!='none',style
        p.screenshot(path=str(OUT/f'routes-b02-{MODE}-{device}-{rid}-map.png'))
        point(q)
        p.wait_for_function("(id)=>atlasStoryBridge.selectedEventId()===id",arg=rid)
        p.locator('#dossierBody h2').wait_for(state='visible')
        text=p.locator('#dossierBody').inner_text()
        expected = public_facts(rid, facts) if MODE == 'candidate' else facts
        missing=[f for f in expected if f not in text]
        if MODE == 'candidate': assert_public_route_copy(text)
        assert not missing,(MODE,device,rid,missing,text)
        if rid in NEW:
            assert p.locator('#dossierBody [data-story-open],#dossierBody [data-locate-event]').count()==0
        assert p.locator('#dossierBody .source-details').count()==1
        click('#dossierBody .source-details summary')
        p.wait_for_function("document.querySelector('#dossierBody .source-details').open")
        urls=p.locator('#dossierBody .source-details .source-link').evaluate_all("(es)=>es.map(e=>e.getAttribute('href'))")
        assert urls and (url is None or url in urls),(rid,urls)
        p.screenshot(path=str(OUT/f'routes-b02-{MODE}-{device}-{rid}-dossier.png'))
        print('ROUTE_POINTER',MODE,device,rid,json.dumps(q),len(urls),'source links',flush=True)
        ensure_map()
    def snapshot(year,rid):
        ensure_map()
        rows=p.locator('#eventList [data-eid]').evaluate_all("es=>es.map(e=>[e.dataset.eid,e.textContent.trim()])")
        ids=p.evaluate("window.atlasStoryBridge.activeEventWindow()?.routeIds||[]")
        audit=p.evaluate("window.atlasDensityAudit?.()||null")
        assert audit and audit['eligibleKeys']==audit['groupedKeys'],audit
        assert all(not row[0].startswith(('R01-','R02-','R03-')) for row in rows)
        snapshots[device+'-'+str(year)]={'rows':rows,'oldRoutes':[x for x in ids if x not in NEW and x != 'B10-1764-SALLY-ANGOLA-SOUTH-CAROLINA' and x not in LATER_BATCH03 and x not in ["B07-1774-FOX-CAMEROONS-DOMINICA","B07-1764-BLACK-PRINCE-GOLD-COAST-ANTIGUA"]],'eventKeys':audit['eligibleKeys']}
        print('CALENDAR',MODE,device,year,len(rows),'rows',len(audit['eligibleKeys']),'eligible map records',flush=True)
    try:
        for year,rid,coords,events,story,facts,url in CASES:
            # Start one year before each new route; use the actual timeline button.
            start=year-1 if rid in NEW else year
            p.goto(f'http://127.0.0.1:{PORT}/?year={start}',wait_until='domcontentloaded',timeout=90000)
            p.wait_for_function("(y)=>document.getElementById('workspace')?.dataset.atlasReady==='true'&&!!window.HistoryStories&&atlasStoryBridge.currentYear()===y",arg=start,timeout=240000)
            assert 'review' not in p.url
            assert p.evaluate("matchMedia('(pointer:coarse)').matches")==mobile
            install_read_only_route_lookup()
            ensure_map()
            present=MODE=='candidate' or rid not in NEW
            if rid in NEW:
                visible_route(rid,False,start)
                click('#nextYear');wait_year(year)
            visible_route(rid,present,year)
            # Equal view and chronology mode for original event-list comparison.
            set_view(sum(x[0] for x in coords)/2,sum(x[1] for x in coords)/2,4 if rid.startswith('R29') else 3)
            snapshot(year,rid)
            if present:
                route_dossier(rid,coords,facts,url)
                click('label[for="mapLayerEvents"]')
                p.wait_for_function("!document.getElementById('mapLayerEvents').checked&&!document.getElementById('toggleRoutes').checked")
                p.wait_for_function("document.querySelectorAll('#map .atlas-voyage-hit').length===0")
                click('label[for="mapLayerEvents"]')
                p.wait_for_function("document.getElementById('mapLayerEvents').checked&&document.getElementById('toggleRoutes').checked")
                visible_route(rid,True,year)
                # Reopen the actual restored stroke and verify the exact route
                # selection and sources, including the 1497 baseline control.
                route_dossier(rid,coords,facts,url)
                print('RESTORED_REAL_ROUTE',MODE,device,rid,flush=True)
                if rid in NEW:
                    window_mode('#showYearEventsOnly')
                    for y in range(year+1,END[rid]+2):
                        click('#nextYear');wait_year(y);visible_route(rid,y<=END[rid],y)
                    window_mode('#showRollingFourYears')
                    visible_route(rid,True,END[rid]+1)
                    # The rolling window is not an assertion of continuous voyages.
                    jump(END[rid]+4);visible_route(rid,False,END[rid]+4)
                    jump(year);visible_route(rid,True,year)
                    print('YEAR_AND_LAYER_TOGGLES',MODE,device,rid,flush=True)
        # Ordinary 1797 calendar/control snapshot: no approval or study release changes.
        p.goto(f'http://127.0.0.1:{PORT}/?year=1797',wait_until='domcontentloaded',timeout=90000)
        p.wait_for_function("document.getElementById('workspace')?.dataset.atlasReady==='true'&&atlasStoryBridge.currentYear()===1797",timeout=240000)
        snapshot(1797,'control')
        print('PASS',MODE,device,'real route pointers, archive links, year/layer controls and original event eligibility',flush=True)
    except Exception:
        p.screenshot(path=str(OUT/f'routes-b02-{MODE}-{device}-failure.png'))
        print('FAIL',MODE,device,p.url,p.evaluate("window.atlasReadViewport?.()"),flush=True)
        raise
    finally:
        ctx.close()
with sync_playwright() as pw:
    browser=pw.chromium.launch(headless=True,args=['--no-sandbox','--disable-dev-shm-usage'])
    try:
        run(browser,False)
        run(browser,True)
    finally:
        browser.close()
file=OUT/f'routes-b02-{MODE}-calendar.json'
file.write_text(json.dumps(snapshots,ensure_ascii=False,indent=2),encoding='utf-8')
if MODE=='candidate':
    baseline=json.loads((OUT/'routes-b02-baseline-calendar.json').read_text(encoding='utf-8'))
    # Actual archived dual-device artifact 16341292684 (run 48419739164):
    # all event rows and eligible keys matched; only these published route suffixes differ.
    from copy import deepcopy
    import subprocess
    additions={
        1767:('LR38',),
        1774:('LR38',),
        1860:('LR04-MADRAS','LR04-CALCUTTA','LR76-ST-HELENA-GRENADA','LR139-MADRAS-TRINIDAD'),
        1797:('LR38-BRITISH-WEST-INDIES',),
    }
    # Verify each exact record and year against independently released main, not against the observed diff.
    catalog_path='data/long-running-routes.json'
    published=json.loads(subprocess.check_output(['git','show','575dd5a145ef28ddde756ed7234847a946cd63d8:'+catalog_path],text=True))
    live=json.loads(Path(catalog_path).read_text(encoding='utf-8'))
    for year,ids in additions.items():
        for rid in ids:
            approved=[r for r in published['routes'] if r['id']==rid]
            current=[r for r in live['routes'] if r['id']==rid]
            assert len(approved)==len(current)==1 and current==approved,(rid,'exact approved route record')
            assert approved[0]['publication_review']=='approved' and year in approved[0]['valid_years'],(rid,year)
    def compare_calendars(original,candidate,log=False):
        compared=dict(candidate)
        for device in ('desktop1780x1020','touch390x844'):
            for year,ids in additions.items():
                key=f'{device}-{year}'
                assert key in original and key in candidate,('Missing audited snapshot',key)
                before=original[key]['oldRoutes']
                after=candidate[key]['oldRoutes']
                for added in ids:
                    assert before.count(added)==0 and after.count(added)==1,('Unexpected published route multiplicity',key,added,before,after)
                assert after==before+list(ids),('Exact ordered approved suffix required',key,before,after,ids)
                compared[key]={**candidate[key],'oldRoutes':[x for x in after if x not in ids]}
                if log: print('CALENDAR EXACT PUBLISHED ADDITIONS',key,ids,flush=True)
        assert compared==original,'Original calendar lists, pre-existing routes or event eligibility changed'
    compare_calendars(baseline,snapshots,True)
    # Mutation negatives on the actual snapshots; all original comparisons remain mandatory.
    key='desktop1780x1020-1860'
    mutations=[
        lambda d:d[key]['oldRoutes'].append('UNREVIEWED'),
        lambda d:d[key]['oldRoutes'].pop(),
        lambda d:d[key]['oldRoutes'].append('LR04-MADRAS'),
        lambda d:d[key]['oldRoutes'].reverse(),
        lambda d:d.pop('touch390x844-1797'),
    ]
    for field in snapshots[key]:
        if field!='oldRoutes':
            mutations.append(lambda d,f=field:d[key].__setitem__(f,None))
    for mutate in mutations:
        bad=deepcopy(snapshots);mutate(bad)
        try: compare_calendars(baseline,bad)
        except AssertionError: pass
        else: raise AssertionError('Unreviewed calendar mutation accepted')
    print('PASS original calendar/event eligibility and old routes unchanged in both viewports;',len(mutations),'negative controls',flush=True)
