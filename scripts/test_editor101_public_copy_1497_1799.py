#!/usr/bin/env python3
"""Independent editor101 data-only candidate scope and reader-copy audit.

Run from candidate checkout with the pinned base available:
  python scripts/test_editor101_public_copy_1497_1799.py
  python scripts/test_editor101_public_copy_1497_1799.py --browser
The second form uses real desktop Chrome/Selenium, local port 8765.
Broad matches are a review inventory, not instructions to delete history.
"""
import argparse
import ast
import collections
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = "9459586dab8b274e7c15155bc329fb4346f6a4ec"
SELF = "scripts/test_editor101_public_copy_1497_1799.py"
REPORT = "docs/research/EDITOR101_PUBLIC_COPY_1497_1799_RELAY_20261207.md"
OUT = ROOT / "browser-smoke-results"
OUT.mkdir(exist_ok=True)
TOKEN = re.compile(r"\[\[([^|\]]+)(?:\|[^\]]+)?\]\]")
VISIBLE_EVENT = {"name", "description", "short_description", "date_label"}
VISIBLE_SOURCE = {"label", "title", "publisher"}
VISIBLE_NOTE = {"context", "impact", "geography", "accounting"}
NOTE_PATHS = ["data/historical-detail-notes.json"] + [
    f"data/chapter{i}-detail-notes.json" for i in (9,10,11)
]
def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT, text=True)
def load(path, old=False):
    return json.loads(git("show", BASE+":"+path) if old else (ROOT/path).read_text())
def scope():
    legacy = load("data/stories/index.json", True)["stories"]
    serial = load("data/stories/serial/index.json", True)["topics"]
    preview = load("data/stories/serial/preview-18c-index.json", True)["stories"]
    metas = [(s["id"], s["file"]) for s in legacy if s["status"] in ("published","pilot") and s["start_year"] < 1800]
    metas += [(s["id"], s["article_file"]) for s in serial if s["status"]=="published" and s["publication_review"]=="approved" and s["origin_year"]<1800]
    # history-stories.js admits these two to the ordinary reader even without review18c=1.
    metas += [(s["id"],s["file"]) for s in preview if re.match(r"^E18-T(?:24|25)-",s["id"])]
    stories = dict(metas)
    atlas = ["data/atlas-1497-1509.json"] + [
        f"data/atlas-{year}-{year+9}.json" for year in range(1510,1700,10)
    ]
    chrono = sorted(set(re.findall(r"chronology-preview-[a-z0-9-]+\.json",git("show",BASE+":app.js"))))
    events = atlas+["data/stories/serial/"+s for s in chrono]
    return stories, events
def changes(a,b,path=()):
    if type(a) is not type(b):
        yield path,a,b
    elif isinstance(a,dict):
        if a.keys()!=b.keys():
            yield path,a,b
        else:
            for k in a:
                yield from changes(a[k],b[k],path+(k,))
    elif isinstance(a,list):
        if len(a)!=len(b):
            yield path,a,b
        else:
            for i,(x,y) in enumerate(zip(a,b)):
                yield from changes(x,y,path+(i,))
    elif a!=b:
        yield path,a,b
def allowed(kind,p,a):
    s=".".join(map(str,p))
    if kind=="story":
        return bool(re.fullmatch(r"(title|subtitle|lead|sections\.\d+\.(heading|paragraphs\.\d+)|sources\.\d+\.label|geography_guide\.(summary|places\.\d+\.(label|note)))",s))
    if kind=="notes":
        return len(p)==3 and p[0]=="records" and p[2] in VISIBLE_NOTE
    if len(p)==3 and p[0]=="events" and p[2] in VISIBLE_EVENT:
        return int(a["events"][p[1]]["year"])<1800
    if len(p)==3 and p[0]=="sources" and p[2] in VISIBLE_SOURCE:
        sid=a["sources"][p[1]]["id"]
        return not any(e.get("year",0)>=1800 and sid in e.get("source_ids",[]) for e in a["events"])
    return False
