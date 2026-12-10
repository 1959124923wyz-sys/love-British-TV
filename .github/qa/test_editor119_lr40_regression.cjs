'use strict';
const assert=require('node:assert/strict'),fs=require('node:fs'),cp=require('node:child_process');
const {assertPublishedCopy}=require('../../scripts/editor113_published_copy.cjs');
const h=require('../../scripts/lr10_release_expectations.cjs');
const p='data/stories/serial/e6-t07-barbados.json';
const get=(sha,p)=>cp.execFileSync('git',['show',sha+':'+p],{encoding:'utf8',maxBuffer:32*1024*1024});
const liveRaw=fs.readFileSync(p,'utf8'),live=JSON.parse(liveRaw);
const bases=['4201950a7fd1ad8ff0202b6568462acb5a625b73','d7d9c362fbcc2a5479b465adad804fd9f050b42e','f21ace17123b9d94864e117f8b7a69fc5d909a45'];
const section=a=>a.sections.find(s=>s.id==='lasting-structure');
const {all,ids}=h.registry();
assert.deepEqual(ids,['LR10','LR08','LR09','LR05','LR06','LR07','LR40','LR39','LR37']);
for(const base of bases){
 const old=get(base,p);
 assertPublishedCopy(p,old,liveRaw);
 for(const mutate of [
  a=>section(a).paragraphs[0]+='UNREVIEWED',
  a=>section(a).paragraphs[4]+='UNREVIEWED',
  a=>section(a).paragraphs.at(-1) && (section(a).paragraphs[section(a).paragraphs.length-1]+='UNREVIEWED'),
  a=>section(a).paragraphs.pop(),
  a=>section(a).source_keys.pop(),
  a=>a.sources.find(s=>s.id==='LR40-MCGUINNESS-2017').url='https://example.invalid',
  a=>a.sources.find(s=>s.id==='LR08-SV-9688').url='https://example.invalid',
  a=>a.topic_source_claims.find(c=>c.claim_id==='EDITOR116-LR40-ANNUAL-FOLLOWUP').publication_approval=false,
  a=>a.topic_source_claims.find(c=>c.claim_id==='EDITOR94-LR08-FOLLOWUP').publication_approval=false,
  a=>section(a).period_end_year=1693,
  a=>a.sections.reverse(),
  a=>a.sources.push({id:'UNREVIEWED'})
 ]){
  const bad=require('../../scripts/barbados_sugar_release_expectations.cjs').restoreArticle(live);mutate(bad);assert.throws(()=>assertPublishedCopy(p,old,JSON.stringify(bad)));
 }
}
for(const {delta,route} of all.filter(x=>ids.includes(x.route.id))){
 const path=delta.article_file;
 const old=get(bases[0],path),raw=fs.readFileSync(path,'utf8');
 assertPublishedCopy(path,old,raw);
 const bad=JSON.parse(raw);bad.topic_source_claims.find(c=>c.claim_id===delta.append_claim.claim_id).publication_approval=false;
 assert.throws(()=>assertPublishedCopy(path,old,JSON.stringify(bad)),route.id);
}
for(const path of ['app.js','js/long-route-contract.js','data/long-running-routes.json',p]){
 const raw=fs.readFileSync(path,'utf8'),fixed=get('60424302b9cfe0e13958344cdef35780721a9705',path);
 if(path==='data/long-running-routes.json')assert.deepEqual(['LR39','LR37'].reduce((v,id)=>h.removeCatalogDelta(v,id),require('../../scripts/lr02_release_expectations.cjs').restoreCatalog(JSON.parse(raw))),JSON.parse(fixed));
 else if(path===p)assert.deepEqual(h.removeArticleDelta(require('../../scripts/barbados_sugar_release_expectations.cjs').restoreArticle(JSON.parse(raw)),all.find(x=>x.route.id==='LR39').delta),JSON.parse(fixed));
 else assert.equal(path==='js/long-route-contract.js'?require('../../scripts/logwood_release_expectations.cjs').restoreContract(raw):require('../../scripts/burma_rice_second_release_expectations.cjs').restoreCode(path,raw),fixed,path+' exact inherited production blob');
}
console.log('PASS 3 Barbados baseline positives, 36 mutation negatives, all nine exact registered article increments and approval negatives; four fixed production files unchanged');
