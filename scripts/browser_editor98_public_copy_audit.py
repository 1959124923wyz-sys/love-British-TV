#!/usr/bin/env python3
"""Independent desktop reader-copy release audit; no production classifier as oracle.
Run against a served checkout, one shard at a time. All violations are collected,
not silently tolerated. Only a real rendered surface can be a runtime finding.
"""
import argparse
import json
import math
import os
import re
from pathlib import Path
from playwright.sync_api import sync_playwright

P = argparse.ArgumentParser()
P.add_argument("group", choices=["years", "stories", "routes"])
P.add_argument("--shard", type=int, default=0)
P.add_argument("--shards", type=int, default=1)
args = P.parse_args()
assert 0 <= args.shard < args.shards
OUT = Path("browser-smoke-results")
OUT.mkdir(exist_ok=True)
TAG = f"editor98-{args.group}-{args.shard}"
BASE = os.environ.get("ATLAS_TEST_URL", "http://127.0.0.1:8765/")
# Narrow semantic phrases, not isolated negations, dates or the word 史料.
# Independent of AtlasReaderCopy and AtlasPublicCopyGuard.
RULES = {
    "editorial-status": r"史料独立复核尚未完成|公开初稿|研究(?:试阅|候审|预览)|专题编审中|原档待核|(?:尚未|等待)(?:完整)?审核|本(?:轮|批)(?:编辑|审稿|制图|核查)",
    "route-drawing": r"航线为方向示意|航(?:线|向|路)示意|(?:非|不是|并非)船舶实际航迹|非实际航迹|缺段表示|断开的航段仍属同一航次|缺段航路不详|仅绘[^。；]{0,40}(?:方向|水段)|只画[^。；]{0,30}(?:水域|方向)",
    "cartography": r"(?:虚线|色块|示意框|地图|图层|几何|参考坐标|边界).{0,30}(?:未经历史地图实测配准|仅供参考|不代表真实主权|不等于实际控制|不能叠加计算|不用于计算面积)|(?:现代参考坐标|非事件现场|矩形包络|未经历史地图实测配准)",
    "technical-defence": r"(?:本图|本专题|本轮|本批|此处地图).{0,35}(?:不虚构|不编造|仅供|不作.*推定|未完成审核)|(?:不能|不得)将多层颜色叠加|不把.*画成.*疆界",
}
def classify(value, surface=""):
    result = [name for name, pattern in RULES.items() if re.search(pattern, value)]
    # Pure legend explanation about non-boundary markers is not a history fact.
    if surface == "legend" and "（非疆界）" in value:
        result.append("legend-defence")
    return result

NEG = ["公开初稿 · 史料独立复核尚未完成",
       "航线为方向示意，缺段表示同一航次该段航路不详。",
       "虚线为概略历史地理参考，边界未经历史地图实测配准。",
       "断开的航段仍属同一航次，缺段航路不详。"]
POS = ["卡博特最先看见的究竟是哪片海岸，至今没有统一答案。",
       "两种数字各有出处。", "1498年船队去向不详。",
       "当地并非英国领土。", "1496年3月5日亨利七世授予卡博特的第一份特许状",
       "争夺范围（虚线）", "1790年尼亚加拉军事测绘原图"]
assert all(classify(x) for x in NEG)
assert not any(classify(x) for x in POS)

