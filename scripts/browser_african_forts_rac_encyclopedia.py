#!/usr/bin/env python3
"""Article-only desktop regression: every selected original event, ordinary URL, actual click and return."""
from pathlib import Path
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.common.exceptions import NoSuchElementException,StaleElementReferenceException
out=Path(__file__).resolve().parents[1]/'browser-smoke-results';out.mkdir(exist_ok=True)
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
 for year,eid,topics in [(1618,'1610S-E021',[('E6-T13',13)]),(1662,'1660S-E123',[('E6-T17-AFRICAN-FORTS',12)]),(1663,'1660S-E047',[('E6-T17-AFRICAN-FORTS',12),('E6-T13',13)]),(1665,'1660S-E124',[('E6-T17-AFRICAN-FORTS',12)]),(1665,'1660S-E045',[('E6-T13',13)]),(1672,'1670S-E007',[('E6-T17-AFRICAN-FORTS',12),('E6-T13',13)]),(1680,'1680S-E124',[('E6-T17-AFRICAN-FORTS',12)]),(1684,'1680S-E125',[('E6-T17-AFRICAN-FORTS',12)]),(1698,'1690S-E057',[('E6-T13',13)])]:
  d.get(f'http://127.0.0.1:8765/?year={year}')
  w.until(lambda _:js("return document.getElementById('workspace')?.dataset.atlasReady==='true'&&window.atlasStoryBridge?.activeHasEvent(arguments[0])",eid))
  hit(f'#eventList [data-eid="{eid}"]').click()
  w.until(lambda _:js('return window.atlasStoryBridge.selectedEventId()===arguments[0]',eid))
  for tid,num in topics:
   hit(f'#dossierBody [data-story-open="{tid}"]').click()
   w.until(lambda _:js("return document.querySelector('.major-story-article')?.dataset.storyId===arguments[0]&&document.querySelectorAll('.major-story-article .story-section').length===arguments[1]",tid,num))
   assert d.find_elements(By.CSS_SELECTOR,'.story-sources')
   assert d.find_elements(By.CSS_SELECTOR,f'.major-story-article [data-story-event="{eid}"]')
   assert not js("return /GPS|坐标|本项目|图钉|色块|制图/.test([...document.querySelectorAll('.major-story-article .story-section')].map(x=>x.innerText).join(' '))")
   d.save_screenshot(str(out/f'african-forts-rac-{year}-{eid}-{tid}.png'))
   hit('.major-story-article [data-story-return]').click()
   w.until(lambda _:js("return window.atlasStoryBridge.selectedEventId()===arguments[0]&&!document.querySelector('.major-story-article')",eid))
   assert js('return window.atlasStoryBridge.currentYear()')==year
   print('PASS ordinary real click, article, original return',year,eid,tid,flush=True)
finally:d.quit()
