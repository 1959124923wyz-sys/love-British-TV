"""Real desktop mouse and narrow touch browser route/entry regression against original main.
Only set map viewport to prepare a deterministic geographic view; all map/dossier
and timeline interactions use real Playwright pointer or touchscreen input.
"""
import json, os, sys
from pathlib import Path
from playwright.sync_api import sync_playwright
from public_route_reader_expectations import public_facts, assert_public_route_copy
from audit_historical_routes_batch03_water import coasts
from route_continuity_expectations import expected_display_geometry
MODE=sys.argv[1]
assert MODE in ('baseline','candidate')
PORT=8766 if MODE=='baseline' else 8765
OUT=Path('browser-smoke-results')
OUT.mkdir(exist_ok=True)
CASES=[
 (1926,'B05-1926-STROMA-BANABA-AUCKLAND',[[-0.855,169.539],[-36.85,174.76]],[],None,["Stroma","巴纳巴","10月2日","奥克兰","2376净吨","不是矿石重量","土地","拉比","593,340","78,560","21,986","9,537","139,535","501,915","124,270","377,645","136,717","留空","方向示意","不是船舶实际航迹","折点为海上方向示意，不是历史船位或停靠地点"],"https://paperspast.natlib.govt.nz/newspapers/WC19261007.2.78"),
 (1926,'B05-1926-STRATHLORNE-NAURU-PORT-CHALMERS',[[-0.52642,166.93527],[-45.817,170.617]],[],None,["Strathlorne","瑙鲁","10月15日","6,700","6,600","11月1日","补煤200吨","4,100","计划量","11月16日","查尔默斯港","复垦","1989","1993","593,340","78,560","21,986","9,537","139,535","501,915","124,270","377,645","136,717","留空","方向示意","不是船舶实际航迹","折点为海上方向示意，不是历史船位或停靠地点"],"https://paperspast.natlib.govt.nz/newspapers/ODT19261117.2.55"),
 (1845,'B04-1845-FUTTLE-ROZACK-CALCUTTA-TRINIDAD',[[22.56263,88.36304],[10.64738,-61.50948]],['E19-MIG-TT-1845-ARRIVAL'],'E19-T03-INDIAN-INDENTURE-PLANTATION-LABOUR-1834-1899',['Futtle Rozack','圣赫勒拿','方向示意'],None),
 (1668,'B03-1668-NONSUCH-GRAVESEND-RUPERT',[(51.44206,0.37106),(51.49,-78.76)],['1660S-E095'],'E6-T10-HBC',['Nonsuch','Louis Bird','方向示意'],None)
]
NEW={x[1] for x in CASES if x[1].startswith('B05-')}
# Candidate records identify strokes in both baseline and candidate.
ROUTES={}
END={}
for file in ('data/atlas-1497-1500.json','data/atlas-1600-1609.json','data/stories/serial/chronology-1860-1869.json','data/stories/serial/chronology-1970-1979.json','data/historical-routes-batch02.json','data/historical-routes-batch03.json','data/historical-routes-batch04.json','data/stories/serial/chronology-1870-1879.json','data/historical-routes-batch05.json'):
    for route in json.loads(Path(file).read_text(encoding='utf-8'))['routes']:
        ROUTES[route['id']]=expected_display_geometry(route,MODE)
        END[route['id']]=route.get('end_year',route.get('year'))