def fields(kind,obj):
    if kind=="story":
        for k in ("title","subtitle","lead"):
            if k in obj: yield k,obj[k]
        for s in obj.get("sections",[]):
            yield s["id"]+".heading",s.get("heading")
            for i,v in enumerate(s.get("paragraphs",[])): yield f'{s["id"]}.{i}',v
        for s in obj.get("sources",[]): yield "source."+s["id"]+".label",s.get("label")
        g=obj.get("geography_guide",{})
        yield "geography_guide.summary",g.get("summary")
        for p in g.get("places",[]):
            for k in ("label","note"): yield "guide."+p["event_id"]+"."+k,p.get(k)
        for i,q in enumerate(obj.get("quantitative_evidence",[])):
            if isinstance(q,dict):
                for k in ("source_label","label","note","summary"):
                    if k in q: yield f"quantitative.{i}.{k}",q[k]
    elif kind=="notes":
        for id,rec in obj.get("records",{}).items():
            for k in VISIBLE_NOTE:
                if k in rec: yield id+"."+k,rec[k]
    else:
        for e in obj.get("events",[]):
            if int(e["year"])<1800:
                for k in VISIBLE_EVENT:
                    if k in e: yield e["id"]+"."+k,e[k]
        for s in obj.get("sources",[]):
            for k in VISIBLE_SOURCE:
                if k in s: yield "source."+s["id"]+"."+k,s[k]
def rules():
    # Reuse the repository's original broad scan verbatim, not a narrowed pass list.
    tree=ast.parse((ROOT/"scripts/audit_atlas46_editorial_copy.py").read_text())
    for node in tree.body:
        if isinstance(node,ast.Assign) and any(isinstance(t,ast.Name) and t.id=="RULES" for t in node.targets):
            original=ast.literal_eval(node.value)
            break
    else: raise AssertionError("existing broad scan RULES not found")
    original["额外编辑提示"]=r"本(?:专题|条|章|站|文|项目|次|批)|编辑|审核|研究候选|核证|读者|地图.{0,12}(?:不得|不能|应当|应|必须|坐标|点位)"
    return {k:re.compile(v,re.I) for k,v in original.items()}
def scan(kind,obj,r):
    hits=[]
    for k,v in fields(kind,obj):
        if not isinstance(v,str): continue
        for line in re.split(r"(?<=[。！？；])",v):
            cats=[name for name,reg in r.items() if reg.search(line)]
            if cats: hits.append({"field":k,"text":line,"categories":cats})
    return hits
def static():
    assert git("merge-base",BASE,"HEAD").strip()==BASE
    stories,events=scope()
    kinds={p:"story" for p in stories.values()}
    kinds.update({p:"event" for p in events})
    kinds.update({p:"notes" for p in NOTE_PATHS})
    changed=set(git("diff","--name-only",BASE,"HEAD").splitlines())
    assert changed <= set(kinds)|{SELF,REPORT},sorted(changed-set(kinds)-{SELF,REPORT})
    r=rules()
    rows=[]; field_total=0
    for path,kind in sorted(kinds.items()):
        a,b=load(path,True),load(path)
        ds=list(changes(a,b))
        for p,v,w in ds:
            assert allowed(kind,p,a),(path,p)
            assert isinstance(v,str) and isinstance(w,str),(path,p,"non-copy change")
            assert TOKEN.findall(v)==TOKEN.findall(w),(path,p,"event link changed")
            if kind=="story" and "paragraphs" in p:
                assert w.strip(),(path,p,"empty paragraph")
            if kind=="story": assert int(a["start_year"])<1800,(path,"wrong century")
        field_total+=len(ds)
        before,after=scan(kind,a,r),scan(kind,b,r)
        rows.append({"file":path,"kind":kind,"changed_fields":len(ds),
                     "before_broad_hits":len(before),"after_broad_hits":len(after),
                     "residuals":after,"diff":[{"path":list(p),"before":v,"after":w} for p,v,w in ds]})
    for t in load("data/stories/serial/index.json", True)["topics"]:
        if t.get("status") == "published" and t.get("origin_year", 1800) < 1800:
            art=load(t["article_file"])
            assert t["publication_review"] == "approved"
            assert len(art["lead"])>=120, (t["id"], "lead")
            assert len("".join(p for s in art["sections"] for p in s["paragraphs"]).encode("utf-16-le"))//2>=3000, (t["id"], "3000 narrative characters")
    sur="data/stories/serial/e6-t16-suriname-1650-1667.json"
    assert load(sur)["sources"]==load(sur, True)["sources"], "Suriname original source objects"
    assert load("data/stories/serial/index.json")==load("data/stories/serial/index.json", True), "all approvals"
    ev={e["id"]:e for e in load("data/atlas-1560-1569.json")["events"]}
    assert "都柏林郡同名" in ev["MUN1569-GARRYSTOWN-MASSACRE"]["description"]
    assert "近代Connello" in ev["MUN1569-CONNELLO-TERROR"]["description"]
    summary={"base":BASE,"head":git("rev-parse","HEAD").strip(),
             "scope_files":len(kinds),"stories":len(stories),"event_files":len(events),
             "detail_note_files":len(NOTE_PATHS),"changed_json_files":sum(bool(x["changed_fields"]) for x in rows),
             "changed_fields":field_total,"before_broad_hits":sum(x["before_broad_hits"] for x in rows),
             "after_broad_hits":sum(x["after_broad_hits"] for x in rows)}
    (OUT/"editor101-public-copy-static.json").write_text(json.dumps({"summary":summary,"files":rows},ensure_ascii=False,indent=2)+"\n")
    print("PASS exact JSON scope, source links, all non-copy fields and event anchors preserved",json.dumps(summary,ensure_ascii=False))
    print("Broad hits are the residual review queue, NOT a clean-publication assertion.")
    return stories
