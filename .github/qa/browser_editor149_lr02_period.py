#!/usr/bin/env python3
"""#942 LR02 production HTTP reader, no fixture responses or forced clicks."""
import json, os, traceback, math
from pathlib import Path
from urllib.parse import parse_qs, urlparse
from playwright.sync_api import sync_playwright

OUT=Path('browser-smoke-results'); OUT.mkdir(exist_ok=True)
BASE=os.environ.get('ATLAS_URL','http://127.0.0.1:8765/')
DEVICE=os.environ.get('ATLAS_DEVICE','mouse')
TOUCH=DEVICE=='touch'
DOC=json.loads(Path('data/long-running-routes.json').read_text(encoding='utf-8'))
R={r['id']:r for r in DOC['routes'] if r['id'] in ('LR01','LR02')}
S=R['LR02']['story_links'][0]['story_id']
RESULT={'device':DEVICE,'playback':[],'physical':[],'screenshots':[],'failures':[]}
FRAME="()=>{const m=window.__eighteenthSpatialHost.map,c=m.getCenter();return {year:atlasStoryBridge.currentYear(),lat:c.lat,lng:c.lng,zoom:m.getZoom()}}"
PIXEL="""([id,a,b])=>{const h=document.querySelector('#map [data-route-id="'+id+'"]'),rect=document.querySelector('#map').getBoundingClientRect(),m=window.__eighteenthSpatialHost.map,z=m.getZoom();if(!h||!h.getScreenCTM())return null;const x=m.project(a,z),y=m.project(b,z);for(const f of [.5,.4,.6,.3,.7,.2,.8]){const pos=m.latLngToContainerPoint(m.unproject([x.x+(y.x-x.x)*f,x.y+(y.y-x.y)*f],z)),xx=Math.round(rect.left+pos.x),yy=Math.round(rect.top+pos.y);if(xx<=rect.left+8||xx>=rect.right-8||yy<=rect.top+8||yy>=rect.bottom-8||document.elementFromPoint(xx,yy)!==h)continue;const q=h.ownerSVGElement.createSVGPoint();q.x=xx;q.y=yy;if(h.isPointInStroke(q.matrixTransform(h.getScreenCTM().inverse())))return {x:xx,y:yy};}return null;}"""
CUE="""([id,i])=>{const e=document.querySelector('#map [data-long-route-endpoint="'+id+'"][data-endpoint-index="'+i+'"]');if(!e)return null;const b=e.getBoundingClientRect();for(const f of [.5,.3,.7])for(const g of [.5,.3,.7]){const x=b.x+b.width*f,y=b.y+b.height*g;if(document.elementFromPoint(x,y)===e)return {x,y};}return null;}"""
def same(a,b):
    # At most two projected screen pixels, including at ordinary close zoom.
    eps=2*360/(256*2**a['zoom'])
    assert a['year']==b['year'] and a['zoom']==b['zoom'] and abs(a['lat']-b['lat'])<=eps and abs(a['lng']-b['lng'])<=eps,(a,b)
