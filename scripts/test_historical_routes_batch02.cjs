#!/usr/bin/env node
'use strict';
const assert=require('node:assert/strict'),fs=require('node:fs'),cp=require('node:child_process'),vm=require('node:vm');
const base='622c76b7a562f7ef13a332515e6e98ace94c413f';
const read=p=>fs.readFileSync(p,'utf8'),old=p=>cp.execFileSync('git',['show',base+':'+p],{encoding:'utf8',maxBuffer:32*1024*1024});
const file='data/historical-routes-batch02.json',data=JSON.parse(read(file));
const app=read('app.js'),prior=old('app.js'),begin='  // Public archive-backed route dossiers only:',end='  // Independent historic urban-core date sources;';
// The original isolation proof applies to the original batch02 PR. After its
// publication, later disjoint batches must preserve the exact approved data
// and loader bytes rather than be mistaken for changes to batch02.
const published='e2b1d7ea7df02e43d175d7280b5fa3f2d03da99e';
const descendant=cp.spawnSync('git',['merge-base','--is-ancestor',published,'HEAD']).status===0;
const approved=p=>cp.execFileSync('git',['show',published+':'+p],{encoding:'utf8',maxBuffer:32*1024*1024});
const a=app.indexOf(begin);
let b=app.indexOf(end,a);
assert(a>=0&&b>a);
if(descendant){
 const frozen=approved('app.js'),fa=frozen.indexOf(begin),fb=frozen.indexOf(end,fa);
 assert(fa>=0&&fb>fa);
 const block=frozen.slice(fa,fb);
 b=a+block.length;
 assert.equal(app.slice(a,b),block,'Published batch02 loader changed');
 assert.equal(read(file),approved(file),'Published batch02 evidence/geometry changed');
 assert.equal(read('docs/research/HISTORICAL_ROUTES_BATCH02_20261206.md'),approved('docs/research/HISTORICAL_ROUTES_BATCH02_20261206.md'));
 assert(read('index.html').includes('-atlantic-route-dossiers-batch02-20261206'),'Batch02 app version marker lost');
}else{
 assert.equal(app.slice(0,a)+app.slice(b),prior,'Only isolated loader may change app.js');
 assert.equal(read('index.html').replace('-atlantic-route-dossiers-batch02-20261206',''),old('index.html'));
}
new vm.Script(app,{filename:'app.js'});
const clean=require('../js/atlas-reader-copy.js').clean;
const B=[51.4545,-2.5879],N=[4.57032,6.97427],K=[17.33653,-62.75769],C=[13.08787,-59.61475];
const checks=[
 ['R01-1774-AFRICA-BRISTOL-NEW-CALABAR',[1774],[B,N],'R02B-BRISTOL-247',['No.247','1774','奴隶贸易出程','不同船次']],
 ['R02-1774-1775-AFRICA-NEW-CALABAR-ST-KITTS',[1774,1775],[N,K],'R02B-BRISTOL-247',['No.247','被奴役的非洲人在圣基茨遭到出售','账期','确切起讫日','并非Africa号的返程']],
 ['R03-1767-1768-ELEANOR-CARLISLE-BAY-BRISTOL',[1767,1768],[C,B],'R02B-BRISTOL-AC-MU-2-12D',['AC MU 2 12d','Thomas Whitlock','糖货','目的地','不证明已到港','另一艘船']]
];
assert.deepEqual(Object.keys(data).sort(),['routes','schema','scope','sources']);
assert.equal(data.sources.length,7);assert.equal(new Set(data.sources.map(s=>s.id)).size,7);assert.equal(data.routes.length,3);
const refs=new Map(data.sources.map(s=>[s.id,s]));
assert.equal(refs.get('R02B-BRISTOL-247').url,'https://www.discoveringbristol.org.uk/browse/slavery/mustor-roll52');
assert.equal(refs.get('R02B-BRISTOL-AC-MU-2-12D').url,'https://www.discoveringbristol.org.uk/browse/slavery/bill-of-lading-for-sugar7');
for(const [id,years,coords,archive,facts] of checks){
 const r=data.routes.find(r=>r.id===id);
 assert(r);assert.deepEqual(r.coords,coords);assert.deepEqual(r.valid_years,years);
 assert.equal(r.year,years[0]);assert.equal(r.start_year,years[0]);assert.equal(r.end_year,years.at(-1));
 assert.equal(r.route_kind,'documented-endpoints-connection');assert.equal(r.dash_only,true);
 assert.equal(r.area_sqkm,null);assert.equal(r.exclude_from_area_aggregation,true);
 for(const k of ['position_is_historical_survey','historical_control_boundary_verified','territorial_claim','fill_authorized'])assert.equal(r[k],false);
 assert.deepEqual(r.related_event_ids,[]);assert.equal(r.story_id,undefined);assert.equal(r.segments,undefined);
 assert(r.source_ids.includes(archive));assert(r.source_ids.every(id=>refs.get(id)?.url.startsWith('https://')));
 assert(!r.source_ids.includes(id.startsWith('R03')?'R02B-BRISTOL-247':'R02B-BRISTOL-AC-MU-2-12D'));
 const visible=clean(r.note);for(const fact of [...facts,'方向示意','不是船舶实际航迹','经停'])assert(visible.includes(fact),id+' public text missing '+fact+': '+visible);
 assert(r.name.includes('→'));
 console.log('PASS',id,visible);
}
const allowed=['app.js','index.html',file,'docs/research/HISTORICAL_ROUTES_BATCH02_20261206.md','scripts/test_historical_routes_batch02.cjs','scripts/browser_historical_routes_batch02.py','.github/workflows/historical-routes-batch02.yml'].sort();
if(!descendant)assert.deepEqual(cp.execFileSync('git',['diff','--name-only',base,'HEAD'],{encoding:'utf8'}).trim().split('\n').sort(),allowed,'No unrelated story, chronology, shared index or spatial mutation');
// Run the exact inserted loader (not a second mock implementation) in an isolated VM.
async function load(payload,ok=true){
 const event={id:'old-event'},route={id:'old-route'},source={id:'old-source'};
 const buckets=new Map([1760,1770].map(y=>[y,{events:[event],routes:[route]}]));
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
 const pass=await load(data);assert.deepEqual(pass.ids,checks.map(x=>x[0]).sort());assert.equal(pass.size,8);assert.equal(pass.warnings.length,0);
 for(const corrupt of [
  d=>d.events=[{id:'bad'}],d=>d.routes[1].related_event_ids=['bad'],d=>d.routes[0].coords.push([0,0]),
  d=>d.routes[2].fill_authorized=true,d=>d.routes[0].id='old-route',d=>d.routes[2].source_ids=['bad'],d=>d.routes[2].end_year=1774,
  d=>d.routes[1].story_id='draft',d=>d.sources[0].id='old-source',d=>d.routes.pop()
 ]){
  const d=structuredClone(data);corrupt(d);const rejected=await load(d);assert.equal(rejected.ids.length,0);assert.equal(rejected.size,1);assert.equal(rejected.warnings.length,1);
 }
 const missing=await load(data,false);assert.equal(missing.ids.length,0);assert.equal(missing.size,1);
 console.log('PASS route-only loader all-or-nothing; unchanged events, existing routes, source/approval registry and renderer');
})().catch(e=>{console.error(e);process.exitCode=1});