# Scan real rendered blocks, plus attributes (including screen-reader-only
# labels), not raw source, hidden research JSON, or guard-reported warnings.
# Block innerText catches phrases split over inline spans. A closed details
# is inspected only after the real summary control is opened.
SCAN = r"""() => {
 const visible=e=>!!e&&!!e.getClientRects().length&&
   !e.closest('[hidden],[inert]')&&
   getComputedStyle(e).visibility!=='hidden'&&getComputedStyle(e).display!=='none'&&
   !([...document.querySelectorAll('details:not([open])')].some(d=>d.contains(e)&&!d.querySelector('summary')?.contains(e)));
 const surface=e=>e.closest('#atlasPersistentLegend,#mapModeHelp')?'legend':
   e.closest('.leaflet-tooltip,.leaflet-popup')?'map-bubble':
   e.closest('.major-story-article')?'story':
   e.closest('#dossierBody')?'dossier':
   e.closest('#seventeenthEventTools')?'search':
   e.closest('#sidebar')?'sidebar':'shell';
 const rows=[];
 const add=(e,k,v)=>{if(v&&v.trim())rows.push({surface:surface(e),kind:k,
    tag:e.tagName,id:e.id||'',cls:String(e.getAttribute('class')||'').slice(0,200),
    record:e.closest('[data-eid]')?.dataset.eid||e.closest('[data-story-id]')?.dataset.storyId||'',
    value:v.trim()});};
 const skip=e=>e.closest('script,style,template,noscript,canvas');
 for(const e of document.body.querySelectorAll('*')){
  if(skip(e)||!visible(e))continue;
  const direct=[...e.childNodes].filter(n=>n.nodeType===3).map(n=>n.textContent).join('');
  if(direct.trim())add(e,'text',direct);
  if(e.matches('p,li,h1,h2,h3,h4,h5,h6,summary,button,label,td,th,a,.atlas-legend-certainty,.atlas-legend-symbol,.map-mode-help-body>div,.leaflet-tooltip,.leaflet-popup'))
    add(e,'block',e.innerText||e.textContent);
  for(const k of ['title','aria-label','aria-description','alt','placeholder','aria-valuetext','data-tooltip']){
    if(e.hasAttribute(k))add(e,k,e.getAttribute(k));
  }
  for(const k of ['aria-labelledby','aria-describedby']){
    for(const id of (e.getAttribute(k)||'').split(/\s+/)){
      const target=document.getElementById(id);
      if(target)add(e,k,target.textContent);
    }
  }
  for(const pseudo of ['::before','::after']){
    const c=getComputedStyle(e,pseudo).content;
    if(c&&c!=='none'&&c!=='normal'&&c!=='""')add(e,pseudo,c);
  }
 }
 if(document.title)rows.push({surface:'shell',kind:'document-title',value:document.title});
 return rows;
}"""
PIXEL = r"""id=>{
 const e=[...document.querySelectorAll('#map .atlas-voyage-hit')].find(e=>e.getAttribute('data-route-id')===id);
 if(!e||!e.getScreenCTM())return null;
 const m=e.getScreenCTM(),len=e.getTotalLength(),r=document.getElementById('map').getBoundingClientRect();
 if(!len)return null;
 for(const f of [.5,.45,.55,.4,.6,.35,.65,.3,.7,.25,.75,.2,.8,.15,.85,.1,.9,.05,.95]){
  const q=e.getPointAtLength(len*f).matrixTransform(m),x=Math.round(q.x),y=Math.round(q.y);
  if(x<r.left+10||x>r.right-10||y<r.top+10||y>r.bottom-10)continue;
  const top=document.elementFromPoint(x,y);
  if(top===e)return {x,y};
  const pairs=[['ch9-Essex-1574-Tyrone-Lifford','uls1574-essex-tyrone-lifford-scorch-direction'],['ch9-Essex-1575-Carrick-Rathlin','uls1575-drake-carrickfergus-rathlin-assault']];
  if(pairs.some(p=>p.includes(id)&&p.includes(top?.getAttribute('data-route-id'))))return {x,y,shared:true};
 }return null;
}"""

def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))

def parts(g):
    if not isinstance(g, list) or not g:
        return []
    if isinstance(g[0], list) and len(g[0]) == 2 and all(isinstance(x,(int,float)) for x in g[0]):
        return [g]
    return [p for sub in g for p in parts(sub)]

