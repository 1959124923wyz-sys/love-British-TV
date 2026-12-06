#!/usr/bin/env python3
"""Ordinary desktop: all 12 original Scottish conquest event entries and exact returns."""
import json
from pathlib import Path
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.common.exceptions import NoSuchElementException,StaleElementReferenceException
root=Path(__file__).resolve().parents[1]
out=root/'browser-smoke-results';out.mkdir(exist_ok=True)
article=json.loads((root/'data/stories/serial/e6-t04-scotland-conquest-prisoners-1650-1652.json').read_text())
atlas=json.loads((root/'data/atlas-1650-1659.json').read_text())
years={e['id']:e['year'] for e in atlas['events']}
opts=Options()
for flag in ('--headless=new','--no-sandbox','--disable-dev-shm-usage','--window-size=1780,1020'):opts.add_argument(flag)
d=webdriver.Chrome(options=opts);w=WebDriverWait(d,120);js=d.execute_script
def hit(sel):
 def ready(_):
  try:
   e=d.find_element(By.CSS_SELECTOR,sel)
   js("arguments[0].scrollIntoView({block:'center',inline:'nearest',behavior:'instant'})",e)
   return e if e.is_enabled() and js("const r=arguments[0].getBoundingClientRect(),h=document.elementFromPoint(r.x+r.width/2,r.y+r.height/2);return h===arguments[0]||arguments[0].contains(h)",e) else False
  except (NoSuchElementException,StaleElementReferenceException):return False
 return w.until(ready)
try:
 for eid in article['related_event_ids']:
  y=years[eid];d.get(f'http://127.0.0.1:8765/?year={y}')
  w.until(lambda _:js("return document.getElementById('workspace')?.dataset.atlasReady==='true'&&window.atlasStoryBridge?.activeHasEvent(arguments[0])",eid))
  hit(f'#eventList [data-eid="{eid}"]').click()
  w.until(lambda _:js("return window.atlasStoryBridge.selectedEventId()===arguments[0]",eid))
  hit('#dossierBody [data-story-open="E6-T04-CONQUEST"]').click()
  w.until(lambda _:js("return document.querySelector('.major-story-article')?.dataset.storyId==='E6-T04-CONQUEST'&&document.querySelectorAll('.major-story-article .story-section').length===15"))
  assert d.find_elements(By.CSS_SELECTOR,'.story-sources')
  assert d.find_elements(By.CSS_SELECTOR,f'.major-story-article [data-story-event="{eid}"]')
  assert js("return document.querySelectorAll('.major-story-article .story-event-link').length===12")
  assert not js("return /GPS|坐标|图钉|地图|制图|侧翼|阵地|部署/.test([...document.querySelectorAll('.major-story-article .story-section')].map(x=>x.innerText).join(' '))")
  d.save_screenshot(str(out/f'scotland-conquest-encyclopedia-{y}-{eid}.png'))
  hit('.major-story-article [data-story-return]').click()
  w.until(lambda _:js("return window.atlasStoryBridge.selectedEventId()===arguments[0]&&!document.querySelector('.major-story-article')",eid))
  assert js("return window.atlasStoryBridge.currentYear()")==y
  print('PASS ordinary real event, article, exact return',y,eid,flush=True)
finally:d.quit()
