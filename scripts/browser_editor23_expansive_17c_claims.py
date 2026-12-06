#!/usr/bin/env python3
"""Real desktop Chromium: 1609 paper claim, 1652 English occupation of Scotland, 1670 HBC, 1681 Pennsylvania, layers toggle, original 1599."""
from pathlib import Path
import json
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.common.by import By
root=Path(__file__).resolve().parents[1];out=root/'browser-smoke-results';out.mkdir(exist_ok=True)
# The 5AI physical island contours and dated points retire 14 claim rectangles
# from DISPLAY ONLY; all 53 original documentary features stay in the archive.
source=json.loads((root/'data/seventeenth-century-editor43-5ai-localized-geometries-1600-1699.geojson').read_text(encoding='utf-8'))
claim_data=json.loads((root/'data/seventeenth-century-expansive-colonial-claims-1600-1699.geojson').read_text(encoding='utf-8'))
retired_claims=set(x for x in source['metadata']['unique_original_source_ids'] if x.startswith('claim-'))
def removed_in(y):
    return sum(f['properties']['start_year']<=y<=f['properties']['end_year'] and f['id'] in retired_claims
               for f in claim_data['features'])
def threshold(y,old):
    return max(1,old-removed_in(y))

opt=Options()
for k in ('--headless=new','--disable-gpu','--no-sandbox','--disable-dev-shm-usage','--window-size=1700,1000'):opt.add_argument(k)
d=webdriver.Chrome(options=opt);wait=WebDriverWait(d,85)
def j(s,*a):return d.execute_script(s,*a)
def goto(year,required,forbidden=None):
 d.get(f'http://127.0.0.1:8765/?year={year}')
 wait.until(lambda _:j("return document.getElementById('bigYear')?.textContent===String(arguments[0])",year))
 wait.until(lambda _:j("return document.querySelectorAll('path.atlas-17c-expansive-claim').length>=arguments[0]",threshold(year,required)))
 active=j("return [...document.querySelectorAll('path.atlas-17c-expansive-claim')].length")
 assert active>=threshold(year,required)
 # Persistent key remains available without settings, in the sidebar and never over the map.
 assert j("""const key=document.getElementById('atlasPersistentLegend'),facts=document.querySelector('.chapter-facts'),events=document.querySelector('.side-section-head'),sidebar=document.getElementById('sidebar'),map=document.querySelector('.map-stage');
  const k=key.getBoundingClientRect(),f=facts.getBoundingClientRect(),e=events.getBoundingClientRect(),s=sidebar.getBoundingClientRect(),m=map.getBoundingClientRect();
  return key.querySelectorAll('[data-map-color-kind]').length===5&&key.previousElementSibling===facts&&sidebar.contains(key)&&!map.contains(key)&&k.width>0&&k.height>0&&k.top>=f.bottom&&k.bottom<=e.top&&k.left>=s.left&&k.right<=s.right&&k.right<=m.left+1&&getComputedStyle(key).visibility==='visible'"""), 'persistent legend must follow statistics, precede events, and stay outside map'
 if forbidden:assert j("return !document.querySelector(arguments[0])",forbidden)
 d.save_screenshot(str(out/f'editor23-wide-paper-claims-{year}.png'))
 print('PASS',year,active,'large-area SVG polygons')
