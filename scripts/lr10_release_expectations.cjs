'use strict';
// Identity-based exact compatibility: each explicitly published increment is validated, then
// removed from a clone. Original LR01/LR04, sources and original article assertions stay exact.
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto');
const root=path.resolve(__dirname,'..'),read=p=>fs.readFileSync(path.join(root,p),'utf8'),json=x=>JSON.stringify(x,null,2)+'\n';
const hash=s=>crypto.createHash('sha1').update('blob '+Buffer.byteLength(s)+'\0').update(s).digest('hex');
const target='data/stories/serial/e6-t07-leeward-kalinago-colonial-wars.json',catalogPath='data/long-running-routes.json';
const p10='.github/qa/editor114-lr10-production-evidence.json',p5='.github/qa/editor114-atlantic-fixed-evidence.json',ps='.github/qa/editor114-atlantic-publication-scope.json';
function fixed(p,h){const raw=read(p);assert.equal(hash(raw),h,'fixed evidence '+p);return JSON.parse(raw);}
function registry(){
 const e=fixed(p10,'482d75b123b387998919c4fc4c82a767cb6ca214');
 const original={route:e.route,sources:e.sources,delta:e.delta};
 const b=fixed(p5,'ebb31adc57aaf792102f2267834cb0a77db57287');
 const scope=JSON.parse(read(ps));
 assert.equal(scope.base_sha,'e58b0a4dcefdf5c7817c88403f5aaebfa09bc157');assert.equal(scope.upstream_sha,'df815c1ec5973ae7a6a652ff327314cb0a0e1202');
 assert.deepEqual(scope.approved_route_ids,scope.approved_route_ids.length===2?['LR08','LR09']:['LR08','LR09','LR05','LR06','LR07']);
 const all=[original,...['LR08','LR09','LR05','LR06','LR07'].map(id=>{const route=b.catalog.routes.find(x=>x.id===id),delta=b.article_deltas.find(x=>x.route_id===id);return {route,delta,sources:b.catalog.sources.filter(s=>route.source_ids.includes(s.id))};})];
 for(const x of all){assert.equal(x.route.publication_review,'not_submitted');assert.equal(x.delta.append_claim.publication_approval,false);}
 const annual=fixed('.github/qa/editor115-lr40-candidate.json','901a575ef3f6118a5cc4cbd91afeae7cbc180fa3');
 const d=annual.article_delta,r=annual.catalog.routes[0];
 assert.equal(annual.research_route,'LR40');assert.equal(r.id,'LR40');assert.equal(r.publication_review,'research_only');
 const annualClaim={"claim_id":"EDITOR116-LR40-ANNUAL-FOLLOWUP","section_id":"lasting-structure","source_keys":["LR40-MCGUINNESS-2017"],"original_document_page":"McGuinness (2017), pp.216–217, 219, fig.4.3; TNA CO 33/13–14 cited by the author","verification_depth":"university_thesis_graph_and_context_checked_in_editor115_and_independent_reviews; underlying_archive_folios_not_opened","assertion_type":"recurring_directional_shipping_and_plantation_supply_synthesis","claim_summary":"1690年新英格兰地区到巴巴多斯的到港记录57条，1691年78条；食品、木材等跨殖民地供给与奴役糖业相连。","conflicting_evidence_or_limits":"1690年9月25日至12月25日报表缺失；仅记载到港记录，不作全年比较，不归于单港，不作逐船或实际航迹复原。","publication_approval":false};
 const lr40={route:r,sources:annual.catalog.sources,delta:{...d,route_id:r.id,append_source_keys:[d.source.id],append_sources:[d.source],append_claim:annualClaim,baseline_blob:all.find(x=>x.route.id==='LR08').delta.baseline_blob}};
 const north=fixed('.github/qa/editor117-north-atlantic-evidence.json','f85c63d5042718d967f03a0617ea18b2d32d2621');
 assert.deepEqual(north.scope,['LR39','LR37']);assert.deepEqual(north.registry.map(x=>x.route.id),north.scope);
 for(const x of north.registry){assert.equal(x.route.publication_review,'research_only');assert.equal(x.delta.append_claim.publication_approval,false);}
 return {all:[...all,lr40,...north.registry],ids:['LR10',...scope.approved_route_ids,'LR40',...north.scope]};
}
function removeOne(array,key,value,expected,label){
 const matches=array.map((x,i)=>[x,i]).filter(([x])=>x[key]===value);
 assert.equal(matches.length,1,label+' exactly one '+value);assert.deepEqual(matches[0][0],expected,label+' exact '+value);
 array.splice(matches[0][1],1);
}
function removeBlock(array,block,label){
 const indexes=array.map((_,i)=>i).filter(i=>JSON.stringify(array.slice(i,i+block.length))===JSON.stringify(block));
 assert.equal(indexes.length,1,label+' exact unique contiguous increment');array.splice(indexes[0],block.length);
}
function removeCatalogDelta(doc,id){
 const e=registry().all.find(x=>x.route.id===id);assert(e,'unknown approved route '+id);
 const old=structuredClone(doc);
 removeOne(old.routes,'id',id,{...e.route,publication_review:'approved'},'route');
 for(const s of e.sources)removeOne(old.sources,'id',s.id,s,'catalog source');
 return old;
}
function restoreCatalogFor(doc,ids){
 const {all}=registry(),old=require('./lr02_release_expectations.cjs').restoreCatalog(doc);
 assert.equal(new Set(ids).size,ids.length);
 for(const id of ids){const e=all.find(x=>x.route.id===id);assert(e,'unknown approved route '+id);
  removeOne(old.routes,'id',id,{...e.route,publication_review:'approved'},'route');
  for(const s of e.sources)removeOne(old.sources,'id',s.id,s,'catalog source');
 }
 assert.equal(hash(json(old)),'6cdaaa958b6bd25bacaec0a2b869fe9827d7b78a','all original LR01/LR04 catalog fields and order preserved; unregistered additions rejected');
 return old;
}
function restoreCatalog(doc){return restoreCatalogFor(doc,registry().ids);}
function removeArticleDelta(article,d){
 const old=structuredClone(article),s=old.sections.find(x=>x.id===d.section_id);assert(s,'original section');
 removeBlock(s.paragraphs,d.append_paragraphs,'paragraphs '+d.route_id);
 removeBlock(s.source_keys,d.append_source_keys,'section sources '+d.route_id);
 for(const src of d.append_sources)removeOne(old.sources,'id',src.id,src,'article source');
 removeOne(old.topic_source_claims,'claim_id',d.append_claim.claim_id,{...d.append_claim,publication_approval:true},'article claim');
 return old;
}
function restoreArticle(article){
 const {all,ids}=registry(),live=JSON.parse(read(catalogPath));restoreCatalog(live);
 const rows=all.filter(x=>x.delta.story_id===article.id);
 if(!rows.length)return article;
 let old=require('./barbados_sugar_release_expectations.cjs').restoreArticle(require('./lr38_release_expectations.cjs').restoreArticle(article));
 for(const {route,delta} of rows){const has=article.topic_source_claims.some(c=>c.claim_id===delta.append_claim.claim_id);assert.equal(has,ids.includes(route.id),'route and article claim together '+route.id);if(has)old=removeArticleDelta(old,delta);}
 assert.equal(hash(json(old)),rows[0].delta.baseline_blob,'all original article fields unchanged '+article.id+'; future unrelated increments require their own exact approval record');
 return old;
}
if(require.main===module){
 const a=JSON.parse(read(target)),d=JSON.parse(read(catalogPath));restoreArticle(a);restoreCatalog(d);
 for(const mutate of [
  x=>{const s=x.sections.find(s=>s.id==='law-and-resistance');s.paragraphs[s.paragraphs.length-1]+='UNREVIEWED';},
  x=>{x.sections[0].paragraphs[0]+='UNREVIEWED';},
  x=>{x.topic_source_claims.find(c=>c.claim_id==='EDITOR104-LR10-FOLLOWUP').publication_approval=false;},
  x=>{x.sources.find(s=>s.id==='LR10-SV-17258').url='https://example.invalid';},
  x=>{x.sections.find(s=>s.id==='law-and-resistance').source_keys.pop();}
 ]){const bad=JSON.parse(read(target));mutate(bad);assert.throws(()=>restoreArticle(bad));}
 for(const mutate of [x=>x.routes.find(r=>r.id==='LR10').valid_years.push(1765),x=>x.routes[0].note+='UNREVIEWED',x=>{x.sources=x.sources.filter(s=>s.id!=='LR10-SV-17258');},x=>x.routes.push({...x.routes.find(r=>r.id==='LR10'),id:'LR11'})]){
  const bad=JSON.parse(read(catalogPath));mutate(bad);assert.throws(()=>restoreCatalog(bad));
 }
 console.log('PASS exact LR10 and registered Atlantic compatibility; 9 original mutation negatives');
}
module.exports={target,registry,restoreArticle,restoreCatalog,restoreCatalogFor,removeArticleDelta,removeCatalogDelta};
