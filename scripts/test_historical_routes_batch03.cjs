#!/usr/bin/env node
'use strict';
const assert=require('node:assert/strict'),fs=require('node:fs'),cp=require('node:child_process'),vm=require('node:vm');
// Combination baseline differs from the fixed historical archive snapshot.
const base='c22b079b160f47df2de7d3746bd901b7c44bee5d';
assert.equal(cp.spawnSync('git',['merge-base','--is-ancestor',base,'HEAD']).status,0,'Latest published main must be an ancestor');
const read=p=>fs.readFileSync(p,'utf8'),old=p=>cp.execFileSync('git',['show',base+':'+p],{encoding:'utf8',maxBuffer:32*1024*1024});
const file='data/historical-routes-batch03.json',data=JSON.parse(read(file));
const app=read('app.js'),prior=old('app.js'),begin='  // Third batch: independent named-endpoint dossiers',end='  // Independent historic urban-core date sources;';
const published='59315f0ccef67cedc50bc12c02b948f74ba3fca6';
const pub=cp.spawnSync('git',['merge-base','--is-ancestor',published,'HEAD']).status===0;
const show=(rev,p)=>cp.execFileSync('git',['show',rev+':'+p],{encoding:'utf8',maxBuffer:32*1024*1024});
const historicalApp=pub?show(published,'app.js'):app;
const ha=historicalApp.indexOf(begin),hb=historicalApp.indexOf(end,ha);
const a=app.indexOf(begin),b=a+(hb-ha);
assert(ha>=0&&hb>ha&&a>=0);
assert.equal(app.slice(a,b),historicalApp.slice(ha,hb),'Published batch03 loader unchanged');
assert.equal(historicalApp.slice(0,ha)+historicalApp.slice(hb),prior,'Original batch03 scope proof');
assert.equal((pub?show(published,'index.html'):read('index.html')).replace('-historical-route-dossiers-batch03-20261206-water-only-r20-withheld',''),old('index.html'));
assert(read('index.html').includes('-historical-route-dossiers-batch03-20261206-water-only-r20-withheld'));
new vm.Script(app,{filename:'app.js'});
const clean=require('../js/atlas-reader-copy.js').clean;
const checks=[
 ['B03-1668-NONSUCH-GRAVESEND-RUPERT',1668,[[51.44206,0.37106],[51.49,-78.76]],'pre_charter_fur_trade_exploration',['ROBSON-1752','MANITOBA-NONSUCH','MANITOBA-CREE','GEO-GRAVESEND','GEO-RUPERT','ROBSON-1752-FULLTEXT','GEO-GSHHG'],['1752','6月3日','9月29日','皮毛贸易探索','1670','Louis Bird','克里人','原日志手稿未逐页核读','8月4日','Resolution岛','8月19日','Diggs群岛','57°49′N','55°30′N','51°20′N','未具名岛','岛间通道留空']],
 ['B03-1773-DARTMOUTH-LONDON-BOSTON',1773,[[51.50853,-0.12574],[42.35843,-71.05977]],'east_india_company_tea_cargo',['TNA-TEA','ROTCH-1774','CSM-ARRIVAL','GEO-LONDON','GEO-BOSTON','GEO-GSHHG'],['James Hall','Francis Rotch','伦敦装运','11月28日','波士顿外港','正式清关有别','公司立场','泰晤士河口外水域','绕行英国的具体通道和入港水道尚未核实，留空']],
 ['B03-1792-HALIFAX-FREETOWN-BLACK-MIGRATION',1792,[[44.647401,-63.590651],[8.48714,-13.2356]],'black_community_organized_migration',['PARKS-PETERS','PARKS-MIGRATION','GEO-HALIFAX','GEO-FREETOWN','GEO-GSHHG'],['Thomas Peters','John Clarkson','请愿争取土地','1,196','15艘','土地、自由和自治','区别于奴隶贩运','1800年','哈利法克斯港外及弗里敦港外水域']]
];
assert.deepEqual(Object.keys(data).sort(),['routes','schema','scope','sources']);
assert.equal(data.sources.length,16);assert.equal(new Set(data.sources.map(s=>s.id)).size,16);assert.equal(data.routes.length,3);
const refs=new Map(data.sources.map(s=>[s.id,s]));
const waterGeometry={"B03-1668-NONSUCH-GRAVESEND-RUPERT":[[[61.05,-63.6],[61.45,-66.8],[62.05,-70.2],[62.85,-73.8],[62.95,-75],[62.8,-76.8],[62.75,-78.6],[61.5,-79],[59.5,-79],[57.8,-79.2]],[[55.5,-80.6],[54.2,-80.6],[53.2,-80.4],[52.6,-80.5],[52,-80.1],[51.75,-79.5],[51.72,-79.12]]],"B03-1773-DARTMOUTH-LONDON-BOSTON":[[[51.62,1.7],[51.8,2.1]],[[48,-12],[46.5,-30],[42.45,-69],[42.37,-70.6],[42.37,-70.7]]],"B03-1792-HALIFAX-FREETOWN-BLACK-MIGRATION":[[[44.54,-63.48],[44.4,-63.4],[43.5,-62.7],[22,-35],[12,-27],[8.6,-14.2],[8.55,-13.6],[8.52,-13.24]]]};
const heldFile='docs/research/HISTORICAL_ROUTES_BATCH03_R20_WITHHELD.json';
const held=JSON.parse(read(heldFile));
assert.equal(held.schema,'atlas-withheld-historical-route-research-v1');assert.equal(held.map_eligible,false);
assert.equal(held.scope,'research_only_not_loaded');assert.equal(held.planning_id,'R20');
assert.equal(held.route.id,'B03-1870-CUTTY-SARK-SHANGHAI-LONDON');
assert.equal(held.route.year,1870);assert.equal(held.route.segments,undefined);
assert.equal(held.sources.length,5);assert(!data.routes.some(r=>r.id===held.route.id));
assert(!app.includes(heldFile),'Research-only R20 cannot be fetched by map loader');
// The first withdrawal commit still contains the original four-route file
// unmodified. Its independently verified Git blob is pinned; never read HEAD
// or a moving main for original evidence. The old draft SHA lacked the path in CI.
const archive='5aed64a34d3861426cd99ff025ea455917fb48c3',archiveBlob='5231fafa3d665e6bb9e4538d49d10d536f7058e8';
const originalRaw=cp.execFileSync('git',['show',archive+':'+file],{encoding:'utf8',maxBuffer:32*1024*1024});
assert.equal(cp.execFileSync('git',['hash-object','--stdin'],{input:originalRaw,encoding:'utf8'}).trim(),archiveBlob,'Fixed original four-route archive blob');
const previous=JSON.parse(originalRaw);assert.equal(previous.routes.length,4);assert.equal(previous.sources.length,18);
// Freeze the exact already-corrected three routes, R20 archive, loader,
// cache marker and water audit: this integration is test-only.
const frozen={
 'app.js':'5254d35615bfdc65e11cb65d7ecba7d9d667ef9c',
 'index.html':'60b597ad42d9a5675f570f9008dd69591c94b73e',
 [file]:'45569cacf3a58e7d334f5c069784b06af507e422',
 [heldFile]:'92dcbb12f2a6e5f9459823ee64b19d5c7feb25d5',
 'scripts/audit_historical_routes_batch03_water.py':'2871af4f8258c3029999049d6e3e0bb6832159ca'
};
for(const [path,sha] of Object.entries(frozen)){
 const seam92=pub&&path==='scripts/audit_historical_routes_batch03_water.py'&&fs.existsSync('docs/research/ROUTE_CONTINUITY_GEOMETRY_20261207.json');
 assert.equal(cp.execFileSync('git',pub&&(['app.js','index.html'].includes(path)||seam92)?['rev-parse',published+':'+path]:['hash-object',path],{encoding:'utf8'}).trim(),sha,'Original correction payload changed: '+path);
 if(seam92)assert.equal(cp.execFileSync('git',['hash-object',path],{encoding:'utf8'}).trim(),'57cc9d0bb6e0c8586c56adb6e2f63fb59dee75f0','Only exact reviewed non-polar antimeridian normalization allowed');
}
assert.deepEqual(held.route,previous.routes.find(r=>r.id===held.route.id),'Original R20 dossier preserved exactly');
for(const source of previous.sources){
 const now=refs.get(source.id)||held.sources.find(s=>s.id===source.id);
 assert.deepEqual(now,source,'Original archive record unchanged: '+source.id);
}
for(const source of held.sources)assert.deepEqual(source,previous.sources.find(s=>s.id===source.id));
for(const r of data.routes){
 const original=previous.routes.find(q=>q.id===r.id);
 for(const field of Object.keys(original).filter(k=>!['source_ids','note','cartographic_note','geometry_precision'].includes(k)))
   assert.deepEqual(r[field],original[field],'Only geometry/evidence additions allowed: '+r.id+' '+field);
 assert(r.note.startsWith(original.note),'Original historical account preserved');
 assert.deepEqual(r.source_ids.slice(0,original.source_ids.length),original.source_ids);
}
for(const [id,year,coords,purpose,sourceIds,facts] of checks){
 const r=data.routes.find(r=>r.id===id);
 assert(r);assert.deepEqual(r.coords,coords);assert.deepEqual(r.valid_years,[year]);
 assert.equal(r.year,year);assert.equal(r.start_year,year);assert.equal(r.end_year,year);
 assert.equal(r.route_purpose,purpose);assert.equal(r.route_kind,'documented-endpoints-connection');assert.equal(r.dash_only,true);
 assert.equal(r.area_sqkm,null);assert.equal(r.exclude_from_area_aggregation,true);
 for(const k of ['position_is_historical_survey','historical_control_boundary_verified','territorial_claim','fill_authorized'])assert.equal(r[k],false);
 assert.deepEqual(r.related_event_ids,[]);assert.equal(r.story_id,undefined);assert.deepEqual(r.segments,waterGeometry[id]);assert.equal(r.no_intermediate_stops_implied,true);assert(r.segments.every(s=>s.length>=2));
 assert.deepEqual(r.source_ids,sourceIds.map(x=>'B03-'+x));assert(r.source_ids.every(id=>refs.get(id)?.url.startsWith('https://')));
 const visible=clean(r.note);for(const fact of [...facts,'方向示意','不是船舶实际航迹','经停','折点为海上方向示意，不是历史船位或停靠地点'])assert(visible.includes(fact),id+' public text missing '+fact+': '+visible);
 assert(r.name.includes('→'));
 console.log('PASS',id,visible);
}
assert.equal(refs.get('B03-ROBSON-1752').url.endsWith('#page=107'),true);
assert.equal(refs.get('B03-TNA-TEA').url,'https://www.nationalarchives.gov.uk/explore-the-collection/stories/request-for-compensation-for-the-boston-tea-party/');
assert.equal(refs.get('B03-ROTCH-1774').url,'https://www.gutenberg.org/cache/epub/24321/pg24321-images.html');
assert.equal(refs.get('B03-CSM-ARRIVAL').url,'https://www.colonialsociety.org/publications/4959/tea-ships-arrive');
assert.equal(refs.get('B03-PARKS-MIGRATION').url,'https://parks.canada.ca/culture/designation/evenement-event/migrations-sierra-leone');
assert.equal(held.sources.find(s=>s.id==='B03-RMG-LOG').url,'https://www.rmg.co.uk/collections/archive/rmgc-object-565176');
const allowed=['app.js','index.html',file,'docs/research/HISTORICAL_ROUTES_BATCH03_20261206.md','scripts/test_historical_routes_batch03.cjs','scripts/browser_historical_routes_batch03.py','.github/workflows/historical-routes-batch03.yml','scripts/test_historical_routes_batch02.cjs','scripts/browser_historical_routes_batch02.py',heldFile,'scripts/audit_historical_routes_batch03_water.py','scripts/test_historical_routes_batch01.cjs'].sort();
assert.deepEqual(cp.execFileSync('git',['diff','--name-only',base,pub?published:'HEAD'],{encoding:'utf8'}).trim().split('\n').sort(),allowed,'No unrelated story, chronology, existing route data, shared index, approval or spatial mutation');
// Preserve the existing event coordinates used as modern anchors and prior route source records.
const at=(path,id)=>JSON.parse(read(path)).events.find(e=>e.id===id);
const xy=e=>[e.lat,e.lng];
assert.deepEqual(xy(at('data/atlas-1660-1669.json','1660S-E095')),checks[0][2][1]);
assert.deepEqual(xy(at('data/stories/serial/chronology-preview-t20-eic-parliament-loan-monopoly-1702-1793.json','E18C-T20-1773-BOSTON')),checks[1][2][1]);
assert.deepEqual(xy(at('data/stories/serial/chronology-preview-sierra-leone-1728-1799.json','E18C-SLE-1792-HALIFAX-EMBARK')),checks[2][2][0]);
assert.deepEqual(xy(at('data/stories/serial/chronology-preview-sierra-leone-1728-1799.json','E18C-SLE-1792-FREETOWN-ARRIVAL')),checks[2][2][1]);
const owner=JSON.parse(read('data/stories/serial/index.json')).topics.find(t=>t.id==='E6-T10-HBC');
assert(owner.event_ids.includes('1660S-E095'));assert.equal(owner.status,'published');assert.equal(owner.publication_review,'approved');
// Run actual new loader in an isolated VM against valid and malicious/invalid inputs.
async function load(payload,ok=true,partial=false){
 const event={id:'old-event'},route={id:'old-route'},source={id:'old-source'};
 const buckets=new Map((partial?[1660,1770,1790]:[1660,1770,1790,1870]).map(y=>[y,{events:[event],routes:[route]}]));
 const refs=new Map([[source.id,source]]);
 const warnings=[];
 await vm.runInNewContext('(async()=>{'+app.slice(a,b)+'})()',{
  preview18cReady:true,fetch:async()=>({ok,json:async()=>payload}),serialPreviewByDecade:buckets,sourcesById:refs,
  decadeForYear:y=>Math.floor(y/10)*10,console:{warn:(...x)=>warnings.push(x)}
 });
 for(const d of buckets.values()){assert.equal(d.events.length,1);assert.equal(d.events[0],event);assert.equal(d.routes[0],route);}
 return {ids:[...buckets.values()].flatMap(d=>d.routes.slice(1).map(r=>r.id)).sort(),size:refs.size,warnings};
}
(async()=>{
 const pass=await load(data);assert.deepEqual(pass.ids,checks.map(x=>x[0]).sort());assert.equal(pass.size,17);assert.equal(pass.warnings.length,0);
 for(const corrupt of [
  d=>d.events=[{id:'bad'}],d=>d.routes[1].related_event_ids=['bad'],d=>d.routes[0].coords.push([0,0]),
  d=>d.routes[2].fill_authorized=true,d=>d.routes[0].id='old-route',d=>d.routes[2].source_ids=['bad'],d=>d.routes[2].end_year=1793,
  d=>d.routes[1].story_id='draft',d=>d.sources[0].id='old-source',d=>d.routes.pop(),
  d=>d.routes[2].route_purpose='transatlantic_slave_transport',
  d=>delete d.routes[0].segments,d=>d.routes[0].segments=[d.routes[0].coords],
  d=>d.routes[0].segments=[d.routes[0].segments.flat()],d=>d.routes[1].segments[1][0]=[51.50853,-0.12574],
  d=>d.routes[2].segments[0].splice(2,1),d=>d.routes[2].no_intermediate_stops_implied=false,
  d=>{d.routes[2]=structuredClone(held.route);}
 ]){
  const d=structuredClone(data);corrupt(d);const rejected=await load(d);assert.equal(rejected.ids.length,0);assert.equal(rejected.size,1);assert.equal(rejected.warnings.length,1);
 }
 for(const result of [await load(data,false),await load(data,true,true)]){assert.equal(result.ids.length,0);assert.equal(result.size,1);}
 console.log('PASS batch03 route-only loader all-or-nothing; unchanged events, existing routes, source/approval registry and renderer');
})().catch(e=>{console.error(e);process.exitCode=1});
