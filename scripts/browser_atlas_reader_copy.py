#!/usr/bin/env python3
"""Independent desktop reader-copy release audit; no production classifier as oracle.
Run against a served checkout, one shard at a time. All violations are collected,
not silently tolerated. Only a real rendered surface can be a runtime finding.
"""
import argparse
import json
import os
import re
import subprocess
from public_reader_dom import SCAN, classify, POS
from pathlib import Path
from playwright.sync_api import sync_playwright

P = argparse.ArgumentParser()
P.add_argument("group", choices=["years", "stories"])
P.add_argument("--changed-against", help="For data-only PR story checks, exact base SHA; always include historical positive controls")
P.add_argument("--shard", type=int, default=0)
P.add_argument("--shards", type=int, default=1)
args = P.parse_args()
assert 0 <= args.shard < args.shards
OUT = Path("browser-smoke-results")
OUT.mkdir(exist_ok=True)
TAG = f"editor98-{args.group}-{args.shard}"
BASE = os.environ.get("ATLAS_TEST_URL", "http://127.0.0.1:8765/")
def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))

with sync_playwright() as pw:
    browser = pw.chromium.launch(headless=True, args=["--no-sandbox","--disable-dev-shm-usage"])
    page = browser.new_page(viewport={"width":1780,"height":1020})
    page.set_default_timeout(15000)
    findings, errors, coverage, positives = [], [], [], []
    seen, photographed = set(), set()
    inspected=[]
    def snapshot(label):
        page.screenshot(path=str(OUT/f"{TAG}-{label}.png"))
    def inspect(label):
        # Two animation frames plus a short asynchronous-settle window.
        page.evaluate("()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))")
        page.wait_for_timeout(150)
        year = page.evaluate("atlasStoryBridge.currentYear()")
        inspected.append({'view':label,'year':year})
        for row in page.evaluate(SCAN):
            surface = row["surface"]
            rules = classify(row["value"], surface)
            if not rules:
                continue
            key = (label, row["surface"], row["kind"], row["value"])
            if key in seen:
                continue
            seen.add(key)
            row.update(year=year, view=label, rules=rules, url=page.url)
            findings.append(row)
            # Keep the first rendered instance of each exact leak and surface.
            unique = (row["surface"],row["value"])
            if unique not in photographed and len(photographed)<160:
                photographed.add(unique)
                name=f"leak-{len(photographed)}"
                row["screenshot"]=f"{TAG}-{name}.png"
                snapshot(name)
    def attempt(label, callback):
        try:
            callback()
            coverage.append(label)
        except Exception as exc:
            errors.append({"view":label,"error":str(exc)})
            if len(errors)<=20:
                snapshot(f"error-{len(errors)}")
            print("COVERAGE_ERROR",label,str(exc)[:400],flush=True)
    def ready(y):
        page.wait_for_function("(y)=>document.getElementById('workspace')?.dataset.atlasReady==='true'&&window.atlasStoryBridge?.currentYear()===y&&Number(document.getElementById('bigYear').textContent)===y",arg=y,timeout=240000)
    def reset():
        if page.locator("#resetDossier").is_visible():
            page.locator("#resetDossier").click()
        page.wait_for_function("!document.querySelector('.map-stage').inert")
    def jump(y):
        reset()
        if page.evaluate("atlasStoryBridge.currentYear()")!=y:
            field=page.locator("#jumpYear")
            field.fill(str(y));field.press("Enter")
            ready(y)
    def open_details(scope, label):
        # A real click on each closed summary; reopen any nested child.
        # Scan each expanded state; do not force hidden DOM to be visible.
        for _ in range(100):
            closed=scope.locator("details:not([open]) > summary")
            target=next((closed.nth(i) for i in range(closed.count()) if closed.nth(i).is_visible()),None)
            if target is None:
                return
            target.click()
            inspect(label)
        raise AssertionError("more than 100 expandable sections; extend traversal")
    def sidebar_probe(y):
        field=page.locator("#seventeenthEventSearch")
        if field.is_visible():
            field.fill("英国")
            inspect(f"search-hit-{y}")
            field.fill("ATLAS98-NO-MATCH-8247")
            inspect(f"search-empty-{y}")
            field.fill("")
            archive=page.locator("#showFullChapterArchive")
            archive.check()
            field.fill("英国")
            inspect(f"search-full-chapter-{y}")
            field.fill("")
            archive.uncheck()
        rows=page.locator("#eventList [data-eid]")
        if rows.count():
            row=rows.first
            eid=row.get_attribute("data-eid")
            row.click()
            page.wait_for_function("id=>atlasStoryBridge.selectedEventId()===id",arg=eid)
            inspect(f"event-{eid}")
            open_details(page.locator("#dossierBody"),f"event-expanded-{eid}")
            reset()
        # Inspect a real marker hover/click at the existing viewport if present.
        marker=page.locator("#map .leaflet-marker-icon")
        for i in range(min(marker.count(),12)):
            e=marker.nth(i)
            if not e.is_visible():
                continue
            rect=e.bounding_box()
            if not rect:
                continue
            x,ypos=rect["x"]+rect["width"]/2,rect["y"]+rect["height"]/2
            hit=e.evaluate("(e)=>{const r=e.getBoundingClientRect();return e.contains(document.elementFromPoint(r.x+r.width/2,r.y+r.height/2))}")
            if hit:
                page.mouse.move(x,ypos)
                page.wait_for_timeout(250)
                if page.locator(".leaflet-tooltip").count():
                    inspect(f"marker-hover-{y}")
                page.mouse.click(x,ypos)
                if page.locator("#resetDossier").is_visible():
                    inspect(f"marker-click-{y}")
                    open_details(page.locator("#dossierBody"),f"marker-expanded-{y}")
                    reset()
                break
    def area_probe(y):
        # Reuse Atlas44/46 documented geometry and actual physical pointer,
        # including the single Newfoundland case and overlapping Havana.
        jump(y)
        if y==1610:
            page.wait_for_function("window.historicOverlapDossier?.getAudit?.()?.liveAreas>0")
            loc=page.evaluate("""()=>{
              const host=window.__historicOverlapHost,api=window.historicOverlapDossier;
              const f=host.visibleAreaFeatures().find(x=>x.feature.id==='claim-newfoundland-island-1610');
              if(!f)return null;
              const ring=f.feature.geometry.coordinates[0],xs=ring.map(p=>p[0]),ys=ring.map(p=>p[1]);
              let best=null;
              for(let i=1;i<18;i++)for(let j=1;j<18;j++){
                const lon=Math.min(...xs)+(Math.max(...xs)-Math.min(...xs))*i/19,lat=Math.min(...ys)+(Math.max(...ys)-Math.min(...ys))*j/19;
                const inside=ring.reduce((v,a,k)=>{const b=ring[(k+ring.length-1)%ring.length];return ((a[1]>lat)!==(b[1]>lat)&&lon<(b[0]-a[0])*(lat-a[1])/(b[1]-a[1])+a[0])?!v:v},false);
                if(!inside)continue;
                const hits=api.hitCountAt(lat,lon);
                if(hits&&(!best||hits<best.hits))best={lat,lon,hits};
              }return best;
            }""")
            assert loc,"Newfoundland documented area unavailable"
            lat,lon,zoom,api,need=loc["lat"],loc["lon"],6,"historicOverlapDossier",1
        else:
            page.wait_for_function("window.eighteenthOverlapDossier?.getAudit?.()?.loaded")
            lat,lon,zoom,api,need=23.141081,-82.349694,16,"eighteenthOverlapDossier",2
        page.evaluate("([a,b,z])=>window.__eighteenthSpatialHost.map.setView([a,b],z,{animate:false})",[lat,lon,zoom])
        page.wait_for_timeout(250)
        q=page.evaluate("""([lat,lon,name,need])=>{
          const host=window.__eighteenthSpatialHost,map=host.map,api=window[name];
          const p=map.latLngToContainerPoint([lat,lon]),r=map.getContainer().getBoundingClientRect();
          for(const dx of [0,24,-24,40,-40,64,-64])for(const dy of [0,24,-24,40,-40,64,-64]){
            const local=L.point(p.x+dx,p.y+dy),x=r.left+local.x,y=r.top+local.y;
            if(x<r.left+20||x>r.right-20||y<r.top+20||y>r.bottom-20)continue;
            const el=document.elementFromPoint(x,y),ll=map.containerPointToLatLng(local);
            if(el&&!el.closest('.leaflet-marker-icon,.leaflet-control-container,.leaflet-tooltip,.leaflet-popup')&&api.hitCountAt(ll.lat,ll.lng)>=need)return {x,y};
          }return null;
        }""",[lat,lon,api,need])
        assert q,(y,"no actual region pixel")
        page.mouse.move(q["x"],q["y"]);page.wait_for_timeout(300)
        inspect(f"area-hover-{y}")
        page.mouse.click(q["x"],q["y"])
        page.wait_for_function("([a,n])=>window[a].getAudit().open&&window[a].getAudit().selectedCount>=n",arg=[api,need])
        inspect(f"area-dossier-{y}")
        open_details(page.locator("#dossierBody"),f"area-expanded-{y}")
        reset()
    def year_case(y):
        jump(y)
        inspect(f"year-{y}")
        if y%10==0 or y in (1497,1599,1699,1799,1899,1999):
            open_details(page.locator("#sidebar"),f"sidebar-expanded-{y}")
            sidebar_probe(y)
        if y in (1610,1762):
            area_probe(y)
    def story_case(meta):
        sid=meta["id"]
        article=load(meta.get("article_file") or meta["file"])
        y=max(1497,int(meta.get("origin_year",meta.get("start_year",1497))))
        jump(y)
        # Existing public reader API, not a fabricated DOM; registry membership
        # is independently derived from on-disk public status.
        eid=page.evaluate("ids=>ids.find(id=>atlasStoryBridge.eventById(id))||null",meta.get("event_ids",[]))
        assert eid, (sid,"no public linked event")
        # Prefer a real event row and actual story-entry button when available.
        row=page.locator(f'#eventList [data-eid="{eid}"]')
        if row.count() and row.first.is_visible():
            row.first.click()
            entry=page.locator(f'#dossierBody [data-story-open="{sid}"]')
            if entry.count() and entry.first.is_visible():
                entry.first.click()
            else:
                page.evaluate("([id,e])=>HistoryStories.openStory(id,false,e)",[sid,eid])
        else:
            page.evaluate("([id,e])=>HistoryStories.openStory(id,false,e)",[sid,eid])
        reader=page.locator(f'.major-story-article[data-story-id="{sid}"]')
        reader.wait_for(state="visible")
        inspect(f"story-{sid}")
        open_details(reader,f"story-expanded-{sid}")
        actual=reader.locator(".story-sources a.source-link").evaluate_all("es=>es.map(e=>e.getAttribute('href'))")
        expected=[s["url"] for s in article.get("sources",[])]
        assert expected and actual==expected,(sid,"source URLs changed or missing",len(actual),len(expected))
        text=reader.inner_text()
        for phrase in {
            "cabot-bristol-atlantic-voyages-1496-1498":[POS[0]],
            "E18-T05-GARIFUNA-STVINCENT-WAR-DEPORTATION-1763-1797":["1,465人","1,490人",POS[1]],
        }.get(sid,[]):
            assert phrase in text,(sid,"historical evidence lost",phrase)
            positives.append({"story":sid,"phrase":phrase})
        if sid in ("cabot-bristol-atlantic-voyages-1496-1498","E18-T05-GARIFUNA-STVINCENT-WAR-DEPORTATION-1763-1797"):
            snapshot("positive-"+sid)
        reader.locator("[data-story-return]").first.click()
        reader.wait_for(state="hidden")
        inspect(f"story-return-{sid}")
        reset()
    try:
        # Isolated browser scanner negative/positive controls. These are not
        # counted as findings from the real site and never touch production DOM.
        fixture=browser.new_page(viewport={"width":1780,"height":1020})
        fixture.set_content('<p>航线为<span>方向示意</span>，缺段表示同一航次该段航路不详。</p><button aria-label="史料独立复核尚未完成">历史档案</button><details><summary>来源</summary><p>未读手稿原页</p></details><p>两种数字各有出处。</p>')
        rows=fixture.evaluate(SCAN)
        assert any(x["kind"]=="block" and classify(x["value"]) for x in rows),"split visible negative escaped"
        assert any(x["kind"]=="aria-label" and classify(x["value"]) for x in rows),"a11y negative escaped"
        assert not any("未读手稿原页" in x["value"] for x in rows),"closed details incorrectly counted"
        assert any("两种数字各有出处" in x["value"] and not classify(x["value"]) for x in rows),"historical positive lost"
        fixture.locator("summary").click()
        assert any("未读手稿原页" in x["value"] and classify(x["value"]) for x in fixture.evaluate(SCAN)),"expanded negative escaped"
        fixture.close()
        page.goto(BASE+"?year=1497",wait_until="domcontentloaded",timeout=90000)
        ready(1497)
        assert int(page.locator("#jumpYear").get_attribute("max"))>=1999,"ordinary reader cap below 1999"
        if args.group=="years":
            cap=int(page.locator("#jumpYear").get_attribute("max"))
            items=list(range(1497,cap+1))[args.shard::args.shards]
            for y in items:
                attempt(f"year-{y}",lambda y=y:year_case(y))
        elif args.group=="stories":
            early=[s for s in load("data/stories/index.json")["stories"] if s["status"] in ("published","pilot")]
            serial=[s for s in load("data/stories/serial/index.json")["topics"] if
                    (s["status"]=="published" and s["publication_review"]=="approved") or
                    (s.get("public_preview") is True and s["id"].startswith("E20-") and s["status"]=="editorial_review" and s["publication_review"]=="not_submitted")]
            predecessor=[s for s in load("data/stories/serial/preview-18c-index.json")["stories"] if re.match(r"E18-T(?:24|25)-",s["id"]) and not s.get("preview_18c_only")]
            registry={s["id"]:s for s in early+serial+predecessor}
            selected=list(registry.values())
            if args.changed_against:
                changed=set(subprocess.check_output(["git","diff","--name-only",args.changed_against,"HEAD"],text=True).splitlines())
                fixed={"cabot-bristol-atlantic-voyages-1496-1498","E18-T05-GARIFUNA-STVINCENT-WAR-DEPORTATION-1763-1797"}
                preview=next((s["id"] for s in serial if s.get("public_preview")),None)
                if preview: fixed.add(preview)
                indexes={"data/stories/index.json","data/stories/serial/index.json","data/stories/serial/preview-18c-index.json"}
                if not indexes.intersection(changed):
                    selected=[s for s in selected if s["id"] in fixed or (s.get("article_file") or s.get("file")) in changed]
                print("PUBLIC_STORY_SCOPE",len(selected),"of",len(registry),"registry entries; changed files plus fixed controls",flush=True)
            items=selected[args.shard::args.shards]
            for meta in items:
                attempt(meta["id"],lambda m=meta:story_case(m))
    except Exception as exc:
        errors.append({"view":"bootstrap","error":str(exc)})
        snapshot("bootstrap-error")
    finally:
        report={"group":args.group,"shard":args.shard,"covered":coverage,"inspected_views":inspected,"findings":findings,"coverage_errors":errors,"positive_facts":positives}
        (OUT/f"{TAG}.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
        print("EDITOR98",TAG,"covered",len(coverage),"inspected views",len(inspected),"leaks",len(findings),"coverage errors",len(errors),"positives",len(positives),flush=True)
        for f in findings[:15]:print("READER_LEAK",f["year"],f["view"],f["surface"],f["kind"],f["value"][:240],flush=True)
        browser.close()
    assert coverage and not errors and not findings, f"{TAG}: {len(findings)} leaks, {len(errors)} coverage errors; inspect report"