with sync_playwright() as pw:
    browser = pw.chromium.launch(headless=True, args=["--no-sandbox","--disable-dev-shm-usage"])
    page = browser.new_page(viewport={"width":1780,"height":1020})
    page.set_default_timeout(15000)
    findings, errors, coverage, positives = [], [], [], []
    seen = set()
    def snapshot(label):
        page.screenshot(path=str(OUT/f"{TAG}-{label}.png"))
    def inspect(label):
        # Two animation frames plus a short asynchronous-settle window.
        page.evaluate("()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))")
        page.wait_for_timeout(150)
        year = page.evaluate("atlasStoryBridge.currentYear()")
        for row in page.evaluate(SCAN):
            rules = classify(row["value"], row["surface"])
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
            if sum((x["surface"],x["value"])==unique for x in findings)==1 and len(findings)<160:
                name=f"leak-{len(findings)}"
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
    def year_case(y):
        jump(y)
        inspect(f"year-{y}")
        if y%10==0 or y in (1497,1599,1699,1799,1899,1999):
            open_details(page.locator("#sidebar"),f"sidebar-expanded-{y}")
            sidebar_probe(y)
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
    def route_case(entry):
        route=entry["route"]; rid=route["id"]; y=entry["year"]
        jump(y)
        mode=entry["mode"]
        if y>=1600 and page.evaluate("atlasStoryBridge.activeEventWindow()?.mode")!=mode:
            page.locator({"rolling4":"#showRollingFourYears","year":"#showYearEventsOnly","decade":"#showDecadeEventsToYear"}[mode]).click()
            page.wait_for_function("m=>atlasStoryBridge.activeEventWindow()?.mode===m",arg=mode)
        g=page.evaluate("r=>r.voyage_id==='drake-circumnavigation-1577-1580'?AtlasVoyageGeometry.routeGeometryForWorldWrap(r):AtlasVoyageGeometry.routeGeometryForDisplay(r)",route)
        edges=sorted([(a,b) for p in parts(g) for a,b in zip(p,p[1:]) if a!=b],key=lambda ab:math.hypot(ab[0][0]-ab[1][0],ab[0][1]-ab[1][1]),reverse=True)
        q=None
        for a,b in edges[:10]:
            for z in (3,5,8):
                page.evaluate("""([a,b,z])=>{const m=window.__eighteenthSpatialHost.map;m.invalidateSize({pan:false});z=Math.min(z,m.getMaxZoom());const x=m.project(a,z),y=m.project(b,z);m.setView(m.unproject([(x.x+y.x)/2,(x.y+y.y)/2],z),z,{animate:false})}""",[a,b,z])
                page.wait_for_timeout(200)
                q=page.evaluate(PIXEL,rid)
                if q:break
            if q:break
        assert q,(rid,"no real route hit pixel")
        page.mouse.move(q["x"],q["y"])
        page.locator(".leaflet-tooltip").first.wait_for(state="visible")
        inspect(f"route-hover-{rid}")
        page.mouse.click(q["x"],q["y"])
        if q.get("shared"):
            page.locator(f'#dossierBody [data-route-choice="{rid}"]').click()
        page.wait_for_function("id=>atlasStoryBridge.selectedEventId()===id",arg=rid)
        inspect(f"route-dossier-{rid}")
        open_details(page.locator("#dossierBody"),f"route-expanded-{rid}")
        reset()
    try:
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
            items=list(registry.values())[args.shard::args.shards]
            for meta in items:
                attempt(meta["id"],lambda m=meta:story_case(m))
        else:
            catalog=page.evaluate("atlasStoryBridge.publicRouteAuditCatalog()")
            assert catalog
            items=catalog[args.shard::args.shards]
            for entry in items:
                attempt(entry["route"]["id"],lambda e=entry:route_case(e))
    except Exception as exc:
        errors.append({"view":"bootstrap","error":str(exc)})
        snapshot("bootstrap-error")
    finally:
        report={"group":args.group,"shard":args.shard,"covered":coverage,"findings":findings,"coverage_errors":errors,"positive_facts":positives}
        (OUT/f"{TAG}.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
        print("EDITOR98",TAG,"covered",len(coverage),"leaks",len(findings),"coverage errors",len(errors),"positives",len(positives),flush=True)
        for f in findings[:15]:print("READER_LEAK",f["year"],f["view"],f["surface"],f["kind"],f["value"][:240],flush=True)
        browser.close()
    assert coverage and not errors and not findings, f"{TAG}: {len(findings)} leaks, {len(errors)} coverage errors; inspect report"
