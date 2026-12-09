#!/usr/bin/env python3
"""Diagnostic only: one real click under the old readiness predicate, no retries or substituted input."""
import json,sys
from pathlib import Path
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.common.exceptions import TimeoutException
out=Path('story-pilot-browser-results');out.mkdir(exist_ok=True)
name,url=sys.argv[1:3]
opt=Options()
for arg in ['--headless=new','--disable-gpu','--no-sandbox','--disable-dev-shm-usage','--window-size=1550,950']:opt.add_argument(arg)
opt.set_capability('goog:loggingPrefs',{'browser':'ALL'})
d=webdriver.Chrome(options=opt);w=WebDriverWait(d,45)
try:
 d.get(url+'?year=1580')
 w.until(lambda d:d.execute_script("""const e=document.querySelector('#eventList .event-item[data-eid="1580S-E002"]');
  if(document.querySelector('#bigYear')?.textContent!=='1580'||!e||!(window.HistoryStories?.eventLinkMarkup?.({id:'1580S-E002'},'event').length>20))return false;
  if(!window.__desmondProbe){
    const rows=[],snap=(kind,extra={})=>rows.push({kind,t:performance.now(),ready:document.getElementById('workspace').dataset.atlasReady||null,
    selected:window.atlasStoryBridge.selectedEventId(),connected:e.isConnected,workspace:document.getElementById('workspace').className,...extra});
    window.__desmondProbe={rows,snap};snap('old-predicate');
    new MutationObserver(()=>snap('list-replaced')).observe(document.getElementById('eventList'),{childList:true});
    new MutationObserver(()=>snap('workspace-change')).observe(document.getElementById('workspace'),{attributes:true,attributeFilter:['data-atlas-ready','class']});
    document.addEventListener('click',ev=>snap('native-click',{trusted:ev.isTrusted,detail:ev.detail,target:ev.target.closest('[data-eid]')?.dataset.eid||null}),true);
    new MutationObserver(()=>snap('dossier-change')).observe(document.getElementById('dossierBody'),{childList:true});
  }return true;"""))
 e=d.find_element(By.CSS_SELECTOR,'#eventList .event-item[data-eid="1580S-E002"]')
 d.execute_script("arguments[0].scrollIntoView({block:'center'})",e)
 e.click()
 try:
  w.until(lambda d:d.find_elements(By.CSS_SELECTOR,'.major-story-enter[data-story-open="munster-desmond-1579-1586"]'))
  result='entry-visible'
 except TimeoutException:
  result='entry-timeout'
 w.until(lambda d:d.execute_script("return document.getElementById('workspace').dataset.atlasReady==='true'"))
 state=d.execute_script("""window.__desmondProbe.snap('final');return {trace:window.__desmondProbe.rows,body:document.getElementById('dossierBody').innerText.slice(0,600),entry:!!document.querySelector('.major-story-enter[data-story-open="munster-desmond-1579-1586"]')};""")
 state.update(name=name,result=result,console=d.get_log('browser'))
 clicks=[x for x in state['trace'] if x['kind']=='native-click']
 assert len(clicks)==1 and clicks[0]['trusted'] and clicks[0]['target']=='1580S-E002',state
 (out/f'desmond-{name}-startup-trace.json').write_text(json.dumps(state,ensure_ascii=False,indent=2))
 d.save_screenshot(str(out/f'desmond-{name}-startup.png'))
 print('DESMOND OLD PREDICATE',json.dumps(state,ensure_ascii=False),flush=True)
finally:d.quit()
