/* User-approved island-only presentation. Source geometry is never modified. */
(function(root,factory){
 const api=factory();if(typeof module==='object'&&module.exports)module.exports=api;
 root.AtlasIslandLocators=api;
})(typeof window!=='undefined'?window:globalThis,function(){
 'use strict';
 // Explicit geographic identities drawn from existing territorial data; do not match city/fort names.
 const islands=new Set(('CAPE_BRETON MENORCA_ISLAND ST_HELENA_ISLAND BERMUDA_ISLANDS_18C MONTSERRAT_ISLAND_18C ANTICOSTI_ISLAND MAGDALEN_ISLANDS ST_LUCIA_MAIN_ISLAND DOMINICA_ISLAND_MAIN GRENADA_ISLAND_MAIN GUADELOUPE_MAIN_ISLANDS TRINIDAD_MAIN_ISLAND TRINIDAD_GASPAR_GRANDE JAMAICA_MAIN_ISLAND BARBADOS_MAIN_ISLAND SERINGAPATAM_ISLAND PENANG_MAIN_ISLAND_HISTORY NORFOLK_FIRST_COLONIAL_ISLAND BOMBAY_HISTORIC_MAIN_ISLAND BOMBAY_SALSETTE_MAIN_ISLAND PEI_ST_JOHN_ISLAND MARTINIQUE_MAIN_ISLAND_18C TOBAGO_MAIN_ISLAND ST_LUCIA_PIGEON_ISLAND ST_KITTS_MAIN_ISLAND_18C NEVIS_MAIN_ISLAND_18C ANTIGUA_MAIN_ISLAND_18C ST_VINCENT_MAIN_ISLAND_18C GRENADINES_LAND_ISLANDS_18C BALICEAUX_GARIFUNA_DETENTION_ISLAND CAYMAN_ISLANDS_18C MARIE_GALANTE_MAIN_ISLAND isle-of-man-lordship-outline jersey-crown-island-outline guernsey-crown-island-outline orkney-scottish-isles-outline shetland-scottish-isles-outline EDITOR43_5AI_ST_HELENA_ISLAND EDITOR43_5AI_PROVIDENCIA_ISLAND EDITOR43_5AI_ST_KITTS_ISLAND EDITOR43_5AI_NEVIS_ISLAND EDITOR39_5AE_BALICEAUX_GARIFUNA_ISLAND EDITOR39_5AE_ST_VINCENT_ISLAND_CONTEXT EDITOR39_5AE_CORSICA_ISLAND_1794 EDITOR39_5AE_FALKLANDS_ISLANDS_1774 ceylon-crown-island jamaica-main-island mauritius-british-main-island rodrigues-island fiji-cession-principal-islands rotuma-main-island cyprus-1878-convention-administration malta-maltese-islands trinidad-tobago-union saint-lucia-main-island seychelles-principal-inner-islands hong-kong-main-island stonecutters-island lantau-new-territories lamma-new-territories singapore-main-island zanzibar-unguja-island zanzibar-pemba-island perim-island new-zealand-crown-proclamation tasmania-1856-main-island st-helena-main-island ascension-main-island tristan-da-cunha-main-island falklands-malvinas-main-islands prince-edward-island-polity norfolk-island chagos-islands south-georgia-sandwich cocos-keeling christmas-island cook-islands niue-island tokelau-islands western-samoa nauru-island tonga-protected british-virgin-islands anguilla-island gilbert-islands ellice-islands banaba-island new-hebrides pitcairn-main pitcairn-outlying pitcairn-group bahrain-main penang-main-island pangkor-islands labuan-island socotra-main-island kuria-muria-islands newfoundland-island-20c menorca-main-island borneo-labuan-island trinidad-main-island tobago-main-island cape-breton-separate-colony vancouver-island-separate-colony newfoundland-island-polity arakan-ramree-island-cession arakan-cheduba-island-cession chatham-islands-rekohu kermadec-islands haida-gwaii-colonial-jurisdiction heligoland-main-island anticosti-island magdalen-islands seringapatam-island great-britain-before-union ireland-before-union cshapes-20c-21 cshapes-20c-31 cshapes-20c-53 cshapes-20c-940 marie-galante-main-island bombay-salsette-historical-main-island EDITOR37_5AB_GUADELOUPE_SUGAR_SHORE EDITOR37_5AB_TOBAGO_1762_SHORE EDITOR37_5AB_1763_FRENCH_RESTORED_ISLANDS').split(' '));
 const archivedProviders=new Map();
 function registerLocations(provider,year,entries){archivedProviders.set(provider,{year,entries})}
 function locationsForYear(year){return [...archivedProviders.values()].filter(x=>x.year===year).flatMap(x=>x.entries)}
 const explicitIslandPoints=new Set(['bombay-elephanta-gharapuri','bombay-nhave-hog-island']);
 function key(f){return String(f?.properties?.stable_id||f?.id||'')}
 function isIsland(f){
  const p=f?.properties||{},id=key(f);
  return !!(f&&['Polygon','MultiPolygon'].includes(f.geometry?.type)&&
   (islands.has(id)||/-(?:19|20)c-islands$/.test(id)||p.display_class==='island'&&
    /physical|coast/i.test(String(p.mapping_method||p.geometry_role||''))||
    /historical_island_jurisdiction_on_generalized_physical_coast|natural_earth_50m_physical_land_selected_islands/i.test(p.mapping_method||'')&&id!=='uk-great-britain-ireland-union'||
    p.kind==='island_trade_wartime'||p.kind==='island_war_context'));
 }
 function isIslandPoint(f){return f?.geometry?.type==='Point'&&explicitIslandPoints.has(key(f))}
 function components(f){return f.geometry.type==='Polygon'?[f.geometry.coordinates]:f.geometry.coordinates}
 function projectedComponent(ring,project,worldWidth){
  if(!ring?.length)return null;
  const points=ring.map(c=>project(c));
  if(points.some(p=>!Number.isFinite(p.x)||!Number.isFinite(p.y)))return null;
  const origin=points[0].x;
  const unwrapped=points.map(p=>({x:worldWidth?origin+((p.x-origin+worldWidth*1.5)%worldWidth)-worldWidth/2:p.x,y:p.y}));
  let minX=Infinity,maxX=-Infinity,minY=Infinity,maxY=-Infinity,area=0;
  for(let i=0;i<unwrapped.length;i++){
   const p=unwrapped[i],q=unwrapped[(i+1)%unwrapped.length];
   minX=Math.min(minX,p.x);maxX=Math.max(maxX,p.x);minY=Math.min(minY,p.y);maxY=Math.max(maxY,p.y);
   area+=(p.x-origin)*(q.y-unwrapped[0].y)-(q.x-origin)*(p.y-unwrapped[0].y);
  }
  const cx=(minX+maxX)/2,cy=(minY+maxY)/2;
  let best=0,dist=Infinity;
  for(let i=0;i<unwrapped.length;i++){const p=unwrapped[i],d=(p.x-cx)**2+(p.y-cy)**2;if(d<dist){best=i;dist=d}}
  return {width:maxX-minX,height:maxY-minY,area:Math.abs(area)/2,coordinate:ring[best]};
 }
 function needsLocator(m,previous=false){
  // Narrow islands may remain difficult to click even when long.
  return !!m&&(Math.max(m.width,m.height)<(previous?22:18)||
   Math.min(m.width,m.height)<(previous?10:8)&&m.area<(previous?144:100));
 }
 function cluster(candidates,distance=40){
  const groups=[];
  for(const c of candidates){
   const g=groups.find(g=>Math.hypot(g[0].x-c.x,g[0].y-c.y)<distance);
   if(g)g.push(c);else groups.push([c]);
  }
  return groups;
 }
 function install({map,L,enabled,openList,escape}){
  const pane='atlasIslandLocatorPane';map.createPane(pane);map.getPane(pane).style.zIndex='475';
  const group=L.layerGroup().addTo(map);let frame=0,refreshing=false,previous=new Set(),timers=new Set();
  function refresh(){
   frame=0;refreshing=true;
   try{
    for(const t of timers)clearTimeout(t);timers.clear();group.clearLayers();
    if(!enabled()){previous.clear();return}
    const next=new Set(),candidates=[],seen=new Set(),zoom=map.getZoom();
    const worldWidth=map.getPixelWorldBounds(zoom)?.getSize().x;
    map.eachLayer(layer=>{
     const f=layer.options?.atlasIslandFeature||layer.feature;
     if(!layer.options||(!isIsland(f)&&!isIslandPoint(f))||(!isIslandPoint(f)&&layer.options.interactive===false&&!layer.options.atlasIslandOpen))return;
     const id=key(f);if(!id||seen.has(id))return;seen.add(id);
     // One aid per local island component; nearby components are grouped in screen space.
     (isIslandPoint(f)?[[[f.geometry.coordinates]]]:components(f)).forEach((poly,i)=>{
      const k=id+'|'+i,m=projectedComponent(poly[0],c=>map.project([c[1],c[0]],zoom),worldWidth);
      if(!needsLocator(m,previous.has(k)))return;
      next.add(k);const [lon,lat]=m.coordinate,location=L.latLng(lat,lon);
      // Use the original mapped coastline vertex, never a fabricated island coordinate.
      const p=map.latLngToContainerPoint(location),size=map.getSize();
      if(p.x< -25||p.x>size.x+25||p.y< -25||p.y>size.y+25)return;
      const props=f.properties||{};
      candidates.push({id,location,x:p.x,y:p.y,title:props.name||props.title||id,
       color:layer.options.color||'#b6a3e9',open:()=>layer.options.atlasIslandOpen?layer.options.atlasIslandOpen():layer.fire('click',{latlng:location},true)});
     });
    });
    previous=next;
    for(const members of cluster(candidates)){
     const a=members[0],unique=[...new Map(members.map(x=>[x.id,x])).values()];
     const label=unique.length===1?a.title:unique.length+'处岛屿';
     const dot='<span style="display:block;width:9px;height:9px;border:1px solid #f0e7fa;border-radius:50%;background:'+escape(a.color)+';box-sizing:border-box;position:absolute;left:15.5px;top:15.5px;pointer-events:none"></span>';
     const marker=L.marker(a.location,{pane,icon:L.divIcon({className:'atlas-island-locator',html:dot,iconSize:[40,40],iconAnchor:[20,20]}),alt:label,keyboard:true,bubblingMouseEvents:false});
     marker.on('add',()=>{const el=marker.getElement();if(el){el.dataset.islandIds=unique.map(x=>x.id).join(' ');el.setAttribute('aria-label',label);el.removeAttribute('title');el.style.borderRadius='50%';el.style.pointerEvents='auto';el.style.background='transparent';}});
     marker.bindTooltip(escape(label),{pane:'eventTooltipPane',direction:'top',className:'atlas-hover'});
     let pending=null;
     marker.on('click',e=>{
      if(e.originalEvent)L.DomEvent.stopPropagation(e.originalEvent);
      if(pending!==null)return;
      pending=setTimeout(()=>{timers.delete(pending);pending=null;if(unique.length===1)a.open();else openList(unique)},240);timers.add(pending);
     });
     marker.on('dblclick',e=>{
      if(e.originalEvent)L.DomEvent.stop(e.originalEvent);
      if(pending!==null){clearTimeout(pending);timers.delete(pending);pending=null}
      map.setView(a.location,Math.min(map.getMaxZoom(),Math.max(zoom+2,6)));
     });
     marker.addTo(group);
    }
   }finally{refreshing=false}
  }
  function schedule(e){
   if(refreshing||e?.layer===group||frame)return;
   // Opening a hover tooltip is a Leaflet layeradd event too. Never recreate the
   // marker under the pointer or cancel its pending single click for that event.
   if(e?.layer){const f=e.layer.options?.atlasIslandFeature||e.layer.feature;if(!isIsland(f)&&!isIslandPoint(f))return}
   frame=requestAnimationFrame(refresh);
  }
  map.on('layeradd layerremove zoomend moveend resize',schedule);
  schedule();
  return {schedule};
 }
 return {isIsland,isIslandPoint,projectedComponent,needsLocator,cluster,install,registerLocations,locationsForYear};
});