batch=json.loads(Path('data/historical-routes-batch05.json').read_text(encoding='utf-8'))
sources={s['id']:s['url'] for s in batch['sources']}
expected_sources={r['id']:{sources[s] for s in r['source_ids']} for r in batch['routes']}
held=json.loads(Path('docs/research/HISTORICAL_ROUTES_BATCH04_LEONIDAS_WITHHELD.json').read_text(encoding='utf-8'))
HELD=held['route']['id']
ROUTES[HELD]=held['route']['coords']
PRIMARY={
 'B05-1926-STROMA-BANABA-AUCKLAND':(-5.5,170.65,5),
 'B05-1926-STRATHLORNE-NAURU-PORT-CHALMERS':(-5.5,168.0,5),
 'B04-1845-FUTTLE-ROZACK-CALCUTTA-TRINIDAD':(-7,-30,3),
 'B03-1668-NONSUCH-GRAVESEND-RUPERT':(62.1,-71.8,5)
}
COAST_VIEWS={
 'B05-1926-STROMA-BANABA-AUCKLAND':[('banaba-offshore',-2.8,170.05,6),('auckland-offshore',-33.5,175.6,6)],
 'B05-1926-STRATHLORNE-NAURU-PORT-CHALMERS':[('nauru-offshore',-2.8,167.4,6),('lyttelton-offshore',-43.9,173.35,7),('port-chalmers-offshore',-45.3,171.7,7)]
}
STORY_LINKS={r['id']:(r['story_id'],r['story_entry_event_id']) for r in batch['routes']}
MASKS=coasts() if MODE=='candidate' else {}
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
          const same=(ll,coords)=>{
            if(Array.isArray(coords)&&coords.length===2&&coords.every(Number.isFinite))
              return Number.isFinite(ll?.lat)&&Math.abs(ll.lat-coords[0])<1e-7&&Math.abs(ll.lng-coords[1])<1e-7;
            return Array.isArray(ll)&&Array.isArray(coords)&&ll.length===coords.length&&ll.every((v,i)=>same(v,coords[i]));
          };
          window.__routeQaFindLayer=(id,coords,cls='atlas-voyage-hit')=>{
            const map=window.__eighteenthSpatialHost.map,found=[];
            map.eachLayer(l=>{
              if(l.options?.className!==cls||typeof l.getLatLngs!=='function')return;
              const el=l.getElement?.();
              if(!el?.isConnected||!same(l.getLatLngs(),coords))return;
              if(el.getAttribute('data-route-id')&&el.getAttribute('data-route-id')!==id)return;
              found.push(l);
            });
            return found.length===1?found[0]:null;
          };
          window.__routeQaFindStroke=(id,coords)=>window.__routeQaFindLayer(id,coords)?.getElement()||null;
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
    def route_dossier(rid,coords,facts,url,view=None,tag='primary'):
        lat=sum(c[0] for c in coords)/2;lon=sum(c[1] for c in coords)/2
        center=view or PRIMARY.get(rid) or (lat,lon,4 if rid.startswith('R29') else 3)
        set_view(*center)
        q=route_pixel(rid)
        # The visible line and transparent hit stroke share the original pane.
        if rid in NEW:
            style=p.evaluate("""([id,coords,archival])=>{
              const map=window.__eighteenthSpatialHost.map,hit=window.__routeQaFindLayer(id,coords),visual=window.__routeQaFindLayer(id,coords,'atlas-voyage-schematic');
              const h=hit?.getElement(),v=visual?.getElement();
              if(!h||!v)return null;
              // Inspect actual post-projection, clipped/simplified Leaflet SVG
              // geometry, not merely the requested coords or a synthetic path.
              const parts=(visual._parts||[]).filter(p=>p.length>=2).map(p=>p.map(q=>{const a=map.layerPointToLatLng(q);return [a.lat,a.lng]}));
              return {dash:v.getAttribute('stroke-dasharray'),stroke:v.getAttribute('stroke'),opacity:v.getAttribute('stroke-opacity'),visualClass:v.getAttribute('class'),pointer:getComputedStyle(h).pointerEvents,
               exactSegments:visual.getLatLngs().length,oldDirect:!!window.__routeQaFindStroke(id,archival),sameSvg:v.getAttribute('d')===h.getAttribute('d'),parts,zoom:map.getZoom()};
            }""",[rid,ROUTES[rid],coords])
            assert style and style['dash'] and 'atlas-voyage-schematic' in style['visualClass'],style
            assert style['pointer']!='none' and not style['oldDirect'] and style['sameSvg'],style
            assert style['exactSegments']==len(ROUTES[rid]) and style['parts'],style
            # Exact source geometry is checked separately with zero land overlap.
            # At this zoom permit only the 1.5-pixel coastline/rounding margin
            # before measuring actual rendered centerline penetrating inland.
            pixel_m=40075016.68557849/(256*2**style['zoom'])
            for name,coast in MASKS.items():
                deep=coast.overlap_m(style['parts'],margin_m=1.5*pixel_m)
                assert deep<1,(rid,tag,device,name,deep)
            print('RENDERED_WATER',MODE,device,rid,tag,'zoom',style['zoom'],'segments',style['exactSegments'],'deep land m 0',flush=True)
        p.screenshot(path=str(OUT/f'routes-b05-{MODE}-{device}-{rid}-{tag}-map.png'))
        point(q)
        p.wait_for_function("(id)=>atlasStoryBridge.selectedEventId()===id",arg=rid)
        p.locator('#dossierBody h2').wait_for(state='visible')
        text=p.locator('#dossierBody').inner_text()
        expected = public_facts(rid, facts) if MODE == 'candidate' else facts
        missing=[f for f in expected if f not in text]
        if MODE == 'candidate': assert_public_route_copy(text)
        assert not missing,(MODE,device,rid,missing,text)
        if rid in NEW:
            story,anchor=STORY_LINKS[rid]
            assert p.locator('#dossierBody [data-story-open]').count()==1
            assert p.locator(f'#dossierBody [data-story-open="{story}"][data-story-source="{anchor}"]').count()==1
            assert p.locator('#dossierBody [data-locate-event]').count()==0
        assert p.locator('#dossierBody .source-details').count()==1
        click('#dossierBody .source-details summary')
        p.wait_for_function("document.querySelector('#dossierBody .source-details').open")
        urls=p.locator('#dossierBody .source-details .source-link').evaluate_all("(es)=>es.map(e=>e.getAttribute('href'))")
        assert urls and (url is None or url in urls),(rid,urls)
        if rid in NEW:assert set(urls)==expected_sources[rid],(rid,urls)
        p.screenshot(path=str(OUT/f'routes-b05-{MODE}-{device}-{rid}-{tag}-dossier.png'))
        print('ROUTE_POINTER',MODE,device,rid,json.dumps(q),len(urls),'source links',flush=True)
        ensure_map()
    def snapshot(year,rid):
        ensure_map()
        rows=p.locator('#eventList [data-eid]').evaluate_all("es=>es.map(e=>[e.dataset.eid,e.textContent.trim()])")
        ids=p.evaluate("window.atlasStoryBridge.activeEventWindow()?.routeIds||[]")
        audit=p.evaluate("window.atlasDensityAudit?.()||null")
        assert audit and audit['eligibleKeys']==audit['groupedKeys'],audit
        assert all(not row[0].startswith(('B03-','B04-','B05-')) for row in rows)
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
        p.screenshot(path=str(OUT/f'routes-b05-{MODE}-{device}-{eid}-story.png'))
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
                    for y in range(year+1,END[rid]+2):
                        click('#nextYear');wait_year(y);visible_route(rid,y<=END[rid],y)
                    window_mode('#showRollingFourYears')
                    visible_route(rid,True,END[rid]+1)
                    # The rolling window is not an assertion of continuous voyages.
                    jump(END[rid]+4);visible_route(rid,False,END[rid]+4)
                    jump(year);visible_route(rid,True,year)
                    print('YEAR_AND_LAYER_TOGGLES',MODE,device,rid,flush=True)
                    # A direct ordinary URL is also an entry, not only an in-session year change.
                    p.goto(f'http://127.0.0.1:{PORT}/?year={year}',wait_until='domcontentloaded',timeout=90000)
                    p.wait_for_function("(y)=>document.getElementById('workspace')?.dataset.atlasReady==='true'&&atlasStoryBridge.currentYear()===y",arg=year,timeout=240000)
                    install_read_only_route_lookup()
                    visible_route(rid,True,year)
                    route_dossier(rid,coords,facts,url)
                    for tag,lat,lon,z in COAST_VIEWS[rid]:
                        route_dossier(rid,coords,facts,url,view=(lat,lon,z),tag=tag)
                    # Both ships must coexist in the same year; one click opens
                    # its own dossier and only its own approved topic.
                    jump(1926)
                    for other in NEW:visible_route(other,True,1926)
                    set_view(*PRIMARY[rid]);point(route_pixel(rid))
                    p.wait_for_function("(id)=>atlasStoryBridge.selectedEventId()===id",arg=rid)
                    story,anchor=STORY_LINKS[rid]
                    entry=f'#dossierBody [data-story-open="{story}"][data-story-source="{anchor}"]'
                    p.locator(entry).wait_for(state='visible')
                    click(entry)
                    p.locator(f'.major-story-article[data-story-id="{story}"]').wait_for(state='visible')
                    p.screenshot(path=str(OUT/f'routes-b05-{MODE}-{device}-{rid}-existing-story.png'))
                    click('.major-story-article [data-story-return]')
                    p.wait_for_function("(id)=>atlasStoryBridge.selectedEventId()===id",arg=anchor)
                    print('EXISTING_STORY_ENTRY_RETURN',MODE,device,rid,story,anchor,flush=True)
                    ensure_map()
            for eid in events:
                p.wait_for_function("(id)=>window.HistoryStories.isLinkedEvent({id},'event')",arg=eid)
                event_path(eid,story,year,rid)
        # Leonidas long-distance passage remains a research candidate only.
        # Existing local quarantine route is unchanged.
        for withheld_year in [1879,1880,1882]:
            p.goto(f'http://127.0.0.1:{PORT}/?year={withheld_year}',wait_until='domcontentloaded',timeout=90000)
            p.wait_for_function("(y)=>document.getElementById('workspace')?.dataset.atlasReady==='true'&&atlasStoryBridge.currentYear()===y",arg=withheld_year,timeout=240000)
            install_read_only_route_lookup()
            visible_route(HELD,False,withheld_year)
            assert p.locator('#map [data-route-id="'+HELD+'"]').count()==0
            snapshot(withheld_year,'withheld')
            print('LEONIDAS_WITHHELD',MODE,device,withheld_year,flush=True)
        # Ordinary 1797 calendar/control snapshot: no approval or study release changes.
        p.goto(f'http://127.0.0.1:{PORT}/?year=1797',wait_until='domcontentloaded',timeout=90000)
        p.wait_for_function("document.getElementById('workspace')?.dataset.atlasReady==='true'&&atlasStoryBridge.currentYear()===1797",timeout=240000)
        snapshot(1797,'control')
        print('PASS',MODE,device,'real route pointers, archive links, year/layer controls and original event eligibility',flush=True)
    except Exception:
        p.screenshot(path=str(OUT/f'routes-b05-{MODE}-{device}-failure.png'))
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
file=OUT/f'routes-b05-{MODE}-calendar.json'
file.write_text(json.dumps(snapshots,ensure_ascii=False,indent=2),encoding='utf-8')
if MODE=='candidate':
    from editor113_calendar import expected_calendar
    from editor148_fixed_calendar import complete_calendar
    baseline=json.loads((OUT/'routes-b05-baseline-calendar.json').read_text(encoding='utf-8'))
    assert snapshots==complete_calendar(baseline,expected_calendar(baseline),snapshots,remove_natal=False), 'Original calendar lists, pre-existing routes or event eligibility changed outside exact approved increments'
    print('PASS original calendar/event eligibility and old routes unchanged in both viewports',flush=True)
