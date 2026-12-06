/* Screen-space readability, independent of year, region and historical data.
 * Leaflet paths remain the authoritative geometry and click targets.
 * A locator exists only for a currently rendered, clickable, sub-pixel-scale area.
 */
(function(root,factory){
 const api=factory();
 if(typeof module==='object'&&module.exports)module.exports=api;
 root.AtlasAreaReadability=api;
 if(root.document&&root.__historicOverlapHost&&root.L)api.install(root.__historicOverlapHost.map,root);
})(typeof window!=='undefined'?window:globalThis,function(){
 'use strict';
 const tiny=b=>b.w<=10&&b.h<=10&&b.w*b.h<=80;
 const near=(a,b,pad=4)=>a.x<=b.x+b.w+pad&&b.x<=a.x+a.w+pad&&a.y<=b.y+b.h+pad&&b.y<=a.y+a.h+pad;
 const visible=(b,size,pad=0)=>b.x+b.w>=pad&&b.y+b.h>=pad&&b.x<=size.x-pad&&b.y<=size.y-pad;
 // Bounded-radius groups; never create a chain spanning several towns.
 function groupLocators(items,radius=25){
  const buckets=[];
  for(const item of items){
   let group=buckets.find(g=>Math.hypot(g.x-item.x,g.y-item.y)<=radius);
   if(!group){group={x:item.x,y:item.y,anchor:item,items:[]};buckets.push(group);}
   group.items.push(item);
  }
  return buckets;
 }
 // Choose the closest free screen position. The original coordinate stays
 // attached to the marker; a short leader links a displaced face to it.
 function locatorPlacement(group,blockers,size,allowed=()=>true){
  const candidates=[[0,0]];
  for(const r of [32,48,64])for(const angle of [0,Math.PI/2,Math.PI,3*Math.PI/2,Math.PI/4,3*Math.PI/4,5*Math.PI/4,7*Math.PI/4])
   candidates.push([Math.round(r*Math.cos(angle)),Math.round(r*Math.sin(angle))]);
  let best=null;
  for(const [dx,dy] of candidates){
   const x=group.x+dx,y=group.y+dy,box={x:x-17,y:y-17,w:34,h:34};
   if(box.x<0||box.y<0||box.x+box.w>size.x||box.y+box.h>size.y||!allowed(box))continue;
   const count=blockers.filter(b=>near(box,b,2)).length;
   const result={dx,dy,box,free:count===0,count};
   if(!count)return result;
   if(!best||count<best.count)best=result;
  }
  return best;
 }
 // Spatial bins avoid quadratic comparisons across the world. Only small
 // screen rectangles participate; large enclosing regions are not clutter.
 function crowdedKeys(items,pad=4){
  const cell=72,bins=new Map(),result=new Set();
  const eligible=items.filter(b=>b.w<=64&&b.h<=64);
  const keys=b=>{
   const out=[];
   for(let x=Math.floor((b.x-pad)/cell);x<=Math.floor((b.x+b.w+pad)/cell);x++)
    for(let y=Math.floor((b.y-pad)/cell);y<=Math.floor((b.y+b.h+pad)/cell);y++)out.push(x+':'+y);
   return out;
  };
  for(const b of eligible)for(const k of keys(b)){if(!bins.has(k))bins.set(k,[]);bins.get(k).push(b);}
  for(const b of eligible){
   const ids=new Set([b.key]);
   for(const k of keys(b))for(const other of bins.get(k)||[])if(near(b,other,pad))ids.add(other.key);
   if(ids.size>=3)result.add(b.key);
  }
  return result;
 }
 function install(map,win){
  const L=win.L,doc=win.document,pane='atlasSmallAreaLocatorPane',fallbackPane='atlasSmallAreaLocatorBehindSitesPane';
  const container=map.getContainer(),palette=new Set(Object.values(win.AtlasMapColors.families).map(c=>c.toLowerCase()));
  map.createPane(pane);map.getPane(pane).style.zIndex='490';
  map.createPane(fallbackPane);map.getPane(fallbackPane).style.zIndex='405';
  const markers=new Map(),painted=new Map(),geometryCache=new WeakMap();
  let pending=false,audit={locators:[],crowded:0,readable:0,areaLayers:0};
  const gate=()=>doc.getElementById('mapLayerTerritory')?.checked&&doc.getElementById('toggleTerritorialFootprints')?.checked;
  function pathType(layer){
   if(!layer||typeof layer.getElement!=='function')return '';
   if(layer instanceof L.Polygon)return 'area';
   if(layer instanceof L.CircleMarker)return 'point';
   if(layer instanceof L.Polyline)return 'line';
   return '';
  }
  function eligible(layer,type){
   const o=layer.options||{},node=layer.getElement?.();
   if(!type||!node||node.tagName.toLowerCase()!=='path'||!palette.has(String(o.color||'').toLowerCase()))return false;
   const klass=String(o.className||'');
   if(o.pane===pane||o.pane==='sovereigntyPane'||/glow|halo|(?:^|[- ])hit(?:$|[- ])|voyage|focus/i.test(klass))return false;
   // Intentional low-opacity reference and hit paths keep their own paint.
   return type==='line'?(klass.includes('atlas-19c-frontier')||o.interactive!==false&&o.pane!=='voyagePane'&&o.pane!=='enslavementBandPane'):
    o.interactive!==false&&layer.listens('click',true);
  }
  function tooltipLabel(layer){
   const p=layer.feature?.properties||{};
   if(p.name||p.title||p.public_name||p.public_title)return String(p.name||p.title||p.public_name||p.public_title);
   const sources=[layer,...Object.values(layer._eventParents||{})];
   for(const s of sources){
    const value=s.getTooltip?.()?.getContent?.();
    if(typeof value!=='string')continue;
    const parsed=new win.DOMParser().parseFromString(value,'text/html');
    const label=(parsed.querySelector('strong')?.textContent||parsed.body.textContent||'').trim();
    if(label)return label.slice(0,160);
   }
   return '';
  }
  // Preserve each exterior component, including detached islands. The
  // representative is an existing vertex, not an invented centroid or area.
  function components(layer){
   if(geometryCache.has(layer))return geometryCache.get(layer);
   const raw=layer.getLatLngs(),rings=[];
   if(raw[0]?.lat!==undefined)rings.push(raw);
   else if(raw[0]?.[0]?.lat!==undefined)rings.push(raw[0]);
   else for(const poly of raw)if(poly[0]?.[0]?.lat!==undefined)rings.push(poly[0]);
   const result=rings.flatMap((ring,index)=>{
    if(!ring.length)return [];
    let west=Infinity,east=-Infinity,south=Infinity,north=-Infinity;
    for(const p of ring){west=Math.min(west,p.lng);east=Math.max(east,p.lng);south=Math.min(south,p.lat);north=Math.max(north,p.lat);}
    if(east-west>180||![west,east,south,north].every(Number.isFinite))return [];
    const middle=L.latLng((south+north)/2,(west+east)/2);
    let anchor=ring[0],best=Infinity;
    for(const p of ring){const d=(p.lat-middle.lat)**2+(p.lng-middle.lng)**2;if(d<best){best=d;anchor=p;}}
    return [{index,west,east,south,north,anchor}];
   });
   geometryCache.set(layer,result);return result;
  }
  function projected(c){
   const a=map.latLngToContainerPoint([c.north,c.west]),b=map.latLngToContainerPoint([c.south,c.east]);
   return {x:Math.min(a.x,b.x),y:Math.min(a.y,b.y),w:Math.abs(a.x-b.x),h:Math.abs(a.y-b.y)};
  }
  function clearPaint(node){
   node.classList.remove('atlas-readable-boundary','atlas-readable-crowded');
   for(const name of ['--atlas-readable-width','--atlas-readable-alpha','--atlas-readable-fill'])node.style.removeProperty(name);
  }
  function paint(layer,node,type,crowded,zoom){
   const o=layer.options;
   if(type!=='point'&&o.stroke!==false&&Number(o.opacity??1)>=.65&&Number(o.weight??3)>=1){
    node.classList.add('atlas-readable-boundary');
    node.style.setProperty('--atlas-readable-width',String(zoom<=6?Math.max(Number(o.weight??3),crowded?2:2.4):Number(o.weight??3)));
    node.style.setProperty('--atlas-readable-alpha',String(Math.max(Number(o.opacity??1),zoom<=6?.90:.94)));
   }
   if(crowded&&zoom<=6&&o.fill!==false&&Number(o.fillOpacity)>0&&!node.classList.contains('atlas-indirect-modern')){
    node.classList.add('atlas-readable-crowded');
    node.style.setProperty('--atlas-readable-fill',String(Math.min(Number(o.fillOpacity),type==='point'?.45:.035)));
   }
  }
  function focusHeading(){
   const heading=doc.querySelector('#dossierBody h2');
   if(heading){heading.tabIndex=-1;heading.focus({preventScroll:true});}
  }
  function openRecord(item,keyboard){
   if(!gate()||!map.hasLayer(item.layer))return;
   map.closePopup();
   const ll=item.c.anchor,p=map.latLngToContainerPoint(ll);
   // A real Leaflet source-layer activation, with its original dossier
   // handler. The component coordinate is from that same source path.
   const host=win.__historicOverlapHost,feature=item.layer.feature;
   const owned=feature?.id&&host?.visibleAreaFeatures?.().some(r=>r.layer===item.layer);
   if(!owned||!win.historicOverlapDossier?.openAt?.(ll,'small-area-locator',feature.id))
    item.layer.fire('click',{latlng:ll,layerPoint:map.containerPointToLayerPoint(p),containerPoint:p},true);
   if(keyboard)focusHeading();
  }
  function uniqueRecords(group){
   const seen=new Set();return group.items.filter(x=>{if(seen.has(x.key))return false;seen.add(x.key);return true;});
  }
  function activate(group,keyboard){
   const records=uniqueRecords(group).filter(x=>map.hasLayer(x.layer));
   if(!records.length||!gate())return;
   if(records.length===1){openRecord(records[0],keyboard);return;}
   const el=doc.createElement('div');el.className='atlas-locator-menu';
   const title=doc.createElement('strong');title.textContent='此处的历史地点';el.append(title);
   for(const rec of records){
    const button=doc.createElement('button');button.type='button';button.textContent=rec.label;
    button.style.setProperty('--atlas-locator-color',rec.color);
    button.addEventListener('click',ev=>{ev.stopPropagation();openRecord(rec,ev.detail===0);});
    el.append(button);
   }
   // A map-anchored popup can extend above a short map, leaving its first
   // records unreachable even with touch scrolling. Reuse the normal compact
   // dossier viewport, with its established scrolling and close controls.
   const compact=win.matchMedia('(max-width:680px), (max-width:980px) and (max-height:480px) and (pointer:coarse)').matches;
   const body=doc.getElementById('dossierBody'),host=win.__historicOverlapHost;
   if(compact&&body&&host?.openPanel){
    map.closePopup();
    const heading=doc.createElement('h2');heading.textContent=title.textContent;title.remove();
    const kicker=doc.createElement('div');kicker.className='dossier-kicker';kicker.textContent='附近 '+records.length+' 条历史地点记录';
    el.classList.add('atlas-locator-menu-dossier');
    body.replaceChildren(kicker,heading,el);
    host.openPanel('dossier');body.scrollTop=0;
    if(keyboard)win.requestAnimationFrame(()=>el.querySelector('button')?.focus());
    return;
   }
   L.popup({autoPan:false,maxWidth:300,maxHeight:250,className:'atlas-locator-popup'}).setLatLng(group.anchor.c.anchor).setContent(el).openOn(map);
   if(keyboard)el.querySelector('button')?.focus();
  }
  function addMarker(group,key,placement){
   const records=uniqueRecords(group),n=records.length;
   const label=n===1?records[0].label:'附近 '+n+' 条历史地点记录';
   const colors=[...new Set(records.map(x=>x.color))];
   const wrapper=doc.createElement('span');wrapper.className='atlas-locator-wrap';
   const {dx,dy}=placement;
   if(dx||dy){
    const leader=doc.createElement('span');leader.className='atlas-locator-leader';
    leader.style.width=Math.hypot(dx,dy)+'px';
    leader.style.transform='rotate('+Math.atan2(-dy,-dx)+'rad)';
    const anchor=doc.createElement('span');anchor.className='atlas-locator-anchor';
    anchor.style.left=(13-dx)+'px';anchor.style.top=(13-dy)+'px';
    wrapper.append(leader,anchor);
   }
   const icon=doc.createElement('span');icon.className='atlas-locator-face';wrapper.append(icon);
   icon.style.setProperty('--atlas-locator-color',colors.length===1?colors[0]:'#A4A8AE');
   const dot=doc.createElement('i');icon.append(dot);
   if(n>1){const count=doc.createElement('b');count.textContent=String(n);icon.append(count);}
   const marker=L.marker(group.anchor.c.anchor,{pane:placement.free?pane:fallbackPane,keyboard:true,alt:label,bubblingMouseEvents:false,
    icon:L.divIcon({className:'atlas-small-area-locator',html:wrapper,iconSize:[26,26],iconAnchor:[13-dx,13-dy],tooltipAnchor:[dx,dy]})});
   const tip=doc.createElement('strong');tip.textContent=label;
   marker.bindTooltip(tip,{pane:'eventTooltipPane',className:'atlas-hover',direction:'auto',offset:[12,0]});
   marker.on('click',e=>activate(group,e.originalEvent?.detail===0||e.originalEvent?.type==='keypress'));
   marker.addTo(map);
   const node=marker.getElement();
   node.dataset.atlasLocatorKey=key;node.setAttribute('aria-label',label+' · 查看历史地点');
   node.setAttribute('role','button');
   node.addEventListener('keydown',e=>{
    if(e.key!==' '&&e.key!=='Enter')return;
    e.preventDefault();e.stopPropagation();activate(group,true);
   });
   markers.set(key,{marker,group,placement});
  }
  function refresh(){
   pending=false;
   const zoom=map.getZoom(),size=map.getSize(),nextPaint=new Map(),boxes=[],small=[],paths=[],blockers=[];
   const mapRect=container.getBoundingClientRect();
   if(gate())map.eachLayer(layer=>{
    // Event glyphs and independently clickable site targets keep priority.
    // Read the actual screen footprint, not the geographic bounding box.
    if((layer instanceof L.Marker||layer instanceof L.CircleMarker)&&![pane,fallbackPane].includes(layer.options?.pane)){
     const el=layer.getElement?.(),rect=el?.getBoundingClientRect();
     if(el?.isConnected&&rect?.width>0&&rect?.height>0){
      const box={x:rect.left-mapRect.left,y:rect.top-mapRect.top,w:rect.width,h:rect.height};
      if(visible(box,size))blockers.push(box);
     }
    }
    const type=pathType(layer);
    // Local-scale historical geometry is itself an established pointer target.
    // Reserve its actual small SVG footprint even when a path has its own
    // overlap dispatcher or is not eligible for readability styling.
    if(zoom>=7&&(type==='area'||type==='line')){
     const el=layer.getElement?.(),rect=el?.getBoundingClientRect();
     if(el?.isConnected&&rect&&rect.width<=96&&rect.height<=96){
      const box={x:rect.left-mapRect.left-4,y:rect.top-mapRect.top-4,w:Math.max(rect.width,1)+8,h:Math.max(rect.height,1)+8};
      if(visible(box,size))blockers.push(box);
     }
    }
    if(!eligible(layer,type))return;
    const node=layer.getElement(),key=String(L.stamp(layer));
    const color=String(layer.options.color),bounds=type==='area'?components(layer):[];
    if(type==='area'){
     let label;
     for(const c of bounds){
      const b=projected(c);if(!visible(b,size))continue;
      boxes.push({...b,key});
      const p=map.latLngToContainerPoint(c.anchor);
      if(tiny(b)&&visible({x:p.x,y:p.y,w:0,h:0},size,13)){
       if(label===undefined)label=tooltipLabel(layer);
       if(label)small.push({key,layer,c,label,color,x:p.x,y:p.y});
      }
     }
     if(bounds.length&&!bounds.some(c=>visible(projected(c),size)))return;
    }else if(type==='point'){
     const p=map.latLngToContainerPoint(layer.getLatLng()),r=layer.getRadius();
     if(!visible({x:p.x-r,y:p.y-r,w:2*r,h:2*r},size))return;
     boxes.push({x:p.x-r,y:p.y-r,w:2*r,h:2*r,key});
    }else{
     const b=layer.getBounds?.();if(!b?.isValid())return;
     if(!visible(projected({north:b.getNorth(),south:b.getSouth(),west:b.getWest(),east:b.getEast()}),size))return;
    }
    paths.push({layer,node,key,type});
   });
   const crowded=zoom<=6?crowdedKeys(boxes):new Set();
   for(const {layer,node,key,type} of paths){
    clearPaint(node);paint(layer,node,type,crowded.has(key),zoom);
    nextPaint.set(node,true);
   }
   for(const node of painted.keys())if(!nextPaint.has(node))clearPaint(node);
   painted.clear();for(const node of nextPaint.keys())painted.set(node,true);
   const groups=groupLocators(small),wanted=new Map();
   const usable=box=>[[box.x+17,box.y+17],[box.x+3,box.y+3],[box.x+31,box.y+31]].every(([x,y])=>{
    const node=doc.elementFromPoint(mapRect.left+x,mapRect.top+y);
    return node&&container.contains(node);
   });
   for(const group of groups){
    const placement=locatorPlacement(group,blockers,size,usable);
    // Under an opaque timeline/sidebar, nothing should enter the tab order.
    // All original source paths remain available when that location is panned into view.
    if(!placement||zoom>=7&&!placement.free)continue;
    const key=group.items.map(x=>x.key+':'+x.c.index).sort().join('|')+'@'+placement.dx+','+placement.dy+','+Number(placement.free);
    blockers.push(placement.box);wanted.set(key,{group,placement});
   }
   for(const [key,entry] of markers)if(!wanted.has(key)){map.removeLayer(entry.marker);markers.delete(key);}
   for(const [key,v] of wanted)if(!markers.has(key))addMarker(v.group,key,v.placement);
   audit={zoom,areaLayers:paths.filter(x=>x.type==='area').length,readable:paths.filter(x=>x.node.classList.contains('atlas-readable-boundary')).length,
    crowded:paths.filter(x=>x.node.classList.contains('atlas-readable-crowded')).length,
    locators:[...markers].map(([key,v])=>({key,count:uniqueRecords(v.group).length,labels:uniqueRecords(v.group).map(x=>x.label),lat:v.group.anchor.c.anchor.lat,lng:v.group.anchor.c.anchor.lng,offset:[v.placement.dx,v.placement.dy],clearOfSymbols:v.placement.free}))};
  }
  function schedule(){if(!pending){pending=true;win.requestAnimationFrame(refresh);}}
  map.on('layeradd layerremove',e=>{if(pathType(e.layer)||e.layer instanceof L.Marker&&![pane,fallbackPane].includes(e.layer.options?.pane))schedule();});
  map.on('zoomend moveend resize',schedule);
  doc.getElementById('mapLayerTerritory').addEventListener('change',schedule);
  doc.getElementById('mapLayerEvents').addEventListener('change',schedule);
  doc.getElementById('toggleTerritorialFootprints').addEventListener('change',schedule);
  win.atlasAreaReadabilityAudit=()=>JSON.parse(JSON.stringify(audit));
  schedule();
 }
 return Object.freeze({tiny,near,visible,groupLocators,locatorPlacement,crowdedKeys,install});
});
