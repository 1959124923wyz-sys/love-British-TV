#!/usr/bin/env python3
"""Real, disk-loaded, desktop baseline/candidate LR01 map/finance roundtrip; no mocked response."""
import json
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path('.')
e={'story_id':'E19-T26-OPIUM-WARS-CHINA-TREATY-PORTS','section_id':'finance'}
r=next(x for x in json.loads((ROOT/'data/long-running-routes.json').read_text(encoding='utf-8'))['routes'] if x['id']=='LR01')
a,b=r['segments'][0][6:8]
sid=e['story_id']; section=e['section_id']
has_lr02=any(x['id']=='LR02' for x in json.loads((ROOT/'data/long-running-routes.json').read_text(encoding='utf-8'))['routes'])
OUT=Path('browser-smoke-results');OUT.mkdir(exist_ok=True)
PIXEL="""([a,b])=>{const h=document.querySelector('#map [data-route-id="LR01"]'),rect=document.querySelector('#map').getBoundingClientRect(),m=window.__eighteenthSpatialHost.map,z=m.getZoom();if(!h||!h.getScreenCTM())return null;const x=m.project(a,z),y=m.project(b,z);for(const f of [.5,.4,.6,.3,.7,.2,.8]){const pos=m.latLngToContainerPoint(m.unproject([x.x+(y.x-x.x)*f,x.y+(y.y-x.y)*f],z)),xx=Math.round(rect.left+pos.x),yy=Math.round(rect.top+pos.y);if(xx<=rect.left+8||xx>=rect.right-8||yy<=rect.top+8||yy>=rect.bottom-8||document.elementFromPoint(xx,yy)!==h)continue;const q=h.ownerSVGElement.createSVGPoint();q.x=xx;q.y=yy;if(h.isPointInStroke(q.matrixTransform(h.getScreenCTM().inverse())))return {x:xx,y:yy};}return null;}"""
def run(browser,base,new):
    ctx=browser.new_context(viewport={'width':1780,'height':1020})
    p=ctx.new_page();p.set_default_timeout(30000)
    label='candidate' if new else 'baseline'
    def load(y,extra=''):
        p.goto(base+'?year='+str(y)+extra,wait_until='domcontentloaded',timeout=90000)
        p.wait_for_function("y=>document.getElementById('workspace').dataset.atlasReady==='true'&&atlasStoryBridge.currentYear()===y",arg=y,timeout=90000)
    def selected(y):
        p.wait_for_function("y=>atlasStoryBridge.selectedEventId()==='LR01'&&atlasStoryBridge.currentYear()===y",arg=y)
    def story():
        p.locator(f'.major-story-article[data-story-id="{sid}"]').wait_for(state='visible')
        p.wait_for_function("""s=>{const b=document.getElementById('dossierBody').getBoundingClientRect(),e=document.getElementById('story-section-'+s)?.getBoundingClientRect();return e&&e.top<=b.bottom&&e.bottom>b.top;}""",arg=section)
        body=p.locator('#story-section-'+section).inner_text()
        assert ('11,000箱' in body)==new
        assert ('175卢比降至125卢比' in body)==new
        assert '加尔各答' in body
        assert ('印度商人掌握相当一部分产区采购' in body)==new
        assert ('1839年林则徐在广东推行禁烟' in body)==new
        assert p.locator('[data-long-route-jump="LR02"]').count()==int(new and has_lr02)
    def absent():
        assert p.locator('#map [data-route-id="LR02"], #map [data-route-visual-id="LR02"], #map [data-long-route-endpoint="LR02"]').count()==0
    try:
        load(1832)
        cat=p.evaluate("atlasStoryBridge.publicRouteAuditCatalog()")
        assert any(x['route']['id']=='LR02' for x in cat)==(new and has_lr02)
        assert any(x['route']['id']=='LR01' for x in cat)
        p.evaluate("""([a,b])=>{const m=window.__eighteenthSpatialHost.map;m.invalidateSize({pan:false});m.fitBounds(L.latLngBounds([a,b]),{maxZoom:9,padding:[120,120],animate:false});}""",[a,b])
        p.wait_for_function("()=>!!document.querySelector('#map [data-route-id=\"LR01\"]')")
        q=None
        for _ in range(60):
            p.wait_for_function("()=>!window.__eighteenthSpatialHost.map._animatingZoom&&!window.__eighteenthSpatialHost.map._panAnim?._inProgress")
            one=p.evaluate(PIXEL,[a,b]);p.wait_for_timeout(100);two=p.evaluate(PIXEL,[a,b])
            if one and one==two:q=two;break
        assert q,'no topmost actual stroke point'
        p.mouse.click(q['x'],q['y']);selected(1832)
        assert p.locator('#map [data-long-route-endpoint="LR01"]').count()==2
        p.locator(f'[data-long-route-id="LR01"][data-long-route-story="{sid}"][data-long-route-section="{section}"]').click()
        story();p.screenshot(path=str(OUT/f'editor121-{label}-finance.png'))
        p.locator('.major-story-header [data-story-return]').click();selected(1832)
        load(1839,'&story='+sid+'&event=E19-OP-1839-CALCUTTA-AUCTIONS')
        story()
        p.locator('#story-section-'+section+' [data-long-route-jump="LR01"]').click();selected(1832)
        p.locator('[data-story-back]').click();story()
        for y in (1821,1832,1833,1836):
            load(y,'&route=LR02');absent()
            assert p.evaluate("atlasStoryBridge.selectedEventId()")!='LR02'
        print('PASS',label,'physical LR01 hit, finance, return, original story jump/back, LR02 absent',flush=True)
        return cat
    except Exception:
        p.screenshot(path=str(OUT/f'editor121-{label}-failure.png'))
        raise
    finally:ctx.close()
with sync_playwright() as pw:
    browser=pw.chromium.launch(headless=True,args=['--no-sandbox'])
    try:
        old=run(browser,'http://127.0.0.1:8766/',False)
        new=run(browser,'http://127.0.0.1:8765/',True)
        # Historical finance baseline predates both approved Barbados increments.
        catalog=json.loads((ROOT/'data/long-running-routes.json').read_text(encoding='utf-8'))
        annual=json.loads((ROOT/'.github/qa/editor115-lr40-candidate.json').read_text(encoding='utf-8'))
        north=json.loads((ROOT/'.github/qa/editor117-north-atlantic-evidence.json').read_text(encoding='utf-8'))
        lr02=json.loads((ROOT/'.github/qa/editor123-lr02-fixed-evidence.json').read_text(encoding='utf-8'))
        approved={q['id']:{**q,'publication_review':'approved'} for q in [annual['catalog']['routes'][0],*[x['route'] for x in north['registry']],lr02['route']]}
        for rid,route in approved.items():
            assert [q for q in catalog['routes'] if q['id']==rid]==[route],rid
            assert len([q for q in new if q['route']['id']==rid])==1,rid
        assert old==[x for x in new if x['route']['id'] not in approved],'old public route catalog changed'
    finally:browser.close()
