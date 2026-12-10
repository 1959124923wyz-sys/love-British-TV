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
 (1948,"B16-1948-EMPIRE-WINDRUSH-TRINIDAD-TILBURY",[[10.65,-61.516667],[51.4624834579647,0.35855770111084]],[],None,["Empire Windrush","BT 26/1237/91","6月21日","6月22日","5月24日","5月27日","异文","坦皮科","哈瓦那","百慕大","日期疑点","不公布个人名册","492","802","不硬定人数","主动购票","战后重建","种族歧视","1949年1月1日","Ormonde","Almanzora","儿童迁送","留空","方向示意","不是船舶实际航迹"],"https://www.nationalarchives.gov.uk/explore-the-collection/explore-by-time-period/postwar/postwar-caribbean-migration/"),
 (1613,"B15-1613-CLOVE-BANTAM-BACAN-HIRADO",[[-5.97669,106.17213],[33.37103,129.55529]],[],None,["Clove","IOR/L/MAR/A/XIV","1月15日","2月24日","3月7日","6月10日","6月11日","6月12日","港外抵达","实际入港","Satow","手稿原页未读","丁香","松浦镇信","松浦隆信","William Adams","德川家康","德川秀忠","朱印状","MS. Jap. b.2","禁止暴力强售","日本保有主权","1616年","1623年","1610S-E028","留空","方向示意","不是船舶实际航迹"],"https://www.qdl.qa/en/archive/81055/vdc_100000001273.0x0001ad"),
 (1824,"B14-1824-COLUMBUS-QUEBEC-LONDON",[[46.81389,-71.20806],[51.509714,-0.001602]],[],None,["Columbus","1824年","9月5日","Bersimis","10月29日","11月1日","Blackwall","PAF7709","画作不是船舶日志","Lloyd’s List","未读该期原页","The Examiner","12月12日","Clarence","恶作剧","关税","森林","1825年","Baron of Renfrew","STAR","留空","方向示意","不是船舶实际航迹"],"https://www.rmg.co.uk/collections/objects/rmgc-object-102536"),
 (1916,"B13-1916-SUTLEJ-V-CALCUTTA-MADRAS-FIJI",[[22.56263,88.36304],[-18.13683,178.42531]],[],None,["Sutlej V","11月11日","mfm G 7535","59666–60538","第五次","证件不是船舶日志","Brij V. Lal","10月2日","马德拉斯","11月2日","苏瓦港","努库劳岛","异文","3月29日","特立尼达","CSR","五年契约","甘蔗劳动","1917年3月12日","1920年1月","1月1日","1月2日","不抄个人名册","留空","方向示意","不是船舶实际航迹"],"https://www.library.gov.au/research/family-history/family-history-research-guide/indian-emigration-passes-fiji-1879-1916"),
 (1846,"B12-1846-HINDOSTAN-CALCUTTA-SUEZ",[[22.56263,88.36304],[29.97371,32.52627]],[],None,["HINDOSTAN","1842年9月24日","部署航次","1843年1月17日","1846年","1月8日","1月9日","1月17日","1月27日","28日","2月3日","2月23日","Allen’s Indian Mail","异文","P&O/43/1","政府合同","亚丁","埃及转运","Great Liverpool","1869年11月17日","地峡接驳绝不画成海路","留空","方向示意","不是船舶实际航迹"],"https://poheritage.com/wp-content/uploads/ship-data-pdfs/HINDOSTAN%20%281842%29.pdf#page=2"),
 (1866,"B11-1866-TAEPING-FUZHOU-LONDON",[[26.06139,119.30611],[51.50853,-0.12574]],[],None,["Taeping","1866年5月30日","9月6日21:45","PAH8572","Lloyd’s List","Ariel","East India Dock","Serica","画作不是船舶日志","The Public Ledger","6月20日","6月22日","异文","南京条约","五个通商口岸","中国领土","第61页","买办","内地税费","建宁府","茶农","PBH4569","每吨10先令","留空","方向示意","不是船舶实际航迹"],"https://www.rmg.co.uk/collections/objects/rmgc-object-148519"),
 (1860,'R24-1860-TRURO-MADRAS-DURBAN',[[13.08784,80.27847],[-29.8511,31.0255]],[],None,['Truro','马德拉斯','德班','契约劳工'],'https://www.gov.za/news/speeches/premier-sihle-zikalala-arrival-indian-indentured-workers-south-africa-16-nov-2020'),
 (1669,"B10-1669-NONSUCH-RUPERT-LONDON",[[51.49,-78.76],[51.50853,-0.12574]],[],None,["Nonsuch","1669年返程","1669年春季","Charles Hester","主动建议","拉布拉多","166/80","RBO/4/50","1672年","不反向复制1668年去程","留空","方向示意","不是船舶实际航迹"],"https://waskaganish.ca/initial-european-contact/"),
 (1764,"B10-1764-SALLY-ANGOLA-SOUTH-CAROLINA",[[-11,12.5],[32.8,-79.5]],[],None,["Sally","第53号","Gullan","Gallan","1764年8月3日","报道日","330","不推算幸存人数","SlaveVoyages","Providence","种植园","留空","方向示意","不是船舶实际航迹"],"https://catalogs.marinersmuseum.org/media/Media/00001/slaveslloyd00635822369288688217.pdf#page=11"),
 (1668,"B03-1668-NONSUCH-GRAVESEND-RUPERT",[[51.44206,0.37106],[51.49,-78.76]],[],None,["Nonsuch","1668年6月3日","Louis Bird","Resolution岛","Diggs群岛","方向示意"],"https://manitobamuseum.ca/shedding-light-on-the-darker-history-of-nonsuch/"),
 (1947,"B09-1947-ORMONDE-TILBURY-FREMANTLE",[[51.46,0.345],[-32.05,115.73333]],[],None,["Ormonde","10月10日","11月7日","蒂尔伯里","弗里曼特尔","NAA.001.001.0135","预告","Southampton","英国运输部","88名","特定组别","亲人","分送","虐待","留空","方向示意","不是船舶实际航迹"],"https://exhibitions.slwa.wa.gov.au/s/migration/item/431"),
 (1838,"B08-1838-HESPERUS-CALCUTTA-DEMERARA",[[22.56263,88.36304],[6.80448,-58.15527]],[],None,["Hesperus","1月29日","Sand-heads","第430页","德梅拉拉","Mss Eur F728","毛里求斯","5月5日","霍乱","人数","John Gladstone","留空","方向示意","不是船舶实际航迹"],"https://searcharchives.bl.uk/catalog/032-003433059"),
 (1774,"B07-1774-FOX-CAMEROONS-DOMINICA",[[4,9.5],[15.4,-61.3]],[],None,["Fox","148名","17名","不据此推算","推测","留空","方向示意","不是船舶实际航迹"],"https://nmaahc.si.edu/object/nmaahc_2012.5.1"),
 (1764,"B07-1764-BLACK-PRINCE-GOLD-COAST-ANTIGUA",[[5,-1],[17.1,-61.8]],[],None,["Black Prince","第26号","300名","人数未知","第七次","留空","方向示意","不是船舶实际航迹"],"https://www.discoveringbristol.org.uk/browse/slavery/muster-roll361"),
 (1774,'R02-1774-1775-AFRICA-NEW-CALABAR-ST-KITTS',[[4.57032,6.97427],[17.33653,-62.75769]],[],None,['Africa','No.247','方向示意'],'https://www.discoveringbristol.org.uk/browse/slavery/mustor-roll52'),
 (1497,'route1497',[[51.4545,-2.5879],[48.8,-57.2]],[],None,['1497年航行方向示意'],None),
 (1603,'B06-1603-LANCASTER-BANTAM-DOWNS',[[-6.03,106.16],[51.2333,1.4333]],[],None,['James Lancaster','方向示意'],'https://www.macaudata.mo/showbook?bno=b001894')
]
NEW={x[1] for x in CASES if x[1].startswith('B16-')}
# Candidate records identify strokes in both baseline and candidate.
ROUTES={}
END={}
for file in ('data/atlas-1497-1500.json','data/atlas-1600-1609.json','data/stories/serial/chronology-1860-1869.json','data/stories/serial/chronology-1970-1979.json','data/historical-routes-batch02.json','data/historical-routes-batch03.json','data/historical-routes-batch04.json','data/stories/serial/chronology-1870-1879.json','data/historical-routes-batch05.json','data/historical-routes-batch06.json','data/historical-routes-batch07.json','data/historical-routes-batch08.json','data/historical-routes-batch09.json','data/historical-routes-batch10.json','data/historical-routes-batch11.json','data/historical-routes-batch12.json','data/historical-routes-batch13.json','data/historical-routes-batch14.json','data/historical-routes-batch15.json','data/historical-routes-batch16.json'):
    for route in json.loads(Path(file).read_text(encoding='utf-8'))['routes']:
        ROUTES[route['id']]=expected_display_geometry(route,MODE)
        END[route['id']]=route.get('end_year',route.get('year'))
