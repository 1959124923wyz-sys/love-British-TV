#!/usr/bin/env node
'use strict';
const assert=require('node:assert/strict'),fs=require('node:fs'),cp=require('node:child_process');
const c=require('../../js/long-route-contract.js'),geo=require('../../js/voyage-geometry.js');
const p='.github/qa/editor104-lr10-candidate.json',bundle=JSON.parse(fs.readFileSync(p,'utf8'));
const get=p=>JSON.parse(fs.readFileSync(p,'utf8'));
const clone=x=>JSON.parse(JSON.stringify(x));
const live=get('data/long-running-routes.json'),manifest=get('data/stories/serial/index.json');
function project(){
 const add=clone(bundle.catalog);
 // Approval exists ONLY inside the isolated response. The on-disk candidate fails the real gate.
 for(const r of add.routes)r.publication_review='approved';
 const catalog={...live,sources:[...live.sources,...add.sources],routes:[...live.routes,...add.routes]};
 const articles={};
 for(const d of bundle.article_deltas){
  const original=get(d.article_file),a=clone(original),section=a.sections.find(s=>s.id===d.section_id);
  assert(section);section.paragraphs.push(...d.append_paragraphs);section.source_keys.push(...d.append_source_keys);
  a.sources.push(...d.append_sources);a.topic_source_claims.push(d.append_claim);
  articles[d.article_file]=a;
 }
 return {catalog,articles};
}

