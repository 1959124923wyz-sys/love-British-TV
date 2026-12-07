#!/usr/bin/env python3
"""Read ordinary public layers, without substituting routes or events."""
import json, os
from pathlib import Path
from playwright.sync_api import sync_playwright

OUT=Path('browser-smoke-results/editor109');OUT.mkdir(parents=True,exist_ok=True)
URL=os.environ.get('ATLAS_URL','https://1959124923wyz-sys.github.io/love-British-TV/')
TAG=os.environ.get('ATLAS_TAG','live')
SNAP="""()=>{const m=window.__eighteenthSpatialHost.map;const xy=v=>Array.isArray(v)?v.map(xy):[v.lat,v.lng];
 const box=(a,b)=>a>=-14&&a<=33&&b>=35&&b<=120;
 const flat=x=>Array.isArray(x)&&typeof x[0]==='number'?[x]:Array.isArray(x)?x.flatMap(flat):[];
 const rows=[],clusters=[];
 m.eachLayer(l=>{const e=l.getElement?.();if(!e?.isConnected)return;
  if(l instanceof L.Polyline && !(l instanceof L.Polygon)){
   const g=xy(l.getLatLngs()),p=l.feature?.properties||{};
   if(flat(g).some(v=>box(...v)))rows.push({id:e.dataset.routeId||e.dataset.routeVisualId||l.feature?.id||null,
     name:p.name||null,featureKind:p.route_kind||p.display_kind||null,geometry:g,stroke:e.getAttribute('stroke'),className:e.getAttribute('class'),d:e.getAttribute('d')});
  }else if(l.getLatLng){const q=l.getLatLng();if(box(q.lat,q.lng)){
   const c=e.querySelector?.('.atlas-aggregate');if(c)clusters.push({at:xy(q),text:c.innerText,aria:c.getAttribute('aria-label')});
   else if(l instanceof L.CircleMarker)rows.push({id:l.feature?.id||null,name:l.feature?.properties?.name||null,
    at:xy(q),stroke:e.getAttribute('stroke'),className:e.getAttribute('class'),dash:e.getAttribute('stroke-dasharray')});
  }}
 });return {year:atlasStoryBridge.currentYear(),zoom:m.getZoom(),mode:atlasStoryBridge.activeEventWindow()?.mode,
 toggles:[...document.querySelectorAll('input[type=checkbox]')].filter(e=>e.id).map(e=>[e.id,e.checked]),clusters,rows};}"""
def main():
    reports=[]
    with sync_playwright() as p:
        browser=p.chromium.launch(headless=True)
        page=browser.new_page(viewport={'width':1780,'height':1020})
        page.goto(URL+'?year=1610',wait_until='domcontentloaded',timeout=120000)
        def ready(y):
            page.wait_for_function("(y)=>document.getElementById('workspace')?.dataset.atlasReady==='true'&&window.atlasStoryBridge?.currentYear()===y&&window.__eighteenthSpatialHost?.map",arg=y,timeout=240000)
        ready(1610)
        for y in [1610,1602,1608,1609,1611,1612,1613,1616,1719,1858,1860,1867]:
            if page.evaluate('atlasStoryBridge.currentYear()')!=y:
                f=page.locator('#jumpYear');f.fill(str(y));f.press('Enter');ready(y)
            for z in [3,4,5]:
                page.evaluate("z=>{const m=window.__eighteenthSpatialHost.map;m.invalidateSize({pan:false});m.setView([10,79],z,{animate:false});}",z)
                page.wait_for_function("z=>window.__eighteenthSpatialHost.map.getZoom()===z",arg=z)
                page.wait_for_timeout(200)
                row=page.evaluate(SNAP);reports.append(row)
                if TAG=='candidate' and y==1610 and z==3:
                    assert any(x['text'].replace('\\n','').replace(' ','')=='2+1新' for x in row['clusters']),row
                    relation='17c-eic-surat-bantam-textiles-commercial-market-1610'
                    assert not any(x['id']==relation and 'geometry' in x for x in row['rows']),row
                    endpoints=[x for x in row['rows'] if x['id']==relation and 'at' in x]
                    assert sorted(x['at'] for x in endpoints)==[[-6.03,106.16],[21.17,72.83]],row
                    hits=[x for x in row['rows'] if x['id']=='R15-1608-HECTOR-QALANSIYAH-SURAT' and 'geometry' in x]
                    assert hits and all(x['geometry']==[[12.9,53.25],[15,58],[18,65],[19.8,70.5],[20.65,71.8]] for x in hits),hits
                    print('EDITOR109_CANDIDATE_1610_PASS',flush=True)
                if TAG=='candidate' and y==1610 and z==5:
                    relation='17c-eic-surat-bantam-textiles-commercial-market-1610'
                    page.evaluate("()=>window.__eighteenthSpatialHost.map.setView([-6.03,106.16],8,{animate:false})")
                    point=page.wait_for_function("""id=>{
                     const m=window.__eighteenthSpatialHost.map;let target=null;
                     m.eachLayer(l=>{if(l.feature?.id===id&&l.getLatLng?.().lat<0&&l.getElement?.()?.isConnected)target=l.getElement()});
                     if(!target)return false;const r=target.getBoundingClientRect();
                     for(let i=0;i<36;i++){const a=i*Math.PI/18,x=Math.round(r.x+r.width/2+Math.cos(a)*(r.width/2-1)),y=Math.round(r.y+r.height/2+Math.sin(a)*(r.height/2-1));if(document.elementFromPoint(x,y)===target)return {x,y};}
                     return false;
                    }""",arg=relation,timeout=30000).json_value()
                    page.mouse.click(point['x'],point['y'])
                    page.locator('#dossierBody h2').wait_for(state='visible')
                    assert '古吉拉特棉布' in page.locator('#dossierBody').inner_text()
                    assert page.locator('#dossierBody a[href="https://searcharchives.bl.uk/catalog/032-000173250"]').count()>0
                    page.locator('#resetDossier').click()
                    print('EDITOR109_RELATION_REAL_MOUSE_PASS',flush=True)
                if y==1610 or any(x.get('text','').replace('\\n','').replace(' ','')=='2+1新' for x in row['clusters']):
                    page.screenshot(path=str(OUT/f'{TAG}-{y}-z{z}.png'))
                print('EDITOR109_VIEW',TAG,y,z,json.dumps({'clusters':row['clusters'],'lines':[{'id':x['id'],'name':x.get('name'),'stroke':x.get('stroke'),'geometry':x.get('geometry')} for x in row['rows'] if 'geometry' in x]},ensure_ascii=False),flush=True)
        browser.close()
    (OUT/f'{TAG}-views.json').write_text(json.dumps(reports,ensure_ascii=False,indent=2),encoding='utf-8')
if __name__=='__main__':main()
