'use strict';
const assert=require('node:assert/strict'),fs=require('node:fs'),cp=require('node:child_process'),Module=require('node:module'),vm=require('node:vm');
const base='f21ace17123b9d94864e117f8b7a69fc5d909a45',up='75fbc3c5bb6cf63b98840a7c16ee8df0ee38d5df',read=p=>fs.readFileSync(p,'utf8'),get=p=>JSON.parse(read(p)),old=p=>cp.execFileSync('git',['show',base+':'+p],{encoding:'utf8',maxBuffer:32*1024*1024});
const c=require('../../js/long-route-contract.js'),h=require('../../scripts/lr10_release_expectations.cjs'),prepare=require('./test_editor115_lr40.cjs');
const f=get('.github/qa/editor115-lr40-candidate.json'),d=f.article_delta,cpth='data/long-running-routes.json',production=JSON.parse(old(cpth)),live=get(cpth),article=get(d.article_file);
const baseline=new Module('editor116-baseline');baseline._compile(old('js/long-route-contract.js'),'editor116-baseline.js');
const fetcher=async p=>({ok:true,json:async()=>get(p)});
(async()=>{
 for(const p of ['app.js','js/long-route-contract.js','.github/qa/editor115-lr40-candidate.json','.github/qa/test_editor115_lr40.cjs']){
  assert.equal(p==='js/long-route-contract.js'?require('../../scripts/logwood_release_expectations.cjs').restoreContract(read(p)):p==='app.js'?require('../../scripts/burma_rice_second_release_expectations.cjs').restoreCode(p,read(p)):read(p),cp.execFileSync('git',['show',up+':'+p],{encoding:'utf8',maxBuffer:32*1024*1024}),p+' exact upstream');
 }
 const result=await prepare({baselineContract:baseline.exports,contract:c,production,fixture:f,fetcher,oldApp:old('app.js'),app:require('../../scripts/burma_rice_second_release_expectations.cjs').restoreCode('app.js',read('app.js')),readerCopy:require('../../js/atlas-reader-copy.js'),baselineArticle:JSON.parse(old(d.article_file)),manifest:get('data/stories/serial/index.json')});
 const lr02=require('../../scripts/lr02_release_expectations.cjs');
 const priorLive=['LR39','LR37'].reduce((v,id)=>h.removeCatalogDelta(v,id),lr02.restoreCatalog(live));
 const priorArticle=h.removeArticleDelta(require('../../scripts/barbados_sugar_release_expectations.cjs').restoreArticle(article),h.registry().all.find(x=>x.route.id==='LR39').delta);
 assert.deepEqual(priorLive,result.catalog);
 const approved=h.registry().all.find(x=>x.route.id==='LR40');
 const expected=result.articles[d.article_file];expected.topic_source_claims.push({...approved.delta.append_claim,publication_approval:true});
 assert.deepEqual(priorArticle,expected);
 assert.deepEqual(h.removeCatalogDelta(priorLive,'LR40'),production);
 assert.deepEqual(h.removeArticleDelta(priorArticle,approved.delta),JSON.parse(old(d.article_file)));
 h.restoreCatalog(live);h.restoreArticle(article);
 assert.deepEqual(priorLive.routes.slice(0,-1),production.routes);assert.deepEqual(priorLive.sources.slice(0,-1),production.sources);
 const restoredLR02=require('../../scripts/lr02_1831_1838_relay_expectations.cjs').restoreCatalog(live);for(const r of production.routes)assert.deepEqual(restoredLR02.routes.find(x=>x.id===r.id),r);
 for(const p of ['data/stories/serial/index.json','js/history-stories.js','js/voyage-geometry.js','index.html'])assert.equal(p==='data/stories/serial/index.json'?JSON.stringify(require('../../scripts/zanzibar_release_expectations.cjs').restoreManifest(get(p)),null,2)+'\n':p==='index.html'?require('../../scripts/long_route_asset_version.cjs').restoreIndex(read(p)):p==='js/history-stories.js'?require('../../scripts/lr02_1831_1838_relay_expectations.cjs').restoreReaderCode(p,read(p)):read(p),old(p),p);
 const changed=cp.execFileSync('git',['diff','--name-only',base,'HEAD','--','data','app.js','index.html','css','js'],{encoding:'utf8'}).trim().split('\n').sort();
 require('../../scripts/surada_release_expectations.cjs').checkScope(changed,base);assert.deepEqual(changed,[...new Set([...require('../../scripts/rio_release_expectations.cjs').articlePaths(),...require('../../scripts/mauritius_release_expectations.cjs').assertCurrentIncrement(),cpth,d.article_file,h.registry().all.find(x=>x.route.id==='LR37').delta.article_file,'app.js','js/long-route-contract.js',...lr02.t26Changed(JSON.parse(old('data/stories/serial/e19-t26-opium-wars-china-treaty-ports-1839-1899.json')))])].sort());
 c.validate(live);await c.verifySections(live,fetcher);
 const r=live.routes.find(r=>r.id==='LR40');
 assert.deepEqual(r.annual_records.map(o=>[o.year,o.value]),[[1690,57],[1691,78]]);
 const a=read('app.js'),selector=a.slice(a.indexOf('function publicMapRoutesAtYear('),a.indexOf('function routeAuditCatalog('));
 const legacy={id:'legacy',year:1497,coords:[[0,0],[1,1]]};
 const select=vm.runInNewContext(selector+'\npublicMapRoutesAtYear',{longRoutes:live.routes,window:{AtlasLongRoutes:c},drakeCircumnavigation:null,seventeenthRoutesForWindow:()=>[legacy],occurredByYear:(r,y)=>r.year<=y});
 let modes=0;
 for(const mode of ['year','rolling4','decade'])for(let y=1497;y<=1999;y++){
  assert.deepEqual(Array.from(select(y,{routes:[legacy]},mode),q=>q.id),['legacy',...live.routes.filter(q=>require('../../scripts/lr02_1831_1838_relay_expectations.cjs').expectedVisibleYear(q,y)).map(q=>q.id)],y+' '+mode);modes++;
 }
 for(const mut of [r=>r.annual_records[0].value=58,r=>r.annual_records[0].locator+='UNREVIEWED',r=>r.name+='UNREVIEWED',r=>r.source_ids=[],r=>r.publication_review='research_only',r=>r.segments[0][1][0]+=.1,r=>r.valid_years.push(1692)]){
  const bad=structuredClone(live);mut(bad.routes.find(x=>x.id==='LR40'));assert.throws(()=>h.restoreCatalog(bad));
 }
 for(const mut of [a=>{const ps=a.sections.find(s=>s.id===d.section_id).paragraphs,oldLast=priorArticle.sections.find(s=>s.id===d.section_id).paragraphs.at(-1);assert(ps.includes(oldLast));ps.splice(ps.indexOf(oldLast),1);},a=>a.sections.find(s=>s.id===d.section_id).paragraphs[0]+='UNREVIEWED',a=>a.sections.find(s=>s.id===d.section_id).paragraphs[4]+='UNREVIEWED',a=>a.sources.find(s=>s.id===d.source.id).url='https://example.invalid',a=>a.topic_source_claims.find(q=>q.claim_id===approved.delta.append_claim.claim_id).publication_approval=false,a=>a.topic_source_claims.find(q=>q.claim_id==='EDITOR94-LR08-FOLLOWUP').publication_approval=false]){
  const bad=structuredClone(article);mut(bad);
  assert.throws(()=>h.restoreArticle(bad));
 }
 for(const n of result.passed)console.log('PASS '+n);
 console.log('PASS LR40 actual production; inherited '+result.passed.length+' checks; '+result.comparisons+' old route-year checks; '+modes+' real selector year/mode checks; exact original LR08 and all old routes, approval negatives');
})().catch(e=>{console.error(e);process.exitCode=1;});