batch=json.loads(Path('data/historical-routes-batch16.json').read_text(encoding='utf-8'))
sources={s['id']:s['url'] for s in batch['sources']}
expected_sources={r['id']:{sources[s] for s in r['source_ids']} for r in batch['routes']}
PRIMARY={
 "B16-1948-EMPIRE-WINDRUSH-TRINIDAD-TILBURY":(11.925,-63.4,7),
 "B15-1613-CLOVE-BANTAM-BACAN-HIRADO":(-5.4,106.75,7),
 "B14-1824-COLUMBUS-QUEBEC-LONDON":(48.825,-68.35,7),
 'B13-1916-SUTLEJ-V-CALCUTTA-MADRAS-FIJI':(19,86.9,5),
 'B12-1846-HINDOSTAN-CALCUTTA-SUEZ':(18.25,87.4,5),
 'B11-1866-TAEPING-FUZHOU-LONDON':(25.475,120.55,6),
 'R24-1860-TRURO-MADRAS-DURBAN':(-6,55,3),
 'B10-1669-NONSUCH-RUPERT-LONDON':(52.85,-79.675,6),
 'B10-1764-SALLY-ANGOLA-SOUTH-CAROLINA':(-11,7.5,4),
 'B03-1668-NONSUCH-GRAVESEND-RUPERT':(62.2,-72,4),
 'B09-1947-ORMONDE-TILBURY-FREMANTLE':(51.545,1.85,6),
 # #139 approved Calcutta–Guiana overlaps this offshore leg at zoom 4.
 'B08-1838-HESPERUS-CALCUTTA-DEMERARA':(16.5,88.3,6),
 'B07-1774-FOX-CAMEROONS-DOMINICA':(8,-36,4),
 'B07-1764-BLACK-PRINCE-GOLD-COAST-ANTIGUA':(10,-37,4),
 'R02-1774-1775-AFRICA-NEW-CALABAR-ST-KITTS':(11,-28,4),
 'route1497':(50,-29,3),
 'B06-1603-LANCASTER-BANTAM-DOWNS':(-26,2,4)
}
COAST_VIEWS={
 "B16-1948-EMPIRE-WINDRUSH-TRINIDAD-TILBURY":[('trinidad-offshore',11.925,-63.4,7),('kingston-offshore',17.45,-77.175,7),('bermuda-offshore',33.05,-63.25,7),('thames-offshore',51.635,1.7,9)]
}
MASKS=coasts() if MODE=='candidate' else {}
snapshots={}
# Test-only synchronous predicate: Playwright 1.51 accepts a Promise as truthy
# before resolving it, so an async predicate returning null does not retry.
ARRIVAL_STABLE = """()=>{
  const state=window.__routeQaArrivalWait;
  const now=performance.now();
  const map=window.__eighteenthSpatialHost?.map;
  if(!map||atlasStoryBridge.activeFocusId()!=='E20-T097-ARR48'||map._animatingZoom||map._panAnim?._inProgress){
    state.last=null;return null;
  }
  const box=map.getContainer().getBoundingClientRect();
  for(const e of document.querySelectorAll('#map .atlas-target-marker,#map .atlas-target-aggregate')){
    const r=e.getBoundingClientRect(),x=Math.round(r.x+r.width/2),y=Math.round(r.y+r.height/2),m=e.closest('.leaflet-marker-icon');
    if(!m||r.width<=0||r.height<=0||x<=box.left||x>=box.right||y<=box.top||y>=box.bottom)continue;
    const style=getComputedStyle(m),childStyle=getComputedStyle(e);
    if(style.visibility!=='visible'||childStyle.visibility!=='visible'||Number(style.opacity)===0||Number(childStyle.opacity)===0)continue;
    if(document.elementFromPoint(x,y)?.closest('.leaflet-marker-icon')!==m)continue;
    const aggregate=e.classList.contains('atlas-target-aggregate');
    const prev=state.last;
    if(!prev||prev.marker!==m||prev.x!==x||prev.y!==y||prev.aggregate!==aggregate){
      state.last={marker:m,x,y,aggregate,since:now};return null;
    }
    // Allow the deferred focus pan to start; then require continuous stable
    // samples for at least 250 ms with no pan, zoom, occlusion or replacement.
    return now-state.started>=400&&now-prev.since>=250?{x,y,aggregate}:null;
  }
  state.last=null;return null;
}"""
def wait_arrival_pointer(p):
    p.evaluate("window.__routeQaArrivalWait={started:performance.now(),last:null}")
    return p.wait_for_function(ARRIVAL_STABLE,polling=50,timeout=18000).json_value()

