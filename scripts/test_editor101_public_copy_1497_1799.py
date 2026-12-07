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
BASE = "24e140427fb115250cceb2bb9e703cad9b11a258"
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
    from editor107_frozen_copy import scope as exact_scope
    exact_scope()
    assert all(p in kinds for p in changed if p.startswith('data/')), sorted(p for p in changed if p.startswith('data/') and p not in kinds)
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
    for p,minimum in (("data/stories/serial/e6-t14-navigation-acts-anglo-dutch-wars.json",5001),("data/stories/serial/e6-t09-new-netherland-new-york.json",4500)):
        assert len("".join(v for s in load(p)["sections"] for v in s["paragraphs"]).encode("utf-16-le"))//2>=minimum,p
    for s in load("data/stories/serial/e6-t15-bank-war-colonial-capital.json")["sections"]:
        assert len("".join(s["paragraphs"]).encode("utf-16-le"))//2>250,s["id"]
    for id in ["1590S-E001","1590S-E002","1590S-E004","1590S-E008","1590S-E009","1590S-E010","1590S-E013","1590S-E018","1590S-E020","1590S-E023","1590S-E024","1590S-E026","1590S-E029","1590S-E033","1590S-E035","1590S-E036"]:
        assert "现代地理参考坐标" in load("data/chapter11-detail-notes.json")["records"][id]["geography"]
    assert len("".join(p for s in load("data/stories/spanish-armada-invasion-channel-battles-and-war-1585-1599.json")["sections"] for p in s["paragraphs"]).encode("utf-16-le"))//2>=3700
    drake=load("data/atlas-1570-1579.json")
    ev={e["id"]:e for e in drake["events"]}
    assert ev["GAP1578-VALPARAISO"]["description"]=="1578年12月上旬，德雷克的英格兰私掠船在西属智利的瓦尔帕莱索港突袭载金西班牙商船，并洗劫港口仓储与房屋。智利国家图书馆明确记载黄金、仓库和民居被劫掠；1579年秘鲁总督托莱多致函亦记录该船于1578年12月6日抵达圣地亚哥港（即瓦尔帕莱索）并劫获载金船只。其他历史叙事给出12月4日前后，故不强行唯一化日期。行动属于对西班牙殖民经济的武装私掠；文书记载集中在瓦尔帕莱索港的商船、仓库和房屋，智利其他地区的居民受损情况未见同一文书记述。"
    assert ev["PAC1578-MOCHA-LAFKENCHE"]["description"]=="1578年11月德雷克船队抵达智利莫查岛（Isla Mocha），从当地取得食物和补给，并与Lafkenche（马普切沿海群体）居民接触。智利国家图书馆提到德雷克在岛上受伤的传统记载；交战细节、先动武方及死伤数量在不同时代叙述中尚有差异。莫查岛当时仍有自己的拉夫肯切居民社会，这次海上接触涉及补给与冲突；参与者范围和人员伤亡缺少一致记载。"
    for id in ("GAP1578-VALPARAISO","PAC1578-MOCHA-LAFKENCHE"):
        e=ev[id]
        assert e["actual_English_territory_created"] is False
        assert e["actual_English_land_area_sqkm"] is None
        assert e["historical_control_boundary_verified"] is False
    sur="data/stories/serial/e6-t16-suriname-1650-1667.json"
    assert load(sur)["sources"]==load(sur, True)["sources"], "Suriname original source objects"
    # Exact reviewed Suriname copy allowlist, not a general field exemption.
    approved = json.loads("[[[\"sections\",1,\"paragraphs\",2],\"地图的参考点采用今日Fort Zeelandia，即与英属时期Fort Willoughby相关的河口防御遗址。有据的现代堡址能够让读者在地图上找到殖民管理节点，却并不是1650年每座英国糖园的地块中心。 这一地区的最初英殖民据点并不是一条伸向西南方丛林的军事边界；船只只能在具体河口和适合靠岸处活动，实际农业发展依赖长期的地方劳工与补给安排。\",\"今Fort Zeelandia是与英属时期Fort Willoughby相关的河口防御遗址。 这一地区的最初英殖民据点并不是一条伸向西南方丛林的军事边界；船只只能在具体河口和适合靠岸处活动，实际农业发展依赖长期的地方劳工与补给安排。\"],[[\"sections\",2,\"paragraphs\",2],\"外来特许状给殖民领袖一种可转让的英方行政权益，却无法证明沿河上游全部原住民区域被征服。即便在现代地图上显示苏里南国名，也不可以把今日领土当作1657年英属土地面积。\",\"外来特许状给殖民领袖一种可转让的英方行政权益，却无法证明沿河上游全部原住民区域被征服。\"],[[\"sections\",3,\"paragraphs\",2],\"英格兰曾经掌握部分庄园和河口贸易路线，不等于英国拥有苏里南原住民村落以及南美洲全部森林。若未来取得1660年代种植园原始地图，应逐地块定位并在争议地界上使用虚线。 对于“约五十处”这个数字，还必须确定作者是在描述1650年代、1667年前夕还是整个十七世纪英方时期；当前公开档案简介未给出逐庄园成立年份，故只能保留约数与时期。\",\"英格兰曾经掌握部分庄园和河口贸易路线，不等于英国拥有苏里南原住民村落以及南美洲全部森林。 对于“约五十处”这个数字，还必须确定作者是在描述1650年代、1667年前夕还是整个十七世纪英方时期；当前公开档案简介未给出逐庄园成立年份，故只能保留约数与时期。\"],[[\"sections\",7,\"paragraphs\",2],\"殖民权力易手也未终止当地被奴役人口的强迫劳动。地图先标1667年荷方首次占据，再接同年英方反夺与1668年荷方重新取得控制，现代堡址为具名位置，国界以及全部糖园产权和当年居民迁移数仍不能靠欧洲条约文字直接计算。 这种英荷军事换旗与纽约等地的1664年前后政权转换可以比较，但同一份和约涉及多个地点的不同谈判条件，不能把苏里南视作纽约的单笔现金交换。\",\"殖民权力易手也未终止当地被奴役人口的强迫劳动。1667年荷方首次占据据点，同年英方反夺，1668年荷方重新取得控制。欧洲条约未列明全部糖园产权及居民迁移人数。 这种英荷军事换旗与纽约等地的1664年前后政权转换可以比较，但同一份和约涉及多个地点的不同谈判条件，不能把苏里南视作纽约的单笔现金交换。\"],[[\"sections\",9,\"heading\"],\"十、为什么不能把全苏里南涂成英国殖民地\",\"十、苏里南河沿岸的糖业庄园与原住民社会\"],[[\"sections\",9,\"paragraphs\",0],\"本专题的可验证控制对象是17世纪英殖民者沿苏里南河建立的糖业庄园、管理据点及防务设施，以及1667年荷兰对这些据点的夺取。原住民在内陆和其他河流拥有持续的生活和政治空间。\",\"17世纪英格兰殖民者沿苏里南河建立糖业庄园、管理据点及防务设施，1667年荷兰夺取这些据点。原住民在内陆和其他河流拥有持续的生活和政治空间。\"],[[\"sections\",9,\"paragraphs\",1],\"一张后世1737年的种植园地图有参考价值，却不是1650年英方原始田界测量图。不同年份的河岸、庄园产权变迁不能从较晚地图直接逆推，尤其不能从现代边界得出英属面积。\",\"1737年种植园地图记录了后来沿河庄园的分布；1650年英方庄园的逐宗土地范围不详。\"],[[\"sections\",9,\"paragraphs\",2],\"未来可以把逐个已证姓名的庄园、所在支流、转让前后主人和土地位置作为单点或带虚线误差的范围。到那之前，[[1650S-E121|英方移入]]、[[1660S-E125|荷方首次夺取]]、[[1660S-E126|英军反夺]]与[[1660S-E127|荷方重占]]仍应只显示有历史来源支撑的河口堡址。 今后如取得每一份旧庄园产权名单，还要确认旧地主被没收前后的占地方式、同一河流上的改名和各年份产糖能力，才适宜把点位扩展为有误差范围的历史地块。\",\"[[1650S-E121|英方移入]]、[[1660S-E125|荷方首次夺取]]、[[1660S-E126|英军反夺]]与[[1660S-E127|荷方重占]]构成苏里南河口殖民据点多次易手的历史。\"],[[\"geography_guide\",\"summary\"],\"苏里南位于南美洲东北岸。由大西洋进入苏里南河，今帕拉马里博的堡址是英方河道防御与殖民管理的参考点；糖园沿河及支流分布。Lokono、Kari’na等原住民社会生活在沿海与内陆，有自己的土地与社会关系。殖民据点、种植园和原住民生活空间相互交错，不能按现代国境认定实控。以下四个事件共用现代堡址，仅表示不同年代的殖民变化。\",\"苏里南位于南美洲东北岸。苏里南河口的威洛比堡（今帕拉马里博）曾是英方河道防御与殖民管理据点；糖园沿河及支流分布。Lokono、Kari’na等原住民社会生活在沿海与内陆，有自己的土地与社会关系。\"],[[\"geography_guide\",\"places\",0,\"note\"],\"英格兰殖民者自巴巴多斯迁入。1667年手绘地图（JCB C-0028）描绘苏里南河、科默韦讷河、堡垒及种植园。约50处糖园是早期糖业概数；被贩来的非洲人遭强迫劳动，原住民土地也受到殖民扩张压力。旧图不能给出每处庄园或内陆社会的确切边界。\",\"英格兰殖民者自巴巴多斯迁入。1667年手绘地图（JCB C-0028）描绘苏里南河、科默韦讷河、堡垒及种植园。约50处糖园是早期糖业概数；被贩来的非洲人遭强迫劳动，原住民土地也受到殖民扩张压力。\"],[[\"geography_guide\",\"places\",2,\"note\"],\"和约之后，英军一度重新取得殖民据点。泽兰档案2035–007（1668年1月13日，见SU08注61）有相关记载。外交归属与战时驻军控制须分开，各糖园是否随堡垒换旗尚不清楚。\",\"和约之后，英军一度重新取得殖民据点。泽兰档案2035–007（1668年1月13日，见SU08注61）有相关记载。各糖园是否随堡垒换旗尚不清楚。\"],[[\"geography_guide\",\"places\",3,\"note\"],\"至1668年4月荷方恢复主要殖民控制；个别英方驻军最后撤出的日期仍待核。易手没有解除奴役制度，也没有确定内陆原住民社会的政治疆界。\",\"至1668年4月荷方恢复主要殖民控制；个别英方驻军最后撤出的日期不详。易手没有解除奴役制度，内陆原住民社会继续保有自身政治关系。\"]]")
    def verify_suriname(candidate):
        import copy
        expected=copy.deepcopy(load(sur, True))
        for path,before,after in approved:
            parent=expected
            for k in path[:-1]: parent=parent[k]
            assert parent[path[-1]]==before, ("Suriname baseline drift",path)
            parent[path[-1]]=after
        assert candidate==expected, "Suriname changed outside the 12 exact reviewed replacements"
    verify_suriname(load(sur))
    for mutation in ("source","approval","unreviewed_copy"):
        import copy
        bad=copy.deepcopy(load(sur))
        if mutation=="source": bad["sources"][0]["url"]+="?unexpected"
        elif mutation=="approval": bad["publication_approval"]=None
        else: bad["lead"]+="额外修改"
        try: verify_suriname(bad)
        except AssertionError: pass
        else: raise AssertionError(("Suriname negative control accepted",mutation))
    for p in ("data/stories/bristol-charles-african-captives-prize-1590.json","data/stories/tudor-egyptians-discriminatory-laws-mobility-1531-1598.json"):
        art=load(p)
        assert len("".join(s for section in art["sections"] for s in section["paragraphs"]).encode("utf-16-le"))//2>=3000,p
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
