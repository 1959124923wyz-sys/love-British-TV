/* Major-history-story pilot: optional second-level reading inside existing dossier.
   Plain-text content + escaped event tokens, no HTML supplied by the JSON. */
(function(){
 'use strict';
 const manifestUrl='data/stories/index.json';
 const storyByEvent=new Map();
 const storyMeta=new Map();
 const storyCache=new Map();
 const publicShareStories=new Set();
 let activeStoryShare=null;
 let sourceEventId=null, lastStoryId=null, readingScroll=0, returnStoryId=null,returnEventId=null;
 let chronologyExpanded=false,chronologyScroll=0;
 let readingAnchor=null,readingSection=null;
 const READING_RESUME_KEY='atlas.reader.reload.v1';
 const pendingTabReading=takeTabReadingPosition();
 let sourceMapOrigin=null;
 let routeOrigin=null,returnRouteId=null;
 let clickTimer=null, requestSerial=0, preview=null, previewAnchor=null, previewScroll=0;
 function cancelPendingClick(){if(clickTimer!==null){clearTimeout(clickTimer);clickTimer=null;}}
 function closePreview(restoreFocus=Boolean(preview?.contains(document.activeElement))){
  const anchor=previewAnchor;
  if(preview){preview.remove();preview=null;}
  previewAnchor=null;
  if(restoreFocus&&anchor?.isConnected)focusKeyboardReader(anchor);
 }
 // Inline map records without coordinates get a small non-modal summary.
 function showUnlocatedPreview(item,anchor){
  closePreview();
  const card=document.createElement('section');
  card.className='story-event-preview';
  card.setAttribute('role','dialog');
  card.setAttribute('aria-modal','false');
  card.setAttribute('aria-label','事件简介：'+item.name);
  card.innerHTML='<button type="button" class="story-preview-close" aria-label="关闭事件简介" data-story-preview-close="1">×</button>'+
   '<small>'+esc(item.year)+'年 · 历史事件</small>'+
   '<h3>'+esc(eventHeadline(item))+'</h3>'+
   '<p>'+esc(readerFriendly(item.description||item.short_description||'事件发生于这一时期。'))+'</p>'+
   '<button type="button" class="story-preview-open" data-story-open-event="'+esc(item.id)+'">查看事件档案</button>';
  document.body.appendChild(card);
  preview=card;previewAnchor=anchor;previewScroll=activeBody().scrollTop;
  const rect=anchor?.getBoundingClientRect?.()||activeBody().getBoundingClientRect();
  const w=card.offsetWidth,h=card.offsetHeight,margin=12;
  const x=Math.max(margin,Math.min(window.innerWidth-w-margin,rect.right+12+w<window.innerWidth-margin?rect.right+12:rect.left-w-12));
  const y=Math.max(margin,Math.min(window.innerHeight-h-margin,rect.bottom+12+h<window.innerHeight-margin?rect.bottom+12:rect.top-h-12));
  card.style.left=Math.round(x)+'px';
  card.style.top=Math.round(y)+'px';
 }
 function eventHeadline(item){return window.HistoryHeadlines?.eventTitle?.(item)||item?.name||'';}
 function storyHeadline(item){return window.HistoryHeadlines?.storyTitle?.(item)||item?.title||'';}
 function sectionHeadline(s){return window.HistoryHeadlines?.sectionTitle?.(s)||s;}
 function esc(v){return String(v==null?'':v).replace(/[&<>"']/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]});}
 function activeBody(){return document.getElementById('dossierBody');}
 function desktopKeyboardActivation(e){return e.detail===0&&window.matchMedia('(min-width:981px)').matches;}
 function focusKeyboardReader(node){
  if(!node||!window.matchMedia('(min-width:981px)').matches)return;
  if(!node.matches('button,a,input,summary,[tabindex]'))node.tabIndex=-1;
  node.focus({preventScroll:true});
 }
 // Public reader links reuse the atlas's existing ?year= entry point.
 function parseStoryShare(href){
  const params=new URL(href).searchParams;
  if(params.has('route')){
   if(['year','story','route','section'].some(k=>params.getAll(k).length!==1)||params.has('event'))return null;
   const year=params.get('year'),story=params.get('story'),route=params.get('route'),section=params.get('section');
   if(!/^\d{4}$/.test(year)||Number(year)<1497||Number(year)>1999||![story,route,section].every(s=>/^[A-Za-z0-9-]{1,180}$/.test(s)))return null;
   return {year:Number(year),story,route,section};
  }
  if(params.has('section')||['year','story','event'].some(key=>params.getAll(key).length!==1))return null;
  const year=params.get('year'),story=params.get('story'),event=params.get('event');
  if(!/^\d{4}$/.test(year)||Number(year)<1497||Number(year)>1999||
     !/^[A-Za-z0-9-]{1,180}$/.test(story)||!/^[A-Za-z0-9-]{1,180}$/.test(event))return null;
  return {year:Number(year),story,event};
 }
 function storyShareUrl(href,state,clean=false){
  const url=new URL(href);
  if(clean){url.search='';url.hash='';}
  url.searchParams.set('year',String(state.year));
  url.searchParams.set('story',state.story);
  if(state.route){url.searchParams.delete('event');url.searchParams.set('route',state.route);url.searchParams.set('section',state.section);}
  else{url.searchParams.delete('route');url.searchParams.delete('section');url.searchParams.set('event',state.event);}
  return url;
 }
 function validStoryShare(state){
  if(!state||!Number.isInteger(state.year)||state.year<1497||state.year>1999||
     !publicShareStories.has(state.story)||!storyMeta.has(state.story))return false;
  if(state.route)return Boolean(publicRouteLink(state.route,state.year,state.story,state.section));
  if(!storyByEvent.get(state.event)?.includes(state.story))return false;
  // Retain the shipped Tudor pilot's existing links, without expanding pilot eligibility.
  if(state.year>=1700&&storyMeta.get(state.story).status==='pilot')return false;
  const source=eventInMemory(state.event);
  return Boolean(source&&Number.isInteger(source.year)&&source.year<=state.year&&
   (source.year>=1497||(source.year===1496&&Number(source.visible_from)===1497)));
 }
 // One transient snapshot, consumed on load. A copied URL, normal navigation,
 // or a new tab (including opener-cloned sessionStorage) must start at the top.
 function sameReadingShare(a,b){
  return Boolean(a&&b&&a.year===b.year&&a.story===b.story&&a.event===b.event&&a.route===b.route&&a.section===b.section);
 }
 function takeTabReadingPosition(){
  try{
   const raw=window.sessionStorage.getItem(READING_RESUME_KEY);
   window.sessionStorage.removeItem(READING_RESUME_KEY);
   if(window.performance.getEntriesByType('navigation')[0]?.type!=='reload'||!raw)return null;
   return JSON.parse(raw);
  }catch(_error){return null;}
 }
 function matchingTabReading(state,saved){
  const number=n=>Number.isFinite(n)&&n>=0;
  if(!saved||!sameReadingShare(state,saved.share)||!number(saved.scroll)||
     !number(saved.chronologyScroll)||typeof saved.chronologyExpanded!=='boolean')return null;
  if(saved.section!==null&&(!saved.section||typeof saved.section.id!=='string'||
     !saved.section.id.startsWith('story-section-')||!number(saved.section.offset)))return null;
  return saved;
 }
 function captureReadingPosition(container){
  readingScroll=container.scrollTop;
  const chronology=container.querySelector('.major-story-article .story-chronology');
  chronologyExpanded=Boolean(chronology?.open);
  chronologyScroll=chronology?.querySelector('.story-chronology-scroll')?.scrollTop||0;
  const top=container.getBoundingClientRect().top+container.clientTop;
  const section=Array.from(container.querySelectorAll('.major-story-article .story-section')).find(node=>{
   const rect=node.getBoundingClientRect();return rect.top<=top+2&&rect.bottom>top+2;
  });
  readingSection=section?{id:section.id,offset:Math.max(0,top-section.getBoundingClientRect().top)}:null;
 }
 function saveTabReadingPosition(){
  try{
   const state=activeStoryShare,container=activeBody();
   const article=container?.querySelector('.major-story-article');
   if(!sameReadingShare(state,parseStoryShare(window.location.href))||
      (article?.dataset.storyId!==state?.story&&returnStoryId!==state?.story)){
    window.sessionStorage.removeItem(READING_RESUME_KEY);return;
   }
   if(article?.dataset.storyId===state.story)captureReadingPosition(container);
   window.sessionStorage.setItem(READING_RESUME_KEY,JSON.stringify({
    share:state,scroll:readingScroll,section:readingSection,chronologyExpanded,chronologyScroll,routeOrigin
   }));
  }catch(_error){/* Storage denial must not affect reading or sharing. */}
 }
 function restoreReadingSection(container){
  if(!readingSection)return;
  const section=Array.from(container.querySelectorAll('.major-story-article .story-section'))
   .find(node=>node.id===readingSection.id);
  if(!section)return; // Keep the existing scroll offset fallback if an edit removed the section.
  const rect=section.getBoundingClientRect(),top=container.getBoundingClientRect().top+container.clientTop;
  container.scrollTop+=rect.top-top+Math.min(readingSection.offset,Math.max(0,rect.height-2));
 }
 function replaceStoryAddress(url){
  try{window.history.replaceState(window.history.state,'',url.href);}catch(_error){/* copy remains available */}
 }
 function clearStoryShare(){
  if(!activeStoryShare)return;
  const previous=activeStoryShare;
  activeStoryShare=null;
  const url=new URL(window.location.href);
  if(url.searchParams.get('story')!==previous.story)return;
  url.searchParams.delete('story');url.searchParams.delete('event');url.searchParams.delete('route');url.searchParams.delete('section');
  const year=window.atlasStoryBridge?.currentYear?.();
  if(Number.isInteger(year))url.searchParams.set('year',String(year));
  replaceStoryAddress(url);
 }
 function installStoryShare(container,id,restore){
  const state=restore&&activeStoryShare?.story===id?activeStoryShare:
   routeOrigin?{year:routeOrigin.year,story:id,route:routeOrigin.id,section:routeOrigin.section}:{year:window.atlasStoryBridge?.currentYear?.(),story:id,event:sourceEventId};
  if(!validStoryShare(state)){
   clearStoryShare();return;
  }
  const header=container.querySelector('.major-story-header');
  if(!header)return;
  activeStoryShare=state;
  replaceStoryAddress(storyShareUrl(window.location.href,state));
  const url=storyShareUrl(window.location.href,state,true).href;
  const button=document.createElement('button');
  button.type='button';button.className='story-back';button.dataset.storyShare='1';
  button.textContent='复制专题链接';
  const status=document.createElement('p');
  status.setAttribute('role','status');status.hidden=true;status.dataset.storyShareStatus='1';
  const fallback=document.createElement('input');
  fallback.type='text';fallback.readOnly=true;fallback.value=url;fallback.hidden=true;
  fallback.setAttribute('aria-label','专题分享链接');fallback.dataset.storyShareUrl='1';
  button.addEventListener('click',async()=>{
   try{
    await navigator.clipboard.writeText(url);
    fallback.hidden=true;status.textContent='专题链接已复制。';
   }catch(_error){
    fallback.hidden=false;fallback.focus();fallback.select();
    status.textContent='请手动复制下方专题链接。';
   }
   status.hidden=false;
  });
  header.querySelector('[data-story-return]').after(button,status,fallback);
 }
 async function restoreSharedStory(){
  const requested=parseStoryShare(window.location.href);
  if(!requested||!publicShareStories.has(requested.story))return;
  const workspace=document.getElementById('workspace');
  const serial=requestSerial;
  let abandoned=false;
  const abandon=()=>{abandoned=true;};
  document.addEventListener('pointerdown',abandon,true);
  document.addEventListener('keydown',abandon,true);
  try{
   if(workspace.dataset.atlasReady!=='true'){
    await new Promise(resolve=>{
     let timer;
     const done=()=>{observer.disconnect();clearTimeout(timer);resolve();};
     const observer=new MutationObserver(()=>{if(workspace.dataset.atlasReady==='true')done();});
     observer.observe(workspace,{attributes:true,attributeFilter:['data-atlas-ready']});
     timer=setTimeout(done,180000);
    });
   }
   const now=parseStoryShare(window.location.href);
   if(abandoned||serial!==requestSerial||workspace.dataset.atlasReady!=='true'||
      !sameReadingShare(now,requested)||
      window.atlasStoryBridge?.currentYear?.()!==requested.year||!validStoryShare(requested))return;
   const saved=matchingTabReading(requested,pendingTabReading);
   const origin=requested.route?{...(saved?.routeOrigin?.id===requested.route&&saved.routeOrigin.year===requested.year?saved.routeOrigin:{}),id:requested.route,year:requested.year,section:requested.section}:null;
   await openStory(requested.story,false,requested.event,false,saved,origin);
  }finally{
   document.removeEventListener('pointerdown',abandon,true);
   document.removeEventListener('keydown',abandon,true);
  }
 }
 function eventInMemory(id){return window.atlasStoryBridge?.eventById?.(id)||null;}
 function publicRouteLink(id,year,story,section){
  if(!publicShareStories.has(story)||storyMeta.get(story)?.public_preview)return null;
  const r=window.atlasStoryBridge?.longRoute?.(id,year);
  return r?.story_links.find(l=>l.story_id===story&&l.section_id===section)||null;
 }
 function routeChoice(r,year){
  return '<button type="button" class="major-story-enter" data-long-route-jump="'+esc(r.id)+'" data-long-route-year="'+esc(year)+'"><span>'+esc(r.id==='LR02'&&r.operating_periods?'孟买 → 中国南部沿海｜鸦片贸易 · 19世纪30年代 · 战前扩张':window.AtlasReaderCopy.routeTitle(r.name,r.id)+' · '+year+'年')+'</span><span aria-hidden="true">›</span></button>';
 }
 function longRouteDossierMarkup(item,typ){
  const bridge=window.atlasStoryBridge;
  if(typ==='route'){
   const r=bridge?.longRoute?.(item.id,bridge.currentYear());
   if(!r)return '';
   const choices=r.story_links.filter(l=>publicRouteLink(r.id,bridge.currentYear(),l.story_id,l.section_id)).map(l=>
    '<button type="button" class="major-story-enter" data-long-route-story="'+esc(l.story_id)+'" data-long-route-id="'+esc(r.id)+'" data-long-route-section="'+esc(l.section_id)+'"><span>'+esc(storyHeadline(storyMeta.get(l.story_id)))+' · 对应章节</span><span aria-hidden="true">›</span></button>').join('');
   return choices?'<section class="major-story-entry" data-long-route-links="1" aria-label="相关重大历史专题"><span class="major-story-eyebrow">相关重大历史专题</span>'+choices+'</section>':'';
  }
  if(typ!=='event')return '';
  const choices=(bridge?.longRoutesForEvent?.(item.id)||[]).map(r=>routeChoice(r,bridge.longRoute(r.id,bridge.currentYear())?bridge.currentYear():r.story_links[0].year)).join('');
  return choices?'<section class="major-story-entry" data-long-route-links="1" aria-label="相关长期殖民航线"><span class="major-story-eyebrow">相关长期殖民航线</span>'+choices+'</section>':'';
 }
 function sectionRouteMarkup(article,section){
  if(!publicShareStories.has(article.id)||storyMeta.get(article.id)?.public_preview)return '';
  const bridge=window.atlasStoryBridge,year=bridge?.currentYear?.();
  const routes=bridge?.longRoutesForStory?.(article.id)||[];
  const bombayFinance=section.id==='finance'&&routes.some(r=>r.id==='LR02'&&r.operating_periods&&r.story_links.some(l=>l.story_id===article.id&&l.section_id===section.id))&&bridge.longRoute('LR02',year);
  const choices=routes.flatMap(r=>r.story_links.filter(l=>l.story_id===article.id&&l.section_id===section.id).map(l=>routeChoice(r,(r.operating_periods||(bombayFinance&&r.id==='LR01'))&&bridge.longRoute(r.id,year)?year:l.year))).join('');
  return choices?'<div class="major-story-entry" aria-label="相关长期殖民航线"><span class="major-story-eyebrow">相关长期殖民航线'+((window.atlasStoryBridge?.longRoutesForStory?.(article.id)||[]).some(r=>r.operating_periods)?'':' · 实证年份')+'</span>'+choices+'</div>':'';
 }
 function clearRouteAddress(){
  const url=new URL(window.location.href);
  if(!url.searchParams.has('route')||url.searchParams.has('story'))return;
  url.searchParams.delete('route');url.searchParams.delete('section');
  replaceStoryAddress(url);
 }
 function installRouteAddress(item,typ){
  if(returnStoryId)return;
  clearRouteAddress();
  const year=window.atlasStoryBridge?.currentYear?.();
  if(typ!=='route'||!window.atlasStoryBridge?.longRoute?.(item.id,year))return;
  const url=new URL(window.location.href);
  url.searchParams.set('year',String(year));url.searchParams.set('route',item.id);
  replaceStoryAddress(url);
 }
 // A retained period archive remains at the new map year. Do not rebuild the
 // dossier or lose its return-to-reading state; replace only its share address.
 function onLR02YearChanged(item){
  clearStoryShare();
  const y=window.atlasStoryBridge?.currentYear?.();
  if(!Number.isInteger(y))return;
  if(item&&routeOrigin?.id==='LR02')routeOrigin={...routeOrigin,year:y};
  const url=new URL(window.location.href);
  for(const key of ['story','event','route','section'])url.searchParams.delete(key);
  url.searchParams.set('year',String(y));
  if(item?.id==='LR02')url.searchParams.set('route',item.id);
  replaceStoryAddress(url);
 }
 function jumpLongRoute(el,keyboard){
  const bridge=window.atlasStoryBridge,id=el.dataset.longRouteJump,year=Number(el.dataset.longRouteYear);
  if(!bridge?.longRoute?.(id,year))return;
  const inStory=Boolean(activeBody()?.querySelector('.major-story-article'));
  if(inStory){
   captureReadingPosition(activeBody());
   const matches=Array.from(activeBody().querySelectorAll('[data-long-route-jump]')).filter(n=>n.dataset.longRouteJump===id);
   readingAnchor={kind:'data-long-route-jump',id,index:matches.indexOf(el)};
   returnStoryId=lastStoryId;returnRouteId=id;returnEventId=null;
  }
  if(!bridge.focusLongRoute(id,year)){
   returnStoryId=null;returnRouteId=null;
   showNavigationStatus('该航线的对应年份尚未加载。');return;
  }
  if(keyboard)focusKeyboardReader(activeBody().querySelector('[data-story-back]')||activeBody().querySelector('h2'));
 }
 function isLinkedEvent(item,typ){return typ==='event'&&Boolean(item&&storyByEvent.has(item.id));}
 function linkMarkupForEvent(item,typ){
  if(typ!=='event')return '';
  const metas=(storyByEvent.get(item.id)||[]).map(id=>storyMeta.get(id)).filter(Boolean);
  if(!metas.length)return '';
  const choices=metas.map(meta=>
   '<button type="button" class="major-story-enter" data-story-open="'+esc(meta.id)+'" data-story-source="'+esc(item.id)+'">'+
   '<span>'+esc(window.AtlasReaderCopy.publicTitle(storyHeadline(meta)))+'</span><span aria-hidden="true">›</span></button>').join('');
  return '<section class="major-story-entry" aria-label="相关重大历史专题">'+
   '<span class="major-story-eyebrow">相关重大历史专题</span>'+choices+
   (metas.length===1?'<small>'+esc(metas[0].period)+'</small>':'')+'</section>';
 }
 function onEventOpened(item,typ){
  cancelPendingClick();
  // Cancel in-flight article fetches when a different dossier opens.
  ++requestSerial;
  closePreview();
  document.getElementById('workspace').classList.remove('story-reading');
  if(!((typ==='event'&&item?.id===returnEventId)||(typ==='route'&&item?.id===returnRouteId))){returnStoryId=null;returnEventId=null;returnRouteId=null;sourceMapOrigin=null;routeOrigin=null;}
  if(!returnStoryId||!storyMeta.has(returnStoryId))return;
  const body=activeBody();
  if(!body)return;
  body.insertAdjacentHTML('afterbegin','<button type="button" class="story-back" data-story-back="1">← 返回重大历史专题</button>');
 }
 function onReset(){
  cancelPendingClick();
  // Closing the dossier invalidates outstanding article fetches.
  ++requestSerial;
  closePreview();
  document.getElementById('workspace').classList.remove('story-reading');
  returnStoryId=null;returnEventId=null;returnRouteId=null;routeOrigin=null;
  sourceEventId=null;
  sourceMapOrigin=null;
  lastStoryId=null;
  chronologyExpanded=false;chronologyScroll=0;readingAnchor=null;readingSection=null;
 }
 function removeInlineEventAction(){
  activeBody().querySelectorAll('.story-inline-action').forEach(n=>n.remove());
 }
 function showInlineEventAction(item,anchor){
  removeInlineEventAction();
  if(!anchor?.isConnected)return;
  const action=document.createElement('button');
  action.className='story-inline-action';
  action.type='button';
  action.dataset.storyOpenEvent=item.id;
  action.textContent='查看事件档案';
  anchor.insertAdjacentElement('afterend',action);
 }
 function renderInline(text){
  const regex=/\[\[([A-Za-z0-9-]+)\|([^\]\n]{1,90})\]\]/g;
  const crossPreviewEventYears=storyCache.get(lastStoryId)?.cross_preview_event_years;
  let last=0,out='',match;
  while((match=regex.exec(text))){
   out+=esc(text.slice(last,match.index));
   const id=match[1],label=match[2];
   // Preserve literal quantities/measurements embedded in the author's source-linked
   // prose: shortening a 10-person transfer label must never erase the 10 people.
   const hasCriticalNumber=/\d[\d,.]*\s*(?:名|人|艘|吨|镑|英镑|英里|亩|英亩|%|％)/.test(label);
   const linked=eventInMemory(id),short=linked&&label.length>22&&!hasCriticalNumber?eventHeadline(linked):label;
   const crossYear=crossPreviewEventYears?.[id];
   if(!linked&&Number.isInteger(crossYear)&&crossYear>=1800&&crossYear<=1829){
    out+='<a class="story-event-link" href="?review18c=1&amp;review19c=1&amp;year='+crossYear+
     '" title="打开'+crossYear+'年年表">'+esc(label)+'</a>';
   }else{
    out+='<button type="button" class="story-event-link" data-story-event="'+esc(id)+
     '" title="'+esc(label)+'">'+esc(short)+'</button>';
   }
   last=regex.lastIndex;
  }
  return out+esc(text.slice(last));
 }
 function readerFriendly(text){
  return window.AtlasReaderCopy.narrative(text);
 }
 function quantitativeHistoryHtml(article){
  // Optional story-only historical table. The data declares its own population,
  // time window, national carrier, metric and source; never synthesize annual dots.
  const q=article.quantitative_summary;
  if(!q||!Array.isArray(q.rows)||!q.total||q.rows.length===0)return '';
  const num=value=>Number.isFinite(value)?Number(value).toLocaleString('en-US'):'未核实';
  const carrierRows=q.rows.map(row=>'<tr><th scope="row">'+esc(row.period)+'</th><td>'+num(row.embarked)+'</td><td>'+num(row.all_carriers_embarked)+'</td></tr>').join('');
  const ra=q.cohort,rb=q.second_cohort;
  const cohort=ra?'<p class="story-stat-cohort"><strong>'+esc(ra.operator)+'（'+esc(ra.period)+'）</strong>：'+num(ra.documented_voyages)+'次有记录航次；登船'+num(ra.recorded_embarked)+'人，抵岸'+num(ra.recorded_disembarked)+'人，差额'+num(ra.embarked_minus_disembarked)+'人。<a href="'+esc(ra.source_url)+'" target="_blank" rel="noopener noreferrer">航次统计来源</a></p>':'';
  const second=rb?'<p class="story-stat-cohort"><strong>'+esc(rb.operator)+'（'+esc(rb.period)+'）</strong>：估计运送约'+num(rb.people_transported_low)+'—'+num(rb.people_transported_high)+'人，年均约'+num(rb.avg_voyages_per_year)+'次航运。<a href="'+esc(rb.source_url)+'" target="_blank" rel="noopener noreferrer">史密森尼馆藏说明</a></p>':'';
  const cost=q.cohort_human_cost;
  const costs=cost?'<p class="story-stat-cohort"><strong>'+esc(cost.operator)+'</strong>：男性约'+num(cost.male_pct_approx)+'%；'+num(cost.children_age_at_most)+'岁及以下儿童约'+num(cost.children_pct_approx)+'%；历史牙买加特定类别平均售价约£'+num(cost.historical_jamaica_prime_male_sale_price_gbp_average)+'。<a href="'+esc(cost.source_url)+'" target="_blank" rel="noopener noreferrer">人口与价格研究</a></p>':'';
  const named=q.verified_voyage_example;
  const namedHtml=named?'<h4>单船航次：'+esc(String(named.year))+'年'+esc(named.vessel)+'号</h4><p class="story-stat-cohort"><strong>SlaveVoyages 单航次'+num(named.official_voyage_id)+'</strong>：被迫登船'+num(named.embarked)+'人；抵岸（数据库推算）'+num(named.disembarked_imputed)+'人；途中死亡（数据库推算）'+num(named.dead_imputed)+'人；航次记载'+esc(named.resistance)+'。<a href="'+esc(named.source_url)+'" target="_blank" rel="noopener noreferrer">官方具体航次记录</a></p>':'';
  const rs=q.resistance_case_reference;
  const site=rs?.site;
  const siteHtml=site?'<h4>1681年·非洲沿岸拘禁场所的反抗</h4><p class="story-stat-cohort"><strong>'+esc(site.location)+'</strong>：殖民方报告被囚'+num(site.held)+'人，镇压致死'+num(site.colonial_claim_killed)+'人、受伤'+num(site.colonial_claim_wounded)+'人。<a href="'+esc(site.source_url)+'" target="_blank" rel="noopener noreferrer">原信学术引录</a></p>':'';
  const smaller=Array.isArray(rs?.voyages)?rs.voyages.map(v=>'<p class="story-stat-cohort"><strong>'+esc(String(v.year))+'年'+esc(v.vessel)+'号（航次'+num(v.voyage_id)+'）</strong>：被迫登船'+num(v.embarked)+'人，抵岸'+num(v.landed)+'人；登记船上起义。<a href="'+esc(v.source_url)+'" target="_blank" rel="noopener noreferrer">'+esc(v.evidence)+'</a></p>').join(''):'';
  const specific=rs?.albion_revolt_killed_secondary;
  const specificHtml=specific?'<p class="story-stat-cohort"><strong>起义死亡记载 · Taylor 2006年研究</strong>：被奴役者'+num(specific.enslaved_people)+'人、船员'+num(specific.crew)+'人。<a href="'+esc(specific.source_url)+'" target="_blank" rel="noopener noreferrer">学术出版书目</a></p>':'';
  const census=q.resistance_census_2019;
  const censusRows=Array.isArray(census?.documented_examples)?census.documented_examples.map(v=>
    '<tr><th scope="row">'+esc(String(v.year))+'</th><td>'+esc(v.ship)+'</td><td>'+num(v.id)+'</td><td>'+esc(v.code===1?'船上起义':v.code===2?'沿岸袭船':'其他（核实编码）')+'</td><td>'+num(v.embarked_imputed)+'</td><td>'+num(v.disembarked_imputed)+'</td></tr>'
  ).join(''):'';
  const censusHtml=census?
    '<h4>2019版航次数据库：留有记录的反抗</h4>'+
    '<p class="story-stat-cohort"><strong>'+esc(census.dataset_label)+'</strong>：全部船旗有记录航次'+num(census.recorded_all_carriers_voyages)+'条，其中英国推定船旗'+num(census.recorded_british_flag_voyages)+'条；英旗非空反抗编码'+num(census.british_coded_resistance)+'条（船上起义'+num(census.british_coded_ship_insurrections)+'条；岸上袭船'+num(census.british_coded_shore_vessel_attacks)+'条）。</p>'+
    '<details class="story-stat-census"><summary>查看'+num(census.british_coded_resistance)+'条有记录的英国旗反抗航次</summary>'+
    '<table class="story-stat-table"><caption>2019版航次库 · 推定抵岸年份及船旗</caption><thead><tr><th scope="col">抵岸年份</th><th scope="col">登记船名</th><th scope="col">航次编号</th><th scope="col">抵抗类型</th><th scope="col">估计登船人数（IMP）</th><th scope="col">估计抵岸人数（IMP）</th></tr></thead><tbody>'+censusRows+'</tbody></table></details>'+
    '<p class="story-stat-note"><a href="'+esc(census.source_url)+'" target="_blank" rel="noopener noreferrer">官方2019版航次数据</a> · <a href="'+esc(census.codebook_url)+'" target="_blank" rel="noopener noreferrer">编码手册</a></p>':'';
  const sameSource=q.resistance_census_2019?.crossedition_2020;
  const sameSourceHtml=sameSource?
    '<p class="story-stat-note"><a href="'+esc(sameSource.source_url)+'" target="_blank" rel="noopener noreferrer">官方2020版SPSS数据</a></p>':'';
  const law=q.colonial_counter_resistance_law_1699;
  const lawHtml=law?
    '<h4>1699年牙买加：镇压逃亡与反抗被编入财政激励</h4><p class="story-stat-cohort">'+
    '殖民法规定追捕队指挥官每月'+num(law.monthly_commander_gbp)+'英镑、军士'+num(law.monthly_sergeant_gbp)+
    '英镑、其他人员各'+num(law.monthly_ordinary_shillings)+'先令，并允许依已有奴役法规取得掠获物。'+
    '<a href="'+esc(law.source_url)+'" target="_blank" rel="noopener noreferrer">1699年法令转录</a></p>'+
    '':'';
  return '<section class="story-statistics" aria-label="强制运输人口统计">'+
    '<h3>'+esc(q.title)+'</h3><p class="story-stat-measure">'+esc(String(q.measure||'').replace(/\s*[（(]不是[^）)]*[）)]/g,''))+'；'+esc(q.carrier)+'</p>'+
    '<table class="story-stat-table"><caption>'+esc(q.total.period)+'年 · 每25年登船人数估算</caption><thead><tr><th scope="col">时期</th><th scope="col">英船旗登船</th><th scope="col">全部船旗登船</th></tr></thead><tbody>'+carrierRows+
    '<tr class="story-stat-total"><th scope="row">'+esc(q.total.period)+'合计</th><td>'+num(q.total.embarked)+'</td><td>'+num(q.total.all_carriers_embarked)+'</td></tr></tbody></table>'+
    '<p class="story-stat-note"><a href="'+esc(q.source_url)+'" target="_blank" rel="noopener noreferrer">'+esc(q.source_label)+'</a></p>'+
    '<h4>皇家非洲公司航次样本</h4>'+cohort+second+costs+namedHtml+siteHtml+smaller+specificHtml+censusHtml+sameSourceHtml+lawHtml+'</section>';
 }
 // Optional 17C topic index: every entry is a real published atlas event.
 // This is a navigation aid, not a continuous occupation chronology.
 function storyChronologyHtml(article){
  const meta=storyMeta.get(article.id);
  if(!meta?.is_serial_topic)return '';
  const found=[],seen=new Set();
  for(const id of meta.event_ids||[]){
   const item=eventInMemory(id),y=Number(item?.year);
   if(!item||seen.has(id)||!Number.isInteger(y)||y<1600)continue;
   seen.add(id);found.push(item);
  }
  if(found.length<2)return '';
  found.sort((a,b)=>a.year-b.year||String(a.id).localeCompare(String(b.id)));
  const decades=new Map(),years=new Set();
  for(const item of found){
   const y=Number(item.year),d=Math.floor(y/10)*10;
   years.add(y);
   if(!decades.has(d))decades.set(d,new Map());
   const byYear=decades.get(d);
   if(!byYear.has(y))byYear.set(y,[]);
   byYear.get(y).push(item);
  }
  const markup=[...decades].map(([decade,byYear])=>
   '<section class="story-chronology-decade"><h4>'+decade+'年代</h4>'+
   [...byYear].map(([y,items])=>
    '<div class="story-chronology-year"><h5>'+y+'年 <small>'+items.length+'项</small></h5>'+
    '<div class="story-chronology-events">'+items.map(item=>
     '<button type="button" class="story-chronology-event" data-story-index-event="'+esc(item.id)+'" title="'+esc(item.name)+'">'+
     esc(eventHeadline(item))+'</button>').join('')+'</div></div>').join('')+
   '</section>').join('');
  return '<details class="story-chronology">'+
   '<summary>专题史事年表 · '+years.size+'个年份 / '+found.length+'项关联事件</summary>'+
   '<div class="story-chronology-scroll">'+markup+'</div></details>';
 }
 function storyGeographyHtml(article){
  // Optional short guide: no geometry or new event IDs are created here.
  const g=article.geography_guide;
  if(!g||g.schema!=='atlas-story-geography-guide-v1'||typeof g.summary!=='string'||!g.summary.trim()||!Array.isArray(g.places))return '';
  const allowed=new Set(storyMeta.get(article.id)?.event_ids||[]);
  const sourceIds=new Set((article.sources||[]).map(s=>s.id));
  const cited=keys=>Array.isArray(keys)&&keys.length>0&&keys.every(k=>sourceIds.has(k));
  if(!cited(g.source_keys))return '';
  const seen=new Set();
  const places=g.places.filter(p=>{
   if(!p||typeof p.event_id!=='string'||!allowed.has(p.event_id)||seen.has(p.event_id)||typeof p.label!=='string'||!p.label.trim()||typeof p.note!=='string'||!cited(p.source_keys))return false;
   seen.add(p.event_id);return true;
  }).slice(0,6);
  if(!places.length)return '';
  const rows=places.map(p=>{
   const e=eventInMemory(p.event_id);
   const content='<strong>'+esc(readerFriendly(p.label))+'</strong><small>'+esc(readerFriendly(p.note))+'</small>';
   return e&&Number.isFinite(e.lat)&&Number.isFinite(e.lng)&&Math.abs(e.lat)<=90&&Math.abs(e.lng)<=180?
    '<li><button type="button" class="story-geography-place" data-story-index-event="'+esc(p.event_id)+'" title="定位到'+esc(Number(e.year)===1496&&Number(e.visible_from)===1497?1497:e.year)+'年地图">'+content+'</button></li>':
    '<li class="story-geography-text">'+content+'</li>';
  }).join('');
  return '<section class="story-geography-guide" aria-label="地理导读"><h3>地理导读</h3><p>'+esc(readerFriendly(g.summary))+'</p><ul>'+rows+'</ul><p class="story-geography-hint">点击可定位地点查看对应年份的地图。</p></section>';
 }
 function storyHtml(article){
  // 17C predecessor links forward to the 18C successor ONLY in an explicit research preview.
  const oldStoryContinuation=article.id==='E6-T10-ACADIA'&&
   new URLSearchParams(window.location.search).get('review18c')==='1'&&
   storyMeta.has('E18-C07-ACADIA-DEPORTATION')?['E18-C07-ACADIA-DEPORTATION']:[];
  const eicStoryContinuation=article.id==='E6-T12'&&
   new URLSearchParams(window.location.search).get('review18c')==='1'&&
   storyMeta.has('E18-T14-T15-BENGAL-1756-1773')?['E18-T14-T15-BENGAL-1756-1773']:[];
  const mysoreEicContinuation=article.id==='E6-T12'&&
   new URLSearchParams(window.location.search).get('review18c')==='1'&&
   storyMeta.has('E18-T17-MYSORE-WARS-PARTITION-1767-1799')?['E18-T17-MYSORE-WARS-PARTITION-1767-1799']:[];
  const marathaEicContinuation=article.id==='E6-T12'&&
   new URLSearchParams(window.location.search).get('review18c')==='1'&&
   storyMeta.has('E18-T18-MARATHA-ROHILLA-AWADH-1773-1782')?['E18-T18-MARATHA-ROHILLA-AWADH-1773-1782']:[];
  const carnaticEicContinuation=article.id==='E6-T12'&&
   new URLSearchParams(window.location.search).get('review18c')==='1'&&
   storyMeta.has('E18-T19-CARNATIC-HYDERABAD-PALAYAKKARAR-1746-1799')?['E18-T19-CARNATIC-HYDERABAD-PALAYAKKARAR-1746-1799']:[];
  const manilaEicContinuation=article.id==='E6-T12'&&
   new URLSearchParams(window.location.search).get('review18c')==='1'&&
   storyMeta.has('E18-T22-MANILA-INVASION-SACK-RANSOM-1762-1764')?['E18-T22-MANILA-INVASION-SACK-RANSOM-1762-1764']:[];
  const capeIndigenousContinuation=article.id==='E6-T12'&&
   new URLSearchParams(window.location.search).get('review18c')==='1'&&
   storyMeta.has('E18-T25-CAPE-INVASION-KHOEKHOE-XHOSA-1795-1799')?['E18-T25-CAPE-INVASION-KHOEKHOE-XHOSA-1795-1799']:[];
  const westAfricanSlaveryContinuation=['E6-T13','E6-T17-AFRICAN-FORTS','E6-T11-VOYAGES'].includes(article.id)&&
   new URLSearchParams(window.location.search).get('review18c')==='1'&&
   storyMeta.has('E18-T26-WEST-AFRICA-SLAVE-FORTS-1727-1792')?['E18-T26-WEST-AFRICA-SLAVE-FORTS-1727-1792']:[];
  const sierraLeoneContinuation=['E6-T13','E6-T17-AFRICAN-FORTS','E6-T11-VOYAGES'].includes(article.id)&&
   new URLSearchParams(window.location.search).get('review18c')==='1'&&
   storyMeta.has('E18-T27-SIERRA-LEONE-BUNCE-BLACK-SETTLERS-1728-1799')?['E18-T27-SIERRA-LEONE-BUNCE-BLACK-SETTLERS-1728-1799']:[];
  const indianFiscalContinuation=article.id==='E6-T12'&&
    new URLSearchParams(window.location.search).get('review18c')==='1'&&
    storyMeta.has('E18-T21-EIC-OPIUM-SALT-FAMINE-1761-1799')?['E18-T21-EIC-OPIUM-SALT-FAMINE-1761-1799']:[];
  const ceylonColonialContinuation=article.id==='E6-T12'&&
    new URLSearchParams(window.location.search).get('review18c')==='1'&&
    storyMeta.has('E18-T24-CEYLON-COASTAL-INVASION-KANDY-RESISTANCE-1791-1797')?['E18-T24-CEYLON-COASTAL-INVASION-KANDY-RESISTANCE-1791-1797']:[];
  const frontierArchiveContinuation=article.id==='E18-T34-T35-AUSTRALIA-FIRST-FLEET-1717-1799'&&
    new URLSearchParams(window.location.search).get('review18c')==='1'&&
    storyMeta.has('E18-T35-ABORIGINAL-FRONTIER-MASSACRE-1788-1799')?['E18-T35-ABORIGINAL-FRONTIER-MASSACRE-1788-1799']:[];
  const garifunaContinuation=article.id==='E6-T08'&&
   new URLSearchParams(window.location.search).get('review18c')==='1'&&
   storyMeta.has('E18-T05-GARIFUNA-STVINCENT-WAR-DEPORTATION-1763-1797')?['E18-T05-GARIFUNA-STVINCENT-WAR-DEPORTATION-1763-1797']:[];
  const fedonRebellionContinuation=article.id==='E18-T05-GARIFUNA-STVINCENT-WAR-DEPORTATION-1763-1797'&&
   new URLSearchParams(window.location.search).get('review18c')==='1'&&
   storyMeta.has('E18-T06-FEDON-GRENADA-HAITI-BRITISH-REPRESSION-1789-1798')?['E18-T06-FEDON-GRENADA-HAITI-BRITISH-REPRESSION-1789-1798']:[];
  const jamaicaStoryContinuation=article.id==='E6-T08'&&
   new URLSearchParams(window.location.search).get('review18c')==='1'&&
   storyMeta.has('E18-T03-T04-JAMAICA-MAROONS-1718-1799')?['E18-T03-T04-JAMAICA-MAROONS-1718-1799']:[];
  const atlanticContinuation=article.id==='E6-T11-VOYAGES'&&
   new URLSearchParams(window.location.search).get('review18c')==='1'&&
   storyMeta.has('E18-T01-T02-ATLANTIC-ZONG-1711-1799')?['E18-T01-T02-ATLANTIC-ZONG-1711-1799']:[];
  const irelandContinuation=['E6-T03-LAND-1642-1698','E6-T03-WILLIAMITE-WAR'].includes(article.id)&&
    new URLSearchParams(window.location.search).get('review18c')==='1'&&
    storyMeta.has('E18-T29-T30-IRELAND-PENAL-REBELLION-1704-1799')?['E18-T29-T30-IRELAND-PENAL-REBELLION-1704-1799']:[];
  const scotlandContinuation=['E6-T04-DARIEN','E6-T04-CONQUEST','E6-T04-GLENCOE'].includes(article.id)&&
   new URLSearchParams(window.location.search).get('review18c')==='1'&&
   storyMeta.has('E18-T31-T32-SCOTLAND-UNION-CULLODEN-1700-1799')?['E18-T31-T32-SCOTLAND-UNION-CULLODEN-1700-1799']:[];
  const virginiaNewYorkSlaveContinuation=['E6-T05','E6-T09-NY','E6-T09-CAR'].includes(article.id)&&
   new URLSearchParams(window.location.search).get('review18c')==='1'&&
   storyMeta.has('E18-T11-VIRGINIA-NEWYORK-STONO-SLAVERY-1702-1741')?['E18-T11-VIRGINIA-NEWYORK-STONO-SLAVERY-1702-1741']:[];
  const carolinaTuscaroraContinuation=['E6-T09-CAR','E18-T11-VIRGINIA-NEWYORK-STONO-SLAVERY-1702-1741'].includes(article.id)&&
   new URLSearchParams(window.location.search).get('review18c')==='1'&&
   storyMeta.has('E18-T09-TUSCARORA-YAMASEE-INDIGENOUS-CAPTIVITY-1702-1732')?['E18-T09-TUSCARORA-YAMASEE-INDIGENOUS-CAPTIVITY-1702-1732']:[];
  const sevenYearsContinuation=['E6-T10-ACADIA','E18-C07-ACADIA-DEPORTATION','E18-T09-TUSCARORA-YAMASEE-INDIGENOUS-CAPTIVITY-1702-1732'].includes(article.id)&&
   new URLSearchParams(window.location.search).get('review18c')==='1'&&
   storyMeta.has('E18-T08-SEVEN-YEARS-CHEROKEE-PONTIAC-PAXTON-1740-1775')?['E18-T08-SEVEN-YEARS-CHEROKEE-PONTIAC-PAXTON-1740-1775']:[];
  const lenapePurchaseContinuation=['E18-T08-SEVEN-YEARS-CHEROKEE-PONTIAC-PAXTON-1740-1775'].includes(article.id)&&
   new URLSearchParams(window.location.search).get('review18c')==='1'&&
   storyMeta.has('E18-T10-WALKING-PURCHASE-LENAPE-LANCASTER-EASTON-1734-1762')?['E18-T10-WALKING-PURCHASE-LENAPE-LANCASTER-EASTON-1734-1762']:[];
  const revolution24Continuation=['E18-T08-SEVEN-YEARS-CHEROKEE-PONTIAC-PAXTON-1740-1775','E18-T11-VIRGINIA-NEWYORK-STONO-SLAVERY-1702-1741'].includes(article.id)&&
   new URLSearchParams(window.location.search).get('review18c')==='1'&&
   storyMeta.has('E18-T12-REVOLUTION-PRISON-SHIPS-BLACK-FREEDOM-1764-1796')?['E18-T12-REVOLUTION-PRISON-SHIPS-BLACK-FREEDOM-1764-1796']:[];
  const hudsonBay25Continuation=['E18-T12-REVOLUTION-PRISON-SHIPS-BLACK-FREEDOM-1764-1796'].includes(article.id)&&
   new URLSearchParams(window.location.search).get('review18c')==='1'&&
   storyMeta.has('E18-T13-HBC-NEWFOUNDLAND-BEOTHUK-DENE-CREE-1700-1792')?['E18-T13-HBC-NEWFOUNDLAND-BEOTHUK-DENE-CREE-1700-1792']:[];
  const bengalFamine26Continuation=['E18-T14-T15-BENGAL-1756-1773'].includes(article.id)&&
   new URLSearchParams(window.location.search).get('review18c')==='1'&&
   storyMeta.has('E18-T15-BENGAL-FAMINE-TAX-PEASANT-PETITIONS-1770-1772')?['E18-T15-BENGAL-FAMINE-TAX-PEASANT-PETITIONS-1770-1772']:[];
  const bengalLand27Continuation=['E18-T15-BENGAL-FAMINE-TAX-PEASANT-PETITIONS-1770-1772'].includes(article.id)&&
    new URLSearchParams(window.location.search).get('review18c')==='1'&&
    storyMeta.has('E18-T16-BENGAL-PERMANENT-SETTLEMENT-ADIVASI-PAIK-1760-1799')?['E18-T16-BENGAL-PERMANENT-SETTLEMENT-ADIVASI-PAIK-1760-1799']:[];
  const eicParliament28Continuation=['E18-T16-BENGAL-PERMANENT-SETTLEMENT-ADIVASI-PAIK-1760-1799'].includes(article.id)&&
   new URLSearchParams(window.location.search).get('review18c')==='1'&&
   storyMeta.has('E18-T20-EIC-PARLIAMENT-LOAN-MONOPOLY-1702-1793')?['E18-T20-EIC-PARLIAMENT-LOAN-MONOPOLY-1702-1793']:[];
  const penangT23Continuation=['E18-T20-EIC-PARLIAMENT-LOAN-MONOPOLY-1702-1793'].includes(article.id)&&
    new URLSearchParams(window.location.search).get('review18c')==='1'&&
    storyMeta.has('E18-T23-EIC-PENANG-KEDAH-ANDAMAN-AMBON-BANDA-1768-1796')?['E18-T23-EIC-PENANG-KEDAH-ANDAMAN-AMBON-BANDA-1768-1796']:[];
  const t28HavanaMaltaContinuation=['E18-T23-EIC-PENANG-KEDAH-ANDAMAN-AMBON-BANDA-1768-1796'].includes(article.id)&&
   new URLSearchParams(window.location.search).get('review18c')==='1'&&
   storyMeta.has('E18-T28-HAVANA-EGMONT-MALTA-1762-1799')?['E18-T28-HAVANA-EGMONT-MALTA-1762-1799']:[];
  const t33ScottishFreedomContinuation=['E18-T28-HAVANA-EGMONT-MALTA-1762-1799'].includes(article.id)&&
   new URLSearchParams(window.location.search).get('review18c')==='1'&&
   storyMeta.has('E18-T33-SCOTLAND-ENSLAVEMENT-CAPITAL-FREEDOM-1707-1792')?['E18-T33-SCOTLAND-ENSLAVEMENT-CAPITAL-FREEDOM-1707-1792']:[];
  const r33Dossiers=['E18-T33-SCOTLAND-ENSLAVEMENT-CAPITAL-FREEDOM-1707-1792'].includes(article.id)&&
   new URLSearchParams(window.location.search).get('review18c')==='1'?
   ["E18-R33-AWADH-BAHU-BEGAM-1765-1783","E18-R33-OLD-CALABAR-ROBIN-JOHNS-1766-1790","E18-R33-MIKMAQ-PEACE-TREATIES-1761"].filter(id=>storyMeta.has(id)):[];
  const bencoolenContinuation=article.id==='E6-T12'&&storyMeta.has('E18-E15-BENCOOLEN-1704-1723')?
   ['E18-E15-BENCOOLEN-1704-1723']:[];
  const islandsContinuation=article.id==='E6-T16-ATLANTIC-ISLANDS'&&storyMeta.has('E18-A22-BERMUDA-BAHAMAS-1718-1796')?
   ['E18-A22-BERMUDA-BAHAMAS-1718-1796']:[];
  const barbadosContinuation=article.id==='E6-T07-BARBADOS'?['E18-A06-BARBADOS-SUGAR-LAW-1701-1785']:[];
  const relatedStories=[...(article.related_story_ids||[]),...oldStoryContinuation,...islandsContinuation,...barbadosContinuation,
    ...eicStoryContinuation,...mysoreEicContinuation,...marathaEicContinuation,...carnaticEicContinuation,...manilaEicContinuation,...capeIndigenousContinuation,...westAfricanSlaveryContinuation,...sierraLeoneContinuation,...indianFiscalContinuation,...ceylonColonialContinuation,...frontierArchiveContinuation,...garifunaContinuation,...fedonRebellionContinuation,...virginiaNewYorkSlaveContinuation,...carolinaTuscaroraContinuation,...sevenYearsContinuation,...lenapePurchaseContinuation,...revolution24Continuation,...hudsonBay25Continuation,...bengalFamine26Continuation,...bengalLand27Continuation,...eicParliament28Continuation,...penangT23Continuation,...t28HavanaMaltaContinuation,...t33ScottishFreedomContinuation,...r33Dossiers,...jamaicaStoryContinuation,...atlanticContinuation,...irelandContinuation,...scotlandContinuation,...bencoolenContinuation].map(id=>storyMeta.get(id)).filter(Boolean)
   .map(meta=>'<button type="button" class="major-story-enter" data-story-open="'+esc(meta.id)+'" data-story-source="'+esc(sourceEventId||'')+'"><span>'+esc(window.AtlasReaderCopy.publicTitle(storyHeadline(meta)))+'</span><span aria-hidden="true">›</span></button>')
   .join('');
  const relatedMarkup=relatedStories?'<section class="major-story-entry" aria-label="延伸阅读"><span class="major-story-eyebrow">相关重大历史专题</span>'+relatedStories+'</section>':'';
  return '<article class="major-story-article" data-story-id="'+esc(article.id)+'">'+
    '<header class="major-story-header"><button type="button" class="story-back" data-story-return="1">← 返回原事件</button>'+ 
    '<div class="dossier-kicker">重大历史专题 · '+esc(article.region)+'</div>'+
    '<h2>'+esc(window.AtlasReaderCopy.publicTitle(storyHeadline(article)))+'</h2>'+
    (storyHeadline(article)!==article.title?'<details class="atlas-complete-title"><summary>完整专题题名</summary><p>'+esc(window.AtlasReaderCopy.publicTitle(article.title))+'</p></details>':'')+
    '<p class="story-subtitle">'+esc(readerFriendly(article.subtitle))+'</p>'+
    '<p class="story-lead">'+esc(readerFriendly(article.lead))+'</p><p class="story-navigation-status" role="status" hidden></p></header>'+
    storyGeographyHtml(article)+relatedMarkup+storyChronologyHtml(article)+quantitativeHistoryHtml(article)+
    '<div class="story-body">'+article.sections.map(sec=>
     '<section class="story-section" id="story-section-'+esc(sec.id)+'"><h3 title="'+esc(window.AtlasReaderCopy.label(sec.heading))+'">'+esc(sectionHeadline(sec.heading))+'</h3>'+
      sec.paragraphs.map(p=>readerFriendly(p)).filter(Boolean).map(p=>'<p>'+renderInline(p)+'</p>').join('')+sectionRouteMarkup(article,sec)+
     '</section>').join('')+'</div>'+
    '<details class="story-sources"><summary>参考资料 · '+article.sources.length+'项 <span aria-hidden="true">▾</span></summary>'+


    '<div class="source-list">'+article.sources.map(s=>'<a class="source-link" href="'+esc(s.url)+'" target="_blank" rel="noopener noreferrer">'+esc(s.label)+' ↗</a>'+
      '').join('')+'</div>'+
    '</details>'+
    '<footer class="story-footer"><button type="button" class="story-back" data-story-return="1">← 返回原事件</button></footer>'+ 
   '</article>';
 }
 async function openStory(id,restore,originId,keyboard=false,resume=null,fromRoute=null){
  cancelPendingClick();
  const meta=storyMeta.get(id);if(!meta)return;
  if(fromRoute&&!publicRouteLink(fromRoute.id,fromRoute.year,id,fromRoute.section))return;
  window.atlasStoryBridge?.pause?.();
  if(!restore){
   if(activeStoryShare?.story!==id)clearStoryShare();
   routeOrigin=fromRoute;clearRouteAddress();
   // Anchor the return path to the exact child from which this article opened.
   // The selected map event can change as the reader explores links and years.
   const current=originId||window.atlasStoryBridge?.selectedEventId?.()||null;
   const metaEventIds=meta.event_ids||[];
   sourceEventId=current&&eventInMemory(current)?current:
     metaEventIds.find(eventId=>eventInMemory(eventId))||null;
   // Keep the first entry frame through related reading and child archives.
   if(!activeBody()?.querySelector('.major-story-article')||sourceMapOrigin?.eventId!==sourceEventId)
    sourceMapOrigin=window.atlasStoryBridge?.captureReaderOrigin?.(eventInMemory(sourceEventId))||null;
   readingScroll=0;
   chronologyExpanded=false;chronologyScroll=0;readingAnchor=null;readingSection=null;
   if(resume){
    readingScroll=resume.scroll;readingSection=resume.section;
    chronologyExpanded=resume.chronologyExpanded;chronologyScroll=resume.chronologyScroll;
   }
  }
  closePreview();
  returnStoryId=null;returnEventId=null;returnRouteId=null;lastStoryId=id;
  document.getElementById('workspace').classList.add('story-reading');
  window.atlasStoryBridge?.clearSelection?.();
  const container=activeBody();
  container.innerHTML='<p class="loading">正在打开历史专题……</p>';
  window.atlasStoryBridge?.showDossier?.();
  // Keep a stable focus target during asynchronous article loading.
  if(keyboard)focusKeyboardReader(container);
  const serial=++requestSerial,loading=container.firstElementChild;
  const stillCurrent=()=>serial===requestSerial&&loading?.isConnected&&container.firstElementChild===loading;
  try{
   let story=storyCache.get(id);
   if(!story){const res=await fetch(meta.file,{cache:'no-store'});if(!res.ok)throw new Error('article not available');story=await res.json();if(story.id!==id)throw new Error('article identifier mismatch');storyCache.set(id,story);}
   if(resume||fromRoute||(restore&&readingAnchor?.kind==='data-long-route-jump')){
    // The existing desktop grid changes width during dossier opening. Wait for
    // its finite transition before measuring the restored section.
    container.getBoundingClientRect();
    const animations=document.getElementById('workspace').getAnimations?.()||[];
    await Promise.allSettled(animations.filter(a=>a.transitionProperty==='grid-template-columns').map(a=>a.finished));
   }
   if(!stillCurrent())return;
   const ownsKeyboardFocus=keyboard&&document.activeElement===container;
   container.innerHTML=storyHtml(story);
   if(routeOrigin)container.querySelectorAll('[data-story-return]').forEach(n=>n.textContent='← 返回原航线档案');
   installStoryShare(container,id,restore);
   if(restore||resume){
    const chronology=container.querySelector('.major-story-article .story-chronology');
    if(chronology)chronology.open=chronologyExpanded;
    const scroll=chronology?.querySelector('.story-chronology-scroll');
    if(scroll)scroll.scrollTop=chronologyScroll;
   }
   container.scrollTop=restore||resume?readingScroll:0;
   if(resume||(restore&&readingAnchor?.kind==='data-long-route-jump'))restoreReadingSection(container);
   if(!restore&&!resume&&routeOrigin){
    const section=document.getElementById('story-section-'+routeOrigin.section);
    if(section&&container.contains(section)){
     const rect=section.getBoundingClientRect(),top=container.getBoundingClientRect().top+container.clientTop;
     container.scrollTop+=rect.top-top;
     if(keyboard)focusKeyboardReader(section.querySelector('h3'));
    }
   }
   if(restore&&readingAnchor){
    const saved=readingAnchor;
    const matches=Array.from(container.querySelectorAll('['+saved.kind+']')).filter(n=>n.getAttribute(saved.kind)===saved.id);
    matches[saved.index]?.focus({preventScroll:true});
    if(ownsKeyboardFocus&&document.activeElement===container)focusKeyboardReader(container.querySelector('.major-story-header h2'));
   }else if(ownsKeyboardFocus&&(!routeOrigin||resume||restore))focusKeyboardReader(container.querySelector('.major-story-header h2'));
  }catch(err){
   if(!stillCurrent())return;
   container.innerHTML='<p>历史专题暂时无法读取，请稍后再试。</p><button class="story-back" type="button" data-story-return="1">← 返回原事件</button>';
   if(keyboard&&document.activeElement===container)focusKeyboardReader(container.querySelector('[data-story-return]'));
  }
 }
 // Inline article links are deliberate navigation requests; a future event
 // advances the timeline to its own year without disclosing unsourced geography.
 function showNavigationStatus(message=''){
  const node=activeBody()?.querySelector('.story-navigation-status');
  if(node){node.hidden=!message;node.textContent=message;}
 }
 function onPanelHidden(){cancelPendingClick();closePreview();}
 function onYearChanged(){onPanelHidden();removeInlineEventAction();showNavigationStatus();}
 function navigateToEventYear(item){
  const bridge=window.atlasStoryBridge;
  if(!bridge||!item||item.year==null||!Number.isInteger(Number(item.year)))return false;
  bridge.pause?.();
  // The explicitly registered 1496 prehistory appears in the first 1497 map frame.
  const historicalYear=Number(item.year);
  const desired=historicalYear===1496&&Number(item.visible_from)===1497?1497:historicalYear;
  if(desired!==bridge.currentYear()||!bridge.activeHasEvent(item.id)){
   bridge.clearSelectedEventYear();
   bridge.setYear(desired);
  }
  return bridge.activeHasEvent(item.id)&&bridge.currentYear()===desired;
 }
 function prepareStoryNavigation(item,anchor){
  cancelPendingClick();closePreview();removeInlineEventAction();showNavigationStatus();
  if(navigateToEventYear(item))return true;
  const message='该事件暂未能跳转，请检查对应年份是否已加载。';
  showNavigationStatus(message);
  if(anchor?.isConnected){const note=document.createElement('span');note.className='story-inline-action story-navigation-error';note.setAttribute('role','status');note.textContent=message;anchor.insertAdjacentElement('afterend',note);}
  return false;
 }
 function focusStoryEvent(item,anchor){
  if(!prepareStoryNavigation(item,anchor))return;
  readingScroll=activeBody().scrollTop;
  if(!Number.isFinite(item.lat)||!Number.isFinite(item.lng)||Math.abs(item.lat)>90||Math.abs(item.lng)>180){
   showUnlocatedPreview(item,anchor);
   return;
  }
  closePreview();
  window.atlasStoryBridge.focusEvent(item,{keepDossier:true});
  showInlineEventAction(item,anchor);
 }
 function doubleOpen(item){
  const anchor=arguments[1],keyboard=arguments[2]===true;
  const originalLink=preview?.contains(anchor)?previewAnchor:
   anchor?.matches?.('[data-story-open-event]')?anchor.previousElementSibling:anchor;
  if(!prepareStoryNavigation(item,originalLink))return;
  captureReadingPosition(activeBody());
  // Distinguish repeated appearances of the same event in the guide and prose.
  const original=originalLink;
  const kind=original?.hasAttribute?.('data-story-index-event')?'data-story-index-event':'data-story-event';
  const same=Array.from(activeBody().querySelectorAll('['+kind+']')).filter(n=>n.getAttribute(kind)===item.id);
  readingAnchor=original&&same.includes(original)?{kind,id:item.id,index:same.indexOf(original)}:null;
  returnStoryId=lastStoryId;returnEventId=item.id;
  window.atlasStoryBridge.openEvent(item);
  if(keyboard){
   activeBody().scrollTop=0;
   focusKeyboardReader(activeBody().querySelector('[data-story-back]')||activeBody().querySelector('h2'));
  }
 }
 async function returnToOrigin(){
  const keyboard=arguments[0]===true;
  const returningStoryId=lastStoryId;
  if(routeOrigin){
   const origin=routeOrigin;
   if(!window.atlasStoryBridge?.focusLongRoute?.(origin.id,origin.year,origin)){showNavigationStatus('原航线的对应年份尚未加载。');return;}
   if(keyboard)focusKeyboardReader(activeBody().querySelector('h2'));
   return;
  }
  const meta=storyMeta.get(returningStoryId);
  const fallbackId=(meta?.event_ids||[]).find(id=>eventInMemory(id));
  const item=eventInMemory(sourceEventId)||eventInMemory(fallbackId);
  // On a narrow reader, explicit return means the map frame at entry.
  // Temporary map peeks and inline navigation continue to use the current frame.
  const origin=sourceMapOrigin;
  if(origin){
   cancelPendingClick();closePreview();removeInlineEventAction();showNavigationStatus();
   if(window.atlasStoryBridge?.restoreReaderOrigin?.(item,origin)){
    sourceMapOrigin=null;returnStoryId=null;returnEventId=null;return;
   }
  }
  // Keep the article visible on failure; use the same exact-year gate as all event links.
  if(!prepareStoryNavigation(item))return;
  returnStoryId=null;returnEventId=null;
  window.atlasStoryBridge.openEvent(item);
  if(keyboard){
   const body=activeBody(),entry=Array.from(body.querySelectorAll('[data-story-open]')).find(n=>n.dataset.storyOpen===returningStoryId&&n.dataset.storySource===item.id);
   body.scrollTop=0;
   focusKeyboardReader(entry||body.querySelector('h2'));
  }
 }
 document.addEventListener('click',function(e){
  const el=e.target.closest('[data-story-open],[data-story-event],[data-story-index-event],[data-story-back],[data-story-return],[data-story-preview-close],[data-story-open-event],[data-long-route-story],[data-long-route-jump]');
  if(!el){
   cancelPendingClick();
   if(preview&&!e.target.closest('.story-event-preview'))closePreview();
   return;
  }
  if(el.hasAttribute('data-story-preview-close')){closePreview(true);return;}
  const keyboard=desktopKeyboardActivation(e);
  if(el.hasAttribute('data-long-route-jump')){jumpLongRoute(el,keyboard);return;}
  if(el.hasAttribute('data-long-route-story')){
   const bridge=window.atlasStoryBridge,route=el.dataset.longRouteId,story=el.dataset.longRouteStory,section=el.dataset.longRouteSection,year=bridge?.currentYear?.();
   if(publicRouteLink(route,year,story,section))openStory(story,false,null,keyboard,null,{...bridge.captureLongRouteOrigin(route),id:route,year,section});
   return;
  }
  if(el.hasAttribute('data-story-open-event')){doubleOpen(eventInMemory(el.dataset.storyOpenEvent),el,keyboard);return;}
  if(el.hasAttribute('data-story-open')){openStory(el.dataset.storyOpen,false,el.dataset.storySource,keyboard);return;}
  if(el.hasAttribute('data-story-back')){openStory(returnStoryId||lastStoryId,true,undefined,keyboard);return;}
  if(el.hasAttribute('data-story-return')){returnToOrigin(keyboard);return;}
  if(el.hasAttribute('data-story-event')||el.hasAttribute('data-story-index-event')){
   cancelPendingClick();
   if(e.detail>1)return;
   const id=el.dataset.storyEvent||el.dataset.storyIndexEvent,anchor=el;
   if(e.detail===0){focusStoryEvent(eventInMemory(id),anchor);if(keyboard&&preview)focusKeyboardReader(preview.querySelector('[data-story-open-event]'));return;}
   clickTimer=setTimeout(function(){clickTimer=null;if(anchor.isConnected&&activeBody().contains(anchor)&&!document.getElementById('workspace').classList.contains('dossier-collapsed'))focusStoryEvent(eventInMemory(id),anchor);},285);
  }
 });
 document.addEventListener('keydown',function(e){if(e.key==='Escape'){cancelPendingClick();closePreview();}});
 // A queued scroll notification from positioning the anchor is not a new reader scroll.
 activeBody().addEventListener('scroll',()=>{if(preview&&activeBody().scrollTop!==previewScroll)closePreview();},{passive:true});
 window.addEventListener('pagehide',saveTabReadingPosition);
 window.addEventListener('pageshow',event=>{
  if(event.persisted)try{window.sessionStorage.removeItem(READING_RESUME_KEY);}catch(_error){}
 });
 document.addEventListener('dblclick',function(e){
  const el=e.target.closest('[data-story-event],[data-story-index-event]');
  if(!el)return;
  e.preventDefault();
  cancelPendingClick();
  doubleOpen(eventInMemory(el.dataset.storyEvent||el.dataset.storyIndexEvent),el);
 });
 async function init(){
  try{
   const res=await fetch(manifestUrl,{cache:'no-store'});if(!res.ok)throw new Error('missing story manifest');
   const index=await res.json();
   function registerStory(story,shareable=false){
    if(!story||typeof story.id!=='string'||typeof story.file!=='string'||storyMeta.has(story.id))return;
    storyMeta.set(story.id,story);
    if(shareable)publicShareStories.add(story.id);
    for(const id of story.event_ids||[]){
     if(typeof id!=='string')continue;
     const choices=storyByEvent.get(id)||[];
     if(!choices.includes(story.id))choices.push(story.id);
     storyByEvent.set(id,choices);
    }
   }
   for(const story of index.stories||[])registerStory(story,story?.status==='published'||story?.status==='pilot');
   const review=new URLSearchParams(window.location.search);
   const review19c=review.get('review19c')==='1';
   const allowModernPreview=review.get('review18c')!=='1'||review19c;
   // Long-running histories are keyed by one stable parent ID rather than one
   // new article every ten years. The existing decade/year atlas stays intact.
   // The independent serial manifest is OPTIONAL; research records never render.
   try{
    const serialRes=await fetch('data/stories/serial/index.json',{cache:'no-store'});
    if(serialRes.ok){
     const serial=await serialRes.json();
     if(serial.schema==='atlas-serial-stories-v1'){
      for(const topic of serial.topics||[]){
       const published=topic.status==='published'&&topic.publication_review==='approved';
       const publicPreview=topic.public_preview===true&&typeof topic.id==='string'&&topic.id.startsWith('E20-')&&topic.status==='editorial_review'&&topic.publication_review==='not_submitted';
       const chapterReview=allowModernPreview&&(topic.review_entry_required!==true||review.get('review20c')==='1')&&(window.AtlasChapterNarratives?.previewDecades?.includes(topic.review_chapter_start)||(review19c&&[1800,1810].includes(topic.review_chapter_start)))&&topic.status==='editorial_review'&&
        topic.publication_review==='not_submitted';
       if(!published&&!chapterReview&&!publicPreview)continue;
       if(typeof topic.id!=='string'||!/^[A-Za-z0-9-]+$/.test(topic.id))continue;
       if(typeof topic.article_file!=='string'||!topic.article_file.startsWith('data/stories/serial/')||
          !/^[a-z0-9-]+[.]json$/.test(topic.article_file.slice('data/stories/serial/'.length)))continue;
       if(!Array.isArray(topic.event_ids))continue;
       registerStory({
        id:topic.id,title:topic.title,file:topic.article_file,
        origin_year:topic.origin_year,region:topic.region||'',event_ids:topic.event_ids,
        period:topic.period||String(topic.origin_year||'')+'年起',
        is_serial_topic:true,public_preview:publicPreview
       },published&&!topic.public_preview&&Number(topic.origin_year)<=1999);
      }
     }
    }
   }catch(_serialError){ /* No published long story yet; old articles remain available. */ }
   // The two predecessor stories remain reachable from the public opening chapters.
   const review18c=review.get('review18c')==='1'||review19c;
   try{
     const response=await fetch('data/stories/serial/preview-18c-index.json',{cache:'no-store'});
     if(response.ok){
      const draft=await response.json();
      if(draft.schema==='atlas-18c-story-review-index-v1'&&
         draft.editorial_status==='research_preview_not_published'&&
         Array.isArray(draft.stories)&&
         draft.stories.every(t=>t.status==='research_preview'&&t.publication_review==='not_submitted'&&
          /^E18-[A-Z0-9-]+$/.test(t.id)&&/^data\/stories\/serial\/[a-z0-9-]+\.json$/.test(t.file)&&
          Array.isArray(t.event_ids)&&t.event_ids.length))
       for(const item of draft.stories){
        if((item.preview_18c_only?review.get('review18c')==='1':review18c)||/^E18-T(?:24|25)-/.test(item.id))
         registerStory({...item,is_serial_topic:true});
       }
     }
   }catch(_previewError){ /* The 19C articles still load if predecessor data is unavailable. */ }
   // An event may already be open while the optional manifest is loading.
   const current=window.atlasStoryBridge?.selectedEventId?.();
   const currentEvent=eventInMemory(current);
   if(current&&activeBody()?.querySelector('[data-locate-event]')?.dataset.locateEvent===current&&storyByEvent.has(current)&&Number(currentEvent?.year)<1800&&currentEvent?.show_dossier_sources!==true)
    activeBody()?.querySelector('.source-details')?.remove();
   // A route dossier can be restored before the asynchronous story registry is ready.
   const route=window.atlasStoryBridge?.longRoute?.(window.atlasStoryBridge?.selectedEventId?.(),window.atlasStoryBridge?.currentYear?.());
   if(route&&!activeBody()?.querySelector('[data-long-route-links]')){
    const markup=longRouteDossierMarkup(route,'route');
    if(markup)activeBody()?.querySelector('h2')?.insertAdjacentHTML('afterend',markup);
   }
   // An archive may already be open while the optional manifest is loading.
   if(window.atlasStoryBridge?.selectedEventId?.()){
    const record=eventInMemory(window.atlasStoryBridge.selectedEventId()),body=activeBody();
    if(record&&body?.querySelector('[data-locate-event]')?.dataset.locateEvent===record.id&&!body.querySelector('.major-story-entry')){
     const markup=linkMarkupForEvent(record,'event');
     const p=body.querySelector('h2+p');
     if(markup&&p)p.insertAdjacentHTML('afterend',markup);
    }
   }
  }catch(err){ /* Reading library is optional; the entire original atlas keeps working. */ }
 }
 window.HistoryStories={eventLinkMarkup:linkMarkupForEvent,longRouteDossierMarkup,isLinkedEvent:isLinkedEvent,onEventOpened:(item,typ)=>{onEventOpened(item,typ);if(!returnStoryId){clearStoryShare();installRouteAddress(item,typ);}},onReset:()=>{onReset();clearStoryShare();clearRouteAddress();},onPanelHidden:onPanelHidden,onYearChanged:onYearChanged,onLR02YearChanged,openStory:openStory};
 init().then(restoreSharedStory).catch(()=>{});
})();
