import os
from pathlib import Path
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
opts=Options()
for arg in ('--headless=new','--no-sandbox','--disable-dev-shm-usage','--disable-gpu','--window-size=1780,1020'): opts.add_argument(arg)
driver=webdriver.Chrome(options=opts);wait=WebDriverWait(driver,120)
js=lambda q,*args:driver.execute_script(q,*args)
out=Path('browser-smoke-results');out.mkdir(exist_ok=True)
base=os.environ.get('ATLAS_TEST_URL','http://127.0.0.1:8765/')
topic="E20-T068-CARIBBEAN-LABOUR-1934-1939";first='E20-T068-NUM34'
try:
 driver.get(base+'?year=1934')
 wait.until(lambda _:js("return document.getElementById('workspace')?.dataset.atlasReady==='true'&&window.HistoryStories?.isLinkedEvent({id:'E20-T030-MANDATE'},'event')"))
 wait.until(lambda _:js("return window.HistoryStories?.isLinkedEvent({id:arguments[0]},'event')&&window.atlasStoryBridge?.activeHasEvent(arguments[0])",first))
 assert js("return window.atlasStoryBridge.activeSpatialHasEvent(arguments[0])",first)
 pending='E20-T058-FEDERATION-OPPOSITION-DISSOLUTION-1953-1963'
 driver.execute_async_script("const done=arguments[arguments.length-1];Promise.resolve(window.HistoryStories.openStory(arguments[0],false,arguments[1])).then(()=>done(true),()=>done(false))",pending,'E20-T058-CONF63')
 assert not driver.find_elements(By.CSS_SELECTOR,'.major-story-article')
 driver.get(base+'?year=1935')
 wait.until(lambda _:js("return document.getElementById('workspace')?.dataset.atlasReady==='true'&&window.atlasStoryBridge?.activeHasEvent('E20-T068-SK35')"))
 js("window.atlasStoryBridge.openEvent(window.atlasStoryBridge.eventById('E20-T068-SK35'))")
 wait.until(lambda _:js("return window.atlasStoryBridge.selectedEventId()==='E20-T068-SK35'&&document.querySelector('#dossierBody')?.innerText.includes('圣基茨')"))
 assert '仍需原卷确认' not in driver.find_element(By.ID,'dossierBody').text
 assert '1938年回顾记录' in driver.find_element(By.ID,'dossierBody').text
 driver.get(base+'?year=1934')
 wait.until(lambda _:js("return document.getElementById('workspace')?.dataset.atlasReady==='true'&&window.HistoryStories?.isLinkedEvent({id:arguments[0]},'event')&&window.atlasStoryBridge?.activeHasEvent(arguments[0])",first))
 assert js("return window.atlasStoryBridge.activeSpatialHasEvent(arguments[0])",first)
 js("window.atlasStoryBridge.openEvent(window.atlasStoryBridge.eventById(arguments[0]))",first)
 wait.until(lambda _:len(driver.find_elements(By.CSS_SELECTOR,'[data-story-open="'+topic+'"]'))>0)
 js("window.HistoryStories.openStory(arguments[0],false,arguments[1])",topic,first)
 article=wait.until(lambda _:driver.find_element(By.CSS_SELECTOR,'.major-story-article'))
 for forbidden in ('现有地理资料支持在布里奇敦','不支持绘出驱逐过程','目前仅作为具年事件','不以现代国界或整个岛屿','地理点仅用于已知聚落','保存原始工资单位与研究证据边界'):
  assert forbidden not in article.text, forbidden
 assert '工资' in article.text and 'Clement Payne' in article.text and '1937年7月26日遭驱逐' in article.text
 for event,y,lat,lng in [('E20-T068-NUM34',1934,10.66668,-61.51889),('E20-T068-BB37',1937,13.10732,-59.62021),('E20-T068-FROME38',1938,18.294068,-78.154692),('E20-T068-KING38',1938,17.997019,-76.793575),('E20-T068-BUT39',1939,None,None)]:
  el=wait.until(lambda _:driver.find_element(By.CSS_SELECTOR,'.major-story-article [data-story-event="'+event+'"]'))
  js("arguments[0].scrollIntoView({block:'center'});arguments[0].click()",el)
  wait.until(lambda _:js("return window.atlasStoryBridge.currentYear()===arguments[0]",y))
  if lat is not None: wait.until(lambda _:js("const c=window.atlasReadViewport().center;return Math.abs(c.lat-arguments[0])<2&&Math.abs(((c.lng-arguments[1])%360+540)%360-180)<2",lat,lng))
  driver.save_screenshot(str(out/(event+'.png')))
 el=driver.find_element(By.CSS_SELECTOR,'.major-story-article [data-story-event="'+first+'"]')
 js("arguments[0].scrollIntoView({block:'center'});arguments[0].dispatchEvent(new MouseEvent('dblclick',{bubbles:true,cancelable:true}))",el)
 wait.until(lambda _:len(driver.find_elements(By.CSS_SELECTOR,'[data-story-back]'))>0)
 js("document.querySelector('[data-story-back]').click()")
 wait.until(lambda _:len(driver.find_elements(By.CSS_SELECTOR,'.major-story-article [data-story-event="'+first+'"]'))>0)
 print('PASS T068 real ordinary-entry desktop chronology, coordinates and event return')
finally:
 driver.quit()
