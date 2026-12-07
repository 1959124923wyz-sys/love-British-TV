/* Reader entry point: approved story manifests and the existing dated event bridge. */
(function(){
'use strict';
const host=document.querySelector('.head-actions'),workspace=document.getElementById('workspace');
if(!host||!workspace||!window.AtlasReaderCopy||!window.atlasStoryBridge||!window.HistoryStories)return;
const open=document.createElement('button');
open.type='button';open.id='atlasTopicFinderOpen';open.textContent='找专题';
open.setAttribute('aria-haspopup','dialog');open.setAttribute('aria-controls','atlasTopicFinder');
host.classList.add('atlas-topic-actions');host.prepend(open);
const dialog=document.createElement('dialog');
dialog.id='atlasTopicFinder';dialog.setAttribute('aria-labelledby','atlasTopicFinderTitle');
dialog.innerHTML='<header class="atlas-topic-heading"><h2 id="atlasTopicFinderTitle">按年代与地区找专题</h2><button type="button" id="atlasTopicFinderClose" aria-label="关闭专题搜索">×</button></header>'+
 '<form id="atlasTopicFinderForm" novalidate><div class="atlas-topic-fields">'+
 '<label for="atlasTopicQuery">专题或地区<input id="atlasTopicQuery" type="search" autocomplete="off" placeholder="例如：纳塔尔、冈比亚"></label>'+
 '<label for="atlasTopicYear">年份（可选）<input id="atlasTopicYear" type="text" inputmode="numeric" maxlength="4" autocomplete="off" placeholder="如 1860"></label>'+
 '<button type="submit" id="atlasTopicSearch">查找</button></div></form>'+
 '<p id="atlasTopicStatus" role="status" aria-live="polite">输入专题、地区或年份。</p>'+
 '<div id="atlasTopicResults" aria-label="专题搜索结果"></div>';
document.body.append(dialog);
const byId=id=>document.getElementById(id),form=byId('atlasTopicFinderForm'),query=byId('atlasTopicQuery'),yearInput=byId('atlasTopicYear'),status=byId('atlasTopicStatus'),results=byId('atlasTopicResults'),search=byId('atlasTopicSearch');
const api=window.atlasStoryBridge,reader=window.AtlasReaderCopy;
const tidy=value=>reader.label(reader.clean(String(value||''))||'');
const lower=value=>String(value||'').normalize('NFKC').toLocaleLowerCase().trim();
let catalogPromise=null,searchSequence=0;
function loadCatalog(){
 if(catalogPromise)return catalogPromise;
 const read=async url=>{const r=await fetch(url,{cache:'no-store'});if(!r.ok)throw Error('catalog');return r.json();};
 catalogPromise=Promise.all([read('data/stories/index.json'),read('data/stories/serial/index.json')]).then(([early,serial])=>{
  if(early.schema!=='atlas-major-stories-index-v1'||serial.schema!=='atlas-serial-stories-v1'||!Array.isArray(early.stories)||!Array.isArray(serial.topics))throw Error('catalog');
  const eligible=[...early.stories.filter(s=>s.status==='published'&&!s.public_preview&&/^data\/stories\/[a-z0-9-]+\.json$/.test(s.file||'')),...serial.topics.filter(s=>s.status==='published'&&s.publication_review==='approved'&&!s.public_preview&&/^data\/stories\/serial\/[a-z0-9-]+\.json$/.test(s.article_file||''))];
  const seen=new Set();
  return eligible.filter(s=>typeof s.id==='string'&&/^[A-Za-z0-9-]+$/.test(s.id)&&Array.isArray(s.event_ids)&&s.event_ids.length&&typeof s.title==='string'&&!seen.has(s.id)&&seen.add(s.id));
 }).catch(err=>{catalogPromise=null;throw err;});
 return catalogPromise;
}
function mapYear(item){
 if(item?.year===1496&&Number(item.visible_from)===1497)return 1497;
 return Number.isInteger(item?.year)&&item.year>=1497&&item.year<=1999?item.year:null;
}
function registered(topic,item){
 if(!window.HistoryStories.isLinkedEvent(item,'event'))return false;
 const markup=window.HistoryStories.eventLinkMarkup(item,'event');
 return markup.includes('data-story-open="'+topic.id+'"');
}
function chooseResults(topics,term,requested){
 const now=api.currentYear(),cache=new Map(),found=[];
 for(const topic of topics){
  const title=tidy(window.HistoryHeadlines?.storyTitle?.(topic)||topic.title),region=tidy(topic.region),matchesTopic=!term||lower([title,topic.title,region,topic.subtitle].join(' ')).includes(term);
  if(!title)continue;
  let best=null;
  for(const id of topic.event_ids){
   if(typeof id!=='string')continue;
   if(!cache.has(id))cache.set(id,api.eventById(id));
   const item=cache.get(id),y=mapYear(item);
   if(y===null||(requested!==null&&y!==requested))continue;
   const label=tidy(window.HistoryHeadlines?.eventTitle?.(item)||item.name);
   if(!label)continue;
   const matchesEvent=Boolean(term)&&lower([label,item.name].join(' ')).includes(term);
   if(!matchesTopic&&!matchesEvent)continue;
   const score=(matchesEvent?100000:0)-Math.abs(y-now);
   if((!best||score>best.score)&&registered(topic,item))best={topic,item,year:y,title,region,label,score};
  }
  if(best)found.push(best);
 }
 return found.sort((a,b)=>b.score-a.score||a.year-b.year||a.title.localeCompare(b.title,'zh'));
}
function visit(r){
 // Do not use a search result as authority to invent an event or a date.
 const item=api.eventById(r.item.id);
 if(mapYear(item)!==r.year||!registered(r.topic,item)){status.textContent='该入口暂时不可用，请重新查找。';return;}
 const previous=api.currentYear();
 api.pause();
 api.setYear(r.year);
 if(api.currentYear()!==r.year||!api.activeHasEvent(item.id)){
  if(api.currentYear()!==previous)api.setYear(previous);
  status.textContent='暂时无法打开这个年份，请选择其他结果。';return;
 }
 // Only a deliberately chosen destination clears a stale local event filter.
 const local=byId('seventeenthEventSearch'),archive=byId('showFullChapterArchive');
 if(local?.value){local.value='';local.dispatchEvent(new Event('input',{bubbles:true}));}
 if(archive?.checked){archive.checked=false;archive.dispatchEvent(new Event('change',{bubbles:true}));}
 api.focusEvent(item);
 dialog.close('archive');
 const body=byId('dossierBody'),heading=body?.querySelector('h2');
 if(heading){
  heading.tabIndex=-1;body.scrollTop=0;
  // The existing narrow adapter clears inert on its next animation frame.
  // Keep the newly opened archive as the focus destination, without stealing focus
  // from a visitor who has already moved elsewhere.
  const focus=()=>{if(heading.isConnected&&!workspace.classList.contains('dossier-collapsed')&&!heading.closest('[inert]')&&[document.body,open,heading].includes(document.activeElement))heading.focus({preventScroll:true});};
  focus();requestAnimationFrame(()=>requestAnimationFrame(focus));
 }
}
function draw(found){
 const nodes=found.map(r=>{
  const button=document.createElement('button');button.type='button';button.className='atlas-topic-result';
  button.dataset.atlasFinderTopic=r.topic.id;button.dataset.atlasFinderEvent=r.item.id;button.dataset.atlasFinderYear=String(r.year);
  const title=document.createElement('strong');title.textContent=r.title;
  const detail=document.createElement('span');detail.textContent=r.year+'年 · '+r.label;
  button.append(title,detail);
  if(r.region){const region=document.createElement('small');region.textContent=r.region;button.append(region);}
  button.addEventListener('click',()=>visit(r));return button;
 });
 results.replaceChildren(...nodes);
 status.textContent=found.length?'找到 '+found.length+' 个专题。选择入口事件开始阅读。':'没有匹配的专题。试试其他地区或年份。';
}
form.addEventListener('submit',async event=>{
 event.preventDefault();
 const term=lower(query.value),raw=yearInput.value.trim(),requested=raw===''?null:Number(raw);
 if(raw!==''&&(!/^\d{4}$/.test(raw)||requested<1497||requested>1999)){
  ++searchSequence;results.replaceChildren();status.textContent='请输入1497—1999之间的年份。';yearInput.focus();return;
 }
 if(!term&&requested===null){++searchSequence;results.replaceChildren();status.textContent='请输入专题、地区或年份。';query.focus();return;}
 const seq=++searchSequence;
 results.replaceChildren();search.disabled=true;status.textContent='正在查找专题…';
 try{
  const topics=await loadCatalog();
  if(seq!==searchSequence||!dialog.open)return;
  if(workspace.dataset.atlasReady!=='true'){status.textContent='历史资料正在加载，请稍后再查找。';return;}
  draw(chooseResults(topics,term,requested));
 }catch(_error){if(seq===searchSequence)status.textContent='专题目录暂时无法读取，请重试。';}
 finally{if(seq===searchSequence)search.disabled=false;}
});
open.addEventListener('click',()=>{
 if(dialog.open)return;
 api.pause();dialog.returnValue='';dialog.showModal();query.focus();
});
function cancelFinder(){dialog.close('cancel');open.focus({preventScroll:true});}
byId('atlasTopicFinderClose').addEventListener('click',cancelFinder);
dialog.addEventListener('cancel',event=>{event.preventDefault();cancelFinder();});
dialog.addEventListener('close',()=>{
 ++searchSequence;search.disabled=false;
 if(!results.children.length&&status.textContent==='正在查找专题…')status.textContent='输入专题、地区或年份。';
 if(!dialog.open&&dialog.returnValue!=='archive')open.focus({preventScroll:true});
});
dialog.addEventListener('keydown',event=>{
 // Search inputs consume Escape to clear text in Chromium. Our dialog's Escape
 // always means cancel; preserve the query and prevent atlas hotkeys.
 if(event.key==='Escape'){event.preventDefault();event.stopPropagation();cancelFinder();}
 else if(['ArrowLeft','ArrowRight'].includes(event.key))event.stopPropagation();
});
})();