try:
 goto(1600,1)  # English Crown's paper claim over Ireland, even amid resistance
 goto(1602,1)  # English factory at Bantam (trade licence, NOT Java sovereignty)
 goto(1606,2)  # First Virginia coast-charter eligibility corridor
 goto(1609,1)
 goto(1612,2)  # Surat trading permission from Mughal authority
 goto(1620,7)  # Sea-to-sea Council for New England and separate Plymouth colony
 d.find_element(By.CSS_SELECTOR,'#mapModeHelp > summary').click()
 # A transcontinental paper grant must not paint half a continent by default.
 assert not j("return document.getElementById('showMaximalPaperCharters').checked")
 assert j("return document.querySelectorAll('path.atlas-17c-paper-only').length===0")
 d.find_element(By.ID,'showMaximalPaperCharters').click()
 wait.until(lambda _:j("return document.querySelectorAll('path.atlas-17c-paper-only').length>0"))
 assert j("return [...document.querySelectorAll('path.atlas-17c-paper-only')].every(p=>p.getAttribute('fill')==='none')")
 d.save_screenshot(str(out/'editor23-1620-optional-sea-to-sea-unfilled.png'))
 d.find_element(By.ID,'showMaximalPaperCharters').click()
 wait.until(lambda _:j("return document.querySelectorAll('path.atlas-17c-paper-only').length===0"))
 d.find_element(By.ID,'showSeventeenthClaimDirectory').click()
 wait.until(lambda _:j("return document.querySelectorAll('#dossierBody [data-colonial-directory]').length>=7"))
 assert j("return document.getElementById('dossierBody').textContent.includes('纸面声索')")
 j("document.querySelector('#dossierBody [data-colonial-directory]').click()")
 wait.until(lambda _:j("return !!document.querySelector('#dossierBody .zone-source-links a.source-link')"))
 assert j("return document.getElementById('dossierBody').textContent.includes('历史时段')")
 assert j("return document.querySelectorAll('#dossierBody a.atlas-source-host').length>=1")
 assert j("return [...document.querySelectorAll('#dossierBody a.atlas-source-host')].every(a=>a.textContent.includes('原始来源网站') && a.textContent.includes(new URL(a.href).hostname.replace(/^www\\./,'')))")
 assert j("return document.querySelector('#dossierBody .zone-dossier-facts').textContent.includes('历史时段')")
 assert not j("return document.getElementById('dossierBody').textContent.includes('非实测边界')")
 d.save_screenshot(str(out/'editor23-1620-source-directory.png'))
 # Year-scoped documentary directory can be searched and returned to without opening the map legend again.
 assert j("return !!document.querySelector('#dossierBody [data-return-claim-directory]')")
 j("document.querySelector('#dossierBody [data-return-claim-directory]').click()")
 wait.until(lambda _:j("return !!document.querySelector('#dossierBody #claimDirectorySearch')"))
 assert j("return document.querySelectorAll('#dossierBody [data-directory-group]').length>=3")
 j("""const el=document.getElementById('claimDirectorySearch');el.value='没有这种殖民区域';
    el.dispatchEvent(new Event('input',{bubbles:true}));""")
 assert j("return document.querySelectorAll('#dossierBody [data-colonial-directory]:not([hidden])').length===0")
 assert j("return document.querySelector('#claimDirectoryStatus').textContent.startsWith('匹配0 /')")
 j("""const el=document.getElementById('claimDirectorySearch');el.value='';
    el.dispatchEvent(new Event('input',{bubbles:true}));""")
 assert j("return document.querySelectorAll('#dossierBody [data-colonial-directory]:not([hidden])').length>=7")
 d.save_screenshot(str(out/'editor23-1620-searchable-claims-by-type.png'))
 goto(1623,8)  # St Kitts broad island visual claim; not all British-controlled
 goto(1629,3)
 goto(1650,3)  # 1647–1650 rolling source events straddle two ten-year files
 assert j("return document.getElementById('showRollingFourYears').getAttribute('aria-pressed')==='true'")
 assert j("return document.getElementById('seventeenthEventWindowRange').textContent.includes('1647—1650')")
 assert j("return window.atlasStoryBridge.activeEventWindow().from===1647 && window.atlasStoryBridge.activeEventWindow().to===1650")
 assert j("return window.atlasStoryBridge.activeEventWindow().ids.includes('1640S-E016') && window.atlasStoryBridge.activeEventWindow().ids.includes('1650S-E001')")
 assert j("return [...document.querySelectorAll('#eventList [data-eid]')].filter(el=>el.dataset.eid.startsWith('1640S-')).length>=7")
 assert j("return [...document.querySelectorAll('#eventList [data-eid]')].filter(el=>el.dataset.eid.startsWith('1650S-')).length>=15")
 assert not j("return window.atlasStoryBridge.activeEventWindow().ids.includes('1640S-E001')")
 assert j("return window.atlasStoryBridge.activeEventWindow().routeIds.includes('E6-R1649-DUBLIN-DROGHEDA')")
 assert j("return window.atlasStoryBridge.activeEventWindow().routeIds.includes('E6-R1649-DROGHEDA-WEXFORD')")
 d.save_screenshot(str(out/'editor23-1650-rolling-1647-1650.png'))
 goto(1651,4)  # rolls to 1648–1651, not the fixed 1650s chapter
 assert j("return window.atlasStoryBridge.activeEventWindow().from===1648")
 assert not j("return window.atlasStoryBridge.activeEventWindow().ids.includes('1640S-E028')")
 assert j("return window.atlasStoryBridge.activeEventWindow().ids.includes('1640S-E023')")
 assert j("return window.atlasStoryBridge.activeEventWindow().ids.includes('1650S-E010')")
 d.save_screenshot(str(out/'editor23-1651-rolling-1648-1651.png'))
 goto(1652,4)
 goto(1664,5)  # Separate New Jersey and Delaware documentary provinces
 goto(1673,5)  # Dutch recovery: do not retain English New Jersey and Delaware sub-layers
 goto(1674,5)  # English political jurisdiction returns
 goto(1670,7)
 goto(1681,9)
 goto(1682,9)  # Penn's Delaware Lower Counties
 goto(1685,9)  # Company post at Bencoolen, separate from Mughal or Dutch sovereignty
 assert j("return document.getElementById('mapLayerTerritory').checked")
 d.find_element(By.ID,'mapLayerTerritory').click()
 wait.until(lambda _:j("return document.querySelectorAll('path.atlas-17c-expansive-claim').length===0"))
 d.find_element(By.ID,'mapLayerTerritory').click()
 wait.until(lambda _:j("return document.querySelectorAll('path.atlas-17c-expansive-claim').length>=arguments[0]",threshold(1685,9)))
 # Leaflet SVG feature listeners open the original-source dossier, not merely a decorative fill.
 j("""const el=[...document.querySelectorAll('path.atlas-17c-expansive-claim')].find(e=>
    e._leaflet_id!==undefined)||document.querySelector('path.atlas-17c-expansive-claim');
    el.dispatchEvent(new MouseEvent('click',{bubbles:true,cancelable:true,clientX:400,clientY:400}));""")
 wait.until(lambda _:j("return window.historicOverlapDossier?.getAudit?.()?.open===true"))
 assert j("return document.querySelectorAll('#atlasHistoricOverlapPanel .atlas-18c-overlap-card').length>=1")
 assert j("return document.querySelectorAll('#atlasHistoricOverlapPanel .atlas-18c-overlap-source-links a[href^=https]').length>=1")
 assert j("return document.getElementById('dossierBody').textContent.includes('历史')")
 assert j("return document.querySelectorAll('.atlas-18c-overlap-glow').length>=1")
 d.save_screenshot(str(out/'editor23-wide-colonial-source-dossier.png'))
 goto(1688,12)  # Separate enlarged Dominion alongside prior colonial claims
 goto(1690,8)
 goto(1698,8)  # Scottish New Caledonia at Darien and Bengal early Calcutta
 goto(1699,8)
 # Desktop historical reading mode must distinguish this year from earlier
 # decade entries while keeping all archived records intact and searchable.
 initial=j("return document.querySelectorAll('#eventList .event-item').length")
 assert initial>10 and j("return !document.getElementById('seventeenthEventTools').hidden")
 assert j("return document.getElementById('chapterIntro').textContent.includes('波因河')")
 assert j("return document.getElementById('chapterLabel').textContent.includes('1690—1699')")
 d.find_element(By.ID,'showYearEventsOnly').click()
 year_only=j("return document.querySelectorAll('#eventList .event-item').length")
 assert year_only>0 and year_only<initial,(year_only,initial)
 assert j("return [...document.querySelectorAll('#eventList .event-item')].every(el=>el.querySelector('small')?.textContent.includes('1699'))")
 d.find_element(By.ID,'showRollingFourYears').click()
 assert j("return document.querySelectorAll('#eventList .event-item').length===arguments[0]",initial)
 d.find_element(By.ID,'showDecadeEventsToYear').click()
 assert j("return document.querySelectorAll('#eventList .event-item').length>arguments[0]",initial)
 d.find_element(By.ID,'showRollingFourYears').click()
 assert j("return document.querySelectorAll('#eventList .event-item').length===arguments[0]",initial)
 j("""const el=document.getElementById('seventeenthEventSearch');el.value='无此历史记录测试';
    el.dispatchEvent(new Event('input',{bubbles:true}));""")
 assert j("return document.querySelectorAll('#eventList .event-item').length===0")
 assert j("return !!document.querySelector('#eventList .atlas-event-empty')")
 d.find_element(By.ID,'clearSeventeenthEventSearch').click()
 assert j("return document.querySelectorAll('#eventList .event-item').length===arguments[0]",initial)
 d.save_screenshot(str(out/'editor23-1699-year-scope-and-search.png'))
 # Dense 17th-century clusters expose a record list instead of a grid of 30+ icons.
 biggest=j("return [...document.querySelectorAll('.atlas-aggregate')].sort((a,b)=>Number(b.querySelector('strong')?.textContent)-Number(a.querySelector('strong')?.textContent))[0]?.querySelector('strong')?.textContent||'0'")
 if int(biggest)>8:
  j("""const marker=[...document.querySelectorAll('.atlas-aggregate')].sort((a,b)=>
   Number(b.querySelector('strong')?.textContent)-Number(a.querySelector('strong')?.textContent))[0];
   marker.dispatchEvent(new MouseEvent('click',{bubbles:true,cancelable:true}));""")
  wait.until(lambda _:j("return !!document.querySelector('#dossierBody .cluster-list')"))
  assert j("return document.querySelectorAll('.atlas-flyout-icon').length===0")
  d.save_screenshot(str(out/'editor23-1699-compact-cluster-list.png'))
 d.get('http://127.0.0.1:8765/?year=1599')
 wait.until(lambda _:j("return document.getElementById('bigYear')?.textContent==='1599'"))
 assert j("return document.querySelectorAll('path.atlas-17c-expansive-claim').length===0")
 assert j("return document.getElementById('eventCount').textContent!=='0项'")
 print('PASS 1599 legacy atlas unaffected')
except Exception:
 d.save_screenshot(str(out/'editor23-wide-claim-error.png'));raise
finally:d.quit()