def probe_delayed_arrival(browser):
    # Isolated real DOM, not the atlas page: reproduce the old null, then
    # exercise the identical fixed predicate through motion and occlusion.
    p=browser.new_page(viewport={'width':600,'height':400})
    try:
        p.set_content("""<div id="map" style="position:relative;width:500px;height:300px"></div>""")
        p.evaluate("""()=>{
          const map=document.getElementById('map');
          window.atlasStoryBridge={activeFocusId:()=> 'E20-T097-ARR48'};
          window.__eighteenthSpatialHost={map:{getContainer:()=>map,_panAnim:{_inProgress:true}}};
          window.__routeQaProbeClicked=false;
        }""")
        old=p.wait_for_function("""async()=>{
          const first=document.querySelector('#map .atlas-target-marker');
          if(!first){
            setTimeout(()=>{
              const m=document.createElement('button');
              m.className='leaflet-marker-icon';m.style='position:absolute;left:80px;top:80px;width:40px;height:40px';
              m.innerHTML='<span class="atlas-target-marker" style="display:block;width:20px;height:20px">X</span>';
              document.getElementById('map').append(m);
              m.addEventListener('click',e=>window.__routeQaProbeClicked=e.isTrusted);
              const cover=document.createElement('div');
              cover.style='position:absolute;inset:0;background:white;z-index:10';
              document.getElementById('map').append(cover);
              setTimeout(()=>{m.style.left='160px';window.__eighteenthSpatialHost.map._panAnim._inProgress=false},300);
              setTimeout(()=>cover.remove(),700);
            },600);
            return null;
          }
          await new Promise(resolve=>setTimeout(resolve,250));
          return first.getBoundingClientRect().x;
        }""",timeout=5000).json_value()
        assert old is None,('old async predicate should resolve null before marker appears',old)
        q=wait_arrival_pointer(p)
        assert q and not q['aggregate'],q
        p.mouse.click(q['x'],q['y'])
        assert p.evaluate("window.__routeQaProbeClicked===true"),q
        print('DELAYED_MARKER_PROBE old_async=null fixed_sync=trusted_click',q,flush=True)
    finally:
        p.close()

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
        p.screenshot(path=str(OUT/f'routes-b16-{MODE}-{device}-{rid}-{tag}-map.png'))
        point(q)
        p.wait_for_function("(id)=>atlasStoryBridge.selectedEventId()===id",arg=rid)
        p.locator('#dossierBody h2').wait_for(state='visible')
        text=p.locator('#dossierBody').inner_text()
        expected = public_facts(rid, facts) if MODE == 'candidate' else facts
        missing=[f for f in expected if f not in text]
        if MODE == 'candidate': assert_public_route_copy(text)
        assert not missing,(MODE,device,rid,missing,text)
        if rid in NEW:
            assert p.locator('#dossierBody [data-story-open]').count()==0
            assert p.locator('#dossierBody [data-locate-event]').count()==0
        assert p.locator('#dossierBody .source-details').count()==1
        click('#dossierBody .source-details summary')
        p.wait_for_function("document.querySelector('#dossierBody .source-details').open")
        urls=p.locator('#dossierBody .source-details .source-link').evaluate_all("(es)=>es.map(e=>e.getAttribute('href'))")
        assert urls and (url is None or url in urls),(rid,urls)
        if rid in NEW:assert set(urls)==expected_sources[rid],(rid,urls)
        p.screenshot(path=str(OUT/f'routes-b16-{MODE}-{device}-{rid}-{tag}-dossier.png'))
        print('ROUTE_POINTER',MODE,device,rid,json.dumps(q),len(urls),'source links',flush=True)
        ensure_map()
    def snapshot(year,rid):
        ensure_map()
        rows=p.locator('#eventList [data-eid]').evaluate_all("es=>es.map(e=>[e.dataset.eid,e.textContent.trim()])")
        ids=p.evaluate("window.atlasStoryBridge.activeEventWindow()?.routeIds||[]")
        audit=p.evaluate("window.atlasDensityAudit?.()||null")
        assert audit and audit['eligibleKeys']==audit['groupedKeys'],audit
        assert all(not row[0].startswith(('B03-','B04-','B05-','B06-','B07-','B08-','B09-','B10-','B11-','B12-','B13-','B14-','B15-','B16-')) for row in rows)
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
        p.screenshot(path=str(OUT/f'routes-b16-{MODE}-{device}-{eid}-story.png'))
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
            if rid in NEW:
                existing=p.evaluate("()=>atlasStoryBridge.eventById('E20-T097-ARR48')")
                assert existing and existing['year']==1948,(MODE,device,existing)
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
            if rid in NEW:
                set_view(51.4624834579647,.35855770111084,9)
                ensure_list()
                click('#eventList [data-eid="E20-T097-ARR48"]')
                p.wait_for_function("atlasStoryBridge.selectedEventId()==='E20-T097-ARR48'")
                click('#dossierBody [data-locate-event="E20-T097-ARR48"]')
                wait_map()
                p.wait_for_function("atlasStoryBridge.activeFocusId()==='E20-T097-ARR48'")
                # The focus ID precedes the deferred animated pan. Wait for the
                # stable, visible, topmost physical marker before clicking.
                q=wait_arrival_pointer(p)
                assert q,(MODE,device,'existing arrival pointer not exposed')
                point(q)
                if q['aggregate']:
                    p.wait_for_timeout(400)
                    row=p.locator('#dossierBody .cluster-entry').filter(has=p.get_by_text('Windrush乘客抵达英国',exact=True))
                    if row.count()==1:
                        if mobile:row.tap()
                        else:row.click()
                    else:
                        target=p.locator('#map .atlas-target-marker').first
                        target.wait_for(state='visible')
                        if mobile:target.tap()
                        else:target.click()
                p.wait_for_function("atlasStoryBridge.selectedEventId()==='E20-T097-ARR48'")
                print('EXISTING_WINDRUSH_EVENT_POINTER',MODE,device,q,flush=True)
                ensure_map()
            for eid in events:
                p.wait_for_function("(id)=>window.HistoryStories.isLinkedEvent({id},'event')",arg=eid)
                event_path(eid,story,year,rid)
        # Druid has no confirmed passage: research only, never an active route.
        p.goto(f'http://127.0.0.1:{PORT}/?year=1779',wait_until='domcontentloaded',timeout=90000)
        p.wait_for_function("document.getElementById('workspace')?.dataset.atlasReady==='true'&&atlasStoryBridge.currentYear()===1779",timeout=240000)
        assert not p.evaluate("(id)=>atlasStoryBridge.activeEventWindow().routeIds.includes(id)", "B08-1779-DRUID-OLD-HARBOUR-BAY-BRISTOL")
        assert p.locator('#map [data-route-id="B08-1779-DRUID-OLD-HARBOUR-BAY-BRISTOL"]').count()==0
        snapshot(1779,'withheld')
        # Ordinary 1797 calendar/control snapshot: no approval or study release changes.
        p.goto(f'http://127.0.0.1:{PORT}/?year=1797',wait_until='domcontentloaded',timeout=90000)
        p.wait_for_function("document.getElementById('workspace')?.dataset.atlasReady==='true'&&atlasStoryBridge.currentYear()===1797",timeout=240000)
        snapshot(1797,'control')
        print('PASS',MODE,device,'real route pointers, archive links, year/layer controls and original event eligibility',flush=True)
    except Exception:
        p.screenshot(path=str(OUT/f'routes-b16-{MODE}-{device}-failure.png'))
        print('FAIL',MODE,device,p.url,p.evaluate("window.atlasReadViewport?.()"),flush=True)
        raise
    finally:
        ctx.close()