def browser(stories):
    from selenium import webdriver
    from selenium.webdriver.chrome.options import Options
    from selenium.webdriver.support.ui import WebDriverWait
    from selenium.webdriver.common.by import By
    # Real browser scans (not a substitute for map-pointer test).
    opt=Options()
    for flag in ("--headless=new","--no-sandbox","--disable-dev-shm-usage","--disable-gpu","--window-size=1780,1020"):
        opt.add_argument(flag)
    driver=webdriver.Chrome(options=opt)
    driver.set_script_timeout(120)
    wait=WebDriverWait(driver,120)
    rows=[]
    def js(code,*args): return driver.execute_script(code,*args)
    try:
        driver.get("http://127.0.0.1:8765/?year=1497")
        wait.until(lambda d:js("return !!window.HistoryStories?.openStory && !!window.AtlasPublicCopyGuard"))
        # Wait for the asynchronous ordinary-reader manifests to register.
        wait.until(lambda d:js("return window.HistoryStories.eventLinkMarkup({id:'1580S-E002'},'event').length>20"))
        for id,path in stories.items():
            article=load(path)
            driver.execute_async_script("const [id,done]=arguments; Promise.resolve(window.HistoryStories.openStory(id)).then(()=>done(true),e=>done(String(e)));",id)
            expected=["story-section-"+s["id"] for s in article["sections"]]
            wait.until(lambda d:js("return JSON.stringify([...document.querySelectorAll('.major-story-article .story-section')].map(e=>e.id))===JSON.stringify(arguments[0]);",expected))
            for summary in driver.find_elements(By.CSS_SELECTOR,".major-story-article details > summary"):
                if summary.is_displayed() and not js("return arguments[0].parentElement.open",summary):
                    js("arguments[0].scrollIntoView({block:'center'})",summary)
                    summary.click()
            result=js("""
             const a=document.querySelector('.major-story-article');
             const g=window.AtlasPublicCopyGuard;
             const attr=[...a.querySelectorAll('[title],[aria-label]')].flatMap(e=>['title','aria-label'].filter(k=>e.hasAttribute(k)&&g.isWarning(e.getAttribute(k))).map(k=>e.getAttribute(k)));
             const links=[...a.querySelectorAll('.source-list a')].map(e=>e.getAttribute('href'));
             return {warnings:g.visibleWarnings(),attributes:attr,sources:links,text:a.innerText};
            """)
            assert result["sources"]==[s["url"] for s in article["sources"]],(id,"source links")
            hit={"id":id,"warnings":result["warnings"],"attributes":result["attributes"],"text":result["text"]}
            rows.append(hit)
            if hit["warnings"] or hit["attributes"]:
                driver.save_screenshot(str(OUT/("editor101-"+id+"-WARN.png")))
        assert len(rows)==len(stories)
    finally:
        (OUT/"editor101-public-copy-browser.json").write_text(json.dumps(rows,ensure_ascii=False,indent=2)+"\n")
        driver.quit()
    assert not any(x["warnings"] or x["attributes"] for x in rows),"visible story warnings remain"
    # Existing repository real-view checks: 303 dated views and pointer/dossier probes.
    for path in ("scripts/browser_atlas_47_all_years.py","scripts/browser_atlas_47_public_copy_guard.py","scripts/browser_major_story_pilot.py"):
        subprocess.run([sys.executable,path],cwd=ROOT,check=True)
if __name__=="__main__":
    cli=argparse.ArgumentParser()
    cli.add_argument("--browser",action="store_true")
    args=cli.parse_args()
    stories=static()
    if args.browser: browser(stories)
