/* Long-running colonial routes: no historical records are synthesized here. */
(function(root,factory){
 const api=factory();
 if(typeof module==='object'&&module.exports)module.exports=api;
 else root.AtlasLongRoutes=api;
})(typeof globalThis!=='undefined'?globalThis:this,function(){
 'use strict';
 const schema='atlas-long-running-routes-v1';
 const text=v=>typeof v==='string'&&v.trim().length>0;
 const id=v=>typeof v==='string'&&/^[A-Za-z0-9-]{1,180}$/.test(v);
 const yr=y=>Number.isInteger(y)&&y>=1497&&y<=1999;
 const point=p=>Array.isArray(p)&&p.length===2&&p.every(Number.isFinite)&&Math.abs(p[0])<85.05112878&&Math.abs(p[1])<=180;
 const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 const uniq=a=>Array.isArray(a)&&new Set(a).size===a.length;
 const check=(ok,message)=>{if(!ok)throw new Error('Long route contract: '+message);};
 const exactYear=(r,y)=>yr(y)&&r?.valid_years?.includes(y)===true;
 // Operating periods are independently sourced display windows, not evidence years.
 // Absence of a period is unresolved, not a claim of inactivity.
 const periodAt=(r,y)=>yr(y)?r?.operating_periods?.find(p=>p.start_year<=y&&y<=p.end_year)||null:null;
 const visibleYear=(r,y)=>exactYear(r,y)||!!periodAt(r,y);
 function routeAt(r,y){
  if(!visibleYear(r,y))return null;
  if(!r.operating_periods)return r;
  const p=periodAt(r,y),recorded=exactYear(r,y);
  // A dated display projection never modifies the archived evidence arrays.
  return {...r,...(p?.geometry||{}),_operating_period:p,_display_year:y,
   date_label:y+'年 · '+(recorded?'有记录的年份':'经营时期'),
   note:p?p.narrative:'该年保存有实际运输记录；相应经营时期仍待复核。'};
 }
 function currentEvidence(r,y){
  return (r?.annual_records||r?.observations||[]).filter(o=>o.year===y);
 }
 // Alternative evidence for recurring directional shipping without individual hull names.
 // Exact observation years remain the only evidence keys; operating periods do not expand them.
 const annualEvidenceKind='annual_directional_records';
 const keys=(o,allowed)=>o&&typeof o==='object'&&!Array.isArray(o)&&Object.keys(o).length===allowed.length&&Object.keys(o).every(k=>allowed.includes(k));
 const geographicScope=g=>keys(g,['name','scope'])&&text(g.name)&&['port','island','region'].includes(g.scope);
 function validateAnnualEvidence(r,name){
  check(Array.isArray(r.observations)&&r.observations.length===0,'annual evidence must not contain vessel observations '+name);
  check(Array.isArray(r.endpoint_geography)&&r.endpoint_geography.length===2&&r.endpoint_geography.every((g,i)=>keys(g,['name','scope','label','coords'])&&geographicScope({name:g.name,scope:g.scope})&&g.label===r.endpoint_labels[i]&&eq(g.coords,r.coords[i]))&&r.endpoint_geography[0].name!==r.endpoint_geography[1].name,'annual route endpoint geography '+name);
  const endpoints=r.endpoint_geography.map(g=>({name:g.name,scope:g.scope}));
  const seen=new Set();
  check(Array.isArray(r.annual_records)&&r.annual_records.length>=2,'annual records '+name);
  for(const o of r.annual_records){
   check(keys(o,['year','kind','source_id','locator','endpoints','value','unit'])&&exactYear(r,o.year)&&r.source_ids.includes(o.source_id)&&text(o.locator)&&new RegExp('(^|[^0-9])'+o.year+'([^0-9]|$)').test(o.locator),'annual record year and source '+name);
   check(Array.isArray(o.endpoints)&&o.endpoints.length===2&&o.endpoints.every((g,i)=>geographicScope(g)&&g.name===endpoints[i].name&&g.scope===endpoints[i].scope),'annual record directional geography '+name);
   if(o.kind==='trade_confirmed')check(o.value===null&&o.unit==='已证实运，数量未核定'&&endpoints.every(g=>g.scope!=='port'),'qualitative actual regional shipment without quantity '+name);
   else check(Number.isFinite(o.value)&&o.value>0&&text(o.unit)&&((o.kind==='port_arrivals'&&Number.isSafeInteger(o.value)&&o.unit==='recorded_arrivals')||(o.kind==='trade_exports'||o.kind==='trade_imports')),'positive directional annual measure '+name);
   const key=JSON.stringify([o.source_id,o.locator.trim()]);
   check(!seen.has(key),'duplicate annual citation '+name);
   seen.add(key);
  }
  check(r.valid_years.every(y=>r.annual_records.some(o=>o.year===y)),'annual record for each exact year '+name);
  if(r.annual_records.some(o=>o.kind==='trade_confirmed'))check(r.annual_records.some(o=>o.kind==='trade_exports'&&Number.isFinite(o.value)&&o.value>0),'qualitative shipment requires independent quantitative trade year '+name);
 }
 function validateOperatingPeriods(r,name,hasYear){
  if(r.operating_periods===undefined)return;
  check(Array.isArray(r.operating_periods)&&r.operating_periods.length>0,'operating periods '+name);
  let previous=null;
  for(const p of r.operating_periods){
   const fields=['start_year','end_year','boundary_precision','boundary_note','source_ids','locator','narrative'];
   check(keys(p,p?.geometry===undefined?fields:fields.concat('geometry'))&&yr(p.start_year)&&yr(p.end_year)&&p.start_year<=p.end_year&&(!previous||p.start_year>previous.end_year),'ordered non-overlapping operating periods '+name);
   check(['year','approximate'].includes(p.boundary_precision)&&text(p.boundary_note)&&text(p.locator)&&text(p.narrative)&&uniq(p.source_ids)&&p.source_ids.length>0&&p.source_ids.every(s=>r.source_ids.includes(s)),'period provenance and boundary qualification '+name);
   for(let y=p.start_year;y<=p.end_year;y++)check(hasYear(y),'unavailable operating year '+name+y);
   if(p.geometry!==undefined){
    const g=p.geometry,fields=['coords','segments','endpoint_labels'];
    check(keys(g,fields)&&Array.isArray(g.coords)&&g.coords.length===2&&g.coords.every(point)&&!eq(g.coords[0],g.coords[1])&&Array.isArray(g.endpoint_labels)&&g.endpoint_labels.length===2&&g.endpoint_labels.every(text),'period endpoint references '+name);
    check(Array.isArray(g.segments)&&g.segments.length===1&&g.segments[0].length>=2&&g.segments[0].every(point)&&g.segments[0].slice(1).every((q,i)=>!eq(q,g.segments[0][i])&&Math.abs(q[1]-g.segments[0][i][1])<=180)&&eq(g.coords,[g.segments[0][0],g.segments[0].at(-1)]),'period continuous schematic geometry '+name);
    // A changed geographical pair cannot silently reinterpret an old factual record.
    if(r.valid_years.some(y=>p.start_year<=y&&y<=p.end_year))check(eq(g.coords,r.coords)&&eq(g.segments,r.segments)&&eq(g.endpoint_labels,r.endpoint_labels),'period geometry contradicts registered observation '+name);
   }
   previous=p;
  }
 }
 function validate(doc,{routeIds=new Set(),sourceIds=new Set(),hasYear=()=>true,hasEvent=()=>true}={}){
  check(doc?.schema===schema&&doc.scope==='route_dossiers_only'&&Array.isArray(doc.sources)&&Array.isArray(doc.routes),'schema');
  check(Object.keys(doc).every(k=>['schema','scope','sources','routes'].includes(k)),'unexpected catalog fields');
  const sources=new Set();
  for(const s of doc.sources){
   check(id(s.id)&&!sources.has(s.id)&&!sourceIds.has(s.id)&&text(s.publisher)&&text(s.title)&&text(s.access)&&typeof s.url==='string'&&/^https:\/\/[^/\s]+/.test(s.url),'source '+s?.id);
   sources.add(s.id);
  }
  const ids=new Set();
  for(const r of doc.routes){
   check(r&&typeof r==='object'&&/^LR[0-9]{2,}(?:-[A-Za-z0-9-]+)?$/.test(r.id)&&!ids.has(r.id)&&!routeIds.has(r.id),'route ID '+r?.id);
   ids.add(r.id);
   const name=r.id+' ';
   check(r.route_scope==='long-running'&&r.publication_review==='approved'&&r.category==='voyage'&&r.travel_mode==='sea'&&r.route_kind==='documented-endpoints-connection'&&r.dash_only===true&&r.fill_authorized===false&&r.territorial_claim===false&&r.area_sqkm===null&&r.exclude_from_area_aggregation===true&&r.position_is_historical_survey===false&&r.historical_control_boundary_verified===false&&r.no_intermediate_stops_implied===true,'approved schematic sea scope '+name);
   check(text(r.name)&&text(r.date_label)&&text(r.note)&&text(r.exploitation_mechanism)&&text(r.endpoint_confidence)&&Array.isArray(r.endpoint_labels)&&r.endpoint_labels.length===2&&r.endpoint_labels.every(text),'reader provenance '+name);
   check(uniq(r.valid_years)&&r.valid_years.length>=2&&r.valid_years.every((y,i,a)=>yr(y)&&hasYear(y)&&(!i||y>a[i-1]))&&r.year===r.start_year&&r.start_year===r.valid_years[0]&&r.end_year===r.valid_years.at(-1),'exact observed years '+name);
   check(Array.isArray(r.coords)&&r.coords.length===2&&r.coords.every(point)&&!eq(r.coords[0],r.coords[1]),'named endpoint references '+name);
   check(!r.crosses_antimeridian&&!r.voyage_id&&Array.isArray(r.segments)&&r.segments.length>0&&r.segments.every(seg=>Array.isArray(seg)&&seg.length>=2&&seg.every(point)&&seg.slice(1).every((p,i)=>!eq(p,seg[i])&&Math.abs(p[1]-seg[i][1])<=180)),'explicit segment geometry '+name);
   check(uniq(r.source_ids)&&r.source_ids.length>0&&r.source_ids.every(s=>sources.has(s)),'local source references '+name);
   if(r.evidence_kind===annualEvidenceKind)validateAnnualEvidence(r,name);
   else{
    check(r.evidence_kind===undefined&&r.annual_records===undefined&&r.endpoint_geography===undefined,'unknown or mixed evidence format '+name);
   check(Array.isArray(r.observations)&&r.observations.every(o=>exactYear(r,o.year)&&text(o.vessel)&&text(o.locator)&&r.source_ids.includes(o.source_id))&&new Set(r.observations.map(o=>o.vessel.trim().toLowerCase())).size>=2&&r.valid_years.every(y=>r.observations.some(o=>o.year===y)),'multi-vessel cross-year evidence '+name);
   }
   validateOperatingPeriods(r,name,hasYear);
   const gaps=r.gap_notes||[];
   check(Array.isArray(gaps),'gap notes '+name);
   const expected=[];
   for(let i=0;i<r.segments.length-1;i++){
    const a=r.segments[i].at(-1),b=r.segments[i+1][0];
    if(eq(a,b))continue;
    check(Math.abs(a[1]-b[1])<=180,'dateline needs separate reviewed geometry '+name);
    expected.push(i);
    const found=gaps.filter(g=>g.after_segment===i);
    check(found.length===1&&eq(found[0].from,a)&&eq(found[0].to,b)&&text(found[0].reason)&&r.note.includes(found[0].reason)&&Array.isArray(found[0].source_ids)&&found[0].source_ids.length>0&&found[0].source_ids.every(s=>r.source_ids.includes(s)),'explicit gap '+name+i);
   }
   check(gaps.length===expected.length,'extraneous gaps '+name);
   if(r.geometry_status==='continuous_inferred_trade_corridor'){
    check(r.segments.length===1&&gaps.length===0&&text(r.cartographic_note)&&r.geometry_precision==='inferred_continuous_water_only_corridor_between_documented_endpoint_regions_not_ship_positions'&&r.certainty==='documented_recurring_endpoint_relationship_inferred_corridor_geometry','continuous inferred corridor: one uninterrupted geometry, audit metadata, no gaps '+name);
   }
   check(uniq(r.related_event_ids)&&r.related_event_ids.every(v=>id(v)&&hasEvent(v)),'related events '+name);
   check(Array.isArray(r.story_links)&&r.story_links.length>0&&r.story_links.every(l=>id(l.story_id)&&id(l.section_id)&&exactYear(r,l.year))&&uniq(r.story_links.map(l=>l.story_id+'|'+l.section_id)),'section links and observed years '+name);
   check(r.story_entry_event_id===undefined&&r.story_id===undefined,'legacy single-voyage entry fields '+name);
  }
  return doc;
 }
 // A reference may be recorded before a story is approved; it is never exposed
 // by the reader until the independently registered published story permits it.
 async function verifySections(doc,fetcher){
  if(!doc.routes.length)return doc;
  const response=await fetcher('data/stories/serial/index.json',{cache:'no-store'});
  check(response.ok,'serial manifest');
  const manifest=await response.json();
  check(manifest.schema==='atlas-serial-stories-v1','serial schema');
  const topics=new Map((manifest.topics||[]).map(t=>[t.id,t]));
  const articles=new Map();
  for(const r of doc.routes){
   check(r.story_links.some(l=>{const t=topics.get(l.story_id);return t?.status==='published'&&t.publication_review==='approved'&&t.public_preview!==true;}),'no published approved story '+r.id);
   for(const l of r.story_links){
   const topic=topics.get(l.story_id);
   check(topic&&/^data\/stories\/serial\/[a-z0-9-]+\.json$/.test(topic.article_file),'unknown story '+l.story_id);
   if(!articles.has(topic.id)){
    const res=await fetcher(topic.article_file,{cache:'no-store'});
    check(res.ok,'article unavailable '+topic.id);
    const a=await res.json();
    check(a.id===topic.id&&Array.isArray(a.sections),'article ID '+topic.id);
    articles.set(topic.id,new Set(a.sections.map(s=>s.id)));
   }
   check(articles.get(topic.id).has(l.section_id),'unknown section '+l.story_id+'/'+l.section_id);
   }
  }
  return doc;
 }
 return Object.freeze({schema,validate,verifySections,exactYear,periodAt,visibleYear,routeAt,currentEvidence});
});
