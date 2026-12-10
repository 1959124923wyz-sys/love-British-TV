'use strict';
const assert=require('node:assert/strict'),fs=require('node:fs'),cp=require('node:child_process'),c=require('../../js/long-route-contract.js'),h=require('../../scripts/lr10_release_expectations.cjs');
const s=JSON.parse(fs.readFileSync('.github/qa/editor114-atlantic-publication-scope.json','utf8'));
const read=p=>JSON.parse(fs.readFileSync(p,'utf8')),old=p=>JSON.parse(cp.execFileSync('git',['show',s.base_sha+':'+p],{encoding:'utf8',maxBuffer:32*1024*1024}));
const path='data/long-running-routes.json',live=read(path),doc=['LR39','LR40','LR37'].reduce((v,id)=>h.removeCatalogDelta(v,id),require('../../scripts/lr02_release_expectations.cjs').restoreCatalog(live)),b=old(path),registry=h.registry(),all=registry.all.filter(x=>!['LR39','LR40','LR37'].includes(x.route.id)),chosen=all.filter(x=>s.approved_route_ids.includes(x.route.id));
const lr40=registry.all.find(x=>x.route.id==='LR40');
const files=[...new Set(chosen.map(x=>x.delta.article_file))],expected=structuredClone(b),articles=Object.fromEntries(files.map(p=>[p,old(p)]));
function add(a,d){const sec=a.sections.find(x=>x.id===d.section_id);sec.paragraphs.push(...d.append_paragraphs);sec.source_keys.push(...d.append_source_keys);a.sources.push(...d.append_sources);a.topic_source_claims.push({...d.append_claim,publication_approval:true});return a;}
for(const {route,sources,delta} of chosen){expected.routes.push({...route,publication_review:'approved'});expected.sources.push(...sources);add(articles[delta.article_file],delta);}
assert.deepEqual(doc,expected);c.validate(live);h.restoreCatalog(live);
for(const p of files){const actual=require('../../scripts/barbados_sugar_release_expectations.cjs').restoreArticle(read(p));assert.deepEqual(p===lr40.delta.article_file?h.removeArticleDelta(h.removeArticleDelta(actual,registry.all.find(x=>x.route.id==='LR39').delta),lr40.delta):actual,articles[p]);assert.deepEqual(h.restoreArticle(actual),old(p));}
assert.deepEqual(require('../../scripts/zanzibar_release_expectations.cjs').restoreManifest(read('data/stories/serial/index.json')),old('data/stories/serial/index.json'));
const changed=cp.execFileSync('git',['diff','--name-only',s.base_sha,'HEAD','--','data','app.js','index.html','css','js'],{encoding:'utf8'}).trim().split('\n').sort();require('../../scripts/surada_release_expectations.cjs').checkScope(changed,s.base_sha);assert.deepEqual(changed,[...new Set([...require('../../scripts/rio_release_expectations.cjs').articlePaths(),...require('../../scripts/mauritius_release_expectations.cjs').assertCurrentIncrement(),path,...files,registry.all.find(x=>x.route.id==='LR37').delta.article_file,'app.js','js/long-route-contract.js',...require('../../scripts/lr02_release_expectations.cjs').t26Changed(old('data/stories/serial/e19-t26-opium-wars-china-treaty-ports-1839-1899.json'))])].sort());
for(const p of ['app.js','js/long-route-contract.js'])assert.equal(p==='js/long-route-contract.js'?require('../../scripts/logwood_release_expectations.cjs').restoreContract(fs.readFileSync(p,'utf8')):require('../../scripts/burma_rice_second_release_expectations.cjs').restoreCode(p,fs.readFileSync(p,'utf8')),cp.execFileSync('git',['show','75fbc3c5bb6cf63b98840a7c16ee8df0ee38d5df:'+p],{encoding:'utf8',maxBuffer:32*1024*1024}),p+' fixed #872 production delta');
const years={'LR08':[1675,1680,1697,1698,1708,1714],'LR09':[1700,1705,1744,1800],'LR05':[1750,1768],'LR06':[1744,1776,1799],'LR07':[1708,1714]};
let checks=0,neg=0;
for(const {route} of chosen){const selectedRoute=doc.routes.find(x=>x.id===route.id);assert.deepEqual(selectedRoute.valid_years,years[route.id]);assert(selectedRoute.dash_only&&!selectedRoute.territorial_claim&&!selectedRoute.fill_authorized&&selectedRoute.area_sqkm===null);
 for(let y=1497;y<=1999;y++){assert.equal(c.exactYear(selectedRoute,y),years[route.id].includes(y));checks++;}
 for(const mut of [r=>r.publication_review='not_submitted',r=>r.observations.pop(),r=>r.coords[0][0]+=.1,r=>r.source_ids.pop(),r=>r.note+='UNREVIEWED']){const bad=structuredClone(live);mut(bad.routes.find(r=>r.id===route.id));assert.throws(()=>h.restoreCatalog(bad));neg++;}
}
const original=h.restoreCatalog(live);
let combinations=0;
for(let mask=0;mask<32;mask++){
 const rows=all.filter((x,i)=>i===0||((mask>>(i-1))&1));const selected=rows.map(x=>x.route.id);
 for(const order of [rows,[...rows].reverse()]){
  const x=structuredClone(original);
  for(const q of order){x.routes.push({...q.route,publication_review:'approved'});x.sources.push(...q.sources);}
  assert.deepEqual(h.restoreCatalogFor(x,selected),original);c.validate(x);combinations++;
 }
}
const lr08=all.find(x=>x.route.id==='LR08').delta,bar=old(lr08.article_file);
const future=read('.github/qa/editor114-lr40-parallel-composition.json').article_delta;
function addPending(a){const sec=a.sections.find(x=>x.id===future.section_id);sec.paragraphs.push(...future.append_paragraphs);sec.source_keys.push(future.source.id);a.sources.push(future.source);return a;}
const pending=addPending(structuredClone(bar));
for(const mixed of [add(addPending(structuredClone(bar)),lr08),addPending(add(structuredClone(bar),lr08))]){
 assert.deepEqual(h.removeArticleDelta(mixed,lr08),pending,'LR08 removal retains exact parallel LR40 text and source in either append order');
 assert.throws(()=>h.restoreArticle(mixed),'LR40 without its exact publication claim cannot pass publication gate');
}
(async()=>{await c.verifySections(live,async p=>({ok:true,json:async()=>read(p)}));console.log('PASS ATLANTIC PRODUCTION',s.approved_route_ids.join(','),checks,'year checks',neg,'route mutation negatives',combinations,'order/subset combinations; LR40 parallel composition both orders, unpublished negative');})().catch(e=>{console.error(e);process.exitCode=1;});