def run(browser):
    ctx=browser.new_context(viewport={'width':1780,'height':1020},has_touch=TOUCH,is_mobile=False,record_video_dir=str(OUT),record_video_size={'width':1780,'height':1020})
    p=ctx.new_page();p.set_default_timeout(20000)
    p.on('console',lambda m:print('console',m.type,m.text,flush=True) if m.type in ('error','warning') else None)
    p.on('pageerror',lambda e:print('pageerror',e,flush=True))
    def click(s):
        el=p.locator(s).first
        el.tap() if TOUCH else el.click()
    def point(q):
        p.touchscreen.tap(q['x'],q['y']) if TOUCH else p.mouse.click(q['x'],q['y'])
    def ready(y):
        p.wait_for_function("y=>document.getElementById('workspace').dataset.atlasReady==='true'&&atlasStoryBridge.currentYear()===y",arg=y,timeout=120000)
    def load(y,q=''):
        p.goto(BASE+'?year='+str(y)+q,wait_until='domcontentloaded',timeout=120000);ready(y)
        assert p.evaluate("matchMedia('(pointer:coarse)').matches")==TOUCH
        assert p.locator('#mapLayerTerritory').is_checked() and p.locator('#mapLayerEvents').is_checked() and p.locator('#toggleRoutes').is_checked()
    def settle():
        p.wait_for_function("()=>!window.__eighteenthSpatialHost.map._animatingZoom&&!window.__eighteenthSpatialHost.map._panAnim?._inProgress")
        p.wait_for_timeout(450)
    def close():
        if p.locator('#resetDossier').is_visible():click('#resetDossier')
        settle()
    def view(center,zoom):
        p.evaluate("([center,zoom])=>{const m=window.__eighteenthSpatialHost.map;m.invalidateSize({pan:false});m.setView(center,zoom,{animate:false});}",[center,zoom]);settle()
    def fit(a,b):
        p.evaluate("([a,b])=>{const m=window.__eighteenthSpatialHost.map;m.invalidateSize({pan:false});m.fitBounds(L.latLngBounds([a,b]),{maxZoom:10,padding:[120,120],animate:false});}",[a,b]);settle()
    def snap(name):
        path=OUT/f'editor149-{DEVICE}-{name}.png';p.screenshot(path=str(path));RESULT['screenshots'].append(str(path))
    def selection(y,r):
        p.wait_for_function("([y,r])=>atlasStoryBridge.currentYear()===y&&atlasStoryBridge.selectedEventId()===r",arg=[y,r])
        assert p.locator(f'#map [data-route-id="{r}"]').count()==1
    def visible(y):
        for rid,expected in [('LR01',1830<=y<=1832),('LR02',1831<=y<=1838)]:
            for attr,count in [('data-route-id',1),('data-route-visual-id',1),('data-long-route-endpoint',2)]:
                assert p.locator(f'#map [{attr}="{rid}"]').count()==count*int(expected),(y,rid,attr)
    def archive(y):
        body=p.locator('#dossierBody');text=body.inner_text()
        assert body.locator('h2').inner_text()=='孟买 → 中国南部沿海｜鸦片贸易'
        assert body.locator('.dossier-kicker').inner_text()=='19世纪30年代 · 战前扩张'
        assert body.locator(':scope > p').all_inner_texts()==R['LR02']['operating_periods'][0]['narrative'].split('\n\n')
        for old in ('1831—1838年','1837年','1838年','Good Success','Vansittart','1,800箱','71箱','无该年单独记录','有同期运输记录','经营时期：待复核','经营时期待复核'):
            assert old not in text,(y,old,text)
        detail=body.locator('details:has(> summary:text-is("跨年运输档案"))')
        assert detail.count()==1 and not detail.evaluate('e=>e.open')
        click('#dossierBody details:has(summary:text-is("跨年运输档案")) summary')
        text=detail.inner_text()
        assert ('无该年单独记录' in text)==(y<1837)
        assert ('有同期运输记录' in text)==(y>=1837)
        for expected in ('Good Success','Vansittart','1,800箱','71箱','1837','1838','15日和21日'):
            assert expected in text,(y,expected,text)
        assert detail.locator('li').all_inner_texts()==[str(o['year'])+'年 · '+o['vessel']+' · '+o['locator']+' · '+o['source_id'] for o in R['LR02']['observations']]
        snap(f'{y}-expanded-archive')
        click('#dossierBody details:has(summary:text-is("跨年运输档案")) summary')
        assert not detail.evaluate('e=>e.open')
        period=body.locator('details:has(> summary:text-is("经营时期与考证"))')
        assert period.count()==1 and not period.evaluate('e=>e.open')
        click('#dossierBody details:has(summary:text-is("经营时期与考证")) summary')
        assert '1831—1838年' in period.inner_text()
        for sid in R['LR02']['operating_periods'][0]['source_ids']:
            assert sid in period.inner_text()
        click('#dossierBody details:has(summary:text-is("经营时期与考证")) summary')
        sources=body.locator('details').filter(has=p.locator('summary',has_text='历史文献与详细考证'))
        assert sources.count()==1 and not sources.evaluate('e=>e.open')
        sources.locator('summary').tap() if TOUCH else sources.locator('summary').click()
        expected_links=[next(s['url'] for s in DOC['sources'] if s['id']==sid) for sid in R['LR02']['source_ids']]
        assert sources.locator('a.source-link').evaluate_all('es=>es.map(e=>e.getAttribute("href"))')==expected_links
        sources.locator('summary').tap() if TOUCH else sources.locator('summary').click()
        assert not sources.evaluate('e=>e.open')
    def roundtrip(y,r,reload_story=False):
        settle();origin=p.evaluate(FRAME)
        click(f'[data-long-route-id="{r}"][data-long-route-story="{S}"][data-long-route-section="finance"]')
        def story():
            p.locator(f'.major-story-article[data-story-id="{S}"]').wait_for(state='visible')
            p.wait_for_function("()=>{const b=document.getElementById('dossierBody').getBoundingClientRect(),e=document.getElementById('story-section-finance')?.getBoundingClientRect();return e&&e.top<=b.bottom&&e.bottom>b.top;}")
            if r=='LR02':
                entry=p.locator('#story-section-finance [data-long-route-jump="LR02"]')
                assert entry.count()==1 and '孟买 → 中国南部沿海｜鸦片贸易 · 19世纪30年代 · 战前扩张' in entry.inner_text()
                assert entry.get_attribute('data-long-route-year')==str(y)
            params=parse_qs(urlparse(p.url).query)
            assert params.get('route')==[r] and params.get('year')==[str(y)] and params.get('section')==['finance'],params
        story()
        if reload_story:p.reload(wait_until='domcontentloaded');ready(y);story()
        click('.major-story-header [data-story-return]');selection(y,r);settle()
        same(origin,p.evaluate(FRAME))
        if r=='LR02':archive(y)
    def finance_reader(y):
        # Actual route card -> finance article, then actively choose its own
        # inline route action (both choices independently at 1831/32).
        load(y,'&route=LR02');selection(y,'LR02')
        click(f'[data-long-route-id="LR02"][data-long-route-story="{S}"][data-long-route-section="finance"]')
        p.locator(f'.major-story-article[data-story-id="{S}"]').wait_for(state='visible')
        for rid in (('LR01','LR02') if y in (1831,1832) else ('LR02',)):
            entry=p.locator(f'#story-section-finance [data-long-route-jump="{rid}"]')
            assert entry.count()==1 and entry.get_attribute('data-long-route-year')==str(y),(y,rid)
            entry.scroll_into_view_if_needed();settle()
            before=p.evaluate("""rid=>{const b=document.getElementById('dossierBody'),s=document.getElementById('story-section-finance'),e=s.querySelector('[data-long-route-jump="'+rid+'"]');return {scroll:b.scrollTop,offset:e.getBoundingClientRect().top-b.getBoundingClientRect().top,year:atlasStoryBridge.currentYear()}}""",rid)
            snap(f'{y}-{rid}-finance-before')
            entry.tap() if TOUCH else entry.click()
            selection(y,rid)
            assert p.locator('[data-story-back]').count()==1
            if rid=='LR02':
                # Return button is added to this dossier; original card assertions
                # still apply to its two narrative paragraphs and frozen evidence.
                archive(y)
            snap(f'{y}-{rid}-finance-card')
            click('[data-story-back]')
            p.locator(f'.major-story-article[data-story-id="{S}"]').wait_for(state='visible')
            settle()
            after=p.evaluate("""rid=>{const b=document.getElementById('dossierBody'),s=document.getElementById('story-section-finance'),e=s.querySelector('[data-long-route-jump="'+rid+'"]');return {scroll:b.scrollTop,offset:e.getBoundingClientRect().top-b.getBoundingClientRect().top,year:atlasStoryBridge.currentYear()}}""",rid)
            assert before['year']==after['year']==y and abs(before['offset']-after['offset'])<=2 and abs(before['scroll']-after['scroll'])<=2,(y,rid,before,after)
            snap(f'{y}-{rid}-finance-return')
            RESULT.setdefault('finance_reader',[]).append({'year':y,'route':rid,'before':before,'after':after})
    def retained_archive(years):
        load(years[0],'&route=LR02');selection(years[0],'LR02');view([12,96],4)
        detail=p.locator('#dossierBody details:has(> summary:text-is("跨年运输档案"))')
        assert not detail.evaluate('e=>e.open')
        click('#dossierBody details:has(summary:text-is("跨年运输档案")) summary')
        original_rows=[str(o['year'])+'年 · '+o['vessel']+' · '+o['locator']+' · '+o['source_id'] for o in R['LR02']['observations']]
        origin=p.evaluate(FRAME)
        for i,y in enumerate(years):
            if i:
                prev=years[i-1];assert abs(y-prev)==1
                click('#nextYear' if y>prev else '#prevYear');ready(y);settle()
            visible(y);same({**origin,'year':y},p.evaluate(FRAME))
            assert p.locator('#jumpYear').input_value()==str(y)
            assert p.locator('#bigYear').inner_text()==str(y)
            params=parse_qs(urlparse(p.url).query)
            assert params.get('year')==[str(y)],params
            if 1831<=y<=1838:
                selection(y,'LR02')
                assert params.get('route')==['LR02'] and detail.count()==1 and detail.evaluate('e=>e.open')
                expected=str(y)+'年 · '+('有同期运输记录' if y in (1837,1838) else '经营期内，无该年单独记录；数量及船次未核定。')
                assert detail.locator('[data-lr02-year-status]').inner_text()==expected
                assert detail.locator('li').all_inner_texts()==original_rows
                assert p.locator('#dossierBody > p').all_inner_texts()==R['LR02']['operating_periods'][0]['narrative'].split('\n\n')
            else:
                assert p.evaluate('atlasStoryBridge.selectedEventId()')!='LR02' and 'route' not in params
                assert detail.count()==0
                assert p.locator('#map [data-route-id="LR01"]').count()==int(y==1830)
            snap(f'archive-sequence-{years[0]}-{i}-{y}')
            RESULT.setdefault('archive_sequence',[]).append({'start':years[0],'step':i,'year':y,'retained':1831<=y<=1838,'url':params})
    def case(name,fn):
        try:fn();print('PASS',name,flush=True)
        except Exception as e:
            RESULT['failures'].append({'case':name,'error':str(e),'traceback':traceback.format_exc()});print('FAIL',name,traceback.format_exc(),flush=True)
            try:snap('failure-'+name)
            except Exception:pass
    def playback():
        load(1830);close();view([12,96],4);origin=p.evaluate(FRAME)
        visible(1830);RESULT['playback'].append({'direction':'forward','year':1830,'frame':origin})
        click('#playBtn')
        for y in range(1831,1840):
            ready(y);visible(y);f=p.evaluate(FRAME);same({**origin,'year':y},f);RESULT['playback'].append({'direction':'forward','year':y,'frame':f})
        click('#playBtn');assert p.locator('#playBtn').get_attribute('aria-pressed')=='false'
        # Original UI has no reverse autoplay: use its actual previous-year button.
        RESULT['playback'].append({'direction':'reverse-step','year':1839,'frame':p.evaluate(FRAME)})
        for y in range(1838,1829,-1):
            click('#prevYear');ready(y);visible(y);f=p.evaluate(FRAME);same({**origin,'year':y},f);RESULT['playback'].append({'direction':'reverse-step','year':y,'frame':f});p.wait_for_timeout(850)
    def first_screen(y):
        load(y,'&route=LR02');selection(y,'LR02');view([12,96],4);snap(str(y)+'-first-screen');archive(y)
        p.reload(wait_until='domcontentloaded');ready(y);selection(y,'LR02');archive(y)
        roundtrip(y,'LR02',True)
    def physical(y,r,kind):
        load(y);close();visible(y)
        assert p.locator('#mapLayerTerritory').is_checked() and p.locator('#mapLayerEvents').is_checked()
        seg=R[r]['segments'][0]
        if kind=='line':
            a,b=seg[1:3];fit(a,b)
            p.wait_for_function(PIXEL,arg=[r,a,b]);q=p.evaluate(PIXEL,[r,a,b]);assert q
            if r=='LR02' and not TOUCH:
                p.mouse.move(q['x'],q['y'])
                tip=p.locator('.atlas-hover').filter(has_text='孟买 → 中国南部沿海｜鸦片贸易')
                tip.wait_for(state='visible')
                assert '19世纪30年代 · 战前扩张' in tip.inner_text() and 'Good Success' not in tip.inner_text()
                snap(f'{y}-lr02-line-hover')
            point(q);selection(y,r)
        elif kind=='west':
            fit(*seg[:2]);q=p.evaluate(CUE,[r,0]);assert q,(y,r,'west cue not topmost')
            if r=='LR02' and not TOUCH:
                p.mouse.move(q['x'],q['y'])
                tip=p.locator('.atlas-hover').filter(has_text='孟买 → 中国南部沿海｜鸦片贸易')
                tip.wait_for(state='visible')
                assert '19世纪30年代 · 战前扩张' in tip.inner_text()
                snap(f'{y}-lr02-west-hover')
            point(q);selection(y,r)
        else:
            # Frozen segment geometry has an exactly coincident east cue.
            # Verify the actual rendered cue bounds coincide, then use the existing
            # collection chooser through a real pointer. Do not move either endpoint.
            assert R['LR01']['segments'][-1][-1]==R['LR02']['segments'][-1][-1]
            view(seg[-1],10)
            locs=[p.locator(f'#map [data-long-route-endpoint="{k}"][data-endpoint-index="1"]') for k in ('LR01','LR02')]
            boxes=[loc.bounding_box() for loc in locs]
            assert all(boxes) and abs(boxes[0]['x']-boxes[1]['x'])<1 and abs(boxes[0]['y']-boxes[1]['y'])<1,boxes
            q=p.evaluate(CUE,['LR02',1]) or p.evaluate(CUE,['LR01',1]);assert q
            point(q)
            for k in ('LR01','LR02'):assert p.locator(f'[data-route-choice="{k}"]').count()==1
            entry=p.locator('[data-route-choice="LR02"]')
            assert entry.locator('strong').inner_text()=='孟买 → 中国南部沿海｜鸦片贸易'
            assert entry.locator('small').inner_text()=='19世纪30年代 · 战前扩张'
            snap(f'{y}-east-overlap-{r}')
            click(f'[data-route-choice="{r}"]');selection(y,r)
        snap(f'{y}-{r}-{kind}-actual-card')
        roundtrip(y,r,kind=='east')
        snap(f'{y}-{r}-{kind}-returned')
        RESULT['physical'].append({'year':y,'route':r,'kind':kind,'pixel':q,'via_existing_overlap_chooser':kind=='east','view_restored':True})
    try:
        case('playback',playback)
        for y in (1834,1831,1832):case(f'finance-reader-{y}',lambda y=y:finance_reader(y))
        for years in ([1834,1835,1836,1837,1836,1835,1834],[1838,1839],[1831,1830]):
            case('retained-archive-'+str(years[0]),lambda years=years:retained_archive(years))
        for y in (1834,1837):case(f'first-screen-{y}',lambda y=y:first_screen(y))
        def coexist():
            load(1831);close();view([12,96],4);visible(1831);snap('1831-two-routes')
            for y in (1830,1831,1832,1833,1834,1837,1838,1839):
                load(y)
                for mode in ('showYearEventsOnly','showRollingFourYears','showDecadeEventsToYear'):
                    click('#'+mode);visible(y)
        case('coexistence-and-modes',coexist)
        for y in (1831,1832):
            for r in ('LR01','LR02'):
                for kind in ('line','west','east'):
                    case(f'{y}-{r}-{kind}',lambda y=y,r=r,kind=kind:physical(y,r,kind))
    finally:
        video=p.video
        ctx.close()
        if video:
            path=OUT/f'editor149-{DEVICE}-actual-map.webm'
            video.save_as(str(path));RESULT['video']=str(path)
        (OUT/f'editor149-{DEVICE}-results.json').write_text(json.dumps(RESULT,ensure_ascii=False,indent=2),encoding='utf-8')
with sync_playwright() as pw:
    browser=pw.chromium.launch(headless=True,args=['--no-sandbox'])
    try:run(browser)
    finally:browser.close()
assert not RESULT['failures'],RESULT['failures']
print('PASS #942 real map',DEVICE,flush=True)
