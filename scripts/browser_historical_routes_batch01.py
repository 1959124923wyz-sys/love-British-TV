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
 (1608,'R15-1608-HECTOR-QALANSIYAH-SURAT',[(12.68958,53.48709),(21.19594,72.83023)],['1600S-E016'],'E6-T12',
  ['Hector','1608','1607','IOR/L/MAR/A/VIII','方向示意','不是船舶实际航迹','经停'],
  'https://searcharchives.bl.uk/catalog/040-001104334'),
 (1860,'R24-1860-TRURO-MADRAS-DURBAN',[(13.08784,80.27847),(-29.8511,31.0255)],['E19-T03-1860-TRURO'],'E19-T03-INDIAN-INDENTURE-PLANTATION-LABOUR-1834-1899',
  ['Truro','马德拉斯','德班','1860年11月16日','契约劳工','方向示意','不是船舶实际航迹','经停'],
  'https://www.gov.za/news/speeches/premier-sihle-zikalala-arrival-indian-indentured-workers-south-africa-16-nov-2020'),
 (1973,'R29-1973-NORDVAER-PEROS-BANHOS-PORT-LOUIS',[(-5.33333,71.85),(-20.1619444,57.4988889)],['E20-T066-LAST73','E20-T066-RESIST73'],'E20-T066-CHAGOS-FORCED-DISPLACEMENT-1964-1998',
  ['Nordvaer','4月27日','拒绝下船','5月26日','6月13日','当事方','方向示意','不是船舶实际航迹','经停'],
  'https://api.icj-cij.org/sites/default/files/case-related/169/169-20180215-WRI-01-00-EN.pdf#page=62')
]
NEW={x[1] for x in CASES[1:]}
# Read complete original geometry, including all pre-existing Cabot vertices.
# Candidate route records are also the expected identities in the baseline,
# where they must be absent. No data attributes are added to the rendered DOM.
ROUTES={}
for file in ('data/atlas-1497-1500.json','data/atlas-1600-1609.json','data/stories/serial/chronology-1860-1869.json','data/stories/serial/chronology-1970-1979.json'):
    for route in json.loads(Path(file).read_text(encoding='utf-8'))['routes']:
        ROUTES[route['id']]=route['coords']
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
        p.screenshot(path=str(OUT/f'routes-{MODE}-{device}-{rid}-map.png'))
        point(q)
        p.wait_for_function("(id)=>atlasStoryBridge.selectedEventId()===id",arg=rid)
        p.locator('#dossierBody h2').wait_for(state='visible')
        text=p.locator('#dossierBody').inner_text()
        expected = public_facts(rid, facts) if MODE == 'candidate' else facts
        missing=[f for f in expected if f not in text]
        if MODE == 'candidate': assert_public_route_copy(text)
        assert not missing,(MODE,device,rid,missing,text)
        assert p.locator('#dossierBody .source-details').count()==1
        click('#dossierBody .source-details summary')
        p.wait_for_function("document.querySelector('#dossierBody .source-details').open")
        urls=p.locator('#dossierBody .source-details .source-link').evaluate_all("(es)=>es.map(e=>e.getAttribute('href'))")
        assert urls and (url is None or url in urls),(rid,urls)
        p.screenshot(path=str(OUT/f'routes-{MODE}-{device}-{rid}-dossier.png'))
        print('ROUTE_POINTER',MODE,device,rid,json.dumps(q),len(urls),'source links',flush=True)
        ensure_map()
    def snapshot(year,rid):
        ensure_map()
        rows=p.locator('#eventList [data-eid]').evaluate_all("es=>es.map(e=>[e.dataset.eid,e.textContent.trim()])")
        ids=p.evaluate("window.atlasStoryBridge.activeEventWindow()?.routeIds||[]")
        audit=p.evaluate("window.atlasDensityAudit?.()||null")
        assert audit and audit['eligibleKeys']==audit['groupedKeys'],audit
        assert rows and all(not x.startswith(('R01-','R02-','R03-')) for x in ids)
        snapshots[device+'-'+str(year)]={'rows':rows,'oldRoutes':[x for x in ids if x not in NEW],'eventKeys':audit['eligibleKeys']}
        print('CALENDAR',MODE,device,year,len(rows),'rows',len(audit['eligibleKeys']),'eligible map records',flush=True)
    def event_path(eid,story,year,rid):
        ensure_map()
        event=p.evaluate("(id)=>atlasStoryBridge.eventById(id)",eid)
        assert event and event['lat'] is not None and event['lng'] is not None,(eid,event)
        # The event endpoint is prepared at regional zoom. The original list
        # action sets focus; the actual focused marker must still win a real tap.
        set_view(event['lat'],event['lng'],7)
        ensure_list()
        row=p.locator('#eventList [data-eid="'+eid+'"]')
        title=row.locator('strong').evaluate("e=>e.firstChild.textContent.trim()")
        click('#eventList [data-eid="'+eid+'"]')
        p.wait_for_function("(id)=>atlasStoryBridge.selectedEventId()===id",arg=eid)
        entry='#dossierBody [data-story-open="'+story+'"][data-story-source="'+eid+'"]'
        p.locator(entry).wait_for(state='visible')
        click('#dossierBody [data-locate-event="'+eid+'"]')
        p.wait_for_function("(id)=>atlasStoryBridge.activeFocusId()===id",arg=eid)
        wait_map()
        p.wait_for_function("""([lat,lng])=>{const v=atlasReadViewport();return Math.abs(v.center.lat-lat)<.35&&Math.abs(v.center.lng-lng)<.35}""",arg=[event['lat'],event['lng']])
        if MODE=='candidate':visible_route(rid,True,year)
        # Use the real focused marker, or its actual group if the point is
        # aggregated. Preserve marker precedence at the route endpoint.
        p.wait_for_function("""()=>[...document.querySelectorAll('#map .atlas-target-marker,#map .atlas-target-aggregate')].some(e=>{const r=e.getBoundingClientRect(),x=r.x+r.width/2,y=r.y+r.height/2;const m=e.closest('.leaflet-marker-icon');return m&&document.elementFromPoint(x,y)?.closest('.leaflet-marker-icon')===m})""")
        q=p.evaluate("""()=>{
          const nodes=[...document.querySelectorAll('#map .atlas-target-marker'),...document.querySelectorAll('#map .atlas-target-aggregate')];
          for(const e of nodes){const r=e.getBoundingClientRect(),x=Math.round(r.x+r.width/2),y=Math.round(r.y+r.height/2);
            const top=document.elementFromPoint(x,y),m=e.closest('.leaflet-marker-icon');
            if(m&&top?.closest('.leaflet-marker-icon')===m)return {x,y,kind:e.classList.contains('atlas-target-aggregate')?'aggregate':'marker',hit:top.className?.baseVal||String(top.className||'')};
          }return null;
        }""")
        assert q,(eid,'no actual event pointer target')
        p.evaluate("window.__routeQaPreviousDossier=document.getElementById('dossierBody').firstElementChild")
        point(q)
        if q['kind']=='aggregate':
            # At regional scale the group may expand; select the exact focused child
            # or its genuine collection row, not another nearby event.
            p.wait_for_timeout(350)
            target=p.locator('#map .atlas-target-marker')
            if target.count() and target.first.is_visible():
                loc=target.first
                r=loc.bounding_box()
                pos={'x':r['x']+r['width']/2,'y':r['y']+r['height']/2}
                assert loc.evaluate("e=>{const r=e.getBoundingClientRect();return document.elementFromPoint(r.x+r.width/2,r.y+r.height/2)?.closest('.leaflet-marker-icon')===e.closest('.leaflet-marker-icon')}"),eid
                point(pos)
            else:
                row=p.locator('#dossierBody .cluster-entry').filter(has=p.get_by_text(title,exact=True))
                assert row.count()==1,(eid,title,row.count())
                if mobile:row.tap()
                else:row.click()
        p.wait_for_function("(id)=>atlasStoryBridge.selectedEventId()===id&&document.getElementById('dossierBody').firstElementChild!==window.__routeQaPreviousDossier",arg=eid)
        p.locator(entry).wait_for(state='visible')
        click(entry)
        p.locator('.major-story-article[data-story-id="'+story+'"]').wait_for(state='visible')
        p.screenshot(path=str(OUT/f'routes-{MODE}-{device}-{eid}-story.png'))
        click('.major-story-article [data-story-return]')
        # Desktop returns to the record's own dated year; narrow reading restores
        # the map frame at entry. In R15 the original event is dated 1607.
        return_year=year if mobile else int(event['year'])
        p.wait_for_function("([id,y])=>atlasStoryBridge.selectedEventId()===id&&atlasStoryBridge.currentYear()===y",arg=[eid,return_year])
        print('EVENT_POINTER_RETURN',MODE,device,eid,json.dumps(q),story,'year',return_year,flush=True)
        ensure_map()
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
                    click('#nextYear');wait_year(year+1);visible_route(rid,False,year+1)
                    window_mode('#showRollingFourYears')
                    visible_route(rid,True,year+1)
                    click('#prevYear');wait_year(year);visible_route(rid,True,year)
                    print('YEAR_AND_LAYER_TOGGLES',MODE,device,rid,flush=True)
            for eid in events:
                p.wait_for_function("(id)=>window.HistoryStories.isLinkedEvent({id},'event')",arg=eid)
                event_path(eid,story,year,rid)
        print('PASS',MODE,device,'route details, year/layer controls, original event markers and story returns',flush=True)
    except Exception:
        p.screenshot(path=str(OUT/f'routes-{MODE}-{device}-failure.png'))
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
file=OUT/f'routes-{MODE}-calendar.json'
file.write_text(json.dumps(snapshots,ensure_ascii=False,indent=2),encoding='utf-8')
if MODE=='candidate':
    baseline=json.loads((OUT/'routes-baseline-calendar.json').read_text(encoding='utf-8'))
    compared=snapshots
    # Exact published LR04 addition: two route IDs in the two 1860 snapshots.
    # Raw snapshots remain intact; every other year, field and route order is compared.
    natal_ids=('LR04-MADRAS','LR04-CALCUTTA')
    compared=dict(compared)
    for key in ('desktop1780x1020-1860','touch390x844-1860'):
        assert key in baseline and key in snapshots, ('Missing audited 1860 snapshot',key)
        before=baseline[key]['oldRoutes']
        after=snapshots[key]['oldRoutes']
        for added in natal_ids:
            assert before.count(added)==0 and after.count(added)==1, ('Unexpected LR04 route multiplicity',key,added,before,after)
        compared[key]={**snapshots[key],'oldRoutes':[x for x in after if x not in natal_ids]}
        print('CALENDAR EXACT LR04 ADDITIONS',key,natal_ids,flush=True)
    from editor148_fixed_calendar import complete_calendar
    assert compared==complete_calendar(baseline,baseline,snapshots,remove_natal=True), 'Original calendar lists, pre-existing routes or event eligibility changed outside exact approved increments'
    print('PASS original calendar/event eligibility and old routes unchanged in both viewports',flush=True)
