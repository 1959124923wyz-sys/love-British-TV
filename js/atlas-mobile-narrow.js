/* Narrow reading adapter. Uses existing atlasStoryBridge, original dossier DOM and verified events. */
(function(){
'use strict';
const narrow=window.matchMedia('(max-width:680px), (max-width:980px) and (max-height:480px) and (pointer:coarse)');
const short=window.matchMedia('(max-height:480px)');
const byId=id=>document.getElementById(id);
const workspace=byId('workspace'),body=byId('dossierBody'),sidebar=byId('sidebar'),dossier=byId('dossier'),stage=workspace?.querySelector('.map-stage'),map=byId('map'),top=stage?.querySelector('.map-top'),timeline=stage?.querySelector('.time-panel');
if(!workspace||!body||!sidebar||!dossier||!stage||!map||!top||!timeline)return;
const button=(id,text,extra='')=>{
 const el=document.createElement('button');el.type='button';if(id)el.id=id;el.textContent=text;
 el.className='atlas-mobile-only atlas-mobile-button '+extra;return el;
};
const tools=document.createElement('div');tools.id='atlasMobileMapTools';tools.className='atlas-mobile-only';tools.hidden=true;
const legend=button('atlasMobileLegendToggle','图例');legend.setAttribute('aria-controls','atlasPersistentLegend');legend.setAttribute('aria-expanded','false');
const resume=button('atlasMobileResumeDossier','继续阅读');resume.setAttribute('aria-controls','dossier');resume.hidden=true;
tools.append(legend,resume);top.insertBefore(tools,byId('atlasPersistentLegend'));
const collapse=button('atlasMobileTimelineToggle','收起时间轴');collapse.setAttribute('aria-expanded','true');collapse.setAttribute('aria-controls','centuryNav chapterTrack yearRange');timeline.prepend(collapse);
const peek=button('atlasMobilePeekMap','查看地图');peek.setAttribute('aria-controls','map');dossier.querySelector('.dossier-top').insertBefore(peek,byId('resetDossier'));
let parked=null,desktopReading=null,legendOpen=false,timelineCollapsed=short.matches,frame=0,wasNarrow=false,lastSize='',lastArticle=null;
const bridge=()=>window.atlasStoryBridge;
const closed=()=>workspace.classList.contains('dossier-collapsed');
const sidebarClosed=()=>workspace.classList.contains('sidebar-collapsed');
const available=()=>Boolean(body.firstElementChild&&!body.querySelector('.loading'));
function snapshotReading(){return {root:body.firstElementChild,scroll:body.scrollTop,isStory:Boolean(body.querySelector('.major-story-article'))};}
function isCurrent(saved){return Boolean(saved&&saved.root===body.firstElementChild&&available());}
function setLegend(open){
 legendOpen=Boolean(open&&narrow.matches);
 top.classList.toggle('atlas-mobile-legend-open',legendOpen);
 legend.setAttribute('aria-expanded',String(legendOpen));
 legend.textContent=legendOpen?'收起图例':'图例';
}
function setTimeline(collapsed){
 timelineCollapsed=Boolean(collapsed);
 timeline.classList.toggle('atlas-mobile-timeline-collapsed',narrow.matches&&timelineCollapsed);
 collapse.textContent=timelineCollapsed?'展开时间轴':'收起时间轴';
 collapse.setAttribute('aria-expanded',String(!timelineCollapsed));
}
function closePreview(){document.querySelector('.story-event-preview [data-story-preview-close]')?.click();}
function parkDossier(){
 if(!narrow.matches||closed()||!available())return false;
 bridge()?.pause?.();parked=snapshotReading();closePreview();setLegend(false);
 workspace.classList.add('dossier-collapsed','sidebar-collapsed');
 schedule();return true;
}
function restoreDossier(){
 if(!narrow.matches||!isCurrent(parked)||!bridge()?.showDossier)return;
 const saved=parked;parked=null;
 bridge().pause?.();bridge().showDossier();body.scrollTop=saved.scroll;schedule();
 requestAnimationFrame(()=>{if(body.firstElementChild===saved.root&&!closed()){body.scrollTop=saved.scroll;peek.focus({preventScroll:true});}});
}
function locateFromStory(item){
 const api=bridge();
 if(!api||!item||!Number.isInteger(Number(item.year))||item.year==null||
    !Number.isFinite(item.lat)||!Number.isFinite(item.lng)||Math.abs(item.lat)>90||Math.abs(item.lng)>180)return false;
 api.pause?.();
 if(api.currentYear()!==Number(item.year)||!api.activeHasEvent(item.id)){api.clearSelectedEventYear?.();api.setYear(item.year);}
 if(api.currentYear()!==Number(item.year)||!api.activeHasEvent(item.id))return false;
 if(!parkDossier())return false;
 api.focusEvent(item,{keepDossier:true,revealMap:true});return true;
}
function revealActive(track,selector){
 const child=track?.querySelector(selector);if(!child)return;
 const a=track.getBoundingClientRect(),b=child.getBoundingClientRect();
 if(b.left<a.left)track.scrollLeft+=b.left-a.left;
 else if(b.right>a.right)track.scrollLeft+=b.right-a.right;
}
function wrapTables(article){
 if(!article)return;
 for(const table of article.querySelectorAll('table.story-stat-table')){
  if(table.closest('.story-stat-census,.atlas-mobile-table-scroll'))continue;
  const wrapper=document.createElement('div');wrapper.className='atlas-mobile-table-scroll';
  wrapper.tabIndex=0;wrapper.setAttribute('role','region');wrapper.setAttribute('aria-label','统计表，可横向滚动');
  table.before(wrapper);wrapper.append(table);
 }
}
function syncStoryActions(){
 const action=body.querySelector('.story-inline-action[data-story-open-event]');
 for(const old of body.querySelectorAll('.atlas-mobile-story-map')){
  if(!action||old.previousElementSibling!==action||old.dataset.mobileStoryMap!==action.dataset.storyOpenEvent)old.remove();
 }
 if(!action||action.nextElementSibling?.classList.contains('atlas-mobile-story-map'))return;
 const item=bridge()?.eventById(action.dataset.storyOpenEvent);
 if(!item||!Number.isFinite(item.lat)||!Number.isFinite(item.lng)||Math.abs(item.lat)>90||Math.abs(item.lng)>180)return;
 const el=button('','在地图上查看','atlas-mobile-story-map');el.dataset.mobileStoryMap=item.id;action.after(el);
}
function sync(){
 frame=0;
 const mobile=narrow.matches;
 if(!mobile){
  if(wasNarrow){
   // The desktop map can show the dossier beside the map: restore a parked reader.
   const saved=isCurrent(parked)&&closed()?parked:null;
   desktopReading=saved;
   setLegend(false);timeline.classList.remove('atlas-mobile-timeline-collapsed');
   for(const el of [sidebar,dossier,stage]){el.inert=false;el.removeAttribute('aria-hidden');}
   for(const el of body.querySelectorAll('.atlas-mobile-story-map'))el.remove();
   for(const wrapper of body.querySelectorAll('.atlas-mobile-table-scroll'))wrapper.replaceWith(...wrapper.childNodes);
   parked=null;lastArticle=null;lastSize='';
   if(saved&&bridge()?.showDossier){
    bridge().pause?.();bridge().showDossier();body.scrollTop=saved.scroll;
    requestAnimationFrame(()=>{if(body.firstElementChild===saved.root&&!closed())body.scrollTop=saved.scroll;});
   }
  }
  tools.hidden=true;wasNarrow=false;return;
 }
 if(!wasNarrow){
  setTimeline(short.matches);wasNarrow=true;
  // Desktop typography and width reflow the article. Restore the original narrow
  // offset after the narrow layout settles, unless the visitor read/navigated there.
  const saved=desktopReading;desktopReading=null;
  if(isCurrent(saved)&&!closed()){
   const restore=()=>{if(narrow.matches&&body.firstElementChild===saved.root&&!closed())body.scrollTop=saved.scroll;};
   requestAnimationFrame(()=>{restore();requestAnimationFrame(restore);});
  }
 }
 tools.hidden=false;
 if(!isCurrent(parked))parked=null;
 const dossierOpen=!closed(),listOpen=!sidebarClosed();
 if(dossierOpen||listOpen)setLegend(false);
 resume.hidden=!(parked&&closed());resume.textContent=parked?.isStory?'继续阅读':'返回档案';
 peek.hidden=!available();
 for(const [el,hidden] of [[sidebar,!listOpen],[dossier,!dossierOpen],[stage,dossierOpen||listOpen]]){
  if(hidden&&el.contains(document.activeElement))byId('mobileEventsToggle')?.focus({preventScroll:true});
  el.inert=hidden;
  if(hidden)el.setAttribute('aria-hidden','true');else el.removeAttribute('aria-hidden');
 }
 if(!dossierOpen)closePreview();
 const article=body.querySelector('.major-story-article');
 if(article!==lastArticle){lastArticle=article;wrapTables(article);}
 syncStoryActions();
}
function schedule(){if(!frame)frame=requestAnimationFrame(sync);}
legend.addEventListener('click',()=>setLegend(!legendOpen));
collapse.addEventListener('click',()=>setTimeline(!timelineCollapsed));
peek.addEventListener('click',parkDossier);
resume.addEventListener('click',restoreDossier);
byId('resetDossier')?.addEventListener('click',()=>{parked=null;desktopReading=null;schedule();},{capture:true});
// Do not undo intentional desktop scrolling or navigation when narrowing again.
for(const type of ['wheel','pointerdown','keydown'])body.addEventListener(type,()=>{if(!narrow.matches)desktopReading=null;},{passive:true});
body.addEventListener('click',e=>{
 if(!narrow.matches)return;
 const loc=e.target.closest('[data-locate-event]');
 // An archive is already open. Reuse the existing focus gate without rebuilding
 // its DOM, so expanded sources, complete titles and scroll position survive.
 if(loc&&!loc.disabled){
  const id=loc.dataset.locateEvent,api=bridge(),item=api?.eventById(id);
  if(api?.focusEvent&&item&&Number.isInteger(Number(item.year))&&item.year!=null&&
     api.currentYear()>=Number(item.year)&&Number.isFinite(item.lat)&&Number.isFinite(item.lng)&&
     Math.abs(item.lat)<=90&&Math.abs(item.lng)<=180&&parkDossier()){
   e.preventDefault();e.stopPropagation();
   api.focusEvent(item,{keepDossier:true,revealMap:true});
   return;
  }
  // Fallback for a dossier record not exposed by the bridge: let the existing
  // handler run. Native touch clicks can drain microtasks before the target phase.
  setTimeout(()=>{if(narrow.matches&&closed()&&available()&&body.querySelector('[data-locate-event]')?.dataset.locateEvent===id){parked=snapshotReading();schedule();}},0);
 }
 const action=e.target.closest('[data-mobile-story-map]');
 if(action){const item=bridge()?.eventById(action.dataset.mobileStoryMap);
  if(!locateFromStory(item)){action.textContent='该事件暂无法定位';action.setAttribute('aria-label','该事件暂无法定位');}
 }
},{capture:true});
map.addEventListener('pointerdown',()=>{if(narrow.matches&&legendOpen)setLegend(false);},{passive:true});
narrow.addEventListener('change',schedule);
short.addEventListener('change',()=>{if(narrow.matches)setTimeline(short.matches);});
new MutationObserver(schedule).observe(workspace,{attributes:true,attributeFilter:['class']});
new MutationObserver(schedule).observe(body,{childList:true,subtree:true});
for(const [id,selector] of [['centuryNav','.viewing'],['chapterTrack','.active']]){
 const track=byId(id);if(track)new MutationObserver(()=>{if(narrow.matches)requestAnimationFrame(()=>revealActive(track,selector));}).observe(track,{childList:true});
}
// Leaflet listens to window resize; expanding the timeline changes only the map element.
if(window.ResizeObserver)new ResizeObserver(()=>{
 if(!narrow.matches)return;
 const key=map.clientWidth+'x'+map.clientHeight;
 if(key===lastSize)return;lastSize=key;
 if(map.clientWidth&&map.clientHeight)requestAnimationFrame(()=>window.dispatchEvent(new Event('resize')));
}).observe(map);
schedule();
})();