async function main(){
 assert.equal(bundle.status,'research_only_not_map_eligible');
 assert.throws(()=>c.validate(bundle.catalog),/Long route contract/);
 const mode=process.env.ATLAS_BASELINE||'main',baseline=bundle.baselines[mode];assert(baseline);
 assert.equal(cp.execFileSync('git',['rev-parse','HEAD'],{encoding:'utf8'}).trim(),baseline.sha,'exact untouched baseline worktree');
 assert.equal(cp.execFileSync('git',['diff','HEAD','--name-only'],{encoding:'utf8'}).trim(),'','no tracked mutation');
 const fixture=project();c.validate(fixture.catalog);
 // Exercise the exact child-process pipe used by browser QA, including EOF.
 // The old forced process.exit truncated the payload mid-article at char 48492.
 const pipe=cp.execFileSync(process.execPath,[__filename,'--fixture'],{maxBuffer:16*1024*1024});
 const expectedPayload=Buffer.from(JSON.stringify(fixture),'utf8');
 assert(pipe.equals(expectedPayload),'complete UTF-8 fixture stdout bytes');
 assert.deepEqual(JSON.parse(pipe.toString('utf8')),fixture,'complete fixture pipe round-trip');
 console.log('PASS fixture pipe EOF: '+pipe.length+' UTF-8 bytes, '+Object.keys(fixture.articles).length+' complete articles');
 const readFixture=async path=>({ok:fs.existsSync(path),json:async()=>fixture.articles[path]||get(path)});
 await c.verifySections(fixture.catalog,readFixture);
 const expectedYears={LR10:[1750,1764,1769]};
 const expectedIds={LR10:[17258,17563,17713]};
 assert.deepEqual(bundle.catalog.routes.map(r=>r.id),Object.keys(expectedYears));assert(!live.routes.some(r=>r.id in expectedYears));
 assert.deepEqual(live.routes.map(r=>r.id),['LR01','LR04-MADRAS','LR04-CALCUTTA'],'baseline official long routes');
 assert.deepEqual(fixture.catalog.routes.slice(0,live.routes.length),live.routes);assert.deepEqual(fixture.catalog.sources.slice(0,live.sources.length),live.sources);
 const tokens=a=>a.sections.flatMap(s=>s.paragraphs.flatMap(p=>Array.from(p.matchAll(/\[\[([^\]]+)\]\]/g),m=>m[1])));
 let total=0;
 for(const r of bundle.catalog.routes){
  const d=bundle.article_deltas.find(x=>x.route_id===r.id),e=bundle.evidence_ledger.find(x=>x.id===r.id),old=get(d.article_file),a=fixture.articles[d.article_file],meta=manifest.topics.find(t=>t.id===d.story_id);
  assert.equal(meta.status,'published');assert.equal(meta.publication_review,'approved');assert.equal(meta.article_file,d.article_file);assert(meta.event_ids.includes(d.ordinary_story_event));
  assert.equal(cp.execFileSync('git',['hash-object',d.article_file],{encoding:'utf8'}).trim(),baseline.blob);
  assert.equal(r.publication_review,'not_submitted');
  assert.deepEqual(e.voyage_records.map(v=>[v.voyage_id,v.embarkation_place_recorded,v.first_landing_date,v.first_landing_place_recorded]),[[17258,'Calabar','1750-10-15','St. Kitts, port unspecified'],[17563,'Anomabu; New Calabar','1764-11-12','St. Kitts, port unspecified'],[17713,'Calabar','1769-10-15','St. Kitts, port unspecified']]);
  assert.equal(e.voyage_records[1].report_date,'1765-01-22');assert.equal(e.voyage_records[1].mixed_embarkation,true);
  assert.equal(d.ordinary_story_event,'1690S-E022');assert.equal(d.section_id,'law-and-resistance');assert.equal(d.story_id,'E6-T07-LEEWARD');assert.equal(d.append_paragraphs.length,2);
assert.deepEqual(r.valid_years,expectedYears[r.id]);assert.deepEqual(e.voyage_records.map(v=>v.voyage_id),expectedIds[r.id]);
  assert.deepEqual(r.observations.map(o=>[o.year,o.vessel,o.source_id]),e.voyage_records.map(v=>[Number(v.first_landing_date.slice(0,4)),v.ship,r.id+'-SV-'+v.voyage_id]));total+=r.observations.length;
  assert.equal(r.segments.length,1);assert.deepEqual(r.gap_notes,[]);assert.deepEqual(r.coords,[r.segments[0][0],r.segments[0].at(-1)]);assert.deepEqual(geo.routeGeometryForDisplay(r),r.segments);
  assert.equal(geo.routeDisplayNote(r),r.note);assert.deepEqual(r.related_event_ids,[]);assert(!/留白|缺段|方向示意|非船位|QA ONLY/.test(r.note+' '+r.exploitation_mechanism+d.append_paragraphs.join('')));
  assert.equal(r.story_links.length,1);assert.equal(r.story_links[0].story_id,d.story_id);assert.equal(r.story_links[0].section_id,d.section_id);
  assert.deepEqual(tokens(a),tokens(old));assert.equal(a.sections.length,old.sections.length);assert.equal(a.start_year,old.start_year);assert.equal(a.end_year,old.end_year);
  assert.deepEqual(a.sources.slice(0,old.sources.length),old.sources);assert.equal(new Set(a.sources.map(s=>s.id)).size,a.sources.length);assert.deepEqual(a.topic_source_claims.slice(0,old.topic_source_claims.length),old.topic_source_claims);
  const prior=old.sections.find(s=>s.id===d.section_id),next=a.sections.find(s=>s.id===d.section_id);assert.deepEqual(next.paragraphs.slice(0,prior.paragraphs.length),prior.paragraphs);assert.deepEqual(next.source_keys.slice(0,prior.source_keys.length),prior.source_keys);assert.equal(new Set(next.source_keys).size,next.source_keys.length);
  const reversed=clone(a),sec=reversed.sections.find(s=>s.id===d.section_id);sec.paragraphs.splice(prior.paragraphs.length);sec.source_keys.splice(prior.source_keys.length);reversed.sources.splice(old.sources.length);reversed.topic_source_claims.pop();assert.deepEqual(reversed,old,'append-only article projection');
  assert.equal(d.append_claim.publication_approval,false);assert(d.append_source_keys.every(k=>r.source_ids.includes(k)));
  for(let y=1497;y<=1999;y++)assert.equal(c.exactYear(r,y),expectedYears[r.id].includes(y));
 }
 assert.equal(total,3);
 const selector=fs.readFileSync('app.js','utf8'),slice=selector.slice(selector.indexOf('function publicMapRoutesAtYear('),selector.indexOf('function routeAuditCatalog('));
 const select=new Function('longRoutes','window','drakeCircumnavigation','seventeenthRoutesForWindow','occurredByYear',slice+'\nreturn publicMapRoutesAtYear;')(fixture.catalog.routes,{AtlasLongRoutes:c},null,()=>[{id:'old-route',coords:[[1,2],[3,4]]}],()=>true);
 for(const mode of ['year','rolling4','decade'])for(let y=1600;y<=1999;y++)assert.deepEqual(select(y,{},mode).map(r=>r.id),['old-route',...fixture.catalog.routes.filter(r=>r.valid_years.includes(y)).map(r=>r.id)]);
 for(const mutate of [
  d=>{const r=d.routes.find(r=>r.id==='LR10');r.segments=[r.segments[0].slice(0,2),r.segments[0].slice(2)];},
  d=>{const r=d.routes.find(r=>r.id==='LR10');r.valid_years.push(1770);r.end_year=1770;},
  d=>{const r=d.routes.find(r=>r.id==='LR10');r.segments[0][1]=[0,-179];},
  d=>{const r=d.routes.find(r=>r.id==='LR10');r.story_links[0].year=1765;},
  d=>{const r=d.routes.find(r=>r.id==='LR10');delete r.cartographic_note;}
 ]){const bad=clone(fixture.catalog);mutate(bad);assert.throws(()=>c.validate(bad),/Long route contract/);}
 console.log('PASS isolated LR10: 3 records, 3 exact arrival years, 1 append-only proposal, all 1200 mode/year checks, 5 negative controls; original production files unchanged');
}
if(process.argv.includes('--fixture')){
 // A pipe is asynchronous. Let Node finish draining stdout and exit naturally.
 process.stdout.write(JSON.stringify(project()),'utf8',err=>{if(err){console.error(err);process.exitCode=1;}});
}else{
 main().catch(e=>{console.error(e);process.exitCode=1});
}