with sync_playwright() as pw:
    browser=pw.chromium.launch(headless=True,args=['--no-sandbox','--disable-dev-shm-usage'])
    try:
        probe_delayed_arrival(browser)
        run(browser,False)
        run(browser,True)
    finally:
        browser.close()
file=OUT/f'routes-b16-{MODE}-calendar.json'
file.write_text(json.dumps(snapshots,ensure_ascii=False,indent=2),encoding='utf-8')
if MODE=='candidate':
    baseline=json.loads((OUT/'routes-b16-baseline-calendar.json').read_text(encoding='utf-8'))
    # PR #833, 84c26bf: downloaded raw baseline/candidate calendars for batches 11–18
    # differ ONLY by one exact B19 route in oldRoutes for these two 1866 snapshots.
    # Keep the raw artifact above; normalize only this proven candidate addition.
    compared=snapshots
    if Path('data/historical-routes-batch19.json').is_file():
        added='B19-1866-GREAT-EASTERN-VALENTIA-HEARTS-CONTENT'
        compared=dict(snapshots)
        for key in ('desktop1780x1020-1866','touch390x844-1866'):
            assert key in baseline and key in snapshots, ('Missing audited 1866 snapshot',key)
            before=baseline[key]['oldRoutes']
            after=snapshots[key]['oldRoutes']
            assert before.count(added)==0 and after.count(added)==1, ('Unexpected B19 route multiplicity',key,before,after)
            compared[key]={**snapshots[key],'oldRoutes':[x for x in after if x!=added]}
            print('CALENDAR EXACT B19 ADDITION',key,added,flush=True)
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
    from editor113_calendar import expected_calendar
    from editor113_calendar import expected_approved_route_calendar
    from editor148_fixed_calendar import complete_calendar
    assert compared==complete_calendar(baseline,expected_approved_route_calendar(expected_calendar(baseline)),snapshots,remove_natal=True), 'Original calendar lists, pre-existing routes or event eligibility changed outside exact approved increments'
    print('PASS original calendar/event eligibility and old routes unchanged in both viewports',flush=True)
