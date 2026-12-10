#!/usr/bin/env node
'use strict';
const assert=require('node:assert/strict'),fs=require('node:fs'),cp=require('node:child_process');
const {assertArchiveAndReaderFacts}=require('./public_route_reader_expectations.cjs');
const editor97=require('./editor97_exact_copy.cjs');
const base='92cc950b6d5fdcddef1ca8e5f1852504e2c6e5aa';
// Preserve the original route-batch base and published snapshot; #815 is a later isolated editorial candidate.
const routeRelease='e120d9f0d319a7ba8d8e4a3abc98d73e0f0f3dfa',candidateBase='e2b1d7ea7df02e43d175d7280b5fa3f2d03da99e';
const gitText=(sha,p)=>cp.execFileSync('git',['show',sha+':'+p],{encoding:'utf8',maxBuffer:32*1024*1024});
const read=p=>JSON.parse(fs.readFileSync(p,'utf8')),old=p=>JSON.parse(gitText(base,p));
const correctionId='E19-T20-1869-B69-E03';
const oldCopy={description:"经济史学者Bogart和Chaudhary整理铁路公司记录，1869年样本公司英格兰登记持股比例平均约97%。 印度财政承担保证风险，资本所有权却主要登记于英国金融体系。",short_description:"经济史学者Bogart和Chaudhary整理铁路公司记录，1869年样本公司英格兰登记持股比例平均约97%。"};
const correctedCopy={"description":"Bogart与Chaudhary整理的1869年3月31日铁路公司资料显示，样本公司多数股东登记在英格兰。研究正文与表1所列比例不一致，1868—1869年铁路报告Statement No.1原页尚未确核，暂不确定具体比例。各公司简单平均并非全体股东或股本加权比例，登记地也不等于国籍。印度财政承担保息差额风险。","short_description":"1869年样本铁路公司多数股东登记在英格兰；研究正文与表1所列比例不一致，原报告Statement No.1待核，暂不定具体比例。"};
const items=[
 ['data/atlas-1600-1609.json','R15-1608-HECTOR-QALANSIYAH-SURAT',1608,3,'E6-T12',['1600S-E016'],[[12.68958,53.48709],[21.19594,72.83023]],['1608','1607','IOR/L/MAR/A/VIII']],
 ['data/stories/serial/chronology-1860-1869.json','R24-1860-TRURO-MADRAS-DURBAN',1860,2,'E19-T03-INDIAN-INDENTURE-PLANTATION-LABOUR-1834-1899',['E19-T03-1860-TRURO'],[[13.08784,80.27847],[-29.8511,31.0255]],['1860年11月16日','契约劳工','马德拉斯']],
 ['data/stories/serial/chronology-1970-1979.json','R29-1973-NORDVAER-PEROS-BANHOS-PORT-LOUIS',1973,1,'E20-T066-CHAGOS-FORCED-DISPLACEMENT-1964-1998',['E20-T066-LAST73','E20-T066-RESIST73'],[[-5.33333,71.85],[-20.1619444,57.4988889]],['4月27日','拒绝下船','5月26日','6月13日','当事方']]
];
const index='data/stories/serial/index.json',idx=read(index);
assert.deepEqual(JSON.parse(require('./editor148_published_legacy_deltas.cjs').restore907(index,gitText(base,index),fs.readFileSync(index,'utf8'))),old(index),'shared registry/approval unchanged except exact published #907 delta');
for(const [path,id,year,sourceAdd,story,events,coords,facts] of items){
 const o=old(path),n=read(path),r=n.routes.at(-1);
 // Only the two explicitly approved literal replacements on this single event may
 // differ from the old non-route/source structure. No fields are removed or ignored.
 const expected=structuredClone(o);
 if(path==='data/stories/serial/chronology-1860-1869.json'){
  const matches=expected.events.filter(e=>e.id===correctionId);
  assert.equal(matches.length,1);
  for(const [key,value] of Object.entries(oldCopy))assert.equal(matches[0][key],value,'original archived wording '+key);
  Object.assign(matches[0],correctedCopy);
 }
 const historical=require('./editor107_frozen_copy.cjs').normalize(path,n);
 assert.deepEqual({...historical,routes:o.routes,sources:o.sources},editor97.expectedData(path,expected),'non-route/source fields changed: '+path);
 // Lock all route/source payloads, including new entries, to the first batch's released snapshot.
 const published=JSON.parse(gitText(routeRelease,path));
 assert.deepEqual(n.routes,published.routes,'released route payload changed: '+path);
 assert.deepEqual(n.sources,published.sources,'released source payload changed: '+path);
 assert.deepEqual(n.routes.slice(0,-1),o.routes);
 assert.deepEqual(n.sources.slice(0,o.sources.length),o.sources);
 assert.equal(n.sources.length,o.sources.length+sourceAdd);
 assert.equal(n.routes.length,o.routes.length+1);
 assert.equal(new Set(n.routes.map(x=>x.id)).size,n.routes.length);
 assert.equal(new Set(n.sources.map(x=>x.id)).size,n.sources.length);
 assert.equal(r.id,id);assert.equal(r.year,year);assert.equal(r.start_year,year);assert.equal(r.end_year,year);
 assert.deepEqual(r.valid_years,[year]);assert.equal(r.travel_mode,'sea');assert.equal(r.route_kind,'documented-endpoints-connection');
 assert.deepEqual(r.coords,coords);assert.equal(r.coords.length,2);assert.equal(r.segments,undefined);
 assert.equal(r.dash_only,true);assert.equal(r.position_is_historical_survey,false);assert.equal(r.historical_control_boundary_verified,false);
 assert.equal(r.territorial_claim,false);assert.equal(r.fill_authorized,false);assert.equal(r.area_sqkm,null);assert.equal(r.exclude_from_area_aggregation,true);
 assert.equal(r.story_id,story);assert.deepEqual(r.related_event_ids,events);
 const owner=idx.topics.find(x=>x.id===story);assert.equal(owner.status,'published');assert.equal(owner.publication_review,'approved');
 for(const eid of events){assert(owner.event_ids.includes(eid),eid);assert(n.events.some(e=>e.id===eid),eid);}
 assert(r.source_ids.every(id=>n.sources.some(s=>s.id===id&&s.url.startsWith('https://'))));
 assert(n.sources.slice(o.sources.length).every(s=>r.source_ids.includes(s.id)));
 assertArchiveAndReaderFacts(r,[...facts,'方向示意','不是船舶实际航迹','经停']);
 console.log('PASS',id,'exact old data and approved event crosswalk; '+sourceAdd+' new sources; reader historical facts and archive evidence');
}
const docPath='docs/research/HISTORICAL_ROUTES_BATCH01_20261206.md',doc=fs.readFileSync(docPath,'utf8');
assert.equal(doc,gitText(routeRelease,docPath),'first-batch original archive notes changed');
for(const term of ['No.247','AC MU 2 12d','R01','R02','R03','未证明实际到港','不合画成同船三角','不加载地图'])assert(doc.includes(term),term);
const allowed=[...items.map(x=>x[0]),'docs/research/HISTORICAL_ROUTES_BATCH01_20261206.md','scripts/test_editor6_17c_spatial_batch01.js','scripts/test_historical_routes_batch01.cjs','scripts/browser_historical_routes_batch01.py','.github/workflows/historical-routes-batch01.yml'].sort();
const changed=(from,to)=>cp.execFileSync('git',['diff','--name-only',from,to],{encoding:'utf8'}).trim().split('\n').sort();
assert.deepEqual(changed(base,routeRelease),allowed,'original route batch publication path contract unchanged');
// These intervening changes are already on the fixed main used by #815: two phosphate articles
// and the second route batch. Keep their historical path list separate from this candidate.
const inherited=['.github/workflows/historical-routes-batch02.yml','.github/workflows/phosphate-reader-edit.yml','app.js','data/historical-routes-batch02.json','data/stories/serial/e20-t083-banaba-phosphate-1900-1997.json','data/stories/serial/e20-t084-nauru-phosphate-1906-1994.json','docs/research/HISTORICAL_ROUTES_BATCH02_20261206.md','index.html','scripts/browser_historical_routes_batch02.py','scripts/browser_phosphate_reader_edit.py','scripts/test_historical_routes_batch02.cjs','scripts/test_phosphate_reader_edit.cjs'].sort();
assert.deepEqual(changed(routeRelease,candidateBase),inherited,'fixed intervening main path contract');
const candidateAllowed=['.github/workflows/t20-fiscal-reader-edit.yml','data/stories/serial/chronology-1860-1869.json','data/stories/serial/e19-t20-india-fiscal-railway-resource-transfer-1849-1899.json','scripts/browser_t20_fiscal_reader_edit.py','scripts/test_19c_t19_t20_t31_t38.cjs','scripts/test_historical_routes_batch01.cjs','scripts/test_t20_fiscal_reader_edit.cjs'].sort();
// #815 is published. Its original independent path proof remains fixed; a later
// descendant must retain every #815 payload and the earlier strict route gates.
const fiscalRelease='c22b079b160f47df2de7d3746bd901b7c44bee5d';
const descendant=cp.spawnSync('git',['merge-base','--is-ancestor',fiscalRelease,'HEAD']).status===0;
if(descendant){
 assert.deepEqual(changed(candidateBase,fiscalRelease),candidateAllowed,'#815 exact published independent path contract');
 for(const path of candidateAllowed.filter(p=>p!=='scripts/test_historical_routes_batch01.cjs')){
  const published=gitText(fiscalRelease,path);
  let expected=path==='data/stories/serial/chronology-1860-1869.json'?editor97.expectedRaw(path,published):
   path==='scripts/test_t20_fiscal_reader_edit.cjs'?editor97.expectedFiscalTest(published):
   path==='scripts/test_19c_t19_t20_t31_t38.cjs'?editor97.expectedHoimaTest(published):
   path==='.github/workflows/t20-fiscal-reader-edit.yml'?editor97.expectedFiscalWorkflow(published):published;
  expected=require('./editor148_published_t20_qa.cjs').expected(path,expected);
  let actual=fs.readFileSync(path,'utf8');
  // The two independently approved cotton routes (#909) and two jute routes
  // (#910) are append-only increments to the same frozen #815 T20 article.
  if(path==='data/stories/serial/e19-t20-india-fiscal-railway-resource-transfer-1849-1899.json'&&
     cp.spawnSync('git',['merge-base','--is-ancestor','943990007cd7244383d305f3d411b4e2bd6dde19','HEAD']).status===0){
   const cotton=require('./bombay_cotton_release_expectations.cjs');
   assert.equal(cotton.f.article_path,path);
   assert.equal(cotton.f.original_article_blob,'7d651c5261247885d10f2ea4f08b860ddf7ce645');
   assert.equal(actual,gitText('943990007cd7244383d305f3d411b4e2bd6dde19',path),'exact approved #909/#910 T20');
   cotton.assertCurrentIncrement();
   actual=JSON.stringify(cotton.restoreArticle(JSON.parse(actual)),null,2)+'\n';
  }
  assert.equal(actual,expected,'Published #815 file changed outside exact Editor97 allowances: '+path);
 }
}else{
 assert.deepEqual(changed(candidateBase,'HEAD'),candidateAllowed,'#815 exact independent editorial and QA path contract');
}
console.log('PASS original route batch, fixed intervening main, and #815 exact path contracts; only authorized T20 two-field correction; original events, archive notes, approvals and route/source payloads preserved');
