#!/usr/bin/env node
'use strict';
const assert=require('node:assert/strict'),fs=require('node:fs'),cp=require('node:child_process');
const c=require('../../js/long-route-contract.js'),geo=require('../../js/voyage-geometry.js');
const get=p=>JSON.parse(fs.readFileSync(p,'utf8')),clone=x=>JSON.parse(JSON.stringify(x));
const bundle=get('.github/qa/editor99-atlantic-corridors-candidate.json'),live=get('data/long-running-routes.json'),manifest=get('data/stories/serial/index.json');
function project(){
 const add=clone(bundle.catalog);
 for(const r of add.routes)r.publication_review='approved'; // test response only
 const catalog={...live,sources:[...live.sources,...add.sources],routes:[...live.routes,...add.routes]},articles={};
 // Group by article file so separate sections in the same story never overwrite one another.
 for(const d of bundle.article_deltas){
  const a=articles[d.article_file]??=clone(get(d.article_file)),s=a.sections.find(s=>s.id===d.section_id);
  assert(s);s.paragraphs.push(...d.append_paragraphs);s.source_keys.push(...d.append_source_keys);
  a.sources.push(...d.append_sources);a.topic_source_claims.push(d.append_claim);
 }
 return {catalog,articles};
}
async function main(){
 assert.equal(bundle.status,'research_only_not_map_eligible');
 assert.throws(()=>c.validate(bundle.catalog),/Long route contract/);
 const paths=['.github/qa/editor99-atlantic-corridors-candidate.json','.github/qa/test_editor99_atlantic_corridors.cjs','.github/qa/browser_editor99_atlantic_corridors.py','.github/qa/audit_editor99_atlantic_water.py','.github/workflows/editor99-atlantic-corridors-isolated.yml','docs/research/EDITOR99_LR05_LR07_ATLANTIC_ISOLATED_20261207.md'].sort();
 assert.deepEqual(cp.execFileSync('git',['diff','--name-only',bundle.base_sha,'HEAD'],{encoding:'utf8'}).trim().split('\n').sort(),paths);
 const fixture=project();c.validate(fixture.catalog);
 assert.deepEqual(fixture.catalog.routes.slice(0,live.routes.length),live.routes);assert.deepEqual(fixture.catalog.sources.slice(0,live.sources.length),live.sources);
 assert.deepEqual(live.routes.map(r=>r.id),['LR01','LR04-MADRAS','LR04-CALCUTTA']);
 const pipe=cp.execFileSync(process.execPath,[__filename,'--fixture'],{maxBuffer:16*1024*1024});
 assert(pipe.equals(Buffer.from(JSON.stringify(fixture),'utf8')));assert.deepEqual(JSON.parse(pipe.toString('utf8')),fixture);
 await c.verifySections(fixture.catalog,async p=>({ok:fs.existsSync(p),json:async()=>fixture.articles[p]||get(p)}));
 const years={LR05:[1750,1768],LR06:[1744,1776,1799],LR07:[1708,1714]},ids={LR05:[17258,17713],LR06:[90128,80405],LR07:[20356,78901]};
 assert.deepEqual(bundle.catalog.routes.map(r=>r.id),Object.keys(years));
 // Check the additional archive-backed observation independently of the six SV identities.
 const follow=bundle.followup,original=JSON.parse(cp.execFileSync('git',['show',follow.base_candidate_sha+':.github/qa/editor99-atlantic-corridors-candidate.json'],{encoding:'utf8'}));
 assert.equal(follow.approval,false);assert.equal(follow.core_recheck.length,6);
 assert.deepEqual(bundle.evidence_ledger,original.evidence_ledger);
 assert.deepEqual(follow.core_recheck.map(x=>x.voyage_id),[17258,17713,90128,80405,20356,78901]);
 assert(follow.core_recheck.every(x=>x.original_image_read===false));
 function validateArchive(x){
  assert.equal(x.route_id,'LR06');assert.equal(x.ship,'Badger');assert.equal(x.captain,'Peter Potter');
  assert.equal(x.expedition_key,'Badger|Peter Potter|1776');assert.equal(x.voyage_id,null);
  assert.equal(x.departure_port,'Liverpool');assert.equal(x.departure_year,1776);assert.equal(x.departure_day,null);
  assert.equal(x.african_region,'Cameroons');assert.equal(x.african_arrival_year,1776);assert.equal(x.african_arrival_day,null);
  assert.equal(x.african_presence_by,'1776-10-15');assert.equal(x.american_landing_year,1777);assert.equal(x.american_first_landing_date,null);
  assert.deepEqual(x.archive_refs,['D/DAV/10/1/1','D/DAV/10/1/2','D/DAV/10/1/3']);
  assert.equal(x.original_image_read,false);assert.equal(x.publication_approval,false);
  assert.equal(x.status,'isolated_overlay_candidate_not_approved');assert.deepEqual(x.does_not_match,[90128,80405]);
 }
 const b=follow.additional_observation;validateArchive(b);
 for(const patch of [{ship:'Pardoe'},{captain:'John Cooper'},{voyage_id:90128},{departure_year:1777},{african_arrival_day:'1776-07-09'},{original_image_read:true},{publication_approval:true},{archive_refs:['D/DAV/3/2']},{departure_port:'Bristol'}]){
  assert.throws(()=>validateArchive({...b,...patch}));
 }
 for(const h of follow.held_candidates){
  assert(h.status.startsWith('hold'));assert.equal(h.original_image_read,false);
  const route=bundle.catalog.routes.find(r=>r.id===h.route_id);
  assert(!route.observations.some(o=>o.vessel===h.ship),'held voyage promoted '+h.ship);
 }
 for(const r of bundle.catalog.routes){
  const old=original.catalog.routes.find(x=>x.id===r.id);
  assert.deepEqual(r.segments,old.segments);assert.deepEqual(r.coords,old.coords);
  if(r.id!=='LR06')assert.deepEqual(r,old);
  else {
   assert.deepEqual(r.observations.filter(o=>o.source_id!==b.source_id),old.observations);
   assert.equal(r.observations.filter(o=>o.source_id===b.source_id).length,1);
   assert(r.observations.some(o=>o.source_id===b.source_id&&o.year===b.departure_year&&o.vessel===b.ship));
   assert.deepEqual(r.source_ids.slice(0,-1),old.source_ids);
   for(const year of [1757,1773,1774,1775,1777,1800])assert(!c.exactYear(r,year));
  }
 }
 assert.deepEqual(bundle.catalog.sources.slice(0,-1),original.catalog.sources);
 assert.equal(bundle.catalog.sources.at(-1).id,b.source_id);
 assert.equal(bundle.article_deltas.find(d=>d.route_id==='LR06').append_claim.publication_approval,false);
 console.log('PASS archive identity: one additional 1776 observation, six unchanged SV records, '+follow.held_candidates.length+' held leads, nine identity/depth negatives and six excluded years');
 let edges=0;
 for(const r of bundle.catalog.routes){
  const d=bundle.article_deltas.find(x=>x.route_id===r.id),e=bundle.evidence_ledger.find(x=>x.id===r.id),meta=manifest.topics.find(t=>t.id===d.story_id);
  assert.equal(meta.status,'published');assert.equal(meta.publication_review,'approved');assert.equal(meta.article_file,d.article_file);assert(meta.event_ids.includes(d.ordinary_story_event));
  assert.equal(cp.execFileSync('git',['hash-object',d.article_file],{encoding:'utf8'}).trim(),d.baseline_blob);
  assert.equal(r.publication_review,'not_submitted');assert.equal(d.append_claim.publication_approval,false);
  assert.deepEqual(r.valid_years,years[r.id]);assert.deepEqual(e.voyage_records.map(v=>v.voyage_id),ids[r.id]);
  assert.deepEqual(r.observations.filter(o=>o.source_id.startsWith(r.id+'-SV-')).map(o=>[o.year,o.vessel,o.source_id]),e.voyage_records.map(v=>[Number(v.departure_date_or_year.slice(0,4)),v.ship,r.id+'-SV-'+v.voyage_id]));
  assert(e.voyage_records.every(v=>v.origin_imp&&v.embarkation_place_recorded&&v.first_landing_date));assert.equal(r.segments.length,1);
  assert.deepEqual(r.gap_notes,[]);assert.deepEqual(r.coords,[r.segments[0][0],r.segments[0].at(-1)]);assert.deepEqual(geo.routeGeometryForDisplay(r),r.segments);
  assert.equal(geo.routeDisplayNote(r),r.note);assert.deepEqual(r.related_event_ids,[]);
  assert(!/留白|缺段|方向示意|非船位|QA ONLY/.test(r.note+r.exploitation_mechanism+d.append_paragraphs.join('')));
  assert.deepEqual(r.story_links,[{story_id:d.story_id,section_id:d.section_id,year:years[r.id][0]}]);
  assert(d.append_source_keys.every(k=>r.source_ids.includes(k)));
  for(let y=1497;y<=1999;y++)assert.equal(c.exactYear(r,y),years[r.id].includes(y));
  edges+=r.segments[0].length-1;
 }
 assert.equal(edges,36);assert.equal(Object.keys(fixture.articles).length,2);
 // Reverse every append, in reverse order, and demand entire original article equality.
 for(const [p,a] of Object.entries(fixture.articles)){
  const old=get(p),reversed=clone(a),ds=bundle.article_deltas.filter(d=>d.article_file===p);
  assert.equal(new Set(a.sources.map(s=>s.id)).size,a.sources.length);
  for(const d of [...ds].reverse()){
   const s=reversed.sections.find(s=>s.id===d.section_id),n=d.append_paragraphs.length,k=d.append_source_keys.length;
   assert.deepEqual(s.paragraphs.splice(-n),d.append_paragraphs);
   assert.deepEqual(s.source_keys.splice(-k),d.append_source_keys);
   assert.deepEqual(reversed.sources.splice(-d.append_sources.length),d.append_sources);
   assert.deepEqual(reversed.topic_source_claims.pop(),d.append_claim);
  }
  assert.deepEqual(reversed,old,'exact reversible append-only projection '+p);
 }
 const app=fs.readFileSync('app.js','utf8'),slice=app.slice(app.indexOf('function publicMapRoutesAtYear('),app.indexOf('function routeAuditCatalog('));
 const select=new Function('longRoutes','window','drakeCircumnavigation','seventeenthRoutesForWindow','occurredByYear',slice+'\nreturn publicMapRoutesAtYear;')(fixture.catalog.routes,{AtlasLongRoutes:c},null,()=>[{id:'old-route',coords:[[1,2],[3,4]]}],()=>true);
 for(const mode of ['year','rolling4','decade'])for(let y=1600;y<=1999;y++)assert.deepEqual(select(y,{},mode).map(r=>r.id),['old-route',...fixture.catalog.routes.filter(r=>r.valid_years.includes(y)).map(r=>r.id)]);
 for(const mutate of [
  r=>{r.segments=[r.segments[0].slice(0,2),r.segments[0].slice(2)];},
  r=>{r.valid_years.push(1801);r.end_year=1801;},
  r=>{r.story_links[0].year=1769;},
  r=>{delete r.cartographic_note;},
  r=>{r.publication_review='not_submitted';}
 ]){const bad=clone(fixture.catalog);mutate(bad.routes.find(r=>r.id==='LR05'));assert.throws(()=>c.validate(bad),/Long route contract/);}
 console.log('PASS LR05–07: 6 SV records + 1 archival observation, 7 departure years, 36 edges, 3 deltas / 2 complete articles; 1200 mode/year checks and 5 negatives; production unchanged');
}
if(process.argv.includes('--fixture'))process.stdout.write(JSON.stringify(project()),'utf8',err=>{if(err){console.error(err);process.exitCode=1;}});
else main().catch(e=>{console.error(e);process.exitCode=1;});
