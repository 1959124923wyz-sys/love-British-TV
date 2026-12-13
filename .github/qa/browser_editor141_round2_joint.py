#!/usr/bin/env python3
"""Joint desktop proof from original public event buttons, real route jumps and returns."""
import json,os,re,subprocess
from pathlib import Path
from playwright.sync_api import sync_playwright
import editor141_round2_joint_browser_expectations as joint
out=Path('browser-smoke-results/editor141-round2-joint');out.mkdir(parents=True,exist_ok=True)
device=os.environ['ATLAS_DEVICE'];touch=device=='touch';base='http://127.0.0.1:8765/'
# Stable original public entrances and original section IDs from the nine candidate regressions.
cases=[
 ('T18',1840,'E19-CEY-1840-CROWN-LANDS','T18-3','LR140-CEYLON-UK'),
 ('T03',1834,'E19-MAU-1834-ATLAS-ARRIVAL','T03-1','LR11-CALCUTTA-MAURITIUS'),
 ('T083',1945,'E20-T083-ARRIVE45','t083-2','LR87-BANABA-AUSTRALIA'),
 ('T084',1968,'E20-T084-IND68','t084-3','LR87-NAURU-AUSTRALIA'),
 ('T048',1948,'E20-T048-STR48','e20-t048-1','LR146-ZANZIBAR-UK'),
 ('T011',1930,'E20-T011-DEBT','t011-1','LR128-BURMA-RICE-INDIA'),
 ('E6-T10',1699,'1690S-E103','act-1699','LR38-LISBON'),
 ('T054',1900,'E20-T054-TRADE00','e20-t054-1','LR136-GAMBIA-UK'),
 ('T17',1859,'E19-T17-1859-B03-E01','T17-4','LR26'),
 ('T019',1912,'E20-T019-DREDGE','t019-5','LR83-STRAITS-AUSTRALIA'),
 ('T053',1939,'E20-T053-TAX39','e20-t053-1','LR142-SIERRA-PALM-UK'),
]
def normalized(s):return re.sub(r'\s+','',re.sub(r'\[\[[^|]+\|([^\]]+)\]\]',r'\1',s))
def show_name(s):return s.replace('/','-')
joint.assert_joint()
with sync_playwright() as pw:
    browser=pw.chromium.launch(headless=True,args=['--no-sandbox'])
    ctx=browser.new_context(viewport={'width':1780,'height':1020},has_touch=touch,is_mobile=False)
    p=ctx.new_page();p.set_default_timeout(35000)
    def click(el):
        if isinstance(el,str):el=p.locator(el).first
        el.tap() if touch else el.click()
    def selected(rid,y):
        p.wait_for_function("([id,y])=>atlasStoryBridge.currentYear()===y&&atlasStoryBridge.selectedEventId()===id",arg=[rid,y],timeout=90000)
    def open_event(y,e,sid):
        p.goto(base+'?year='+str(y),wait_until='domcontentloaded',timeout=90000)
        p.wait_for_function("([y,e])=>document.getElementById('workspace').dataset.atlasReady==='true'&&atlasStoryBridge.currentYear()===y&&atlasStoryBridge.activeHasEvent(e)",arg=[y,e],timeout=90000)
        click('#eventList [data-eid="'+e+'"]');selected(e,y)
        click('#dossierBody [data-story-open="'+sid+'"]')
        p.locator('.major-story-article[data-story-id="'+sid+'"]').wait_for(state='visible')
    def screenshot(name):
        path=out/(device+'-'+show_name(name)+'.png');p.screenshot(path=str(path));return str(path)
    proof=[]
    try:
        cat_response=ctx.request.get(base+'data/long-running-routes.json')
        assert cat_response.ok
        joint.catalog_before_tin(cat_response.body());cat=cat_response.json()
        routes={r['id']:r for r in cat['routes']}
        article_paths=[e['path'] for e in joint.entries if e['path'].startswith('data/stories/serial/')]
        docs={json.loads(Path(path).read_bytes())['id']:path for path in article_paths}
        assert len(docs)==11 and len(routes)==107
        assert p.evaluate("matchMedia('(pointer:coarse)').matches")==touch
        for label,y,eid,ss,rid in cases:
            r=routes[rid];link=next(l for l in r['story_links'] if l['section_id']==ss);sid=link['story_id']
            path=docs[sid];response=ctx.request.get(base+path)
            assert response.ok and response.body()==Path(path).read_bytes()
            doc=response.json();prior=json.loads(joint.git('show',joint.f['base']+':'+path))
            sec=next(s for s in doc['sections'] if s['id']==ss)
            old=next(s for s in prior['sections'] if s['id']==ss)
            changed=[q for q in sec['paragraphs'] if q not in old['paragraphs']]
            assert changed,(label,ss)
            open_event(y,eid,sid)
            section=p.locator('#story-section-'+ss)
            assert all(normalized(q) in normalized(section.inner_text()) for q in changed),(label,ss)
            # Scroll actual changed paragraph into the reader viewport, not a synthetic DOM.
            target=next((el for el in section.locator('p').all() if normalized(changed[0]) in normalized(el.inner_text())),None)
            assert target is not None,(label,ss,'no rendered revised paragraph')
            target.scroll_into_view_if_needed()
            article_image=screenshot(label+'-article')
            correction_image=None
            if label=='T03':
                mc=joint.f['mauritius_correction'];corrected_section=p.locator('#story-section-'+mc['section'])
                import editor133_mauritius_prose_browser as mu
                mu.assert_section_copy(p,mc['section'])
                corrected=corrected_section.locator('p').filter(has_text=mc['insert']);assert corrected.count()==1
                corrected.scroll_into_view_if_needed()
                expected=next(s for s in doc['sections'] if s['id']==mc['section'])['paragraphs'][mc['insert_paragraph_index']]
                assert normalized(corrected.inner_text())==normalized(expected) and corrected.inner_text().startswith(mc['insert'])
                assert corrected.locator('[data-story-event="E19-T03-1849-PORTLOUIS-DEPOT"]').count()==1
                assert mc['delete'] not in corrected_section.inner_text()
                assert next(s for s in doc['sources'] if s['id']==mc['source_id'])['access']==mc['source_after']
                correction_image=screenshot('T03-18-approved-correction')
                print('PASS EXACT APPROVED CORRECTION RENDERED',device,label,mc['section'],mc['insert'],correction_image,flush=True)
            if label in ('T011','E6-T10'):
                rc=joint.f['rice_correction' if label=='T011' else 'newfoundland_correction'];corrected=p.locator('#story-section-'+rc['section']+' p').filter(has_text=rc['after']);assert corrected.count()==1
                corrected.scroll_into_view_if_needed();assert rc['before'] not in corrected.inner_text()
                expected=next(s for s in doc['sections'] if s['id']==rc['section'])['paragraphs'][rc['paragraph_index']]
                assert normalized(corrected.inner_text())==normalized(expected)
                assert corrected.inner_text().startswith(rc['after'])
                correction_image=screenshot('T011-2-approved-correction' if label=='T011' else 'E6-T10-act-1699-approved-correction')
                print('PASS EXACT APPROVED CORRECTION RENDERED',device,label,rc['section'],rc['after'],correction_image,flush=True)
            btn=section.locator('[data-long-route-jump="'+rid+'"]');assert btn.count()==1
            assert btn.get_attribute('data-long-route-year')==str(link['year'])
            click(btn);selected(rid,link['year'])
            assert p.locator('#map [data-route-id="'+rid+'"]').count()==1
            assert p.locator('#map [data-long-route-endpoint="'+rid+'"]').count()==2
            p.wait_for_function("()=>!window.__eighteenthSpatialHost.map._animatingZoom&&!window.__eighteenthSpatialHost.map._panAnim?._inProgress")
            map_image=screenshot(label+'-map')
            click('[data-story-back]')
            section.wait_for(state='visible')
            assert all(normalized(q) in normalized(section.inner_text()) for q in changed)
            click('.major-story-header [data-story-return]');selected(eid,y)
            proof.append({'topic':sid,'origin':eid,'year':y,'section':ss,'route':rid,'route_year':link['year'],'article_image':article_image,'map_image':map_image})
            if correction_image:proof[-1]['correction_image']=correction_image
            print('PASS JOINT PUBLIC EVENT / REVISED ARTICLE / MAP / RETURN',device,label,eid,rid,flush=True)
        (out/(device+'-proof.json')).write_text(json.dumps(proof,ensure_ascii=False,indent=2),encoding='utf8')
        print('PASS eleven actual reader entries and map screenshots',device,flush=True)
    except Exception:
        screenshot('failure');raise
    finally:
        ctx.close();browser.close()
