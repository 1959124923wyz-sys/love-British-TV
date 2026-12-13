"""Run original Selenium gates verbatim; diagnostic observations only."""
import json,runpy,sys,traceback
from pathlib import Path
from selenium import webdriver
ROOT=Path(sys.argv[1]).resolve()
OUT=Path(sys.argv[2]).resolve()
OUT.mkdir(parents=True,exist_ok=True)
script=ROOT/"scripts"/sys.argv[3]
assert script.name in {"browser_atlas_47_public_copy_guard.py","browser_atlas_47_all_years.py"}
original_chrome=webdriver.Chrome
records=[]
def capture(driver,phase):
    try:
        state=driver.execute_script("""return {
          url:location.href,dom:document.readyState,leaflet:typeof window.L,
          topojson:typeof window.topojson,guard:!!window.AtlasPublicCopyGuard,
          bridge:!!window.atlasStoryBridge,atlasReady:document.getElementById('workspace')?.dataset.atlasReady||null,
          jumpMax:document.getElementById('jumpYear')?.max,
          year:document.getElementById('bigYear')?.textContent,
          finder:!!document.getElementById('atlasTopicFinderOpen'),
          map:!!document.querySelector('#map.leaflet-container'),
          availability:document.getElementById('timelineAvailability')?.textContent,
          sidebar:document.getElementById('eventList')?.innerText?.slice(0,400)}""")
        browser=driver.get_log("browser")
        perf=driver.get_log("performance")
        requests={}
        failed=[]
        for entry in perf:
            try:
                m=json.loads(entry["message"])["message"];p=m["params"];rid=p.get("requestId")
                if m["method"]=="Network.requestWillBeSent":
                    requests[rid]={"url":p["request"]["url"],"type":p.get("type")}
                elif m["method"]=="Network.loadingFailed":
                    r=requests.get(rid,{})
                    if p.get("type")!="Image":
                        failed.append({**r,"type":p.get("type"),"error":p.get("errorText"),"blockedReason":p.get("blockedReason"),"canceled":p.get("canceled")})
                elif m["method"]=="Network.responseReceived" and p["response"]["status"]>=400 and p.get("type")!="Image":
                    failed.append({"url":p["response"]["url"],"type":p.get("type"),"status":p["response"]["status"]})
            except (KeyError,ValueError,TypeError):pass
        report={"phase":phase,"state":state,"browser":browser,"failed_non_image_requests":failed}
        records.append(report)
        print("ATLAS47_INIT_DIAGNOSTIC",json.dumps({"phase":phase,"state":state,"errors":[x for x in browser if x.get("level")=="SEVERE"][:20],"failed_non_image_requests":failed[:30]},ensure_ascii=False),flush=True)
    except Exception as exc:
        print("DIAGNOSTIC_UNAVAILABLE",repr(exc),flush=True)
def instrumented_chrome(*args,**kwargs):
    opts=kwargs["options"]
    opts.set_capability("goog:loggingPrefs",{"browser":"ALL","performance":"ALL"})
    d=original_chrome(*args,**kwargs)
    get=d.get;quit=d.quit
    def observed_get(url):
        get(url)
        capture(d,"after-get")
    def observed_quit():
        try:capture(d,"before-quit")
        finally:quit()
    d.get=observed_get
    d.quit=observed_quit
    return d
webdriver.Chrome=instrumented_chrome
try:
    runpy.run_path(str(script),run_name="__main__")
finally:
    (OUT/(script.stem+"-init-diagnostics.json")).write_text(json.dumps(records,ensure_ascii=False,indent=2),encoding="utf-8")
