/* Editor112 isolated tests: no production data or permissions are changed. */
'use strict';
const clone=x=>JSON.parse(JSON.stringify(x));
const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
async function run({baselineContract,contract,production,fixture,fetcher}){
 const passed=[];
 const ok=(name,condition)=>{if(!condition)throw Error(name);passed.push(name);};
 const rejects=(name,fn,pattern)=>{try{fn();}catch(e){return ok(name,pattern.test(e.message));}throw Error('unexpected acceptance: '+name);};
 const rejectsAsync=async(name,fn,pattern)=>{try{await fn();}catch(e){return ok(name,pattern.test(e.message));}throw Error('unexpected acceptance: '+name);};
 const original=clone(production);
 ok('baseline accepts original catalog',baselineContract.validate(production)===production);
 ok('candidate accepts original catalog unchanged',contract.validate(production)===production&&eq(production,original));
 let comparisons=0;
 for(const r of production.routes)for(let y=1497;y<=1999;y++){
  if(baselineContract.exactYear(r,y)!==contract.exactYear(r,y)||contract.exactYear(r,y)!==r.valid_years.includes(y))throw Error(r.id+' calendar '+y);
  comparisons++;
 }
 ok('all '+comparisons+' original route-year comparisons identical',comparisons===production.routes.length*503);
 await baselineContract.verifySections(production,fetcher);
 await contract.verifySections(production,fetcher);
 ok('original section permissions and anchors unchanged',eq(production,original));
 for(const [label,mutate,pattern] of [
  ['one named vessel',r=>r.observations.forEach(o=>o.vessel='same'),/multi-vessel/],
  ['blank vessel',r=>r.observations[0].vessel='',/multi-vessel/],
  ['unlisted year',r=>r.observations[0].year=1497,/multi-vessel/],
  ['missing observed year',r=>r.observations.shift(),/multi-vessel/],
  ['foreign source',r=>r.observations[0].source_id='missing',/multi-vessel/]
 ]){
  const d=clone(production);mutate(d.routes[0]);
  rejects('baseline rejects '+label,()=>baselineContract.validate(d),pattern);
  rejects('candidate rejects '+label,()=>contract.validate(d),pattern);
 }
 const originalFixture=clone(fixture.catalog);
 rejects('research fixture cannot pass publication gate',()=>contract.validate(fixture.catalog),/approved schematic/);
 const positive=clone(fixture.catalog);positive.routes[0].publication_review='approved';
 rejects('legacy validator rejects annual evidence',()=>baselineContract.validate(positive),/multi-vessel/);
 ok('annual route accepts explicitly approved in-memory fixture',contract.validate(positive)===positive);
 await contract.verifySections(positive,fetcher);
 ok('annual fixture uses real published section and exact link year',true);
 const r=positive.routes[0];
 ok('source research values and direction retained',eq(r.annual_records.map(o=>[o.year,o.value]),[[1690,57],[1691,78]])&&r.endpoint_geography[0].scope==='region'&&r.endpoint_geography[1].scope==='island');
 ok('no fabricated vessels',r.observations.length===0&&r.annual_records.every(o=>!Object.hasOwn(o,'vessel')));
 ok('only two exact years active',Array.from({length:503},(_,i)=>1497+i).filter(y=>contract.exactYear(r,y)).join(',')==='1690,1691');
 const combined={...clone(production),routes:[...clone(production.routes),...clone(positive.routes)],sources:[...clone(production.sources),...clone(positive.sources)]};
 ok('old and new coexist without source or route collision',contract.validate(combined)===combined);
 const exports=clone(positive);exports.routes[0].annual_records.forEach(o=>{o.kind='trade_exports';o.unit='test-unit';});
 ok('trade export shape accepted (synthetic format test only)',contract.validate(exports)===exports);
 for(const [label,mutate,pattern] of [
  ['unrecognized evidence kind',r=>r.evidence_kind='anything',/unknown or mixed/],
  ['implicit alternative',r=>delete r.evidence_kind,/unknown or mixed/],
  ['missing annual rows',r=>delete r.annual_records,/annual records/],
  ['range-only record',r=>{delete r.annual_records[0].year;r.annual_records[0].range=[1682,1688];},/annual record year/],
  ['wide period expanded',r=>{r.valid_years.unshift(1688,1689);r.year=r.start_year=1688;},/annual record for each/],
  ['extra record outside years',r=>r.annual_records[0].year=1689,/annual record year/],
  ['missing year coverage',r=>r.annual_records[1]={...r.annual_records[0],locator:r.annual_records[0].locator+' duplicate transcription'},/annual record for each/],
  ['unproven single year',r=>{r.valid_years=[1690];r.end_year=1690;},/exact observed years/],
  ['source missing',r=>r.annual_records[0].source_id='missing',/annual record year and source/],
  ['locator blank',r=>r.annual_records[0].locator='',/annual record year and source/],
  ['locator without exact year',r=>r.annual_records[0].locator='Graph 4.3 p217',/annual record year and source/],
  ['duplicate citation',r=>r.annual_records.push(clone(r.annual_records[0])),/duplicate annual citation/],
  ['reverse direction',r=>r.annual_records[0].endpoints.reverse(),/directional geography/],
  ['regional total shrunk to port',r=>r.annual_records[0].endpoints[0]={name:'Boston',scope:'port'},/directional geography/],
  ['route endpoint shrunk to port',r=>r.endpoint_geography[0].scope='port',/directional geography/],
  ['route relabeled to port',r=>r.endpoint_labels[0]='Boston',/route endpoint geography/],
  ['route coordinates changed',r=>r.coords[0]=[42,-70],/route endpoint geography/],
  ['endpoint geography missing',r=>delete r.endpoint_geography,/route endpoint geography/],
  ['invented vessel in annual row',r=>r.annual_records[0].vessel='invented',/annual record year/],
  ['mixed vessel observations',r=>r.observations=[{year:1690,vessel:'invented',source_id:r.source_ids[0],locator:'test'}],/must not contain vessel/],
  ['zero movement',r=>r.annual_records[0].value=0,/positive directional/],
  ['negative movement',r=>r.annual_records[0].value=-1,/positive directional/],
  ['fractional arrivals',r=>r.annual_records[0].value=1.5,/positive directional/],
  ['unsupported measure',r=>r.annual_records[0].kind='fleet_share',/positive directional/],
  ['unapproved route',r=>r.publication_review='pending',/approved schematic/],
  ['unauthorized fill',r=>r.fill_authorized=true,/approved schematic/],
  ['story link outside observed years',r=>r.story_links[0].year=1689,/section links/]
 ]){
  const d=clone(positive);mutate(d.routes[0]);rejects(label,()=>contract.validate(d),pattern);
 }
 rejects('unregistered calendar year',()=>contract.validate(positive,{hasYear:y=>y!==1690}),/exact observed years/);
 rejects('route ID already registered',()=>contract.validate(positive,{routeIds:new Set(['LR40'])}),/route ID/);
 rejects('source ID already registered',()=>contract.validate(positive,{sourceIds:new Set(['E111-07'])}),/source/);
 for(const mode of ['unapproved','preview','missing section']){
  const f=async(path,opts)=>{
   const result=await fetcher(path,opts), data=clone(await result.json());
   if(path==='data/stories/serial/index.json'){
    const t=data.topics.find(t=>t.id==='E6-T07-BARBADOS');
    if(mode==='unapproved')t.publication_review='pending';
    if(mode==='preview')t.public_preview=true;
   }else if(mode==='missing section')data.sections=data.sections.filter(s=>s.id!=='lasting-structure');
   return {ok:result.ok,json:async()=>data};
  };
  await rejectsAsync('story '+mode,()=>contract.verifySections(positive,f),mode==='missing section'?/unknown section/:/no published approved story/);
 }
 ok('fixture remains research-only and unchanged',eq(fixture.catalog,originalFixture));
 return {passed,comparisons};
}
module.exports=run;
if(require.main===module){
 const fs=require('node:fs'),cp=require('node:child_process'),path=require('node:path'),Module=require('node:module');
 const root=path.resolve(__dirname,'..'), read=p=>JSON.parse(fs.readFileSync(path.join(root,p),'utf8'));
 const fixture=read('scripts/editor112_annual_route_fixture.json');
 const oldSource=cp.execFileSync('git',['show',fixture.baseline+':js/long-route-contract.js'],{cwd:root,encoding:'utf8'});
 const old=new Module('editor112-baseline');old._compile(oldSource,'editor112-baseline.js');
 run({baselineContract:old.exports,contract:require('../js/long-route-contract.js'),production:read('data/long-running-routes.json'),fixture,fetcher:async p=>({ok:true,json:async()=>read(p)})}).then(result=>{for(const n of result.passed)console.log('PASS '+n);console.log(result.passed.length+' checks; '+result.comparisons+' route-year comparisons');}).catch(e=>{console.error(e);process.exitCode=1;});
}
