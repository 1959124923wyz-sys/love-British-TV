#!/usr/bin/env node
'use strict';
const assert=require('node:assert/strict'),fs=require('node:fs'),cp=require('node:child_process');
const c=require('../../js/long-route-contract.js'),geo=require('../../js/voyage-geometry.js');
const get=p=>JSON.parse(fs.readFileSync(p,'utf8')),clone=x=>JSON.parse(JSON.stringify(x));
const bundle=get('.github/qa/editor114-atlantic-evidence.json'),live=get('data/long-running-routes.json'),manifest=get('data/stories/serial/index.json');
const years={"LR10":[1750,1764,1769],"LR08":[1675,1680,1697,1698,1708,1714],"LR09":[1700,1705,1744,1800],"LR05":[1750,1768],"LR06":[1744,1776,1799],"LR07":[1708,1714]};
const paths=[".github/qa/audit_editor114_atlantic_water.py",".github/qa/browser_editor114_atlantic.py",".github/qa/editor114-atlantic-evidence.json",".github/qa/prepare_editor114_atlantic.cjs",".github/qa/test_editor114_atlantic_all.cjs",".github/workflows/editor114-atlantic-release.yml","docs/research/EDITOR114_ATLANTIC_RELEASE_20261207.md"];
function project(){
 const add=clone(bundle.catalog);
 // The only approved flags are in-memory in the isolated Playwright fixture.
 for(const r of add.routes)r.publication_review='approved';
 const catalog={...live,sources:[...live.sources,...add.sources],routes:[...live.routes,...add.routes]},articles={};
 for(const d of bundle.article_deltas){
  const a=articles[d.article_file]??=clone(get(d.article_file)),s=a.sections.find(s=>s.id===d.section_id);
  assert(s);s.paragraphs.push(...d.append_paragraphs);s.source_keys.push(...d.append_source_keys);
  a.sources.push(...d.append_sources);a.topic_source_claims.push(d.append_claim);
 }
 return {catalog,articles};
}
async function main(){
 assert.equal(bundle.base_sha,'034a56e0e5bbf421ff77403a67cfc5e93f5a6fe6');
 assert.equal(bundle.status,'research_only_not_map_eligible');
 assert.throws(()=>c.validate(bundle.catalog),/Long route contract/);
 assert.deepEqual(cp.execFileSync('git',['diff','--name-only','a54ebe7836158b0f5648410ec7fd6170f917e4ba','HEAD'],{encoding:'utf8'}).trim().split('\n').sort(),paths);
 assert.equal(cp.execFileSync('git',['hash-object','data/long-running-routes.json'],{encoding:'utf8'}).trim(),bundle.baseline_catalog_blob);
 assert.deepEqual(live.routes.map(r=>r.id),['LR01','LR04-MADRAS','LR04-CALCUTTA']);
 assert.deepEqual(bundle.catalog.routes.map(r=>r.id),Object.keys(years));
 assert.equal(bundle.held[0].id,'LR02');assert.equal(bundle.held[0].status,'hold_no_approved_geometry');
 assert(bundle.held[0].leads.every(x=>x.status==='hold'));
 const fixture=project();c.validate(fixture.catalog);
 assert.deepEqual(fixture.catalog.routes.slice(0,live.routes.length),live.routes);
 assert.deepEqual(fixture.catalog.sources.slice(0,live.sources.length),live.sources);
 const pipe=cp.execFileSync(process.execPath,[__filename,'--fixture'],{maxBuffer:16*1024*1024});
 assert(pipe.equals(Buffer.from(JSON.stringify(fixture),'utf8')));
 assert.deepEqual(JSON.parse(pipe.toString('utf8')),fixture);
 const reader=async p=>({ok:fs.existsSync(p),json:async()=>fixture.articles[p]||get(p)});
 await c.verifySections(fixture.catalog,reader);
 const tokens=a=>a.sections.flatMap(s=>s.paragraphs.flatMap(p=>Array.from(p.matchAll(/\[\[([^\]]+)\]\]/g),m=>m[1])));
 let count=0,edges=0;
 for(const r of bundle.catalog.routes){
  const d=bundle.article_deltas.find(x=>x.route_id===r.id),e=bundle.evidence_ledger.find(x=>x.id===r.id),old=get(d.article_file),a=fixture.articles[d.article_file],t=manifest.topics.find(x=>x.id===d.story_id);
  assert(e);assert.equal(t.status,'published');assert.equal(t.publication_review,'approved');assert.equal(t.article_file,d.article_file);assert(t.event_ids.includes(d.ordinary_story_event));
  assert.equal(cp.execFileSync('git',['hash-object',d.article_file],{encoding:'utf8'}).trim(),d.baseline_blob);
  assert.equal(r.publication_review,'not_submitted');assert.equal(d.append_claim.publication_approval,false);
  assert.deepEqual(r.valid_years,years[r.id]);assert.equal(r.segments.length,1);assert.deepEqual(r.gap_notes,[]);
  assert.deepEqual(r.coords,[r.segments[0][0],r.segments[0].at(-1)]);assert.deepEqual(geo.routeGeometryForDisplay(r),r.segments);
  assert.equal(geo.routeDisplayNote(r),r.note);assert.deepEqual(r.related_event_ids,[]);
  assert(!/留白|缺段|方向示意|非船位|QA ONLY/.test(r.note+r.exploitation_mechanism+d.append_paragraphs.join('')));
  assert.equal(r.story_links.length,1);assert.equal(r.story_links[0].story_id,d.story_id);assert.equal(r.story_links[0].section_id,d.section_id);
  assert(d.append_source_keys.every(k=>r.source_ids.includes(k)));
  const byArrival=['LR08','LR09','LR10'].includes(r.id);
  assert.deepEqual(r.observations.filter(o=>o.source_id.startsWith(r.id+'-SV-')).map(o=>[o.year,o.vessel,o.source_id]),e.voyage_records.map(v=>[Number((byArrival?v.first_landing_date:v.departure_date_or_year).slice(0,4)),v.ship,r.id+'-SV-'+v.voyage_id]));
  assert.deepEqual(tokens(a),tokens(old));assert.equal(a.sections.length,old.sections.length);assert.equal(a.start_year,old.start_year);assert.equal(a.end_year,old.end_year);
  for(let y=1497;y<=1999;y++)assert.equal(c.exactYear(r,y),years[r.id].includes(y));
  count+=r.observations.length;edges+=r.segments[0].length-1;
 }
 assert.equal(count,21);assert.equal(edges,61);assert.equal(Object.keys(fixture.articles).length,5);
 const lr10=bundle.evidence_ledger.find(e=>e.id==='LR10');
 assert.deepEqual(lr10.voyage_records.map(v=>[v.voyage_id,v.embarkation_place_recorded,v.first_landing_date,v.first_landing_place_recorded]),[[17258,'Calabar','1750-10-15','St. Kitts, port unspecified'],[17563,'Anomabu; New Calabar','1764-11-12','St. Kitts, port unspecified'],[17713,'Calabar','1769-10-15','St. Kitts, port unspecified']]);
 assert.equal(lr10.voyage_records[1].report_date,'1765-01-22');assert.equal(lr10.voyage_records[1].mixed_embarkation,true);
 const badger=bundle.upstream_LR05_07_followup.additional_observation;
 assert.equal(badger.ship,'Badger');assert.equal(badger.captain,'Peter Potter');assert.equal(badger.voyage_id,null);assert.equal(badger.departure_year,1776);
 assert.equal(badger.african_presence_by,'1776-10-15');assert.equal(badger.original_image_read,false);assert.equal(badger.publication_approval,false);
 assert.deepEqual(badger.archive_refs,['D/DAV/10/1/1','D/DAV/10/1/2','D/DAV/10/1/3']);
 const lr06=bundle.catalog.routes.find(r=>r.id==='LR06');
 assert.deepEqual(lr06.observations.filter(o=>o.source_id===badger.source_id).map(o=>[o.year,o.vessel]),[[1776,'Badger']]);
 for(const h of bundle.upstream_LR05_07_followup.held_candidates){assert(h.status.startsWith('hold'));assert(!bundle.catalog.routes.find(r=>r.id===h.route_id).observations.some(o=>o.vessel===h.ship));}
 for(const [p,a] of Object.entries(fixture.articles)){
  const reversed=clone(a),old=get(p),ds=bundle.article_deltas.filter(d=>d.article_file===p);
  assert.equal(new Set(a.sources.map(s=>s.id)).size,a.sources.length);
  for(const d of [...ds].reverse()){
   const s=reversed.sections.find(s=>s.id===d.section_id);
   assert.equal(new Set(s.source_keys).size,s.source_keys.length);
   assert.deepEqual(s.paragraphs.splice(-d.append_paragraphs.length),d.append_paragraphs);
   assert.deepEqual(s.source_keys.splice(-d.append_source_keys.length),d.append_source_keys);
   assert.deepEqual(reversed.sources.splice(-d.append_sources.length),d.append_sources);
   assert.deepEqual(reversed.topic_source_claims.pop(),d.append_claim);
  }
  assert.deepEqual(reversed,old,'exact append-only reverse '+p);
 }
 const app=fs.readFileSync('app.js','utf8'),slice=app.slice(app.indexOf('function publicMapRoutesAtYear('),app.indexOf('function routeAuditCatalog('));
 const select=new Function('longRoutes','window','drakeCircumnavigation','seventeenthRoutesForWindow','occurredByYear',slice+'\nreturn publicMapRoutesAtYear;')(fixture.catalog.routes,{AtlasLongRoutes:c},null,()=>[{id:'old-route',coords:[[1,2],[3,4]]}],()=>true);
 for(const mode of ['year','rolling4','decade'])for(let y=1600;y<=1999;y++)assert.deepEqual(select(y,{},mode).map(r=>r.id),['old-route',...fixture.catalog.routes.filter(r=>r.valid_years.includes(y)).map(r=>r.id)]);
 const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 for(const a of bundle.catalog.routes)for(const b of bundle.catalog.routes)if(a.id<b.id&&a.valid_years.some(y=>b.valid_years.includes(y))){
  assert(!a.coords.some(x=>b.coords.some(y=>same(x,y))),'coincident endpoint '+a.id+' '+b.id);
  const ea=a.segments[0].slice(1).map((p,i)=>[a.segments[0][i],p]),eb=b.segments[0].slice(1).map((p,i)=>[b.segments[0][i],p]);
  assert(!ea.some(x=>eb.some(y=>same(x,y)||same(x,[y[1],y[0]]))),'coincident edge');
 }
 for(const id of Object.keys(years))for(const mutate of [
  r=>{r.segments=[r.segments[0].slice(0,2),r.segments[0].slice(2)];},
  r=>{r.valid_years.push(1999);r.end_year=1999;},
  r=>{r.story_links[0].year=1999;},
  r=>{delete r.cartographic_note;},
  r=>{r.publication_review='not_submitted';},
  r=>{r.observations[0].source_id='unknown';}
 ]){const bad=clone(fixture.catalog);mutate(bad.routes.find(r=>r.id===id));assert.throws(()=>c.validate(bad),/Long route contract/);}
 const bad=clone(fixture.catalog);bad.routes.find(r=>r.id==='LR10').story_links[0].section_id='nonexistent-section';await assert.rejects(()=>c.verifySections(bad,reader),/unknown section/);
 console.log('PASS six candidates, 21 route observations, 20 route-years, 61 edges, five exact reversible article projections, 1200 calendar checks, 37 negative controls; no production writes');
}
if(process.argv.includes('--fixture'))process.stdout.write(JSON.stringify(project()),'utf8',err=>{if(err){console.error(err);process.exitCode=1;}});
else main().catch(e=>{console.error(e);process.exitCode=1;});
