/* Imperial Expansion Atlas · scalable century/decade/year timeline
   Facts, geography and provenance live in data/atlas-1497-1500.json.
   All speculative routes are marked illustrative. */
(function(){
'use strict';
const mapColors=window.AtlasMapColors, mapTint=mapColors.resolve;
const $ = id=>document.getElementById(id);
const escapeHTML=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
// Street-scale evidence needs room between nearby points and route endpoints.
const streetZoom = 17, regionalZoom = 11;
const map = L.map('map',{zoomControl:false,worldCopyJump:false,preferCanvas:true,minZoom:2,maxZoom:regionalZoom,scrollWheelZoom:true}).setView([51,-31],3);
// Zoom by wheel, touch or double-click; the map surface stays free of floating controls.
// Read-only viewport status for visual regression; no external command can mutate historical geometry.
window.atlasReadViewport=()=>({zoom:map.getZoom(),center:{lat:map.getCenter().lat,lng:map.getCenter().lng}});
// The familiar modern OSM street map is the DEFAULT geographic reference:
// present-day names and roads let readers locate Tudor events in today's world.
// Those labels are contemporary orientation aids, not Tudor political geography.
// Readers may optionally switch to NASA's unlabeled modern physical relief.
const modernTiles=L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png',{
 maxZoom:19,maxNativeZoom:19,
 attribution:'&copy; <a href="https://www.openstreetmap.org/copyright" target="_blank" rel="noopener">OpenStreetMap contributors</a>'
}).addTo(map);
const physicalTiles=L.tileLayer(
 'https://gibs.earthdata.nasa.gov/wmts/epsg3857/best/BlueMarble_ShadedRelief_Bathymetry/default/GoogleMapsCompatible_Level8/{z}/{y}/{x}.jpg',{
 maxZoom:streetZoom,maxNativeZoom:8,noWrap:true,
 bounds:[[-85.05112878,-180],[85.05112878,180]],
 attribution:'Physical imagery: <a href="https://www.earthdata.nasa.gov/data/tools/gibs" target="_blank" rel="noopener">NASA GIBS</a>'
});
// Local Natural Earth land-only fallback is used ONLY for NASA tile failures.
// Its rendering lives below the tiles and cannot intercept historical clicks.
map.createPane('physicalFallbackPane');
map.getPane('physicalFallbackPane').style.zIndex='190';
map.getPane('physicalFallbackPane').style.pointerEvents='none';
let selectedBasemap='modern',physicalTileErrors=0;
let physicalFallbackLayer=null,physicalFallbackLoading=null;
async function activatePhysicalFallback(){
 if(selectedBasemap!=='physical')return;
 if(physicalFallbackLayer){physicalFallbackLayer.addTo(map);return;}
 if(physicalFallbackLoading)return;
 physicalFallbackLoading=(async()=>{
  try{
   const response=await fetch('data/natural-earth-land-110m.topojson');
   if(!response.ok||typeof topojson==='undefined')throw new Error('Physical geography unavailable');
   const topology=await response.json();
   if(topology.type!=='Topology'||!topology.objects?.land||topology.objects?.countries)
    throw new Error('Unverified physical geography fallback');
   const land=window.AtlasVoyageGeometry.landGeometryForWorldSeam(topojson.feature(topology,topology.objects.land));
   return L.geoJSON(land,{pane:'physicalFallbackPane',renderer:L.canvas({pane:'physicalFallbackPane'}),
    interactive:false,style:()=>({color:'#78988d',weight:.6,opacity:.7,
      fillColor:'#405950',fillOpacity:1})});
  }catch(error){console.warn('Physical map fallback unavailable:',error);return null;}
 })();
 const fallback=await physicalFallbackLoading;
 physicalFallbackLoading=null;
 if(fallback){
  physicalFallbackLayer=fallback;
  if(selectedBasemap==='physical')physicalFallbackLayer.addTo(map);
 }
}
physicalTiles.on('tileerror',()=>{
 if(selectedBasemap!=='physical'||++physicalTileErrors<3)return;
 map.removeLayer(physicalTiles);
 void activatePhysicalFallback();
});
function setBasemap(mode){
 const next=mode==='physical'?'physical':'modern';
 if(next===selectedBasemap)return;
 selectedBasemap=next;
 if(next==='modern'){
  map.removeLayer(physicalTiles);
  if(physicalFallbackLayer)map.removeLayer(physicalFallbackLayer);
  modernTiles.addTo(map);
 }else{
  map.removeLayer(modernTiles);
  if(physicalFallbackLayer)map.removeLayer(physicalFallbackLayer);
  physicalTileErrors=0;
  physicalTiles.addTo(map);
 }
 // Map center, zoom, selected historical year and all historic overlays stay unchanged.
}
// Tooltip descriptions use their own pane, always above Leaflet markers and historical outlines.
map.createPane('eventTooltipPane');
map.getPane('eventTooltipPane').style.zIndex='820';
map.getPane('eventTooltipPane').style.pointerEvents='none';
// High visibility historic control-area symbols; derived from documented city governance,
// not from invented town-wall polygons. Keep beneath Leaflet event markers.
map.createPane('controlAreaPane');
map.getPane('controlAreaPane').style.zIndex='465';
// Route hit targets above geographic polygons and below event glyphs.
map.createPane('enslavementBandPane');
map.getPane('enslavementBandPane').style.zIndex='478';
const enslavementBandRenderer=L.svg({pane:'enslavementBandPane'});
map.createPane('voyagePane');
map.getPane('voyagePane').style.zIndex='480';
const voyageRenderer=L.svg({pane:'voyagePane'});
map.createPane('territoryPane');
map.getPane('territoryPane').style.zIndex='455';
const territoryRenderer=L.svg({pane:'territoryPane'});
map.createPane('nineteenthBoundaryPane');
map.getPane('nineteenthBoundaryPane').style.zIndex='474';
const nineteenthBoundaryRenderer=L.svg({pane:'nineteenthBoundaryPane'});
// 17C cited region readers sit below events and above the base map, separate
// from exact control geometry; polygons are only schematic orientation aids.
map.createPane('seventeenthStudiesPane');
map.getPane('seventeenthStudiesPane').style.zIndex='452';
const seventeenthStudiesRenderer=L.svg({pane:'seventeenthStudiesPane'});
// Named points stay clickable above regional canvas layers and below event markers.
map.createPane('seventeenthEvidencePane');
map.getPane('seventeenthEvidencePane').style.zIndex='469';
const seventeenthEvidenceRenderer=L.svg({pane:'seventeenthEvidencePane'});
// Sourced but deliberately expansive cartographic claims; no historical cadastral truth asserted.
map.createPane('seventeenthColonialClaimsPane');
map.getPane('seventeenthColonialClaimsPane').style.zIndex='418';
const seventeenthColonialClaimsRenderer=L.svg({pane:'seventeenthColonialClaimsPane'});
// The base map prefers Canvas; precise year-end garrison markers need an explicit SVG layer.
const wartimeRenderer=L.svg({pane:'controlAreaPane'});
// Narrow invisible annulus ABOVE event icons restores access to occupied-zone
// information where a 30–40px event hub covers the entire small site symbol.
// Its middle remains transparent/click-through so events still work.
map.createPane('garrisonHitPane');
map.getPane('garrisonHitPane').style.zIndex='620';
const garrisonHitRenderer=L.svg({pane:'garrisonHitPane'});
// The optional schematic area layer is below true site symbols; high zoom uses points only.
map.createPane('warVicinityPane');map.getPane('warVicinityPane').style.zIndex='463';
// Munster invasion impact study polygons remain behind historic city/event markers.
map.createPane('invasionImpactPane');map.getPane('invasionImpactPane').style.zIndex='460';
const invasionImpactRenderer=L.svg({pane:'invasionImpactPane'});
map.getPane('warVicinityPane').style.pointerEvents='auto';
const warVicinityRenderer=L.svg({pane:'warVicinityPane'});
map.createPane('warReachPane');
map.getPane('warReachPane').style.zIndex='461';
map.getPane('warReachPane').style.pointerEvents='auto';
const warReachRenderer=L.svg({pane:'warReachPane'});
map.createPane('contestedZonePane');
map.getPane('contestedZonePane').style.zIndex='462';
map.getPane('contestedZonePane').style.pointerEvents='auto';
const contestedZoneRenderer=L.svg({pane:'contestedZonePane'});
// Modern statutory monument polygons (HES) are archaeological references, not Tudor lands.
map.createPane('archaeologyReferencePane');
map.getPane('archaeologyReferencePane').style.zIndex='465';
const archaeologyReferenceRenderer=L.svg({pane:'archaeologyReferencePane'});
map.createPane('sovereigntyPane');
map.getPane('sovereigntyPane').style.zIndex='410';
const sovereigntyRenderer=L.svg({pane:'sovereigntyPane'});
const groups={nineteenthAreas:L.layerGroup().addTo(map),colonialClaims:L.layerGroup().addTo(map),seventeenthStudies:L.layerGroup().addTo(map),territory:L.layerGroup().addTo(map),kingdom:L.layerGroup().addTo(map),controlAreas:L.layerGroup().addTo(map),wartimeControl:L.layerGroup().addTo(map),garrisonHit:L.layerGroup().addTo(map),warVicinity:L.layerGroup().addTo(map),warReach:L.layerGroup().addTo(map),contestedZones:L.layerGroup().addTo(map),politicalRelations:L.layerGroup().addTo(map),routes:L.layerGroup().addTo(map),candidate:L.layerGroup().addTo(map),claim:L.layerGroup().addTo(map),event:L.layerGroup().addTo(map),place:L.layerGroup().addTo(map),cluster:L.layerGroup().addTo(map),clusterExpanded:L.layerGroup().addTo(map),archaeologyReference:L.layerGroup().addTo(map),enslavementBands:L.layerGroup().addTo(map),hypotheses:L.layerGroup().addTo(map),eleventhCores:L.layerGroup().addTo(map),eleventhHits:L.layerGroup().addTo(map),eleventhAreas:L.layerGroup().addTo(map),invasionImpact:L.layerGroup().addTo(map),tenthExtraction:L.layerGroup().addTo(map),nineYearsWar:L.layerGroup().addTo(map),atlanticContact:L.layerGroup().addTo(map),chapter11ActionLinks:L.layerGroup().addTo(map),earlyRegionalImpact:L.layerGroup().addTo(map)};
const levelOf=(item)=>Math.max(1,Math.min(3,Number(item.significance?.level||1)));
const rankName={3:'重大事件',2:'区域事件',1:'补充事件'};
// Shared year gate for archive, map symbols and voyage tracks.
function occurredByYear(item,selectedYear){return Number.isFinite(Number(item?.year))&&Number(item.year)<=selectedYear;}
// Historical facts may be well sourced while modern geocoding is only approximate.
const isUncertain=item=>{
 const precision=String(item?.geo_precision||'').toLowerCase();
 return /regional|associated|representative|approximate|modern|unverified|reference|unknown|not[-_ ]?(?:historic|historical|exact|geocoded|measured|precise)/.test(precision)
  || /uncertain/i.test(String(item?.certainty||''));
};
const fallbackCodes={political:'POL',royal_charter:'POL',law:'POL',voyage:'EXP',colonial_control:'TER',war:'WAR',military:'WAR',repression:'REP',enslavement:'SLV',slavery:'SLV',forced_labour:'LAB',wealth_flow:'ECO',economy:'ECO',economic:'ECO',land_dispossession:'ECO',displacement:'DIS',famine:'FAM',resistance:'RES',abolition:'ABO',independence:'IND',infrastructure:'INF',claim:'CLM',documentary:'DOC',status:'DOC'};
// Historical datasets include legacy codes absent from the approved sprite.
// Keep valid explicit codes first; use the source category for more specific
// distinctions (MIL/repression, ECN/infrastructure), then known legacy aliases.
// Audited legacy abbreviations: keep mixed/undefined place codes TRA and COL
// neutral rather than guessing trade, violence or territorial control.
const legacyIconCodes={LAW:'POL',MIL:'WAR',ECN:'ECO',LAND:'ECO',SOC:'REP',TRADE:'ECO',POLITICAL:'POL',SLA:'SLV',DIP:'POL',FIN:'ECO',PORT:'INF',JUS:'POL',GOV:'POL',TAX:'ECO',EXL:'DIS',OPI:'ECO',EIC:'ECO',FORT:'INF'};
const legacyCategoryCodes={slave_ship_arrival:'SLV',colonial_economy_famine_human_harm:'FAM',ceylon_indigenous_resistance_and_military_repression:'REP',colonial_settlement:'TER',colonial_capitulation:'TER',colonial_administration_transfer:'TER'};
let iconCatalog=null;
const iconMeta=item=>{
 const raw=String(item.icon_code??'').trim().toUpperCase(),category=String(item.category??'').trim().toLowerCase();
 const approved=code=>Object.prototype.hasOwnProperty.call(mapColors.eventKinds,code);
 const fallback=Object.prototype.hasOwnProperty.call(fallbackCodes,category)?fallbackCodes[category]:Object.prototype.hasOwnProperty.call(legacyCategoryCodes,category)?legacyCategoryCodes[category]:null;
 const legacy=Object.prototype.hasOwnProperty.call(legacyIconCodes,raw)?legacyIconCodes[raw]:null;
 const code=approved(raw)?raw:approved(fallback)?fallback:approved(legacy)?legacy:'DOC';
 return {code,color:mapColors.eventColor(code)};
};
const svgIcon=(item,klass='atlas-glyph')=>{
 const meta=iconMeta(item);
 return '<svg class="'+klass+'" viewBox="0 0 24 24" aria-hidden="true" style="color:'+escapeHTML(meta.color)+'"><use href="assets/atlas-icons.svg#'+escapeHTML(meta.code)+'"></use></svg>';
};
const iconHTML=(item,annualNew=false)=>'<div class="map-pin '+escapeHTML(item.category||'voyage')+' tier-'+levelOf(item)+(isUncertain(item)?' uncertain':'')+(annualNew?' atlas-new-this-year':'')+'" aria-label="'+escapeHTML(item.name||'历史记录')+' · '+escapeHTML(rankName[levelOf(item)])+(annualNew?' · 本年新增事件':'')+'">'+svgIcon(item)+(annualNew?'<span class="atlas-new-mark" aria-hidden="true">新</span>':'')+'</div>';
const hoverCard=(title,summary,item,prepared=false)=>'<strong>'+escapeHTML(title)+'</strong><div class="atlas-hover-summary">'+escapeHTML((prepared?String(summary||''):readerCopy.clean(String(summary||''))).replace(/\s+/g,' ').slice(0,56))+'</div>'+'<small>'+(item?escapeHTML(rankName[levelOf(item)])+' · ':'')+'点击查看详情</small>';
const workspace=$('workspace');
 const readerCopy=window.AtlasReaderCopy;
const compactMapMedia=window.matchMedia('(max-width:980px)');
const isCompactMap=()=>compactMapMedia.matches;
if(isCompactMap()){
 workspace.classList.add('sidebar-collapsed');
 $('chapterCard').open=false;
}
function syncMobileEventsButton(){
 const button=$('mobileEventsToggle');
 if(!button)return;
 const open=!workspace.classList.contains('sidebar-collapsed');
 button.setAttribute('aria-expanded',String(open));
 button.setAttribute('aria-label',open?'关闭事件列表':'打开事件列表');
 button.textContent=open?'✕ 关闭事件':'☰ 事件';
}
syncMobileEventsButton();
let panelResizeTimer=null,panelResizePreserveCenter=false;
function finishPanelResize(){
 if(panelResizeTimer!==null){clearTimeout(panelResizeTimer);panelResizeTimer=null;}
 const preserveCenter=panelResizePreserveCenter;
 panelResizePreserveCenter=false;
 map.invalidateSize({pan:preserveCenter});
}
function syncPanels(preserveCenter=false){
 if(panelResizeTimer!==null)clearTimeout(panelResizeTimer);
 panelResizePreserveCenter=preserveCenter;
 panelResizeTimer=setTimeout(finishPanelResize,250);
}
workspace.addEventListener('transitionend',event=>{
 if(event.target===workspace&&event.propertyName==='grid-template-columns')finishPanelResize();
});
function openPanel(which,preserveReading=false){
 cancelEventListClick();
 if(which==='dossier'&&!preserveReading){
  stopPlay();cancelMapFocus(true);
  selected='';selectedItemYear=null;
  document.querySelectorAll('.event-item.selected').forEach(n=>n.classList.remove('selected'));
  window.HistoryStories?.onReset?.();
 }else if(which!=='dossier')window.HistoryStories?.onPanelHidden?.();
 // One readable sidebar at a time, including the desktop layout.
 // This prevents the historical dossier from obscuring the map or timeline.
 if(which==='dossier'){
  workspace.classList.add('sidebar-collapsed');
  workspace.classList.remove('dossier-collapsed');
 }else{
  workspace.classList.add('dossier-collapsed');
  workspace.classList.remove('sidebar-collapsed');
 }
 syncMobileEventsButton();syncPanels();
}
function togglePanel(which){
 cancelEventListClick();
 workspace.classList.toggle(which==='sidebar'?'sidebar-collapsed':'dossier-collapsed');
 if(workspace.classList.contains('dossier-collapsed'))window.HistoryStories?.onPanelHidden?.();
 syncMobileEventsButton();syncPanels();
}
const categoryName={political:'王室授权',voyage:'航海行动',claim:'王室宣称',status:'历史记录'};
const categorySymbol=fallbackCodes;
let atlas=null;let atlasEarly=null;let atlasLater=null;let atlasFirstMerged=null;let atlasThird=null;let atlasFourth=null;let atlasFifth=null;let atlasSixth=null;let atlasSeventh=null;let atlasEighth=null;let atlasNinth=null;let atlasTenth=null;let atlasEleventh=null;let drakeCircumnavigation=null;let year=1497;
// Browsing the multi-century navigator never changes the verified year on the map.
// UI contract: two independent user-facing layers, all earlier internal gate IDs
// retained only for chronology, migration and backwards-compatible renderers.
// War garrisons, Scottish political background, occupation / contest / reach
// always belong to the 'territory' checkbox. Combat/voyage/claim pins and
// schematically routed voyages belong to 'events'. Never reset on year change.
function syncMapLayers(){
 const territory=$('mapLayerTerritory').checked,events=$('mapLayerEvents').checked;
 const gates={
  toggleTerritorialFootprints:territory,
  toggleControlAreas:territory,
  togglePoliticalRelations:territory,
  toggleKingdom:territory,
  toggleHypotheses:territory,
  toggleRoutes:events,
  toggleCandidates:events,
  toggleClaims:events,
  toggleEvents:events,
  toggleMinorEvents:false
 };
 for(const [id,checked] of Object.entries(gates))$(id).checked=checked;
 for(const id of ['mapLayerTerritory','mapLayerEvents']){
  const input=$(id);
  input.parentElement.classList.toggle('selected',input.checked);
  input.parentElement.setAttribute('aria-label',(id==='mapLayerTerritory'?'版图':'事件')+(input.checked?'已显示':'已隐藏'));
 }
 if(!events)cancelMapFocus();
 if(atlas){renderEventList();refreshHistoricalLayers();}
}
let seventeenthSpatialEvidence=null,seventeenthRegionalStudies=null,seventeenthColonialClaims=null,seventeenth5aiRealGeometry=null;
let chapterRegistry=null,browsingDecade=1490,lastPublishedYear=1549;let serialPreviewAtlas=null,serialPreviewByDecade=new Map();
const reviewParams=new URLSearchParams(window.location.search);
const enableModernPreview=reviewParams.get('review18c')!=='1'||reviewParams.get('review19c')==='1';
const modernPreviewDecades=window.AtlasChapterNarratives?.previewDecades||[];
const modernCenturyName=y=>y>=1900?'二十世纪':y>=1800?'十九世纪':y>=1700?'十八世纪':'十七世纪';
const initialYearParam=reviewParams.get('year')||'';
const initialYear=/^\d{4}$/.test(initialYearParam)?Number(initialYearParam):1497;
let nineteenthAtlasEnd=null,nineteenthSpatial=null;
let preview18cReady=false;
let eighteenthAcadiaControlCores=null;
let bengal18cReady=false;
let eighteenthBengalControlCores=null,continuity1700References=null;
let jamaica18cReady=false,eighteenthJamaicaMaroonAutonomyCores=null;
let atlantic18cReady=false;
let ireland18cReady=false;
let australia18cReady=false;
let scotland18cReady=false;
let mysore18cReady=false;
let maratha18cReady=false;
let carnatic18cReady=false;
let manila18cReady=false;
let cape18cReady=false;
let westafrica18cReady=false;
let sierraLeone18cReady=false;
let indiaFiscal18cReady=false;
let ceylon18cReady=false;
let frontier17Ready=false;
let garifuna18cReady=false;
let fedon19Ready=false;
let t11Slavery20Ready=false;
let t09Tuscarora21Ready=false;
let t08SevenYears22Ready=false;
let t10Lenape23Ready=false;
let t12Revolution24Ready=false;
let t13Hudson25Ready=false;
let t15Famine26Ready=false;
let t16Bengal27Ready=false;
let t20Eic28Ready=false;
let t23Penang29Ready=false;
let t28HavanaMalta30Ready=false;
let t33ScottishFreedom31Ready=false;
let r33OriginalResearchThreeStoriesReady=false;
const availableYearCap=()=>nineteenthAtlasEnd??(jamaica18cReady?1799:bengal18cReady?1779:preview18cReady?1769:serialPreviewAtlas?1699:lastPublishedYear); let selected=''; let selectedItemYear=null; let timer=null;
let researchNotes={};const sourcesById=new Map();let geographicHypotheses=null;let geographicHypothesesThird=null;let frenchCityAreas=null;let politicalRelationAreas=null;let territorialFootprints=null;let militaryControlPoints=null;let warVicinityAreas=null;let occupiedZoneAreas=null;let contestedZoneAreas=null;let warReachAreas=null;let seventhControlSites=null;let eighthControlSites=null;let ninthControlSites=null;let tenthControlSites=null;let tenthInvasionImpactAreas=null;let tenthLandRaidAreas=null;let eleventhControlCores=null;let eleventhInfluenceAreas=null;let nineYearsWarImpact=null;let atlanticContactData=null;let chapter11ActionLinks=null;let earlyRegionalAreas=null;let followupRegionalAreas=null;let centuryViolenceAreas=null;let eighthSlaveCoastalAreas=null;let archaeologicalReferenceAreas=null;let sovereigntyReferenceAreas=[];
// Resolve continuing political identities even when their first detailed entry is in a later chapter.
const findPlaceAcrossChapters=id=>[atlas,atlasFirstMerged,atlasEleventh,atlasTenth,atlasNinth,atlasEighth,atlasSeventh,atlasSixth,atlasFifth,atlasFourth,atlasThird,atlasLater,atlasEarly]
 .map(a=>a?.places?.find(p=>p.id===id)).find(Boolean);
let activeClusterKey=null,expandedPinned=false,clusterCloseTimer=null;
// Transient focus target; historical event coordinates remain immutable.
let focusedEventId=null,focusRequestToken=0;
// Independent approved recurring corridors; no test switch or fallback geometry.
let longRoutes=[];
const longRouteAt=(id,y)=>window.AtlasLongRoutes?.routeAt(longRoutes.find(r=>r.id===id),y)||null;
const longRouteById=id=>longRoutes.find(r=>r.id===id)||null;
// Invalidate deferred pan and its settling callback before another user action.
function cancelMapFocus(redraw=false,stopMotion=true){
 const hadFocus=focusedEventId!==null;
 focusedEventId=null;focusRequestToken++;
 if(hadFocus&&stopMotion)map.stop();
 if(hadFocus&&redraw&&atlas)renderPoints();
}
let clusterObstacles=[];
// Retain geographic hub positions, reproject after any viewport pan.
function clusterObstaclesForViewport(excludedKey){
 return clusterObstacles.filter(p=>p.key!==excludedKey).map(p=>{
  const at=map.latLngToContainerPoint(p.latlng);
  return {x:at.x,y:at.y,key:p.key};
 });
}
const cancelClusterClose=()=>{if(clusterCloseTimer){clearTimeout(clusterCloseTimer);clusterCloseTimer=null}};
function closeCluster(){cancelClusterClose();activeClusterKey=null;expandedPinned=false;groups.clusterExpanded.clearLayers()}
function scheduleClusterClose(){cancelClusterClose();if(!expandedPinned)clusterCloseTimer=setTimeout(()=>{if(!expandedPinned)closeCluster()},480)}
let vectors={};
const infoDefault=$('dossierBody').innerHTML;
const earlyIntro=$('chapterIntro').textContent;
function setWarning(msg){let e=$('boundaryWarning');if(!e){e=document.createElement('div');e.id='boundaryWarning';e.className='map-warning';$('map').parentElement.appendChild(e)}e.textContent=msg;}
function hideWarning(){let e=$('boundaryWarning');if(e)e.remove();}
function listSources(ids,item){
 const refs=(ids||[]).map(id=>sourcesById.get(id)).filter(Boolean);
 const note=researchNotes[item?.id];
 if(!refs.length&&!note)return '';
 const fields=[
  ['史料背景',note?.context],
  ['历史影响',note?.impact],
  ['地理与权力关系',note?.geography],
  ['财政核算',note?.accounting]

 ].filter(x=>x[1]);
 const questions='';
 const accountingNames={crown_reward_expenditure:'王室远航奖励',royal_ship_acquisition_bounty:'购船补助',royal_grant_expenditure:'王室拨款',royal_pension:'王室年金'};
 const sums=(note?.economic_records||[]).map(row=>{
  const time=row.year||[row.year_from,row.year_to].filter(Boolean).join('—')||'相关账期';
  const parts=[row.amount!=null?String(row.amount)+' '+(row.currency==='GBP'?'英镑':row.currency||''):'',
   row.accounting_category?(accountingNames[row.accounting_category]||row.accounting_category):'',
   row.payer?'付款方：'+row.payer:'',
   row.recipient?'收款方：'+row.recipient:'',
   '年份：'+time].filter(Boolean);
  return '<li>'+escapeHTML(parts.join('；'))+'</li>';
 }).join('');
 return '<details class="source-details"><summary>历史文献与详细考证 <span>▾</span></summary>'+
   '<div class="research-body">'+fields.map(([head,text])=>readerCopy.clean(text)?'<h3>'+escapeHTML(head)+'</h3><p>'+escapeHTML(readerCopy.clean(text))+'</p>':'').join('')+
   (questions?'<h3>待进一步核对的档案</h3><ul>'+questions+'</ul>':'')+
   (sums?'<h3>历史账目</h3><ul class="accounting-list">'+sums+'</ul>':'')+
   '</div>'+
   (refs.length?'<div class="mini-heading">文献出处 · '+refs.length+'项</div><div class="source-list">'+refs.map(x=>'<a class="source-link" href="'+escapeHTML(x.url)+'" target="_blank" rel="noopener noreferrer">'+escapeHTML([x.publisher,x.title||x.label].filter(Boolean).join(' · '))+' ↗</a>').join('')+'</div>':'')+'</details>';
}
function conciseEventTitle(item){return readerCopy.publicTitle(window.HistoryHeadlines?.eventTitle?.(item)||item?.name||'');}
function conciseRegionTitle(name){
 const full=readerCopy.publicTitle(name);
 const first=full.split('：')[0].replace(/^(?:1[6][0-9]{2})(?:—1[6][0-9]{2})?年(?:后)?/,'').trim();
 return first.length>=4&&first.length<=25?first:full;
}
// Desktop keyboard activation must leave the collapsed event list and start reading.
function focusKeyboardDossier(){
 if(isCompactMap())return;
 const body=$('dossierBody'),heading=body.querySelector('h2');
 if(!heading)return;
 heading.tabIndex=-1;
 body.scrollTop=0;
 heading.focus({preventScroll:true});
}
// Only LR02 has an approved macro-history reader treatment.
const isLR02Period=r=>r?.id==='LR02'&&!!r.operating_periods;
const LR02_READER_TITLE='孟买 → 中国南部沿海｜鸦片贸易',LR02_READER_STAGE='19世纪30年代 · 战前扩张';
const routeReaderTitle=r=>isLR02Period(r)?LR02_READER_TITLE:readerCopy.routeTitle(r.name,r.id);
const routeReaderDate=r=>isLR02Period(r)?LR02_READER_STAGE:readerCopy.routeDateLabel(r.date_label||'持续状态');
function periodRouteStatus(item,y){
 const recorded=window.AtlasLongRoutes.exactYear(item,y);
 return y+'年 · '+(recorded?'有同期运输记录':item._operating_period?'经营期内，无该年单独记录；数量及船次未核定。':'经营时期待复核');
}
function periodRouteDetails(item,recurring){
 if(!recurring)return '';
 if(!item.operating_periods)return '';
 const y=year;
 const original=longRouteById(item.id);
 const periodText=item.operating_periods.map(q=>q.start_year+'—'+q.end_year+'年'+(q.boundary_precision==='approximate'?'（约期）':'')+' · '+q.boundary_note+' · '+q.locator+' · '+q.source_ids.join('、')).join('；');
 const records=original.annual_records||original.observations||[];
 const rows=records.map(o=>'<li>'+escapeHTML(o.year+'年 · '+(o.vessel||(o.kind==='trade_confirmed'?o.unit:o.value+(o.kind==='port_arrivals'?'条到港记录':' '+o.unit)))+' · '+o.locator+' · '+o.source_id)+'</li>').join('');
 const periodSources=item.operating_periods.flatMap(q=>q.source_ids).filter((id,i,a)=>a.indexOf(id)===i).map(id=>({id,source:sourcesById.get(id)})).filter(v=>v.source);
 const sourceNotes=periodSources.map(({id,source})=>'<li>'+escapeHTML(id+' · '+source.title+' · '+source.access)+'</li>').join('');
 const status='<p'+(isLR02Period(item)?' data-lr02-year-status="1"':'')+'>'+escapeHTML(periodRouteStatus(item,y))+'</p>';
 return (isLR02Period(item)?'':status)+
  '<details class="source-details"><summary>跨年运输档案</summary><div class="research-body">'+(isLR02Period(item)?status:'')+'<p>有记录的年份：'+escapeHTML(original.valid_years.join('、'))+'</p><p>'+escapeHTML(original.note)+'</p><ul>'+rows+'</ul></div></details>'+
  '<details class="source-details"><summary>经营时期与考证</summary><div class="research-body"><p>'+escapeHTML(periodText)+'</p><p>'+escapeHTML(original.exploitation_mechanism)+'</p><p>'+escapeHTML(original.endpoint_labels.join(' → '))+'</p><ul>'+sourceNotes+'</ul></div></details>';
}
function openDossier(item,typ){
 if(!item)return;
 stopPlay();cancelMapFocus(true);
 const candidate=typ==='candidate',route=typ==='route',place=typ==='place';
 selected=item.id;
 selectedItemYear=typ==='route'&&item.operating_periods?year:(typ==='event'||typ==='route')&&Number.isFinite(Number(item.year))?Number(item.year):null;
 const date=place?'历史政治关系':candidate?'1497年':route?(isLR02Period(item)?LR02_READER_STAGE:item._operating_period?item._operating_period.start_year+'—'+item._operating_period.end_year+'年（经营时期）':readerCopy.routeDateLabel(item.date_label||item.year+'年')):item.date_label;
 const caption=place?'地理与政治':candidate?'候选登陆地点':route?(item.route_scope==='long-running'?'长期殖民航线':({land:'陆路',river:'水路'}[item.travel_mode]||'航海')):(item.category==='political'&&Number(item.year)>=1800?'政治与行政':categoryName[item.category]||'历史事件');
 const description=candidate?item.note:item.description;
 const fullTitle=route?routeReaderTitle(item):readerCopy.publicTitle(item.name);
 const displayTitle=route?fullTitle:conciseEventTitle(item);
 const displayDescription=route?readerCopy.routeNarrative(item):readerCopy.clean(description);
 const storyChild=typ==='event'&&Boolean(window.HistoryStories?.isLinkedEvent?.(item,typ)); const representativeNote='';
 const showEventSources=!storyChild||item.year>=1800||item.show_dossier_sources===true;
 const recurring=item.route_scope==='long-running'&&longRouteById(item.id);
 const corridor=recurring&&item.geometry_status==='continuous_inferred_trade_corridor';
 const recurringDetails=recurring&&!item.operating_periods?(corridor?'':'<p>实证年份：'+escapeHTML(item.valid_years.join('、'))+'</p><p>'+escapeHTML(item.endpoint_labels.join(' → '))+'</p>')+'<p>'+escapeHTML(item.exploitation_mechanism)+'</p>'+(item.evidence_kind==='annual_directional_records'?'<details class="source-details"><summary>同期记录</summary><div class="research-body"><ul>'+item.annual_records.map(o=>'<li>'+escapeHTML(o.year+'年 · '+(o.kind==='trade_confirmed'?o.unit:o.value+(o.kind==='port_arrivals'?'条到港记录':' '+o.unit))+' · '+readerCopy.routeLocator(o.locator)+' · '+o.source_id)+'</li>').join('')+'</ul></div></details>':'<details class="source-details"><summary>跨年多船记录</summary><div class="research-body"><ul>'+item.observations.map(o=>'<li>'+escapeHTML(o.year+'年 · '+o.vessel+' · '+readerCopy.routeLocator(o.locator)+' · '+o.source_id)+'</li>').join('')+'</ul></div></details>'):'';
 const locateAction=typ==='event'?
   '<div class="dossier-map-action"><button type="button" data-locate-event="'+escapeHTML(item.id)+'">在地图上定位</button>'+
   '<small data-locate-note hidden></small></div>':'';
 $('dossierBody').innerHTML='<div class="dossier-kicker">'+(route&&isLR02Period(item)?escapeHTML(date):escapeHTML(caption)+' · '+escapeHTML(date))+'</div><h2>'+escapeHTML(displayTitle)+'</h2>'+
  (displayTitle!==fullTitle?'<details class="atlas-complete-title"><summary>完整事件名称</summary><p>'+escapeHTML(fullTitle)+'</p></details>':'')+
  (route&&item._operating_period?item._operating_period.narrative.split(/\n\s*\n/).map(t=>'<p>'+escapeHTML(t)+'</p>').join(''):(displayDescription?'<p>'+escapeHTML(displayDescription)+'</p>':''))+representativeNote+
  recurringDetails+periodRouteDetails(item,recurring)+((route&&item.story_entry_event_id&&window.atlasStoryBridge?.eventById(item.story_entry_event_id))?window.HistoryStories?.eventLinkMarkup?.(window.atlasStoryBridge.eventById(item.story_entry_event_id),'event')||'':window.HistoryStories?.eventLinkMarkup?.(item,typ)||'')+(window.HistoryStories?.longRouteDossierMarkup?.(item,typ)||'')+locateAction+
  (showEventSources?listSources(item.source_ids,item):'');
 openPanel('dossier',true);
 window.HistoryStories?.onEventOpened?.(item,typ);
 const locateButton=$('dossierBody').querySelector('[data-locate-event]');
 if(locateButton){
  updateDossierMapAction(locateButton,item);
  locateButton.addEventListener('click',()=>focusEventFromSidebar(item,{revealMap:true}));
 }
 document.querySelectorAll('.event-item').forEach(el=>el.classList.toggle('selected',el.dataset.eid===selected));
}
// Modern heritage scheduled boundaries were fetched from the official HES ArcGIS service.
// NEVER treat these protected legal extents as 1547 English fort walls or occupied territory.
function openArchaeologyReference(feature){
 const p=feature.properties||{};
 selected='';selectedItemYear=null;
 $('dossierBody').innerHTML='<div class="dossier-kicker">历史古迹 · '+year+'年</div>'+
  '<h2>'+escapeHTML(p.public_name||p.title_from_hes||'历史遗址')+'</h2>'+
  '<details class="source-details"><summary>历史来源</summary>'+
  '<div class="source-list"><a class="source-link" href="'+escapeHTML(p.designation_source_url)+'" target="_blank" rel="noopener noreferrer">Historic Environment Scotland · 官方档案 ↗</a>'+
  '<a class="source-link" href="'+escapeHTML(p.data_source_url)+'" target="_blank" rel="noopener noreferrer">Historic Environment Scotland · 地理资料 ↗</a></div></details>';
 openPanel('dossier');
}
function renderArchaeologyReferences(){
 groups.archaeologyReference.clearLayers();
 if(year<1547||year>1549||!archaeologicalReferenceAreas||!$('toggleTerritorialFootprints').checked||!$('toggleControlAreas').checked)return;
 const display=archaeologicalReferenceAreas.features.filter(f=>{
  const p=f.properties||{};
  return f.geometry?.type==='Polygon'&&p.start_year<=year&&p.end_year>=year&&
   p.visual_role==='modern_archaeology_legal_extent_reference_dashed'&&
   p.historical_boundary_confirmed===false&&p.fill_authorized===false&&p.area_sqkm===null;
 });
 L.geoJSON({type:'FeatureCollection',features:display},{
  renderer:archaeologyReferenceRenderer,pane:'archaeologyReferencePane',interactive:true,bubblingMouseEvents:false,
  style:()=>({color:'#d7e3dd',weight:2.4,opacity:.98,dashArray:'2 5',fill:false,fillOpacity:0,
   className:'atlas-hes-modern-archaeology-outline'}),
  onEachFeature:(feature,layer)=>{
   layer.bindTooltip('<strong>'+escapeHTML(feature.properties.public_name)+'</strong><div class="atlas-hover-summary">HES 现代古迹保护区</div>',
    {sticky:true,direction:'auto',pane:'eventTooltipPane',className:'atlas-hover',offset:[12,0]});
   layer.on('click',e=>{if(e.originalEvent)L.DomEvent.stopPropagation(e.originalEvent);openArchaeologyReference(feature)});
  }
 }).addTo(groups.archaeologyReference);
}
function openHypothesis(feature){
 const p=feature.properties||{};
 const title=p.public_title||'历史区域';
 const url=p.source_path||'research/hypotheses/1500/README.md';
 selectedItemYear=null;
 $('dossierBody').innerHTML='<div class="dossier-kicker">历史区域</div><h2>'+escapeHTML(title)+'</h2>'+(readerCopy.clean(p.public_summary||'')?'<p>'+escapeHTML(readerCopy.clean(p.public_summary))+'</p>':'')+
 '<details class="source-details"><summary>历史文献与详细考证 <span>▾</span></summary>'+
 
 '<a class="source-link" href="'+escapeHTML(url)+'" target="_blank" rel="noopener">查看原始地理研究 ↗</a></details>';
 openPanel('dossier');
}
// All clickable polygon types share a source-aware map territory dossier.
// Government identity is a dated property of historic evidence, not a map style.
const historicControllerPalette=Object.fromEntries(['english_crown','french_crown'].map(k=>{const c=mapTint(k);return [k,{stroke:c,areaFill:c,cityFill:c,cityHalo:c}]}));
function controllerAtYear(properties,selectedYear){
 const intervals=properties?.controller_periods;
 if(!Array.isArray(intervals))return null;
 return intervals.find(period=>Number.isInteger(period.start_year)&&Number.isInteger(period.end_year)
  &&period.start_year<=selectedYear&&selectedYear<=period.end_year)||null;
}
// Transition records contain later history for scholarly provenance, but the
// public year-end map must not reveal a future conquest in early-year tooltips.
function historicAreaDescription(properties,selectedYear){
 const periods=properties?.controller_periods||[];
 const controller=controllerAtYear(properties,selectedYear);
 if(!controller||periods.length<2)
  return properties?.summary_zh||properties?.history_description||properties?.description||'该地区的历史状态按所选年份显示。';  return '所选年份由'+controller.controller_zh+'治理。';
}
function openTerritoryDossier(feature,kind='historic'){
 // Preserve the established two-parameter dossier API used throughout legacy cartography.
 // The optional third argument is the 17C map click location for overlapping-claim navigation.
 const claimPoint=arguments.length>2?arguments[2]:null;
 const p=feature.properties||{},restoration=kind==='restoration',occupied=kind==='occupied',contested=kind==='contested',warReach=kind==='war-reach',invasionImpact=kind==='invasion-impact',landDispossession=kind==='land-dispossession',nineYearsWar=kind==='nine-years-war',atlanticContact=kind==='atlantic-contact',linkedAction=kind==='linked-action';
 const controller=kind==='historic'?controllerAtYear(p,year):null;
 const label=kind==='seventeenth-claim'?(p.label_type||'17世纪王室殖民声索'):kind==='seventeenth-reference'?(p.label_type||'17世纪地区史料'):kind==='indigenous-encounter'?'原住民接触与抵抗':kind==='rebellion-conflict'?'起义军与王室军事交锋':kind==='domestic-repression'?'王室军事镇压':kind==='colonial-coercion'?'殖民军需与强制征赋':linkedAction?(p.label_type||'军事行动'):atlanticContact?(p.label_type||'大西洋贸易与军事行动'):nineYearsWar?(p.label_type||'九年战争与爱尔兰抵抗'):landDispossession?'殖民土地没收与庄园政策':restoration?'法军收复与英国撤军':invasionImpact?'英军入侵':warReach?'军事行动':occupied?'英军驻地':contested?'战争争夺':'历史政治地理';
 const description=readerCopy.clean(controller?historicAreaDescription(p,year):(p.summary_zh||p.history_description||p.description||p.annotation||''));
 const period=p.start_year!=null?(p.start_year+(p.end_year!=null?'—'+p.end_year:p.ongoing_at_atlas_end?'年起':p.observed_through_year!=null?'—'+p.observed_through_year:''))+(p.ongoing_at_atlas_end&&!p.end_year?'':'年'):year+'年';

 // Allow the 53 broad and often overlapping legal envelopes to be inspected individually.
 // Reuse the original point when changing dossier, never treat overlap as shared sovereignty.
 const alternativeClaims=kind==='seventeenth-claim'&&claimPoint
  ?seventeenthClaimsAtPoint(claimPoint.lng,claimPoint.lat,year).filter(f=>f.id!==feature.id)
  :[];
 const parties=p.controller_zh||p.actor||(contested?(p.contenders_zh||[]).join('、'):'');
 const relatedPlaces=(p.related_place_ids||[]).map(id=>findPlaceAcrossChapters(id)).filter(Boolean);
 const relatedEvents=(p.related_event_ids||[]).map(id=>
  [atlas,atlasEleventh,atlasTenth,atlasNinth,atlasEighth,atlasSeventh,atlasSixth,atlasFifth,atlasFourth,atlasThird,atlasLater,atlasEarly,...serialPreviewByDecade.values()].map(x=>x?.events?.find(e=>e.id===id)).find(Boolean))
  .filter(e=>e&&occurredByYear(e,year)); // Never expose later wartime events in an earlier year's territorial dossier.
 selected='';selectedItemYear=null;
 const row=(key,value)=>value?'<div class="zone-dossier-row"><span>'+escapeHTML(key)+'</span><strong>'+escapeHTML(value)+'</strong></div>':'';
 $('dossierBody').innerHTML=(kind==='seventeenth-claim'?'<button type="button" class="atlas-colony-directory-back" data-return-claim-directory="1">← 返回本年区域目录</button>':'')+
  '<div class="dossier-kicker">'+escapeHTML(readerCopy.label(label))+' · '+year+'年</div>'+
  '<h2>'+escapeHTML(kind==='seventeenth-claim'?conciseRegionTitle(p.name):(p.name||feature.id||'历史领土概况'))+'</h2>'+
  (kind==='seventeenth-claim'&&conciseRegionTitle(p.name)!==p.name?'<details class="atlas-complete-title"><summary>完整区域名称</summary><p>'+escapeHTML(p.name)+'</p></details>':'')+
  (description?'<p>'+escapeHTML(description)+'</p>':'')+
  '<div class="zone-dossier-facts">'+row('历史时段',period)+row('区域类型',kind==='seventeenth-claim'?readerCopy.label(p.label_type||'殖民文书与贸易'):null)+row('当年治理主体',controller?.controller_zh)+row(atlanticContact?'参与主体':'相关军事方',parties)+
  ''+'</div>'+
  (relatedPlaces.length?'<h3 class="zone-links-heading">关联据点</h3><div class="zone-related">'+relatedPlaces.map((pl,i)=>
   '<button type="button" class="zone-record-link" data-zone-place="'+i+'">'+escapeHTML(pl.name)+'</button>').join('')+'</div>':'')+
  (relatedEvents.length?'<h3 class="zone-links-heading">相关历史事件</h3><div class="zone-related">'+relatedEvents.map((ev,i)=>
   '<button type="button" class="zone-record-link" data-zone-event="'+i+'">'+escapeHTML(ev.year+'年 · '+conciseEventTitle(ev))+'</button>').join('')+'</div>':'')+
  (alternativeClaims.length?'<h3 class="zone-links-heading">相关历史区域（'+alternativeClaims.length+'）</h3>'+ 
   
   '<div class="zone-related">'+alternativeClaims.map((f,i)=>
    '<button type="button" class="zone-record-link" data-overlap-claim="'+i+'">'+escapeHTML(conciseRegionTitle(f.properties.name))+'</button>').join('')+'</div>':'')+
  listSources(p.source_ids||[],{id:p.id||feature.id})+
  ((p.source_urls||[]).filter(u=>/^https:\/\//.test(u)&&!(p.source_ids||[]).some(id=>sourcesById.get(id)?.url===u)).length?
   '<div class="zone-source-links"><h3 class="zone-links-heading">补充资料</h3>'+
   [...new Set(p.source_urls.filter(u=>/^https:\/\//.test(u)&&!(p.source_ids||[]).some(id=>sourcesById.get(id)?.url===u)))].map(url=>
    '<a class="source-link atlas-source-host" href="'+escapeHTML(url)+'" title="'+escapeHTML(url)+'" target="_blank" rel="noopener noreferrer">'+
     '原始来源网站 · '+escapeHTML((()=>{try{const host=new URL(url).hostname;return host.startsWith('www.')?host.slice(4):host}catch(_){return '史料站点'}})())+' ↗</a>').join('')+'</div>':'');
 openPanel('dossier');
 $('dossierBody').querySelector('[data-return-claim-directory]')?.addEventListener('click',openSeventeenthClaimDirectory);
 $('dossierBody').querySelectorAll('[data-zone-place]').forEach(n=>n.addEventListener('click',()=>openDossier(relatedPlaces[Number(n.dataset.zonePlace)],'place')));
 $('dossierBody').querySelectorAll('[data-zone-event]').forEach(n=>n.addEventListener('click',()=>openDossier(relatedEvents[Number(n.dataset.zoneEvent)],'event')));
 $('dossierBody').querySelectorAll('[data-overlap-claim]').forEach(n=>n.addEventListener('click',()=>openTerritoryDossier(alternativeClaims[Number(n.dataset.overlapClaim)],'seventeenth-claim',claimPoint)));
}
function openCollection(items,title){
 if(!items.length)return;
 const choices=items.slice().sort((a,b)=>Number(b.item.significance?.level||1)-Number(a.item.significance?.level||1)||Number(a.item.year||0)-Number(b.item.year||0));
 $('dossierBody').innerHTML='<div class="dossier-kicker">同一地区的历史记录</div><h2>'+escapeHTML(title||'附近事件')+'</h2><div class="cluster-list">'+choices.map((x,i)=>'<button type="button" class="cluster-entry" data-record="'+i+'"'+(x.type==='route'?' data-route-choice="'+escapeHTML(x.item.id)+'"':'')+'><span class="cluster-entry-icon">'+svgIcon(x.item,'atlas-list-icon')+'</span><span><small>'+escapeHTML(x.type==='route'?routeReaderDate(x.item):(x.item.date_label||'持续状态'))+'</small><strong>'+escapeHTML(x.type==='route'?routeReaderTitle(x.item):conciseEventTitle(x.item))+'</strong></span><span class="cluster-entry-arrow">›</span></button>').join('')+'</div>';
 openPanel('dossier');
 $('dossierBody').querySelectorAll('.cluster-entry').forEach(btn=>btn.addEventListener('click',()=>{const x=choices[Number(btn.dataset.record)];openDossier(x.item,x.type)}));
}
function resetDossier(event,preserveCenter=false){
 const keyboard=!isCompactMap()&&event?.detail===0;
 const prior=selected||keyboardEventListOrigin;
 keyboardEventListOrigin=null;
 cancelEventListClick();window.HistoryStories?.onReset?.();selected='';selectedItemYear=null;cancelMapFocus();
 $('dossierBody').innerHTML=infoDefault;
 document.querySelectorAll('.event-item').forEach(n=>n.classList.remove('selected'));
 workspace.classList.add('dossier-collapsed');
 if(!isCompactMap())workspace.classList.remove('sidebar-collapsed');
 syncMobileEventsButton();syncPanels(preserveCenter);if(atlas)renderPoints();
 if(keyboard){
  const rows=Array.from($('eventList').querySelectorAll('[data-eid]'));
  const target=rows.find(n=>n.dataset.eid===prior)||rows[0]||
   (!$('seventeenthEventTools').hidden?$('seventeenthEventSearch'):$('chapterCard').querySelector('summary'));
  target?.focus();
 }
}

// Only event symbols use this rolling window. Map territories remain tied to
// the selected single year and cannot be combined into an invented 4-year border.
let eventWindowMode17c='rolling4';
function seventeenthEventWindowStart(atYear,mode=eventWindowMode17c){
 if(mode==='year')return atYear;
 if(mode==='decade')return decadeForYear(atYear);
 return Math.max(Math.floor(atYear/100)*100,atYear-3);
}
function seventeenthEventsForWindow(atYear,mode=eventWindowMode17c){
 if(atYear<1600)return atlas?.events||[];
 const start=seventeenthEventWindowStart(atYear,mode),result=[],seen=new Set();
 for(let d=decadeForYear(start);d<=decadeForYear(atYear);d+=10){
  for(const e of serialPreviewByDecade.get(d)?.events||[]){
   if(Number(e.year)<start||Number(e.year)>atYear||seen.has(e.id))continue;
   seen.add(e.id);result.push(e);
  }
 }
 return result;
}
// Source-linked expedition / forced-transport routes share the 4-year historical
// window, while their dated record never asserts continuous activity in each year.
function seventeenthRoutesForWindow(atYear,mode=eventWindowMode17c){
 if(atYear<1600)return atlas?.routes||[];
 const start=seventeenthEventWindowStart(atYear,mode),result=[],seen=new Set();
 for(let d=decadeForYear(start);d<=decadeForYear(atYear);d+=10){
  for(const r of serialPreviewByDecade.get(d)?.routes||[]){
   const begun=Number(r.start_year??r.year),ended=Number(r.end_year??r.year);
   if(!Number.isFinite(begun)||!Number.isFinite(ended)||begun>atYear||ended<start||seen.has(r.id))continue;
   if(Array.isArray(r.valid_years)&&!r.valid_years.some(y=>y>=start&&y<=atYear))continue;
   seen.add(r.id);result.push(r);
  }
 }
 return result;
}
function setSeventeenthEventWindowMode(mode){
 if(!['year','rolling4','decade'].includes(mode))return;
 eventWindowMode17c=mode;
 $('showFullChapterArchive').checked=false;
 focusedEventId=null;focusRequestToken++;
 if(atlas){renderEventList();renderPoints()}
}
function isNewEventThisYear(item){return item&&item.category!=='status'&&Number(item.year)===year;}
let eventListClickTimer=null;
let keyboardEventListOrigin=null;
function cancelEventListClick(){if(eventListClickTimer!==null){clearTimeout(eventListClickTimer);eventListClickTimer=null;}}
function renderEventList(){
 cancelEventListClick();
 // Map and default sidebar reveal history at or before the selected year.
 // A deliberate archival switch allows browsing the full chapter without changing time.
 const fullArchive=$('showFullChapterArchive').checked;
 const tools17=year>=1600;
 const windowEvents=tools17?seventeenthEventsForWindow(year):atlas.events.filter(e=>(fullArchive||occurredByYear(e,year)));
 // Explicit future full-archive preview affects the sidebar only.
 const events=(fullArchive?atlas.events.slice():windowEvents).sort((a,b)=>
  Number(isNewEventThisYear(b))-Number(isNewEventThisYear(a))||
  a.year-b.year||levelOf(b)-levelOf(a)||a.name.localeCompare(b.name,'zh'));
 const currentEvents=atlas.events.filter(isNewEventThisYear);
 const locatable=currentEvents.filter(e=>canLocateEvent(e,year)).length;
 $('seventeenthEventTools').hidden=!tools17;
 const query=tools17?$('seventeenthEventSearch').value.trim().toLocaleLowerCase():'';
 const visibleEvents=query?events.filter(e=>[e.name,conciseEventTitle(e),e.description,e.short_description,e.date_label,String(e.year)].some(v=>String(v||'').toLocaleLowerCase().includes(query))):events;
 $('eventCount').textContent=visibleEvents.length+'项';
 if(tools17){
  const start=seventeenthEventWindowStart(year),range=start===year?year+'年':start+'—'+year+'年';
  $('showYearEventsOnly').setAttribute('aria-pressed',String(eventWindowMode17c==='year'&&!fullArchive));
  $('showRollingFourYears').setAttribute('aria-pressed',String(eventWindowMode17c==='rolling4'&&!fullArchive));
  $('showDecadeEventsToYear').setAttribute('aria-pressed',String(eventWindowMode17c==='decade'&&!fullArchive));
  $('seventeenthEventWindowRange').textContent=fullArchive?
   '完整档案 · 地图仍显示'+range:
   range+' · '+windowEvents.length+'项事件';
  $('clearSeventeenthEventSearch').hidden=!query;
  const searchRange=fullArchive?'本章 '+atlas.period.from+'—'+atlas.period.to+'年':range;
  $('seventeenthSearchScope').textContent='搜索范围：'+searchRange;
  $('seventeenthSearchStatus').textContent=query?'找到 '+visibleEvents.length+' / '+events.length+' 项':'';
 }
 const hint=$('yearArrivalSummary');
 if(hint){
  hint.textContent=tools17?
   '本年新增 '+currentEvents.length+'项':
   currentEvents.length?
    '本年新增 '+currentEvents.length+' 项'+(locatable<currentEvents.length?' · '+locatable+' 项可定位':''):
    '本年无新增记录';
  hint.classList.toggle('none',!currentEvents.length);
 }
 $('eventList').innerHTML=(visibleEvents.length?visibleEvents.map(e=>'<button type="button" data-tier="'+levelOf(e)+'" data-eid="'+escapeHTML(e.id)+'" aria-label="'+escapeHTML(readerCopy.publicTitle(e.name))+'" class="event-item '+(isNewEventThisYear(e)?'event-new-this-year ':'')+(e.id===selected?'selected':'')+(e.year>year?' event-upcoming':'')+'" title="'+escapeHTML(Number.isFinite(e.lat)&&Number.isFinite(e.lng)?'双击定位地图（保持当前缩放）':'查看历史档案')+'"><span class="event-icon">'+svgIcon(e,'atlas-list-icon')+'</span><span><small>'+escapeHTML(e.date_label)+(e.representative_map_point?'':'')+ (e.year>year?' · 本章后续事件':'')+'</small><strong>'+escapeHTML(conciseEventTitle(e))+(isNewEventThisYear(e)?' <span class="year-arrival-tag">本年新</span>':'')+(levelOf(e)===3?' <span class="priority-tag">关键</span>':'')+'</strong></span></button>').join(''):'<div class="atlas-event-empty">'+(query?'没有匹配的事件。'+(!fullArchive?'<button type="button" class="atlas-search-entire-chapter" data-search-chapter>搜索本章全部事件</button>':'请更换关键词。'):'本年暂无已收录事件。切换「本十年至今」可查看之前发生的事件。')+'</div>');
 $('eventList').querySelectorAll('.event-item').forEach(node=>{
  node.addEventListener('click',ev=>{
   // A double-click must complete before the first click hides its target.
   cancelEventListClick();
   if(ev.detail>1)return;
   const item=events.find(e=>e.id===node.dataset.eid);
   stopPlay();
   if(ev.detail===0){
    if(item){
     keyboardEventListOrigin=item.id;
     openDossier(item,'event');
     focusKeyboardDossier();
    }
    return;
   }
   keyboardEventListOrigin=null;
   eventListClickTimer=setTimeout(()=>{
    eventListClickTimer=null;
    if(item&&node.isConnected&&!workspace.classList.contains('sidebar-collapsed'))openDossier(item,'event');
   },290);
  });
  node.addEventListener('dblclick',ev=>{
   ev.preventDefault();
   cancelEventListClick();
   stopPlay();
   focusEventFromSidebar(events.find(e=>e.id===node.dataset.eid));
  });
 });
}
function hasEventCoordinates(item){
 return Boolean(item&&Number.isFinite(item.lat)&&Number.isFinite(item.lng)&&
  Math.abs(item.lat)<=90&&Math.abs(item.lng)<=180);
}
// No map movement without a valid and already occurred source location.
function canLocateEvent(item,atYear){
 return hasEventCoordinates(item)&&occurredByYear(item,atYear);
}
function updateDossierMapAction(button=$('dossierBody').querySelector('[data-locate-event]'),item){
 if(!button)return;
 item??=window.atlasStoryBridge?.eventById(button.dataset.locateEvent);
 const note=button.parentElement.querySelector('[data-locate-note]');
 button.disabled=!canLocateEvent(item,year);
 note.hidden=!button.disabled;
 note.textContent=!hasEventCoordinates(item)?'该事件暂无可定位地点。':
  button.disabled?'将时间轴移至'+item.year+'年后即可定位。':'';
}
function focusEventFromSidebar(item){
 const options=arguments[1]||{};
 if(!item)return;
 if(!options.keepDossier)openDossier(item,'event');
 cancelMapFocus();
 if(!canLocateEvent(item,year)){
  renderPoints();
  return;
 }
 stopPlay();
 focusedEventId=item.id;
 if(options.revealMap&&isCompactMap()){
  workspace.classList.add('dossier-collapsed','sidebar-collapsed');
  syncMobileEventsButton();syncPanels();
 }
 const token=focusRequestToken,position=[item.lat,item.lng];
 setTimeout(()=>{
  if(token!==focusRequestToken||focusedEventId!==item.id||!canLocateEvent(item,year))return;
  // Wait for dossier layout and then pan; never call flyTo, setZoom or change year.
  map.invalidateSize({pan:false});
  map.stop();
  map.once('moveend',()=>{
   if(token===focusRequestToken&&focusedEventId===item.id)renderPoints();
  });
  map.panTo(position,{animate:true,duration:0.9,easeLinearity:0.22});
  // Preserve smooth motion; if a remote jump is interrupted by layout/tile races,
  // settle on the requested historical event without changing zoom or the selected year.
  setTimeout(()=>{
   if(token!==focusRequestToken||focusedEventId!==item.id||!canLocateEvent(item,year))return;
   if(Math.abs(map.getCenter().lat-position[0])>0.35||Math.abs(map.getCenter().lng-position[1])>0.35){
    map.panTo(position,{animate:false});renderPoints();
   }
  },1600);
  renderPoints();
 },300);
}
function expandCluster(group,pin=false){
 // Expand only one group; never paint a shared opaque background over the map.
 const key=group.items.map(x=>x.item.id).sort().join('|');
 cancelClusterClose();
 if(activeClusterKey===key&&expandedPinned&&pin){closeCluster();return}
 const wasSame=activeClusterKey===key;
 activeClusterKey=key;
 expandedPinned=Boolean(pin||(wasSame&&expandedPinned));
 groups.clusterExpanded.clearLayers();
 const items=group.items,count=items.length;
 // Never fan dozens of icons into a screen-filling grid. Show a scrollable
 // chronological record list instead; all records and event provenance remain.
 if(count>8||(map.getZoom()<=4&&pin)){
  if(pin)openCollection(items,'该地区的'+count+'项历史记录');
  return;
 }
 const pt=map.latLngToContainerPoint(group.latlng),size=map.getSize();
 const spacing=34,diameter=28,margin=14;
 const otherPoints=clusterObstaclesForViewport(key);
 const layouts=[];
 const widths=[Math.min(count,5),Math.min(count,4),Math.min(count,3)];
 for(const cols of [...new Set(widths)]){
  const rows=Math.ceil(count/cols),w=(cols-1)*spacing,h=(rows-1)*spacing;
  for(const side of ['right','above','left','below']){
   const x=side==='right'?pt.x+54:side==='left'?pt.x-54-w:pt.x-w/2;
   const y=side==='above'?pt.y-53-h:side==='below'?pt.y+54:pt.y-h/2;
   const positions=items.map((_,i)=>({x:x+(i%cols)*spacing,y:y+Math.floor(i/cols)*spacing}));
   let overflow=0,occlusion=0;
   for(const p of positions){
    overflow+=Math.max(0,margin+diameter/2-p.x)+Math.max(0,p.x+diameter/2-(size.x-margin));
    overflow+=Math.max(0,margin+diameter/2-p.y)+Math.max(0,p.y+diameter/2-(size.y-margin));
    for(const o of otherPoints){
     const gap=Math.hypot(p.x-o.x,p.y-o.y);
     if(gap<37)occlusion+=(37-gap)*(37-gap);
    }
    // Keep the parent hub itself unobstructed.
    const fromAnchor=Math.hypot(p.x-pt.x,p.y-pt.y);
    if(fromAnchor<44)occlusion+=(44-fromAnchor)*(44-fromAnchor);
   }
   // Prefer the sketch's right-side group when positions are comparably clear.
   const preference={right:0,above:36,left:55,below:75}[side];
   layouts.push({positions,score:overflow*250+occlusion*5+preference+rows*8,side});
  }
 }
 layouts.sort((a,b)=>a.score-b.score);
 const choice=layouts[0];
 // Positions are transient screen offsets, not modifications to historical coordinates.
 const coords=choice.positions;
 if(coords.length){
  L.polyline([group.latlng,map.containerPointToLatLng(L.point(coords[0].x,coords[0].y))],
    {color:'#d6ae87',weight:1,opacity:.35,interactive:false,dashArray:'2 6'}).addTo(groups.clusterExpanded);
 }
 coords.forEach((pos,i)=>{
  const record=items[i],item=record.item,d=27;
  const icon=L.divIcon({className:'atlas-flyout-icon'+(item.id===focusedEventId?' atlas-target-marker':''),html:'<div class="expanded-event">'+iconHTML(item,record.type==='event'&&isNewEventThisYear(item))+'</div>',iconSize:[d,d],iconAnchor:[d/2,d/2]});
  const marker=L.marker(map.containerPointToLatLng(L.point(pos.x,pos.y)),{icon,zIndexOffset:1800+i,bubblingMouseEvents:false})
   .bindTooltip(hoverCard(conciseEventTitle(item),item.short_description||item.description,item),
     {sticky:true,direction:'auto',pane:'eventTooltipPane',className:'atlas-hover',offset:[14,0]})
   .on('mouseover',cancelClusterClose)
   .on('mouseout',scheduleClusterClose)
   .on('click',()=>{expandedPinned=true;cancelClusterClose();marker.closeTooltip();openDossier(item,record.type)});
  marker.addTo(groups.clusterExpanded);
 });
}
function eventRecordsForMap(records,focusId,atYear){
 if(!focusId||records.some(e=>e.id===focusId))return records;
 const target=window.atlasStoryBridge?.eventById(focusId);
 return canLocateEvent(target,atYear)?records.concat(target):records;
}
// The public renderer and the release auditor share exactly the same eligibility
// function, including early chapters, suppressed duplicates and year windows.
function publicMapRoutesAtYear(atYear,dataset,mode){
 const routes=(atYear>=1600?seventeenthRoutesForWindow(atYear,mode):(dataset?.routes||[])).filter(r=>!(drakeCircumnavigation&&
  atYear>=1577&&atYear<=1580&&drakeCircumnavigation.duplicate_old_route_ids.includes(r.id)));
 if(drakeCircumnavigation&&atYear>=1577&&atYear<=1580)routes.push(...drakeCircumnavigation.routes);
 // Recurring visibility is independent of the rolling event window and factual years.
 routes.push(...longRoutes.map(r=>window.AtlasLongRoutes.routeAt(r,atYear)).filter(Boolean));
 return routes.filter(r=>Array.isArray(r.coords)&&r.coords.length>=2&&(r.route_scope==='long-running'?window.AtlasLongRoutes.visibleYear(r,atYear):atYear>=1600||
  (occurredByYear(r,atYear)&&(!Array.isArray(r.valid_years)||r.valid_years.includes(atYear)))));
}
function routeAuditCatalog(){
 const records=new Map();
 for(const mode of ['rolling4','year','decade']){
  for(let y=1497;y<=availableYearCap();y++){
   const dataset=y>=1600?serialPreviewByDecade.get(decadeForYear(y)):y>=1590?atlasEleventh:y>=1580?atlasTenth:y>=1570?atlasNinth:y>=1560?atlasEighth:y>=1550?atlasSeventh:y>=1540?atlasSixth:y>=1530?atlasFifth:y>=1520?atlasFourth:y>=1510?atlasThird:atlasFirstMerged;
   if(!dataset)continue;
   for(const route of publicMapRoutesAtYear(y,dataset,mode)){
    const key=JSON.stringify([route.id,route.coords,route.segments||null,route.source_ids||[]]);
    if(!records.has(key))records.set(key,{year:y,mode,route});
   }
  }
 }
 // Detached copies only: cannot mutate the public registry or map.
 return JSON.parse(JSON.stringify([...records.values()]));
}
function renderPoints(){
 // Screen-space regrouping restores compact anchor markers on year/zoom/layer changes.
 closeCluster();
 for(const name of ['event','candidate','routes','claim','place','cluster'])groups[name].clearLayers();
 // All eligible positioned events participate in grouping at every zoom.
 const shown=[];
 const densityPolicy=window.AtlasDensityPolicy;
 const densityMode=densityPolicy?.modeForZoom(map.getZoom())||'regional';
 const mapNode=map.getContainer();
 for(const mode of ['wide','regional','local']){
  mapNode.classList.toggle('atlas-density-'+mode,densityMode===mode);
 }
 if($('toggleEvents').checked||focusedEventId){
  const displayEvents=eventRecordsForMap(year>=1600?seventeenthEventsForWindow(year):atlas.events,focusedEventId,year);
  for(const e of displayEvents){
   if(!occurredByYear(e,year))continue;
   if(!Number.isFinite(e.lat)||!Number.isFinite(e.lng))continue;
   if(!$('toggleEvents').checked&&e.id!==focusedEventId)continue;
   if(e.category==='status'&&e.id!==focusedEventId)continue;
   if(e.category==='claim'&&!$('toggleClaims').checked&&e.id!==focusedEventId)continue;
   shown.push({item:e,type:'event',lat:e.lat,lng:e.lng});
  }
 }
 if($('toggleKingdom').checked&&year>=1500&&map.getZoom()>=6){
  for(const q of atlas.places||[]){
   if(q.render_as_event_only||q.render_as_control_core_only)continue;
   const activeMilitaryCore=$('toggleControlAreas').checked&&((year>=1540&&militaryControlPoints?.features?.some(f=>f.properties?.stable_id===q.id&&year>=f.properties.year_end_start&&year<=f.properties.year_end_stop))||(year>=1550&&seventhControlSites?.features?.some(f=>f.properties?.stable_id===q.id&&year>=f.properties.start_year&&year<=f.properties.end_year)));
   const alreadyDrawnAsArea=Boolean(activeMilitaryCore)||footprintEnabledFor(q.id)||($('togglePoliticalRelations').checked&&politicalRelationAreas?.features?.some(f=>f.properties?.source_place_id===q.id&&year>=f.properties.start_year&&year<=f.properties.observed_through_year))||($('toggleControlAreas').checked&&frenchCityAreas?.features?.some(f=>f.properties?.source_place_id===q.id&&year>=f.properties.start_year&&year<=f.properties.observed_through_year));
   if(alreadyDrawnAsArea)continue;
   const start=q.start_year??1500;
   if(year<start||(q.end_year!=null&&year>q.end_year)||(q.observed_through_year!=null&&year>q.observed_through_year))continue;
   shown.push({item:{...q,significance:{level:2}},type:'place',lat:q.lat,lng:q.lng});
  }
 }
 // Aggregate by screen distance, without changing the historically stored coordinates.
 // At world scale 17C accumulated events form a dense Atlantic icon wall.
 // Merge within a slightly larger SCREEN radius; do not alter source coordinates.
 const clusterRadius=densityPolicy?.radiusForZoom(map.getZoom())??32;
 const nearby=[],cells=new Map(),cellSize=clusterRadius;
 // Spatial hashing limits grouping checks to neighboring 32-pixel cells.
 for(const record of shown.sort((a,b)=>levelOf(b.item)-levelOf(a.item)||a.item.id.localeCompare(b.item.id))){
  const point=map.latLngToLayerPoint([record.lat,record.lng]);
  const gx=Math.floor(point.x/cellSize),gy=Math.floor(point.y/cellSize);
  let group=null,earliest=Infinity;
  for(let dx=-1;dx<=1;dx++)for(let dy=-1;dy<=1;dy++)
   for(const g of cells.get((gx+dx)+','+(gy+dy))||[]){
    if(g.order<earliest&&Math.hypot(g.pt.x-point.x,g.pt.y-point.y)<clusterRadius){group=g;earliest=g.order}
   }
  if(!group){
   group={pt:point,latlng:map.layerPointToLatLng(point),items:[],order:nearby.length};
   nearby.push(group);
   const key=gx+','+gy;if(!cells.has(key))cells.set(key,[]);cells.get(key).push(group);
  }
  group.items.push(record);
 }
 // Save hub locations, not stale container pixels: viewport projection happens on expansion.
 clusterObstacles=nearby.map(g=>({latlng:g.latlng,key:g.items.map(x=>x.item.id).sort().join('|')}));
 // QA: source records entering the point renderer must be preserved 1:1
 // in cluster membership, irrespective of historical importance.
 const densityAudit=Object.freeze({
  year,zoom:map.getZoom(),mode:densityMode,
  qualifiedRecords:shown.length,
  groupedRecords:nearby.reduce((sum,g)=>sum+g.items.length,0),
  eligibleKeys:Object.freeze(shown.map(r=>r.type+':'+r.item.id).sort()),
  groupedKeys:Object.freeze(nearby.flatMap(g=>g.items.map(r=>r.type+':'+r.item.id)).sort()),
  hubCount:nearby.length,
  clusterCount:nearby.filter(g=>g.items.length>1).length,
  singletonCount:nearby.filter(g=>g.items.length===1).length,
  unlocatedCurrentEvents:atlas.events.filter(e=>occurredByYear(e,year)&&
   (!Number.isFinite(e.lat)||!Number.isFinite(e.lng))).length
 });
 window.atlasDensityAudit=()=>densityAudit;
 for(const g of nearby){
  if(g.items.length===1){
   const record=g.items[0],item=record.item;
   const d=levelOf(item)===3?30:levelOf(item)===2?27:23;
   const priorYear=year>=1600&&record.type==='event'&&Number(item.year)<year;
   const ico=L.divIcon({className:(item.id===focusedEventId?'atlas-target-marker ':'')+(priorYear?'atlas-event-prior-year':''),
    html:iconHTML(item,record.type==='event'&&isNewEventThisYear(item)),iconSize:[d,d],iconAnchor:[d/2,d/2]});
   L.marker([record.lat,record.lng],{icon:ico,zIndexOffset:500+levelOf(item)*60})
    .bindTooltip(hoverCard(conciseEventTitle(item),item.short_description||item.description,item),{sticky:true,direction:'auto',pane:'eventTooltipPane',className:'atlas-hover',offset:[12,0]})
    .on('click',()=>openDossier(item,record.type)).addTo(groups.cluster);
   continue;
  }
  const important=g.items.some(x=>levelOf(x.item)===3);
  const newCount=g.items.filter(x=>x.type==='event'&&isNewEventThisYear(x.item)).length;
  const containsUncertain=g.items.some(x=>isUncertain(x.item));
  // The aggregation of a new event with a schematic place must retain its
  // dotted uncertainty cue. Mixed hubs are not surveyed historical sites.
  const ico=L.divIcon({className:'',html:'<div class="atlas-aggregate'+(important?' key':'')+(containsUncertain?' atlas-cluster-uncertain':'')+(newCount?' atlas-cluster-new-this-year':'')+(g.items.some(x=>x.item.id===focusedEventId)?' atlas-target-aggregate':'')+'" aria-label="'+g.items.length+'项历史记录'+(newCount?'，其中本年新增'+newCount+'项':'')+(containsUncertain?'':'')+'"><strong>'+g.items.length+'</strong>'+(newCount?'<span class="atlas-cluster-new-count" aria-hidden="true">+'+newCount+'新</span>':'')+'</div>',iconSize:[36,36],iconAnchor:[18,18]});
  L.marker(g.latlng,{icon:ico,zIndexOffset:950})
   // No hover flyouts: only a deliberate click expands a small group.
   .on('click',()=>expandCluster(g,true))
   .addTo(groups.cluster);
 }
 if(atlas.candidates&&year<=1499&&$('toggleCandidates').checked){
  for(const c of atlas.candidates){
   const ico=L.divIcon({className:'',html:'<div class="candidate-pin"></div>',iconSize:[16,16],iconAnchor:[8,8]});
   L.marker([c.lat,c.lng],{icon:ico})
    .bindTooltip(hoverCard(c.name,c.note),{direction:'auto',pane:'eventTooltipPane',className:'atlas-hover',offset:[12,0]})
    .on('click',()=>openDossier(c,'candidate')).addTo(groups.candidate);
  }
  if($('toggleClaims').checked){
   L.circleMarker([48.8,-57.2],{radius:23,color:mapTint('charter'),weight:2,dashArray:'4 5',fill:false})
    .bindTooltip(hoverCard('1497年王室声索','卡博特远航后产生的英王海外权利主张。'),{className:'atlas-hover'})
    .on('click',()=>openDossier(atlas.events.find(e=>e.id==='landfall-1497'),'event')).addTo(groups.claim);
  }
 }
 // The circumnavigation is one continuous, separately sourced 1577–1580 voyage.
 // Preserve all published episode records but avoid drawing their four older,
 // disconnected Pacific/Chile direction links twice when the new itinerary loads.
 const mapRoutes=publicMapRoutesAtYear(year,atlas,eventWindowMode17c);
 const routeHits=new Map();
 for(const r of mapRoutes){
  if(!$('toggleRoutes').checked)continue;
  const coastal=r.route_kind==='coastal-commercial-reference-schematic';
  const humanTransport=r.route_kind==='schematic-human-transport-sea-corridor'||r.route_kind==='schematic-forced-person-transport';
  const schematic=r.route_kind==='documented-endpoints-connection'||/schematic/.test(String(r.route_kind||''));
  const baseColor=mapTint(humanTransport?'coercive_policy':coastal?'trade_influence':'neutral');
  const routeSmooth=(r.travel_mode==='sea'||r.travel_mode==='mixed'||r.crosses_antimeridian===true)?0:1;
  const style={renderer:voyageRenderer,pane:'voyagePane',smoothFactor:routeSmooth,
   color:baseColor,weight:coastal?4.4:schematic?2.2:2.7,
   dashArray:coastal?'2 11':schematic?'3 10':'8 9',opacity:coastal?.7:.92,
   className:coastal?'atlas-merchant-coastline':'atlas-voyage-schematic'};
  const routeGeometry=r.voyage_id==='drake-circumnavigation-1577-1580'
   ? window.AtlasVoyageGeometry.routeGeometryForWorldWrap(r)
   : window.AtlasVoyageGeometry.routeGeometryForDisplay(r);
   // A faint unbroken foundation joins historical endpoints without implying GPS.
   if(schematic&&!r.dash_only)L.polyline(routeGeometry,{renderer:voyageRenderer,pane:'voyagePane',smoothFactor:routeSmooth,
    color:baseColor,weight:2.4,opacity:.48,interactive:false,
    className:'atlas-voyage-continuity'}).addTo(groups.routes);
  const line=L.polyline(routeGeometry,{...style,interactive:false});
  line.on('add',()=>line.getElement()?.setAttribute('data-route-visual-id',r.id));
  line.addTo(groups.routes);
  // Historical territory polygons cannot intercept this upper SVG hit stroke.
  const hitLine=L.polyline(routeGeometry,{renderer:voyageRenderer,pane:'voyagePane',smoothFactor:routeSmooth,
   color:baseColor,weight:22,opacity:.025,interactive:true,bubblingMouseEvents:false,
   className:'atlas-voyage-hit'})
   .bindTooltip(hoverCard(isLR02Period(r)?routeReaderTitle(r):r.route_scope==='long-running'?(year+'年 · '+readerCopy.routeTitle(r.name,r.id)):year>=1600?(Number(r.start_year??r.year)+'年 · '+readerCopy.routeTitle(r.name,r.id)):readerCopy.routeTitle(r.name,r.id),isLR02Period(r)?LR02_READER_STAGE:readerCopy.routeNarrative(r),null,true),{sticky:true,direction:'auto',pane:'eventTooltipPane',className:'atlas-hover',offset:[12,0]})
   .on('mouseover',()=>line.setStyle({weight:coastal?5.6:schematic?3.2:4}))
   .on('mouseout',()=>line.setStyle({weight:style.weight}))
   .on('click',e=>{
     const event=e.originalEvent;
     if(event)L.DomEvent.stopPropagation(event);
     // Two reviewed pairs of independent archival records share nearly identical segments.
     // Only offer the existing collection UI when the real pointer hits both
     // rendered strokes. Keep their source geometries, styles and direct
     // selection on the non-overlapping portions unchanged.
     const pair=[
      ['ch9-Essex-1574-Tyrone-Lifford','uls1574-essex-tyrone-lifford-scorch-direction'],
      ['ch9-Essex-1575-Carrick-Rathlin','uls1575-drake-carrickfergus-rathlin-assault'],
      ['LR01','LR02']
     ].find(ids=>ids.includes(r.id));
     const otherId=pair?.find(id=>id!==r.id);
     const other=otherId&&routeHits.get(otherId)?.getElement();
     const matrix=other?.isConnected&&other.getScreenCTM();
     const point=event&&matrix&&other.ownerSVGElement.createSVGPoint();
     if(point){point.x=event.clientX;point.y=event.clientY;}
     if(point&&other.isPointInStroke(point.matrixTransform(matrix.inverse()))){
      const alternate=mapRoutes.find(item=>item.id===otherId);
      if(alternate){
       stopPlay();cancelMapFocus(true);selected='';selectedItemYear=null;
       openCollection([r,alternate].map(item=>({item,type:'route'})),'重叠路线 · 选择历史档案');
       return;
      }
     }
     openDossier(r,'route');
    });
  hitLine.on('add',()=>hitLine.getElement()?.setAttribute('data-route-id',r.id));
  hitLine.addTo(groups.routes);
   routeHits.set(r.id,hitLine);
  if(r.route_scope==='long-running'){
   const ends=[r.segments[0][0],r.segments.at(-1).at(-1)];
   ends.forEach((position,i)=>{
    const cue=L.circleMarker(position,{renderer:voyageRenderer,pane:'voyagePane',radius:5,color:baseColor,weight:1.5,opacity:.92,fill:true,fillColor:baseColor,fillOpacity:.16,bubblingMouseEvents:false,interactive:true});
    cue.on('add',()=>{const el=cue.getElement();el?.setAttribute('data-long-route-endpoint',r.id);el?.setAttribute('data-endpoint-index',String(i));});
    cue.bindTooltip(hoverCard(r.endpoint_labels[i]+' · '+routeReaderTitle(r),isLR02Period(r)?LR02_READER_STAGE:'长期殖民航线',null,true),{sticky:true,direction:'auto',pane:'eventTooltipPane',className:'atlas-hover',offset:[12,0]});
    cue.on('click',e=>{
     if(e.originalEvent)L.DomEvent.stopPropagation(e.originalEvent);
     // LR01's registered regional coordinate differs by .25°, but its original
     // drawn eastern segment endpoint is identical to LR02's. Do not move either
     // geometry: reuse the existing overlap collection only at a coincident cue.
     if(r.id==='LR01'||r.id==='LR02'){
      const alternate=mapRoutes.find(q=>q.id===(r.id==='LR01'?'LR02':'LR01'));
      if(alternate){
       const alternateEnds=[alternate.segments[0][0],alternate.segments.at(-1).at(-1)];
       if(alternateEnds.some(q=>q[0]===position[0]&&q[1]===position[1])){
        stopPlay();cancelMapFocus(true);selected='';selectedItemYear=null;
        openCollection([r,alternate].map(item=>({item,type:'route'})),'重叠路线 · 选择历史档案');return;
       }
      }
     }
     openDossier(r,'route');
    });
    cue.addTo(groups.routes);
   });
  }
 }
 updateVisibility();
 // Expand a dense group so the exact target glyph, not only the hub, is highlighted.
 const targetGroup=focusedEventId&&nearby.find(g=>g.items.some(x=>x.item.id===focusedEventId));
 if(targetGroup&&targetGroup.items.length>1&&targetGroup.items.length<=8&&map.getZoom()>4)
  expandCluster(targetGroup,true);
}
function ensureTerritorialPatterns(){
 // Geographic polygons are rendered with SVG so political classification can use true hatching.
 const root=territoryRenderer._container;
 if(!root||!root.ownerDocument||root.querySelector('#atlas-hatch-manx'))return;
 const ns='http://www.w3.org/2000/svg',doc=root.ownerDocument;
 let defs=root.querySelector('defs');
 if(!defs){defs=doc.createElementNS(ns,'defs');root.insertBefore(defs,root.firstChild)}
 for(const [id,color,cross] of [
  ['atlas-hatch-manx',mapTint('local_governance'),true],
  ['atlas-hatch-crown',mapTint('diplomacy'),false]
 ]){
  const pattern=doc.createElementNS(ns,'pattern');
  for(const [k,v] of Object.entries({id,width:'10',height:'10',patternUnits:'userSpaceOnUse'}))pattern.setAttribute(k,v);
  const bg=doc.createElementNS(ns,'rect');bg.setAttribute('width','10');bg.setAttribute('height','10');
  bg.setAttribute('fill',color);bg.setAttribute('fill-opacity','.27');pattern.appendChild(bg);
  const l=doc.createElementNS(ns,'path');l.setAttribute('d','M-2 10 L10 -2 M4 12 L12 4');
  l.setAttribute('stroke',color);l.setAttribute('stroke-width','1.7');l.setAttribute('opacity','.86');
  pattern.appendChild(l);
  if(cross){const c=doc.createElementNS(ns,'path');c.setAttribute('d','M-2 -2 L12 12');
   c.setAttribute('stroke',color);c.setAttribute('stroke-width','1.2');c.setAttribute('opacity','.68');pattern.appendChild(c)}
  defs.appendChild(pattern);
 }
}
function footprintEnabledFor(placeId){
 if(!$('toggleTerritorialFootprints').checked||!territorialFootprints)return false;
 return territorialFootprints.features.some(f=>f.properties?.source_place_id===placeId
 &&year>=f.properties.start_year&&year<=f.properties.observed_through_year
 &&(f.properties.display_group==='control'?$('toggleControlAreas').checked:
   f.properties.display_group==='political'?$('togglePoliticalRelations').checked:$('toggleHypotheses').checked));
}
// Source-backed 17C *place-level* military/economic influence cues; a screen
// halo is never a measured battlefield, trading zone, colony or historical boundary.
// Research polygons and relationship segments only: NO sovereign boundary,
// measured march, ocean track, province-wide eviction or territorial area.
// Let readers inspect competing documentary claims under the same map coordinate.
// This tests point-in-polygon for an *illustrative* envelope only: not real territorial ownership.
function seventeenthClaimContainsPoint(feature,lng,lat){
 const ring=feature.geometry?.coordinates?.[0];
 if(!ring||ring.length<4||!Number.isFinite(lng)||!Number.isFinite(lat))return false;
 let inside=false;
 for(let i=0,j=ring.length-1;i<ring.length;j=i++){
  const [xi,yi]=ring[i],[xj,yj]=ring[j];
  // Include a click exactly on a schematic edge so its own dossier stays navigable.
  const cross=(lng-xi)*(yj-yi)-(lat-yi)*(xj-xi);
  if(Math.abs(cross)<1e-9&&lng>=Math.min(xi,xj)&&lng<=Math.max(xi,xj)
      &&lat>=Math.min(yi,yj)&&lat<=Math.max(yi,yj))return true;
  if((yi>lat)!==(yj>lat)&&lng<(xj-xi)*(lat-yi)/(yj-yi)+xi)inside=!inside;
 }
 return inside;
}
function seventeenthClaimsAtPoint(lng,lat,atYear=year){
 if(!seventeenthColonialClaims||!Number.isFinite(lng)||!Number.isFinite(lat))return [];
 return seventeenthColonialClaims.features.filter(f=>
  atYear>=f.properties.start_year&&atYear<=f.properties.end_year
  &&!(typeof seventeenth5aiRealGeometry!=='undefined'&&seventeenth5aiRealGeometry?.metadata?.unique_original_source_ids||[]).includes(f.id)
  &&seventeenthClaimContainsPoint(f,lng,lat));
}
// The catalogue is a dependable alternative when tiny, crowded, or dashed-only areas
// cannot be hit with a mouse; every archival envelope remains accessible by year.
function openSeventeenthClaimDirectory(){
 if(!seventeenthColonialClaims||year<1600||year>1699)return;
 const active=seventeenthColonialClaims.features.filter(f=>
  year>=f.properties.start_year&&year<=f.properties.end_year)
  .sort((a,b)=>a.properties.name.localeCompare(b.properties.name,'zh'));
 const huge=active.filter(f=>f.properties.map_presentation==='optional_maximal_paper_claim').length;
 const groups=[
  {id:'governance',title:'殖民行政与争夺',items:active.filter(f=>['administrative','conquest'].includes(f.properties.display_class))},
  {id:'charters',title:'王室与领主土地特许',items:active.filter(f=>f.properties.display_class==='charter'&&f.properties.map_presentation!=='optional_maximal_paper_claim')},
  {id:'companies',title:'公司商馆与海岸堡垒',items:active.filter(f=>f.properties.display_class==='company'&&f.properties.map_presentation!=='optional_maximal_paper_claim')},
  {id:'islands',title:'岛屿殖民与群岛声索',items:active.filter(f=>f.properties.display_class==='island')},
  {id:'paper',title:'仅纸面巨型声索 · 默认不着色',items:active.filter(f=>f.properties.map_presentation==='optional_maximal_paper_claim')}
 ];
 const buttons=items=>items.map(f=>{
  const i=active.indexOf(f),p=f.properties;
  return '<button type="button" class="zone-record-link atlas-colony-directory-item" data-colonial-directory="'+i+'">'+
   '<strong>'+escapeHTML(conciseRegionTitle(p.name))+'</strong>'+
   '<small>'+escapeHTML(p.start_year+'—'+p.end_year+'年 · '+readerCopy.label(p.label_type||'历史区域'))+'</small></button>';
 }).join('');
 $('dossierBody').innerHTML='<div class="dossier-kicker">17世纪地图 · '+year+'年</div>'+
  '<h2>本年殖民区域与原始声索</h2>'+
  '<p>本年'+active.length+'处区域 · '+huge+'处大型纸面声索</p>'+
  '<div class="atlas-directory-filter"><label for="claimDirectorySearch">检索本年区域与史料</label>'+
   '<input id="claimDirectorySearch" type="search" placeholder="输入地区、殖民公司或地名" autocomplete="off">'+
   '<span id="claimDirectoryStatus" role="status" aria-live="polite">'+active.length+'个区域</span></div>'+
  '<div class="atlas-colony-directory">'+groups.filter(g=>g.items.length).map(g=>
   '<details class="atlas-colony-directory-group" data-directory-group="'+g.id+'" open>'+
   '<summary>'+escapeHTML(g.title)+' <span>('+g.items.length+')</span></summary>'+
   '<div class="zone-related">'+buttons(g.items)+'</div></details>').join('')+'</div>';
 openPanel('dossier');
 $('dossierBody').querySelectorAll('[data-colonial-directory]').forEach(btn=>
  btn.addEventListener('click',()=>openTerritoryDossier(active[Number(btn.dataset.colonialDirectory)],'seventeenth-claim')));
 const search=$('dossierBody').querySelector('#claimDirectorySearch');
 search.addEventListener('input',()=>{
  const term=search.value.trim().toLocaleLowerCase();
  let found=0;
  $('dossierBody').querySelectorAll('[data-colonial-directory]').forEach(btn=>{
   const f=active[Number(btn.dataset.colonialDirectory)],p=f.properties;
   const corpus=[p.name,p.label_type,p.description,p.start_year,p.end_year].join(' ').toLocaleLowerCase();
   const matched=!term||corpus.includes(term);
   btn.hidden=!matched;
   if(matched)found++;
  });
  $('dossierBody').querySelectorAll('[data-directory-group]').forEach(group=>{
   const any=!!group.querySelector('[data-colonial-directory]:not([hidden])');
   group.hidden=!any;
   if(term&&any)group.open=true;
  });
  $('dossierBody').querySelector('#claimDirectoryStatus').textContent='匹配'+found+' / '+active.length+'个区域';
 });
}
function renderSeventeenthColonialClaims(){
 groups.colonialClaims.clearLayers();
 if(year<1600||!seventeenthColonialClaims||!$('toggleTerritorialFootprints').checked||!$('toggleControlAreas').checked)return;
 // Render broadest documentary envelopes first so smaller colonial sites remain visible/clickable.
 // This angular bounding-span is ONLY a draw-order proxy; it is not land area or an occupation metric.
 const displaySpan=f=>{
  const ring=f.geometry?.coordinates?.[0]||[],xs=ring.map(p=>p[0]),ys=ring.map(p=>p[1]);
  return xs.length?(Math.max(...xs)-Math.min(...xs))*(Math.max(...ys)-Math.min(...ys)):0;
 };
 const locallyMapped=new Set(seventeenth5aiRealGeometry?.metadata?.unique_original_source_ids||[]);
 const selected=seventeenthColonialClaims.features
  .filter(f=>year>=f.properties.start_year&&year<=f.properties.end_year&&!locallyMapped.has(f.id)
   &&(f.properties.map_presentation!=='optional_maximal_paper_claim'||$('showMaximalPaperCharters').checked))
  .sort((a,b)=>displaySpan(b)-displaySpan(a));
 // Point-only replacements still need their own reference geometry.
 const claimTint=p=>mapTint(p.map_presentation==='optional_maximal_paper_claim'?'charter':p.display_class==='company'&&/港岛管辖|堡垒据点|商馆／堡垒/.test(p.label_type||'')?'administration':p.display_class);
 const claimKinds=new Map(seventeenthColonialClaims.features.map(f=>[f.id,claimTint(f.properties)]));
 const inheritedTint=f=>claimKinds.get(f.properties.supersedes_visual_reference)||mapTint('neutral');
 L.geoJSON({type:'FeatureCollection',features:selected},{
  pane:'seventeenthColonialClaimsPane',renderer:seventeenthColonialClaimsRenderer,
  style:f=>{
   const p=f.properties||{},shade=claimTint(p);
   const maxPaper=p.map_presentation==='optional_maximal_paper_claim';
   const detailed=$('showDetailedClaimBoundaries').checked;
   // Overview mode avoids visually compounding uncertain paper claims into "more control".
   return {pane:'seventeenthColonialClaimsPane',color:shade,
    weight:maxPaper?1.7:detailed?2.15:.85,
    opacity:maxPaper?.69:detailed?.83:.22,
    dashArray:maxPaper?'4 10':detailed?'8 7':'3 9',lineCap:'round',
    fill:!maxPaper,fillColor:shade,
    fillOpacity:maxPaper?0:detailed?(p.display_class==='island'?.19:p.display_class==='conquest'?.17:.12):.055,
    bubblingMouseEvents:false,className:'atlas-17c-expansive-claim'+(maxPaper?' atlas-17c-paper-only':'')};
  },
  onEachFeature:(feature,layer)=>{
   const p=feature.properties||{};
   layer.bindTooltip('<strong>'+escapeHTML(conciseRegionTitle(p.name))+'</strong><div class="atlas-hover-summary">'+
    escapeHTML(readerCopy.label(p.label_type||'纸面声索')+' · 点击查看史料')+'</div>',
    {sticky:true,direction:'auto',pane:'eventTooltipPane',className:'atlas-hover',offset:[12,0]});
   const base={weight:layer.options.weight,opacity:layer.options.opacity,
    dashArray:layer.options.dashArray,fillOpacity:layer.options.fillOpacity};
   layer.on('mouseover',()=>layer.setStyle({weight:2.8,opacity:1,dashArray:'6 6',
    fillOpacity:feature.properties.map_presentation==='optional_maximal_paper_claim'?0:.14}));
   layer.on('mouseout',()=>layer.setStyle(base));
   layer.on('click',event=>{
    if(event.originalEvent)L.DomEvent.stopPropagation(event.originalEvent);
    openTerritoryDossier(feature,'seventeenth-claim',event.latlng);
   });
  }
 }).addTo(groups.colonialClaims);


 // 5AJ: dated, source-linked reference context for point-only replacements.
 // Original editor envelopes: outline only, never area or measured control.
 const pointOnlyClaimIds=new Set((seventeenth5aiRealGeometry?.features||[])
  .filter(f=>f.geometry?.type==='Point'&&
   f.properties?.supersedes_visual_reference?.startsWith('claim-'))
  .map(f=>f.properties.supersedes_visual_reference));
 const contextClaims=seventeenthColonialClaims.features.filter(f=>
  pointOnlyClaimIds.has(f.id)&&year>=f.properties.start_year&&year<=f.properties.end_year&&
  f.properties.source_urls?.length);
 if(contextClaims.length)L.geoJSON({type:'FeatureCollection',features:contextClaims},{
  pane:'seventeenthColonialClaimsPane',renderer:seventeenthColonialClaimsRenderer,
  style:f=>({pane:'seventeenthColonialClaimsPane',color:claimTint(f.properties),
   weight:1.5,opacity:.54,dashArray:'2 10',lineCap:'round',
   fill:false,fillOpacity:0,bubblingMouseEvents:false,
   className:'atlas-17c-5aj-reference-outline atlas-17c-5aj-claim-outline'}),
  onEachFeature:(f,layer)=>{
   layer.bindTooltip('<strong>'+escapeHTML(conciseRegionTitle(f.properties.name))+'</strong>',
    {sticky:true,direction:'auto',pane:'eventTooltipPane',className:'atlas-hover',offset:[12,0]});
   layer.on('click',ev=>{if(ev.originalEvent)L.DomEvent.stopPropagation(ev.originalEvent);
    openTerritoryDossier(f,'seventeenth-claim',ev.latlng)});
  }
 }).addTo(groups.colonialClaims);

 // 5AI: Natural Earth physical coastlines and separately sourced historic place points
 // replace visual *references* only. All original charter/legal dossiers remain in the archive.
 const sourcePlaces=(seventeenth5aiRealGeometry?.features||[]).filter(f=>
  f.properties.supersedes_visual_reference.startsWith('claim-')&&
  year>=f.properties.start_year&&year<=f.properties.end_year);
 if(sourcePlaces.length){
  L.geoJSON({type:'FeatureCollection',features:sourcePlaces},{
   pane:'seventeenthColonialClaimsPane',renderer:seventeenthColonialClaimsRenderer,
   style:f=>f.geometry.type==='Polygon'?({pane:'seventeenthColonialClaimsPane',color:inheritedTint(f),weight:2.1,opacity:.92,
    dashArray:'6 6',lineCap:'round',fill:false,fillOpacity:0,
    bubblingMouseEvents:false,className:'atlas-17c-5ai-physical-island atlas-17c-5ai-id-'+f.id.toLowerCase()}):
    ({pane:'seventeenthColonialClaimsPane',radius:7.3,color:inheritedTint(f),weight:1.8,
     opacity:.98,dashArray:'3 4',fill:true,fillColor:inheritedTint(f),fillOpacity:.28,
     bubblingMouseEvents:false,className:'atlas-17c-5ai-localized-point atlas-17c-5ai-id-'+f.id.toLowerCase()}),
   pointToLayer:(f,latlng)=>L.circleMarker(latlng,{
    pane:'seventeenthColonialClaimsPane',renderer:seventeenthColonialClaimsRenderer,
    radius:7.3,color:inheritedTint(f),weight:1.8,dashArray:'3 4',opacity:.98,
    fill:true,fillColor:inheritedTint(f),fillOpacity:.28,bubblingMouseEvents:false,
    className:'atlas-17c-5ai-localized-point atlas-17c-5ai-id-'+f.id.toLowerCase()}),
   onEachFeature:(f,layer)=>{
    const p=f.properties;
    layer.bindTooltip('<strong>'+escapeHTML(p.name)+'</strong><div class="atlas-hover-summary">'+
     escapeHTML(p.start_year+'—'+p.end_year+'年 · '+(f.geometry.type==='Polygon'?'岛屿海岸':'历史地点'))+'</div>',
     {sticky:true,direction:'auto',pane:'eventTooltipPane',className:'atlas-hover',offset:[12,0]});
    layer.on('click',event=>{if(event.originalEvent)L.DomEvent.stopPropagation(event.originalEvent);
     openTerritoryDossier(f,'seventeenth-claim')});
   }
  }).addTo(groups.colonialClaims);
 }
}
function renderSeventeenthRegionalStudies(){
 groups.seventeenthStudies.clearLayers();
 if(year<1600||!seventeenthRegionalStudies||!$('toggleTerritorialFootprints').checked)return;
 const locallyMapped=new Set(seventeenth5aiRealGeometry?.metadata?.unique_original_source_ids||[]);
 const selected=seventeenthRegionalStudies.features.filter(f=>{
  const p=f.properties||{};
  if(year<p.start_year||year>p.end_year||locallyMapped.has(f.id))return false;
  // This commercial relationship has no attested 1610 voyage geometry; retain its source record.
  if(f.id==='17c-eic-surat-bantam-textiles-commercial-market-1610')return false;
  if(p.display_kind==='economic_network')return $('togglePoliticalRelations').checked;
  return $('toggleControlAreas').checked;
 });
 // Do not return early when the old research rectangles are all replaced by dated points.
 // Shared historical category colors.
 const overlay=L.geoJSON({type:'FeatureCollection',features:selected},{
  pane:'seventeenthStudiesPane',renderer:seventeenthStudiesRenderer,
  style:f=>{
   const p=f.properties||{},isPolygon=f.geometry?.type==='Polygon';
   const c=mapTint(p.display_kind);
   return {pane:'seventeenthStudiesPane',color:c,weight:isPolygon?2.8:2.5,
    opacity:.88,dashArray:isPolygon?'7 6':'6 7',lineCap:'round',
    fill:isPolygon,fillColor:c,fillOpacity:isPolygon?.085:0,
    className:isPolygon?'atlas-17c-regional-area atlas-17c-'+p.display_kind.replaceAll('_','-'):
     'atlas-17c-regional-link atlas-17c-'+p.display_kind.replaceAll('_','-'),
    bubblingMouseEvents:false};
  },
  onEachFeature:(f,layer)=>{
   const p=f.properties||{},isPolygon=f.geometry?.type==='Polygon';
   const prefix=isPolygon?'地区记录':'关联行动';
   layer.bindTooltip('<strong>'+escapeHTML(p.name)+'</strong><div class="atlas-hover-summary">'+
    escapeHTML(readerCopy.label(prefix+' · '+(p.label_type||'地区记录')))+'</div>',
    {sticky:true,direction:'auto',pane:'eventTooltipPane',className:'atlas-hover',offset:[12,0]});
   layer.on('click',ev=>{
    if(ev.originalEvent)L.DomEvent.stopPropagation(ev.originalEvent);
    openTerritoryDossier(f,'seventeenth-reference');
   });
  }
 });
 overlay.addTo(groups.seventeenthStudies);


 // 5AJ: point-only study upgrades keep a nonmetric, dashed context outline.
 // Event points remain visible and clickable on top.
 const pointOnlyStudyIds=new Set((seventeenth5aiRealGeometry?.features||[])
  .filter(f=>f.geometry?.type==='Point'&&
   f.properties?.supersedes_visual_reference?.startsWith('17c-'))
  .map(f=>f.properties.supersedes_visual_reference));
 const contextStudies=seventeenthRegionalStudies.features.filter(f=>{
  const p=f.properties||{};
  if(!pointOnlyStudyIds.has(f.id)||f.geometry?.type!=='Polygon'||
     year<p.start_year||year>p.end_year||!p.source_urls?.length)return false;
  return p.display_kind==='economic_network'?
   $('togglePoliticalRelations').checked:$('toggleControlAreas').checked;
 });
 if(contextStudies.length)L.geoJSON({type:'FeatureCollection',features:contextStudies},{
  pane:'seventeenthStudiesPane',renderer:seventeenthStudiesRenderer,
  style:f=>({pane:'seventeenthStudiesPane',
   color:mapTint(f.properties.display_kind),
   weight:1.5,opacity:.55,dashArray:'2 10',lineCap:'round',
   fill:false,fillOpacity:0,bubblingMouseEvents:false,
   className:'atlas-17c-5aj-reference-outline atlas-17c-5aj-study-outline'}),
  onEachFeature:(f,layer)=>{
   layer.bindTooltip('<strong>'+escapeHTML(f.properties.name)+'</strong>',
    {sticky:true,direction:'auto',pane:'eventTooltipPane',className:'atlas-hover',offset:[12,0]});
   layer.on('click',ev=>{if(ev.originalEvent)L.DomEvent.stopPropagation(ev.originalEvent);
    openTerritoryDossier(f,'seventeenth-reference')});
  }
 }).addTo(groups.seventeenthStudies);

 // Dated anchor points replace arbitrary reader-only two-site/battle rectangles.
 // The original event evidence and 12 study polygons remain accessible as archival data.
 const studyKinds=new Map(seventeenthRegionalStudies.features.map(f=>[f.id,f.properties.display_kind]));
 const localPlaces=(seventeenth5aiRealGeometry?.features||[]).filter(f=>
  f.properties.supersedes_visual_reference.startsWith('17c-')&&
  year>=f.properties.start_year&&year<=f.properties.end_year&&
  (studyKinds.get(f.properties.supersedes_visual_reference)==='economic_network'
   ?$('togglePoliticalRelations').checked:$('toggleControlAreas').checked));
 if(localPlaces.length)L.geoJSON({type:'FeatureCollection',features:localPlaces},{
  pane:'seventeenthStudiesPane',renderer:seventeenthStudiesRenderer,
  pointToLayer:(f,latlng)=>L.circleMarker(latlng,{pane:'seventeenthStudiesPane',
   renderer:seventeenthStudiesRenderer,radius:7.6,color:mapTint(studyKinds.get(f.properties.supersedes_visual_reference)),weight:1.7,dashArray:'3 4',
   fill:true,fillColor:mapTint(studyKinds.get(f.properties.supersedes_visual_reference)),fillOpacity:.22,bubblingMouseEvents:false,
   className:'atlas-17c-5ai-referenced-event atlas-17c-5ai-id-'+f.id.toLowerCase()}),
  onEachFeature:(f,layer)=>{
   const p=f.properties;
   layer.bindTooltip('<strong>'+escapeHTML(p.name)+'</strong><div class="atlas-hover-summary">'+
    escapeHTML(p.start_year+'年 · 历史行动地点')+'</div>',
    {sticky:true,direction:'auto',pane:'eventTooltipPane',className:'atlas-hover',offset:[12,0]});
   layer.on('click',event=>{if(event.originalEvent)L.DomEvent.stopPropagation(event.originalEvent);
    openTerritoryDossier(f,'seventeenth-reference')});
  }
 }).addTo(groups.seventeenthStudies);
 // At world zoom, historically local research areas may be smaller than a
 // pixel: an optional fixed *SCREEN*-pixel cue preserves visibility, NOT an
 // actual ground distance, occupied area, survey polygon or battle radius.
 if(map.getZoom()<5){
  for(const feature of selected){
   if(feature.geometry.type!=='Polygon')continue;
   const ring=feature.geometry.coordinates[0],box={
    minX:Math.min(...ring.map(p=>p[0])),maxX:Math.max(...ring.map(p=>p[0])),
    minY:Math.min(...ring.map(p=>p[1])),maxY:Math.max(...ring.map(p=>p[1]))};
   const pos=[(box.minY+box.maxY)/2,(box.minX+box.maxX)/2];
   const p=feature.properties,display=p.display_kind,color=mapTint(display);
   const cue=L.circleMarker(pos,{renderer:seventeenthStudiesRenderer,pane:'seventeenthStudiesPane',
    radius:display==='land_dispossession'?20:16,color,weight:2.2,
    dashArray:'4 6',opacity:.85,fill:true,fillColor:color,fillOpacity:.04,
    bubblingMouseEvents:false,className:'atlas-17c-regional-zoom-hint'});
   cue.bindTooltip('<strong>'+escapeHTML(p.name)+'</strong><div class="atlas-hover-summary">点击查看历史</div>',
    {sticky:true,direction:'auto',pane:'eventTooltipPane',className:'atlas-hover',offset:[12,0]});
   cue.on('click',event=>{if(event.originalEvent)L.DomEvent.stopPropagation(event.originalEvent);
    openTerritoryDossier(feature,'seventeenth-reference');});
   cue.addTo(groups.seventeenthStudies);
  }
 }
}

// Eighteenth-century first-map pilot: evidence-led urban/garrison cores only.
// Reuse approved map marker and dossier panels; each circle is SCREEN PX, not a territory polygon.
function renderEighteenthAcadiaControlCores(){
 if(year<1700||year>=1800||!preview18cReady||!eighteenthAcadiaControlCores)return;
 groups.controlAreas.clearLayers();
 if(!$('toggleControlAreas').checked)return;
 for(const f of eighteenthAcadiaControlCores.features){
  const p=f.properties||{};
  if(p.superseded_by||year<p.start_year||year>p.observed_through_year)continue;
  const coords=f.geometry.coordinates;
  const stage=p.year_stages?.find(x=>year>=x.start_year&&year<=x.end_year);
  if(!stage)continue;
  const center=[coords[1],coords[0]];
  const c=mapTint('administration');
  const point=L.circleMarker(center,{pane:'controlAreaPane',radius:8,color:c,weight:2.2,
   fill:true,fillColor:c,fillOpacity:0.65,opacity:0.95,bubblingMouseEvents:false});
  point.bindTooltip('<strong>'+escapeHTML(p.name)+'</strong><div class="atlas-hover-summary">'+
   escapeHTML(stage.role)+'</div>',{
    sticky:true,direction:'auto',pane:'eventTooltipPane',className:'atlas-hover',offset:[12,0]});
  point.on('click',ev=>{
   if(ev.originalEvent)L.DomEvent.stopPropagation(ev.originalEvent);
   selected='';selectedItemYear=null;
   const sources=p.source_urls.map(url=>'<a class="source-link" target="_blank" rel="noopener noreferrer" href="'+
    escapeHTML(url)+'">'+escapeHTML(new URL(url).hostname)+' · 机构史料 ↗</a>').join('');
   $('dossierBody').innerHTML='<div class="dossier-kicker">18世纪史料地图 · '+year+'年 · 军政核心点</div>'+
    '<h2>'+escapeHTML(p.name)+'</h2><p>'+escapeHTML(stage.role)+'</p>'+
    '<p>'+escapeHTML(p.description)+'</p>'+
    
    '<details class="story-sources"><summary>地点与驻防年代来源 · '+p.source_urls.length+'项</summary><div class="source-list">'+sources+'</div></details>';
   openPanel('dossier');
  });
  point.addTo(groups.controlAreas);
 }
}


// 1700 transition and Bengal research site cores: actor-differentiated dashed
// Point references, never measured state polygons or territory area.
function renderEighteenthReviewEvidenceCores(){
 if(!preview18cReady||year<1700||year>=1800||!$('toggleControlAreas').checked)return;
 const visible=[];
 for(const f of continuity1700References?.features||[]){
  if(!f.properties.superseded_by&&year>=f.properties.start_year&&year<=f.properties.end_year)
   visible.push({f,mode:'continuity',text:'驻军或商馆活动'});
 }
 for(const f of eighteenthBengalControlCores?.features||[]){
  const p=f.properties||{};
  const period=(p.periods||[]).find(x=>year>=x.start_year&&year<=x.end_year);
  if(!p.superseded_by&&period)visible.push({f,mode:'bengal',text:period.status});
 }
 for(const f of eighteenthJamaicaMaroonAutonomyCores?.features||[]){
  const p=f.properties||{};
  const period=(p.periods||[]).find(x=>year>=x.start_year&&year<=x.end_year);
  if(period)visible.push({f,mode:'maroon_autonomy',text:period.status});
 }
 for(const {f,mode,text:caption} of visible){
  const p=f.properties||{},c=f.geometry.coordinates;
  const french=/French|法方/.test(p.actor||p.controller||'');
  const color=mapTint(mode==='maroon_autonomy'?'resistance':french?'foreign_occupation':/English Royal African/.test(p.actor||'')?'trade_influence':'administration');
  const circle=L.circleMarker([c[1],c[0]],{pane:'controlAreaPane',radius:7,
   color,weight:2,dashArray:'3 3',fill:true,fillColor:color,fillOpacity:0.15,bubblingMouseEvents:false});
  circle.bindTooltip('<strong>'+escapeHTML(p.name)+'</strong><div class="atlas-hover-summary">'+
   escapeHTML((p.actor||p.controller||'')+' · '+caption)+'</div>',
   {sticky:true,direction:'auto',pane:'eventTooltipPane',className:'atlas-hover',offset:[10,0]});
  circle.on('click',ev=>{
   if(ev.originalEvent)L.DomEvent.stopPropagation(ev.originalEvent);
   selected='';selectedItemYear=null;
   const arr=p.source_urls||[],links=arr.map(u=>'<a class="source-link" target="_blank" rel="noopener noreferrer" href="'+
    escapeHTML(u)+'">'+escapeHTML(new URL(u).hostname)+' · 史料 ↗</a>').join('');
   $('dossierBody').innerHTML='<div class="dossier-kicker">18世纪历史地点 · '+year+'年</div>'+
    '<h2>'+escapeHTML(p.name)+'</h2>'+
    '<p>'+escapeHTML((p.actor||p.controller||'')+' · '+caption)+'</p>'+
    (readerCopy.clean(p.note||'')?'<p>'+escapeHTML(readerCopy.clean(p.note))+'</p>':'')+
    
    '<details class="story-sources"><summary>机构资料 · '+arr.length+'项</summary><div class="source-list">'+links+'</div></details>';
   openPanel('dossier');
  });
  circle.addTo(groups.controlAreas);
 }
}

const modernAtlasCentury=from=>from>=1900?'twentieth':'nineteenth';
 // Explicit candidate-only 20C records are owned by the serial review manifest.
 // Read once; reject a missing/invalid registry rather than expose candidate records.
 let modern20cReviewRegistryPromise;
 function fetchModern20cReviewRegistry(){
  if(!modern20cReviewRegistryPromise)modern20cReviewRegistryPromise=fetch('data/stories/serial/index.json',{cache:'no-store'}).then(r=>{
   if(!r.ok)throw new Error('20C review registry missing');
   return r.json();
  }).then(reg=>{
   if(reg.schema!=='atlas-serial-stories-v1'||!Array.isArray(reg.topics)||reg.topics.some(t=>t.review_entry_required===true&&
    ['review_event_ids','review_feature_ids','review_route_ids'].some(k=>!Array.isArray(t[k])||t[k].some(id=>typeof id!=='string'))))throw new Error('20C review registry invalid');
   return reg;
  });
  return modern20cReviewRegistryPromise;
 }
 function modern20cReviewGate(from,registry){
  const eventIds=new Set(),featureIds=new Set(),routeIds=new Set();
  if(from<1900||reviewParams.get('review20c')==='1')return {eventIds,featureIds,routeIds};
  const approvedEvents=new Set(),approvedFeatures=new Set(),approvedRoutes=new Set();
  for(const t of registry.topics){
   if((t.status==='published'&&t.publication_review==='approved')||(t.public_preview===true&&t.id.startsWith('E20-')&&t.status==='editorial_review'&&t.publication_review==='not_submitted')){
    // A public draft exposes only its own candidate events; reused references
    // must independently be visible through their original owner.
    const visibleEvents=t.status==='published'?t.event_ids:t.review_event_ids;
    for(const id of visibleEvents||[])approvedEvents.add(id);
    for(const id of t.review_feature_ids||[])approvedFeatures.add(id);
    for(const id of t.review_route_ids||[])approvedRoutes.add(id);
   }else if(t.review_entry_required===true){
    for(const id of t.review_event_ids)eventIds.add(id);
    for(const id of t.review_feature_ids)featureIds.add(id);
    for(const id of t.review_route_ids)routeIds.add(id);
   }
  }
  // Shared ownership: one approved story may release its referenced events and
  // explicitly owned map features while another story is still in review.
  for(const id of approvedEvents)eventIds.delete(id);
  for(const id of approvedFeatures)featureIds.delete(id);
  for(const id of approvedRoutes)routeIds.delete(id);
  return {eventIds,featureIds,routeIds};
 }
async function fetchModernAtlas(from,end){
 const [chronology,spatial]=await Promise.all([
  fetch(`data/stories/serial/chronology-${from}-${end}.json`,{cache:'no-store'}),
  fetch(`data/${modernAtlasCentury(from)}-century-spatial-${from}-${end}.geojson`,{cache:'no-store'})
 ]);
 if(!chronology.ok||!spatial.ok)throw new Error('Modern chronology or map missing');
 return Promise.all([chronology.json(),spatial.json(),from>=1900?fetchModern20cReviewRegistry():null]);
}
function loadModernAtlas(from,end,status,[data,geo,registry]){
 const sourceIds=new Set(data.sources?.map(s=>s.id));
 const eventIds=new Set(data.events?.map(e=>e.id));
 const earlierEventIds=new Set([...serialPreviewByDecade.entries()]
  .filter(([decade])=>decade>=1800&&decade<from)
  .flatMap(([,chapter])=>chapter.events.map(event=>event.id)));
 const cited=row=>row.source_ids?.length&&row.source_ids.every(id=>sourceIds.has(id));
 const inPeriod=y=>Number.isInteger(y)&&y>=from&&y<=end;
 const validGeometry=f=>{
  const {type,coordinates}=f.geometry||{};
  if(type==='Point'||type==='Polygon')return true;
  return type==='LineString'&&f.properties?.dash_only===true&&Array.isArray(coordinates)&&coordinates.length>=2&&
   coordinates.every(p=>Array.isArray(p)&&p.length===2&&p.every(Number.isFinite)&&Math.abs(p[0])<=180&&Math.abs(p[1])<=90);
 };
 if(data.schema!==(from>=1900?'atlas-20c-chronology-v1':'atlas-19c-chronology-v1')||data.editorial_status!==status||
    data.period?.from!==from||data.period?.to!==end||!data.events.length||eventIds.size!==data.events.length||
    data.events.some(e=>!inPeriod(e.year)||!cited(e)||
     (e.lat===null?e.lng!==null:!Number.isFinite(e.lat)||Math.abs(e.lat)>90||!Number.isFinite(e.lng)||Math.abs(e.lng)>180))||
    data.routes.some(r=>!inPeriod(r.year)||!cited(r))||geo.type!=='FeatureCollection'||
    geo.features.some(f=>!validGeometry(f)||
     !cited(f.properties)||!inPeriod(f.properties.start_year)||!inPeriod(f.properties.end_year)||
     f.properties.historical_boundary_confirmed!==false||f.properties.fill_authorized!==false||
     f.properties.area_sqkm!==null||!f.properties.exclude_from_area_aggregation||
     !f.properties.related_event_ids.every(id=>eventIds.has(id)||earlierEventIds.has(id))))
  throw new Error('Modern review failed chronology, source or spatial checks');
 const gate=modern20cReviewGate(from,registry);
 for(let d=from;d<=end;d+=10){
  serialPreviewByDecade.set(d,{
   dataset_id:modernAtlasCentury(d)+'-century-'+d,period:{from:d,to:d+9},editorial_status:status,
   events:data.events.filter(e=>decadeForYear(e.year)===d&&!gate.eventIds.has(e.id)),
   routes:data.routes.filter(r=>decadeForYear(r.year)===d&&!gate.routeIds.has(r.id)),places:[],colonial_polygons:[]
  });
 }
 for(const s of data.sources)sourcesById.set(s.id,s);
 nineteenthSpatial={...geo,features:[...(nineteenthSpatial?.features||[]),...geo.features.filter(f=>!gate.featureIds.has(f.id))]};
 nineteenthAtlasEnd=end;
}
function loadNineteenthTerritorialAreas(data){
 const {metadata,features,sources}=data||{};
 if(data?.type!=='FeatureCollection'||!['atlas-19c-territorial-areas-v1','atlas-20c-territorial-areas-v1'].includes(metadata?.schema)||
    metadata.historical_area_statistics!==false||!features?.length||!sources?.length)
  throw new Error('Nineteenth-century territory dataset is incomplete');
 const firstYear=metadata.schema==='atlas-20c-territorial-areas-v1'?1900:1800;
 const sourceIds=new Set(sources.map(source=>source.id));
 const eventIds=new Set([...serialPreviewByDecade.values()].flatMap(chapter=>chapter.events.map(event=>event.id)));
 const validCoordinate=point=>
  Array.isArray(point)&&point.length===2&&point.every(Number.isFinite)&&
  Math.abs(point[0])<=180&&Math.abs(point[1])<=90;
 const validLine=line=>Array.isArray(line)&&line.length>=2&&line.every(validCoordinate);
 const validRing=ring=>Array.isArray(ring)&&ring.length>=4&&ring.every(validCoordinate)&&
  ring[0][0]===ring.at(-1)[0]&&ring[0][1]===ring.at(-1)[1];
 const validFeature=feature=>{
  const {geometry,properties:p}=feature;
  const polygons=geometry?.type==='Polygon'?[geometry.coordinates]:
   geometry?.type==='MultiPolygon'?geometry.coordinates:[];
  const lines=geometry?.type==='LineString'?[geometry.coordinates]:
   geometry?.type==='MultiLineString'?geometry.coordinates:[];
  const validShape=geometry?.type==='Point'?
   p?.geometry_precision==='named_place_anchor'&&validCoordinate(geometry.coordinates):
   Array.isArray(lines)&&lines.length?
    p?.geometry_precision==='source_backed_historical_line'&&lines.every(validLine):
    polygons.length>0&&polygons.every(polygon=>Array.isArray(polygon)&&polygon.length&&polygon.every(validRing));
  return feature.type==='Feature'&&typeof feature.id==='string'&&p?.stable_id&&p.name&&p.summary_zh&&validShape&&
   [p.start_year,p.end_year].every(y=>Number.isInteger(y)&&y>=firstYear&&y<=firstYear+99)&&p.start_year<=p.end_year&&
   p.historical_boundary_confirmed===false&&p.fill_authorized===false&&p.dash_only===true&&
   p.exclude_from_area_aggregation===true&&p.area_sqkm===null&&p.source_ids?.length&&
   p.source_ids.every(id=>sourceIds.has(id))&&Array.isArray(p.related_event_ids)&&
   p.related_event_ids.every(id=>eventIds.has(id));
 };
 if(sourceIds.size!==sources.length||sources.some(s=>!s.id||!s.label||!s.url?.startsWith('https://')||sourcesById.has(s.id))||
    new Set(features.map(f=>f.id)).size!==features.length||!features.every(validFeature))
  throw new Error('Nineteenth-century territories failed source, date or geometry validation');
 for(const source of sources)sourcesById.set(source.id,source);
 nineteenthSpatial.features=[...features,...nineteenthSpatial.features];
}
// Keep 19C/20C archival named-place anchors on the same local scale; polygons and historical lines stay visible.
const nineteenthSiteMarkers=L.layerGroup();
function syncNineteenthSiteKeyboardStops(){
 // Leaflet retains off-screen SVG paths. Never put those invisible targets in
 // the Tab order just because their historical record is valid at this year.
 if(year<1900||!map.hasLayer(nineteenthSiteMarkers))return;
 const size=map.getSize();
 nineteenthSiteMarkers.eachLayer(layer=>{
  const node=layer.getElement?.();if(!node)return;
  const pt=map.latLngToContainerPoint(layer.getLatLng());
  node.setAttribute('tabindex',pt.x>=0&&pt.y>=0&&pt.x<size.x&&pt.y<size.y?'0':'-1');
 });
}
function syncNineteenthSiteVisibility(){
 const group=groups.nineteenthAreas;
 const local=window.AtlasDensityPolicy?.modeForZoom(map.getZoom())==='local';
 if(local&&year>=1800&&$('toggleTerritorialFootprints').checked){
  group.addLayer(nineteenthSiteMarkers);
  syncNineteenthSiteKeyboardStops();
 }else{
  group.removeLayer(nineteenthSiteMarkers);
 }
}

function renderNineteenthSpatial(){
 const group=groups.nineteenthAreas;
 group.clearLayers();
 nineteenthSiteMarkers.clearLayers();
 if(year<1800||!nineteenthSpatial||!$('toggleTerritorialFootprints').checked)return;
 const localSiteStyle=year<1900;
 // Shared semantic palette, independent of century and boundary certainty.
 for(const feature of nineteenthSpatial.features){
  const p=feature.properties;
  if(year<p.start_year||year>p.end_year)continue;
  const stage=p.year_stages?.find(x=>year>=x.start_year&&year<=x.end_year);
  const color=mapTint(p.display_kind);
  const site=stage?{...feature,properties:{...p,name:stage.title,summary_zh:stage.summary_zh,
   start_year:stage.start_year,end_year:stage.end_year}}:feature;
  if(['Polygon','MultiPolygon'].includes(feature.geometry.type)){
   const layer=L.geoJSON(site,{
    pane:'territoryPane',renderer:territoryRenderer,bubblingMouseEvents:false,
    style:{color,weight:2,dashArray:'7 6',fillColor:color,fillOpacity:year>=1900?.18:.10,className:(year>=1900?'atlas-19c-area atlas-20c-area':'atlas-19c-area')+(mapColors.family(p.display_kind)==='indirect'?' atlas-indirect-modern':'')},
    onEachFeature:(_,shape)=>shape.on('click',e=>{
     if(e.originalEvent)L.DomEvent.stopPropagation(e.originalEvent);
     if(!window.historicOverlapDossier?.openAt?.(e.latlng,'visible-polygon'))openTerritoryDossier(site);
    })
   });
   layer.addTo(group);
   continue;
  }
  if(['LineString','MultiLineString'].includes(feature.geometry.type)){
   const {type,coordinates}=feature.geometry;
   const points=L.GeoJSON.coordsToLatLngs(coordinates,type==='MultiLineString'?1:0);
   const style={pane:'nineteenthBoundaryPane',renderer:nineteenthBoundaryRenderer,color,bubblingMouseEvents:false};
   L.polyline(points,{...style,weight:3,dashArray:'7 6',interactive:false,
    className:'atlas-19c-frontier'}).addTo(group);
   L.polyline(points,{...style,weight:10,opacity:.001,className:'atlas-19c-frontier-hit'})
    .bindTooltip(hoverCard(site.properties.name,site.properties.summary_zh),{
     pane:'eventTooltipPane',className:'atlas-hover',direction:'auto'})
    .on('click',e=>{
     if(e.originalEvent)L.DomEvent.stopPropagation(e.originalEvent);
     openTerritoryDossier(site);
    }).addTo(group);
   continue;
  }
  const [lon,lat]=feature.geometry.coordinates;
  // Fixed-size named-place points are not territorial outlines or event circles.
  // Fill the 20C symbol so the whole painted interior is a usable hit target.
  const openSite=()=>{
   if(p.opens_area_id&&window.historicOverlapDossier?.openAt?.(L.latLng(lat,lon),'site-marker',p.opens_area_id))return;
   openTerritoryDossier(site);
  };
  L.circleMarker([lat,lon],{
   pane:'controlAreaPane',renderer:wartimeRenderer,
   radius:localSiteStyle?(p.opens_area_id?7:5):(p.opens_area_id?8:6),
   weight:1.8,fill:true,fillOpacity:localSiteStyle?.45:.72,
   dashArray:localSiteStyle?'3 3':null,color:stage?.controller==='british'&&['administrative','local_governance'].includes(p.display_kind)?mapTint('administration'):color,
   bubblingMouseEvents:false,className:'atlas-19c-site'+(localSiteStyle?'':' atlas-20c-site')
  }).bindTooltip(hoverCard(site.properties.name,site.properties.summary_zh),{
   pane:'eventTooltipPane',className:'atlas-hover',direction:'auto',offset:[12,0]
  }).on('click',e=>{
   if(e.originalEvent)L.DomEvent.stopPropagation(e.originalEvent);
   openSite();
  }).on('add',function(){
   const node=this.getElement();
   if(!node)return;
   node.dataset.atlasSiteId=feature.id;
   if(!localSiteStyle){
    node.setAttribute('tabindex','-1');
    node.setAttribute('role','button');
    node.setAttribute('aria-label','历史地点：'+site.properties.name);
    node.onkeydown=e=>{
     if(e.key!=='Enter'&&e.key!==' ')return;
     e.preventDefault();e.stopPropagation();
     this.closeTooltip();openSite();focusKeyboardDossier();
    };
   }
  }).addTo(nineteenthSiteMarkers);
 }
 ensureTerritorialPatterns();
 syncNineteenthSiteVisibility();
}

function renderSeventeenthSpatialEvidence(){
 groups.territory.clearLayers();
 if(year<1600||!seventeenthSpatialEvidence||!$('toggleTerritorialFootprints').checked)return;
 for(const f of seventeenthSpatialEvidence.features){
  const p=f.properties||{};
  if(year<p.start_year||year>p.display_through_year)continue;
  // A statute/eviction policy does not automatically stay active during
  // gaps: each dossier and pixel cue must refer to the selected dated episode.
  const episode=p.episodes?.length?p.episodes.find(e=>e.start_year<=year&&year<=e.end_year):null;
  if(p.episodes?.length&&!episode)continue;
  if(p.display_kind==='economic_network'&&!$('togglePoliticalRelations').checked)continue;
  if(p.display_kind!=='economic_network'&&!$('toggleControlAreas').checked)continue;
  if(f.geometry?.type!=='Point')continue;
  const coordinate=f.geometry.coordinates;
  if(!Array.isArray(coordinate)||coordinate.length!==2)continue;
  const evidence=episode?{...f,properties:{...p,start_year:episode.start_year,
   display_through_year:episode.end_year,description:episode.description,
   summary_zh:episode.description,related_event_ids:episode.related_event_ids,
   source_urls:episode.source_urls}}:f;
  const display=p.display_kind;
  // Fixed screen-space radius: NOT meters, colony area, historical cadastral
  // plot, verified battlefront, geographical influence buffer or sovereignty.
  const color=mapTint(display);
  const radius=display==='land_dispossession'?23:
   display==='military_impact'?20:display==='economic_network'?18:18;
  const center=[coordinate[1],coordinate[0]];
  const layer=L.circleMarker(center,{renderer:seventeenthEvidenceRenderer,pane:'seventeenthEvidencePane',
   radius,weight:2.4,color,opacity:.95,dashArray:'5 5',
   fill:true,fillColor:color,fillOpacity:display==='land_dispossession'?.12:.085,
   bubblingMouseEvents:false,
   className:'atlas-17c-evidence-cue atlas-17c-'+display.replaceAll('_','-')});
  const note=episode?episode.description:(p.description||'');
  layer.bindTooltip('<strong>'+escapeHTML(p.name)+'</strong><div class="atlas-hover-summary">'+
   escapeHTML(readerCopy.label(p.label_type))+(readerCopy.clean(note)?' · '+escapeHTML(readerCopy.clean(note)):'')+'</div>',
   {sticky:true,direction:'auto',pane:'eventTooltipPane',className:'atlas-hover',offset:[12,0]});
  layer.on('click',ev=>{if(ev.originalEvent)L.DomEvent.stopPropagation(ev.originalEvent);
   openTerritoryDossier(evidence,'seventeenth-reference')});
  layer.addTo(groups.territory);
 }
}
function renderTerritories(){
 groups.territory.clearLayers();
 if(!territorialFootprints||!$('toggleTerritorialFootprints').checked)return;
 const selected=territorialFootprints.features.filter(f=>{
  const p=f.properties||{};
  if(year<p.start_year||year>p.observed_through_year)return false;
  return p.display_group==='control'?$('toggleControlAreas').checked:
    p.display_group==='political'?$('togglePoliticalRelations').checked:$('toggleHypotheses').checked;
 });
 if(!selected.length)return;
 const geo=L.geoJSON({type:'FeatureCollection',features:selected},{
  renderer:territoryRenderer,pane:'territoryPane',
  style:f=>{
   const p=f.properties,rel=p.relation_type;
   const research=p.display_group==='research';
   const siteEnvelope=p.geometry_role==='attested_settlement_envelope_not_surveyed_border';
   const controller=controllerAtYear(p,year);
   const palette=controller?historicControllerPalette[controller.controller_group]:null;
   const semantic=mapTint(rel==='autonomous_lordship'?'local_governance':rel==='scottish_crown_territory'?'scottish':rel==='direct_french_crown_control'?'foreign_occupation':rel==='crown_dependency'?'diplomacy':rel==='partial_crown_administration'?'charter':'administration');
   const hatch=rel==='autonomous_lordship'?'atlas-hatch-manx':
     rel==='crown_dependency'?'atlas-hatch-crown':'';
   return {pane:'territoryPane',color:palette?.stroke||semantic,weight:siteEnvelope?3.8:research?2.7:2.3,
    opacity:1,dashArray:research?'7 6':siteEnvelope?'7 5':null,
    fillColor:palette?.areaFill||semantic,fillOpacity:research?.12:siteEnvelope?.3:rel==='scottish_crown_territory'?.22:.26,
    className:hatch?'atlas-territory-'+(rel==='autonomous_lordship'?'manx':'crown'):'atlas-territory-solid'};
  },
  onEachFeature:(feature,layer)=>{
   const p=feature.properties||{};
   const rel=p.relation_type,klass=rel==='autonomous_lordship'?'atlas-territory-manx':rel==='crown_dependency'?'atlas-territory-crown':'atlas-territory-solid';
   const controller=controllerAtYear(p,year);
   layer.options.className=klass+' atlas-territory-id-'+String(feature.id).replace(/[^a-z0-9_-]/gi,'-')+
     ' atlas-territory-relation-'+String(controller?.relation_type||rel||'unspecified').replace(/[^a-z0-9_-]/gi,'-');
   const controllerLine=controller?'当年治理主体：'+controller.controller_zh+'。':'';
   layer.bindTooltip('<strong>'+escapeHTML(p.name)+'</strong><div class="atlas-hover-summary">'+escapeHTML(controllerLine+' '+historicAreaDescription(p,year))+'</div>',
      {sticky:true,direction:'auto',pane:'eventTooltipPane',className:'atlas-hover',offset:[12,0]});
   layer.on('click',e=>{if(e.originalEvent)L.DomEvent.stopPropagation(e.originalEvent);openTerritoryDossier(feature,'historic')});
  }
 }).addTo(groups.territory);
 ensureTerritorialPatterns();
}
function renderPoliticalRelationAreas(){
 groups.politicalRelations.clearLayers();
 if(!politicalRelationAreas||!$('togglePoliticalRelations').checked||year<1500)return;
 for(const f of politicalRelationAreas.features||[]){
  const p=f.properties||{},lnglat=f.geometry?.coordinates;
  if(f.geometry?.type!=='Point'||!lnglat||year<(p.start_year||1500)||year>(p.observed_through_year||1519)||footprintEnabledFor(p.source_place_id))continue;
  const center=[lnglat[1],lnglat[0]],color=mapTint(p.render_mode==='scottish_solid_symbol'?'scottish':p.render_mode==='crosshatched_bounded_symbol'?'local_governance':p.render_mode==='hatch_bounded_symbol'?'diplomacy':'administration');
  const radius=p.render_radius_px||19;
  const uid=String(f.id).replace(/[^a-z0-9]/gi,'-');
  // Crosshatch and diagonal hatch encode type of political relationship, not a measured island perimeter.
  // Political relationships use a compact fallback glyph, not a map-sized patterned disk.
  const stripe='<svg data-polity-id="'+escapeHTML(uid)+'" viewBox="0 0 44 44" width="26" height="26" xmlns="http://www.w3.org/2000/svg">'+
   '<defs><pattern id="pat-'+uid+'" width="8" height="8" patternUnits="userSpaceOnUse">'+
   '<path d="M-2 8 L8 -2 M2 10 L10 2" stroke="'+color+'" stroke-width="2" opacity=".8"/>'+
   (p.render_mode==='crosshatched_bounded_symbol'?'<path d="M-2 0 L8 10 M2 -2 L10 6" stroke="'+color+'" stroke-width="1.4" opacity=".65"/>':'')+
   '</pattern></defs>'+
   '<circle cx="22" cy="22" r="'+radius+'" fill="#10283e" fill-opacity=".67" stroke="'+color+'" stroke-width="2.8"/>'+
   '<circle cx="22" cy="22" r="'+(radius-2)+'" fill="'+(p.render_mode==='solid_bounded_symbol'||p.render_mode==='scottish_solid_symbol'?color:'url(#pat-'+uid+')')+'" fill-opacity="'+(p.render_mode==='solid_bounded_symbol'||p.render_mode==='scottish_solid_symbol'?'.52':'.85')+'"/>'+
   '</svg>';
  const icon=L.divIcon({className:'political-relation-symbol',html:stripe,iconSize:[26,26],iconAnchor:[13,13]});
  const place=findPlaceAcrossChapters(p.source_place_id);
  L.marker(center,{icon,pane:'controlAreaPane',zIndexOffset:0,bubblingMouseEvents:false})
   .bindTooltip('<strong>'+escapeHTML(p.name)+'</strong><div class="atlas-hover-summary">'+escapeHTML(p.annotation)+'</div>',
     {sticky:true,direction:'auto',pane:'eventTooltipPane',className:'atlas-hover'})
   .on('click',()=>{if(place)openDossier(place,'place');else openTerritoryDossier(f,'historic')})
   .addTo(groups.politicalRelations);
 }
}
function renderControlAreas(){
 groups.controlAreas.clearLayers();
 if(!frenchCityAreas||!$('toggleControlAreas').checked)return;
 for(const f of frenchCityAreas.features||[]){
  const p=f.properties||{};
  // Every selected year represents its year-end political snapshot.
  // An approximate district polygon must never hide a documented urban control core.
  if(year<(p.start_year||1497)||year>(p.observed_through_year||1519))continue;
  const coords=f.geometry?.coordinates;
  if(f.geometry?.type!=='Point'||!coords||coords.length!==2)continue;
  const center=[coords[1],coords[0]],zoom=map.getZoom();
  const isTournai=String(f.id).includes('tournai');
  const controller=controllerAtYear(p,year);
  const palette=controller?historicControllerPalette[controller.controller_group]:null;
  const mainColor=palette?.cityFill||mapTint('administration');
  const glowColor=palette?.cityHalo||mapTint('administration');
  // City control is a sourced position, not a circular polygon of measured territory.
  const radius=Math.max(5.2,Math.min(8,5.6+Math.max(0,zoom-5)*.6));
  const core=L.circleMarker(center,{pane:'controlAreaPane',radius,
   color:glowColor,weight:2,opacity:1,fill:true,fillColor:mainColor,fillOpacity:.85,
   bubblingMouseEvents:false})
   .bindTooltip('<strong>'+escapeHTML(controller?p.draw_label+' · '+controller.controller_zh+'治理':p.name)+'</strong><div class="atlas-hover-summary">'+escapeHTML(historicAreaDescription(p,year))+'</div>',
    {sticky:true,direction:'auto',pane:'eventTooltipPane',className:'atlas-hover',offset:[12,0]})
   .on('click',()=>{
    const record=findPlaceAcrossChapters(p.source_place_id);
    // Source places may retain their Tudor-era text; show selected-year government.
    if(controller)openTerritoryDossier(f,'historic');
    else if(record)openDossier(record,'place');else openTerritoryDossier(f,'historic');
   }).addTo(groups.controlAreas);
  // Low-key geo-label shows which urban area changes, with no blocking background.
  if(zoom>=6){
   const label=L.divIcon({className:'',html:'<span class="control-area-label">'+escapeHTML(p.draw_label)+'</span>',
    iconSize:[60,17],iconAnchor:[30,-radius-4]});
   L.marker(center,{icon:label,interactive:false,pane:'controlAreaPane',zIndexOffset:0})
    .addTo(groups.controlAreas);
  }
 }
}
// Local year-end garrisons are sourced Point sites, not measurable colonial provinces.
// French Outreau is an opposing French fort and must not be painted as English control.
// Research locality buffers are dashed map-reading aids, NOT historic frontiers.
// They are never used for area statistics, annexation or sovereignty calculations.
function yearValidWarZone(f,y){
 const p=f.properties||{};
 return Number.isInteger(p.start_year)&&Number.isInteger(p.end_year)&&y>=p.start_year&&y<=p.end_year;
}
function activeEnglishGarrisonIds(){
 return new Set((militaryControlPoints?.features||[]).filter(f=>{
  const p=f.properties||{};
  return p.not_an_English_control_feature!==true&&year>=p.year_end_start&&year<=p.year_end_stop;
 }).map(f=>f.properties.stable_id));
}
// Site localities are copied from existing uncertain research. Their borders are not
// Tudor surveyed limits. Keep the layers stable at all zooms so click/visibility never
// flickers during zoom: dashed boundaries and the dossier communicate uncertainty.
function renderWartimeVicinities(){
 groups.warVicinity.clearLayers();
 if(year<1540||!occupiedZoneAreas||!militaryControlPoints
   ||!$('toggleTerritorialFootprints').checked||!$('toggleControlAreas').checked)return;
 const active=activeEnglishGarrisonIds();
 const selected=occupiedZoneAreas.features.filter(f=>
  f.properties?.zone_type==='occupied'&&f.properties?.historical_boundary_confirmed===false
  &&f.properties?.fill_authorized===false&&active.has(f.properties.stable_id)&&yearValidWarZone(f,year));
 if(!selected.length)return;
 L.geoJSON({type:'FeatureCollection',features:selected},{
  renderer:warVicinityRenderer,pane:'warVicinityPane',interactive:true,bubblingMouseEvents:false,
  style:()=>({color:mapTint('administration'),weight:2,opacity:.95,dashArray:'4 7',
    fill:true,fillColor:mapTint('administration'),fillOpacity:.23,className:'atlas-violet-wartime-vicinity'}),
  onEachFeature:(feature,layer)=>{
   layer.bindTooltip('<strong>'+escapeHTML(feature.properties.name)+'</strong><div class="atlas-hover-summary">英军驻点 · 点击查看历史</div>',
    {sticky:true,direction:'auto',pane:'eventTooltipPane',className:'atlas-hover'});
   layer.on('click',e=>{if(e.originalEvent)L.DomEvent.stopPropagation(e.originalEvent);openTerritoryDossier(feature,'occupied')});
  }
 }).addTo(groups.warVicinity);
}
// Real blue/violet SVG crosshatching instead of one ambiguous semi-solid color.
// Military reach is neither British sovereignty nor year-end area-wide occupation.
// PR38 gives four evidence-anchored coarse illustrative bands, not surveyed borders.
function renderWarReachCorridors(){
 groups.warReach.clearLayers();
 if(year<1540||!warReachAreas||!$('toggleTerritorialFootprints').checked||!$('toggleControlAreas').checked)return;
 const selected=warReachAreas.features.filter(f=>f.geometry?.type==='LineString'&&f.properties?.zone_type==='war_reach_schematic'
  &&f.properties?.historical_boundary_confirmed===false&&f.properties?.fill_authorized===false&&yearValidWarZone(f,year));
 // Only visually represent sourced directions; these lines never imply a continuous English controlled strip.
 for(const feature of selected){
  const p=feature.properties||{},points=feature.geometry.coordinates.map(c=>[c[1],c[0]]);
  if(points.length<2)continue;
  const stroke=mapTint('military_impact');
  L.polyline(points,{renderer:warReachRenderer,pane:'warReachPane',color:stroke,
   weight:Math.min(26,Number(p.halo_weight_px)||20),opacity:Math.min(.2,Number(p.halo_opacity)||.12),
   interactive:false,className:'atlas-war-reach-halo'}).addTo(groups.warReach);
  const visible=L.polyline(points,{renderer:warReachRenderer,pane:'warReachPane',color:stroke,
   weight:Math.max(3,Number(p.stroke_weight_px)||3),opacity:.94,dashArray:p.stroke_dashes||'7 7',
   bubblingMouseEvents:false,className:'atlas-war-reach-schematic'}).addTo(groups.warReach);
  const hit=L.polyline(points,{renderer:warReachRenderer,pane:'warReachPane',color:stroke,
   weight:22,opacity:.016,interactive:true,bubblingMouseEvents:false,
   className:'atlas-war-reach-hit'}).addTo(groups.warReach);
  for(const layer of [visible,hit]){
   layer.bindTooltip('<strong>'+escapeHTML(p.name)+'</strong><div class="atlas-hover-summary">军事行动方向 · 查看史料</div>',{
    sticky:true,direction:'auto',pane:'eventTooltipPane',className:'atlas-hover'});
   layer.on('click',ev=>{if(ev.originalEvent)L.DomEvent.stopPropagation(ev.originalEvent);openTerritoryDossier(feature,'war-reach')});
  }
 }
}

// Seventh chapter: dated sovereign/controller POINTS, not inferred land areas.
// French troops in Scotland are Scottish allies, never French annexation.
function renderSeventhControlSites(){
 if(year<1550||!seventhControlSites||!$('toggleControlAreas').checked||!$('toggleTerritorialFootprints').checked)return;
 for(const feature of seventhControlSites.features||[]){
  const p=feature.properties||{},c=feature.geometry?.coordinates;
  if(feature.geometry?.type!=='Point'||!c||year<p.start_year||year>p.end_year)continue;
  const group=p.controller_group==='english_to_french'
    ?(year>=p.change_to_french_year?'french':'english'):p.controller_group;
  const color=mapTint(group);
  const status={english:'英王驻军所在地点',french:'法国已收复的城市或要塞',scottish:'苏格兰恢复控制的城堡',french_allied_scotland:'苏格兰境内的法军或苏法盟军堡垒'}[group]||'历史军防地点';
  const record=findPlaceAcrossChapters(p.stable_id);
  const center=[c[1],c[0]];
  const open=e=>{
   if(e?.originalEvent)L.DomEvent.stopPropagation(e.originalEvent);
   if(record)openDossier(record,'place');else openTerritoryDossier(feature,'historic');
  };
  const tt='<strong>'+escapeHTML(p.name)+'</strong><div class="atlas-hover-summary">'+
   escapeHTML(status+' · 查看史料')+'</div>';
  L.circleMarker(center,{renderer:wartimeRenderer,pane:'controlAreaPane',radius:17,weight:3,color,opacity:.98,
   dashArray:'5 5',fill:true,fillColor:color,fillOpacity:.15,bubblingMouseEvents:false,
   className:'atlas-seventh-site atlas-seventh-'+group})
   .bindTooltip(tt,{sticky:true,direction:'auto',pane:'eventTooltipPane',className:'atlas-hover',offset:[12,0]})
   .on('click',open).addTo(groups.wartimeControl);
  L.circleMarker(center,{renderer:garrisonHitRenderer,pane:'garrisonHitPane',radius:24,weight:7,color,
   opacity:.018,fill:false,bubblingMouseEvents:false,className:'atlas-seventh-site-hit'})
   .bindTooltip(tt,{sticky:true,direction:'auto',pane:'eventTooltipPane',className:'atlas-hover',offset:[12,0]})
   .on('click',open).addTo(groups.garrisonHit);
 }
}

// Only Le Havre 1562 has a new verified English year-end urban occupation point.
// Chapter 9: only source-confirmed English castle garrisons in old Irish lordships.
function renderNinthControlSites(){
 if(!ninthControlSites||year<1570||year>1579||!$('toggleControlAreas').checked||!$('toggleTerritorialFootprints').checked)return;
 for(const feature of ninthControlSites.features||[]){
  const p=feature.properties||{},ll=feature.geometry?.coordinates;
  if(feature.geometry?.type!=='Point'||!ll||year<p.start_year||year>p.end_year||p.fill_authorized!==false)continue;
  const coordinate=[ll[1],ll[0]],name=p.name;
  const open=e=>{
   if(e?.originalEvent)L.DomEvent.stopPropagation(e.originalEvent);
   const pl=findPlaceAcrossChapters(p.stable_id);
   if(pl)openDossier(pl,'place');else openTerritoryDossier(feature,'historic');
  };
  const tt='<strong>'+escapeHTML(name)+'</strong><div class="atlas-hover-summary">英军局部据点 · 查看史料</div>';
  L.circleMarker(coordinate,{renderer:wartimeRenderer,pane:'controlAreaPane',radius:17,
    color:mapTint('administration'),weight:3,dashArray:'5 5',fill:true,fillColor:mapTint('administration'),
    fillOpacity:.14,opacity:.98,bubblingMouseEvents:false,
    className:'atlas-ninth-english-garrison'})
   .bindTooltip(tt,{sticky:true,direction:'auto',pane:'eventTooltipPane',className:'atlas-hover'})
   .on('click',open).addTo(groups.wartimeControl);
  L.circleMarker(coordinate,{renderer:garrisonHitRenderer,pane:'garrisonHitPane',
    radius:24,color:mapTint('administration'),weight:7,opacity:.018,fill:false,
    bubblingMouseEvents:false,className:'atlas-ninth-english-garrison-hit'})
   .on('click',open).addTo(groups.garrisonHit);
 }
}
// Date-gated control symbols for documented 1580s Crown and colonial localities.
// Chapter 11: precomputed historical YEAR-END local control points.
function renderEleventhControlCores(){
 groups.eleventhCores.clearLayers();groups.eleventhHits.clearLayers();
 if(!eleventhControlCores||year<1590||year>1599||!$('toggleControlAreas').checked||!$('toggleTerritorialFootprints').checked)return;
 for(const f of eleventhControlCores.features||[]){
  const p=f.properties||{},c=f.geometry?.coordinates;
  if(f.geometry?.type!=='Point'||!c||p.fill_authorized!==false||!p.year_end_visible?.includes(year))continue;
  const center=[c[1],c[0]],radius=Math.max(7,Math.min(12,Number(p.screen_radius_px)||8));
  const open=e=>{
   if(e?.originalEvent)L.DomEvent.stopPropagation(e.originalEvent);
   const pl=findPlaceAcrossChapters(p.stable_id);
   if(pl)openDossier(pl,'place');else openTerritoryDossier(f,'historic');
  };
  L.circleMarker(center,{renderer:wartimeRenderer,pane:'controlAreaPane',radius,
   color:mapTint('administration'),weight:3,dashArray:'5 5',fill:true,fillColor:mapTint('administration'),fillOpacity:.17,
   bubblingMouseEvents:false,className:'atlas-eleventh-core'})
  .bindTooltip('<strong>'+escapeHTML(p.name)+'</strong><div class="atlas-hover-summary">当年年末据点 · 查看来源</div>',
   {sticky:true,direction:'auto',pane:'eventTooltipPane',className:'atlas-hover'})
  .on('click',open).addTo(groups.eleventhCores);
  L.circleMarker(center,{renderer:garrisonHitRenderer,pane:'garrisonHitPane',radius:radius+8,
   color:mapTint('administration'),weight:7,opacity:.018,fill:false,bubblingMouseEvents:false,
   className:'atlas-eleventh-core-hit'}).on('click',open).addTo(groups.eleventhHits);
 }
}
// Two studied geographic envelopes: very light fill and visibly uncertain dashed edge.
function renderEleventhInfluenceAreas(){
 groups.eleventhAreas.clearLayers();
 if(!eleventhInfluenceAreas||year<1590||year>1599||!$('toggleTerritorialFootprints').checked||!$('toggleControlAreas').checked)return;
 L.geoJSON(eleventhInfluenceAreas,{renderer:warVicinityRenderer,pane:'warVicinityPane',
  filter:f=>f.properties?.fill_authorized===false&&f.properties?.valid_years?.includes(year),
  style:f=>({color:mapTint(f.id==='ch11-munster-raleigh-blackwater-reference'?'land_dispossession':'charter'),weight:Number(f.properties.stroke_weight)||2,
   dashArray:f.properties.stroke_dash_array||'7 6',opacity:.9,fill:true,
   fillColor:mapTint(f.id==='ch11-munster-raleigh-blackwater-reference'?'land_dispossession':'charter'),
   fillOpacity:Math.min(.085,Number(f.properties.fill_opacity)||.055),
   className:'atlas-eleventh-research-area',bubblingMouseEvents:false}),
  onEachFeature:(f,layer)=>{
   const p=f.properties;
   layer.bindTooltip('<strong>'+escapeHTML(p.name)+'</strong><div class="atlas-hover-summary">殖民活动 · 点击查看历史</div>',
    {sticky:true,direction:'auto',pane:'eventTooltipPane',className:'atlas-hover'});
   layer.on('click',e=>{if(e.originalEvent)L.DomEvent.stopPropagation(e.originalEvent);openTerritoryDossier(f,'historic')});
  }
 }).addTo(groups.eleventhAreas);
}
// Distinct non-sovereign spatial history: invasion impact is a sourced regional
// reading aid and never included in actual occupation or colonial area totals.
// Only one schematic appears per year (1580 sweep; 1581-83 war consequences).

// Source-backed regional background, not a cadastral or civilian casualty map.
// A low-zoom circle is a SCREEN-SPACE cue; at local zoom readers see the
// deliberately uncertain dashed zone and may click either symbol.
function regionalFeatureKind(p){
 if(p.zone_type==='crown_internal_repression')return 'domestic-repression';
 if(p.zone_type==='colonial_fiscal_military_coercion')return 'colonial-coercion';
 if(p.zone_type==='rebellion_and_crown_response')return 'rebellion-conflict';
 if(p.zone_type==='gaelic_refuge_anti_crown_resistance_schematic')return 'rebellion-conflict';
 if(p.zone_type==='indigenous_defense_and_privateer_contact_schematic')return 'indigenous-encounter';
 if(p.zone_type==='french_recapture_after_english_occupation_schematic')return 'restoration';
 if(p.zone_type==='documented_english_urban_garrison_schematic')return 'occupied';
 if(p.color_role==='plantation_ochre')return 'land-dispossession';
 return 'invasion-impact';
}
function activeRegionalFeatures(){
 return [...(earlyRegionalAreas?.features||[]),...(followupRegionalAreas?.features||[]),...(centuryViolenceAreas?.features||[])].filter(f=>{
  const p=f.properties||{};
  return p.start_year<=year&&year<=(p.display_through_year??p.end_year??year);
 });
}
function renderEarlyRegionalImpactAreas(){
 groups.earlyRegionalImpact.clearLayers();
 if(!earlyRegionalAreas||!$('toggleTerritorialFootprints').checked||!$('toggleControlAreas').checked)return;
 for(const feature of activeRegionalFeatures()){
  const p=feature.properties||{};
  if(p.historical_boundary_confirmed!==false||
     p.fill_authorized!==false||p.territorial_claim!==false||p.area_sqkm!==null)continue;
  const ochre=p.color_role==='plantation_ochre',violet=p.color_role==='occupation_violet',blue=p.color_role==='restoration_blue';
  const color=mapTint(ochre?'land_dispossession':violet?'wartime_occupation':blue?'foreign_occupation':p.zone_type==='rebellion_and_crown_response'||p.zone_type==='gaelic_refuge_anti_crown_resistance_schematic'?'battle':p.zone_type==='indigenous_defense_and_privateer_contact_schematic'?'resistance':p.zone_type==='colonial_fiscal_military_coercion'?'coercive_policy':'military_impact'),ring=feature.geometry.coordinates[0];
  const style={color,weight:2.5,opacity:.95,dashArray:ochre?'7 6':'8 6',fill:true,fillColor:color,
   fillOpacity:ochre?.11:.14,className:'atlas-early-regional-impact'};
  const open=e=>{if(e?.originalEvent)L.DomEvent.stopPropagation(e.originalEvent);openTerritoryDossier(feature,regionalFeatureKind(p));};
  const tooltip='<strong>'+escapeHTML(p.name)+'</strong><div class="atlas-hover-summary">地区历史 · 点击查看事件</div>';
  if(map.getZoom()<5){
   const center=ring.slice(0,-1).reduce((xy,[lon,lat],_,arr)=>[xy[0]+lat/arr.length,xy[1]+lon/arr.length],[0,0]);
   L.circleMarker(center,{renderer:invasionImpactRenderer,pane:'invasionImpactPane',radius:26,
    ...style,fillOpacity:.10,className:'atlas-early-regional-impact atlas-schematic-screen-cue',
    bubblingMouseEvents:false}).bindTooltip(tooltip,{sticky:true,direction:'auto',pane:'eventTooltipPane',className:'atlas-hover'})
    .on('click',open).addTo(groups.earlyRegionalImpact);
  }else{
   L.geoJSON(feature,{renderer:invasionImpactRenderer,pane:'invasionImpactPane',interactive:true,
    bubblingMouseEvents:false,style:()=>style,
    onEachFeature:(_f,layer)=>layer.bindTooltip(tooltip,
      {sticky:true,direction:'auto',pane:'eventTooltipPane',className:'atlas-hover'}).on('click',open)})
    .addTo(groups.earlyRegionalImpact);
  }
 }
}
function renderHistoricalRegionGuide(){
 const wrap=$('historicalRegionGuide'),list=$('historicalRegionList');
 if(!wrap||!list)return;
 const zones=[],displayTerritory=$('toggleTerritorialFootprints').checked&&$('toggleControlAreas').checked;
 const push=(collection,kind,valid,open)=>{for(const feature of collection?.features||[]){
  const p=feature.properties||{};
  if(!valid(feature,p))continue;
  zones.push({feature,kind,open:open||(()=>openTerritoryDossier(feature,kind)),
   name:p.name||feature.id,summary:p.summary_zh||p.history_description||p.precision_note||p.label_type||''});
 }};
 const when=(f,p)=>p.start_year<=year&&year<=(p.end_year??year);
 if(displayTerritory){
  for(const feature of activeRegionalFeatures()){
   const p=feature.properties;
   zones.push({feature,kind:regionalFeatureKind(p),name:p.name||feature.id,
    summary:p.summary_zh||p.label_type||''});
  }
  const active=activeEnglishGarrisonIds();
  push(occupiedZoneAreas,'occupied',(f,p)=>p.zone_type==='occupied'&&active.has(p.stable_id)&&yearValidWarZone(f,year));
  push(contestedZoneAreas,'contested',(f,p)=>p.zone_type==='contested'&&yearValidWarZone(f,year));
  push(warReachAreas,'war-reach',(f,p)=>p.zone_type==='war_reach_schematic'&&yearValidWarZone(f,year));
  push(tenthInvasionImpactAreas,'invasion-impact',(f,p)=>when(f,p));
  push(tenthLandRaidAreas,'invasion-impact',(f,p)=>when(f,p),
   null);
  push(nineYearsWarImpact,'nine-years-war',(f,p)=>when(f,p));
  push(eleventhInfluenceAreas,'historic',(f,p)=>p.valid_years?.includes(year));
  push(atlanticContactData,'atlantic-contact',(f,p)=>when(f,p)&&f.geometry?.type==='Polygon');
 }
 if($('toggleEvents').checked)
  push(eighthSlaveCoastalAreas,'enslavement',(f,p)=>p.start_year<=year&&p.end_year>=year,
   null);
 // A dossier entry is a readable route even when the polygon is underneath
 // a numeric hub or modern road labels. It never changes map year or geometry.
 if(!zones.length){wrap.hidden=true;list.innerHTML='';$('historicalRegionCount').textContent='0';return;}
 const unique=[...new Map(zones.map(z=>[z.feature.id,z])).values()];
 wrap.hidden=false;$('historicalRegionCount').textContent=String(unique.length);
 list.innerHTML=unique.map((z,i)=>
  '<button type="button" class="historical-region-entry" data-region-index="'+i+'">'+
  '<strong>'+escapeHTML(z.name)+'</strong></button>'
 ).join('');
 list.querySelectorAll('button').forEach(b=>b.addEventListener('click',()=>{
  const z=unique[Number(b.dataset.regionIndex)];
  if(z.kind==='enslavement')openEighthCoastalDossier(z.feature);
  else if(z.feature.properties?.zone_type==='crown_land_dispossession_policy_study'){
   const p=z.feature.properties,stage=p.year_stages?.find(x=>year>=x.start_year&&year<=x.end_year);
   const feature=stage?{...z.feature,properties:{...p,name:stage.title,summary_zh:stage.summary_zh,source_ids:stage.source_ids}}:z.feature;
   openTerritoryDossier(feature,'land-dispossession');
  }else openTerritoryDossier(z.feature,z.kind);
 }));
}

function renderTenthInvasionImpactAreas(){
 groups.invasionImpact.clearLayers();
 if(!tenthInvasionImpactAreas||year<1580||year>1583||
    !$('toggleTerritorialFootprints').checked||!$('toggleControlAreas').checked)return;
 const features=tenthInvasionImpactAreas.features.filter(f=>{
  const p=f.properties||{};
  return f.geometry?.type==='Polygon'&&p.zone_type==='english_invasion_impact_schematic'&&
   p.map_layer==='territory'&&p.fill_authorized===false&&
   p.historical_boundary_confirmed===false&&p.territorial_claim===false&&
   p.area_sqkm===null&&year>=p.start_year&&year<=p.end_year;
 });
 if(!features.length)return;
 for(const f of features){
  const p=f.properties,small=map.getZoom()<5;
  const tooltip='<strong>'+escapeHTML(p.name)+'</strong><div class="atlas-hover-summary">'+
   escapeHTML(p.label_type||'英军入侵影响区')+
   (small?' · 点击查看史料':' · 点击查看史料')+'</div>';
  const open=e=>{if(e.originalEvent)L.DomEvent.stopPropagation(e.originalEvent);
   openTerritoryDossier(f,'invasion-impact');};
  if(small){
   const ring=f.geometry.coordinates[0].slice(0,-1);
   const center=ring.reduce((acc,[lon,lat])=>[acc[0]+lat/ring.length,acc[1]+lon/ring.length],[0,0]);
   L.circleMarker(center,{renderer:invasionImpactRenderer,pane:'invasionImpactPane',
    radius:27,color:mapTint('military_impact'),weight:2.3,opacity:.85,dashArray:'8 6',
    fill:true,fillColor:mapTint('military_impact'),fillOpacity:.12,
    className:'atlas-tenth-invasion-impact atlas-schematic-screen-cue',
    bubblingMouseEvents:false})
    .bindTooltip(tooltip,{sticky:true,direction:'auto',pane:'eventTooltipPane',className:'atlas-hover'})
    .on('click',open).addTo(groups.invasionImpact);
  }else{
   L.geoJSON(f,{renderer:invasionImpactRenderer,pane:'invasionImpactPane',
    interactive:true,bubblingMouseEvents:false,
    style:()=>({color:mapTint('military_impact'),weight:2.3,opacity:.85,dashArray:'8 6',
     fill:true,fillColor:mapTint('military_impact'),fillOpacity:.14,className:'atlas-tenth-invasion-impact'}),
    onEachFeature:(_f,layer)=>layer.bindTooltip(tooltip,
     {sticky:true,direction:'auto',pane:'eventTooltipPane',className:'atlas-hover'}).on('click',open)
   }).addTo(groups.invasionImpact);
  }
 }
}
// Separate land expropriation POLICY from armed raid OCCURRENCES.
// The warm Munster surface locates crown forfeiture/plantation administration,
// whereas red port-city symbols flag Drake's short-lived sacks and ransom.
// Neither graphic asserts surveyed parcels, devastation extents or sovereignty.
function renderTenthLandRaidImpactAreas(){
 groups.tenthExtraction.clearLayers();
 if(!tenthLandRaidAreas||year<1584||year>1589||
    !$('toggleTerritorialFootprints').checked||!$('toggleControlAreas').checked)return;
 const current=tenthLandRaidAreas.features.filter(f=>{
  const p=f.properties||{};
  return f.geometry?.type==='Polygon'&&p.map_layer==='territory'&&
   p.historical_boundary_confirmed===false&&p.fill_authorized===false&&
   p.territorial_claim===false&&p.area_sqkm===null&&
   year>=p.start_year&&year<=p.end_year;
 });
 for(const feature of current){
  const p=feature.properties,land=p.zone_type==='crown_land_dispossession_policy_study',
   stage=p.year_stages?.find(item=>year>=item.start_year&&year<=item.end_year);
  const title=stage?.title||p.name,zoom=map.getZoom();
  const style={color:mapTint(land?'land_dispossession':'military_impact'),weight:land?2.1:2.6,opacity:.9,
   dashArray:land?'6 6':'8 5',fill:true,
   fillColor:mapTint(land?'land_dispossession':'military_impact'),fillOpacity:land?.13:.2,
   className:land?'atlas-tenth-land-policy-impact':'atlas-tenth-port-raid-impact'};
  // At the default world-scale zoom an urban 0.1-degree envelope is below 2px.
  // The fixed-pixel symbol is ONLY an on-screen cue, never a larger GIS area.
  const lowZoom=land?zoom<5:true;
  const tooltip='<strong>'+escapeHTML(title)+'</strong><div class="atlas-hover-summary">'+
   escapeHTML(p.label_type||'区域性历史影响')+
   (land&&lowZoom?' · 点击查看史料':' · 查看史料')+'</div>';
  const open=e=>{
   if(e.originalEvent)L.DomEvent.stopPropagation(e.originalEvent);
   const currentFeature=stage?{...feature,properties:{...p,name:stage.title,
    summary_zh:stage.summary_zh,source_ids:stage.source_ids}}:feature;
   openTerritoryDossier(currentFeature,stage?'land-dispossession':'invasion-impact');
  };
  if(lowZoom){
   const ring=feature.geometry.coordinates[0].slice(0,-1);
   const location=land?
    ring.reduce((acc,[lon,lat])=>[acc[0]+lat/ring.length,acc[1]+lon/ring.length],[0,0]):
    p.original_event_coordinates;
   if(!Array.isArray(location)||location.length!==2||!location.every(Number.isFinite))continue;
   L.circleMarker(location,{renderer:invasionImpactRenderer,pane:'invasionImpactPane',
    radius:land?27:11,
    ...style,fill:land,fillOpacity:land?.11:0,
    dashArray:land?'6 6':'3 5',
    className:style.className+' atlas-schematic-screen-cue',
    bubblingMouseEvents:false})
    .bindTooltip(tooltip,{sticky:true,direction:'auto',pane:'eventTooltipPane',className:'atlas-hover'})
    .on('click',open).addTo(groups.tenthExtraction);
  }else{
   L.geoJSON(feature,{renderer:invasionImpactRenderer,pane:'invasionImpactPane',
    interactive:true,bubblingMouseEvents:false,
    style:()=>style,
    onEachFeature:(_f,layer)=>layer.bindTooltip(tooltip,
     {sticky:true,direction:'auto',pane:'eventTooltipPane',className:'atlas-hover'})
     .on('click',open)
   }).addTo(groups.tenthExtraction);
  }
 }
}
// Nine Years War: Gaelic defeats of Crown forces must NOT be painted as
// English colonial conquest. Fermanagh and Armagh are regional reading
// envelopes; Munster is a REUSED broad province study, 1599 Essex is only
// an attested order of towns (never an invented GPS march or occupation).
// No invented 'English North African empire': documented Moroccan commerce
// is a site symbol. In the Caribbean distinguish an unsuccessful raid from
// San Juan's short urban occupation, without drawing island-wide control.
function renderAtlanticContactSites(){
 groups.atlanticContact.clearLayers();
 if(!atlanticContactData||!$('toggleTerritorialFootprints').checked||
    !$('toggleControlAreas').checked)return;
 const selected=atlanticContactData.features.filter(f=>{
  const p=f.properties||{};
  return p.start_year===year&&p.end_year===year&&
   p.historical_boundary_confirmed===false&&p.fill_authorized===false&&
   p.territorial_claim===false&&p.area_sqkm===null&&
   p.map_layer==='territory_reference_not_political_control';
 });
 // Region A: Raleigh's 1595 Port of Spain -> San José raiding episode.
 // The archive attests TWO named towns; no route, damage-radius, sovereignty
 // or island-wide control is reconstructed from this editorial polygon.
 for(const f of selected.filter(x=>x.geometry.type==='Polygon')){
  const p=f.properties;
  if(p.zone_type!=='caribbean_english_raid_impact_region_schematic'||p.area_measurement_prohibited!==true||
     p.territorial_claim!==false)continue;
  const small=map.getZoom()<8;
  const tooltip='<strong>'+escapeHTML(p.name)+'</strong><div class="atlas-hover-summary">'+
   escapeHTML(p.label_type)+
   (small?' · 点击查看史料':' · 点击查看史料')+'</div>';
  const open=e=>{if(e.originalEvent)L.DomEvent.stopPropagation(e.originalEvent);
   openTerritoryDossier(f,'atlantic-contact');};
  if(small){
   L.circleMarker(p.center_lat_lon,{
    renderer:invasionImpactRenderer,pane:'invasionImpactPane',
    radius:29,color:mapTint('military_impact'),weight:2.5,dashArray:'7 6',opacity:.92,
    fill:true,fillColor:mapTint('military_impact'),fillOpacity:.14,
    className:'atlas-trinidad-1595-impact atlas-schematic-screen-cue',
    bubblingMouseEvents:false
   }).bindTooltip(tooltip,{sticky:true,pane:'eventTooltipPane',className:'atlas-hover'})
    .on('click',open).addTo(groups.atlanticContact);
  }else{
   L.geoJSON(f,{renderer:invasionImpactRenderer,pane:'invasionImpactPane',
    interactive:true,bubblingMouseEvents:false,
    style:()=>({color:mapTint('military_impact'),weight:2.5,dashArray:'7 6',opacity:.9,
     fill:true,fillColor:mapTint('military_impact'),fillOpacity:.14,className:'atlas-trinidad-1595-impact'}),
    onEachFeature:(_f,layer)=>layer.bindTooltip(tooltip,{sticky:true,
     pane:'eventTooltipPane',className:'atlas-hover'}).on('click',open)
   }).addTo(groups.atlanticContact);
  }
 }
 // Route links mean DOCUMENTED sequence, not measured military tracks.
 // North African trade stays teal; the Trinidad assault sequence is red.
 // Both sit beneath historical event markers and share the 版图 switch.
 for(const f of selected.filter(x=>x.geometry.type==='LineString')){
  const isMilitary=f.properties.zone_type==='caribbean_english_military_action_sequence';
  L.geoJSON(f,{pane:'warReachPane',renderer:warReachRenderer,
   interactive:true,bubblingMouseEvents:false,style:()=>({
    color:mapTint(isMilitary?'military_impact':'trade_influence'),weight:isMilitary?3.3:2.2,
    opacity:isMilitary?.93:.75,dashArray:isMilitary?'7 5':'5 7',
    className:isMilitary?'atlas-trinidad-1595-action-sequence':'atlas-maghreb-trade-sequence'}),
   onEachFeature:(item,layer)=>{
    layer.bindTooltip('<strong>'+escapeHTML(item.properties.name)+'</strong><div class="atlas-hover-summary">'+
      escapeHTML(isMilitary?'军事行动线路':'贸易港口联系')+'</div>',
      {sticky:true,pane:'eventTooltipPane',className:'atlas-hover'});
    layer.on('click',e=>{if(e.originalEvent)L.DomEvent.stopPropagation(e.originalEvent);
     openTerritoryDossier(item,'atlantic-contact');});
   }
  }).addTo(groups.atlanticContact);
 }
 for(const f of selected.filter(x=>x.geometry.type==='Point')){
  const p=f.properties,c=f.geometry.coordinates,commerce=p.zone_type.startsWith('north_african_'),
   occupied=p.zone_type==='caribbean_temporary_english_occupation',
   failed=p.zone_type==='caribbean_english_failed_assault';
  const color=mapTint(commerce?'trade_influence':occupied?'wartime_occupation':'military_impact');
  const radius=commerce?12:occupied?24:19;
  L.circleMarker([c[1],c[0]],{
   pane:'controlAreaPane',renderer:wartimeRenderer,
   radius,color,weight:commerce?2.3:3,
   dashArray:commerce?'4 5':occupied?'9 4':'5 5',
   fill:true,fillColor:color,fillOpacity:commerce?.16:.09,
   bubblingMouseEvents:false,
   className:commerce?'atlas-maghreb-commerce-site':
    occupied?'atlas-caribbean-urban-occupation':'atlas-caribbean-raid-site'
  }).bindTooltip('<strong>'+escapeHTML(p.name)+'</strong><div class="atlas-hover-summary">'+
   escapeHTML(commerce?'贸易活动':occupied?'城市短期占领':failed?'袭击受挫':'港口与岛屿行动')+
   ' · 点击查阅史料</div>',
   {sticky:true,pane:'eventTooltipPane',className:'atlas-hover'})
   .on('click',e=>{if(e.originalEvent)L.DomEvent.stopPropagation(e.originalEvent);
    openTerritoryDossier(f,'atlantic-contact');})
   .addTo(groups.atlanticContact);
 }
}
// Published decade-11 links are two documented sequences, not real tracks.
// Reuse the accepted Leaflet route pane; historical events are clickable above.
// Read-only browser diagnostics for CI without exposing mutable internal layers.
window.atlasReadActionLinks=()=>Object.freeze({year,count:groups.chapter11ActionLinks.getLayers().length});
function renderChapter11ActionLinks(){
 groups.chapter11ActionLinks.clearLayers();
 if(!chapter11ActionLinks||year<1592||year>1598||
  !$('toggleTerritorialFootprints').checked||!$('toggleControlAreas').checked)return;
 for(const f of chapter11ActionLinks.features){
  const p=f.properties||{};
  if(p.start_year!==year||p.end_year!==year||f.geometry?.type!=='LineString'||
   p.territorial_claim!==false||p.area_sqkm!==null||
   p.exclude_from_area_aggregation!==true||p.sequence_only!==true)continue;
  const brazil=p.zone_type==='documented_overseas_raid_town_sequence';
  L.geoJSON(f,{pane:'warReachPane',renderer:warReachRenderer,
   interactive:true,bubblingMouseEvents:false,
   style:()=>({color:mapTint('military_impact'),weight:3.0,
     opacity:.89,dashArray:'7 7',lineJoin:'round',
     className:brazil?'atlas-ch11-brazil-two-town-link':'atlas-ch11-yellow-ford-relief-link'}),
   onEachFeature:(feat,layer)=>{
    layer.bindTooltip('<strong>'+escapeHTML(p.name)+'</strong><div class="atlas-hover-summary">'+
      '军事行动 · 点击查看史料</div>',
      {sticky:true,direction:'auto',pane:'eventTooltipPane',className:'atlas-hover'});
    layer.on('click',e=>{if(e.originalEvent)L.DomEvent.stopPropagation(e.originalEvent);
      openTerritoryDossier(feat,'linked-action');});
   }
  }).addTo(groups.chapter11ActionLinks);
 }
}
function renderNineYearsWarImpact(){
 groups.nineYearsWar.clearLayers();
 if(!nineYearsWarImpact||year<1594||year>1599||
    !$('toggleTerritorialFootprints').checked||!$('toggleControlAreas').checked)return;
 const available=nineYearsWarImpact.features.filter(f=>{
  const p=f.properties||{};
  return p.map_layer==='territory'&&p.historical_boundary_confirmed===false&&
   p.fill_authorized===false&&p.territorial_claim===false&&p.area_sqkm===null&&
   year>=p.start_year&&year<=p.end_year;
 });
 for(const f of available){
  const p=f.properties,stage=p.year_stages?.find(q=>year>=q.start_year&&year<=q.end_year);
  const current=stage?{...f,properties:{...p,name:stage.title,
   summary_zh:stage.summary_zh,source_ids:stage.source_ids,
   related_event_ids:stage.related_event_ids,
   start_year:stage.start_year,
   end_year:stage.start_year===stage.end_year?null:stage.end_year}}:f;
  const isRoute=f.geometry.type==='LineString',isResistance=p.zone_type==='gaelic_resistance_plantation_collapse_schematic',
   isBattle=p.zone_type==='gaelic_resistance_to_crown_campaign_schematic';
  const style=isRoute?
   {color:mapTint('military_impact'),weight:3.1,opacity:.94,dashArray:'10 7',
    lineJoin:'round',className:'atlas-essex-1599-schematic'}:
   {color:mapTint(isResistance?'resistance':isBattle?'battle':'diplomacy'),
    weight:2.2,opacity:.9,dashArray:'8 6',
    fill:true,fillColor:mapTint(isResistance?'resistance':isBattle?'battle':'diplomacy'),
    fillOpacity:.12,className:'atlas-nine-years-war-study'};
  const pane=isRoute?'warReachPane':'invasionImpactPane';
  const renderer=isRoute?warReachRenderer:invasionImpactRenderer;
  L.geoJSON(current,{pane,renderer,interactive:true,bubblingMouseEvents:false,
   style:()=>style,
   onEachFeature:(_feature,layer)=>{
    layer.bindTooltip('<strong>'+escapeHTML(current.properties.name)+'</strong><div class="atlas-hover-summary">'+
     escapeHTML(p.label_type||'战争相关区域')+' · 查看史料</div>',
     {sticky:true,direction:'auto',pane:'eventTooltipPane',className:'atlas-hover'});
    layer.on('click',e=>{
     if(e.originalEvent)L.DomEvent.stopPropagation(e.originalEvent);
     openTerritoryDossier(current,'nine-years-war');
    });
   }
  }).addTo(groups.nineYearsWar);
 }
}
function renderTenthControlSites(){
 if(!tenthControlSites||year<1580||year>1589||!$('toggleControlAreas').checked||!$('toggleTerritorialFootprints').checked)return;
 for(const feature of tenthControlSites.features||[]){
  const p=feature.properties||{},ll=feature.geometry?.coordinates;
  if(feature.geometry?.type!=='Point'||!ll||year<p.start_year||year>p.end_year||p.fill_authorized!==false)continue;
  const center=[ll[1],ll[0]];
  const open=e=>{
   if(e?.originalEvent)L.DomEvent.stopPropagation(e.originalEvent);
   const place=findPlaceAcrossChapters(p.stable_id);
   if(place)openDossier(place,'place');else openTerritoryDossier(feature,'historic');
  };
  L.circleMarker(center,{renderer:wartimeRenderer,pane:'controlAreaPane',radius:17,color:mapTint('administration'),
   weight:3,dashArray:'5 5',fill:true,fillColor:mapTint('administration'),fillOpacity:.14,opacity:.98,
   bubblingMouseEvents:false,className:'atlas-tenth-english-site'})
   .bindTooltip('<strong>'+escapeHTML(p.name)+'</strong><div class="atlas-hover-summary">局部历史据点 · 查看史料</div>',
    {sticky:true,direction:'auto',pane:'eventTooltipPane',className:'atlas-hover'})
   .on('click',open).addTo(groups.wartimeControl);
  L.circleMarker(center,{renderer:garrisonHitRenderer,pane:'garrisonHitPane',radius:24,weight:7,
   color:mapTint('administration'),opacity:.018,fill:false,bubblingMouseEvents:false,
   className:'atlas-tenth-english-site-hit'}).on('click',open).addTo(groups.garrisonHit);
 }
}
function renderEighthControlSites(){
 if(!eighthControlSites||year<1560||year>1569||!$('toggleControlAreas').checked||!$('toggleTerritorialFootprints').checked)return;
 for(const f of eighthControlSites.features){
  const p=f.properties,c=f.geometry?.coordinates;
  if(f.geometry?.type!=='Point'||!c||year<p.start_year||year>p.end_year||p.fill_authorized!==false)continue;
  const english=p.controller_group==='english',color=mapTint(english?'administration':'foreign_occupation');
  const open=e=>{if(e?.originalEvent)L.DomEvent.stopPropagation(e.originalEvent);
   const place=findPlaceAcrossChapters(p.stable_id);
   if(place)openDossier(place,'place');else openTerritoryDossier(f,'historic');
  };
  const tt='<strong>'+escapeHTML(p.name)+'</strong><div class="atlas-hover-summary">城市驻军 · 查看史料</div>';
  L.circleMarker([c[1],c[0]],{renderer:wartimeRenderer,pane:'controlAreaPane',radius:17,weight:3,color,
   opacity:.98,dashArray:'5 5',fill:true,fillColor:color,fillOpacity:.13,bubblingMouseEvents:false,
   className:english?'atlas-eighth-site atlas-eighth-english':'atlas-eighth-site atlas-eighth-french'})
   .bindTooltip(tt,{sticky:true,direction:'auto',pane:'eventTooltipPane',className:'atlas-hover'})
   .on('click',open).addTo(groups.wartimeControl);
  L.circleMarker([c[1],c[0]],{renderer:garrisonHitRenderer,pane:'garrisonHitPane',radius:24,
   weight:7,color,opacity:.018,fill:false,bubblingMouseEvents:false,className:'atlas-eighth-site-hit'})
   .on('click',open).addTo(groups.garrisonHit);
 }
}
function openEighthCoastalDossier(feature){
 const p=feature.properties||{};selected='';selectedItemYear=null;
 const refs=(p.source_ids||[]).map(id=>atlasEighth?.sources?.find(s=>s.id===id))
  .filter(Boolean).map(s=>'<a class="source-link" href="'+escapeHTML(s.url)+'" target="_blank" rel="noopener noreferrer">'+escapeHTML(s.publisher)+' · '+escapeHTML(s.title)+' ↗</a>').join('');
 $('dossierBody').innerHTML='<div class="dossier-kicker">第八章 · 非洲人口奴役活动 · '+year+'年</div>'+
 '<h2>'+escapeHTML(p.name)+'</h2>'+
 '<p>'+escapeHTML(readerCopy.clean(p.summary_zh||'霍金斯船队在相关西非沿岸进行人口掳取、贩卖和强制装运活动。'))+'</p>'+
 '<details class="source-details"><summary>历史文献与详细考证 <span>▾</span></summary>'+
 '<div class="mini-heading">历史文献</div>'+refs+'</details>';
 openPanel('dossier');
}
function ensureEighthCoastHatch(){
 const root=enslavementBandRenderer._container;
 if(!root||root.querySelector('#atlas-eighth-coast-hatch'))return;
 const ns='http://www.w3.org/2000/svg',doc=root.ownerDocument;
 let defs=root.querySelector('defs');if(!defs){defs=doc.createElementNS(ns,'defs');root.insertBefore(defs,root.firstChild)}
 const pat=doc.createElementNS(ns,'pattern');
 for(const [k,v] of Object.entries({id:'atlas-eighth-coast-hatch',width:'12',height:'12',patternUnits:'userSpaceOnUse'}))pat.setAttribute(k,v);
 const bg=doc.createElementNS(ns,'rect');bg.setAttribute('width','12');bg.setAttribute('height','12');
 bg.setAttribute('fill',mapTint('coercive_policy'));bg.setAttribute('fill-opacity','.19');pat.appendChild(bg);
 for(const d of ['M-3 12 L12 -3','M3 15 L15 3']){const line=doc.createElementNS(ns,'path');
  line.setAttribute('d',d);line.setAttribute('stroke',mapTint('coercive_policy'));line.setAttribute('stroke-width','2');pat.appendChild(line)}
 defs.appendChild(pat);
}
function renderEighthCoastalActivity(){
 groups.enslavementBands.clearLayers();
 if(!eighthSlaveCoastalAreas||year<1560||year>1569||!$('toggleEvents').checked)return;
 const list=eighthSlaveCoastalAreas.features.filter(f=>{
  const p=f.properties||{};
  return f.geometry?.type==='Polygon'&&p.map_layer==='events'&&p.render_as_hatched_event_activity_band===true&&
   p.fill_authorized===false&&p.historical_boundary_confirmed===false&&p.area_sqkm===null&&year>=p.start_year&&year<=p.end_year;
 });
 if(!list.length)return;
 L.geoJSON({type:'FeatureCollection',features:list},{
  renderer:enslavementBandRenderer,pane:'enslavementBandPane',interactive:true,bubblingMouseEvents:false,
  style:()=>({color:mapTint('coercive_policy'),weight:2.2,opacity:.94,dashArray:'6 8',
   fill:true,fillColor:'url(#atlas-eighth-coast-hatch)',fillOpacity:.6,
   className:'atlas-eighth-enslavement-coast'}),
  onEachFeature:(f,layer)=>{const p=f.properties;
   layer.bindTooltip('<strong>'+escapeHTML(p.name)+'</strong><div class="atlas-hover-summary">人口掳取与强制运输 · 查看史料</div>',
    {sticky:true,direction:'auto',pane:'eventTooltipPane',className:'atlas-hover'});
   layer.on('click',e=>{if(e?.originalEvent)L.DomEvent.stopPropagation(e.originalEvent);openEighthCoastalDossier(f)});
  }
 }).addTo(groups.enslavementBands);
 ensureEighthCoastHatch();
}
function ensureContestedHatch(){
 const root=contestedZoneRenderer._container;
 if(!root||!root.ownerDocument||root.querySelector('#atlas-blue-violet-contested'))return;
 const ns='http://www.w3.org/2000/svg',doc=root.ownerDocument;
 let defs=root.querySelector('defs');
 if(!defs){defs=doc.createElementNS(ns,'defs');root.insertBefore(defs,root.firstChild)}
 const pat=doc.createElementNS(ns,'pattern');
 for(const [key,value] of Object.entries({id:'atlas-blue-violet-contested',width:'14',height:'14',patternUnits:'userSpaceOnUse'}))pat.setAttribute(key,value);
 const bg=doc.createElementNS(ns,'rect');bg.setAttribute('width','14');bg.setAttribute('height','14');bg.setAttribute('fill',mapTint('diplomacy'));bg.setAttribute('fill-opacity','.24');pat.appendChild(bg);
 for(const [d,color]of [['M-4 10 L10 -4 M3 17 L17 3',mapTint('administration')],['M-4 3 L10 17 M3 -4 L17 10',mapTint('diplomacy')]]){
  const line=doc.createElementNS(ns,'path');line.setAttribute('d',d);
  line.setAttribute('stroke',color);line.setAttribute('stroke-width','2.5');line.setAttribute('opacity','.9');pat.appendChild(line);
 }
 defs.appendChild(pat);
}
// Campaign reference polygons remain visible at every zoom. Do not reconstruct
// or discard their SVG renderer after zoomend: Leaflet transforms the paths itself.
function renderContestedZones(){
 groups.contestedZones.clearLayers();
 if(year<1540||!contestedZoneAreas||!$('toggleTerritorialFootprints').checked
    ||!$('toggleControlAreas').checked)return;
 const selected=contestedZoneAreas.features.filter(f=>f.properties?.zone_type==='contested'
  &&f.properties?.historical_boundary_confirmed===false&&f.properties?.fill_authorized===false&&yearValidWarZone(f,year));
 if(!selected.length)return;
 L.geoJSON({type:'FeatureCollection',features:selected},{
  renderer:contestedZoneRenderer,pane:'contestedZonePane',interactive:true,bubblingMouseEvents:false,
  style:()=>({color:mapTint('battle'),weight:2,opacity:.91,dashArray:'7 6',
   fill:true,fillColor:'url(#atlas-blue-violet-contested)',fillOpacity:.74,className:'atlas-contested-zone'}),
  onEachFeature:(feature,layer)=>{
   layer.bindTooltip('<strong>'+escapeHTML(feature.properties.name)+'</strong><div class="atlas-hover-summary">交战地区 · 查看史料</div>',
    {sticky:true,direction:'auto',pane:'eventTooltipPane',className:'atlas-hover'});
   layer.on('click',e=>{if(e.originalEvent)L.DomEvent.stopPropagation(e.originalEvent);openTerritoryDossier(feature,'contested')});
  }
 }).addTo(groups.contestedZones);
 ensureContestedHatch();
}
function renderWartimeControls(){
 groups.wartimeControl.clearLayers();
 groups.garrisonHit.clearLayers();
 if(year<1540||!militaryControlPoints||!$('toggleControlAreas').checked)return;
 for(const f of militaryControlPoints.features||[]){
  const p=f.properties||{},coords=f.geometry?.coordinates;
  if(f.geometry?.type!=='Point'||!coords||year<p.year_end_start||year>p.year_end_stop)continue;
  const french=p.not_an_English_control_feature===true;
  const color=mapTint(french?'foreign_occupation':'administration');
  const center=[coords[1],coords[0]];
  const record=findPlaceAcrossChapters(p.stable_id);
  // At low/medium zoom the point symbol can fully cover its historically
  // unmeasured schematic locality polygon. Make the visible garrison ring
  // a second accessible entrance to that same area overview.
  const linkedOccupiedZone=!french?(occupiedZoneAreas?.features||[]).find(z=>
    z.properties?.zone_type==='occupied'&&z.properties?.stable_id===p.stable_id&&
    yearValidWarZone(z,year)):null;
  const showGarrisonInfo=e=>{
    if(e?.originalEvent)L.DomEvent.stopPropagation(e.originalEvent);
    if(linkedOccupiedZone)openTerritoryDossier(linkedOccupiedZone,'occupied');
    else if(record)openDossier(record,'place');
    else openTerritoryDossier(f,french?'historic':'occupied');
  };
  L.circleMarker(center,{renderer:wartimeRenderer,pane:'controlAreaPane',radius:map.getZoom()>=6?19:17,weight:3,
   color,opacity:.98,
   dashArray:french?'3 5':'6 4',fill:true,fillColor:color,fillOpacity:.09,
   className:french?'atlas-french-counterfort':'atlas-local-english-garrison',
   bubblingMouseEvents:false})
   .bindTooltip('<strong>'+escapeHTML(p.name||record?.name||'驻军据点')+'</strong><div class="atlas-hover-summary">'+
     escapeHTML(french?'法国守军 · 非英王控制':linkedOccupiedZone?'查看驻军与相关堡垒':'英军驻点 · 查看史料')+'</div>',
     {sticky:true,direction:'auto',pane:'eventTooltipPane',className:'atlas-hover',offset:[12,0]})
   .on('click',showGarrisonInfo)
   .addTo(groups.wartimeControl);
  // The actual map hit target sits just OUTSIDE the event hub. Not a
  // territorial radius: a screen-pixel interaction only, no SVG fill.
  L.circleMarker(center,{
    renderer:garrisonHitRenderer,pane:'garrisonHitPane',
    radius:map.getZoom()>=6?24:23,weight:9,
    color:mapTint(french?'foreign_occupation':'administration'),opacity:.001,fill:false,
    className:'atlas-garrison-hit',interactive:true,bubblingMouseEvents:false
  }).on('click',showGarrisonInfo)
   .bindTooltip('<strong>'+escapeHTML(p.name||record?.name||'军事据点')+
     '</strong><div class="atlas-hover-summary">点击了解该驻点的控制概况及史料</div>',
     {sticky:true,direction:'auto',pane:'eventTooltipPane',className:'atlas-hover'})
   .addTo(groups.garrisonHit);
 }
}
function renderHypotheses(){
 groups.hypotheses.clearLayers();
 if(year<1500||!$('toggleHypotheses').checked||!geographicHypotheses)return;
 // One legacy reference geometry appears once; the territory layer owns the matching envelope.
 L.geoJSON(geographicHypotheses,{
  filter:f=>{
   const p=f.properties||{},id=String(p.id||'');
   if(p.fill_authorized!==false||!p.valid_years?.includes(year))return false;
   return !($('toggleTerritorialFootprints').checked &&
    (id==='calais-1500-attested-sites-hull-only'||id==='irish-pale-1500-presentation-envelope'));
  },
  style:f=>{
   const id=String(f.properties?.id||'');
   const calais=id.startsWith('calais'),tournai=id.includes('TOURNAISIS');
   return {color:mapTint(calais?'administration':'charter'),
    weight:calais?3.4:2.7,dashArray:'7 5',opacity:.96,
    fill:f.geometry.type!=='LineString',fillColor:mapTint(calais?'administration':'charter'),
    fillOpacity:f.geometry.type==='LineString'?0:.08};
  },
  onEachFeature:(feature,layer)=>{
   const p=feature.properties||{};
   layer.bindTooltip('<strong>'+escapeHTML(p.public_title||'历史区域')+
    '</strong><div class="atlas-hover-summary">'+escapeHTML(readerCopy.clean(p.public_summary||''))+'</div>',
    {sticky:true,direction:'auto',pane:'eventTooltipPane',className:'atlas-hover',offset:[12,0]});
   layer.on('click',()=>openHypothesis(feature));
  }
 }).addTo(groups.hypotheses);
}
// A geography-first fallback for real pointer taps on Leaflet canvas/SVG roots.
// Transparent overlay viewports can receive the click without hitting a rendered
// path; resolve the year-valid historical feature at the map coordinate instead.
// Do not create geographic claims: this only queries the existing GeoJSON shapes.
function insideWarPolygon(ring,lon,lat){
 if(!Array.isArray(ring)||ring.length<3)return false;
 let inside=false;
 for(let i=0,j=ring.length-1;i<ring.length;j=i++){
  const a=ring[i],c=ring[j];
  if(((a[1]>lat)!==(c[1]>lat)) &&
   lon<((c[0]-a[0])*(lat-a[1])/(c[1]-a[1])+a[0]))inside=!inside;
 }
 return inside;
}
function featureContainsCoordinate(feature,lon,lat){
 const geometry=feature?.geometry;if(!geometry)return false;
 const polys=geometry.type==='Polygon'?[geometry.coordinates]:
  geometry.type==='MultiPolygon'?geometry.coordinates:[];
 return polys.some(rings=>Array.isArray(rings)&&rings.length>0 &&
  insideWarPolygon(rings[0],lon,lat) &&
  !rings.slice(1).some(hole=>insideWarPolygon(hole,lon,lat)));
}
function openMapTerritoryAt(latlng){
 if(year>=1800)return false;
 const lon=latlng.lng,lat=latlng.lat;
 if(year>=1540&&$('toggleControlAreas').checked&&$('toggleTerritorialFootprints').checked){
  const active=activeEnglishGarrisonIds();
  const occupied=(occupiedZoneAreas?.features||[]).find(f=>
   f.properties?.zone_type==='occupied'&&active.has(f.properties.stable_id)&&
   yearValidWarZone(f,year)&&featureContainsCoordinate(f,lon,lat));
  if(occupied){openTerritoryDossier(occupied,'occupied');return true;}
  const contested=(contestedZoneAreas?.features||[]).find(f=>
   f.properties?.zone_type==='contested'&&yearValidWarZone(f,year)&&
   featureContainsCoordinate(f,lon,lat));
  if(contested){openTerritoryDossier(contested,'contested');return true;}
  const reach=(warReachAreas?.features||[]).find(f=>
   f.properties?.zone_type==='war_reach_schematic'&&yearValidWarZone(f,year)&&featureContainsCoordinate(f,lon,lat));
  if(reach){openTerritoryDossier(reach,'war-reach');return true;}
 }
 if($('toggleTerritorialFootprints').checked){
  // Screen-space circle cues and layered SVGs may intercept precise clicks.
  // Try sourced active impact features BEFORE modern sovereignty background.
  const lookups=[
   [earlyRegionalAreas,'invasion-impact'],[followupRegionalAreas,'invasion-impact'],[centuryViolenceAreas,'invasion-impact'],
   [tenthInvasionImpactAreas,'invasion-impact'],
   [tenthLandRaidAreas,'invasion-impact'],
   [nineYearsWarImpact,'nine-years-war'],
   [eleventhInfluenceAreas,'historic'],
   [atlanticContactData,'atlantic-contact']
  ];
  if($('toggleControlAreas').checked){
   for(const [dataset,kind] of lookups){
    const target=(dataset?.features||[]).find(f=>{
     const p=f.properties||{};
     const visible=p.valid_years?.includes(year)||(p.start_year<=year&&year<=(p.display_through_year??p.end_year??year));
     return visible&&f.geometry?.type==='Polygon'&&featureContainsCoordinate(f,lon,lat);
    });
    if(target){openTerritoryDossier(target,target.properties?.zone_type==='crown_land_dispossession_policy_study'?'land-dispossession':
      (dataset===earlyRegionalAreas||dataset===followupRegionalAreas||dataset===centuryViolenceAreas?regionalFeatureKind(target.properties):kind));return true;}
   }
  }
  const historic=(territorialFootprints?.features||[]).find(f=>{
   const p=f.properties||{};
   if(year<p.start_year||year>p.observed_through_year||!featureContainsCoordinate(f,lon,lat))return false;
   return p.display_group==='control'?$('toggleControlAreas').checked:
    p.display_group==='political'?$('togglePoliticalRelations').checked:$('toggleHypotheses').checked;
  });
  if(historic){openTerritoryDossier(historic,'historic');return true;}
 }
 // Source-backed 17th-century envelopes sit below other historic map panes;
 // this coordinate hit-test also handles SVG/Canvas overlays intercepting their clicks.
 if(year>=1600&&$('toggleTerritorialFootprints').checked&&$('toggleControlAreas').checked){
  const candidates=seventeenthClaimsAtPoint(lon,lat).filter(f=>
   f.properties.map_presentation!=='optional_maximal_paper_claim'||$('showMaximalPaperCharters').checked);
  if(candidates.length){
   const span=f=>{const v=f.geometry.coordinates[0],xs=v.map(p=>p[0]),ys=v.map(p=>p[1]);return (Math.max(...xs)-Math.min(...xs))*(Math.max(...ys)-Math.min(...ys));};
   candidates.sort((a,b)=>span(a)-span(b));
   openTerritoryDossier(candidates[0],'seventeenth-claim',latlng);
   return true;
  }
 }
 if($('toggleKingdom').checked){
  const polity=sovereigntyReferenceAreas.find(x=>featureContainsCoordinate(x.feature,lon,lat));
  if(polity){openPolity(polity.group);return true;}
 }
 return false;
}
function updateVisibility(){
 for(const [id,group] of [['toggleKingdom',groups.kingdom],['toggleRoutes',groups.routes],['toggleCandidates',groups.candidate],['toggleClaims',groups.claim]]){
  if($(id).checked){if(!map.hasLayer(group))map.addLayer(group)}
  else if(map.hasLayer(group))map.removeLayer(group);
 }
 if(!map.hasLayer(groups.cluster))map.addLayer(groups.cluster);
}
// The chapter registry is the only authority for published decade cards.
// Future centuries remain navigable, but never render fictitious future atlas states.
const decadeForYear=y=>Math.floor(y/10)*10;
const storyPreviewChapterForDecade=d=>serialPreviewByDecade.has(d)&&d>=1600&&d<=availableYearCap()&&d%10===0?
 ({id:(Math.floor(d/100)+1)+'c-'+d,start:d,end:d+9,number:11+(d-1600)/10,
 label:window.AtlasChapterNarratives?.forDecade(d)?.title||(modernCenturyName(d)+'历史专题'),
 status:d>=1800?(serialPreviewByDecade.get(d).editorial_status==='published'?'published':'topic_preview'):
  d>=1700?'topic_preview':serialPreviewByDecade.get(d)?.dataset_id?.startsWith('seventeenth-century-')?'published_partial':'topic_preview'}):null;
const chapterForDecade=d=>chapterRegistry?.chapters?.find(c=>c.start<=d+9&&c.end>=d)||storyPreviewChapterForDecade(d);
const chapterForYear=y=>chapterRegistry?.chapters?.find(c=>c.start<=y&&y<=c.end)||
 (y>=1600&&y<=availableYearCap()?storyPreviewChapterForDecade(decadeForYear(y)):null);
// 1497–1499 is an exceptional prologue; normal pages align to 1500–1549 / 1550–1599.
const halfCenturyPageForYear=y=>y<1500?1490:Math.floor(y/50)*50;
const pageForBrowse=d=>d<=1490?1490:Math.floor(d/50)*50;
const clampBrowseDecade=d=>Math.max(1490,Math.min(2050,pageForBrowse(d)));
const adjacentHalfCenturyPage=(current,direction)=>current===1490&&direction>0?1550:
 current===1550&&direction<0?1500:clampBrowseDecade(current+direction*50);
function timelineStatus(message){$('timelineNotice').textContent=message||''}
function browseDecade(decade){
 browsingDecade=clampBrowseDecade(decade);
 renderTimelineNavigation();
 // Navigation is deliberately read-only until the reader selects published data.
 if(browsingDecade!==halfCenturyPageForYear(year))timelineStatus('仅浏览章节目录。地图仍显示'+year+'年；尚未发布的年代不能作为历史地图查看。');
 else timelineStatus('');
}
function browseCentury(century){
 const first=chapterRegistry.navigation.firstDecade;
 browseDecade(century===1400?1490:Math.max(first,century));
}
function renderTimelineAvailability(){
 const cap=availableYearCap();
 $('jumpYear').max=cap;
 $('timelineAvailability').textContent='可浏览至'+cap+'年';
 $('nextYear').disabled=year>=cap;
}
function renderTimelineNavigation(){
 if(!chapterRegistry)return;
 const cent=$('centuryNav'),start=chapterRegistry.navigation.firstCentury,end=chapterRegistry.navigation.lastCentury;
 const focusedControl=document.activeElement;
 const focusCentury=cent.contains(focusedControl)?focusedControl.dataset.century:null;
 const focusDecade=$('chapterTrack').contains(focusedControl)?focusedControl.dataset.decade:null;
 cent.innerHTML=Array.from({length:(end-start)/100+1},(_,i)=>{
  const century=start+i*100,chosen=Math.floor(browsingDecade/100)*100===century;
  // Also retain a subtle cue showing the period the map is actually displaying.
  const actual=Math.floor(year/100)*100===century;
  return '<button type="button" class="timeline-century'+(chosen?' viewing':'')+(actual?' map-current':'')+
   '" data-century="'+century+'" aria-pressed="'+chosen+'" title="'+(century+1)+'—'+(century+100)+'年 · 浏览世纪（不会改动地图）">'+(i+15)+'世纪</button>';
 }).join('');
 cent.querySelectorAll('button').forEach(btn=>btn.addEventListener('click',()=>browseCentury(Number(btn.dataset.century))));
 // The first chapter (1497–1509) occupies one fixed-width card on either
 // 15th/16th-century browser entry. Avoid the two-slot/one-slot size jump.
 const firstVisibleDecade=browsingDecade===1490?1500:browsingDecade;
 const frame=$('chapterTrack'),decades=Array.from({length:5},(_,i)=>firstVisibleDecade+i*10);
 // A chapter may span several decade slots (1497–1509). Display its card once.
 const renderedChapters=new Set();
 frame.innerHTML=decades.map((d,i)=>{
  if(d<chapterRegistry.navigation.firstDecade||d>chapterRegistry.navigation.lastDecade)
   return '<span class="chapter-placeholder" aria-hidden="true"></span>';
  const chapter=chapterForDecade(d),published=chapter?.status==='published',partial=chapter?.status==='published_partial',preview=chapter?.status==='topic_preview';
  if(chapter&&renderedChapters.has(chapter.id))return '';
  if(chapter)renderedChapters.add(chapter.id);
  const from=chapter?chapter.start:d,to=chapter?chapter.end:d+9;
  const onMap=!!chapter&&year>=from&&year<=to;
  return '<button type="button" class="chapter-segment'+(published?' published':partial?' published partial-century':preview?' published topic-preview':' unpublished')+
    (i===2?' centered':'')+(onMap?' active':'')+'" data-decade="'+d+
    '" aria-pressed="'+onMap+'" title="'+escapeHTML(published?'跳到'+Math.max(d,from)+'年：'+chapter.label:partial?'浏览'+from+'—'+to+'年已入库事件':preview?'浏览专题年表':'此十年无已发布年表')+'">'+
    '<span>'+(chapter?'第'+chapter.number+'章':'尚未发布')+'</span>'+
    '<small>'+from+'—'+to+(chapter&&(published||partial||preview)?' · '+escapeHTML(chapter.label):' · 尚未发布')+'</small></button>';
 }).join('');
 frame.querySelectorAll('button[data-decade]').forEach(btn=>btn.addEventListener('click',()=>{
  const decade=Number(btn.dataset.decade),chapter=chapterForDecade(decade);
  if(!chapter){
   timelineStatus(decade+'—'+(decade+9)+'年暂无地图资料，仍显示'+year+'年。');
   return;
  }
  const target=Math.max(decade,chapter.start);
  if(target>availableYearCap()){
   timelineStatus(target+'年暂无已加载地图，仍显示'+year+'年。');return;
  }
  stopPlay();setYear(target);
 }));
 $('browseDecadePrev').disabled=browsingDecade<=chapterRegistry.navigation.firstDecade;
 $('browseDecadeNext').disabled=browsingDecade>=2050;
 const currentChapter=chapterForYear(year);
 if(currentChapter){
  const slider=$('yearRange');
  slider.min=currentChapter.start;slider.max=currentChapter.end;slider.value=year;
  $('yearStartLabel').textContent=currentChapter.start;
  $('yearEndLabel').textContent=currentChapter.end;
 }
 const nextPageChapter=storyPreviewChapterForDecade(1850);
 $('latestPreviewChapter').hidden=browsingDecade!==1800||!nextPageChapter;
 renderTimelineAvailability();
 if(focusCentury!=null)cent.querySelector('[data-century="'+focusCentury+'"]')?.focus({preventScroll:true});
 if(focusDecade!=null)frame.querySelector('[data-decade="'+focusDecade+'"]')?.focus({preventScroll:true});
}
function setYear(v){
 const value=Number(v);
 if(v===null||String(v).trim()===''||!Number.isFinite(value)){
  $('jumpYear').value=year;$('yearRange').value=year;
  timelineStatus('请输入有效年份。');return false;
 }
 const requested=Math.round(value);
 const next=Math.max(1497,Math.min(availableYearCap(),requested));
 const chosen=next>=1600?serialPreviewByDecade.get(decadeForYear(next)):next>=1590?atlasEleventh:next>=1580?atlasTenth:next>=1570?atlasNinth:next>=1560?atlasEighth:next>=1550?atlasSeventh:next>=1540?atlasSixth:next>=1530?atlasFifth:next>=1520?atlasFourth:next>=1510?atlasThird:atlasFirstMerged;
 if(!chosen){
  $('jumpYear').value=year;$('yearRange').value=year;
  timelineStatus(next+'年的事件暂未加载，地图仍显示'+year+'年。');return false;
 }
 // Only the reviewed LR02 period may retain its archive while the year changes.
 // Its narrative, cross-year rows and geometry are fixed; update only the dated
 // status in the existing open/closed details, without resetting reader scroll.
 const lr02YearChange=next!==year&&selected==='LR02'&&isLR02Period(longRouteById(selected));
 const retainedLR02=lr02YearChange?longRouteAt('LR02',next):null;
 if(next!==year){cancelMapFocus();window.HistoryStories?.onYearChanged?.();
  if(retainedLR02)selectedItemYear=next;
  else if(longRouteById(selected))resetDossier(undefined,lr02YearChange);
 }
 const zoomCap=next>=1700?streetZoom:regionalZoom;
 if(map.getMaxZoom()!==zoomCap)map.setMaxZoom(zoomCap);
 $('jumpYear').value=next;
 if(next>=1600){
  const changed=next!==year;
  if(selectedItemYear!==null&&selectedItemYear>next){
   window.HistoryStories?.onReset?.();
   selected='';selectedItemYear=null;
   $('dossierBody').innerHTML='<div class="dossier-kicker">历史专题 · '+next+'年</div><h2>当年历史</h2><p>请选择历史事件。</p>';
  }
  if(atlas&&chosen!==atlas)$('showFullChapterArchive').checked=false;
  year=next;atlas=chosen;
  if(lr02YearChange){
   if(retainedLR02){
    const status=$('dossierBody').querySelector('[data-lr02-year-status]');
    if(status)status.textContent=periodRouteStatus(retainedLR02,year);
   }
   window.HistoryStories?.onLR02YearChanged?.(retainedLR02);
  }
  updateDossierMapAction();
  $('bigYear').textContent=year;$('timeYear').textContent=year;
  const decadeTotal=atlas.events.length;
  const observed=atlas.events.filter(e=>occurredByYear(e,year)).length;
  const fresh=atlas.events.filter(e=>e.category!=='status'&&Number(e.year)===year).length;
  const centuryLabel=modernCenturyName(year);
  const chapterStory=window.AtlasChapterNarratives?.forDecade(year);
  if(chapterStory){
   $('chapterTitlePrimary').textContent=chapterStory.primary;
   $('chapterTitleSecondary').textContent=chapterStory.secondary;
   $('chapterIntro').textContent=chapterStory.intro;
  }else{
   $('chapterTitlePrimary').textContent=centuryLabel;
   $('chapterTitleSecondary').textContent=year>=1700?'殖民扩张与抵抗':'历史专题';
   $('chapterIntro').textContent='本十年收录'+decadeTotal+'项历史记录。';
  }
  $('factA').textContent=decadeTotal;
  $('factB').textContent=observed;
  $('factC').textContent=fresh;
  $('factADesc').textContent='本章事件';
  $('factBDesc').textContent='截至本年的记录';
  $('factCDesc').textContent='本年新增事件';
  $('periodTitle').textContent=chapterStory?.title||(centuryLabel+'历史专题');
  const ch=chapterForYear(year);
  $('chapterNav').textContent=ch?'历史地图 · 第'+ch.number+'章':'历史地图';
  $('chapterNavName').textContent=chapterStory?.title||ch?.label||'历史事件';
  $('chapterLabel').textContent=ch?'第'+ch.number+'章 · '+ch.start+'—'+ch.end:'历史年表';
  browsingDecade=halfCenturyPageForYear(year);
  renderTimelineNavigation();timelineStatus('');
  for(const [name,layer] of Object.entries(groups))if(name!=='kingdom')layer.clearLayers();
  if(map.hasLayer(groups.kingdom))map.removeLayer(groups.kingdom);
  $('historicalRegionGuide').hidden=true;
  renderEventList();renderPoints();renderSeventeenthSpatialEvidence();renderSeventeenthColonialClaims();renderSeventeenthRegionalStudies();renderEighteenthAcadiaControlCores();renderEighteenthReviewEvidenceCores();
  renderNineteenthSpatial();
  window.historicOverlapDossier?.render?.();
  // The serial setYear branch bypasses refreshHistoricalLayers; redraw annual 18C surfaces here.
  window.eighteenthSpatial?.render?.();window.eighteenthMassSpatial?.render?.();window.eighteenthBatch36Spatial?.render?.();window.eighteenthBatch37Spatial?.render?.();window.eighteenthBatch38Spatial?.render?.();window.eighteenthBatch39Spatial?.render?.();window.eighteenthEditor36FiveZ?.render?.();window.eighteenthEditor37FiveAA?.render?.();window.eighteenthEditor37FiveAB?.render?.();window.eighteenthEditor37FiveAC?.render?.();window.eighteenthEditor38FiveAD?.render?.();window.eighteenthEditor39FiveAE?.render?.();window.eighteenthEditor45FiveAK?.render?.();window.eighteenthOverlapDossier?.render?.();
  if(changed)$('eventList').scrollTop=0;
  $('prevYear').disabled=false;
  return;
 }
 if($('toggleKingdom').checked&&!map.hasLayer(groups.kingdom))map.addLayer(groups.kingdom);
 // Keep map viewport and open dossier; avoid displaying a selected event from the future.
 if(selectedItemYear!==null&&selectedItemYear>next){
  window.HistoryStories?.onReset?.();
  selected='';selectedItemYear=null;
  $('dossierBody').innerHTML='<div class="dossier-kicker">历史地图 · '+next+'年</div><h2>当年历史</h2><p>请选择此时已发生的历史记录。</p>';
 }
 // Explicit focus is cleared consistently for all centuries above.
 // Full-archive preview belongs to one chapter; never carry future events into the next.
 if(atlas&&chosen!==atlas)$('showFullChapterArchive').checked=false;
 const changedYear=year!==next;
 year=next;atlas=chosen;
 if(lr02YearChange)window.HistoryStories?.onLR02YearChanged?.(null);
 updateDossierMapAction();
 $('bigYear').textContent=year;$('timeYear').textContent=year;
 const first=year<1500,second=year>=1500&&year<1510,third=year>=1510&&year<1520,fourth=year>=1520&&year<1530,fifth=year>=1530&&year<1540,sixth=year>=1540&&year<1550,seventh=year>=1550&&year<1560,eighth=year>=1560&&year<1570,ninth=year>=1570&&year<1580,tenth=year>=1580&&year<1590,eleventh=year>=1590;
 $('chapterTitlePrimary').textContent=sixth?'布洛涅与':fifth?'王权与':fourth?'边区与':third?'王冠越过':second?'通往未知海岸':'大西洋彼岸';
 $('chapterTitleSecondary').textContent=sixth?'英苏边境':fifth?'边区变动':fourth?'远航':third?'海峡':second?'的第二程':'的第一道声索';
 $('chapterIntro').textContent=sixth?(typeof atlasSixth.intro==='string'?atlasSixth.intro:atlasSixth.intro?.description||''):fifth?(typeof atlasFifth.intro==='string'?atlasFifth.intro:atlasFifth.intro?.description||''):fourth?(typeof atlasFourth.intro==='string'?atlasFourth.intro:atlasFourth.intro?.description||''):third?atlasThird.intro.description:second?atlasLater?.intro.description||atlasFirstMerged.intro:earlyIntro;
 $('factA').textContent=sixth?(year>=1544?'布洛涅':'加来'):fifth?'加来':fourth?'加来':third?(year>=1513?'1513':'—'):second?'加来':'0';
 $('factADesc').innerHTML=sixth?(year>=1544?'英军占领布洛涅<br>局部驻军持续':'加来英王据点<br>仍在控制'):fifth?'英王驻军据点<br>持续控制':fourth?'英王控制核心<br>持续存在':third?(year>=1513?'弗洛登战役<br>苏格兰国王阵亡':''):second?'英王在法国的<br>控制据点':'已证实北美<br>永久殖民据点';
 $('factB').textContent=sixth?(year>=1547?'1547':year>=1544?'1544':'—'):fifth?(year>=1534?'1534':'—'):fourth?(year>=1523?'1523':'—'):third?(year>=1513?'1513':'—'):second?(year>=1502?'1502':'—'):'1497';
 $('factBDesc').innerHTML=sixth?(year>=1547?'苏格兰边区<br>英军临时据点':year>=1544?'法国布洛涅<br>英军夺城':''):fifth?(year>=1534?'都柏林防守<br>基尔代尔叛乱':''):fourth?(year>=1523?'边区战事':''):third?(year>=1513?'英军占领<br>图尔奈':''):second?(year>=1502?'英格兰与苏格兰<br>缔结和约':''):'英格兰远航<br>抵达北美沿岸';
 $('factC').textContent=sixth?(year>=1549?'1549':year>=1546?'1546':'—'):fifth?(year>=1535?'1535':'—'):fourth?(year>=1527?'1527':'—'):third?(year>=1519?'1519':'—'):second?(year>=1504?'1504':'—'):(year>=1498?'1498':'—');
 $('factCDesc').innerHTML=sixth?(year>=1549?'外围堡垒失守<br>布洛涅仍英占':year>=1546?'法国外围英军<br>增筑堡垒':''):fifth?(year>=1535?'梅努斯城堡<br>王室攻取':''):fourth?(year>=1527?'北美远航':''):third?(year>=1519?'英军撤离<br>图尔奈':''):second?(year>=1504?'爱尔兰<br>诺克多战役':''):(year>=1498?'第二次远航<br>后续出航':'');
 $('periodTitle').textContent=sixth?(year>=1547?'爱德华六世 · 英格兰王国':'亨利八世 · 英格兰王国'):fifth?'亨利八世 · 英格兰王国':fourth?'亨利八世 · 英格兰王国':third?'亨利八世 · 英格兰王国':second?(year===1509?'亨利八世 · 王位更替':'亨利七世 · 英格兰王国'):(year===1497?'亨利七世 · 首次远航':year===1498?'亨利七世 · 第二次远航':'亨利七世 · 英格兰王国');
 if(seventh){
  $('chapterTitlePrimary').textContent='撤军、殖民与';
  $('chapterTitleSecondary').textContent='加来失守';
  $('chapterIntro').textContent=atlasSeventh.intro||'';
  $('factA').textContent=year>=1558?'法国接管':'加来';
  $('factADesc').innerHTML=year>=1558?'英王大陆边区驻军<br>1558年结束':'英王加来边区驻军<br>延续至1557年底';
  $('factB').textContent=year>=1556?'1556':'1550';
  $('factBDesc').innerHTML=year>=1556?'爱尔兰中部殖民<br>设郡与地方抵抗':'布洛涅与苏格兰<br>英军撤离';
  $('factC').textContent=year>=1558?'1558':year>=1555?'1555':'—';
  $('factCDesc').innerHTML=year>=1558?'法国攻取加来<br>及吉讷':year>=1555?'西非人口奴役<br>与莫斯科贸易':'';
  $('periodTitle').textContent=year<=1552?'爱德华六世 · 英格兰王国':year<=1557?'玛丽一世 · 英格兰王国':'伊丽莎白一世 · 英格兰王国';
 }
 if(eighth){
  $('chapterTitlePrimary').textContent='奴隶贸易与';
  $('chapterTitleSecondary').textContent='大西洋掠夺';
  $('chapterIntro').textContent=atlasEighth.intro;
  $('factA').textContent=year>=1563?'法国收复':year>=1562?'英军驻城':'—';
  $('factADesc').innerHTML=year>=1563?'1563勒阿弗尔<br>法军收复':year>=1562?'1562勒阿弗尔<br>英军短期驻城':'苏格兰主权<br>持续独立';
  $('factB').textContent=year>=1567?'1567':year>=1564?'1564':year>=1562?'1562':'—';
  $('factBDesc').innerHTML='西非人口奴役<br>与跨大西洋贩运';
  $('factC').textContent=year>=1569?'1569':year>=1568?'1568':'—';
  $('factCDesc').innerHTML=year>=1569?'爱尔兰地方反抗<br>与王室镇压':year>=1568?'英西海战<br>第三次奴役航次':'';
  $('periodTitle').textContent='伊丽莎白一世 · 英格兰王国';
 }
 if(ninth){
  $('chapterTitlePrimary').textContent='殖民暴力与';
  $('chapterTitleSecondary').textContent='海外掠夺';
  $('chapterIntro').textContent=atlasNinth.intro;
  $('factA').textContent=year>=1575?'拉斯林':year>=1574?'贝尔法斯特':year>=1572?'阿兹':'—';
  $('factADesc').innerHTML=year>=1575?'1575英军屠杀<br>守军与避难平民':year>=1574?'1574英军屠杀<br>盖尔居民':'阿兹私人殖民<br>遭遇当地抵抗';
  $('factB').textContent=year>=1579?'1579':year>=1576?'1576':'—';
  $('factBDesc').innerHTML=year>=1579?'德雷克金银劫掠<br>德斯蒙德战争':year>=1576?'洛赫雷英军驻堡<br>1579前持续':'';
  $('factC').textContent=year>=1578?'1578':year>=1577?'1577':'—';
  $('factCDesc').innerHTML='因纽特人遭绑架<br>北极矿业失败';
  $('periodTitle').textContent='伊丽莎白一世 · 英格兰王国';
 }
 if(tenth){
  $('chapterTitlePrimary').textContent='焦土、奴役与';
  $('chapterTitleSecondary').textContent='殖民地契';
  $('chapterIntro').textContent=atlasTenth.intro;
  $('factA').textContent=year>=1586?'1586':'1580';
  $('factADesc').innerHTML=year>=1586?'芒斯特殖民地契<br>土地没收制度':'斯梅里克大屠杀<br>洛赫雷收复';
  $('factB').textContent=year>=1587?'1587':year>=1585?'1585':'—';
  $('factBDesc').innerHTML=year>=1587?'罗阿诺克第二批<br>殖民定居':year>=1585?'罗阿诺克殖民者<br>焚毁原住民村落':'';
  $('factC').textContent=year>=1589?'1589':year>=1586?'1586':'—';
  $('factCDesc').innerHTML=year>=1589?'英军袭掠<br>拉科鲁尼亚与维戈':year>=1586?'德雷克舰队掠夺<br>加勒比港口':'';
  $('periodTitle').textContent='伊丽莎白一世 · 英格兰王国';
 }
 if(eleventh){
  $('chapterTitlePrimary').textContent='镇压、反抗与';
  $('chapterTitleSecondary').textContent='跨洋劫掠';
  $('chapterIntro').textContent=atlasEleventh.intro;
  $('factA').textContent=year>=1598?'1598':year>=1594?'1594':'1590';
  $('factADesc').innerHTML=year>=1598?'黄福特战役<br>英军丧失驻堡':year>=1594?'九年战争<br>英军夺堡与抵抗':'爱尔兰军政扫荡<br>镇压地方领主';
  $('factB').textContent=year>=1596?'1596':year>=1595?'1595':'—';
  $('factBDesc').innerHTML=year>=1596?'英荷军队攻掠加的斯':year>=1595?'累西腓短期被掠<br>贸易货物遭夺':'';
  $('factC').textContent=year>=1599?'1599':year>=1598?'1598':'—';
  $('factCDesc').innerHTML=year>=1599?'卡希尔夺堡<br>埃塞克斯爱尔兰战事':year>=1598?'圣胡安短暂占领<br>撤军后归西班牙':'';
  $('periodTitle').textContent='伊丽莎白一世 · 英格兰王国';
 }
 // Use publication manifest chapter numbering; historical archive files retain legacy IDs.
 const displayChapter=chapterForYear(year);
 if(displayChapter){
  const numerals=['','一','二','三','四','五','六','七','八','九','十'];
  const heading='第'+(numerals[displayChapter.number]||displayChapter.number)+'章';
  $('chapterNav').textContent='历史地图 · '+heading;
  $('chapterNavName').textContent=displayChapter.label;
  $('chapterLabel').textContent=heading+' · '+displayChapter.start+'—'+displayChapter.end;
  if(year<1510){
   $('chapterTitlePrimary').textContent='大西洋远航与';
   $('chapterTitleSecondary').textContent='王室扩张';
   $('chapterIntro').textContent=atlasFirstMerged.intro;
  }
 }
 browsingDecade=halfCenturyPageForYear(year);renderTimelineNavigation();timelineStatus('');
 $('timelineNotice').textContent='';
 // 1599 and earlier use the Tudor atlas; explicitly clear the 17C-only panes.
 // The Tudor setYear branch does not call refreshHistoricalLayers(), so old
 // colonial charter points, physical islands and research frames could persist.
 renderSeventeenthColonialClaims();renderSeventeenthRegionalStudies();
 renderEventList();renderTerritories();renderControlAreas();renderPoliticalRelationAreas();renderPoints();renderHypotheses();renderWartimeVicinities();renderWarReachCorridors();renderContestedZones();renderWartimeControls();renderSeventhControlSites();renderArchaeologyReferences();renderEighthControlSites();renderEighthCoastalActivity();renderNinthControlSites();renderTenthControlSites();renderTenthInvasionImpactAreas();renderTenthLandRaidImpactAreas();renderEleventhControlCores();renderEleventhInfluenceAreas();renderNineYearsWarImpact();renderAtlanticContactSites();renderChapter11ActionLinks();renderEarlyRegionalImpactAreas();renderHistoricalRegionGuide();
 renderNineteenthSpatial();
 window.historicOverlapDossier?.render?.();
 // Clear the 18C-only overlays when navigating back into the published 16C atlas.
 window.eighteenthSpatial?.render?.();window.eighteenthMassSpatial?.render?.();window.eighteenthBatch36Spatial?.render?.();window.eighteenthBatch37Spatial?.render?.();window.eighteenthBatch38Spatial?.render?.();window.eighteenthBatch39Spatial?.render?.();window.eighteenthEditor36FiveZ?.render?.();window.eighteenthEditor37FiveAA?.render?.();window.eighteenthEditor37FiveAB?.render?.();window.eighteenthEditor37FiveAC?.render?.();window.eighteenthEditor38FiveAD?.render?.();window.eighteenthEditor39FiveAE?.render?.();window.eighteenthEditor45FiveAK?.render?.();window.eighteenthOverlapDossier?.render?.();
 if(changedYear)$('eventList').scrollTop=0;
  $('prevYear').disabled=year<=1497;
}
function syncPlaybackButton(playing){
 const btn=$('playBtn');btn.textContent=playing?'Ⅱ':'▶';
 btn.setAttribute('aria-label',playing?'暂停时间轴':'播放时间轴');
 btn.setAttribute('aria-pressed',String(playing));
}
function stopPlay(){if(timer!==null){clearInterval(timer);timer=null;}syncPlaybackButton(false);}
function togglePlay(){
 if(timer!==null){stopPlay();return;}
 if(year>=availableYearCap()){setYear(1497);if(year!==1497)return;}
 if(year>=availableYearCap()){timelineStatus('当前没有后续已加载年份。');return;}
 syncPlaybackButton(true);
 timer=setInterval(()=>{
  if(year>=availableYearCap()){stopPlay();return;}
  const before=year;setYear(before+1);
  if(year===before||year>=availableYearCap())stopPlay();
 },1250);
}
async function loadKingdomBoundaries(){
 // ONS regional geometry is MODERN and only a geographic reference, never a 1497 boundary reconstruction.
 try{
  if(typeof topojson==='undefined')throw new Error('TopoJSON decoder unavailable');
  const uri='data/modern-uk-regions.topojson';
  const res=await fetch(uri);if(!res.ok)throw new Error('HTTP '+res.status);
  const topology=await res.json();
  const objects=topology.objects||{};
  const first=objects[Object.keys(objects)[0]];if(!first)throw new Error('No TopoJSON geometry');
  let geo=topojson.feature(topology,first);
  const features=geo.type==='FeatureCollection'?geo.features:[geo];
  sovereigntyReferenceAreas=[];
  let count=0;
  for(const f of features){
   const p=Object.values(f.properties||{}).filter(v=>typeof v==='string').join(' ').toLowerCase();
   let group=null;
   if(p.includes('scotland'))group='scotland';
   else if(p.includes('wales'))group='wales';
   else if(/north east|north west|yorkshire|east midlands|west midlands|east of england|london|south east|south west/.test(p))group='england';
   if(!group)continue;
   sovereigntyReferenceAreas.push({feature:f,group});
   count++;
   const c=mapTint(group==='scotland'?'scottish':'administration');
   const layer=L.geoJSON(f,{renderer:sovereigntyRenderer,pane:'sovereigntyPane',interactive:true,bubblingMouseEvents:false,
     style:{color:c,weight:group==='wales'?1.8:1.4,dashArray:group==='wales'?'6 5':null,fillColor:c,fillOpacity:group==='scotland'?.25:group==='wales'?.18:.35,opacity:.95},
     onEachFeature:(_feature,shape)=>shape.on('click',e=>{
       if(e.originalEvent)L.DomEvent.stopPropagation(e.originalEvent);
       openPolity(group);
     })
    }).addTo(groups.kingdom);
  }
  if(!count)throw new Error('Region names could not be decoded');
  hideWarning();
 }catch(err){console.warn('Modern background geography unavailable',err);}
}
function openPolity(group){
 const p=(atlasEarly||atlasFirstMerged)?.polities?.find(x=>x.id===(group==='scotland'?'scotland':'england'));if(!p)return;
 const title=group==='wales'?'英王治下的威尔士':p.name;
 const isScotland=group==='scotland';
 const text=isScotland?
  (year>=1567?'1567年玛丽女王被迫退位，幼王詹姆斯六世继位；1568年朗赛德等内战仍属于苏格兰王国内部的权力斗争，国家并未被英格兰兼并。':year>=1561?'1561年玛丽女王返回苏格兰执政，王国主权始终独立；法军此前驻守的军堡不能等同法国或英国吞并苏格兰。':year>=1560?'1560年利斯围城与条约使法国驻军撤离，英军亦撤出，苏格兰继续保持独立。':year>=1542?'1542年詹姆斯五世去世，玛丽女王继承苏格兰王位，国内由摄政机构与王国贵族参与治理。1540年代英格兰在若干城堡驻军，苏格兰王国整体仍独立。':year>=1513?'1513年弗洛登战役中詹姆斯四世阵亡，幼王詹姆斯五世继位。苏格兰由摄政机构与王国贵族参与治理，继续保持独立王权。':'詹姆斯四世统治下的苏格兰王国由王室、议会、贵族和地方氏族共同参与治理。'):
  (year>=1558?'1558年加来、吉讷已被法国夺取，英王在法国大陆的旧驻军控制告终。苏格兰仍是独立王国，英王在爱尔兰的殖民军堡只涉及有限据点。':year>=1550?'1550年布洛涅归还法国，苏格兰布劳蒂等英占军堡被夺回；英王继续在加来、吉讷驻军直至1558年，苏格兰国家主权并未中断。':year>=1547?'爱德华六世于1547年继承英格兰王位。英军继续驻守加来和布洛涅，并在苏格兰部分城堡驻军；英军局部占领没有使苏格兰王国整体归属英格兰。':year>=1509?'亨利八世统治英格兰，英王在加来驻有官员和军队，并通过地方贵族及都柏林机构管理爱尔兰的部分区域。':'都铎王朝英王统治英格兰本土，王室在加来设有军政机构，爱尔兰的部分区域由王室委任地方官员治理。');
 const sources=(p.source_ids||[]).concat(isScotland&&year>=1513?['NRS-FLODDEN']:[]).concat(isScotland&&year>=1542?['SC-HES-2022-HADDINGTON']:[]);
 $('dossierBody').innerHTML='<div class="dossier-kicker">历史国家 · '+year+'年</div><h2>'+escapeHTML(title)+'</h2><p>'+escapeHTML(text)+'</p>'+listSources(sources,p);
 openPanel('dossier');
}
async function boot(){
 const chapterRequest=fetch('data/chapters.json',{cache:'no-store'}).catch(()=>null);
 const periods=[[1800,1819,'published'],...modernPreviewDecades.map(from=>[from,from+9,'editorial_review'])];
 const modernRequests=enableModernPreview?periods.map(([from,end])=>
  fetchModernAtlas(from,end).catch(error=>{console.warn('Modern chronology unavailable for '+from,error);return null;})):[];
 const modernTerritoryRequests=enableModernPreview?[
  'data/nineteenth-century-territorial-areas.geojson',
  'data/nineteenth-century-territorial-areas-batch2.geojson',
  'data/nineteenth-century-territorial-areas-batch3.geojson',
  'data/nineteenth-century-territorial-areas-batch4.geojson',
  'data/nineteenth-century-territorial-areas-batch5.geojson',
  'data/nineteenth-century-territorial-areas-batch6.geojson',
  'data/nineteenth-century-territorial-areas-batch7.geojson',
  'data/twentieth-century-territorial-areas.geojson',
  'data/cshapes-20c/south-east-asia.geojson',
  'data/cshapes-20c/sudan-uganda.geojson',
  'data/cshapes-20c/east-africa.geojson',
  'data/cshapes-20c/west-africa.geojson',
  'data/cshapes-20c/southern-africa.geojson',
  'data/cshapes-20c/middle-east.geojson',
  'data/cshapes-20c/gulf-south-arabia.geojson',
  'data/cshapes-20c/caribbean-pacific.geojson',
  'data/cshapes-20c/dominions.geojson',
  'data/twentieth-century-territorial-islands-batch2.geojson',
  'data/twentieth-century-territorial-local-batch3.geojson',
  'data/twentieth-century-india-provinces-1900-1930.geojson',
  'data/twentieth-century-india-provinces-1931-1946.geojson',
  'data/twentieth-century-territorial-local-batch6.geojson',
  'data/twentieth-century-territorial-canada-batch7.geojson'
 ].map(path=>fetch(path,{cache:'no-store'}).then(response=>{
  if(!response.ok)throw new Error('HTTP '+response.status);
  return response.json();
 }).catch(error=>{console.warn('Nineteenth-century territory areas not loaded: '+path,error);return null;})):[];
 const drakeRequest=fetch('data/drake-circumnavigation-1577-1580.json',{cache:'no-store'}).catch(()=>null);
 try{
  const legacyRequest=Promise.all([
    fetch('data/atlas-1497-1500.json',{cache:'no-store'}),
    fetch('data/atlas-1500-1509.json',{cache:'no-store'}),
    fetch('data/atlas-1510-1519.json',{cache:'no-store'}),
    fetch('data/atlas-1520-1529.json',{cache:'no-store'}),
    fetch('data/atlas-1530-1539.json',{cache:'no-store'}),
    fetch('data/atlas-1540-1549.json',{cache:'no-store'}),
    fetch('data/atlas-1550-1559.json',{cache:'no-store'}),
    fetch('data/atlas-1560-1569.json',{cache:'no-store'}),
    fetch('data/atlas-1570-1579.json',{cache:'no-store'}),
    fetch('data/atlas-1580-1589.json',{cache:'no-store'}),
    fetch('data/atlas-1590-1599.json',{cache:'no-store'})
  ]).catch(()=>[]);
  const combinedRequest=fetch('data/atlas-1497-1509.json',{cache:'no-store'});
  const combinedRes=await combinedRequest;
  if(!combinedRes.ok)throw new Error('第一章节未正确加载');
  atlasFirstMerged=await combinedRes.json();
  if(!Array.isArray(atlasFirstMerged.events)||!Array.isArray(atlasFirstMerged.places))throw new Error('第一章结构错误');
  for(const source of atlasFirstMerged.sources||[])sourcesById.set(source.id,source);
  const chapterRes=await chapterRequest;
  if(!chapterRes?.ok)throw new Error('章节目录未正确加载');
  chapterRegistry=await chapterRes.json();
  if(!Array.isArray(chapterRegistry?.chapters)||!chapterRegistry.chapters.length)throw new Error('历史章节目录为空');
  const ordered=chapterRegistry.chapters;
  if(ordered.some((c,i)=>c.status!=='published'||!Number.isInteger(c.start)||!Number.isInteger(c.end)||c.end<c.start||(i>0&&c.start!==ordered[i-1].end+1)))throw new Error('历史章节时间顺序或审核状态错误');
  lastPublishedYear=ordered[ordered.length-1].end;
  $('showFullChapterArchive').checked=false;
  if(initialYear<1510)setYear(initialYear);
  else renderTimelineNavigation();
  if(modernRequests.length){
   for(const [i,[from,end,status]] of periods.entries()){
    const records=await modernRequests[i];
    if(!records)break;
    try{loadModernAtlas(from,end,status,records);}
    catch(error){console.warn('Modern chronology validation failed for '+from,error);break;}
   }
   for(const modernTerritories of await Promise.all(modernTerritoryRequests)){
    if(!modernTerritories||!nineteenthSpatial)continue;
    try{loadNineteenthTerritorialAreas(modernTerritories);}
    catch(error){console.warn('Nineteenth-century territory areas not loaded',error);}
   }
   if(!atlas&&initialYear>=1800&&nineteenthAtlasEnd)setYear(initialYear);
   renderTimelineNavigation();
  }
  const [res,laterRes,thirdRes,fourthRes,fifthRes,sixthRes,seventhRes,eighthRes,ninthRes,tenthRes,eleventhRes]=await legacyRequest;
  if(!res?.ok||!laterRes.ok||!thirdRes.ok||!fourthRes.ok||!fifthRes.ok||!sixthRes.ok||!seventhRes.ok||!eighthRes.ok||!ninthRes.ok||!tenthRes.ok||!eleventhRes.ok)throw new Error('历史切片未正确加载');
  atlasEarly=await res.json();
  atlasLater=await laterRes.json();
  atlasThird=await thirdRes.json();
  atlasFourth=await fourthRes.json();
  atlasFifth=await fifthRes.json();
   atlasSixth=await sixthRes.json();
  atlasSeventh=await seventhRes.json();
  atlasEighth=await eighthRes.json();
  atlasNinth=await ninthRes.json();
  atlasTenth=await tenthRes.json();
  atlasEleventh=await eleventhRes.json();
  for(const dataset of [atlasEarly,atlasLater,atlasThird,atlasFourth,atlasFifth,atlasSixth,atlasSeventh,atlasEighth,atlasNinth,atlasTenth,atlasEleventh])
   for(const source of dataset.sources||[])sourcesById.set(source.id,source);
  if(!atlas&&initialYear>=1510&&initialYear<1600)setYear(initialYear);
  const drakeRes=await drakeRequest;
  if(!drakeRes?.ok)throw new Error('德雷克环球航线补丁数据未能加载');
  drakeCircumnavigation=await drakeRes.json();
  if(drakeCircumnavigation.voyage_id!=='drake-circumnavigation-1577-1580'||
     !Array.isArray(drakeCircumnavigation.routes)||!Array.isArray(drakeCircumnavigation.duplicate_old_route_ids)||
     drakeCircumnavigation.routes.length!==14||!window.AtlasVoyageGeometry)
   throw new Error('德雷克1577—1580航线补丁结构错误');
  // Ten partial 17th-century decades; the original 1497-1599 chapters remain
  // immutable. The published Glencoe event gets one stable extra ID in 1692.
  try{
   const decades=Array.from({length:10},(_,i)=>1600+i*10);
   const pairs=await Promise.all(decades.map(async d=>{
    const response=await fetch('data/atlas-'+d+'-'+(d+9)+'.json',{cache:'no-store'});
    if(!response.ok)throw new Error('17c decade source file unavailable '+d);
    const ds=await response.json();
    if(ds.period?.from!==d||ds.period?.to!==d+9||!Array.isArray(ds.events)||!Array.isArray(ds.sources)||
       ds.colonial_polygons?.length||ds.places?.length||
       ds.events.some(e=>!Number.isInteger(e.year)||e.year<d||e.year>d+9||
         e.historical_control_boundary_verified!==false||e.actual_English_land_area_sqkm!==null))
     throw new Error('17c decade source or spatial error '+d);
    return [d,ds];
   }));
   const olderResponse=await fetch('data/stories/serial/chronology-preview-1600-1699.json',{cache:'no-store'});
   let existingGlencoe=null;
   if(olderResponse.ok){
    const older=await olderResponse.json();
    if(older.schema==='atlas-serial-chronology-preview-v1'){
     existingGlencoe=older.events?.find(e=>e.id==='E6-GLENCOE-1692')||null;
     for(const source of older.sources||[])sourcesById.set(source.id,source);
    }
   }
   for(const [decade,ds] of pairs){
    if(decade===1690&&existingGlencoe&&!ds.events.some(e=>e.id===existingGlencoe.id))
     ds.events.push(existingGlencoe);
    ds.events.sort((a,b)=>a.year-b.year||a.id.localeCompare(b.id));
    serialPreviewByDecade.set(decade,ds);
    for(const source of ds.sources)sourcesById.set(source.id,source);
   }
   serialPreviewAtlas={schema:'atlas-17c-source-linked-batch01',from_year:1600,to_year:1699};
   if(!atlas&&initialYear>=1600&&initialYear<1700)setYear(initialYear);
   renderTimelineNavigation();
   // Independent source-linked place/impact cues. No historical territory polygon.
   const spatialResponse=await fetch('data/seventeenth-century-spatial-evidence-1600-1699.geojson',{cache:'no-store'});
   try{
    if(!spatialResponse.ok)throw new Error('17c spatial source reference file missing');
    const spatialData=await spatialResponse.json();
    if(spatialData.type!=='FeatureCollection'||!Array.isArray(spatialData.features)||
       spatialData.features.some(f=>{
        const p=f.properties||{},a=f.geometry?.coordinates;
        return f.geometry?.type!=='Point'||!Array.isArray(a)||a.length!==2||
         !Number.isFinite(a[0])||!Number.isFinite(a[1])||Math.abs(a[0])>180||Math.abs(a[1])>90||
         !Number.isInteger(p.start_year)||!Number.isInteger(p.display_through_year)||
         p.start_year>p.display_through_year||
         !['economic_network','military_impact','local_governance','land_dispossession'].includes(p.display_kind)||
         p.historical_boundary_confirmed!==false||p.fill_authorized!==false||
         p.territorial_claim!==false||p.area_sqkm!==null||
         p.exclude_from_area_aggregation!==true||
         !p.source_urls?.length||!p.source_urls.every(u=>/^https:\/\//.test(u))||
         (p.episodes!=null&&(!Array.isArray(p.episodes)||!p.episodes.length||
          p.episodes.some(e=>!Number.isInteger(e.start_year)||!Number.isInteger(e.end_year)||
           e.start_year<p.start_year||e.end_year>p.display_through_year||
           e.start_year>e.end_year||!e.description||
           // Source-only law (e.g. documented Barbados 1688) has evidence but no
           // published Atlas event ID: do not erase ALL 1600s history or invent a link.
           !Array.isArray(e.related_event_ids)||
           (!e.related_event_ids.length&&e.source_only!==true)||
           (e.source_only===true&&e.related_event_ids.length!==0)||
           !Array.isArray(e.source_urls)||!e.source_urls.length||
           !e.source_urls.every(u=>/^https:\/\//.test(u)))));
       }))throw new Error('17c location reference failed no-invented-boundary gate');
    seventeenthSpatialEvidence=spatialData;
   }catch(error){console.warn('17C point overlays unavailable',error);}
   // A separate soft-fail boundary for optional reference envelopes: failure
   // must never erase the source-backed 1600–1699 event corpus or 44 point cues.
   try{
    const response=await fetch('data/seventeenth-century-regional-studies-1600-1699.geojson',{cache:'no-store'});
    if(!response.ok)throw new Error('17c regional studies file unavailable');
    const studyData=await response.json();
    const yearsValid=(p)=>Number.isInteger(p.start_year)&&Number.isInteger(p.end_year)&&
     p.start_year>=1600&&p.end_year<=1699&&p.start_year<=p.end_year;
    const coordsValid=(f)=>{
     const rings=f.geometry?.type==='Polygon'?f.geometry.coordinates:
      f.geometry?.type==='LineString'?[f.geometry.coordinates]:[];
     if(!rings.length)return false;
     return rings.every(r=>Array.isArray(r)&&r.length>=
       (f.geometry.type==='Polygon'?4:2)&&r.every(c=>Array.isArray(c)&&c.length===2&&
        Number.isFinite(c[0])&&Number.isFinite(c[1])&&Math.abs(c[0])<=180&&Math.abs(c[1])<=90)&&
       (f.geometry.type!=='Polygon'||JSON.stringify(r[0])===JSON.stringify(r[r.length-1])));
    };
    if(studyData.type!=='FeatureCollection'||studyData.metadata?.schema!=='atlas-17c-regional-studies-v1'||
       !Array.isArray(studyData.features)||!studyData.features.length||
       studyData.features.some(f=>{
        const p=f.properties||{};
        return !['Polygon','LineString'].includes(f.geometry?.type)||!coordsValid(f)||!yearsValid(p)||
         !['economic_network','land_dispossession','military_impact','local_governance'].includes(p.display_kind)||
         p.historical_boundary_confirmed!==false||p.fill_authorized!==false||
         p.territorial_claim!==false||p.area_sqkm!==null||
         p.exclude_from_area_aggregation!==true||
         !p.geometry_precision?.includes('not_')||!p.mapping_method||
         !p.source_urls?.length||!p.source_urls.every(u=>/^https:\/\//.test(u))||
         !p.related_event_ids?.length||!p.related_event_ids.every(id=>/^1[6][0-9][0-9]S-E\d{3}$/.test(id));
       }))throw new Error('17c regional study failed geometry/provenance guard');
    seventeenthRegionalStudies=studyData;
   }catch(studyError){
    seventeenthRegionalStudies=null;
    console.warn('17c optional study envelopes withheld; historic event and site layers remain usable',studyError);
   }
   // Source-backed MAXIMAL CLAIM layer: optional, independent, nonmetric, and never fused into Atlas occupied polygons.
   try{
    const res=await fetch('data/seventeenth-century-expansive-colonial-claims-1600-1699.geojson',{cache:'no-store'});
    if(!res.ok)throw new Error('macro claim map file unavailable');
    const data=await res.json(),safe=f=>{
     const p=f.properties||{},rings=f.geometry?.coordinates;
     return f.type==='Feature'&&f.geometry?.type==='Polygon'&&Array.isArray(rings)&&rings.length===1&&
      rings[0].length>=4&&JSON.stringify(rings[0][0])===JSON.stringify(rings[0].at(-1))&&
      rings[0].every(c=>Array.isArray(c)&&c.length===2&&Number.isFinite(c[0])&&
       Number.isFinite(c[1])&&Math.abs(c[0])<=180&&Math.abs(c[1])<=90)&&
      Number.isInteger(p.start_year)&&Number.isInteger(p.end_year)&&p.start_year>=1600&&
      p.end_year<=1699&&p.start_year<=p.end_year&&
      ['charter','company','island','conquest','administrative'].includes(p.display_class)&&
      p.boundary_verified===false&&p.historical_boundary_confirmed===false&&p.area_sqkm===null&&
      p.exclude_from_area_aggregation===true&&p.actual_military_control_polygon===false&&
      p.occupying_every_location_verified===false&&p.source_urls?.length>0&&
      p.source_urls.every(u=>/^https:\/\//.test(u));
    };
    if(data.type!=='FeatureCollection'||data.metadata?.schema!=='atlas-17c-expansive-claim-v1'||
       !Array.isArray(data.features)||data.features.length<10||data.features.some(f=>!safe(f)))
     throw new Error('reject unlabelled or non-source-backed political boundary');
    seventeenthColonialClaims=data;

    // Preserve all 53 seventeenth-century documentary source records unchanged.
    // 5AI replaces the on-screen drawing of 26 old padded rectangles only
    // if all 26 source-linked island / named-site footprints validate.
    try{
     const physical=await fetch('data/seventeenth-century-editor43-5ai-localized-geometries-1600-1699.geojson',{cache:'no-store'});
     if(!physical.ok)throw new Error('5AI source GIS missing '+physical.status);
     const q=await physical.json(),m=q.metadata||{};
     const originals=new Set([...data.features.map(f=>f.id),...(seventeenthRegionalStudies?.features||[]).map(f=>f.id)]);
     const cited=q.features||[],mapped=new Set(cited.map(f=>f.properties?.supersedes_visual_reference));
     if(q.type!=='FeatureCollection'||m.schema!=='atlas-17c-editor43-5ai-physical-islands-and-located-reference-sites-v1'||
       m.original_rectangular_source_ids_retired_from_display!==26||
       m.modern_physical_island_coastline_polygons!==4||
       cited.length!==m.new_features_count||mapped.size!==26||
       cited.some(f=>!originals.has(f.properties?.supersedes_visual_reference)||
        !['Polygon','Point'].includes(f.geometry?.type)||
        !f.properties?.source_urls?.length||f.properties.area_sqkm!==null||
        f.properties.historical_boundary_confirmed!==false||
        f.properties.territorial_claim!==false||
        f.properties.fill_authorized!==false||
        f.properties.start_year>f.properties.end_year)||
       !m.unique_original_source_ids?.every(id=>mapped.has(id))||
       cited.filter(f=>f.geometry.type==='Polygon').length!==4)
       throw new Error('5AI source-native coast and point crosswalk failed');
     seventeenth5aiRealGeometry=q;
    }catch(geoError){
     seventeenth5aiRealGeometry=null;
     console.warn('5AI localized shapes absent: original 17C archive geometry remains accessible',geoError);
    }
   }catch(err){
    seventeenthColonialClaims=null;
    console.warn('Wide legal paper-claim map withheld, event records unaffected',err);
   }
  }catch(error){
   console.warn('17c batch unavailable; Glencoe-only preview retained',error);
   for(const decade of serialPreviewByDecade.keys())if(decade<1700)serialPreviewByDecade.delete(decade);
   try{
    const response=await fetch('data/stories/serial/chronology-preview-1600-1699.json',{cache:'no-store'});
    if(response.ok){
     const p=await response.json();
     if(p.schema==='atlas-serial-chronology-preview-v1'&&Array.isArray(p.events)){
      serialPreviewAtlas=p;
      for(let decade=1600;decade<=1690;decade+=10)
       serialPreviewByDecade.set(decade,{...p,
        events:p.events.filter(e=>e.year>=decade&&e.year<=decade+9),
        period:{from:decade,to:decade+9},intro:null,places:[],routes:[],colonial_polygons:[]});
      for(const source of p.sources||[])sourcesById.set(source.id,source);
     }
    }
   }catch(_error){}
  }
  // Load the eighteenth-century chronology before its nineteenth-century continuations.
  if(serialPreviewByDecade.has(1690)){
   try{
    const response=await fetch('data/stories/serial/chronology-preview-1700-1769.json',{cache:'no-store'});
    if(!response.ok)throw new Error('18C review corpus missing');
    const pilot=await response.json(),events=pilot.events||[];
    const sourceIds=new Set((pilot.sources||[]).map(s=>s.id));
    if(pilot.schema!=='atlas-serial-chronology-preview-18c-v1'||pilot.editorial_status!=='research_preview_not_published'||
       events.length!==19||pilot.colonial_polygons?.length||pilot.routes?.length||pilot.places?.length||
       events.some(e=>e.year<1700||e.year>1769||e.historical_control_boundary_verified!==false||
         e.actual_English_land_area_sqkm!==null||e.publication_status!=='research_only'||
         (e.lat!==null&&(!Number.isFinite(e.lat)||!Number.isFinite(e.lng)))||
         e.source_ids?.some(id=>!sourceIds.has(id))))
      throw new Error('18C editorial or geography boundary gate failed');
    for(let d=1700;d<=1760;d+=10){
     serialPreviewByDecade.set(d,{...pilot,dataset_id:'eighteenth-century-acadia-preview-'+d,
      period:{from:d,to:d+9},events:events.filter(e=>e.year>=d&&e.year<=d+9),
      intro:null,places:[],routes:[],colonial_polygons:[]});
    }
    for(const source of pilot.sources||[])sourcesById.set(source.id,source);
    preview18cReady=true;
   }catch(err){console.warn('18C Acadia pilot withheld (production chronology unchanged)',err)}
  }
  // The Bengal topic is a second isolated source-checked research dataset.
  // It adds source-linked years to the SAME decade map registry, not a competing UI.
  if(preview18cReady){
   try{
    const response=await fetch('data/stories/serial/chronology-preview-bengal-1750-1779.json',{cache:'no-store'});
    if(!response.ok)throw new Error('Bengal 18C research corpus missing');
    const bengal=await response.json(),events=bengal.events||[];
    const sourceIds=new Set((bengal.sources||[]).map(s=>s.id));
    if(bengal.schema!=='atlas-18c-bengal-source-linked-preview-v1'||
       bengal.editorial_status!=='research_preview_not_published'||
       events.length!==17||bengal.colonial_polygons?.length||bengal.routes?.length||bengal.places?.length||
       events.some(e=>e.year<1750||e.year>1779||e.historical_control_boundary_verified!==false||
        e.actual_English_land_area_sqkm!==null||e.publication_status!=='research_only'||
        (e.lat!==null&&(!Number.isFinite(e.lat)||!Number.isFinite(e.lng)))||
        !e.source_ids?.length||e.source_ids.some(id=>!sourceIds.has(id))))
     throw new Error('Bengal year/source/territorial contract failed');
    for(let d=1750;d<=1770;d+=10){
     const base=serialPreviewByDecade.get(d)||{...bengal,events:[],sources:[],
      places:[],routes:[],colonial_polygons:[]};
     const additions=events.filter(e=>e.year>=d&&e.year<=d+9);
     if(additions.some(e=>base.events.some(x=>x.id===e.id)))throw new Error('Duplicate 18C event ID');
     const merged=[...base.events,...additions].sort((a,b)=>a.year-b.year||a.id.localeCompare(b.id));
     serialPreviewByDecade.set(d,{...base,dataset_id:'eighteenth-century-combined-preview-'+d,
      period:{from:d,to:d+9},events:merged,places:[],routes:[],colonial_polygons:[]});
    }
    for(const source of bengal.sources||[])sourcesById.set(source.id,source);
    bengal18cReady=true;
   }catch(error){console.warn('Bengal 18C preview withheld, Acadia preview preserved',error)}
  }
  // Third 18C topic: Jamaican Maroon autonomy, colonial laws, and forced exile.
  // Years outside the evidence range are still navigable as empty research time, NOT claims of no history.
  if(preview18cReady){
   try{
    const response=await fetch('data/stories/serial/chronology-preview-jamaica-1700-1799.json',{cache:'no-store'});
    if(!response.ok)throw new Error('18C Jamaica research corpus missing');
    const jamaica=await response.json(),events=jamaica.events||[];
    const available=new Set((jamaica.sources||[]).map(s=>s.id));
    if(jamaica.schema!=='atlas-18c-jamaica-maroon-preview-v1'||
      jamaica.editorial_status!=='research_preview_not_published'||
      events.length!==17||jamaica.colonial_polygons?.length||jamaica.routes?.length||jamaica.places?.length||
      events.some(e=>e.year<1700||e.year>1799||e.historical_control_boundary_verified!==false||
       e.actual_English_land_area_sqkm!==null||e.area_sqkm!==null||e.fill_authorized!==false||
       e.publication_status!=='research_only'||!e.source_ids?.length||
       e.source_ids.some(id=>!available.has(id))||
       (e.lat!==null&&(!Number.isFinite(e.lat)||!Number.isFinite(e.lng)))))
     throw new Error('18C Jamaica source-year/area contract failed');
    for(let d=1700;d<=1790;d+=10){
     const base=serialPreviewByDecade.get(d)||{...jamaica,events:[],sources:[],places:[],routes:[],colonial_polygons:[]};
     const additions=events.filter(e=>e.year>=d&&e.year<=d+9);
     if(additions.some(e=>base.events.some(x=>x.id===e.id)))throw new Error('Repeated Jamaica Atlas candidate ID');
     serialPreviewByDecade.set(d,{...base,dataset_id:'eighteenth-century-three-research-stories-'+d,
      period:{from:d,to:d+9},
      events:[...base.events,...additions].sort((x,y)=>x.year-y.year||x.id.localeCompare(y.id)),
      places:[],routes:[],colonial_polygons:[]});
    }
    for(const source of jamaica.sources||[])sourcesById.set(source.id,source);
    jamaica18cReady=true;
   }catch(error){console.warn('18C Jamaica research dataset withheld; Acadia/Bengal preserved',error)}
  }
  // Fourth eighteenth-century source-backed stream (review18c=1 only).
  if(preview18cReady){
   try{
    const res=await fetch('data/stories/serial/chronology-preview-atlantic-zong-1700-1799.json',{cache:'no-store'});
    if(!res.ok)throw new Error('Atlantic review file missing');
    const ds=await res.json(),ev=ds.events||[],src=new Set((ds.sources||[]).map(s=>s.id));
    if(ds.schema!=='atlas-18c-atlantic-zong-insurance-preview-v1'||
       ds.editorial_status!=='research_preview_not_published'||ev.length!==14||
       ds.colonial_polygons?.length||(ds.routes||[]).length||(ds.places||[]).length||
       ev.some(e=>e.year<1700||e.year>1799||e.start_year!==e.year||e.end_year!==e.year||
        e.publication_status!=='research_only'||e.historical_control_boundary_verified!==false||
        e.area_sqkm!==null||e.fill_authorized!==false||e.territorial_claim!==false||
        !e.source_ids?.length||e.source_ids.some(s=>!src.has(s))||
        (e.lat===null?e.lng!==null:!Number.isFinite(e.lat)||!Number.isFinite(e.lng))))
      throw new Error('Atlantic evidence/geometry review gate failed');
    for(let d=1700;d<=1790;d+=10){
     const base=serialPreviewByDecade.get(d)||{...ds,events:[],sources:[],places:[],routes:[],colonial_polygons:[]};
     const additions=ev.filter(e=>e.year>=d&&e.year<d+10);
     if(additions.some(e=>base.events.some(old=>old.id===e.id)))throw new Error('duplicate 18C Atlantic event ID');
     serialPreviewByDecade.set(d,{...base,dataset_id:'18c-fourth-topic-'+d,
      period:{from:d,to:d+9},
      events:[...base.events,...additions].sort((a,b)=>a.year-b.year||a.id.localeCompare(b.id)),
      places:[],routes:[],colonial_polygons:[]});
    }
    for(const s of ds.sources||[])sourcesById.set(s.id,s);
    atlantic18cReady=true;
   }catch(err){console.warn('Atlantic review file withheld, prior topics retained',err)}
  }
  // Fifth 18C story: T29/T30 Irish land/religion legislation, United Irishmen,
  // 1798 rebellion and actor-separated reprisals. Opt-in review dataset only.
  if(preview18cReady){
   try{
    const res=await fetch('data/stories/serial/chronology-preview-ireland-1700-1799.json',{cache:'no-store'});
    if(!res.ok)throw new Error('18C Ireland research file absent');
    const dataset=await res.json(),ev=dataset.events||[];
    const ids=new Set((dataset.sources||[]).map(s=>s.id));
    if(dataset.schema!=='atlas-18c-ireland-penal-rebellion-preview-v1'||
       dataset.editorial_status!=='research_preview_not_published'||
       ev.length!==20||dataset.colonial_polygons?.length||dataset.routes?.length||dataset.places?.length||
       ev.some(e=>e.year<1700||e.year>1799||e.start_year!==e.year||e.end_year!==e.year||
        e.publication_status!=='research_only'||e.historical_control_boundary_verified!==false||
        e.actual_English_land_area_sqkm!==null||e.area_sqkm!==null||
        e.fill_authorized!==false||e.territorial_claim!==false||!e.source_ids?.length||
        e.source_ids.some(id=>!ids.has(id))||!Array.isArray(e.research_original_record_ids)||
        (e.lat===null?e.lng!==null:!Number.isFinite(e.lat)||!Number.isFinite(e.lng))))
       throw new Error('18C Ireland evidence/year/GIS contract rejected');
    for(let d=1700;d<=1790;d+=10){
      const base=serialPreviewByDecade.get(d)||{...dataset,events:[],sources:[],places:[],routes:[],colonial_polygons:[]};
      const add=ev.filter(e=>e.year>=d&&e.year<=d+9);
      if(add.some(e=>base.events.some(old=>old.id===e.id)))throw new Error('Duplicate Ireland map candidate ID');
      serialPreviewByDecade.set(d,{...base,dataset_id:'eighteenth-century-five-topic-preview-'+d,
       period:{from:d,to:d+9},
       events:[...base.events,...add].sort((a,b)=>a.year-b.year||a.id.localeCompare(b.id)),
       places:[],routes:[],colonial_polygons:[]});
    }
    for(const s of dataset.sources||[])sourcesById.set(s.id,s);
    ireland18cReady=true;
   }catch(error){console.warn('Ireland 18C preview withheld; first four topics preserved',error)}
  }
  // Sixth 18C Australia T34/T35: paper claims separated from actual local cores;
  // Dharug and Eora Country, forcible transportation, Pemulwuy and Hawkesbury.
  if(preview18cReady){
   try{
    const res=await fetch('data/stories/serial/chronology-preview-australia-1700-1799.json',{cache:'no-store'});
    if(!res.ok)throw new Error('Australia review file missing');
    const atlas=await res.json(),ev=atlas.events||[],src=new Set((atlas.sources||[]).map(s=>s.id));
    if(atlas.schema!=='atlas-18c-australia-first-fleet-resistance-preview-v1'||
       atlas.editorial_status!=='research_preview_not_published'||ev.length!==23||
       atlas.colonial_polygons?.length||atlas.routes?.length||atlas.places?.length||
       ev.some(e=>e.year<1700||e.year>1799||e.start_year!==e.year||e.end_year!==e.year||
        e.publication_status!=='research_only'||e.historical_control_boundary_verified!==false||
        e.area_sqkm!==null||e.actual_English_land_area_sqkm!==null||
        e.fill_authorized!==false||e.territorial_claim!==false||
        !Array.isArray(e.research_original_record_ids)||!e.source_ids?.length||
        e.source_ids.some(id=>!src.has(id))||
        (e.lat===null?e.lng!==null:!Number.isFinite(e.lat)||!Number.isFinite(e.lng))))
      throw new Error('Australia 18C source/date/paper-boundary gate rejected');
    for(let d=1700;d<=1790;d+=10){
     const base=serialPreviewByDecade.get(d)||{...atlas,events:[],sources:[],places:[],routes:[],colonial_polygons:[]};
     const add=ev.filter(e=>e.year>=d&&e.year<d+10);
     if(add.some(e=>base.events.some(old=>old.id===e.id)))throw new Error('Australia 18C duplicate event ID');
     serialPreviewByDecade.set(d,{...base,dataset_id:'18c-sixth-topic-'+d,
      period:{from:d,to:d+9},
      events:[...base.events,...add].sort((a,b)=>a.year-b.year||a.id.localeCompare(b.id)),
      places:[],routes:[],colonial_polygons:[]});
    }
    for(const s of atlas.sources||[])sourcesById.set(s.id,s);
    australia18cReady=true;
   }catch(err){console.warn('Australia sixth research topic withheld, previous five preserved',err)}
  }
  // Seventh 18C Scotland T31/T32: pre-Union independent crowns, 1707 constitution,
  // Jacobite battles and post-1746 state/laird land and culture policies; research-only.
  if(preview18cReady){
   try{
    const res=await fetch('data/stories/serial/chronology-preview-scotland-1700-1799.json',{cache:'no-store'});
    if(!res.ok)throw new Error('18C Scotland source-backed research file missing');
    const ds=await res.json(),ev=ds.events||[],ids=new Set((ds.sources||[]).map(s=>s.id));
    if(ds.schema!=='atlas-18c-scotland-union-jacobite-preview-v1'||
       ds.editorial_status!=='research_preview_not_published'||ev.length!==23||
       ds.colonial_polygons?.length||(ds.routes||[]).length||(ds.places||[]).length||
       ev.some(e=>e.year<1700||e.year>1799||e.start_year!==e.year||e.end_year!==e.year||
         e.publication_status!=='research_only'||e.historical_control_boundary_verified!==false||
         e.area_sqkm!==null||e.actual_English_land_area_sqkm!==null||
         e.fill_authorized!==false||e.territorial_claim!==false||
         !Array.isArray(e.research_original_record_ids)||!e.source_ids?.length||
         e.source_ids.some(id=>!ids.has(id))||
         (e.lat===null?e.lng!==null:!Number.isFinite(e.lat)||!Number.isFinite(e.lng))))
      throw new Error('Scotland T31/T32 evidence, year and geometry contract rejected');
    for(let d=1700;d<=1790;d+=10){
      const base=serialPreviewByDecade.get(d)||{...ds,events:[],sources:[],places:[],routes:[],colonial_polygons:[]};
      const add=ev.filter(e=>e.year>=d&&e.year<d+10);
      if(add.some(e=>base.events.some(old=>old.id===e.id)))throw new Error('Scotland event ID collision');
      serialPreviewByDecade.set(d,{...base,dataset_id:'18c-seven-topic-scotland-'+d,
       period:{from:d,to:d+9},
       events:[...base.events,...add].sort((a,b)=>a.year-b.year||a.id.localeCompare(b.id)),
       places:[],routes:[],colonial_polygons:[]});
    }
    for(const s of ds.sources||[])sourcesById.set(s.id,s);
    scotland18cReady=true;
   }catch(err){console.warn('Scotland seventh research topic withheld, previous six preserved',err)}
  }
  // Eighth T17 Mysore: local state, military victories, 1792 cession and 1799 partition.
  // Only review mode; modern village anchors do not create colonial areas.
  if(preview18cReady){
   try{
    const res=await fetch('data/stories/serial/chronology-preview-mysore-1700-1799.json',{cache:'no-store'});
    if(!res.ok)throw new Error('18C Mysore preview missing');
    const ds=await res.json(),ev=ds.events||[],ids=new Set((ds.sources||[]).map(s=>s.id));
    if(ds.schema!=='atlas-18c-mysore-wars-partition-preview-v1'||
       ds.editorial_status!=='research_preview_not_published'||ev.length!==12||
       ds.colonial_polygons?.length||(ds.routes||[]).length||(ds.places||[]).length||
       ev.some(e=>e.year<1700||e.year>1799||e.start_year!==e.year||e.end_year!==e.year||
         e.publication_status!=='research_only'||e.historical_control_boundary_verified!==false||
         e.area_sqkm!==null||e.actual_English_land_area_sqkm!==null||
         e.fill_authorized!==false||e.territorial_claim!==false||
         !Array.isArray(e.research_original_record_ids)||!e.source_ids?.length||
         e.source_ids.some(id=>!ids.has(id))||
         (e.lat===null?e.lng!==null:!Number.isFinite(e.lat)||!Number.isFinite(e.lng))))
      throw new Error('Mysore T17 archive/date/territory gate');
    for(let d=1700;d<=1790;d+=10){
      const base=serialPreviewByDecade.get(d)||{...ds,events:[],sources:[],places:[],routes:[],colonial_polygons:[]};
      const add=ev.filter(e=>e.year>=d&&e.year<d+10);
      if(add.some(e=>base.events.some(old=>old.id===e.id)))throw new Error('Mysore atlas ID duplicate');
      serialPreviewByDecade.set(d,{...base,dataset_id:'18c-eight-topic-mysore-'+d,
       period:{from:d,to:d+9},
       events:[...base.events,...add].sort((a,b)=>a.year-b.year||a.id.localeCompare(b.id)),
       places:[],routes:[],colonial_polygons:[]});
    }
    for(const s of ds.sources||[])sourcesById.set(s.id,s);
    mysore18cReady=true;
   }catch(error){console.warn('Mysore research preview withheld; seven predecessors kept',error)}
  }
  // Ninth T18: Maratha military setbacks, Rohilla-Awadh alliance, Benares levy and treaty states.
  // Research-only; no award of sovereignty or territorial polygon from battles or promises.
  if(preview18cReady){
   try{
    const res=await fetch('data/stories/serial/chronology-preview-maratha-rohilla-awadh-1700-1799.json',{cache:'no-store'});
    if(!res.ok)throw new Error('18C Maratha/Rohilla/Awadh research dataset unavailable');
    const ds=await res.json(),ev=ds.events||[],ids=new Set((ds.sources||[]).map(s=>s.id));
    if(ds.schema!=='atlas-18c-maratha-rohilla-awadh-preview-v1'||
       ds.editorial_status!=='research_preview_not_published'||ev.length!==12||
       ds.colonial_polygons?.length||(ds.routes||[]).length||(ds.places||[]).length||
       ev.some(e=>e.year<1700||e.year>1799||e.start_year!==e.year||e.end_year!==e.year||
        e.publication_status!=='research_only'||e.historical_control_boundary_verified!==false||
        e.area_sqkm!==null||e.actual_English_land_area_sqkm!==null||
        e.fill_authorized!==false||e.territorial_claim!==false||
        !Array.isArray(e.research_original_record_ids)||!e.source_ids?.length||
        e.source_ids.some(id=>!ids.has(id))||
        (e.lat===null?e.lng!==null:!Number.isFinite(e.lat)||!Number.isFinite(e.lng))))
     throw new Error('Maratha T18 archive/year/GIS contract');
    for(let d=1700;d<=1790;d+=10){
     const base=serialPreviewByDecade.get(d)||{...ds,events:[],sources:[],places:[],routes:[],colonial_polygons:[]};
     const add=ev.filter(e=>e.year>=d&&e.year<d+10);
     if(add.some(e=>base.events.some(old=>old.id===e.id)))throw new Error('Maratha Atlas ID collision');
     serialPreviewByDecade.set(d,{...base,dataset_id:'18c-nine-topic-maratha-'+d,
      period:{from:d,to:d+9},
      events:[...base.events,...add].sort((a,b)=>a.year-b.year||a.id.localeCompare(b.id)),
      places:[],routes:[],colonial_polygons:[]});
    }
    for(const s of ds.sources||[])sourcesById.set(s.id,s);
    maratha18cReady=true;
   }catch(error){console.warn('T18 ninth map story withheld; prior eight datasets remain',error)}
  }
  // Tenth 18C stream T19: changing French/British city garrisons, 1763 French
  // factory restitution, Hyderabad's contracted subsidiary troops, and local
  // Palayakkarar tax resistance. Only opt-in research; no fabricated state polygons.
  if(preview18cReady){
   try{
    const res=await fetch('data/stories/serial/chronology-preview-carnatic-hyderabad-1700-1799.json',{cache:'no-store'});
    if(!res.ok)throw new Error('18C T19 historical map corpus absent');
    const ds=await res.json(),ev=ds.events||[],ids=new Set((ds.sources||[]).map(s=>s.id));
    if(ds.schema!=='atlas-18c-carnatic-hyderabad-palayakkarar-preview-v1'||
       ds.editorial_status!=='research_preview_not_published'||ev.length!==14||
       ds.colonial_polygons?.length||(ds.routes||[]).length||(ds.places||[]).length||
       ev.some(e=>e.year<1700||e.year>1799||e.start_year!==e.year||e.end_year!==e.year||
         e.publication_status!=='research_only'||e.historical_control_boundary_verified!==false||
         e.area_sqkm!==null||e.actual_English_land_area_sqkm!==null||
         e.fill_authorized!==false||e.territorial_claim!==false||
         !Array.isArray(e.research_original_record_ids)||!e.source_ids?.length||
         e.source_ids.some(id=>!ids.has(id))||
         (e.lat===null?e.lng!==null:!Number.isFinite(e.lat)||!Number.isFinite(e.lng))))
      throw new Error('T19 original source, dated event and territorial geometry contract rejected');
    for(let d=1700;d<=1790;d+=10){
      const base=serialPreviewByDecade.get(d)||{...ds,events:[],sources:[],places:[],routes:[],colonial_polygons:[]};
      const add=ev.filter(e=>e.year>=d&&e.year<d+10);
      if(add.some(e=>base.events.some(old=>old.id===e.id)))throw new Error('T19 duplicate historic Atlas event ID');
      serialPreviewByDecade.set(d,{...base,dataset_id:'18c-ten-topic-carnatic-'+d,
       period:{from:d,to:d+9},
       events:[...base.events,...add].sort((a,b)=>a.year-b.year||a.id.localeCompare(b.id)),
       places:[],routes:[],colonial_polygons:[]});
    }
    for(const s of ds.sources||[])sourcesById.set(s.id,s);
    carnatic18cReady=true;
   }catch(error){console.warn('T19 tenth draft denied; earlier nine streams preserved',error)}
  }
  // T22: British invasion, looting, ransom, financial collection and Filipino resistance.
  // Only opt-in research; the UNESCO urban anchor never creates Luzon-wide British polygons.
  if(preview18cReady){
   try{
    const res=await fetch('data/stories/serial/chronology-preview-manila-1700-1799.json',{cache:'no-store'});
    if(!res.ok)throw new Error('T22 Manila source dataset unavailable');
    const ds=await res.json(),ev=ds.events||[],ids=new Set((ds.sources||[]).map(s=>s.id));
    if(ds.schema!=='atlas-18c-manila-sack-ransom-preview-v1'||
       ds.editorial_status!=='research_preview_not_published'||ev.length!==16||
       ds.colonial_polygons?.length||(ds.routes||[]).length||(ds.places||[]).length||
       ev.some(e=>e.year<1700||e.year>1799||e.start_year!==e.year||e.end_year!==e.year||
         e.publication_status!=='research_only'||e.historical_control_boundary_verified!==false||
         e.area_sqkm!==null||e.actual_English_land_area_sqkm!==null||
         e.fill_authorized!==false||e.territorial_claim!==false||
         !Array.isArray(e.research_original_record_ids)||!e.source_ids?.length||
         e.source_ids.some(id=>!ids.has(id))||
         (e.lat===null?e.lng!==null:!Number.isFinite(e.lat)||!Number.isFinite(e.lng))))
      throw new Error('T22 source/year/territory gate rejected');
    for(let d=1700;d<=1790;d+=10){
      const base=serialPreviewByDecade.get(d)||{...ds,events:[],sources:[],places:[],routes:[],colonial_polygons:[]};
      const add=ev.filter(e=>e.year>=d&&e.year<d+10);
      if(add.some(e=>base.events.some(old=>old.id===e.id)))throw new Error('T22 duplicate atlas ID');
      serialPreviewByDecade.set(d,{...base,dataset_id:'18c-eleven-topic-manila-'+d,period:{from:d,to:d+9},
       events:[...base.events,...add].sort((a,b)=>a.year-b.year||a.id.localeCompare(b.id)),
       places:[],routes:[],colonial_polygons:[]});
    }
    for(const s of ds.sources||[])sourcesById.set(s.id,s);
    manila18cReady=true;
   }catch(error){console.warn('T22 Manila source gate denied, preceding ten preserved',error)}
  }
  // T25 first British Cape occupation and the 1799 Khoekhoe/Xhosa war of land dispossession.
  // The Cape is never mapped as modern South African territory in 1795, nor Xhosa communities as 1799 British districts.
  if(preview18cReady){
   try{
    const res=await fetch('data/stories/serial/chronology-preview-cape-1795-1799.json',{cache:'no-store'});
    if(!res.ok)throw new Error('18C T25 Cape invasion and indigenous resistance source atlas unavailable');
    const ds=await res.json(),ev=ds.events||[],ids=new Set((ds.sources||[]).map(s=>s.id));
    if(ds.schema!=='atlas-18c-cape-first-british-occupation-indigenous-resistance-v1'||
      ds.editorial_status!=='research_preview_not_published'||ev.length!==17||
      ds.colonial_polygons?.length||(ds.routes||[]).length||(ds.places||[]).length||
      ev.some(e=>e.year<1700||e.year>1799||e.start_year!==e.year||e.end_year!==e.year||
        e.publication_status!=='research_only'||e.historical_control_boundary_verified!==false||
        e.area_sqkm!==null||e.actual_English_land_area_sqkm!==null||
        e.fill_authorized!==false||e.territorial_claim!==false||
        !Array.isArray(e.research_original_record_ids)||!e.source_ids?.length||
        e.source_ids.some(id=>!ids.has(id))||
        (e.lat===null?e.lng!==null:!Number.isFinite(e.lat)||!Number.isFinite(e.lng))))
      throw new Error('T25 archived ID, year and no-fake-colonial-boundary checks rejected');
    for(let decade=1700;decade<=1790;decade+=10){
      const base=serialPreviewByDecade.get(decade)||{...ds,events:[],sources:[],places:[],routes:[],colonial_polygons:[]};
      const add=ev.filter(e=>e.year>=decade&&e.year<decade+10);
      if(add.some(e=>base.events.some(old=>old.id===e.id)))throw new Error('T25 duplicate atlas historical ID');
      serialPreviewByDecade.set(decade,{...base,dataset_id:'18c-twelve-topic-cape-'+decade,
       period:{from:decade,to:decade+9},
       events:[...base.events,...add].sort((a,b)=>a.year-b.year||a.id.localeCompare(b.id)),
       places:[],routes:[],colonial_polygons:[]});
    }
    for(const s of ds.sources||[])sourcesById.set(s.id,s);
    cape18cReady=true;
   }catch(error){console.warn('T25 disputed Cape map withheld; first eleven previews remain',error)}
  }
  // Thirteenth study T26: Britain’s West African slave forts, coerced labour, human sales, and African resistance.
  if(preview18cReady){
   try{
    const r=await fetch('data/stories/serial/chronology-preview-west-africa-1727-1792.json',{cache:'no-store'});
    if(!r.ok)throw new Error('T26 West Africa archive missing');
    const ds=await r.json(),e=ds.events||[],keys=new Set((ds.sources||[]).map(x=>x.id));
    if(ds.schema!=='atlas-18c-west-africa-slave-forts-trade-resistance-v1'||ds.editorial_status!=='research_preview_not_published'||e.length!==17||
       ds.colonial_polygons?.length||ds.places?.length||ds.routes?.length||e.some(x=>x.year<1700||x.year>1799||x.start_year!==x.year||x.end_year!==x.year||
       x.publication_status!=='research_only'||x.historical_control_boundary_verified!==false||x.area_sqkm!==null||x.actual_English_land_area_sqkm!==null||
       x.territorial_claim!==false||x.fill_authorized!==false||!x.source_ids?.length||x.source_ids.some(s=>!keys.has(s))||
       (x.lat===null?x.lng!==null:!Number.isFinite(x.lat)||!Number.isFinite(x.lng))))throw new Error('T26 GIS and source gate rejected');
    for(let d=1700;d<=1790;d+=10){
      const base=serialPreviewByDecade.get(d)||{...ds,events:[],sources:[],places:[],routes:[],colonial_polygons:[]};
      const additions=e.filter(x=>x.year>=d&&x.year<d+10);
      if(additions.some(x=>base.events.some(y=>y.id===x.id)))throw new Error('T26 duplicated historical ID');
      serialPreviewByDecade.set(d,{...base,dataset_id:'18c-thirteen-topic-west-africa-'+d,period:{from:d,to:d+9},
        events:[...base.events,...additions].sort((x,y)=>x.year-y.year||x.id.localeCompare(y.id)),places:[],routes:[],colonial_polygons:[]});
    }
    for(const x of ds.sources||[])sourcesById.set(x.id,x);
    westafrica18cReady=true;
   }catch(error){console.warn('T26 withheld; previous twelve episodes intact',error)}
  }
  // Fourteenth T27: Bunce slave trading, Black Nova Scotian settlers and Temne land rights.
  // Three modern place georeferences never become eighteenth-century territory polygons.
  if(preview18cReady){
   try{
    const res=await fetch('data/stories/serial/chronology-preview-sierra-leone-1728-1799.json',{cache:'no-store'});
    if(!res.ok)throw new Error('T27 Sierra Leone archival chronology missing');
    const ds=await res.json(),e=ds.events||[],keys=new Set((ds.sources||[]).map(s=>s.id));
    if(ds.schema!=='atlas-18c-sierra-leone-bunce-black-settlement-land-rights-v1'||
       ds.editorial_status!=='research_preview_not_published'||e.length!==18||
       ds.colonial_polygons?.length||ds.places?.length||ds.routes?.length||
       e.some(x=>x.year<1700||x.year>1799||x.start_year!==x.year||x.end_year!==x.year||
          x.publication_status!=='research_only'||x.historical_control_boundary_verified!==false||
          x.area_sqkm!==null||x.actual_English_land_area_sqkm!==null||x.territorial_claim!==false||
          x.fill_authorized!==false||!x.source_ids?.length||x.source_ids.some(s=>!keys.has(s))||
          (x.lat===null?x.lng!==null:!Number.isFinite(x.lat)||!Number.isFinite(x.lng))))
      throw new Error('T27 map gate rejected unverifiable history, source or area');
    for(let decade=1700;decade<=1790;decade+=10){
     const base=serialPreviewByDecade.get(decade)||{...ds,events:[],places:[],routes:[],colonial_polygons:[]};
     const part=e.filter(x=>x.year>=decade&&x.year<decade+10);
     if(part.some(x=>base.events.some(y=>y.id===x.id)))throw new Error('T27 duplicate Atlas event ID');
     serialPreviewByDecade.set(decade,{...base,dataset_id:'18c-fourteen-topic-sierra-leone-'+decade,period:{from:decade,to:decade+9},
       events:[...base.events,...part].sort((x,y)=>x.year-y.year||x.id.localeCompare(y.id)),places:[],routes:[],colonial_polygons:[]});
    }
    for(const s of ds.sources||[])sourcesById.set(s.id,s);
    sierraLeone18cReady=true;
   }catch(error){console.warn('T27 withheld; thirteen earlier historical research maps preserved',error)}
  }
  // Fifteenth T21: Bengal salt and opium monopolies, ryot and weaver coercion, and 1792 famine evidence.
  // Economic monopolies are not colonial territorial boundaries; all event site pins are modern references.
  if(preview18cReady){
   try{
    const r=await fetch('data/stories/serial/chronology-preview-india-opium-salt-1761-1799.json',{cache:'no-store'});
    if(!r.ok)throw new Error('T21 Indian colonial fiscal archive missing');
    const ds=await r.json(),e=ds.events||[],ids=new Set((ds.sources||[]).map(s=>s.id));
    if(ds.schema!=='atlas-18c-india-eic-opium-salt-famine-coercion-v1'||
       ds.editorial_status!=='research_preview_not_published'||e.length!==18||
       ds.colonial_polygons?.length||ds.places?.length||ds.routes?.length||
       e.some(x=>x.year<1700||x.year>1799||x.start_year!==x.year||x.end_year!==x.year||
         x.publication_status!=='research_only'||x.historical_control_boundary_verified!==false||
         x.area_sqkm!==null||x.actual_English_land_area_sqkm!==null||x.fill_authorized!==false||
         x.territorial_claim!==false||!x.source_ids?.length||x.source_ids.some(id=>!ids.has(id))||
         (x.lat===null?x.lng!==null:!Number.isFinite(x.lat)||!Number.isFinite(x.lng))))
       throw new Error('T21 failed mandatory archival and fake-geography gate');
    for(let decade=1700;decade<=1790;decade+=10){
     const base=serialPreviewByDecade.get(decade)||{...ds,events:[],places:[],routes:[],colonial_polygons:[]};
     const add=e.filter(x=>x.year>=decade&&x.year<decade+10);
     if(add.some(x=>base.events.some(y=>y.id===x.id)))throw new Error('T21 duplicated event');
     serialPreviewByDecade.set(decade,{...base,dataset_id:'18c-fifteen-topic-indian-fiscal-'+decade,
       period:{from:decade,to:decade+9},events:[...base.events,...add].sort((x,y)=>x.year-y.year||x.id.localeCompare(y.id)),
       places:[],routes:[],colonial_polygons:[]});
    }
    for(const s of ds.sources||[])sourcesById.set(s.id,s);
    indiaFiscal18cReady=true;
   }catch(error){console.warn('T21 map held back; fourteen earlier previews intact',error)}
  }
  // Sixteenth T24: British coastal Ceylon fortress invasions, independent Kandy and 1797 colonial-tax resistance.
  // Cochin is on Indian mainland, NOT on Sri Lanka. No unproven coast or inland political polygons.
  if(preview18cReady){
   try{
    const r=await fetch('data/stories/serial/chronology-preview-ceylon-coastal-invasion-1791-1797.json',{cache:'no-store'});
    if(!r.ok)throw new Error('T24 Ceylon archive missing');
    const ds=await r.json(),e=ds.events||[],keys=new Set((ds.sources||[]).map(s=>s.id));
    if(ds.schema!=='atlas-18c-ceylon-british-coastal-invasion-kandy-tax-resistance-v1'||
       ds.editorial_status!=='research_preview_not_published'||e.length!==20||
       ds.colonial_polygons?.length||ds.places?.length||ds.routes?.length||
       e.some(x=>x.year<1700||x.year>1799||x.start_year!==x.year||x.end_year!==x.year||
        x.publication_status!=='research_only'||x.historical_control_boundary_verified!==false||
        x.area_sqkm!==null||x.actual_English_land_area_sqkm!==null||
        x.territorial_claim!==false||x.fill_authorized!==false||
        !x.source_ids?.length||x.source_ids.some(k=>!keys.has(k))||
        (x.lat===null?x.lng!==null:!Number.isFinite(x.lat)||!Number.isFinite(x.lng))))
       throw new Error('T24 invalid actor, source or GIS entry');
    for(let decade=1700;decade<=1790;decade+=10){
     const base=serialPreviewByDecade.get(decade)||{...ds,events:[],places:[],routes:[],colonial_polygons:[]};
     const part=e.filter(x=>x.year>=decade&&x.year<decade+10);
     if(part.some(x=>base.events.some(y=>y.id===x.id)))throw new Error('T24 duplicate historical event');
     serialPreviewByDecade.set(decade,{...base,dataset_id:'18c-sixteen-topic-ceylon-'+decade,
       period:{from:decade,to:decade+9},events:[...base.events,...part].sort((x,y)=>x.year-y.year||x.id.localeCompare(y.id)),
       places:[],routes:[],colonial_polygons:[]});
    }
    for(const s of ds.sources||[])sourcesById.set(s.id,s);
    ceylon18cReady=true;
   }catch(error){console.warn('T24 rejected, former fifteen research maps stay available',error)}
  }
  // Seventeenth T35: four previously missing original research IDs and 25 distinct colonial-frontier documentary actions.
  // Earlier sixth Australia 23 events and 11 already consumed original IDs are never overwritten.
  if(preview18cReady){
   try{
    const r=await fetch('data/stories/serial/chronology-preview-australia-frontier-1788-1799.json',{cache:'no-store'});
    if(!r.ok)throw new Error('T35 frontier source archive missing');
    const ds=await r.json(),e=ds.events||[],src=new Set((ds.sources||[]).map(s=>s.id));
    if(ds.schema!=='atlas-18c-aboriginal-frontier-violence-archive-completion-v1'||
       ds.editorial_status!=='research_preview_not_published'||e.length!==25||
       ds.colonial_polygons?.length||ds.places?.length||ds.routes?.length||
       ds.provenance?.originals_previously_registered_in_sixth_topic?.length!==11||
       ds.provenance?.originals_newly_recovered_in_seventeenth_topic?.length!==4||
       e.some(x=>x.year<1700||x.year>1799||x.start_year!==x.year||x.end_year!==x.year||
        x.publication_status!=='research_only'||x.historical_control_boundary_verified!==false||
        x.area_sqkm!==null||x.actual_English_land_area_sqkm!==null||x.territorial_claim!==false||
        x.fill_authorized!==false||!x.source_ids?.length||x.source_ids.some(k=>!src.has(k))||
        (x.lat===null?x.lng!==null:!Number.isFinite(x.lat)||!Number.isFinite(x.lng))))
      throw new Error('T35 original-source or historic-geography guard rejected');
    for(let decade=1700;decade<=1790;decade+=10){
     const base=serialPreviewByDecade.get(decade)||{...ds,events:[],places:[],routes:[],colonial_polygons:[]};
     const add=e.filter(x=>x.year>=decade&&x.year<decade+10);
     if(add.some(x=>base.events.some(y=>y.id===x.id)))throw new Error('T35 duplicated atlas ID');
     serialPreviewByDecade.set(decade,{...base,dataset_id:'18c-seventeen-topic-frontier-'+decade,
        period:{from:decade,to:decade+9},events:[...base.events,...add].sort((x,y)=>x.year-y.year||x.id.localeCompare(y.id)),
        places:[],routes:[],colonial_polygons:[]});
    }
    for(const s of ds.sources||[])sourcesById.set(s.id,s);
    frontier17Ready=true;
   }catch(err){console.warn('T35 additional frontier map withheld; old 16 maps untouched',err)}
  }
  // 18th T05 British forced Garifuna displacement, source-bounded dates and island-only GPS.
  if(preview18cReady){
   try{
    const r=await fetch('data/stories/serial/chronology-preview-garifuna-1763-1797.json',{cache:'no-store'});
    if(!r.ok)throw new Error('T05 source research unavailable');
    const ds=await r.json(),e=ds.events||[],keys=new Set((ds.sources||[]).map(s=>s.id));
    const research=ds.editorial_status==='research_preview_not_published'&&ds.publication?.status==='research_only'&&ds.publication?.review==='not_submitted';
    let published=false;
    if(ds.editorial_status==='published'&&ds.publication?.status==='published'&&ds.publication?.review==='approved'){
     const rr=await fetch('data/stories/serial/index.json',{cache:'no-store'});
     if(!rr.ok)throw new Error('T05 publication registry unavailable');
     const reg=await rr.json(),rows=(reg.topics||[]).filter(t=>t.id==='E18-T05-GARIFUNA-STVINCENT-WAR-DEPORTATION-1763-1797');
     const ids=new Set(e.map(x=>x.id));
     published=reg.schema==='atlas-serial-stories-v1'&&rows.length===1&&rows[0].status==='published'&&rows[0].publication_review==='approved'&&rows[0].article_file==='data/stories/serial/e18-t05-garifuna-forced-exile-1763-1797.json'&&Array.isArray(rows[0].event_ids)&&rows[0].event_ids.length===23&&new Set(rows[0].event_ids).size===23&&ids.size===23&&rows[0].event_ids.every(id=>ids.has(id));
    }
    if(ds.schema!=='atlas-18c-garifuna-forced-deportation-v1'||(!research&&!published)||
       e.length!==23||ds.colonial_polygons?.length||ds.places?.length||ds.routes?.length||
       ds.provenance?.original_candidate_ids!==9||ds.provenance?.original_A_keys!==5||
       e.some(x=>x.year<1700||x.year>1799||x.start_year!==x.year||x.end_year!==x.year||
         x.publication_status!==(published?'published':'research_only')||x.historical_control_boundary_verified!==false||
         x.area_sqkm!==null||x.actual_English_land_area_sqkm!==null||x.fill_authorized!==false||
         x.territorial_claim!==false||!x.source_ids?.length||x.source_ids.some(k=>!keys.has(k))||
         (x.lat===null?x.lng!==null:!Number.isFinite(x.lat)||!Number.isFinite(x.lng))))
        throw new Error('T05 GIS and evidence gate rejected');
    for(let decade=1700;decade<=1790;decade+=10){
      const base=serialPreviewByDecade.get(decade)||{...ds,events:[],places:[],routes:[],colonial_polygons:[]};
      const add=e.filter(x=>x.year>=decade&&x.year<decade+10);
      if(add.some(x=>base.events.some(y=>y.id===x.id)))throw new Error('T05 duplicate ID');
      serialPreviewByDecade.set(decade,{...base,dataset_id:'18c-eighteen-topic-garifuna-'+decade,
        period:{from:decade,to:decade+9},events:[...base.events,...add].sort((x,y)=>x.year-y.year||x.id.localeCompare(y.id)),
        places:[],routes:[],colonial_polygons:[]});
    }
    for(const s of ds.sources||[])sourcesById.set(s.id,s);
    garifuna18cReady=true;
   }catch(error){console.warn('T05 held back, previous seventeen stories intact',error)}
  }
  // Nineteenth T06 Fédon slavery rebellion and partial 1793–1798 Haiti colonial military occupation.
  if(preview18cReady){
   try{
    const res=await fetch('data/stories/serial/chronology-preview-fedon-grenada-haiti-1789-1798.json',{cache:'no-store'});
    if(!res.ok)throw new Error('T06 Fédon source research missing');
    const ds=await res.json(),e=ds.events||[],sources=new Set((ds.sources||[]).map(s=>s.id));
    if(ds.schema!=='atlas-18c-fedon-grenada-haiti-slavery-repression-v1'||
       ds.editorial_status!=='research_preview_not_published'||e.length!==25||
       ds.provenance?.original_candidate_ids!==9||ds.provenance?.original_A_keys!==8||
       ds.places?.length||ds.routes?.length||ds.colonial_polygons?.length||
       e.some(x=>x.year<1700||x.year>1799||x.start_year!==x.year||x.end_year!==x.year||
        x.publication_status!=='research_only'||x.historical_control_boundary_verified!==false||
        x.area_sqkm!==null||x.actual_English_land_area_sqkm!==null||x.territorial_claim!==false||
        x.fill_authorized!==false||!x.source_ids?.length||x.source_ids.some(k=>!sources.has(k))||
        (x.lat===null?x.lng!==null:!Number.isFinite(x.lat)||!Number.isFinite(x.lng))))
      throw new Error('T06 rejected unsupported British slave-port colonial geographic claims');
    for(let decade=1700;decade<=1790;decade+=10){
      const base=serialPreviewByDecade.get(decade)||{...ds,events:[],places:[],routes:[],colonial_polygons:[]};
      const add=e.filter(x=>x.year>=decade&&x.year<decade+10);
      if(add.some(x=>base.events.some(p=>p.id===x.id)))throw new Error('T06 duplicated prior event');
      serialPreviewByDecade.set(decade,{...base,dataset_id:'18c-nineteen-topic-fedon-'+decade,
        period:{from:decade,to:decade+9},events:[...base.events,...add].sort((x,y)=>x.year-y.year||x.id.localeCompare(y.id)),
        places:[],routes:[],colonial_polygons:[]});
    }
    for(const src of ds.sources||[])sourcesById.set(src.id,src);
    fedon19Ready=true;
   }catch(err){console.warn('T06 excluded, prior 18 research stories intact',err)}
  }

  // Twentieth research story: colonial slave law, 1712 New York resistance, Stono, 1741 trials.
  if(preview18cReady){
   try{
    const res=await fetch('data/stories/serial/chronology-preview-t11-slavery-law-resistance-1702-1741.json',{cache:'no-store'});
    if(!res.ok)throw new Error('T11 colonial slave law archival research missing');
    const ds=await res.json(),e=ds.events||[],sources=new Set((ds.sources||[]).map(s=>s.id));
    if(ds.schema!=='atlas-18c-t11-slavery-laws-resistance-v1'||
       ds.editorial_status!=='research_preview_not_published'||e.length!==26||
       ds.provenance?.original_candidate_ids!==10||ds.provenance?.original_A_keys!==21||
       ds.places?.length||ds.routes?.length||ds.colonial_polygons?.length||
       e.some(x=>x.year<1700||x.year>1799||x.year!==x.start_year||x.year!==x.end_year||
        x.publication_status!=='research_only'||x.historical_control_boundary_verified!==false||
        x.area_sqkm!==null||x.actual_English_land_area_sqkm!==null||x.territorial_claim!==false||
        x.fill_authorized!==false||!x.source_ids?.length||x.source_ids.some(k=>!sources.has(k))||
        (x.lat===null?x.lng!==null:!Number.isFinite(x.lat)||!Number.isFinite(x.lng))))
      throw new Error('T11 unsupported colonial law/point/territory claims');
    for(let decade=1700;decade<=1790;decade+=10){
      const base=serialPreviewByDecade.get(decade)||{...ds,events:[],places:[],routes:[],colonial_polygons:[]};
      const add=e.filter(x=>x.year>=decade&&x.year<decade+10);
      if(add.some(x=>base.events.some(p=>p.id===x.id)))throw new Error('T11 duplicated prior event');
      serialPreviewByDecade.set(decade,{...base,dataset_id:'18c-twenty-topic-virginia-ny-stono-'+decade,
        period:{from:decade,to:decade+9},events:[...base.events,...add].sort((x,y)=>x.year-y.year||x.id.localeCompare(y.id)),
        places:[],routes:[],colonial_polygons:[]});
    }
    for(const src of ds.sources||[])sourcesById.set(src.id,src);
    t11Slavery20Ready=true;
   }catch(err){console.warn('T11 excluded: all 19 previous research stories intact',err);}
  }

  // Twenty-first T09: British colonial Indian slavery, Tuscarora burned forts, Yamasee anti-colonial war.
  if(preview18cReady){
   try{
    const res=await fetch('data/stories/serial/chronology-preview-t09-tuscarora-yamasee-1702-1732.json',{cache:'no-store'});
    if(!res.ok)throw new Error('T09 original indigenous research missing');
    const ds=await res.json(),e=ds.events||[],sources=new Set((ds.sources||[]).map(s=>s.id));
    if(ds.schema!=='atlas-18c-t09-tuscarora-yamasee-captivity-v1'||
       ds.editorial_status!=='research_preview_not_published'||e.length!==24||
       ds.provenance?.original_candidate_ids!==9||ds.provenance?.original_A_keys!==9||
       ds.provenance?.mapped_original_ids!==9||ds.provenance?.deferred_original_ids?.length!==0||
       ds.places?.length||ds.routes?.length||ds.colonial_polygons?.length||
       e.some(x=>x.year<1700||x.year>1799||x.year!==x.start_year||x.year!==x.end_year||
        x.publication_status!=='research_only'||x.historical_control_boundary_verified!==false||
        x.area_sqkm!==null||x.actual_English_land_area_sqkm!==null||x.territorial_claim!==false||
        x.fill_authorized!==false||!x.source_ids?.length||x.source_ids.some(k=>!sources.has(k))||
        (x.lat===null?x.lng!==null:!Number.isFinite(x.lat)||!Number.isFinite(x.lng))))
      throw new Error('T09 rejected unreviewed indigenous colonial border and enslavement data');
    for(let decade=1700;decade<=1790;decade+=10){
      const base=serialPreviewByDecade.get(decade)||{...ds,events:[],places:[],routes:[],colonial_polygons:[]};
      const add=e.filter(x=>x.year>=decade&&x.year<decade+10);
      if(add.some(x=>base.events.some(p=>p.id===x.id)))throw new Error('T09 duplicate event');
      serialPreviewByDecade.set(decade,{...base,dataset_id:'18c-twentyone-tuscarora-yamasee-'+decade,
        period:{from:decade,to:decade+9},events:[...base.events,...add].sort((x,y)=>x.year-y.year||x.id.localeCompare(y.id)),
        places:[],routes:[],colonial_polygons:[]});
    }
    for(const src of ds.sources||[])sourcesById.set(src.id,src);
    t09Tuscarora21Ready=true;
   }catch(err){console.warn('T09 excluded; previous 20 stories intact',err);}
  }

  // Twenty-second: T08 Seven Years War conquest, Cherokee burned towns, disease attempt, settler killings.
  if(preview18cReady){
   try{
    const res=await fetch('data/stories/serial/chronology-preview-t08-seven-years-1740-1775.json',{cache:'no-store'});
    if(!res.ok)throw new Error('T08 official historical research unavailable');
    const ds=await res.json(),e=ds.events||[],sources=new Set((ds.sources||[]).map(s=>s.id));
    if(ds.schema!=='atlas-18c-t08-seven-years-colonial-atrocities-v1'||
       ds.editorial_status!=='research_preview_not_published'||e.length!==32||
       ds.provenance?.original_candidate_ids!==12||ds.provenance?.original_A_keys!==24||
       ds.places?.length||ds.routes?.length||ds.colonial_polygons?.length||
       e.some(x=>x.year<1700||x.year>1799||x.start_year!==x.year||x.end_year!==x.year||
        x.publication_status!=='research_only'||x.historical_control_boundary_verified!==false||
        x.area_sqkm!==null||x.actual_English_land_area_sqkm!==null||x.territorial_claim!==false||
        x.fill_authorized!==false||!x.source_ids?.length||x.source_ids.some(k=>!sources.has(k))||
        (x.lat===null?x.lng!==null:!Number.isFinite(x.lat)||!Number.isFinite(x.lng))))
      throw new Error('T08 excluded due to unsupported British historic territory/war mapping');
    for(let decade=1700;decade<=1790;decade+=10){
      const base=serialPreviewByDecade.get(decade)||{...ds,events:[],places:[],routes:[],colonial_polygons:[]};
      const add=e.filter(x=>x.year>=decade&&x.year<decade+10);
      if(add.some(x=>base.events.some(p=>p.id===x.id)))throw new Error('T08 duplicated history event');
      serialPreviewByDecade.set(decade,{...base,dataset_id:'18c-twentytwo-cherokee-pontiac-'+decade,
        period:{from:decade,to:decade+9},events:[...base.events,...add].sort((x,y)=>x.year-y.year||x.id.localeCompare(y.id)),
        places:[],routes:[],colonial_polygons:[]});
    }
    for(const src of ds.sources||[])sourcesById.set(src.id,src);
    t08SevenYears22Ready=true;
   }catch(err){console.warn('T08 excluded; previous 21 stories intact',err);}
  }

  // Twenty-third T10: Penn family Walking Purchase fraud, Lenape expulsion and original Lancaster/Easton testimony.
  if(preview18cReady){
   try{
    const res=await fetch('data/stories/serial/chronology-preview-t10-walking-purchase-1734-1762.json',{cache:'no-store'});
    if(!res.ok)throw new Error('T10 Pennsylvania original archives unavailable');
    const ds=await res.json(),e=ds.events||[],sources=new Set((ds.sources||[]).map(s=>s.id));
    if(ds.schema!=='atlas-18c-t10-walking-purchase-lenape-land-fraud-v1'||
       ds.editorial_status!=='research_preview_not_published'||e.length!==29||
       ds.provenance?.original_candidate_ids!==6||ds.provenance?.original_A_keys!==7||
       ds.places?.length||ds.routes?.length||ds.colonial_polygons?.length||
       e.some(x=>x.year<1700||x.year>1799||x.start_year!==x.year||x.end_year!==x.year||
        x.publication_status!=='research_only'||x.historical_control_boundary_verified!==false||
        x.area_sqkm!==null||x.actual_English_land_area_sqkm!==null||x.territorial_claim!==false||
        x.fill_authorized!==false||!x.source_ids?.length||x.source_ids.some(k=>!sources.has(k))||
        (x.lat===null?x.lng!==null:!Number.isFinite(x.lat)||!Number.isFinite(x.lng))))
      throw new Error('T10 excluded: unsupported walking-purchase cadastral line or invalid history data');
    for(let decade=1700;decade<=1790;decade+=10){
      const base=serialPreviewByDecade.get(decade)||{...ds,events:[],places:[],routes:[],colonial_polygons:[]};
      const add=e.filter(x=>x.year>=decade&&x.year<decade+10);
      if(add.some(x=>base.events.some(p=>p.id===x.id)))throw new Error('T10 duplicated event');
      serialPreviewByDecade.set(decade,{...base,dataset_id:'18c-twentythree-lenape-walking-purchase-'+decade,
        period:{from:decade,to:decade+9},events:[...base.events,...add].sort((x,y)=>x.year-y.year||x.id.localeCompare(y.id)),
        places:[],routes:[],colonial_polygons:[]});
    }
    for(const src of ds.sources||[])sourcesById.set(src.id,src);
    t10Lenape23Ready=true;
   }catch(err){console.warn('T10 excluded; prior 22 stories intact',err);}
  }

  // Twenty-fourth T12: colonial Boston repression, British prison ships, Black self-emancipation, 1783 re-enslavement.
  if(preview18cReady){
   try{
    const res=await fetch('data/stories/serial/chronology-preview-t12-revolution-black-freedom-1764-1796.json',{cache:'no-store'});
    if(!res.ok)throw new Error('T12 British colonial captivity source file unavailable');
    const ds=await res.json(),e=ds.events||[],sourceIds=new Set((ds.sources||[]).map(s=>s.id));
    if(ds.schema!=='atlas-18c-t12-revolution-prison-ships-black-freedom-v1'||
       ds.editorial_status!=='research_preview_not_published'||e.length!==35||
       ds.provenance?.original_candidate_ids!==11||ds.provenance?.original_A_keys!==17||
       ds.provenance?.mapped_original_ids!==11||ds.places?.length||ds.routes?.length||ds.colonial_polygons?.length||
       e.some(x=>x.year<1700||x.year>1799||x.start_year!==x.year||x.end_year!==x.year||
        x.publication_status!=='research_only'||x.historical_control_boundary_verified!==false||
        x.area_sqkm!==null||x.actual_English_land_area_sqkm!==null||x.territorial_claim!==false||
        x.fill_authorized!==false||!x.source_ids?.length||x.source_ids.some(k=>!sourceIds.has(k))||
        (x.lat===null?x.lng!==null:!Number.isFinite(x.lat)||!Number.isFinite(x.lng))))
      throw new Error('T12 invalid source integrity or unapproved colonial control boundary');
    for(let decade=1700;decade<=1790;decade+=10){
      const base=serialPreviewByDecade.get(decade)||{...ds,events:[],places:[],routes:[],colonial_polygons:[]};
      const add=e.filter(x=>x.year>=decade&&x.year<decade+10);
      if(add.some(x=>base.events.some(p=>p.id===x.id)))throw new Error('T12 duplicate event id');
      serialPreviewByDecade.set(decade,{...base,dataset_id:'18c-twentyfour-revolution-black-freedom-'+decade,
        period:{from:decade,to:decade+9},events:[...base.events,...add].sort((a,b)=>a.year-b.year||a.id.localeCompare(b.id)),
        places:[],routes:[],colonial_polygons:[]});
    }
    for(const src of ds.sources||[])sourcesById.set(src.id,src);
    t12Revolution24Ready=true;
   }catch(err){console.warn('T12 preview excluded; prior 23 draft stories intact',err);}
  }

  // Twenty-fifth T13: HBC fur-trade extraction, Beothuk colonial pressure, Dene-Cree diplomacy, French fort raids.
  if(preview18cReady){
   try{
    const res=await fetch('data/stories/serial/chronology-preview-t13-hbc-beothuk-dene-1700-1792.json',{cache:'no-store'});
    if(!res.ok)throw new Error('T13 source-backed Hudson Bay archives unavailable');
    const ds=await res.json(),e=ds.events||[],sourceIds=new Set((ds.sources||[]).map(s=>s.id));
    if(ds.schema!=='atlas-18c-t13-hbc-beothuk-dene-cree-fur-trade-v1'||
       ds.editorial_status!=='research_preview_not_published'||e.length!==29||
       ds.provenance?.original_candidate_ids!==10||ds.provenance?.original_A_keys!==11||
       ds.provenance?.original_C_keys!==2||ds.provenance?.mapped_original_ids!==10||
       ds.places?.length||ds.routes?.length||ds.colonial_polygons?.length||
       e.some(x=>x.year<1700||x.year>1799||x.start_year!==x.year||x.end_year!==x.year||
        x.publication_status!=='research_only'||x.historical_control_boundary_verified!==false||
        x.area_sqkm!==null||x.actual_English_land_area_sqkm!==null||x.territorial_claim!==false||
        x.fill_authorized!==false||!x.source_ids?.length||x.source_ids.some(k=>!sourceIds.has(k))||
        (x.lat===null?x.lng!==null:!Number.isFinite(x.lat)||!Number.isFinite(x.lng))))
      throw new Error('T13 rejected: invalid archive provenance or fabricated corporate/Indigenous territory');
    for(let decade=1700;decade<=1790;decade+=10){
      const base=serialPreviewByDecade.get(decade)||{...ds,events:[],places:[],routes:[],colonial_polygons:[]};
      const add=e.filter(x=>x.year>=decade&&x.year<decade+10);
      if(add.some(x=>base.events.some(p=>p.id===x.id)))throw new Error('T13 duplicated historic record');
      serialPreviewByDecade.set(decade,{...base,dataset_id:'18c-twentyfive-HBC-Beothuk-'+decade,
        period:{from:decade,to:decade+9},events:[...base.events,...add].sort((a,b)=>a.year-b.year||a.id.localeCompare(b.id)),
        places:[],routes:[],colonial_polygons:[]});
    }
    for(const src of ds.sources||[])sourcesById.set(src.id,src);
    t13Hudson25Ready=true;
   }catch(err){console.warn('T13 excluded; earlier 24 research stories preserved',err);}
  }

  // Twenty-sixth T15: original Bengal 1770 letters, tax, seed grain and farmers' petition/denial.
  if(preview18cReady){
   try{
    const res=await fetch('data/stories/serial/chronology-preview-t15-bengal-famine-tax-1770-1772.json',{cache:'no-store'});
    if(!res.ok)throw new Error('T15 famine archive missing');
    const ds=await res.json(),e=ds.events||[],sourceIds=new Set((ds.sources||[]).map(s=>s.id));
    if(ds.schema!=='atlas-18c-t15-bengal-famine-original-letters-v1'||
       ds.editorial_status!=='research_preview_not_published'||e.length!==26||
       ds.provenance?.original_candidate_ids!==9||ds.provenance?.original_B_keys!==7||
       ds.provenance?.mapped_original_ids!==9||
       ds.places?.length||ds.routes?.length||ds.colonial_polygons?.length||
       e.some(x=>x.year<1770||x.year>1772||x.start_year!==x.year||x.end_year!==x.year||
        x.publication_status!=='research_only'||x.historical_control_boundary_verified!==false||
        x.area_sqkm!==null||x.actual_English_land_area_sqkm!==null||x.territorial_claim!==false||
        x.fill_authorized!==false||!x.source_ids?.length||x.source_ids.some(k=>!sourceIds.has(k))||
        (x.lat===null?x.lng!==null:!Number.isFinite(x.lat)||!Number.isFinite(x.lng))))
      throw new Error('T15 archive provenance or colonial polygon violation');
    for(let decade=1700;decade<=1790;decade+=10){
      const base=serialPreviewByDecade.get(decade)||{...ds,events:[],places:[],routes:[],colonial_polygons:[]};
      const add=e.filter(x=>x.year>=decade&&x.year<decade+10);
      if(add.some(x=>base.events.some(p=>p.id===x.id)))throw new Error('T15 duplicated map event');
      serialPreviewByDecade.set(decade,{...base,dataset_id:'18c-twentysix-bengal-famine-originals-'+decade,
        period:{from:decade,to:decade+9},events:[...base.events,...add].sort((a,b)=>a.year-b.year||a.id.localeCompare(b.id)),
        places:[],routes:[],colonial_polygons:[]});
    }
    for(const src of ds.sources||[])sourcesById.set(src.id,src);
    t15Famine26Ready=true;
   }catch(err){console.warn('T15 preview excluded; prior 25 stories preserved',err);}
  }

  // Twenty-seventh T16: Britain EIC 1793 permanent taxes, estate auctions and Adivasi/paik 1799 resistance.
  if(preview18cReady){
    try{
      const response=await fetch('data/stories/serial/chronology-preview-t16-permanent-settlement-1760-1799.json',{cache:'no-store'});
      if(!response.ok)throw new Error('T16 original Bengal land-revenue archive missing');
      const ds=await response.json(),es=ds.events||[],sourceIds=new Set((ds.sources||[]).map(s=>s.id));
      if(ds.schema!=='atlas-18c-t16-permanent-settlement-adivasi-v1'||
         ds.editorial_status!=='research_preview_not_published'||es.length!==29||
         ds.provenance?.original_merge_groups!==6||ds.provenance?.original_candidate_ids!==8||
         ds.provenance?.original_B_keys!==10||ds.provenance?.mapped_original_ids!==8||
         ds.places?.length||ds.routes?.length||ds.colonial_polygons?.length||
         es.some(e=>e.year<1760||e.year>1799||e.start_year!==e.year||e.end_year!==e.year||
           e.publication_status!=='research_only'||e.historical_control_boundary_verified!==false||
           e.area_sqkm!==null||e.actual_English_land_area_sqkm!==null||
           e.territorial_claim!==false||e.fill_authorized!==false||
           !e.source_ids?.length||e.source_ids.some(s=>!sourceIds.has(s))||
           (e.lat===null?e.lng!==null:!Number.isFinite(e.lat)||!Number.isFinite(e.lng))))
         throw new Error('T16 source or GIS audit failed; no unreviewed data may be rendered');
      for(let decade=1700;decade<=1790;decade+=10){
        const base=serialPreviewByDecade.get(decade)||{...ds,events:[],places:[],routes:[],colonial_polygons:[]};
        const add=es.filter(e=>e.year>=decade&&e.year<decade+10);
        if(add.some(x=>base.events.some(y=>y.id===x.id)))throw new Error('duplicate T16 event');
        serialPreviewByDecade.set(decade,{...base,dataset_id:'18c-twentyseven-bengal-land-revenue-'+decade,
          period:{from:decade,to:decade+9},
          events:[...base.events,...add].sort((a,b)=>a.year-b.year||a.id.localeCompare(b.id)),
          places:[],routes:[],colonial_polygons:[]});
      }
      for(const source of ds.sources||[])sourcesById.set(source.id,source);
      t16Bengal27Ready=true;
    }catch(error){console.warn('T16 preview excluded; all prior 26 stories retained',error);}
  }
  // Twenty-eighth T20: parliamentary EIC financial regulation and colonial company monopolies.
  if(preview18cReady){
    try{
      const response=await fetch('data/stories/serial/chronology-preview-t20-eic-parliament-loan-monopoly-1702-1793.json',{cache:'no-store'});
      if(!response.ok)throw new Error('T20 evidence file not available');
      const ds=await response.json(),es=ds.events||[],sourceIds=new Set((ds.sources||[]).map(s=>s.id));
      if(ds.schema!=='atlas-18c-t20-eic-parliament-finance-monopoly-v1'||
        ds.editorial_status!=='research_preview_not_published'||es.length!==29||
        ds.provenance?.original_merge_groups!==4||ds.provenance?.original_candidate_ids!==9||
        ds.provenance?.original_B_keys!==9||ds.provenance?.mapped_original_ids!==9||
        ds.places?.length||ds.routes?.length||ds.colonial_polygons?.length||
        es.some(e=>e.year<1702||e.year>1793||e.start_year!==e.year||e.end_year!==e.year||
          e.publication_status!=='research_only'||e.historical_control_boundary_verified!==false||
          e.area_sqkm!==null||e.actual_English_land_area_sqkm!==null||
          e.territorial_claim!==false||e.fill_authorized!==false||
          !e.source_ids?.length||e.source_ids.some(s=>!sourceIds.has(s))||
          (e.lat===null?e.lng!==null:!Number.isFinite(e.lat)||!Number.isFinite(e.lng))))
        throw new Error('T20 source/GIS audit failed');
      for(let decade=1700;decade<=1790;decade+=10){
        const base=serialPreviewByDecade.get(decade)||{...ds,events:[],places:[],routes:[],colonial_polygons:[]};
        const add=es.filter(e=>e.year>=decade&&e.year<decade+10);
        if(add.some(x=>base.events.some(y=>y.id===x.id)))throw new Error('duplicate T20 event');
        serialPreviewByDecade.set(decade,{...base,dataset_id:'18c-twentyeight-eic-parliament-'+decade,
          period:{from:decade,to:decade+9},events:[...base.events,...add].sort((a,b)=>a.year-b.year||a.id.localeCompare(b.id)),
          places:[],routes:[],colonial_polygons:[]});
      }
      for(const source of ds.sources||[])sourcesById.set(source.id,source);
      t20Eic28Ready=true;
    }catch(error){console.warn('T20 preview excluded; prior 27 stories preserved',error);}
  }
  // Twenty-ninth T23: Sulu opposition, Kedah/Penang, Andaman Indigenous land and British seizure of VOC spice forts.
  if(preview18cReady){
    try{
      const res=await fetch('data/stories/serial/chronology-preview-t23-penang-kedah-moluccas-1768-1796.json',{cache:'no-store'});
      if(!res.ok)throw new Error('T23 source dataset missing');
      const ds=await res.json(),es=ds.events||[],src=new Set((ds.sources||[]).map(s=>s.id));
      if(ds.schema!=='atlas-18c-t23-eic-penang-moluccas-indigenous-v1'||
       ds.editorial_status!=='research_preview_not_published'||es.length!==36||
       ds.provenance?.original_merge_groups!==5||ds.provenance?.original_candidate_ids!==12||
       ds.provenance?.original_B_keys!==13||ds.provenance?.mapped_original_ids!==12||
       ds.places?.length||ds.routes?.length||ds.colonial_polygons?.length||
       es.some(e=>e.year<1768||e.year>1796||e.start_year!==e.year||e.end_year!==e.year||
        e.publication_status!=='research_only'||e.historical_control_boundary_verified!==false||
        e.area_sqkm!==null||e.actual_English_land_area_sqkm!==null||e.territorial_claim!==false||
        e.fill_authorized!==false||!e.source_ids?.length||e.source_ids.some(id=>!src.has(id))||
        (e.lat===null?e.lng!==null:!Number.isFinite(e.lat)||!Number.isFinite(e.lng))))
       throw new Error('T23 GIS, provenance or historical actor validation failed');
      for(let decade=1700;decade<=1790;decade+=10){
       const base=serialPreviewByDecade.get(decade)||{...ds,events:[],places:[],routes:[],colonial_polygons:[]};
       const add=es.filter(e=>e.year>=decade&&e.year<decade+10);
       if(add.some(x=>base.events.some(y=>y.id===x.id)))throw new Error('T23 duplicated Atlas event');
       serialPreviewByDecade.set(decade,{...base,dataset_id:'18c-twentynine-southeastasia-'+decade,
        period:{from:decade,to:decade+9},events:[...base.events,...add].sort((a,b)=>a.year-b.year||a.id.localeCompare(b.id)),
        places:[],routes:[],colonial_polygons:[]});
      }
      for(const s of ds.sources||[])sourcesById.set(s.id,s);
      t23Penang29Ready=true;
    }catch(err){console.warn('T23 preview excluded; 28 prior articles preserved',err);}
  }
  // Thirtieth T28: actual Havana fort seizure, disputed Port Egmont claims and independent Maltese resistance.
  if(preview18cReady){
    try{
      const response=await fetch('data/stories/serial/chronology-preview-t28-havana-egmont-malta-1762-1799.json',{cache:'no-store'});
      if(!response.ok)throw new Error('T28 historical evidence unavailable');
      const ds=await response.json(),es=ds.events||[],src=new Set((ds.sources||[]).map(s=>s.id));
      if(ds.schema!=='atlas-18c-t28-havana-egmont-malta-v1'||ds.editorial_status!=='research_preview_not_published'||es.length!==33||
        ds.provenance?.original_merge_groups!==2||ds.provenance?.original_candidate_ids!==4||ds.provenance?.original_B_keys!==4||ds.provenance?.mapped_original_ids!==4||
        ds.places?.length||ds.routes?.length||ds.colonial_polygons?.length||
        es.some(e=>e.year<1762||e.year>1799||e.start_year!==e.year||e.end_year!==e.year||
          e.publication_status!=='research_only'||e.historical_control_boundary_verified!==false||e.area_sqkm!==null||e.actual_English_land_area_sqkm!==null||
          e.territorial_claim!==false||e.fill_authorized!==false||!e.source_ids?.length||e.source_ids.some(id=>!src.has(id))||
          (e.lat===null?e.lng!==null:!Number.isFinite(e.lat)||!Number.isFinite(e.lng))))
        throw new Error('T28 source and GIS review failed');
      for(let decade=1700;decade<=1790;decade+=10){
        const base=serialPreviewByDecade.get(decade)||{...ds,events:[],places:[],routes:[],colonial_polygons:[]};
        const add=es.filter(e=>e.year>=decade&&e.year<decade+10);
        if(add.some(e=>base.events.some(x=>x.id===e.id)))throw new Error('T28 duplicate Atlas event');
        serialPreviewByDecade.set(decade,{...base,dataset_id:'18c-thirty-havana-egmont-malta-'+decade,
          period:{from:decade,to:decade+9},events:[...base.events,...add].sort((a,b)=>a.year-b.year||a.id.localeCompare(b.id)),
          places:[],routes:[],colonial_polygons:[]});
      }
      for(const s of ds.sources||[])sourcesById.set(s.id,s);
      t28HavanaMalta30Ready=true;
    }catch(err){console.warn('T28 preview excluded; all 29 previous story drafts preserved',err);}
  }
  // Thirty-first 18C T33: Scottish merchants' slave-trade accounts, emancipatory lawsuits and the 1792 abolition debate.
  if(preview18cReady){
    try{
      const response=await fetch('data/stories/serial/chronology-preview-t33-scotland-slavery-courts-1707-1792.json',{cache:'no-store'});
      if(!response.ok)throw new Error('T33 verified Scots slavery lawsuit chronology missing');
      const ds=await response.json(),es=ds.events||[],src=new Set((ds.sources||[]).map(s=>s.id));
      if(ds.schema!=='atlas-18c-t33-scotland-slavery-freedom-court-v1'||ds.editorial_status!=='research_preview_not_published'||es.length!==29||
        ds.provenance?.original_merge_groups!==0||ds.provenance?.original_candidate_ids!==0||ds.provenance?.original_B_keys!==0||ds.provenance?.mapped_original_ids!==0||
        ds.places?.length||ds.routes?.length||ds.colonial_polygons?.length||
        es.some(e=>e.year<1707||e.year>1792||e.start_year!==e.year||e.end_year!==e.year||
          e.publication_status!=='research_only'||e.historical_control_boundary_verified!==false||e.area_sqkm!==null||e.actual_English_land_area_sqkm!==null||
          e.territorial_claim!==false||e.fill_authorized!==false||e.research_original_record_ids?.length||!e.source_ids?.length||e.source_ids.some(id=>!src.has(id))||
          (e.lat===null?e.lng!==null:!Number.isFinite(e.lat)||!Number.isFinite(e.lng))))
        throw new Error('T33 false original provenance, time scope or GIS authority');
      for(let decade=1700;decade<=1790;decade+=10){
        const base=serialPreviewByDecade.get(decade)||{...ds,events:[],places:[],routes:[],colonial_polygons:[]};
        const add=es.filter(e=>e.year>=decade&&e.year<decade+10);
        if(add.some(e=>base.events.some(x=>x.id===e.id)))throw new Error('T33 duplicate Atlas event');
        serialPreviewByDecade.set(decade,{...base,dataset_id:'18c-thirtyone-scottish-slavery-courts-'+decade,
          period:{from:decade,to:decade+9},events:[...base.events,...add].sort((a,b)=>a.year-b.year||a.id.localeCompare(b.id)),
          places:[],routes:[],colonial_polygons:[]});
      }
      for(const s of ds.sources||[])sourcesById.set(s.id,s);
      t33ScottishFreedom31Ready=true;
    }catch(err){console.warn('T33 slavery court research omitted; first 30 research articles retained',err);}
  }
  // Batch 33: 3 separate original-dossier readers; one chronology dataset with 5 individually verified 1126-crosswalk IDs.
  if(preview18cReady){
    try{
      const response=await fetch('data/stories/serial/chronology-preview-r33-three-archival-gaps-1761-1790.json',{cache:'no-store'});
      if(!response.ok)throw new Error('R33 original archive dossiers missing');
      const ds=await response.json(),es=ds.events||[],src=new Set((ds.sources||[]).map(s=>s.id));
      const originals=new Set(es.flatMap(e=>e.research_original_record_ids||[])),grps=new Set(es.map(e=>e.research_merge_group_id).filter(Boolean));
      if(ds.schema!=='atlas-18c-r33-three-original-gaps-v1'||ds.editorial_status!=='research_preview_not_published'||
         es.length!==26||originals.size!==5||grps.size!==3||ds.provenance?.original_merge_groups!==3||
         ds.provenance?.mapped_original_ids!==5||ds.provenance?.original_source_key_count!==8||
         ds.places?.length||ds.routes?.length||ds.colonial_polygons?.length||
         es.some(e=>e.year<1761||e.year>1790||e.start_year!==e.year||e.end_year!==e.year||
          e.publication_status!=='research_only'||e.historical_control_boundary_verified!==false||e.area_sqkm!==null||
          e.actual_English_land_area_sqkm!==null||e.territorial_claim!==false||e.fill_authorized!==false||
          !e.source_ids?.length||e.source_ids.some(id=>!src.has(id))||
          (e.lat===null?e.lng!==null:!Number.isFinite(e.lat)||!Number.isFinite(e.lng))))
        throw new Error('R33 strict historical archive, chronological and GIS guard failed');
      for(let decade=1700;decade<=1790;decade+=10){
        const base=serialPreviewByDecade.get(decade)||{...ds,events:[],places:[],routes:[],colonial_polygons:[]};
        const add=es.filter(e=>e.year>=decade&&e.year<decade+10);
        if(add.some(e=>base.events.some(x=>x.id===e.id)))throw new Error('R33 event ID duplicate');
        serialPreviewByDecade.set(decade,{...base,dataset_id:'18c-r33-awadh-calabar-mikmaq-'+decade,
          period:{from:decade,to:decade+9},events:[...base.events,...add].sort((a,b)=>a.year-b.year||a.id.localeCompare(b.id)),
          places:[],routes:[],colonial_polygons:[]});
      }
      for(const s of ds.sources||[])sourcesById.set(s.id,s);
      r33OriginalResearchThreeStoriesReady=true;
    }catch(err){console.warn('R33 dossier review not loaded; 31 previous drafts preserved',err);}
  }
  const reviewEarlyTopics=reviewParams.get('review18c')==='1';
  const reviewCrossCenturyTopics=reviewParams.get('review19c')==='1';
  if(preview18cReady&&(reviewEarlyTopics||reviewCrossCenturyTopics)){
   const supplements=[
    ['chronology-preview-acadia-jamaica-1704-1774.json',1799],
    ['chronology-preview-archive-gaps-1719-1798.json',1799],
    ['chronology-preview-deportation-and-slave-laws-1755-1788.json',1799],
    ['chronology-preview-ship-resistance-and-company-treaties-1722-1765.json',1799],
    ['chronology-preview-final-priority-records-1700-1798.json',1799],
    ['chronology-preview-west-africa-archive-followup-1722-1779.json',1799],
    ['chronology-preview-barbados-west-india-regiments-1701-1807.json',1807],
    ['chronology-preview-privateering-malacca-1702-1825.json',1825]
   ];
   if(reviewEarlyTopics)supplements.unshift(
    ['chronology-preview-statia-bencoolen-1704-1786.json',1799],
    ['chronology-preview-antigua-bermuda-bahamas-1701-1796.json',1799]
   );
   for(const [file,lastYear] of supplements){
    try{
      const response=await fetch('data/stories/serial/'+file,{cache:'no-store'});
      if(!response.ok)throw new Error('18C topic supplement unavailable');
      const {schema,editorial_status:status,events,routes,sources}=await response.json();
      const sourceIds=new Set(sources.map(source=>source.id));
      const eventIds=new Set(events.map(event=>event.id));
      const routeIds=new Set(routes.map(route=>route.id));
      const eventYears=new Map(events.map(event=>[event.id,event.year]));
      const visibleEvents=events.filter(event=>event.year<1800||
       (reviewCrossCenturyTopics&&serialPreviewByDecade.has(decadeForYear(event.year))));
      const decades=new Set(visibleEvents.map(event=>decadeForYear(event.year)));
      const knownEventIds=new Set([...serialPreviewByDecade.values()].flatMap(dataset=>dataset.events.map(event=>event.id)));
      const validPoint=([lat,lng])=>Number.isFinite(lat)&&Math.abs(lat)<=90&&Number.isFinite(lng)&&Math.abs(lng)<=180;
      const cited=item=>item.source_ids?.length&&item.source_ids.every(id=>sourceIds.has(id));
      if(schema!=='atlas-18c-topic-supplement-v1'||status!=='research_preview_not_published'||
         eventIds.size!==events.length||routeIds.size!==routes.length||sourceIds.size!==sources.length||
         sources.some(source=>sourcesById.has(source.id))||[...decades].some(decade=>!serialPreviewByDecade.has(decade))||
         events.some(event=>knownEventIds.has(event.id)||!Number.isInteger(event.year)||event.year<1700||event.year>lastYear||
          event.start_year!==event.year||event.end_year!==event.year||!cited(event)||event.publication_status!=='research_only'||event.territorial_claim!==false||
          (event.lat===null?event.lng!==null:!validPoint([event.lat,event.lng])))||
         routes.some(route=>route.dash_only!==true||!cited(route)||route.coords?.length!==2||!route.coords.every(validPoint)||
          !route.related_event_ids?.length||!route.related_event_ids.every(id=>eventYears.get(id)===route.year)))
        throw new Error('18C topic supplement failed chronology, source or geography checks');
      for(const decade of decades){
        const base=serialPreviewByDecade.get(decade);
        const sameDecade=item=>decadeForYear(item.year)===decade;
        serialPreviewByDecade.set(decade,{...base,
          events:[...base.events,...visibleEvents.filter(sameDecade)].sort((a,b)=>a.year-b.year||a.id.localeCompare(b.id)),
          routes:[...base.routes,...routes.filter(sameDecade)]});
      }
      for(const source of sources)sourcesById.set(source.id,source);
    }catch(error){console.warn('18C topic supplement excluded',file,error);}
   }
  }
  // Public archive-backed route dossiers only: deliberately independent of the
  // research story gates. Load after all 18C chronology/supplement replacements.
  if(preview18cReady){
   try{
    const response=await fetch('data/historical-routes-batch02.json',{cache:'no-store'});
    if(!response.ok)throw new Error('Atlantic route dossiers missing');
    const doc=await response.json();
    const expected=new Map([
     ['R01-1774-AFRICA-BRISTOL-NEW-CALABAR',[1774,1774,'outbound_slave_trade','archive_catalogue_documented_departure_year']],
     ['R02-1774-1775-AFRICA-NEW-CALABAR-ST-KITTS',[1774,1775,'transatlantic_slave_transport','archive_catalogue_documented_sequence_date_range_only']],
     ['R03-1767-1768-ELEANOR-CARLISLE-BAY-BRISTOL',[1767,1768,'colonial_sugar_cargo_declared_destination','bill_of_lading_destination_only_arrival_unverified']]
    ]);
    const {sources,routes}=doc;
    const sourceIds=new Set((sources||[]).map(s=>s.id));
    const ids=new Set((routes||[]).map(r=>r.id));
    const knownRoutes=new Set([...serialPreviewByDecade.values()].flatMap(d=>(d.routes||[]).map(r=>r.id)));
    const validPoint=p=>Array.isArray(p)&&p.length===2&&p.every(Number.isFinite)&&Math.abs(p[0])<=90&&Math.abs(p[1])<=180;
    if(doc.schema!=='atlas-public-route-dossiers-batch02-v1'||doc.scope!=='route_dossiers_only'||
       Object.keys(doc).some(k=>!['schema','scope','sources','routes'].includes(k))||
       !Array.isArray(sources)||sources.length!==7||sourceIds.size!==7||
       sources.some(s=>!s.id?.startsWith('R02B-')||sourcesById.has(s.id)||!s.publisher||!s.title||!/^https:\/\//.test(s.url))||
       !Array.isArray(routes)||routes.length!==expected.size||ids.size!==expected.size||
       routes.some(r=>{
        const e=expected.get(r.id);
        return !e||knownRoutes.has(r.id)||r.year!==e[0]||r.start_year!==e[0]||r.end_year!==e[1]||
         r.route_purpose!==e[2]||r.evidence_status!==e[3]||
         JSON.stringify(r.valid_years)!==JSON.stringify(Array.from({length:e[1]-e[0]+1},(_,i)=>e[0]+i))||
         !serialPreviewByDecade.has(decadeForYear(r.year))||!r.name||!r.date_label||!r.note||
         r.coords?.length!==2||!r.coords.every(validPoint)||r.segments!==undefined||
         r.story_id!==undefined||!Array.isArray(r.related_event_ids)||r.related_event_ids.length!==0||
         !r.source_ids?.length||!r.source_ids.every(id=>sourceIds.has(id))||
         !r.source_ids.includes(r.id.startsWith('R03-')?'R02B-BRISTOL-AC-MU-2-12D':'R02B-BRISTOL-247')||
         r.route_kind!=='documented-endpoints-connection'||r.travel_mode!=='sea'||r.dash_only!==true||
         r.position_is_historical_survey!==false||r.historical_control_boundary_verified!==false||
         r.territorial_claim!==false||r.fill_authorized!==false||r.area_sqkm!==null||r.exclude_from_area_aggregation!==true;
       }))throw new Error('Atlantic route-only evidence/geometry gate failed');
    // Commit only after full validation; no events, topics, approvals or GIS features are added.
    for(const s of sources)sourcesById.set(s.id,s);
    for(const r of routes){
     const d=decadeForYear(r.year),base=serialPreviewByDecade.get(d);
     serialPreviewByDecade.set(d,{...base,routes:[...(base.routes||[]),r]});
    }
   }catch(error){console.warn('Atlantic route dossiers withheld; existing chronology retained',error);}
  }
  // Third batch: independent named-endpoint dossiers, never events or story releases.
  // Preserve ordinary/review scope; R20 is withheld in research, never registered here.
  if(preview18cReady&&[1660,1770,1790,1870].every(d=>serialPreviewByDecade.has(d))){
   try{
    const response=await fetch('data/historical-routes-batch03.json',{cache:'no-store'});
    if(!response.ok)throw new Error('Batch03 route dossiers missing');
    const doc=await response.json();
    // Pinned water-only geometry: no fallback to land-based archival endpoints.
    const expected=new Map([
     ["B03-1668-NONSUCH-GRAVESEND-RUPERT",[1668,1668,"pre_charter_fur_trade_exploration","published_journal_abridgment_and_museum_crosscheck","B03-ROBSON-1752","partial_journal_supported_water_corridors",[[51.44206,0.37106],[51.49,-78.76]],[[[61.05,-63.6],[61.45,-66.8],[62.05,-70.2],[62.85,-73.8],[62.95,-75],[62.8,-76.8],[62.75,-78.6],[61.5,-79],[59.5,-79],[57.8,-79.2]],[[55.5,-80.6],[54.2,-80.6],[53.2,-80.4],[52.6,-80.5],[52,-80.1],[51.75,-79.5],[51.72,-79.12]]]]],
     ["B03-1773-DARTMOUTH-LONDON-BOSTON",[1773,1773,"east_india_company_tea_cargo","primary_document_edition_and_arrival_crosscheck","B03-ROTCH-1774","partial_offshore_direction_with_unverified_uk_passage_gap",[[51.50853,-0.12574],[42.35843,-71.05977]],[[[51.62,1.7],[51.8,2.1]],[[48,-12],[46.5,-30],[42.45,-69],[42.37,-70.6],[42.37,-70.7]]]]],
     ["B03-1792-HALIFAX-FREETOWN-BLACK-MIGRATION",[1792,1792,"black_community_organized_migration","official_history_documented_community_migration","B03-PARKS-PETERS","offshore_direction_only",[[44.647401,-63.590651],[8.48714,-13.2356]],[[[44.54,-63.48],[44.4,-63.4],[43.5,-62.7],[22,-35],[12,-27],[8.6,-14.2],[8.55,-13.6],[8.52,-13.24]]]]]
    ]);
    const {sources,routes}=doc;
    const sourceIds=new Set((sources||[]).map(s=>s.id));
    const ids=new Set((routes||[]).map(r=>r.id));
    const knownRoutes=new Set([...serialPreviewByDecade.values()].flatMap(d=>(d.routes||[]).map(r=>r.id)));
    const validPoint=p=>Array.isArray(p)&&p.length===2&&p.every(Number.isFinite)&&Math.abs(p[0])<=90&&Math.abs(p[1])<=180;
    if(doc.schema!=='atlas-public-route-dossiers-batch03-v1'||doc.scope!=='route_dossiers_only'||
       Object.keys(doc).some(k=>!['schema','scope','sources','routes'].includes(k))||
       !Array.isArray(sources)||sources.length!==16||sourceIds.size!==16||
       sources.some(s=>!s.id?.startsWith('B03-')||sourcesById.has(s.id)||!s.publisher||!s.title||!/^https:\/\//.test(s.url))||
       !Array.isArray(routes)||routes.length!==expected.size||ids.size!==expected.size||
       routes.some(r=>{
        const e=expected.get(r.id);
        return !e||knownRoutes.has(r.id)||r.year!==e[0]||r.start_year!==e[0]||r.end_year!==e[1]||
         r.route_purpose!==e[2]||r.evidence_status!==e[3]||
         JSON.stringify(r.valid_years)!==JSON.stringify(Array.from({length:e[1]-e[0]+1},(_,i)=>e[0]+i))||
         !serialPreviewByDecade.has(decadeForYear(r.year))||!r.name||!r.date_label||!r.note||
         r.coords?.length!==2||!r.coords.every(validPoint)||
         JSON.stringify(r.coords)!==JSON.stringify(e[6])||
         r.geometry_status!==e[5]||r.no_intermediate_stops_implied!==true||
         r.geometry_precision!=='documented_endpoints_separate_water_only_schematic_vertices_not_ship_positions'||
         !Array.isArray(r.segments)||!r.segments.length||
         r.segments.some(s=>!Array.isArray(s)||s.length<2||!s.every(validPoint))||
         JSON.stringify(r.segments)!==JSON.stringify(e[7])||
         r.story_id!==undefined||!Array.isArray(r.related_event_ids)||r.related_event_ids.length!==0||
         !r.source_ids?.length||!r.source_ids.every(id=>sourceIds.has(id))||
         !r.source_ids.includes(e[4])||!r.source_ids.includes('B03-GEO-GSHHG')||
         (r.year===1668&&!r.source_ids.includes('B03-ROBSON-1752-FULLTEXT'))||
         r.route_kind!=='documented-endpoints-connection'||r.travel_mode!=='sea'||r.dash_only!==true||
         r.position_is_historical_survey!==false||r.historical_control_boundary_verified!==false||
         r.territorial_claim!==false||r.fill_authorized!==false||r.area_sqkm!==null||r.exclude_from_area_aggregation!==true;
       }))throw new Error('Batch03 route-only evidence/geometry gate failed');
    // Commit only after full validation; no events, topics, approvals or GIS features are added.
    for(const s of sources)sourcesById.set(s.id,s);
    for(const r of routes){
     const d=decadeForYear(r.year),base=serialPreviewByDecade.get(d);
     serialPreviewByDecade.set(d,{...base,routes:[...(base.routes||[]),r]});
    }
   }catch(error){console.warn('Batch03 route dossiers withheld; existing chronology retained',error);}
  }
  // Fourth batch: independent migration dossiers, never events or story releases.
  // Preserve ordinary/review scope; Leonidas remains research only.
  if(preview18cReady&&[1780,1840].every(d=>serialPreviewByDecade.has(d))){
   try{
    const response=await fetch('data/historical-routes-batch04.json',{cache:'no-store'});
    if(!response.ok)throw new Error('Batch04 route dossiers missing');
    const doc=await response.json();
    // Pinned water-only geometry: no fallback to land-based archival endpoints.
    const expected=new Map([["B04-1787-1788-FIRST-FLEET-PORTSMOUTH-BOTANY",[1787,1788,"penal_transportation_first_fleet","primary_journal_transcription_and_institutional_crosscheck",["B04-BRADLEY","B04-BRADLEY-CATALOGUE","B04-FIRST-FLEET","B04-BOTANY-COUNTRY","B04-GEO-PORTSMOUTH","B04-GEO-BOTANY","B04-GEO-GSHHG"],"partial_journal_supported_water_corridors",[[50.79899,-1.09125],[-33.9897,151.25]],[[[50.6,-1.67],[50.3,-2.5],[49.9,-4.3],[47.833333,-12.233333],[42.4,-11.5],[32.316667,-16.35],[30.4,-15.5],[28.65,-15.95],[28.48,-16.13]],[[28.38,-16.12],[24,-19],[17,-22],[15,-23],[9.8,-23],[7.483333,-21.683333],[0,-26],[-15,-30]],[[-20,-34],[-23.6,-41.55],[-23.32,-42.45],[-23.12,-43.08]],[[-23.16,-43.08],[-26,-39],[-32,-25],[-34.666667,0],[-33.9,16.8],[-33.78,18]],[[-33.78,18],[-34.8,17.5],[-36,19],[-38.783333,22.6],[-40.35,53.116667],[-40.966667,70.2],[-41.133333,77.5],[-42,135.5],[-44.35,145.5],[-44,147.1],[-43.7,148.5],[-41.283333,150.716667],[-40,151.366667],[-38.166667,151.15],[-37.316667,151.75],[-35.8,151.6],[-34.1,151.55],[-34.04,151.3]]]]],["B04-1845-FUTTLE-ROZACK-CALCUTTA-TRINIDAD",[1845,1845,"indian_indentured_labour_migration","primary_register_and_later_institutional_route_crosscheck",["B04-TT-REGISTER-A","B04-TT-ST-HELENA","B04-TT-ARRIVAL","B04-TT-PARLIAMENT","B04-GEO-GSHHG"],"partial_documented_south_atlantic_corridor_indian_ocean_withheld",[[22.56263,88.36304],[10.64738,-61.50948]],[[[-35.5,19],[-34.8,15],[-27,-1],[-17,-7.2]],[[-15.7,-7.1],[-10,-20],[0,-36],[10,-52],[11.6,-60]]]]]]);
    const {sources,routes}=doc;
    const sourceIds=new Set((sources||[]).map(s=>s.id));
    const ids=new Set((routes||[]).map(r=>r.id));
    const knownRoutes=new Set([...serialPreviewByDecade.values()].flatMap(d=>(d.routes||[]).map(r=>r.id)));
    const validPoint=p=>Array.isArray(p)&&p.length===2&&p.every(Number.isFinite)&&Math.abs(p[0])<=90&&Math.abs(p[1])<=180;
    if(doc.schema!=='atlas-public-route-dossiers-batch04-v1'||doc.scope!=='route_dossiers_only'||
       Object.keys(doc).some(k=>!['schema','scope','sources','routes'].includes(k))||
       !Array.isArray(sources)||sources.length!==11||sourceIds.size!==11||
       sources.some(s=>!s.id?.startsWith('B04-')||sourcesById.has(s.id)||!s.publisher||!s.title||!/^https:\/\//.test(s.url))||
       !Array.isArray(routes)||routes.length!==expected.size||ids.size!==expected.size||
       routes.some(r=>{
        const e=expected.get(r.id);
        return !e||knownRoutes.has(r.id)||r.year!==e[0]||r.start_year!==e[0]||r.end_year!==e[1]||
         r.route_purpose!==e[2]||r.evidence_status!==e[3]||
         JSON.stringify(r.valid_years)!==JSON.stringify(Array.from({length:e[1]-e[0]+1},(_,i)=>e[0]+i))||
         !serialPreviewByDecade.has(decadeForYear(r.year))||!r.name||!r.date_label||!r.note||
         r.coords?.length!==2||!r.coords.every(validPoint)||
         JSON.stringify(r.coords)!==JSON.stringify(e[6])||
         r.geometry_status!==e[5]||r.no_intermediate_stops_implied!==true||
         r.geometry_precision!=='documented_endpoints_separate_water_only_schematic_vertices_not_ship_positions'||
         !Array.isArray(r.segments)||!r.segments.length||
         r.segments.some(s=>!Array.isArray(s)||s.length<2||!s.every(validPoint))||
         JSON.stringify(r.segments)!==JSON.stringify(e[7])||
         r.story_id!==undefined||!Array.isArray(r.related_event_ids)||r.related_event_ids.length!==0||
         !r.source_ids?.length||!r.source_ids.every(id=>sourceIds.has(id))||
         JSON.stringify(r.source_ids)!==JSON.stringify(e[4])||!r.source_ids.includes('B04-GEO-GSHHG')||
         r.route_kind!=='documented-endpoints-connection'||r.travel_mode!=='sea'||r.dash_only!==true||
         r.position_is_historical_survey!==false||r.historical_control_boundary_verified!==false||
         r.territorial_claim!==false||r.fill_authorized!==false||r.area_sqkm!==null||r.exclude_from_area_aggregation!==true;
       }))throw new Error('Batch04 route-only evidence/geometry gate failed');
    // Commit only after full validation; no events, topics, approvals or GIS features are added.
    for(const s of sources)sourcesById.set(s.id,s);
    for(const r of routes){
     const d=decadeForYear(r.year),base=serialPreviewByDecade.get(d);
     serialPreviewByDecade.set(d,{...base,routes:[...(base.routes||[]),r]});
    }
   }catch(error){console.warn('Batch04 route dossiers withheld; existing chronology retained',error);}
  }
  // Fifth batch: independent phosphate export dossiers, never events or story releases.
  // Require both existing published and approved story owners; no new event or approval.
  if(serialPreviewByDecade.has(1920)){
   try{
    const response=await fetch('data/historical-routes-batch05.json',{cache:'no-store'});
    if(!response.ok)throw new Error('Batch05 route dossiers missing');
    const doc=await response.json();
    // Pinned water-only geometry: no fallback to land-based archival endpoints.
    const expected=new Map([["B05-1926-STROMA-BANABA-AUCKLAND",[1926,1926,"banaba_phosphate_export_single_voyage","contemporary_shipping_reports_and_commission_statistics",["B05-WC19261007.2.78","B05-ODT19261004.2.34","B05-AJHR1928-H29","B05-BAN-ROYALTY","B05-BAN-COMMUNITY","B05-GEO-BAN","B05-GEO-AKL","B05-GEO-GSHHG"],"partial_separate_ocean_directions_island_passages_withheld",[[-0.855,169.539],[-36.85,174.76]],[[[-1.15,169.68],[-5,170.5],[-10,171.8],[-12,172.4]],[[-29.5,175.2],[-33.5,175.6],[-35.3,175.7]]],"E20-T083-BANABA-PHOSPHATE-1900-1997","E20-T083-ROY27",[{"name":"巴纳巴（Ocean Island）","role":"phosphate_loading","coords":[-0.855,169.539],"date":"1926年10月2日前，确切离港日未核"},{"name":"奥克兰","role":"phosphate_discharge","coords":[-36.85,174.76],"date":"1926-10-02"}]]],["B05-1926-STRATHLORNE-NAURU-PORT-CHALMERS",[1926,1926,"nauru_phosphate_export_single_voyage","contemporary_shipping_reports_and_commission_statistics",["B05-ODT19261117.2.55","B05-ESD19261106.2.106","B05-ODT19261102.2.31","B05-ESD19261020.2.2","B05-AJHR1928-H29","B05-NAU-CLAIM","B05-NAU-CASE","B05-GEO-NAU","B05-GEO-AKL","B05-GEO-LYT","B05-GEO-PC","B05-GEO-GSHHG"],"partial_separate_ocean_directions_island_passages_withheld",[[-0.52642,166.93527],[-45.817,170.617]],[[[-0.83,167.05],[-5,167.8],[-9,168.65],[-11.5,169]],[[-43.65,173.45],[-44.1,173.3],[-45,172.1],[-45.7,171.25]]],"E20-T084-NAURU-PHOSPHATE-1906-1994","E20-T084-MAND20",[{"name":"瑙鲁","role":"phosphate_loading","coords":[-0.52642,166.93527],"date":"1926-10-15离港"},{"name":"奥克兰","role":"coal_bunkering","coords":[-36.85,174.76],"date":"1926-11-01抵港"},{"name":"利特尔顿","role":"phosphate_discharge","coords":[-43.6,172.72],"date":"11月1日后、16日前；实到日未核"},{"name":"查尔默斯港","role":"remaining_phosphate_discharge","coords":[-45.817,170.617],"date":"1926-11-16"}]]]]);
    const registry=await fetchModern20cReviewRegistry();
    const {sources,routes}=doc;
    const sourceIds=new Set((sources||[]).map(s=>s.id));
    const ids=new Set((routes||[]).map(r=>r.id));
    const knownRoutes=new Set([...serialPreviewByDecade.values()].flatMap(d=>(d.routes||[]).map(r=>r.id)));
    const validPoint=p=>Array.isArray(p)&&p.length===2&&p.every(Number.isFinite)&&Math.abs(p[0])<=90&&Math.abs(p[1])<=180;
    if(doc.schema!=='atlas-public-route-dossiers-batch05-v1'||doc.scope!=='route_dossiers_only'||
       Object.keys(doc).some(k=>!['schema','scope','sources','routes'].includes(k))||
       !Array.isArray(sources)||sources.length!==17||sourceIds.size!==17||
       sources.some(s=>!s.id?.startsWith('B05-')||sourcesById.has(s.id)||!s.publisher||!s.title||!/^https:\/\//.test(s.url))||
       !Array.isArray(routes)||routes.length!==expected.size||ids.size!==expected.size||
       routes.some(r=>{
        const e=expected.get(r.id);
        return !e||knownRoutes.has(r.id)||r.year!==e[0]||r.start_year!==e[0]||r.end_year!==e[1]||
         r.route_purpose!==e[2]||r.evidence_status!==e[3]||
         JSON.stringify(r.valid_years)!==JSON.stringify(Array.from({length:e[1]-e[0]+1},(_,i)=>e[0]+i))||
         !serialPreviewByDecade.has(decadeForYear(r.year))||!r.name||!r.date_label||!r.note||
         r.coords?.length!==2||!r.coords.every(validPoint)||
         JSON.stringify(r.coords)!==JSON.stringify(e[6])||
         r.geometry_status!==e[5]||r.no_intermediate_stops_implied!==true||
         r.geometry_precision!=='documented_endpoints_separate_water_only_schematic_vertices_not_ship_positions'||
         !Array.isArray(r.segments)||!r.segments.length||
         r.segments.some(s=>!Array.isArray(s)||s.length<2||!s.every(validPoint))||
         JSON.stringify(r.segments)!==JSON.stringify(e[7])||
         r.story_id!==e[8]||r.story_entry_event_id!==e[9]||JSON.stringify(r.port_calls)!==JSON.stringify(e[10])||
         !registry.topics.some(t=>t.id===e[8]&&t.status==='published'&&t.publication_review==='approved'&&t.event_ids.includes(e[9]))||
         ![...serialPreviewByDecade.values()].some(d=>d.events?.some(v=>v.id===e[9]))||
         !Array.isArray(r.related_event_ids)||r.related_event_ids.length!==0||
         !r.source_ids?.length||!r.source_ids.every(id=>sourceIds.has(id))||
         JSON.stringify(r.source_ids)!==JSON.stringify(e[4])||!r.source_ids.includes('B05-GEO-GSHHG')||
         r.route_kind!=='documented-endpoints-connection'||r.travel_mode!=='sea'||r.dash_only!==true||
         r.position_is_historical_survey!==false||r.historical_control_boundary_verified!==false||
         r.territorial_claim!==false||r.fill_authorized!==false||r.area_sqkm!==null||r.exclude_from_area_aggregation!==true;
       }))throw new Error('Batch05 route-only evidence/geometry gate failed');
    // Commit only after full validation; no events, topics, approvals or GIS features are added.
    for(const s of sources)sourcesById.set(s.id,s);
    for(const r of routes){
     const d=decadeForYear(r.year),base=serialPreviewByDecade.get(d);
     serialPreviewByDecade.set(d,{...base,routes:[...(base.routes||[]),r]});
    }
   }catch(error){console.warn('Batch05 route dossiers withheld; existing chronology retained',error);}
  }
  // Sixth batch: independent Lancaster homeward dossier, never events or story releases.
  // Require the existing approved company story; Unity remains research only.
  if(preview18cReady&&serialPreviewByDecade.has(1600)){
   try{
    const response=await fetch('data/historical-routes-batch06.json',{cache:'no-store'});
    if(!response.ok)throw new Error('Batch06 route dossiers missing');
    const doc=await response.json();
    // Pinned water-only geometry: no fallback to land-based archival endpoints.
    const expected=new Map([["B06-1603-LANCASTER-BANTAM-DOWNS",[1603,1603,"east_india_company_first_voyage_homeward_pepper_trade","primary_published_voyage_account_checked",["B06-PURCHAS-FOSTER","B06-FOSTER-CATALOGUE","B06-GEO-BANTAM","B06-GEO-DOWNS","B06-GEO-GSHHG"],"partial_journal_supported_water_corridors_storm_and_strait_gaps",[[-6.03,106.16],[51.2333,1.4333]],[[[-8.8,103],[-13,97]],[[-34,48],[-34.5,40]],[[-36,19.5],[-36,17],[-34,13.5],[-29,8],[-24,-0.5],[-19,-4.7],[-17,-7.2]],[[-15.7,-7.1],[-11,-11.6],[-8.3,-13.5],[-4,-16.8],[0,-19.5],[9,-23],[13.8,-25.5],[15.5,-25.7],[17.5,-27.3],[23.44,-27],[32,-27]],[[37.6,-24.5],[42,-19],[47.8,-12]],[[49.8,-5.8],[49.85,-3.6],[50.05,-2],[50.35,-0.6],[50.65,0.65],[50.92,1.3]]],"E6-T12","1600S-E014"]]]);
    const registry=await fetchModern20cReviewRegistry();
    const {sources,routes}=doc;
    const sourceIds=new Set((sources||[]).map(s=>s.id));
    const ids=new Set((routes||[]).map(r=>r.id));
    const knownRoutes=new Set([...serialPreviewByDecade.values()].flatMap(d=>(d.routes||[]).map(r=>r.id)));
    const validPoint=p=>Array.isArray(p)&&p.length===2&&p.every(Number.isFinite)&&Math.abs(p[0])<=90&&Math.abs(p[1])<=180;
    if(doc.schema!=='atlas-public-route-dossiers-batch06-v1'||doc.scope!=='route_dossiers_only'||
       Object.keys(doc).some(k=>!['schema','scope','sources','routes'].includes(k))||
       !Array.isArray(sources)||sources.length!==5||sourceIds.size!==5||
       sources.some(s=>!s.id?.startsWith('B06-')||sourcesById.has(s.id)||!s.publisher||!s.title||!/^https:\/\//.test(s.url))||
       !Array.isArray(routes)||routes.length!==expected.size||ids.size!==expected.size||
       routes.some(r=>{
        const e=expected.get(r.id);
        return !e||knownRoutes.has(r.id)||r.year!==e[0]||r.start_year!==e[0]||r.end_year!==e[1]||
         r.route_purpose!==e[2]||r.evidence_status!==e[3]||
         JSON.stringify(r.valid_years)!==JSON.stringify(Array.from({length:e[1]-e[0]+1},(_,i)=>e[0]+i))||
         !serialPreviewByDecade.has(decadeForYear(r.year))||!r.name||!r.date_label||!r.note||
         r.coords?.length!==2||!r.coords.every(validPoint)||
         JSON.stringify(r.coords)!==JSON.stringify(e[6])||
         r.geometry_status!==e[5]||r.no_intermediate_stops_implied!==true||
         r.geometry_precision!=='documented_endpoints_separate_water_only_schematic_vertices_not_ship_positions'||
         !Array.isArray(r.segments)||!r.segments.length||
         r.segments.some(s=>!Array.isArray(s)||s.length<2||!s.every(validPoint))||
         JSON.stringify(r.segments)!==JSON.stringify(e[7])||
         r.story_id!==e[8]||r.story_entry_event_id!==e[9]||
         !registry.topics.some(t=>t.id===e[8]&&t.status==='published'&&t.publication_review==='approved'&&t.event_ids.includes(e[9]))||
         ![...serialPreviewByDecade.values()].some(d=>d.events?.some(v=>v.id===e[9]))||
         !Array.isArray(r.related_event_ids)||r.related_event_ids.length!==0||
         !r.source_ids?.length||!r.source_ids.every(id=>sourceIds.has(id))||
         JSON.stringify(r.source_ids)!==JSON.stringify(e[4])||!r.source_ids.includes('B06-GEO-GSHHG')||
         r.route_kind!=='documented-endpoints-connection'||r.travel_mode!=='sea'||r.dash_only!==true||
         r.position_is_historical_survey!==false||r.historical_control_boundary_verified!==false||
         r.territorial_claim!==false||r.fill_authorized!==false||r.area_sqkm!==null||r.exclude_from_area_aggregation!==true;
       }))throw new Error('Batch06 route-only evidence/geometry gate failed');
    // Commit only after full validation; no events, topics, approvals or GIS features are added.
    for(const s of sources)sourcesById.set(s.id,s);
    for(const r of routes){
     const d=decadeForYear(r.year),base=serialPreviewByDecade.get(d);
     serialPreviewByDecade.set(d,{...base,routes:[...(base.routes||[]),r]});
    }
   }catch(error){console.warn('Batch06 route dossiers withheld; existing chronology retained',error);}
  }
  // Seventh batch: independent archive-backed forced-migration dossiers
  // Offshore direction only; no story, event, port, or territory changes.
  if(preview18cReady&&[1760,1770].every(d=>serialPreviewByDecade.has(d))){
   try{
    const response=await fetch('data/historical-routes-batch07.json',{cache:'no-store'});
    if(!response.ok)throw new Error('Batch07 route dossiers missing');
    const doc=await response.json();
    const expected=new Map([["B07-1774-FOX-CAMEROONS-DOMINICA",[1774,[[4,9.5],[15.4,-61.3]],[[[1,5],[1,-9]],[[1,-15],[14.5,-58]]],["B07-FOX-2012.5.1","B07-FOX-TRANSCRIPTION","B07-FOX-P03","B07-GEO-GSHHG"],["喀麦隆沿岸（区域）","多米尼克岛（区域）"],"1774年启航的船次（1775年2月22日返英）；中间航段确切日期未核"]],["B07-1764-BLACK-PRINCE-GOLD-COAST-ANTIGUA",[1764,[[5,-1],[17.1,-61.8]],[[[3.3,-1.8],[2.9,-10]],[[3,-15],[16.5,-59]]],["B07-BLACK-PRINCE-26","B07-BLACK-PRINCE-LIST","B07-GEO-GSHHG"],["黄金海岸（今加纳沿岸区域）","安提瓜岛（区域）"],"1764年（馆藏单件日期）；中间航段确切日期未核"]]]);
    const {sources,routes}=doc;
    const sourceIds=new Set((sources||[]).map(s=>s.id));
    const ids=new Set((routes||[]).map(r=>r.id));
    const knownRoutes=new Set([...serialPreviewByDecade.values()].flatMap(d=>(d.routes||[]).map(r=>r.id)));
    const equal=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
    if(doc.schema!=='atlas-public-route-dossiers-batch07-v1'||doc.scope!=='route_dossiers_only'||
       Object.keys(doc).some(k=>!['schema','scope','sources','routes'].includes(k))||
       !Array.isArray(sources)||sources.length!==6||sourceIds.size!==6||
       !equal(sources.map(s=>[s.id,s.url]),[["B07-FOX-2012.5.1","https://nmaahc.si.edu/object/nmaahc_2012.5.1"],["B07-FOX-TRANSCRIPTION","https://transcription.si.edu/projects/nmaahc/27039"],["B07-FOX-P03","https://transcription.si.edu/projects/nmaahc/27039/NMAAHC-2012_5_1_003/view"],["B07-BLACK-PRINCE-26","https://www.discoveringbristol.org.uk/browse/slavery/muster-roll361"],["B07-BLACK-PRINCE-LIST","https://www.discoveringbristol.org.uk/browse/slavery/moravian-/P450/"],["B07-GEO-GSHHG","https://www.ngdc.noaa.gov/mgg/shorelines/shorelines.html"]])||
       sources.some(s=>sourcesById.has(s.id)||!s.publisher||!s.title||!s.access)||
       !Array.isArray(routes)||routes.length!==expected.size||ids.size!==expected.size||
       routes.some(r=>{
        const e=expected.get(r.id);
        return !e||knownRoutes.has(r.id)||r.year!==e[0]||r.start_year!==e[0]||r.end_year!==e[0]||
         !equal(r.valid_years,[e[0]])||!equal(r.coords,e[1])||!equal(r.segments,e[2])||
         !equal(r.source_ids,e[3])||!equal(r.endpoint_labels,e[4])||r.date_label!==e[5]||
         !r.name||!r.note||!r.source_ids.every(id=>sourceIds.has(id))||
         !equal(r.related_event_ids,[])||r.story_id!==undefined||r.story_entry_event_id!==undefined||r.port_calls!==undefined||
         r.travel_mode!=="sea"||
         r.route_kind!=="documented-endpoints-connection"||
         r.category!=="voyage"||
         r.certainty!=="documented_endpoint_order_schematic_only"||
         r.geometry_precision!=="documented_endpoints_separate_water_only_schematic_vertices_not_ship_positions"||
         r.dash_only!==true||
         r.position_is_historical_survey!==false||
         r.historical_control_boundary_verified!==false||
         r.territorial_claim!==false||
         r.fill_authorized!==false||
         r.area_sqkm!==null||
         r.exclude_from_area_aggregation!==true||
         r.no_intermediate_stops_implied!==true||
         r.geometry_status!=="partial_separate_ocean_directions_unknown_ports_and_passages_withheld"||
         r.route_purpose!=="transatlantic_slave_transport"||
         r.evidence_status!=="institutional_archive_catalogue_documented_sequence";
       }))throw new Error('Batch07 route-only evidence/geometry gate failed');
    for(const s of sources)sourcesById.set(s.id,s);
    for(const r of routes){
     const d=decadeForYear(r.year),base=serialPreviewByDecade.get(d);
     serialPreviewByDecade.set(d,{...base,routes:[...(base.routes||[]),r]});
    }
   }catch(error){console.warn('Batch07 route dossiers withheld; existing chronology retained',error);}
  }
  // Eighth batch: independent Hesperus labour migration dossier
  // Druid remains research only; never release an event or story.
  if(preview18cReady&&serialPreviewByDecade.has(1830)){
   try{
    const response=await fetch('data/historical-routes-batch08.json',{cache:'no-store'});
    if(!response.ok)throw new Error('Batch08 route dossiers missing');
    const doc=await response.json();
    const expected=new Map([["B08-1838-HESPERUS-CALCUTTA-DEMERARA",[1838,[[22.56263,88.36304],[6.80448,-58.15527]],[[[20.5,88.3],[15,88.3]],[[12,-49],[8,-56.5]]],["B08-BL-F728","B08-RHS-DIARY","B08-BOMBAY-18391123","B08-GUYANA-NT","B08-GUYANA-NAG","B08-GEO-SANDHEADS","B08-GEO-DEMERARA","B08-GEO-GSHHG"],["加尔各答（城市参考）","德梅拉拉／乔治敦（区域参考）"],"1838年1月29日离加尔各答；5月5日官方抵达纪念口径"]]]);
    const {sources,routes}=doc;
    const sourceIds=new Set((sources||[]).map(s=>s.id));
    const ids=new Set((routes||[]).map(r=>r.id));
    const knownRoutes=new Set([...serialPreviewByDecade.values()].flatMap(d=>(d.routes||[]).map(r=>r.id)));
    const equal=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
    if(doc.schema!=='atlas-public-route-dossiers-batch08-v1'||doc.scope!=='route_dossiers_only'||
       Object.keys(doc).some(k=>!['schema','scope','sources','routes'].includes(k))||
       !Array.isArray(sources)||sources.length!==8||sourceIds.size!==8||
       !equal(sources.map(s=>[s.id,s.url]),[["B08-BL-F728","https://searcharchives.bl.uk/catalog/032-003433059"],["B08-RHS-DIARY","https://blog.royalhistsoc.org/2020/01/29/beyond-this-day-29-january-1838-indian-indentured-trade-and-the-first-crossing/"],["B08-BOMBAY-18391123","https://upload.wikimedia.org/wikipedia/commons/e/ee/Bombay_Courier%2C_23_November_1839_%28IA_dli.granth.3312%29.pdf#page=4"],["B08-GUYANA-NT","https://ntg.gov.gy/monument/indian-arrival-monument/"],["B08-GUYANA-NAG","https://nationalarchives.gov.gy/indian-immigration/"],["B08-GEO-SANDHEADS","https://searcharchives.bl.uk/catalog/041-002239768"],["B08-GEO-DEMERARA","https://www.geonames.org/advanced-search.html?country=GY&q=Guyana"],["B08-GEO-GSHHG","https://www.ngdc.noaa.gov/mgg/shorelines/shorelines.html"]])||
       sources.some(s=>sourcesById.has(s.id)||!s.publisher||!s.title||!s.access)||
       !Array.isArray(routes)||routes.length!==expected.size||ids.size!==expected.size||
       routes.some(r=>{
        const e=expected.get(r.id);
        return !e||knownRoutes.has(r.id)||r.year!==e[0]||r.start_year!==e[0]||r.end_year!==e[0]||
         !equal(r.valid_years,[e[0]])||!equal(r.coords,e[1])||!equal(r.segments,e[2])||
         !equal(r.source_ids,e[3])||!equal(r.endpoint_labels,e[4])||r.date_label!==e[5]||
         !r.name||!r.note||!r.source_ids.every(id=>sourceIds.has(id))||
         !equal(r.related_event_ids,[])||r.story_id!==undefined||r.story_entry_event_id!==undefined||r.port_calls!==undefined||
         r.travel_mode!=="sea"||
         r.route_kind!=="documented-endpoints-connection"||
         r.category!=="voyage"||
         r.certainty!=="documented_endpoint_order_schematic_only"||
         r.geometry_precision!=="documented_endpoints_separate_water_only_schematic_vertices_not_ship_positions"||
         r.dash_only!==true||
         r.position_is_historical_survey!==false||
         r.historical_control_boundary_verified!==false||
         r.territorial_claim!==false||
         r.fill_authorized!==false||
         r.area_sqkm!==null||
         r.exclude_from_area_aggregation!==true||
         r.no_intermediate_stops_implied!==true||
         r.geometry_status!=="partial_departure_arrival_directions_intermediate_passage_withheld"||
         r.route_purpose!=="indian_indenture_plantation_labour_transport"||
         r.evidence_status!=="contemporary_departure_letter_arrival_report_and_diary_catalogue";
       }))throw new Error('Batch08 route-only evidence/geometry gate failed');
    for(const s of sources)sourcesById.set(s.id,s);
    for(const r of routes){
     const d=decadeForYear(r.year),base=serialPreviewByDecade.get(d);
     serialPreviewByDecade.set(d,{...base,routes:[...(base.routes||[]),r]});
    }
   }catch(error){console.warn('Batch08 route dossiers withheld; existing chronology retained',error);}
  }
  // Ninth batch: independent Ormonde child migration dossier
  // Independent route only; no personal records, new event or story release.
  if(preview18cReady&&serialPreviewByDecade.has(1940)){
   try{
    const response=await fetch('data/historical-routes-batch09.json',{cache:'no-store'});
    if(!response.ok)throw new Error('Batch09 route dossiers missing');
    const doc=await response.json();
    const expected=new Map([["B09-1947-ORMONDE-TILBURY-FREMANTLE",[1947,[[51.46,0.345],[-32.05,115.73333]],[[[51.54,1.6],[51.55,2.1]],[[-32.18,113.8],[-32.12,115.35]]],["B09-SLWA-DAILY-NEWS","B09-RMG-PLOWMAN","B09-SCAI-FINDINGS","B09-SCAI-WIT-3074","B09-SCAI-WIT-3019","B09-NAA-K269","B09-NAA-A436","B09-LYNCH-2021","B09-BBM-RECOLLECTION","B09-IICSA","B09-NAA-POLICY","B09-GEO-TILBURY","B09-GEO-FREMANTLE","B09-GEO-GSHHG"],["蒂尔伯里（伦敦港区参考）","弗里曼特尔（港区参考）"],"1947年10月10日蒂尔伯里出航；11月7日弗里曼特尔抵达"]]]);
    const {sources,routes}=doc;
    const sourceIds=new Set((sources||[]).map(s=>s.id));
    const ids=new Set((routes||[]).map(r=>r.id));
    const knownRoutes=new Set([...serialPreviewByDecade.values()].flatMap(d=>(d.routes||[]).map(r=>r.id)));
    const equal=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
    if(doc.schema!=='atlas-public-route-dossiers-batch09-v1'||doc.scope!=='route_dossiers_only'||
       Object.keys(doc).some(k=>!['schema','scope','sources','routes'].includes(k))||
       !Array.isArray(sources)||sources.length!==14||sourceIds.size!==14||
       !equal(sources.map(s=>[s.id,s.url]),[["B09-SLWA-DAILY-NEWS","https://exhibitions.slwa.wa.gov.au/s/migration/item/431"],["B09-RMG-PLOWMAN","https://www.rmg.co.uk/collections/library/rmgl-153376"],["B09-SCAI-FINDINGS","https://www.childabuseinquiry.scot/sites/default/files/2023-04/CM%20-%20Case%20Study%20Findings%20-%20Volume%201.pdf#page=146"],["B09-SCAI-WIT-3074","https://www.childabuseinquiry.scot/sites/default/files/2025-05/Bert%20McGregor%20Witness%20Statement.pdf#page=5"],["B09-SCAI-WIT-3019","https://www.childabuseinquiry.scot/sites/default/files/2025-06/%28Rose%29%20MDK%20Witness%20Statement.pdf#page=4"],["B09-NAA-K269","https://www.naa.gov.au/help-your-research/fact-sheets/passenger-records-held-perth"],["B09-NAA-A436","https://www.naa.gov.au/sites/default/files/2020-06/research-guide-good-british-stock.pdf#page=117"],["B09-LYNCH-2021","https://www.research.ed.ac.uk/files/475252535/LynchG2021UKChildMigrationToAustralia.pdf#page=179"],["B09-BBM-RECOLLECTION","https://www.bbmaustralia.org.au/little-brothers/anthony-edwards"],["B09-IICSA","https://www.iicsa.org.uk/reports-recommendations/publications/investigation/child-migration/executive-summary.html"],["B09-NAA-POLICY","https://www.naa.gov.au/explore-collection/immigration-and-citizenship/child-migration"],["B09-GEO-TILBURY","https://forthports.co.uk/marine/"],["B09-GEO-FREMANTLE","https://www.bodc.ac.uk/resources/inventories/gloss_handbook/stations/53/"],["B09-GEO-GSHHG","https://www.ngdc.noaa.gov/mgg/shorelines/shorelines.html"]])||
       sources.some(s=>sourcesById.has(s.id)||!s.publisher||!s.title||!s.access)||
       !Array.isArray(routes)||routes.length!==expected.size||ids.size!==expected.size||
       routes.some(r=>{
        const e=expected.get(r.id);
        return !e||knownRoutes.has(r.id)||r.year!==e[0]||r.start_year!==e[0]||r.end_year!==e[0]||
         !equal(r.valid_years,[e[0]])||!equal(r.coords,e[1])||!equal(r.segments,e[2])||
         !equal(r.source_ids,e[3])||!equal(r.endpoint_labels,e[4])||r.date_label!==e[5]||
         !r.name||!r.note||!r.source_ids.every(id=>sourceIds.has(id))||
         !equal(r.related_event_ids,[])||r.story_id!==undefined||r.story_entry_event_id!==undefined||r.port_calls!==undefined||
         r.travel_mode!=="sea"||
         r.route_kind!=="documented-endpoints-connection"||
         r.category!=="voyage"||
         r.certainty!=="documented_endpoint_order_schematic_only"||
         r.geometry_precision!=="documented_endpoints_separate_water_only_schematic_vertices_not_ship_positions"||
         r.dash_only!==true||
         r.position_is_historical_survey!==false||
         r.historical_control_boundary_verified!==false||
         r.territorial_claim!==false||
         r.fill_authorized!==false||
         r.area_sqkm!==null||
         r.exclude_from_area_aggregation!==true||
         r.no_intermediate_stops_implied!==true||
         r.geometry_status!=="partial_departure_arrival_directions_intermediate_passage_withheld"||
         r.route_purpose!=="postwar_child_migration"||
         r.evidence_status!=="contemporary_newspaper_manifest_cited_by_official_inquiry_and_departure_catalogue";
       }))throw new Error('Batch09 route-only evidence/geometry gate failed');
    for(const s of sources)sourcesById.set(s.id,s);
    for(const r of routes){
     const d=decadeForYear(r.year),base=serialPreviewByDecade.get(d);
     serialPreviewByDecade.set(d,{...base,routes:[...(base.routes||[]),r]});
    }
   }catch(error){console.warn('Batch09 route dossiers withheld; existing chronology retained',error);}
  }
  // Tenth batch: independent Nonsuch return and Sally forced transport dossiers
  // Two independent route dossiers only; no new events, stories or borders.
  if(preview18cReady&&[1660,1760].every(d=>serialPreviewByDecade.has(d))){
   try{
    const response=await fetch('data/historical-routes-batch10.json',{cache:'no-store'});
    if(!response.ok)throw new Error('Batch10 route dossiers missing');
    const doc=await response.json();
    const expected=new Map([["B10-1669-NONSUCH-RUPERT-LONDON",[1669,[[51.49,-78.76],[51.50853,-0.12574]],[[[52.5,-79.65],[53.2,-79.7]],[[51.65,2.8],[51.62,1.95]]],["B10-CREE-HISTORY","B10-HESTER","B10-HBRS-RICH","B10-ARCHIVARIA","B10-HBCA-CATALOGUE","B10-CANADA-HISTORY","B10-RS-1672","B10-GEO-RUPERT-LONDON","B10-GEO-REGIONS"],["詹姆斯湾鲁珀特河口（区域参考）","伦敦（城市参考）"],"1669年春交易；10月返英（确切到港日留空）","pre_charter_fur_trade_return","archival_edition_indigenous_history_return_crosscheck"]],["B10-1764-SALLY-ANGOLA-SOUTH-CAROLINA",[1764,[[-11,12.5],[32.8,-79.5]],[[[-11,10],[-11,5]],[[30,-75],[32,-78]]],["B10-BRISTOL-53","B10-LLOYDS-1764","B10-SV-SEARCH","B10-BROWN-OTHER-SALLY","B10-GEO-REGIONS"],["安哥拉沿岸（区域参考，非装船港）","南卡罗来纳沿岸（区域参考，非卸船港）"],"1763年离布里斯托尔；1764年8月3日报道已抵南卡罗来纳","transatlantic_enslaved_people_forced_transport","museum_catalogue_and_contemporary_shipping_news_transcription"]]]);
    const {sources,routes}=doc;
    const sourceIds=new Set((sources||[]).map(s=>s.id));
    const ids=new Set((routes||[]).map(r=>r.id));
    const knownRoutes=new Set([...serialPreviewByDecade.values()].flatMap(d=>(d.routes||[]).map(r=>r.id)));
    const equal=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
    if(doc.schema!=='atlas-public-route-dossiers-batch10-v1'||doc.scope!=='route_dossiers_only'||
       Object.keys(doc).some(k=>!['schema','scope','sources','routes'].includes(k))||
       !Array.isArray(sources)||sources.length!==13||sourceIds.size!==13||
       !equal(sources.map(s=>[s.id,s.url]),[["B10-CREE-HISTORY","https://waskaganish.ca/initial-european-contact/"],["B10-HESTER","https://canadiangeographic.ca/podcasts/explore-presents-the-hudsons-bay-company-part-1-waskaganish/"],["B10-HBRS-RICH","https://www.metismuseum.ca/media/document.php/12484.Minutes%20of%20the%20HBC%20Introduction%20Part%201.pdf#page=19"],["B10-ARCHIVARIA","https://archivaria.ca/index.php/archivaria/article/download/12230/13255/13960#page=4"],["B10-HBCA-CATALOGUE","https://www.gov.mb.ca/chc/archives/hbca/ships_histories.html"],["B10-CANADA-HISTORY","https://www.canadashistory.ca/explore/business-industry/charting-a-course"],["B10-RS-1672","https://makingscience.royalsociety.org/items/rbo_4_50/queries-proposed-to-and-answered-by-captain-guilliaum-and-mr-baily-concerning-the-voyage-and-country-of-the-bottom-of-the-east-hudsons-bay-one-of-the-chiefe-places-of-the-beavor-beaver-trade-by-henry-oldenburg"],["B10-BRISTOL-53","https://www.discoveringbristol.org.uk/browse/slavery/muster-roll201"],["B10-LLOYDS-1764","https://catalogs.marinersmuseum.org/media/Media/00001/slaveslloyd00635822369288688217.pdf#page=11"],["B10-SV-SEARCH","https://www.slavevoyages.org/voyage/database/"],["B10-BROWN-OTHER-SALLY","https://cds.library.brown.edu/projects/sally/"],["B10-GEO-RUPERT-LONDON","https://github.com/1959124923wyz-sys/love-British-TV/blob/d57ab6c35bea82d97aff485cc07a69c4c03aeb7d/data/historical-routes-batch03.json"],["B10-GEO-REGIONS","https://www.ngdc.noaa.gov/mgg/shorelines/shorelines.html"]])||
       sources.some(s=>sourcesById.has(s.id)||!s.publisher||!s.title||!s.access)||
       !Array.isArray(routes)||routes.length!==expected.size||ids.size!==expected.size||
       routes.some(r=>{
        const e=expected.get(r.id);
        return !e||knownRoutes.has(r.id)||r.year!==e[0]||r.start_year!==e[0]||r.end_year!==e[0]||
         !equal(r.valid_years,[e[0]])||!equal(r.coords,e[1])||!equal(r.segments,e[2])||
         !equal(r.source_ids,e[3])||!equal(r.endpoint_labels,e[4])||r.date_label!==e[5]||
         !r.name||!r.note||!r.source_ids.every(id=>sourceIds.has(id))||
         !equal(r.related_event_ids,[])||r.story_id!==undefined||r.story_entry_event_id!==undefined||r.port_calls!==undefined||
         r.travel_mode!=="sea"||
         r.route_kind!=="documented-endpoints-connection"||
         r.category!=="voyage"||
         r.certainty!=="documented_endpoint_order_schematic_only"||
         r.geometry_precision!=="documented_endpoints_separate_water_only_schematic_vertices_not_ship_positions"||
         r.dash_only!==true||
         r.position_is_historical_survey!==false||
         r.historical_control_boundary_verified!==false||
         r.territorial_claim!==false||
         r.fill_authorized!==false||
         r.area_sqkm!==null||
         r.exclude_from_area_aggregation!==true||
         r.no_intermediate_stops_implied!==true||
         r.geometry_status!=="partial_departure_arrival_directions_intermediate_passage_withheld"||
         r.route_purpose!==e[6]||
         r.evidence_status!==e[7];
       }))throw new Error('Batch10 route-only evidence/geometry gate failed');
    for(const s of sources)sourcesById.set(s.id,s);
    for(const r of routes){
     const d=decadeForYear(r.year),base=serialPreviewByDecade.get(d);
     serialPreviewByDecade.set(d,{...base,routes:[...(base.routes||[]),r]});
    }
   }catch(error){console.warn('Batch10 route dossiers withheld; existing chronology retained',error);}
  }
  // Eleventh batch: independent Taeping tea trade dossier
  // Single source-linked route dossier; no new events, stories or borders.
  if(preview18cReady&&serialPreviewByDecade.has(1860)){
   try{
    const response=await fetch('data/historical-routes-batch11.json',{cache:'no-store'});
    if(!response.ok)throw new Error('Batch11 route dossiers missing');
    const doc=await response.json();
    const expected=new Map([["B11-1866-TAEPING-FUZHOU-LONDON",[1866,[[26.06139,119.30611],[51.50853,-0.12574]],[[[25.8,120.45],[25.15,120.65]],[[51.65,2.65],[51.62,1.95]]],["B11-RMG-PAH8572","B11-NZH-18661126","B11-PUBLIC-LEDGER-18661012","B11-NANKING-II","B11-CUSTOMS-FOOCHOW","B11-CFC-1866","B11-HBS-HEARD","B11-RMG-PBH4569","B11-GEO-FUZHOU","B11-GEO-LONDON","B11-GEO-GSHHG"],["福州（城市参考）","伦敦码头（伦敦城市参考）"],"1866年5月30日驶离福州；9月6日21:45抵伦敦码头","china_treaty_port_tea_trade","contemporary_shipping_news_reprint_and_museum_catalogue_crosscheck"]]]);
    const {sources,routes}=doc;
    const sourceIds=new Set((sources||[]).map(s=>s.id));
    const ids=new Set((routes||[]).map(r=>r.id));
    const knownRoutes=new Set([...serialPreviewByDecade.values()].flatMap(d=>(d.routes||[]).map(r=>r.id)));
    const equal=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
    if(doc.schema!=='atlas-public-route-dossiers-batch11-v1'||doc.scope!=='route_dossiers_only'||
       Object.keys(doc).some(k=>!['schema','scope','sources','routes'].includes(k))||
       !Array.isArray(sources)||sources.length!==11||sourceIds.size!==11||
       !equal(sources.map(s=>[s.id,s.url]),[["B11-RMG-PAH8572","https://www.rmg.co.uk/collections/objects/rmgc-object-148519"],["B11-NZH-18661126","https://paperspast.natlib.govt.nz/newspapers/NZH18661126.2.5"],["B11-PUBLIC-LEDGER-18661012","https://dai.mun.ca/pdfs/publicledger/PublicLedger18661012.pdf#page=1"],["B11-NANKING-II","https://www-1.gsb.columbia.edu/main_pop/ps/ps_china-nanjing.htm"],["B11-CUSTOMS-FOOCHOW","https://upload.wikimedia.org/wikipedia/commons/f/f6/Reports_on_Trade_at_the_Treaty_Ports_%28IA_reportsontradea02shugoog%29.pdf#page=73"],["B11-CFC-1866","https://fraser.stlouisfed.org/files/docs/publications/cfc/cfc_18660804.pdf#page=15"],["B11-HBS-HEARD","https://www.library.hbs.edu/hc/heard/exploring-trade-links.html"],["B11-RMG-PBH4569","https://www.rmg.co.uk/collections/library/rmgl-150732"],["B11-GEO-FUZHOU","https://www.geonames.org/1810821/fuzhou.html"],["B11-GEO-LONDON","https://github.com/1959124923wyz-sys/love-British-TV/blob/7c07dc4583b96b72da803f206f9458c33790b470/data/historical-routes-batch03.json"],["B11-GEO-GSHHG","https://www.ngdc.noaa.gov/mgg/shorelines/shorelines.html"]])||
       sources.some(s=>sourcesById.has(s.id)||!s.publisher||!s.title||!s.access)||
       !Array.isArray(routes)||routes.length!==expected.size||ids.size!==expected.size||
       routes.some(r=>{
        const e=expected.get(r.id);
        return !e||knownRoutes.has(r.id)||r.year!==e[0]||r.start_year!==e[0]||r.end_year!==e[0]||
         !equal(r.valid_years,[e[0]])||!equal(r.coords,e[1])||!equal(r.segments,e[2])||
         !equal(r.source_ids,e[3])||!equal(r.endpoint_labels,e[4])||r.date_label!==e[5]||
         !r.name||!r.note||!r.source_ids.every(id=>sourceIds.has(id))||
         !equal(r.related_event_ids,[])||r.story_id!==undefined||r.story_entry_event_id!==undefined||r.port_calls!==undefined||
         r.travel_mode!=="sea"||
         r.route_kind!=="documented-endpoints-connection"||
         r.category!=="voyage"||
         r.certainty!=="documented_endpoint_order_schematic_only"||
         r.geometry_precision!=="documented_endpoints_separate_water_only_schematic_vertices_not_ship_positions"||
         r.dash_only!==true||
         r.position_is_historical_survey!==false||
         r.historical_control_boundary_verified!==false||
         r.territorial_claim!==false||
         r.fill_authorized!==false||
         r.area_sqkm!==null||
         r.exclude_from_area_aggregation!==true||
         r.no_intermediate_stops_implied!==true||
         r.geometry_status!=="partial_departure_arrival_directions_intermediate_passage_withheld"||
         r.route_purpose!==e[6]||
         r.evidence_status!==e[7];
       }))throw new Error('Batch11 route-only evidence/geometry gate failed');
    for(const s of sources)sourcesById.set(s.id,s);
    for(const r of routes){
     const d=decadeForYear(r.year),base=serialPreviewByDecade.get(d);
     serialPreviewByDecade.set(d,{...base,routes:[...(base.routes||[]),r]});
    }
   }catch(error){console.warn('Batch11 route dossiers withheld; existing chronology retained',error);}
  }
  // Twelfth batch: independent Hindostan steam mail dossier
  // Single source-linked route dossier; no new events, stories or borders.
  if(preview18cReady&&serialPreviewByDecade.has(1840)){
   try{
    const response=await fetch('data/historical-routes-batch12.json',{cache:'no-store'});
    if(!response.ok)throw new Error('Batch12 route dossiers missing');
    const doc=await response.json();
    const expected=new Map([["B12-1846-HINDOSTAN-CALCUTTA-SUEZ",[1846,[[22.56263,88.36304],[29.97371,32.52627]],[[[20.5,88.3],[16,86.5]],[[5.5,79.4],[5.2,76]],[[12,47.5],[12,45.7]],[[25,35.6],[26.7,34.9]]],["B12-PO-HINDOSTAN","B12-CEYLON-1847","B12-ALLEN-TRANSCRIPTION","B12-ALLEN-VOLUME","B12-RMG-PO43","B12-PO-1849","B12-EGYPT-TRANSIT","B12-SCA-1869","B12-ADEN-1840","B12-GEO-CALCUTTA","B12-GEO-SUEZ","B12-GEO-GSHHG"],["加尔各答（城市参考）","苏伊士（城市参考）"],"1846年1月8/9日离加尔各答；经加勒、亚丁；2月3日抵苏伊士","imperial_steam_mail_packet","contemporary_government_mail_returns_and_periodical_transcription_crosscheck"]]]);
    const {sources,routes}=doc;
    const sourceIds=new Set((sources||[]).map(s=>s.id));
    const ids=new Set((routes||[]).map(r=>r.id));
    const knownRoutes=new Set([...serialPreviewByDecade.values()].flatMap(d=>(d.routes||[]).map(r=>r.id)));
    const equal=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
    if(doc.schema!=='atlas-public-route-dossiers-batch12-v1'||doc.scope!=='route_dossiers_only'||
       Object.keys(doc).some(k=>!['schema','scope','sources','routes'].includes(k))||
       !Array.isArray(sources)||sources.length!==12||sourceIds.size!==12||
       !equal(sources.map(s=>[s.id,s.url]),[["B12-PO-HINDOSTAN","https://poheritage.com/wp-content/uploads/ship-data-pdfs/HINDOSTAN%20%281842%29.pdf#page=2"],["B12-CEYLON-1847","https://noolaham.net/project/1105/110403/110403.pdf#page=184"],["B12-ALLEN-TRANSCRIPTION","https://letterstamper.wordpress.com/"],["B12-ALLEN-VOLUME","https://commons.wikimedia.org/wiki/File:Allen%E2%80%99s_Indian_Mail_and_Register_of_Intelligence_1846_Jan.-Dec._Volume_4_(IA_allensindianmail1846).pdf"],["B12-RMG-PO43","https://www.rmg.co.uk/collections/archive/rmgc-object-518666"],["B12-PO-1849","https://www.gutenberg.org/files/55064/old/55064-h/55064-h.htm"],["B12-EGYPT-TRANSIT","https://www.gutenberg.org/files/74393/74393-h/74393-h.htm"],["B12-SCA-1869","https://www.suezcanal.gov.eg/English/About/SuezCanal/Pages/CanalCharacteristics.aspx"],["B12-ADEN-1840","https://www.qdl.qa/en/archive/81055/vdc_100100844558.0x0000ad"],["B12-GEO-CALCUTTA","https://github.com/1959124923wyz-sys/love-British-TV/blob/584e9900e417b89092dc06e493d2719ca3f00314/data/historical-routes-batch08.json"],["B12-GEO-SUEZ","https://www.geonames.org/359796/suez.html"],["B12-GEO-GSHHG","https://www.ngdc.noaa.gov/mgg/shorelines/shorelines.html"]])||
       sources.some(s=>sourcesById.has(s.id)||!s.publisher||!s.title||!s.access)||
       !Array.isArray(routes)||routes.length!==expected.size||ids.size!==expected.size||
       routes.some(r=>{
        const e=expected.get(r.id);
        return !e||knownRoutes.has(r.id)||r.year!==e[0]||r.start_year!==e[0]||r.end_year!==e[0]||
         !equal(r.valid_years,[e[0]])||!equal(r.coords,e[1])||!equal(r.segments,e[2])||
         !equal(r.source_ids,e[3])||!equal(r.endpoint_labels,e[4])||r.date_label!==e[5]||
         !r.name||!r.note||!r.source_ids.every(id=>sourceIds.has(id))||
         !equal(r.related_event_ids,[])||r.story_id!==undefined||r.story_entry_event_id!==undefined||r.port_calls!==undefined||
         r.travel_mode!=="sea"||
         r.route_kind!=="documented-endpoints-connection"||
         r.category!=="voyage"||
         r.certainty!=="documented_endpoint_order_schematic_only"||
         r.geometry_precision!=="documented_endpoints_separate_water_only_schematic_vertices_not_ship_positions"||
         r.dash_only!==true||
         r.position_is_historical_survey!==false||
         r.historical_control_boundary_verified!==false||
         r.territorial_claim!==false||
         r.fill_authorized!==false||
         r.area_sqkm!==null||
         r.exclude_from_area_aggregation!==true||
         r.no_intermediate_stops_implied!==true||
         r.geometry_status!=="partial_departure_arrival_directions_intermediate_passage_withheld"||
         r.route_purpose!==e[6]||
         r.evidence_status!==e[7];
       }))throw new Error('Batch12 route-only evidence/geometry gate failed');
    for(const s of sources)sourcesById.set(s.id,s);
    for(const r of routes){
     const d=decadeForYear(r.year),base=serialPreviewByDecade.get(d);
     serialPreviewByDecade.set(d,{...base,routes:[...(base.routes||[]),r]});
    }
   }catch(error){console.warn('Batch12 route dossiers withheld; existing chronology retained',error);}
  }
  // Thirteenth batch: independent Sutlej V indentured migration dossier
  // Single source-linked route dossier; no new events, stories or borders.
  if(preview18cReady&&serialPreviewByDecade.has(1910)){
   try{
    const response=await fetch('data/historical-routes-batch13.json',{cache:'no-store'});
    if(!response.ok)throw new Error('Batch13 route dossiers missing');
    const doc=await response.json();
    const expected=new Map([["B13-1916-SUTLEJ-V-CALCUTTA-MADRAS-FIJI",[1916,[[22.56263,88.36304],[-18.13683,178.42531]],[[[20.5,88.3],[17.5,85.5]],[[13,81],[10.5,82]],[[-20,177.6],[-19.35,177.8]]],["B13-NAF-NLA","B13-NLA-REEL","B13-LAL-2016","B13-PERSAUD","B13-LAL-ANU","B13-HANSARD-FIJI","B13-HANSARD-CROWN","B13-NATT-Q","B13-FIJI-TIMES-2016","B13-GEO-CALCUTTA","B13-GEO-SUVA","B13-GEO-GSHHG"],["加尔各答（城市参考）","苏瓦（抵达区域参考）"],"1916年10月2日加尔各答登船；经马德拉斯；11月抵斐济（2日／11日异文）","indian_indentured_labour_migration_to_fiji","official_emigration_pass_index_and_historian_voyage_account_with_date_variants"]]]);
    const {sources,routes}=doc;
    const sourceIds=new Set((sources||[]).map(s=>s.id));
    const ids=new Set((routes||[]).map(r=>r.id));
    const knownRoutes=new Set([...serialPreviewByDecade.values()].flatMap(d=>(d.routes||[]).map(r=>r.id)));
    const equal=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
    if(doc.schema!=='atlas-public-route-dossiers-batch13-v1'||doc.scope!=='route_dossiers_only'||
       Object.keys(doc).some(k=>!['schema','scope','sources','routes'].includes(k))||
       !Array.isArray(sources)||sources.length!==12||sourceIds.size!==12||
       !equal(sources.map(s=>[s.id,s.url]),[["B13-NAF-NLA","https://www.library.gov.au/research/family-history/family-history-research-guide/indian-emigration-passes-fiji-1879-1916"],["B13-NLA-REEL","https://nla.gov.au/nla.obj-2696272541"],["B13-LAL-2016","https://islandsbusiness.com/archives/2016/2016-december/the-journey-of-girmit/"],["B13-PERSAUD","https://onlinelibrary.wiley.com/doi/full/10.1111/aehr.12306"],["B13-LAL-ANU","https://press-files.anu.edu.au/downloads/press/p151821/html/Text/ch01.html?page=3"],["B13-HANSARD-FIJI","https://hansard.parliament.uk/Commons/1920-02-24/debates/cd78734a-90c4-40fb-b5bf-fd5d7b447da0/Fiji(IndenturedLabour)"],["B13-HANSARD-CROWN","https://hansard.parliament.uk/commons/1920-02-24/debates/b7508b31-0dab-421e-b92e-d3c0454efb62/IndenturedLabour(CrownColoniesAndSurinam)"],["B13-NATT-Q","https://natt.gov.tt/sites/default/files/images/General-Registers-of-Indian-Indentured-Labourers.pdf#page=22"],["B13-FIJI-TIMES-2016","https://www.fijitimes.com.fj/descendants-mark-arrival-of-sutlej-v/"],["B13-GEO-CALCUTTA","https://github.com/1959124923wyz-sys/love-British-TV/blob/3aa9b1acf558a2f7102bb3b3b454eaf4b6be46ca/data/historical-routes-batch08.json"],["B13-GEO-SUVA","https://www.geonames.org/2198148/suva.html"],["B13-GEO-GSHHG","https://www.ngdc.noaa.gov/mgg/shorelines/shorelines.html"]])||
       sources.some(s=>sourcesById.has(s.id)||!s.publisher||!s.title||!s.access)||
       !Array.isArray(routes)||routes.length!==expected.size||ids.size!==expected.size||
       routes.some(r=>{
        const e=expected.get(r.id);
        return !e||knownRoutes.has(r.id)||r.year!==e[0]||r.start_year!==e[0]||r.end_year!==e[0]||
         !equal(r.valid_years,[e[0]])||!equal(r.coords,e[1])||!equal(r.segments,e[2])||
         !equal(r.source_ids,e[3])||!equal(r.endpoint_labels,e[4])||r.date_label!==e[5]||
         !r.name||!r.note||!r.source_ids.every(id=>sourceIds.has(id))||
         !equal(r.related_event_ids,[])||r.story_id!==undefined||r.story_entry_event_id!==undefined||r.port_calls!==undefined||
         r.travel_mode!=="sea"||
         r.route_kind!=="documented-endpoints-connection"||
         r.category!=="voyage"||
         r.certainty!=="documented_endpoint_order_schematic_only"||
         r.geometry_precision!=="documented_endpoints_separate_water_only_schematic_vertices_not_ship_positions"||
         r.dash_only!==true||
         r.position_is_historical_survey!==false||
         r.historical_control_boundary_verified!==false||
         r.territorial_claim!==false||
         r.fill_authorized!==false||
         r.area_sqkm!==null||
         r.exclude_from_area_aggregation!==true||
         r.no_intermediate_stops_implied!==true||
         r.geometry_status!=="partial_departure_arrival_directions_intermediate_passage_withheld"||
         r.route_purpose!==e[6]||
         r.evidence_status!==e[7];
       }))throw new Error('Batch13 route-only evidence/geometry gate failed');
    for(const s of sources)sourcesById.set(s.id,s);
    for(const r of routes){
     const d=decadeForYear(r.year),base=serialPreviewByDecade.get(d);
     serialPreviewByDecade.set(d,{...base,routes:[...(base.routes||[]),r]});
    }
   }catch(error){console.warn('Batch13 route dossiers withheld; existing chronology retained',error);}
  }
  // Fourteenth batch: independent Columbus colonial timber dossier
  // Single source-linked route dossier; no new events, stories or borders.
  if(preview18cReady&&serialPreviewByDecade.has(1820)){
   try{
    const response=await fetch('data/historical-routes-batch14.json',{cache:'no-store'});
    if(!response.ok)throw new Error('Batch14 route dossiers missing');
    const doc=await response.json();
    const expected=new Map([["B14-1824-COLUMBUS-QUEBEC-LONDON",[1824,[[46.81389,-71.20806],[51.509714,-0.001602]],[[[48.65,-68.9],[49,-67.8]],[[49.5,-6.8],[49.7,-5.4]],[[50.8,1.2],[51.05,1.55]]],["B14-RMG","B14-EXAMINER","B14-LLOYDS","B14-MECHANICS","B14-RIJK","B14-WILLIAMS","B14-FOREST","B14-TARIFF","B14-GEO-QUEBEC","B14-GEO-BLACKWALL","B14-GEO-GSHHG"],["魁北克（奥尔良岛出发区域的城市参考）","伦敦Blackwall（地区参考）"],"1824年9月5日出航；11月1日抵Downs；12月12日前已在Blackwall","colonial_timber_export_to_britain","museum_voyage_summary_and_contemporary_newspaper_text_confirm_arrival"]]]);
    const {sources,routes}=doc;
    const sourceIds=new Set((sources||[]).map(s=>s.id));
    const ids=new Set((routes||[]).map(r=>r.id));
    const knownRoutes=new Set([...serialPreviewByDecade.values()].flatMap(d=>(d.routes||[]).map(r=>r.id)));
    const equal=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
    if(doc.schema!=='atlas-public-route-dossiers-batch14-v1'||doc.scope!=='route_dossiers_only'||
       Object.keys(doc).some(k=>!['schema','scope','sources','routes'].includes(k))||
       !Array.isArray(sources)||sources.length!==11||sourceIds.size!==11||
       !equal(sources.map(s=>[s.id,s.url]),[["B14-RMG","https://www.rmg.co.uk/collections/objects/rmgc-object-102536"],["B14-EXAMINER","https://upload.wikimedia.org/wikipedia/commons/5/56/The_Examiner_1824-12-12-_Iss_880_%28IA_sim_examiner-a-weekly-paper-on-politics-literature-music_1824-12-12_880%29.pdf#page=7"],["B14-LLOYDS","https://www.maritimearchives.co.uk/lloyds-list.html"],["B14-MECHANICS","https://commons.princeton.edu/josephhenry/wp-content/uploads/sites/71/2019/08/Seebeck_apparatus_p_406.pdf"],["B14-RIJK","https://www.rijksmuseum.nl/en/collection/object/Model-of-a-Timber-Ship--1992de8a49f155c0184dd8b38d236aa4?tab=catalogue"],["B14-WILLIAMS","https://snr.org.uk/bulk-carriers-timber-imports-british-north-american-trade-shipping-boom-1824-5/"],["B14-FOREST","https://www.sciencedirect.com/science/article/pii/S0305748822000378"],["B14-TARIFF","https://www.biographi.ca/en/theme_essays.html?p=36"],["B14-GEO-QUEBEC","https://geonames.nrcan.gc.ca/search-place-names/unique?id=EHTWR&wbdisable=true"],["B14-GEO-BLACKWALL","https://www.geonames.org/2655438/blackwall.html"],["B14-GEO-GSHHG","https://www.ngdc.noaa.gov/mgg/shorelines/shorelines.html"]])||
       sources.some(s=>sourcesById.has(s.id)||!s.publisher||!s.title||!s.access)||
       !Array.isArray(routes)||routes.length!==expected.size||ids.size!==expected.size||
       routes.some(r=>{
        const e=expected.get(r.id);
        return !e||knownRoutes.has(r.id)||r.year!==e[0]||r.start_year!==e[0]||r.end_year!==e[0]||
         !equal(r.valid_years,[e[0]])||!equal(r.coords,e[1])||!equal(r.segments,e[2])||
         !equal(r.source_ids,e[3])||!equal(r.endpoint_labels,e[4])||r.date_label!==e[5]||
         !r.name||!r.note||!r.source_ids.every(id=>sourceIds.has(id))||
         !equal(r.related_event_ids,[])||r.story_id!==undefined||r.story_entry_event_id!==undefined||r.port_calls!==undefined||
         r.travel_mode!=="sea"||
         r.route_kind!=="documented-endpoints-connection"||
         r.category!=="voyage"||
         r.certainty!=="documented_endpoint_order_schematic_only"||
         r.geometry_precision!=="documented_endpoints_separate_water_only_schematic_vertices_not_ship_positions"||
         r.dash_only!==true||
         r.position_is_historical_survey!==false||
         r.historical_control_boundary_verified!==false||
         r.territorial_claim!==false||
         r.fill_authorized!==false||
         r.area_sqkm!==null||
         r.exclude_from_area_aggregation!==true||
         r.no_intermediate_stops_implied!==true||
         r.geometry_status!=="partial_departure_arrival_directions_intermediate_passage_withheld"||
         r.route_purpose!==e[6]||
         r.evidence_status!==e[7];
       }))throw new Error('Batch14 route-only evidence/geometry gate failed');
    for(const s of sources)sourcesById.set(s.id,s);
    for(const r of routes){
     const d=decadeForYear(r.year),base=serialPreviewByDecade.get(d);
     serialPreviewByDecade.set(d,{...base,routes:[...(base.routes||[]),r]});
    }
   }catch(error){console.warn('Batch14 route dossiers withheld; existing chronology retained',error);}
  }
  // Fifteenth batch: independent Clove Asian trade dossier
  // Single source-linked route dossier; no new events, stories or borders.
  if(preview18cReady&&serialPreviewByDecade.has(1610)){
   try{
    const response=await fetch('data/historical-routes-batch15.json',{cache:'no-store'});
    if(!response.ok)throw new Error('Batch15 route dossiers missing');
    const doc=await response.json();
    const expected=new Map([["B15-1613-CLOVE-BANTAM-BACAN-HIRADO",[1613,[[-5.97669,106.17213],[33.37103,129.55529]],[[[-5.45,106.4],[-5.35,107.1]],[[-1.5,126.45],[-0.95,126.7]],[[32.25,129.3],[32.58,129.3]]],["B15-QDL","B15-BL","B15-SATOW","B15-KERR","B15-QDL-PRIV","B15-OXFORD","B15-BODLEIAN","B15-MATSURA","B15-MATSURA-TRADE","B15-GEO-BANTEN","B15-GEO-HIRADO","B15-GEO-GSHHG"],["万丹湾（现代湾区参考）","平户港（现代港区参考）"],"1613年1月15日离万丹；2月24日抵巴占；6月11日港外下锚、12日入平户港（旧历）","early_east_india_company_intra_asian_trade","primary_journal_catalogue_and_critical_transcription_two_stage_arrival"]]]);
    const {sources,routes}=doc;
    const sourceIds=new Set((sources||[]).map(s=>s.id));
    const ids=new Set((routes||[]).map(r=>r.id));
    const knownRoutes=new Set([...serialPreviewByDecade.values()].flatMap(d=>(d.routes||[]).map(r=>r.id)));
    const equal=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
    if(doc.schema!=='atlas-public-route-dossiers-batch15-v1'||doc.scope!=='route_dossiers_only'||
       Object.keys(doc).some(k=>!['schema','scope','sources','routes'].includes(k))||
       !Array.isArray(sources)||sources.length!==12||sourceIds.size!==12||
       !equal(sources.map(s=>[s.id,s.url]),[["B15-QDL","https://www.qdl.qa/en/archive/81055/vdc_100000001273.0x0001ad"],["B15-BL","https://searcharchives.bl.uk/catalog/040-001104340"],["B15-SATOW","https://upload.wikimedia.org/wikipedia/commons/4/47/The_voyage_of_Captain_John_Saris_to_Japan%2C_1613_%28IA_captainjvoyageof00saririch%29.pdf"],["B15-KERR","https://darwin-online.org.uk/content/contentblock?basepage=1&hitpage=1&itemID=A6566.09&viewtype=text"],["B15-QDL-PRIV","https://www.qdl.qa/en/archive/81055/vdc_100091031830.0x00005b"],["B15-OXFORD","https://oxfordandempire.site.ox.ac.uk/article/bodleian-shuinj-early-english-trade-japan-1613-1623"],["B15-BODLEIAN","https://digital.bodleian.ox.ac.uk/objects/4cfa9d0b-e863-44e8-af1b-37d3e878c6f1/surfaces/a696359f-aaeb-49aa-90b6-1ea4474f3797/"],["B15-MATSURA","https://www.matsura.or.jp/en/history/timeline/"],["B15-MATSURA-TRADE","https://www.matsura.or.jp/en/history/hirado-european-trade/"],["B15-GEO-BANTEN","https://www.geonames.org/1650130/teluk-banten.html"],["B15-GEO-HIRADO","https://www.geonames.org/12871121/hirado-ko.html"],["B15-GEO-GSHHG","https://www.ngdc.noaa.gov/mgg/shorelines/shorelines.html"]])||
       sources.some(s=>sourcesById.has(s.id)||!s.publisher||!s.title||!s.access)||
       !Array.isArray(routes)||routes.length!==expected.size||ids.size!==expected.size||
       routes.some(r=>{
        const e=expected.get(r.id);
        return !e||knownRoutes.has(r.id)||r.year!==e[0]||r.start_year!==e[0]||r.end_year!==e[0]||
         !equal(r.valid_years,[e[0]])||!equal(r.coords,e[1])||!equal(r.segments,e[2])||
         !equal(r.source_ids,e[3])||!equal(r.endpoint_labels,e[4])||r.date_label!==e[5]||
         !r.name||!r.note||!r.source_ids.every(id=>sourceIds.has(id))||
         !equal(r.related_event_ids,[])||r.story_id!==undefined||r.story_entry_event_id!==undefined||r.port_calls!==undefined||
         r.travel_mode!=="sea"||
         r.route_kind!=="documented-endpoints-connection"||
         r.category!=="voyage"||
         r.certainty!=="documented_endpoint_order_schematic_only"||
         r.geometry_precision!=="documented_endpoints_separate_water_only_schematic_vertices_not_ship_positions"||
         r.dash_only!==true||
         r.position_is_historical_survey!==false||
         r.historical_control_boundary_verified!==false||
         r.territorial_claim!==false||
         r.fill_authorized!==false||
         r.area_sqkm!==null||
         r.exclude_from_area_aggregation!==true||
         r.no_intermediate_stops_implied!==true||
         r.geometry_status!=="partial_departure_arrival_directions_intermediate_passage_withheld"||
         r.route_purpose!==e[6]||
         r.evidence_status!==e[7];
       }))throw new Error('Batch15 route-only evidence/geometry gate failed');
    for(const s of sources)sourcesById.set(s.id,s);
    for(const r of routes){
     const d=decadeForYear(r.year),base=serialPreviewByDecade.get(d);
     serialPreviewByDecade.set(d,{...base,routes:[...(base.routes||[]),r]});
    }
   }catch(error){console.warn('Batch15 route dossiers withheld; existing chronology retained',error);}
  }
  // Sixteenth batch: independent Windrush migration dossier
  // Single source-linked route dossier; no new events, stories or borders.
  if(preview18cReady&&serialPreviewByDecade.has(1940)){
   try{
    const response=await fetch('data/historical-routes-batch16.json',{cache:'no-store'});
    if(!response.ok)throw new Error('Batch16 route dossiers missing');
    const doc=await response.json();
    const expected=new Map([["B16-1948-EMPIRE-WINDRUSH-TRINIDAD-TILBURY",[1948,[[10.65,-61.516667],[51.4624834579647,0.35855770111084]],[[[11.65,-62.6],[12.2,-64.2]],[[17.5,-76.75],[17.4,-77.6]],[[32.7,-64],[33.4,-62.5]],[[51.65,1.9],[51.62,1.5]]],["B16-TNA","B16-TNA-BOUND","B16-TNA-CARIBBEAN","B16-RMG","B16-READING","B16-BBC","B16-HERTS","B16-THURROCK","B16-PREDECESSORS","B16-W75","B16-HOME","B16-DURHAM","B16-BNA","B16-GEO-POS","B16-GEO-TILBURY","B16-GEO-GSHHG"],["特立尼达西班牙港（现代港区参考）","蒂尔伯里（既有抵达事件地区参考）"],"1948年5月20日离特立尼达；6月21日抵达英国水域，22日蒂尔伯里下船","postwar_caribbean_migration_to_britain","arrival_register_catalogue_museum_shipping_index_and_contemporary_news_with_variants"]]]);
    const {sources,routes}=doc;
    const sourceIds=new Set((sources||[]).map(s=>s.id));
    const ids=new Set((routes||[]).map(r=>r.id));
    const knownRoutes=new Set([...serialPreviewByDecade.values()].flatMap(d=>(d.routes||[]).map(r=>r.id)));
    const equal=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
    if(doc.schema!=='atlas-public-route-dossiers-batch16-v1'||doc.scope!=='route_dossiers_only'||
       Object.keys(doc).some(k=>!['schema','scope','sources','routes'].includes(k))||
       !Array.isArray(sources)||sources.length!==16||sourceIds.size!==16||
       !equal(sources.map(s=>[s.id,s.url]),[["B16-TNA","https://www.nationalarchives.gov.uk/explore-the-collection/explore-by-time-period/postwar/postwar-caribbean-migration/"],["B16-TNA-BOUND","https://www.nationalarchives.gov.uk/education/resources/bound-for-britain/"],["B16-TNA-CARIBBEAN","https://www.nationalarchives.gov.uk/education/resources/the-empire-windrush/empire-windrush-caribbean-migration/"],["B16-RMG","https://www.rmg.co.uk/sites/default/files/Empire%20Windrush%20Collections.pdf"],["B16-READING","https://www.readingmuseum.org.uk/online-exhibitions/windrush-day/windrush-day-enigma-arrival/2-arrival"],["B16-BBC","https://bbc.com.im/historyofthebbc/100-voices/people-nation-empire/windrush/"],["B16-HERTS","https://www.hertsmemories.org.uk/content/herts-history/topics/black-history-month/windrush-and-beyond-an-exhibition-for-black-history-month-2020/arrival-of-the-ss-empire-windrush"],["B16-THURROCK","https://www.thurrock.gov.uk/history-on-river-thames/empire-windrush-and-tilbury-docks"],["B16-PREDECESSORS","https://www.nationalarchives.gov.uk/explore-the-collection/stories/ormonde-almanzora-windrush/"],["B16-W75","https://www.nationalarchives.gov.uk/education/resources/archives-live-windrush-75/"],["B16-HOME","https://www.gov.uk/government/publications/the-historical-roots-of-the-windrush-scandal/the-historical-roots-of-the-windrush-scandal-independent-research-report-accessible"],["B16-DURHAM","https://www.durham.ac.uk/departments/academic/english-studies/news/unravelling-the-windrush-myth-the-confidential-government-communications-that-reveal-authorities-did-not-want-caribbean-migrants-to-come-to-britain/"],["B16-BNA","https://www.legislation.gov.uk/ukpga/Geo6/11-12/56/enacted?view=plain"],["B16-GEO-POS","https://www.geonames.org/search.html?country=TT&q=Port&startRow=0"],["B16-GEO-TILBURY","https://github.com/1959124923wyz-sys/love-British-TV/blob/5a506b4b0a2dd959633aa005954b242a827e58b2/data/stories/serial/chronology-1940-1949.json"],["B16-GEO-GSHHG","https://www.ngdc.noaa.gov/mgg/shorelines/shorelines.html"]])||
       sources.some(s=>sourcesById.has(s.id)||!s.publisher||!s.title||!s.access)||
       !Array.isArray(routes)||routes.length!==expected.size||ids.size!==expected.size||
       routes.some(r=>{
        const e=expected.get(r.id);
        return !e||knownRoutes.has(r.id)||r.year!==e[0]||r.start_year!==e[0]||r.end_year!==e[0]||
         !equal(r.valid_years,[e[0]])||!equal(r.coords,e[1])||!equal(r.segments,e[2])||
         !equal(r.source_ids,e[3])||!equal(r.endpoint_labels,e[4])||r.date_label!==e[5]||
         !r.name||!r.note||!r.source_ids.every(id=>sourceIds.has(id))||
         !equal(r.related_event_ids,[])||r.story_id!==undefined||r.story_entry_event_id!==undefined||r.port_calls!==undefined||
         r.travel_mode!=="sea"||
         r.route_kind!=="documented-endpoints-connection"||
         r.category!=="voyage"||
         r.certainty!=="documented_endpoint_order_schematic_only"||
         r.geometry_precision!=="documented_endpoints_separate_water_only_schematic_vertices_not_ship_positions"||
         r.dash_only!==true||
         r.position_is_historical_survey!==false||
         r.historical_control_boundary_verified!==false||
         r.territorial_claim!==false||
         r.fill_authorized!==false||
         r.area_sqkm!==null||
         r.exclude_from_area_aggregation!==true||
         r.no_intermediate_stops_implied!==true||
         r.geometry_status!=="partial_departure_arrival_directions_intermediate_passage_withheld"||
         r.route_purpose!==e[6]||
         r.evidence_status!==e[7];
       }))throw new Error('Batch16 route-only evidence/geometry gate failed');
    for(const s of sources)sourcesById.set(s.id,s);
    for(const r of routes){
     const d=decadeForYear(r.year),base=serialPreviewByDecade.get(d);
     serialPreviewByDecade.set(d,{...base,routes:[...(base.routes||[]),r]});
    }
   }catch(error){console.warn('Batch16 route dossiers withheld; existing chronology retained',error);}
  }
  // Seventeenth batch: independent Hindostan diplomatic voyage dossier
  // Single source-linked route dossier; no new events, stories or borders.
  if(preview18cReady&&serialPreviewByDecade.has(1790)){
   try{
    const response=await fetch('data/historical-routes-batch17.json',{cache:'no-store'});
    if(!response.ok)throw new Error('Batch17 route dossiers missing');
    const doc=await response.json();
    const expected=new Map([["B17-1793-HINDOSTAN-CHUSAN-TAKU",[1793,[[30.02778,122.23694],[38.97245,117.68273]],[[[30.5,123.2],[31.2,123.3]],[[37.85,122.15],[37.85,121.5]],[[38.55,119.9],[38.75,119.2],[38.9,118.55]]],["B17-BL","B17-STAUNTON","B17-WELLCOME","B17-RMG-CHART","B17-RMG-SHANTUNG","B17-FOLIO","B17-HUTTNER","B17-MACDONALD","B17-PRITCHARD","B17-QIANLONG","B17-GEO-ZHOUSHAN","B17-GEO-DAGU","B17-GEO-GSHHG"],["舟山（现代地区参考）","大沽（现代地区参考，非海船泊位）"],"1793年7月9日出舟山海域；25日夜大沽外海下锚；8月5日使团换乘入河","macartney_embassy_diplomatic_voyage_to_qing_china","participant_published_account_and_manuscript_catalogue_with_transfer_date_variants"]]]);
    const {sources,routes}=doc;
    const sourceIds=new Set((sources||[]).map(s=>s.id));
    const ids=new Set((routes||[]).map(r=>r.id));
    const knownRoutes=new Set([...serialPreviewByDecade.values()].flatMap(d=>(d.routes||[]).map(r=>r.id)));
    const equal=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
    if(doc.schema!=='atlas-public-route-dossiers-batch17-v1'||doc.scope!=='route_dossiers_only'||
       Object.keys(doc).some(k=>!['schema','scope','sources','routes'].includes(k))||
       !Array.isArray(sources)||sources.length!==13||sourceIds.size!==13||
       !equal(sources.map(s=>[s.id,s.url]),[["B17-BL","https://searcharchives.bl.uk/catalog/032-002088573"],["B17-STAUNTON","https://chineseculture.shanxipingding.org/Authentic%20Account%20Of%20Embassy%20From%20King%20Of%20Great%20Britain%20To%20Emperor%20Of%20China%20volume%20I.pdf#page=9"],["B17-WELLCOME","https://wellcomecollection.org/works/fyyd4z5p"],["B17-RMG-CHART","https://www.rmg.co.uk/collections/objects/rmgc-object-540650"],["B17-RMG-SHANTUNG","https://www.rmg.co.uk/collections/objects/rmgc-object-540656"],["B17-FOLIO","https://chineseculture.shanxipingding.org/Folio%20Volume%20to%20Authentic%20Account%20of%20Embassy%20from%20King%20of%20Britain%20to%20Emperor%20of%20China.pdf#page=19"],["B17-HUTTNER","https://www.hakluyt.com/downloadable_files/Journal/Huttner.pdf#page=9"],["B17-MACDONALD","https://www.electricscotland.com/books/macdonald3.htm"],["B17-PRITCHARD","https://pahar.in/pahar/Books%20and%20Articles/Tibet%20and%20China/1970%20Crucial%20Years%20of%20Early%20Anglo-Chinese%20Relations%201750-1800%20by%20Pritchard%20s.pdf#page=235"],["B17-QIANLONG","https://afe.easia.columbia.edu/main_pop/ps/ps_china-qianlong-edicts.htm"],["B17-GEO-ZHOUSHAN","https://www.geonames.org/advanced-search.html?q=zhejiang%2Cchina&startRow=2950"],["B17-GEO-DAGU","https://mapcarta.com/15974454"],["B17-GEO-GSHHG","https://www.ngdc.noaa.gov/mgg/shorelines/shorelines.html"]])||
       sources.some(s=>sourcesById.has(s.id)||!s.publisher||!s.title||!s.access)||
       !Array.isArray(routes)||routes.length!==expected.size||ids.size!==expected.size||
       routes.some(r=>{
        const e=expected.get(r.id);
        return !e||knownRoutes.has(r.id)||r.year!==e[0]||r.start_year!==e[0]||r.end_year!==e[0]||
         !equal(r.valid_years,[e[0]])||!equal(r.coords,e[1])||!equal(r.segments,e[2])||
         !equal(r.source_ids,e[3])||!equal(r.endpoint_labels,e[4])||r.date_label!==e[5]||
         !r.name||!r.note||!r.source_ids.every(id=>sourceIds.has(id))||
         !equal(r.related_event_ids,[])||r.story_id!==undefined||r.story_entry_event_id!==undefined||r.port_calls!==undefined||
         r.travel_mode!=="sea"||
         r.route_kind!=="documented-endpoints-connection"||
         r.category!=="voyage"||
         r.certainty!=="documented_endpoint_order_schematic_only"||
         r.geometry_precision!=="documented_endpoints_separate_water_only_schematic_vertices_not_ship_positions"||
         r.dash_only!==true||
         r.position_is_historical_survey!==false||
         r.historical_control_boundary_verified!==false||
         r.territorial_claim!==false||
         r.fill_authorized!==false||
         r.area_sqkm!==null||
         r.exclude_from_area_aggregation!==true||
         r.no_intermediate_stops_implied!==true||
         r.geometry_status!=="partial_departure_arrival_directions_intermediate_passage_withheld"||
         r.route_purpose!==e[6]||
         r.evidence_status!==e[7];
       }))throw new Error('Batch17 route-only evidence/geometry gate failed');
    for(const s of sources)sourcesById.set(s.id,s);
    for(const r of routes){
     const d=decadeForYear(r.year),base=serialPreviewByDecade.get(d);
     serialPreviewByDecade.set(d,{...base,routes:[...(base.routes||[]),r]});
    }
   }catch(error){console.warn('Batch17 route dossiers withheld; existing chronology retained',error);}
  }
  // Nineteenth batch: independent Great Eastern telegraph voyage dossier
  // Single source-linked route dossier; no new events, stories or borders.
  if(preview18cReady&&serialPreviewByDecade.has(1860)){
   try{
    const response=await fetch('data/historical-routes-batch19.json',{cache:'no-store'});
    if(!response.ok)throw new Error('Batch19 route dossiers missing');
    const doc=await response.json();
    const expected=new Map([["B19-1866-GREAT-EASTERN-VALENTIA-HEARTS-CONTENT",[1866,[[51.8908,-10.3937],[47.872528,-53.368639]],[[[51.83,-11.1],[52,-14],[52,-26.6],[51.6,-32.8],[50.25,-42.25]],[[48.7,-51.5],[48.5,-52.4]]],["B19-DEANE","B19-MORGAN","B19-DAILYNEWS","B19-MORNING","B19-NYT","B19-PHOENIX","B19-SHIPS","B19-DUDLEY","B19-PARKS","B19-IRELAND","B19-TRADE","B19-OEP","B19-TARIFF","B19-GEO-VALENTIA","B19-GEO-HEART","B19-GEO-CATALINA","B19-GEO-GSHHG","B19-FIELD"],["瓦伦蒂亚 Foilhommerum Bay（电缆登陆地现代参考，非主船船位）","Heart’s Content（电缆登陆地现代参考，非主船船位）"],"1866年7月13日接缆西行；27日抵达并接岸端；28日起已有远距离电文传播","1866_transatlantic_telegraph_cable_laying","shipboard_diary_transcription_index_daily_record_catalogue_contemporary_arrival_and_message_evidence"]]]);
    const {sources,routes}=doc;
    const sourceIds=new Set((sources||[]).map(s=>s.id));
    const ids=new Set((routes||[]).map(r=>r.id));
    const knownRoutes=new Set([...serialPreviewByDecade.values()].flatMap(d=>(d.routes||[]).map(r=>r.id)));
    const equal=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
    if(doc.schema!=='atlas-public-route-dossiers-batch19-v1'||doc.scope!=='route_dossiers_only'||
       Object.keys(doc).some(k=>!['schema','scope','sources','routes'].includes(k))||
       !Array.isArray(sources)||sources.length!==18||sourceIds.size!==18||
       !equal(sources.map(s=>[s.id,s.url]),[["B19-DEANE","https://atlantic-cable.co.uk/Article/1866Deane/index.htm"],["B19-MORGAN","https://www.themorgan.org/literary-historical/293284"],["B19-DAILYNEWS","https://atlantic-cable.co.uk/Article/1866-DailyNews/index.htm"],["B19-MORNING","https://dai.mun.ca/PDFs/mchronicle/MorningChronicle18660728.pdf#page=2"],["B19-NYT","https://www.worldradiohistory.com/BOOKSHELF-ARH/History/Pictorial-History-of-Radio-1967.pdf#page=21"],["B19-PHOENIX","https://historicnewspapers.sc.edu/lccn/sn84027008/1866-07-31/ed-1/seq-3/"],["B19-SHIPS","https://atlantic-cable.co.uk/Cableships/GreatEastern/index.htm"],["B19-DUDLEY","https://atlantic-cable.co.uk/Books/Russell/index.html"],["B19-PARKS","https://parks.canada.ca/culture/spm-whs/indicative-tentative/heartscontent"],["B19-IRELAND","https://www.worldheritageireland.ie/tentative-list/transatlantic-cable-ensemble/"],["B19-TRADE","https://blogs.lse.ac.uk/businessreview/2018/03/20/the-trade-impact-of-the-transatlantc-telegraph/"],["B19-OEP","https://academic.oup.com/oep/article/78/3/642/8753733"],["B19-TARIFF","https://www.gutenberg.org/files/62214/62214-h/62214-h.htm"],["B19-GEO-VALENTIA","https://www.logainm.ie/en/101194/"],["B19-GEO-HEART","https://en.wikipedia.org/wiki/Heart%27s_Content_Cable_Station"],["B19-GEO-CATALINA","https://geonames.nrcan.gc.ca/search-place-names/unique?id=AADRP"],["B19-GEO-GSHHG","https://www.ngdc.noaa.gov/mgg/shorelines/shorelines.html"],["B19-FIELD","https://www.gutenberg.org/files/43753/43753-h/43753-h.htm"]])||
       sources.some(s=>sourcesById.has(s.id)||!s.publisher||!s.title||!s.access)||
       !Array.isArray(routes)||routes.length!==expected.size||ids.size!==expected.size||
       routes.some(r=>{
        const e=expected.get(r.id);
        return !e||knownRoutes.has(r.id)||r.year!==e[0]||r.start_year!==e[0]||r.end_year!==e[0]||
         !equal(r.valid_years,[e[0]])||!equal(r.coords,e[1])||!equal(r.segments,e[2])||
         !equal(r.source_ids,e[3])||!equal(r.endpoint_labels,e[4])||r.date_label!==e[5]||
         !r.name||!r.note||!r.source_ids.every(id=>sourceIds.has(id))||
         !equal(r.gap_notes,[{"after_segment":0,"from":[50.25,-42.25],"to":[48.7,-51.5],"source_ids":["B19-DEANE","B19-MORGAN","B19-MORNING","B19-FIELD"],"reason":"7月23日后至纽芬兰外海的逐日航经位置不详"}])||!r.note.includes("7月23日后至纽芬兰外海的逐日航经位置不详")||!equal(r.related_event_ids,[])||r.story_id!==undefined||r.story_entry_event_id!==undefined||r.port_calls!==undefined||
         r.travel_mode!=="sea"||
         r.route_kind!=="documented-endpoints-connection"||
         r.category!=="voyage"||
         r.certainty!=="documented_endpoint_order_schematic_only"||
         r.geometry_precision!=="documented_endpoints_separate_water_only_schematic_vertices_not_ship_positions"||
         r.dash_only!==true||
         r.position_is_historical_survey!==false||
         r.historical_control_boundary_verified!==false||
         r.territorial_claim!==false||
         r.fill_authorized!==false||
         r.area_sqkm!==null||
         r.exclude_from_area_aggregation!==true||
         r.no_intermediate_stops_implied!==true||
         r.geometry_status!=="partial_departure_arrival_directions_intermediate_passage_withheld"||
         r.route_purpose!==e[6]||
         r.evidence_status!==e[7];
       }))throw new Error('Batch19 route-only evidence/geometry gate failed');
    for(const s of sources)sourcesById.set(s.id,s);
    for(const r of routes){
     const d=decadeForYear(r.year),base=serialPreviewByDecade.get(d);
     serialPreviewByDecade.set(d,{...base,routes:[...(base.routes||[]),r]});
    }
   }catch(error){console.warn('Batch19 route dossiers withheld; existing chronology retained',error);}
  }
  // Eighteenth batch: independent Dwarka political exile dossier
  // Single source-linked route dossier; no new events, stories or borders.
  if(preview18cReady&&serialPreviewByDecade.has(1900)){
   try{
    const response=await fetch('data/historical-routes-batch18.json',{cache:'no-store'});
    if(!response.ok)throw new Error('Batch18 route dossiers missing');
    const doc=await response.json();
    const expected=new Map([["B18-1900-DWARKA-SIERRA-LEONE-MAHE",[1900,[[8.48714,-13.2356],[-4.67643,55.47426]],[[[8.5,-13.8],[8.1,-14.6]],[[-5.2,54.6],[-4.9,55.05]]],["B18-SPHERE","B18-TROPICAL","B18-CHAMBERLAIN","B18-BOAHEN","B18-CAMBRIDGE","B18-HANSARD","B18-SEYCHELLES","B18-GEO-FREETOWN","B18-GEO-GSHHG"],["弗里敦（现代地区参考，非历史码头）","马埃岛（既有抵达事件地区参考，非泊位）"],"1900年8月20日离塞拉利昂；9月11日上午抵马埃","coerced_asante_political_exile_to_seychelles","contemporary_departure_and_arrival_press_facsimile_checked_by_dot_with_telegram_quotation"]]]);
    const {sources,routes}=doc;
    const sourceIds=new Set((sources||[]).map(s=>s.id));
    const ids=new Set((routes||[]).map(r=>r.id));
    const knownRoutes=new Set([...serialPreviewByDecade.values()].flatMap(d=>(d.routes||[]).map(r=>r.id)));
    const equal=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
    if(doc.schema!=='atlas-public-route-dossiers-batch18-v1'||doc.scope!=='route_dossiers_only'||
       Object.keys(doc).some(k=>!['schema','scope','sources','routes'].includes(k))||
       !Array.isArray(sources)||sources.length!==9||sourceIds.size!==9||
       !equal(sources.map(s=>[s.id,s.url]),[["B18-SPHERE","https://www.battle-of-qurman.com.cn/literature/Peking1900.pdf#page=165"],["B18-TROPICAL","https://archive.org/download/tropicalagricult2019ceyl/page/329/mode/1up"],["B18-CHAMBERLAIN","https://honoraryconsularcorpsghana.com/the-king-of-ashanti-24-years-of-exile-in-seychelles/"],["B18-BOAHEN","https://pdfproc.lib.msu.edu/?file=%2FDMC%2FAfrican+Journals%2Fpdfs%2FInstitue+of+African+Studies+Research+Review%2F1972v8n3%2Fasrv008003002.pdf#page=6"],["B18-CAMBRIDGE","https://www.cambridge.org/core/books/imperial-incarceration/consolidating-colonial-rule-detentions-in-the-gold-coast-and-sierra-leone-18961901/E812C29E7083C2BD57894929115865B0"],["B18-HANSARD","https://hansard.parliament.uk/Commons/1924-02-14/debates/e021ffa5-2499-406a-851c-376aab678fe0/KingPrempehOfAshanti%28Deportation%29"],["B18-SEYCHELLES","https://www.statehouse.gov.sc/speeches/6292/goodwill-message-delivered-by-president-wavel-ramkalawan-on-the-occasion-commemorating-the-100-years-anniversary-of-the-return-of-king-prempeh-is-from-exile-in-seychelles"],["B18-GEO-FREETOWN","https://www.geonames.org/2409306"],["B18-GEO-GSHHG","https://www.ngdc.noaa.gov/mgg/shorelines/shorelines.html"]])||
       sources.some(s=>sourcesById.has(s.id)||!s.publisher||!s.title||!s.access)||
       !Array.isArray(routes)||routes.length!==expected.size||ids.size!==expected.size||
       routes.some(r=>{
        const e=expected.get(r.id);
        return !e||knownRoutes.has(r.id)||r.year!==e[0]||r.start_year!==e[0]||r.end_year!==e[0]||
         !equal(r.valid_years,[e[0]])||!equal(r.coords,e[1])||!equal(r.segments,e[2])||
         !equal(r.source_ids,e[3])||!equal(r.endpoint_labels,e[4])||r.date_label!==e[5]||
         !r.name||!r.note||!r.source_ids.every(id=>sourceIds.has(id))||
         !equal(r.related_event_ids,[])||r.story_id!==undefined||r.story_entry_event_id!==undefined||r.port_calls!==undefined||
         r.travel_mode!=="sea"||
         r.route_kind!=="documented-endpoints-connection"||
         r.category!=="voyage"||
         r.certainty!=="documented_endpoint_order_schematic_only"||
         r.geometry_precision!=="documented_endpoints_separate_water_only_schematic_vertices_not_ship_positions"||
         r.dash_only!==true||
         r.position_is_historical_survey!==false||
         r.historical_control_boundary_verified!==false||
         r.territorial_claim!==false||
         r.fill_authorized!==false||
         r.area_sqkm!==null||
         r.exclude_from_area_aggregation!==true||
         r.no_intermediate_stops_implied!==true||
         r.geometry_status!=="partial_departure_arrival_directions_intermediate_passage_withheld"||
         r.route_purpose!==e[6]||
         r.evidence_status!==e[7];
       }))throw new Error('Batch18 route-only evidence/geometry gate failed');
    for(const s of sources)sourcesById.set(s.id,s);
    for(const r of routes){
     const d=decadeForYear(r.year),base=serialPreviewByDecade.get(d);
     serialPreviewByDecade.set(d,{...base,routes:[...(base.routes||[]),r]});
    }
   }catch(error){console.warn('Batch18 route dossiers withheld; existing chronology retained',error);}
  }
  // Independent historic urban-core date sources; unlike 18C events these
  // are PERIODIC control states, never loaded as area polygons.
  if(preview18cReady){
   try{
    const response=await fetch('data/eighteenth-century-acadia-control-cores-1710-1769.geojson',{cache:'no-store'});
    if(!response.ok)throw new Error('18C historical control point file absent');
    const geo=await response.json();
    if(geo.type!=='FeatureCollection'||geo.metadata?.schema!=='atlas-18c-acadia-evidence-led-control-cores-v1'||
      geo.features?.length!==4||geo.features.some(f=>{
       const p=f.properties||{},c=f.geometry?.coordinates;
       return f.geometry?.type!=='Point'||!Array.isArray(c)||c.length!==2||
        !Number.isFinite(c[0])||!Number.isFinite(c[1])||
        p.historical_boundary_confirmed!==false||p.fill_authorized!==false||
        p.territorial_claim!==false||p.area_sqkm!==null||
        p.exclude_from_area_aggregation!==true||
        p.position_is_historical_survey!==false||
        !Number.isInteger(p.start_year)||!Number.isInteger(p.observed_through_year)||
        !p.source_urls?.length||!p.source_urls.every(u=>/^https:\/\//.test(u));
      }))throw new Error('18C source-backed core Point geo semantics rejected');
    eighteenthAcadiaControlCores=geo;
   }catch(error){console.warn('18C historic urban control points held back',error)}
  }
  // Unpublished continuity/map points are separate from event episodes and area layers.
  if(preview18cReady){
   try{
    const [continuityResponse,bengalResponse]=await Promise.all([
     fetch('research/continuity/1700-1709/REFERENCE_CONTROL_CORES_1700_1709.geojson',{cache:'no-store'}),
     fetch('data/eighteenth-century-bengal-control-cores-1710-1779.geojson',{cache:'no-store'})
    ]);
    if(!continuityResponse.ok||!bengalResponse.ok)throw new Error('18C evidence point file missing');
    const docs=[await continuityResponse.json(),await bengalResponse.json()];
    for(const [idx,g] of docs.entries()){
     if(g.type!=='FeatureCollection'||g.metadata?.schema!==
         (idx===0?'atlas-1700-continuity-site-references-v1':'atlas-18c-bengal-evidence-led-control-cores-v1')||
       g.features?.length!==(idx===0?7:2)||g.features.some(f=>{
        const p=f.properties||{},c=f.geometry?.coordinates;
        return f.geometry?.type!=='Point'||!Array.isArray(c)||c.length!==2||
         !Number.isFinite(c[0])||!Number.isFinite(c[1])||
         p.historical_boundary_confirmed!==false||p.fill_authorized!==false||
         p.territorial_claim!==false||p.area_sqkm!==null||
         p.exclude_from_area_aggregation!==true||!p.source_urls?.length||
         !p.source_urls.every(u=>/^https:\/\//.test(u));
       }))throw new Error('18C evidence-only site geo field gate failed');
    }
    continuity1700References=docs[0];eighteenthBengalControlCores=docs[1];
   }catch(error){console.warn('18C evidence location layer withheld',error)}
  }
  // Maroon self-government sites: these modern town points must NEVER be colored
  // as British garrisons; no old treaty-defined boundary can be inferred from them.
  if(jamaica18cReady){
   try{
    const response=await fetch('data/eighteenth-century-jamaica-maroon-autonomy-cores-1739-1799.geojson',{cache:'no-store'});
    if(!response.ok)throw new Error('Jamaica autonomous town sources absent');
    const doc=await response.json();
    if(doc.type!=='FeatureCollection'||doc.metadata?.schema!=='atlas-18c-maroon-autonomy-reference-cores-v1'||
      doc.features?.length!==2||doc.features.some(f=>{
       const p=f.properties||{},c=f.geometry?.coordinates;
       return f.geometry?.type!=='Point'||!Array.isArray(c)||c.length!==2||
        !Number.isFinite(c[0])||!Number.isFinite(c[1])||
        p.historical_boundary_confirmed!==false||p.fill_authorized!==false||
        p.territorial_claim!==false||p.area_sqkm!==null||
        p.exclude_from_area_aggregation!==true||
        !p.control_class?.startsWith('maroon_')||!p.source_urls?.length||
        !p.source_urls.every(u=>/^https:\/\//.test(u))||
        !Array.isArray(p.periods)||!p.periods.length;
      }))throw new Error('Autonomous community Point GIS meaning rejected');
    eighteenthJamaicaMaroonAutonomyCores=doc;
   }catch(error){console.warn('Jamaica autonomous site references withheld',error)}
  }
  if(!Array.isArray(atlasEarly.events)||!Array.isArray(atlasLater.events)||!Array.isArray(atlasLater.places)||!Array.isArray(atlasThird.events)||!Array.isArray(atlasThird.places)||!Array.isArray(atlasFourth.events)||!Array.isArray(atlasFourth.places)||!Array.isArray(atlasFifth.events)||!Array.isArray(atlasFifth.places)||!Array.isArray(atlasSixth.events)||!Array.isArray(atlasSixth.places)||!Array.isArray(atlasSeventh.events)||!Array.isArray(atlasSeventh.places)||!Array.isArray(atlasEighth.events)||!Array.isArray(atlasEighth.places)||!Array.isArray(atlasNinth.events)||!Array.isArray(atlasNinth.places)||!Array.isArray(atlasTenth.events)||!Array.isArray(atlasTenth.places)||!Array.isArray(atlasEleventh.events)||!Array.isArray(atlasEleventh.places)||!Array.isArray(atlasFirstMerged.events)||!Array.isArray(atlasFirstMerged.places))throw new Error('历史数据结构错误');
  if(!atlas)setYear(initialYear);
  else if(reviewCrossCenturyTopics&&year>=1800&&serialPreviewByDecade.get(decadeForYear(year))!==atlas)setYear(year);
  renderTimelineNavigation();
  const spatialCitationResponse=await fetch('data/spatial-citation-registry.json',{cache:'no-store'});
  if(!spatialCitationResponse.ok)throw new Error('历史地理独立文献索引未能读取');
  const spatialCitations=await spatialCitationResponse.json();
  if(!Array.isArray(spatialCitations.sources))throw new Error('历史地理独立文献索引格式错误');
  for(const source of spatialCitations.sources){
   if(typeof source.id!=='string'||!/^https:\/\//.test(source.url)||!source.title||!source.publisher)
    throw new Error('历史地理独立文献索引来源不完整');
   if(!sourcesById.has(source.id))sourcesById.set(source.id,source);
  }
  try{
   const iconResponse=await fetch('data/icon-categories.json',{cache:'no-store'});
   if(iconResponse.ok)iconCatalog=await iconResponse.json();
  }catch(_e){ /* Existing fallback codes remain available. */ }
  try{
   const [notesResponse,geoResponse,thirdGeoResponse,controlResponse,politicalResponse,footprintResponse,wartimeResponse,occupiedResponse,contestedResponse,warReachResponse]=await Promise.all([
    fetch('data/historical-detail-notes.json',{cache:'no-store'}),
    fetch('data/geography-hypotheses-1500-1529.geojson',{cache:'no-store'}),
    fetch('data/geography-1510-1519-hypotheses.geojson',{cache:'no-store'}),
    fetch('data/french-urban-control-1497-1549.geojson',{cache:'no-store'}),
    fetch('data/political-relations-1500-1549.geojson',{cache:'no-store'}),
    fetch('data/territorial-footprints-1497-1549.geojson',{cache:'no-store'}),
     fetch('data/military-control-points-1540-1549.geojson',{cache:'no-store'}),
     fetch('data/war-occupied-zones-1540-1549.geojson',{cache:'no-store'}),
     fetch('data/war-contested-zones-1540-1549.geojson',{cache:'no-store'}),
     fetch('data/war-front-corridors-1540-1549.geojson',{cache:'no-store'})
   ]);
   if(notesResponse.ok)researchNotes=(await notesResponse.json()).records||{};
   const ninthNotesResponse=await fetch('data/chapter9-detail-notes.json',{cache:'no-store'});
   if(ninthNotesResponse.ok)Object.assign(researchNotes,(await ninthNotesResponse.json()).records||{});
   const tenthNotesResponse=await fetch('data/chapter10-detail-notes.json',{cache:'no-store'});
   if(!tenthNotesResponse.ok)throw new Error('第十章历史文献加载失败');
   Object.assign(researchNotes,(await tenthNotesResponse.json()).records||{});
   const eleventhNotesResponse=await fetch('data/chapter11-detail-notes.json',{cache:'no-store'});
   if(!eleventhNotesResponse.ok)throw new Error('第十一章史料文件缺失');
   Object.assign(researchNotes,(await eleventhNotesResponse.json()).records||{});
   if(geoResponse.ok)geographicHypotheses=await geoResponse.json();
   if(thirdGeoResponse.ok)geographicHypothesesThird=await thirdGeoResponse.json();
   if(controlResponse.ok)frenchCityAreas=await controlResponse.json();
   if(politicalResponse.ok)politicalRelationAreas=await politicalResponse.json();
   if(footprintResponse.ok)territorialFootprints=await footprintResponse.json();
    if(wartimeResponse.ok)militaryControlPoints=await wartimeResponse.json();
    if(occupiedResponse.ok)occupiedZoneAreas=await occupiedResponse.json();
    if(contestedResponse.ok)contestedZoneAreas=await contestedResponse.json();
    if(warReachResponse.ok)warReachAreas=await warReachResponse.json();
  }catch(_e){ /* Text and all vetted history records remain usable. */ }
  // Official HES modern monument geometry is optional visual context, never occupation.
  const hesReferenceResponse=await fetch('data/issue46-hes-archaeology-reference-1547-1549.geojson',{cache:'no-store'});
  if(!hesReferenceResponse.ok)throw new Error('第六章HES考古参考范围未加载');
  archaeologicalReferenceAreas=await hesReferenceResponse.json();
  if(archaeologicalReferenceAreas?.features?.length!==3||
     archaeologicalReferenceAreas.features.some(f=>f.properties?.fill_authorized!==false||f.properties?.historical_boundary_confirmed!==false))
   throw new Error('拒绝把现代古迹保护区当作英国1547实测占地');
  map.attributionControl.addAttribution('Contains HES and OS data © HES and Crown Copyright/database right 2026 · OGL v3.0');
  // Reconstruct the dated GeoJSON views from one immutable 1497–1549
  // geographic reference. No new border is inferred and no cloned coordinate
  // arrays are stored for following decades.
  if(!territorialFootprints?.features?.length||typeof AtlasTerritoryGeometry==='undefined')
   throw new Error('共享领土地理基准未正确加载');
  // Take a fixed seven-feature canonical snapshot before appending dated states.
  const canonicalTerritory={type:'FeatureCollection',features:territorialFootprints.features.slice()};
  const hydrateTerritoryPeriod=period=>AtlasTerritoryGeometry.hydrateFootprints(canonicalTerritory,period);
  // New chapter keeps original 1497–1549 layer references intact. Older layers
  // have closed year intervals; append dated seventh-chapter continuations.
  const [geo7,relation7,urban7,sites7]=await Promise.all([
   fetch('data/territorial-footprints-1550-1559.geojson',{cache:'no-store'}),
   fetch('data/political-relations-1550-1559.geojson',{cache:'no-store'}),
   fetch('data/french-urban-control-1550-1559.geojson',{cache:'no-store'}),
   fetch('data/seventh-control-sites-1550-1559.geojson',{cache:'no-store'})
  ]);
  if(!geo7.ok||!relation7.ok||!urban7.ok||!sites7.ok)
   throw new Error('第七章政治控制地理图层未能加载');
  const [newFootprints,newRelations,newUrban,newMilitary]=await Promise.all([
   geo7.json(),relation7.json(),urban7.json(),sites7.json()
  ]);
  if(!territorialFootprints||!politicalRelationAreas||!frenchCityAreas)
   throw new Error('无法延续上一章政治控制资料');
  territorialFootprints.features.push(...hydrateTerritoryPeriod(newFootprints).features);
  politicalRelationAreas.features.push(...newRelations.features);
  frenchCityAreas.features.push(...newUrban.features);
  seventhControlSites=newMilitary;
  const [geo8,political8,city8,military8,coast8]=await Promise.all([
   fetch('data/territorial-footprints-1560-1569.geojson',{cache:'no-store'}),
   fetch('data/political-relations-1560-1569.geojson',{cache:'no-store'}),
   fetch('data/french-urban-control-1560-1569.geojson',{cache:'no-store'}),
   fetch('data/eighth-control-sites-1560-1569.geojson',{cache:'no-store'}),
   fetch('data/eighth-enslavement-coastal-activity-1560-1569.geojson',{cache:'no-store'})
  ]);
  if([geo8,political8,city8,military8,coast8].some(r=>!r.ok))throw new Error('第八章地图图层文件缺失');
  const [newGeo8,newRelations8,newUrban8,newMilitary8,newCoast8]=await Promise.all([
   geo8.json(),political8.json(),city8.json(),military8.json(),coast8.json()
  ]);
  if(newMilitary8.features?.length!==2||newCoast8.features?.length!==3||
   newCoast8.features.some(f=>f.properties?.fill_authorized!==false||f.properties?.map_layer!=='events'))
   throw new Error('奴隶掠卖活动不能误转为英国领土');
  territorialFootprints.features.push(...hydrateTerritoryPeriod(newGeo8).features);
  politicalRelationAreas.features.push(...newRelations8.features);
  frenchCityAreas.features.push(...newUrban8.features);
  eighthControlSites=newMilitary8;eighthSlaveCoastalAreas=newCoast8;
  const [geo9,relation9,urban9,site9]=await Promise.all([
   fetch('data/territorial-footprints-1570-1579.geojson',{cache:'no-store'}),
   fetch('data/political-relations-1570-1579.geojson',{cache:'no-store'}),
   fetch('data/french-urban-control-1570-1579.geojson',{cache:'no-store'}),
   fetch('data/ninth-control-sites-1570-1579.geojson',{cache:'no-store'})
  ]);
  if([geo9,relation9,urban9,site9].some(r=>!r.ok))throw new Error('第九章历史政治地理图层缺失');
  const [g9,p9,u9,s9]=await Promise.all([geo9.json(),relation9.json(),urban9.json(),site9.json()]);
  if(s9.features?.length!==3||s9.features.some(f=>f.geometry?.type!=='Point'||f.properties?.fill_authorized!==false||f.properties?.area_sqkm!==null))
   throw new Error('第九章军控研究图层未通过据点及面积校验');
  territorialFootprints.features.push(...hydrateTerritoryPeriod(g9).features);
  politicalRelationAreas.features.push(...p9.features);
  frenchCityAreas.features.push(...u9.features);
  ninthControlSites=s9;
  const [geo10,relation10,urban10,site10]=await Promise.all([
   fetch('data/territorial-footprints-1580-1589.geojson',{cache:'no-store'}),
   fetch('data/political-relations-1580-1589.geojson',{cache:'no-store'}),
   fetch('data/french-urban-control-1580-1589.geojson',{cache:'no-store'}),
   fetch('data/tenth-control-sites-1580-1589.geojson',{cache:'no-store'})
  ]);
  if([geo10,relation10,urban10,site10].some(r=>!r.ok))throw new Error('第十章地理图层加载失败');
  const [g10,p10,u10,s10]=await Promise.all([geo10.json(),relation10.json(),urban10.json(),site10.json()]);
  if(s10.features?.length!==3||s10.features.some(f=>f.geometry?.type!=='Point'||f.properties?.fill_authorized!==false||f.properties?.area_sqkm!==null))
   throw new Error('第十章军事据点数据不能充当实测占领面积');
  territorialFootprints.features.push(...hydrateTerritoryPeriod(g10).features);
  politicalRelationAreas.features.push(...p10.features);
  frenchCityAreas.features.push(...u10.features);
  tenthControlSites=s10;
  const impactResponse=await fetch('data/tenth-invasion-impact-areas-1580-1583.geojson',{cache:'no-store'});
  if(!impactResponse.ok)throw new Error('1580—1583芒斯特入侵影响区地图文件未加载');
  tenthInvasionImpactAreas=await impactResponse.json();
  const impactFeatures=tenthInvasionImpactAreas?.features;
  if(impactFeatures?.length!==2||impactFeatures.some(f=>
    f.geometry?.type!=='Polygon'||f.properties?.fill_authorized!==false||
    f.properties?.historical_boundary_confirmed!==false||f.properties?.territorial_claim!==false||
    f.properties?.area_sqkm!==null||
    !f.properties?.source_ids?.every(id=>sourcesById.has(id))))
   throw new Error('芒斯特影响区资料、几何或史料引用校验失败');
  const extractionResponse=await fetch('data/tenth-land-dispossession-and-raids-1584-1589.geojson',{cache:'no-store'});
  if(!extractionResponse.ok)throw new Error('1584—1589土地没收与德雷克劫掠影响区文件未加载');
  tenthLandRaidAreas=await extractionResponse.json();
  if(tenthLandRaidAreas?.features?.length!==5||tenthLandRaidAreas.features.some(f=>
    f.geometry?.type!=='Polygon'||f.properties?.fill_authorized!==false||
    f.properties?.historical_boundary_confirmed!==false||
    f.properties?.territorial_claim!==false||f.properties?.area_sqkm!==null||
    !f.properties?.source_ids?.every(id=>sourcesById.has(id))))
   throw new Error('殖民土地政策及港市劫掠地理面未通过史料与面积校验');


  const [geo11,relation11,urban11,core11,area11]=await Promise.all([
   fetch('data/territorial-footprints-1590-1599.geojson',{cache:'no-store'}),
   fetch('data/political-relations-1590-1599.geojson',{cache:'no-store'}),
   fetch('data/french-urban-control-1590-1599.geojson',{cache:'no-store'}),
   fetch('data/eleventh-control-cores-1590-1599.geojson',{cache:'no-store'}),
   fetch('data/eleventh-influence-areas-1590-1599.geojson',{cache:'no-store'})
  ]);
  if([geo11,relation11,urban11,core11,area11].some(r=>!r.ok))throw new Error('第十一章地图文件加载失败');
  const [g11,p11,u11,c11,a11]=await Promise.all([geo11.json(),relation11.json(),urban11.json(),core11.json(),area11.json()]);
  if(c11.features?.length!==10||a11.features?.length!==2||
   c11.features.some(f=>f.geometry?.type!=='Point'||f.properties?.fill_authorized!==false||f.properties?.area_sqkm!==null)||
   a11.features.some(f=>f.geometry?.type!=='Polygon'||f.properties?.fill_authorized!==false||f.properties?.area_sqkm!==null))
   throw new Error('第十一章未证实的控制地理面不可冒充实测边界');
  territorialFootprints.features.push(...hydrateTerritoryPeriod(g11).features);
  politicalRelationAreas.features.push(...p11.features);
  frenchCityAreas.features.push(...u11.features);
  eleventhControlCores=c11;eleventhInfluenceAreas=a11;
  const nineYearsRes=await fetch('data/nine-years-war-operational-impact-1594-1599.geojson',{cache:'no-store'});
  if(!nineYearsRes.ok)throw new Error('1594—1599九年战争地理资料未能读取');
  const nineYearsData=await nineYearsRes.json();
  if(nineYearsData?.features?.length!==4||nineYearsData.features.some(f=>{
   const p=f.properties||{};
   return !['Polygon','LineString'].includes(f.geometry?.type)||
    p.map_layer!=='territory'||p.historical_boundary_confirmed!==false||
    p.fill_authorized!==false||p.territorial_claim!==false||p.area_sqkm!==null||
    p.exclude_from_area_aggregation!==true||
    !p.source_ids?.every(id=>sourcesById.has(id))||
    !p.related_event_ids?.every(id=>atlasEleventh.events.some(e=>e.id===id));
  }))throw new Error('九年战争交战及远征地理资料存在无效史料或疆界声明');
  nineYearsWarImpact=nineYearsData;
  const linksRes=await fetch('data/ch11-action-links-1590-1599.geojson',{cache:'no-store'});
  if(!linksRes.ok)throw new Error('第十章军事行动关系线未加载');
  const linksData=await linksRes.json();
  if(linksData?.features?.length!==2||linksData.features.some(f=>{
   const p=f.properties||{},coords=f.geometry?.coordinates;
   return f.geometry?.type!=='LineString'||!Array.isArray(coords)||coords.length<2||
     p.map_layer!=='territory'||p.sequence_only!==true||
     p.historical_boundary_confirmed!==false||p.fill_authorized!==false||
     p.territorial_claim!==false||p.area_sqkm!==null||
     p.exclude_from_area_aggregation!==true||
     !p.source_ids?.every(id=>sourcesById.has(id))||
     !p.related_event_ids?.every(id=>atlasEleventh.events.some(e=>e.id===id));
  }))throw new Error('第十章有据行动关联线源证或疆域声明无效');
  chapter11ActionLinks=linksData;
  const regionalRes=await fetch('data/early-war-colonial-impact-1544-1575.geojson',{cache:'no-store'});
  if(!regionalRes.ok)throw new Error('早期战争与殖民地区说明文件未加载');
  const regionalData=await regionalRes.json();
  if(!regionalData?.features||regionalData?.metadata?.feature_count!==regionalData.features.length||regionalData.features.length<7||regionalData.features.some(f=>{
   const p=f.properties||{},ring=f.geometry?.coordinates?.[0];
   return f.geometry?.type!=='Polygon'||!ring||ring.length<4||
    p.historical_boundary_confirmed!==false||p.fill_authorized!==false||
    p.territorial_claim!==false||p.area_sqkm!==null||p.exclude_from_area_aggregation!==true||
    !p.summary_zh||!p.source_urls?.every(url=>/^https:\/\//.test(url))||
    !p.source_ids?.every(id=>sourcesById.has(id));
  }))throw new Error('新增地区军史叙事未通过史料或非疆界核验');
  earlyRegionalAreas=regionalData;
  const followupRes=await fetch('data/followup-regional-stories-1562-1596.geojson',{cache:'no-store'});
  if(!followupRes.ok)throw new Error('1562—1596地区军事行动叙事图层未加载');
  const laterRegions=await followupRes.json();
  if(laterRegions?.features?.length!==14||laterRegions.features.some(f=>{
   const p=f.properties||{},ring=f.geometry?.coordinates?.[0];
   return f.geometry?.type!=='Polygon'||!ring||ring.length<4||
    p.historical_boundary_confirmed!==false||p.fill_authorized!==false||
    p.territorial_claim!==false||p.area_sqkm!==null||p.exclude_from_area_aggregation!==true||
    !p.summary_zh||!p.source_urls?.length||!p.source_urls.every(u=>/^https:\/\//.test(u))||
    !p.source_ids?.every(id=>sourcesById.has(id));
  }))throw new Error('新增英军短占与劫掠地区资料不合规');
  followupRegionalAreas=laterRegions;
  const centuryRes=await fetch('data/century-violence-regions-1544-1589.geojson',{cache:'no-store'});
  if(!centuryRes.ok)throw new Error('1544—1589地区暴力空间补档未加载');
  const centuryData=await centuryRes.json();
  if(centuryData?.features?.length!==28||centuryData.features.some(f=>{
   const p=f.properties||{},ring=f.geometry?.coordinates?.[0];
   return f.geometry?.type!=='Polygon'||!ring||ring.length<4||
    p.historical_boundary_confirmed!==false||p.fill_authorized!==false||
    p.territorial_claim!==false||p.area_sqkm!==null||
    p.exclude_from_area_aggregation!==true||
    !p.summary_zh||!p.mapping_method||!p.named_anchors?.length||
    !p.source_urls?.length||!p.source_urls.every(u=>/^https:\/\//.test(u))||
    !p.source_ids?.length||!p.source_ids.every(id=>sourcesById.has(id))||
    !p.related_event_ids?.every(id=>[atlasSixth,atlasEighth,atlasNinth,atlasTenth].some(a=>a?.events?.some(e=>e.id===id)));
  }))throw new Error('地区暴力史事GIS非疆界准入或来源检查失败');
  centuryViolenceAreas=centuryData;
  const atlanticRes=await fetch('data/caribbean-maghreb-contact-raids-1551-1598.geojson',{cache:'no-store'});
  if(!atlanticRes.ok)throw new Error('加勒比与北非史料地理点未加载');
  const atlanticData=await atlanticRes.json();
  if(atlanticData?.features?.length!==13||atlanticData.features.some(f=>{
    const p=f.properties||{},geom=f.geometry||{};
    return !['Point','LineString','Polygon'].includes(geom.type)||
     p.map_layer!=='territory_reference_not_political_control'||
     p.historical_boundary_confirmed!==false||p.fill_authorized!==false||
     p.territorial_claim!==false||p.area_sqkm!==null||
     !Array.isArray(p.source_urls)||!p.source_urls.length||
     !p.source_urls.every(url=>/^https:\/\//.test(url))||
     !(p.source_ids||[]).every(id=>sourcesById.has(id))||
     !(p.related_event_ids||[]).every(id=>atlasEleventh.events.some(e=>e.id===id));
  }))throw new Error('加勒比及北非地理来源或非殖民性质校验失败');
  atlanticContactData=atlanticData;
  try{
   const response=await fetch('data/long-running-routes.json',{cache:'no-store'});
   if(!response.ok)throw new Error('long-route catalog unavailable');
   const doc=window.AtlasLongRoutes.validate(await response.json(),{
    routeIds:new Set([atlasFirstMerged,atlasThird,atlasFourth,atlasFifth,atlasSixth,atlasSeventh,atlasEighth,atlasNinth,atlasTenth,atlasEleventh,...serialPreviewByDecade.values()].flatMap(a=>(a?.routes||[]).map(r=>r.id))),
    sourceIds:new Set(sourcesById.keys()),
    hasYear:y=>y<=availableYearCap()&&(y<1600||serialPreviewByDecade.has(decadeForYear(y))),
    hasEvent:id=>Boolean(window.atlasStoryBridge.eventById(id))
   });
   await window.AtlasLongRoutes.verifySections(doc,fetch);
   for(const s of doc.sources)sourcesById.set(s.id,s);
   longRoutes=doc.routes;
  }catch(error){console.warn('Long-running routes withheld; existing map retained',error);}
  if(!atlas)setYear(initialYear);
  renderTimelineNavigation();
  if(atlas){
   if(year>=1700&&year<1800)renderEventList();
   refreshHistoricalLayers();
  }
  await loadKingdomBoundaries();
  workspace.dataset.atlasReady='true';
  // Route-only refresh uses the same operating-period eligibility as the map.
  if(!reviewParams.has('story')&&reviewParams.getAll('route').length===1&&reviewParams.getAll('year').length===1&&year===initialYear&&longRouteAt(reviewParams.get('route'),year))focusLongRoute(reviewParams.get('route'),year);
 }catch(e){
  $('eventList').innerHTML='<div class="loading">无法读取历史资料，请刷新页面或查看 GitHub 原始数据。</div>';
  setWarning('历史数据未能加载：'+String(e.message||e));
 }
}
$('mobileEventsToggle').addEventListener('click',()=>{
 if(workspace.classList.contains('sidebar-collapsed'))openPanel('sidebar');
 else{
  workspace.classList.add('sidebar-collapsed');
  syncMobileEventsButton();syncPanels();
 }
});
compactMapMedia.addEventListener('change',e=>{
 if(e.matches)workspace.classList.add('sidebar-collapsed');
 else if(workspace.classList.contains('dossier-collapsed'))workspace.classList.remove('sidebar-collapsed');
 else workspace.classList.add('sidebar-collapsed');
 syncMobileEventsButton();syncPanels();
});
$('mapLayerTerritory').addEventListener('change',syncMapLayers);
$('mapLayerEvents').addEventListener('change',syncMapLayers);
$('showModernBasemap').addEventListener('change',e=>setBasemap(e.target.checked?'modern':'physical'));
$('showMaximalPaperCharters').addEventListener('change',()=>{if(atlas)renderSeventeenthColonialClaims()});
$('showDetailedClaimBoundaries').addEventListener('change',()=>{if(atlas)renderSeventeenthColonialClaims()});
$('showSeventeenthClaimDirectory').addEventListener('click',openSeventeenthClaimDirectory);
$('yearRange').addEventListener('input',e=>{stopPlay();if(atlas)setYear(e.target.value)});
function jumpToEnteredYear(){
 if(!atlas)return;
 stopPlay();
 const raw=$('jumpYear').value.trim(),v=Number(raw);
 if(!/^\d{4}$/.test(raw)||!Number.isInteger(v)||v<1497||v>availableYearCap()){
  $('jumpYear').value=year;
  timelineStatus('请输入1497—'+availableYearCap()+'之间的年份。');return;
 }
 if(!chapterForYear(v)){
  $('jumpYear').value=year;
  timelineStatus(v+'年的事件暂未加载，地图仍显示'+year+'年。');return;
 }
 setYear(v);
}
$('jumpYear').addEventListener('keydown',e=>{if(e.key==='Enter'){e.preventDefault();jumpToEnteredYear()}});
$('jumpYear').addEventListener('change',e=>{
 if(e.target.value.trim()!==String(year))jumpToEnteredYear();
});
$('latestPreviewChapter').addEventListener('click',()=>browseDecade(1850));
$('chapterTrack').addEventListener('wheel',e=>{if(Math.abs(e.deltaX)>Math.abs(e.deltaY)&&chapterRegistry){e.preventDefault();browseDecade(adjacentHalfCenturyPage(browsingDecade,e.deltaX>0?1:-1))}},{passive:false});
$('browseDecadePrev').addEventListener('click',()=>{if(chapterRegistry)browseDecade(adjacentHalfCenturyPage(browsingDecade,-1))});
$('browseDecadeNext').addEventListener('click',()=>{if(chapterRegistry)browseDecade(adjacentHalfCenturyPage(browsingDecade,1))});
$('prevYear').addEventListener('click',()=>{stopPlay();if(atlas)setYear(year-1)});
$('nextYear').addEventListener('click',()=>{stopPlay();if(atlas)setYear(year+1)});
$('playBtn').addEventListener('click',()=>{if(atlas)togglePlay()});
$('resetDossier').addEventListener('click',resetDossier);
['toggleKingdom','toggleRoutes','toggleCandidates','toggleClaims','toggleEvents','toggleMinorEvents'].forEach(id=>$(id).addEventListener('change',()=>{
 // Explicitly hiding the event layer must remove any temporary double-click focus.
 if(id==='toggleEvents'&&!$('toggleEvents').checked)cancelMapFocus()
 if(atlas)renderPoints();
}));
// Separate 18C cartography module has an explicit internal facade because the Atlas
// application is isolated in an IIFE. No historical geometry or official area stats
// are exposed as editable data; only real Leaflet drawing and dossier callbacks.
window.__eighteenthSpatialHost={
 map,getYear:()=>year,element:$,escapeHTML,openPanel,
 clearSelection:()=>{selectedItemYear=null;}
};
// Current rendered source-backed polygons, not invented historic polygons or
// country-wide background. All source provenance comes from the existing Atlas.
window.__historicOverlapHost={
 map,getYear:()=>year,element:$,escapeHTML,openPanel,
 hasNineteenthAreas:()=>year>=1800&&nineteenthSpatial!==null,
 sourceForId:id=>sourcesById.get(id)||null,
 eventForId:id=>window.atlasStoryBridge?.eventById(id),
 openEvent:item=>openDossier(item,'event'),
 visibleAreaFeatures:()=>{
  const included=['territory','colonialClaims','seventeenthStudies','archaeologyReference',
   'warVicinity','warReach','contestedZones','earlyRegionalImpact','invasionImpact',
   'tenthExtraction','nineYearsWar','atlanticContact','eleventhAreas',
   'hypotheses','enslavementBands','nineteenthAreas'];
  const out=[],seen=new Set();
  const traverse=(group,groupName)=>{
   for(const item of group.getLayers()){
    if(typeof item.getLayers==='function'){traverse(item,groupName);continue}
    const f=item.feature,kind=f?.geometry?.type;
    if(!['Polygon','MultiPolygon'].includes(kind)||!map.hasLayer(item))continue;
    const key=String(f.id||f.properties?.id||'')+'|'+String(f.properties?.name||'')+'|'+String(f.properties?.start_year||'')+'|'+groupName;
    if(seen.has(key))continue;seen.add(key);
    out.push({group:groupName,layer:item,feature:f});
   }
  };
  for(const name of included){
   const group=groups[name];if(group&&map.hasLayer(group))traverse(group,name);
  }
  return out;
 }
};
function refreshHistoricalLayers(){
 if(year>lastPublishedYear){
  for(const [name,layer] of Object.entries(groups))if(name!=='kingdom')layer.clearLayers();
  renderPoints();renderSeventeenthSpatialEvidence();renderSeventeenthColonialClaims();renderSeventeenthRegionalStudies();renderEighteenthAcadiaControlCores();renderEighteenthReviewEvidenceCores();renderNineteenthSpatial();
  window.eighteenthSpatial?.render?.();window.eighteenthMassSpatial?.render?.();window.eighteenthBatch36Spatial?.render?.();window.eighteenthBatch37Spatial?.render?.();window.eighteenthBatch38Spatial?.render?.();window.eighteenthBatch39Spatial?.render?.();window.eighteenthEditor36FiveZ?.render?.();window.eighteenthEditor37FiveAA?.render?.();window.eighteenthEditor37FiveAB?.render?.();window.eighteenthEditor37FiveAC?.render?.();window.eighteenthEditor38FiveAD?.render?.();window.eighteenthEditor39FiveAE?.render?.();window.eighteenthEditor45FiveAK?.render?.();window.eighteenthOverlapDossier?.render?.();window.historicOverlapDossier?.render?.();
  return;
 }
 renderSeventeenthColonialClaims();
 renderSeventeenthRegionalStudies();
 window.eighteenthSpatial?.render?.();window.eighteenthMassSpatial?.render?.();window.eighteenthBatch36Spatial?.render?.();window.eighteenthBatch37Spatial?.render?.();window.eighteenthBatch38Spatial?.render?.();window.eighteenthBatch39Spatial?.render?.();window.eighteenthEditor36FiveZ?.render?.();window.eighteenthEditor37FiveAA?.render?.();window.eighteenthEditor37FiveAB?.render?.();window.eighteenthEditor37FiveAC?.render?.();window.eighteenthEditor38FiveAD?.render?.();window.eighteenthEditor39FiveAE?.render?.();window.eighteenthEditor45FiveAK?.render?.();window.eighteenthOverlapDossier?.render?.();
 renderTerritories();renderControlAreas();renderPoliticalRelationAreas();renderHypotheses();renderPoints();renderWartimeVicinities();renderWarReachCorridors();renderContestedZones();renderWartimeControls();renderSeventhControlSites();renderArchaeologyReferences();renderEighthControlSites();renderEighthCoastalActivity();renderNinthControlSites();renderTenthControlSites();renderTenthInvasionImpactAreas();renderTenthLandRaidImpactAreas();renderEleventhControlCores();renderEleventhInfluenceAreas();renderNineYearsWarImpact();renderAtlanticContactSites();renderChapter11ActionLinks();renderEarlyRegionalImpactAreas();renderHistoricalRegionGuide();window.historicOverlapDossier?.render?.();
}
$('toggleHypotheses').addEventListener('change',()=>{if(atlas)refreshHistoricalLayers()});
$('toggleControlAreas').addEventListener('change',()=>{if(atlas)refreshHistoricalLayers()});
$('togglePoliticalRelations').addEventListener('change',()=>{if(atlas)refreshHistoricalLayers()});
$('toggleTerritorialFootprints').addEventListener('change',()=>{if(atlas)refreshHistoricalLayers()});
$('showFullChapterArchive').addEventListener('change',()=>{
 if(atlas)renderEventList();
});
$('showYearEventsOnly').addEventListener('click',()=>setSeventeenthEventWindowMode('year'));
$('showRollingFourYears').addEventListener('click',()=>setSeventeenthEventWindowMode('rolling4'));
$('showDecadeEventsToYear').addEventListener('click',()=>setSeventeenthEventWindowMode('decade'));
$('seventeenthEventSearch').addEventListener('input',()=>{if(atlas)renderEventList()});
$('eventList').addEventListener('click',event=>{
 if(!event.target.closest('[data-search-chapter]'))return;
 $('showFullChapterArchive').checked=true;
 renderEventList();
 $('seventeenthEventSearch').focus();
});
$('clearSeventeenthEventSearch').addEventListener('click',()=>{
 $('seventeenthEventSearch').value='';
 if(atlas)renderEventList();
 $('seventeenthEventSearch').focus();
});
// A deliberate drag supersedes the scheduled sidebar pan; do not fight the reader.
let dragClearedFocus=false;
map.on('dragstart',()=>{dragClearedFocus=focusedEventId!==null;cancelMapFocus(false,false);closeCluster()});
map.on('dragend',()=>{if(dragClearedFocus&&atlas)renderPoints();dragClearedFocus=false;});
map.on('zoomend',syncNineteenthSiteVisibility);
map.on('moveend resize',syncNineteenthSiteKeyboardStops);
map.on('zoomend',()=>{if(atlas){if(year>lastPublishedYear){renderPoints();renderSeventeenthSpatialEvidence();renderSeventeenthRegionalStudies();renderEighteenthAcadiaControlCores();renderEighteenthReviewEvidenceCores();return;}renderPoints();renderControlAreas();renderWartimeControls();renderSeventhControlSites();renderEighthControlSites();renderNinthControlSites();renderTenthControlSites();renderEleventhControlCores();renderEleventhInfluenceAreas();renderTenthInvasionImpactAreas();renderTenthLandRaidImpactAreas();renderEarlyRegionalImpactAreas();renderAtlanticContactSites()}});
// Opening/closing dossier or sidebar changes the map viewport without changing zoom.
map.on('resize',()=>{if(atlas)renderPoints()});
// Native capture handles clicks even where Leaflet Canvas or SVG layers consume
// the bubbling event. Historical chronology remains the authority for hit tests.
map.getContainer().addEventListener('click',event=>{
 if(!atlas)return;
 const t=event.target;
 // SVG layers have their own historical click handlers. This background
 // coordinate fallback must never pre-empt an independent symbol.
 if(t?.closest?.('.leaflet-marker-icon,.leaflet-control-container,.leaflet-popup,.leaflet-tooltip,.leaflet-interactive'))return;
 openMapTerritoryAt(map.mouseEventToLatLng(event));
},true);
map.on('click',()=>{if(activeClusterKey)closeCluster()});

// The same public catalog and drawn segments govern route navigation.
function focusLongRoute(id,targetYear,origin=null){
 const r=longRouteAt(id,targetYear);
 if(!r||targetYear>availableYearCap())return false;
 stopPlay();
 if(year!==targetYear){selectedItemYear=null;setYear(targetYear);}
 if(year!==targetYear||!publicMapRoutesAtYear(year,atlas,eventWindowMode17c).some(v=>v.id===id))return false;
 $('toggleRoutes').checked=true;
 renderPoints();
 openDossier(r,'route');
 map.stop();map.invalidateSize({pan:false});
 if(origin?.id===id&&origin.year===targetYear&&Number.isFinite(origin.zoom)&&Number.isFinite(origin.center?.lat)&&Number.isFinite(origin.center?.lng)&&Math.abs(origin.center.lat)<=85&&origin.zoom>=map.getMinZoom()&&origin.zoom<=map.getMaxZoom()){
  map.setView([origin.center.lat,origin.center.lng],origin.zoom,{animate:false});
 }else{
  map.fitBounds(L.latLngBounds(r.segments.flat()),{padding:[35,35],maxZoom:7,animate:false});
 }
 return true;
}
// Read-only event access and deliberately narrow actions for optional longform stories.
// This bridge does not expose mutable historic GIS or allow changing map coordinates.
window.atlasStoryBridge={
 currentYear:()=>year,
 publicRouteAuditCatalog:routeAuditCatalog,
 longRoute:(id,y)=>{const r=longRouteAt(id,y);return r?JSON.parse(JSON.stringify(r)):null;},
 longRoutesForStory:id=>JSON.parse(JSON.stringify(longRoutes.filter(r=>r.story_links.some(l=>l.story_id===id)))),
 longRoutesForEvent:id=>JSON.parse(JSON.stringify(longRoutes.filter(r=>r.related_event_ids.includes(id)))),
 captureLongRouteOrigin:id=>longRouteAt(id,year)?{id,year,zoom:map.getZoom(),center:{lat:map.getCenter().lat,lng:map.getCenter().lng}}:null,
 focusLongRoute,
 // Read-only chronology for subject readers and desktop QA; not a claim of
 // historical control. Events only, including adjacent source decades.
 activeEventWindow:()=>year>=1600?{
  from:seventeenthEventWindowStart(year),to:year,mode:eventWindowMode17c,
  ids:seventeenthEventsForWindow(year).map(e=>e.id),
  routeIds:seventeenthRoutesForWindow(year).map(r=>r.id).concat(longRoutes.filter(r=>window.AtlasLongRoutes.visibleYear(r,year)).map(r=>r.id))
 }:null,
 activeFocusId:()=>focusedEventId,
 selectedEventId:()=>selected,
 activeHasEvent:id=>Boolean(atlas?.events?.some(e=>e.id===id)),
 // Read-only loaded spatial evidence for candidate-isolation desktop QA.
 activeSpatialHasEvent:id=>Boolean(nineteenthSpatial?.features?.some(f=>f.properties?.related_event_ids?.includes(id))),
 // A narrow read-only QA hook for independently dated military/admin site cores.
 active18cControlCoreIds:()=>year>=1700&&preview18cReady&&$('toggleControlAreas').checked?
  (eighteenthAcadiaControlCores?.features||[])
    .filter(f=>year>=f.properties.start_year&&year<=f.properties.observed_through_year)
    .map(f=>f.properties.stable_id):[],
 active18cContinuityIds:()=>year>=1700&&year<=1709&&preview18cReady&&$('toggleControlAreas').checked?
  (continuity1700References?.features||[]).filter(f=>year>=f.properties.start_year&&year<=f.properties.end_year).map(f=>f.properties.stable_id):[],
 active18cBengalCoreIds:()=>year>=1700&&bengal18cReady&&$('toggleControlAreas').checked?
  (eighteenthBengalControlCores?.features||[]).filter(f=>!f.properties.superseded_by&&(f.properties.periods||[]).some(p=>year>=p.start_year&&year<=p.end_year)).map(f=>f.properties.stable_id):[],
 active18cMaroonCoreIds:()=>year>=1700&&jamaica18cReady&&$('toggleControlAreas').checked?
  (eighteenthJamaicaMaroonAutonomyCores?.features||[])
    .filter(f=>(f.properties.periods||[]).some(p=>year>=p.start_year&&year<=p.end_year))
    .map(f=>f.properties.stable_id):[],

 // 17th-century decades are loaded separately; 16C inline readers worked
 // because all legacy chapter objects were in this list. Reuse the same
 // lookup over actual published 1600–1699 decade datasets so that source
 // paragraphs can focus an event in ANOTHER decade without fabricating
 // locations, years or additional summary records.
 eventById:id=>[atlas,...serialPreviewByDecade.values(),
  atlasEleventh,atlasTenth,atlasNinth,atlasEighth,atlasSeventh,atlasSixth,
  atlasFifth,atlasFourth,atlasThird,atlasFirstMerged]
  .map(a=>a?.events?.find(e=>e.id===id)).find(Boolean)||null,
 // A narrow reader's explicit return restores the original map frame, not the
 // date of an older record opened from that frame. No historical data is changed.
 captureReaderOrigin:item=>{
  if(!window.matchMedia('(max-width:680px), (max-width:980px) and (max-height:480px) and (pointer:coarse)').matches||
     !item||!occurredByYear(item,year)||
     !(atlas?.events?.some(e=>e.id===item.id)||(year>=1600&&seventeenthEventsForWindow(year).some(e=>e.id===item.id))))return null;
  const center=map.getCenter();
  return {eventId:item.id,year,zoom:map.getZoom(),center:{lat:center.lat,lng:center.lng}};
 },
 restoreReaderOrigin:(item,origin)=>{
  if(!window.matchMedia('(max-width:680px), (max-width:980px) and (max-height:480px) and (pointer:coarse)').matches||
     !item||origin?.eventId!==item.id||!Number.isInteger(origin.year)||!occurredByYear(item,origin.year)||
     !Number.isFinite(origin.zoom)||!Number.isFinite(origin.center?.lat)||!Number.isFinite(origin.center?.lng)||
     Math.abs(origin.center.lat)>90)return false;
  stopPlay();
  if(year!==origin.year){selectedItemYear=null;setYear(origin.year);}
  if(year!==origin.year||!(atlas?.events?.some(e=>e.id===item.id)||(year>=1600&&seventeenthEventsForWindow(year).some(e=>e.id===item.id))))return false;
  openDossier(item,'event');
  map.stop();map.invalidateSize({pan:false});
  map.setView([origin.center.lat,origin.center.lng],origin.zoom,{animate:false});
  return true;
 },
 clearSelectedEventYear:()=>{selectedItemYear=null},
 clearSelection:()=>{selectedItemYear=null;selected='';cancelMapFocus(true);document.querySelectorAll('.event-item.selected').forEach(n=>n.classList.remove('selected'));},
 showDossier:()=>openPanel('dossier',true),
 openEvent:item=>openDossier(item,'event'),
 focusEvent:(item,opts)=>focusEventFromSidebar(item,opts),
 setYear:v=>{stopPlay();setYear(v)},
 pause:()=>stopPlay(),
 resetDossier:()=>resetDossier()
};
syncPanels();
window.addEventListener('keydown',e=>{
 if(!atlas||e.altKey||e.ctrlKey||e.metaKey||e.shiftKey||
    e.target?.closest?.('input,button,select,textarea,a,summary,[contenteditable="true"]')||
    document.querySelector('.major-story-article'))return;
 if(e.key==='ArrowLeft'){e.preventDefault();stopPlay();setYear(year-1)}
 if(e.key==='ArrowRight'){e.preventDefault();stopPlay();setYear(year+1)}
});
window.addEventListener('resize',()=>map.invalidateSize());
setTimeout(()=>map.invalidateSize(),150);
boot();
})();
