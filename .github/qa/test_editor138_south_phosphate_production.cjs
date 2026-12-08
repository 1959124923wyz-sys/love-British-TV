'use strict';
const assert=require('node:assert/strict'),fs=require('node:fs'),cp=require('node:child_process'),vm=require('node:vm'),h=require('../../scripts/south_phosphate_release_expectations.cjs'),c=require('../../js/long-route-contract.js');
const f=h.f,get=p=>JSON.parse(fs.readFileSync(p,'utf8')),d=get(f.catalog_path);
assert(h.assertCurrentIncrement());assert.deepEqual(d.routes.filter(r=>f.route_ids.includes(r.id)),f.routes);
assert.equal(d.routes.length,f.original_route_count+3);assert.deepEqual(f.routes.map(r=>r.valid_years),[[1925,1926],[1925,1926,1928],[1926,1930,1935]]);
assert.deepEqual(f.routes.map(r=>r.observations.map(o=>o.vessel)),[['Tremeadow','Yoseric'],['Pearlmoor','Cedarbank','Strathlorne','Indianola'],['Crossbill','June','Tynebank']]);
assert.deepEqual(d.routes.filter(r=>f.auckland_routes.some(q=>q.id===r.id)),f.auckland_routes);
assert.deepEqual(get('data/historical-routes-batch05.json').routes,f.legacy_routes);
assert.equal(f.legacy_routes.find(r=>r.id.includes('STRATHLORNE')).port_calls.find(p=>p.name==='奥克兰').role,'coal_bunkering');
assert(f.routes[0].note.includes('6,155吨')&&f.routes[2].note.includes('5,000吨'));
for(const r of f.routes){assert.deepEqual(r.coords,[r.segments[0][0],r.segments[0].at(-1)]);for(const mutate of [q=>q.valid_years.push(1927),q=>q.observations[0].vessel='INVALID',q=>q.note+='UNREVIEWED',q=>q.segments[0][1][0]+=.1,q=>q.story_links[0].year=1934,q=>q.publication_review='research_only']){const x=structuredClone(d);mutate(x.routes.find(q=>q.id===r.id));assert.throws(()=>h.restoreCatalog(x));}}
for(const mutate of [x=>x.routes.splice(x.routes.findIndex(r=>r.id===f.route_ids[0]),1),x=>x.sources.splice(x.sources.findIndex(s=>s.id===f.sources[0].id),1)]){const x=structuredClone(d);mutate(x);assert.throws(()=>h.restoreCatalog(x));}
for(const t of f.articles){const a=get(t.path);for(const v of t.deltas)for(const mutate of [x=>x.sections.find(s=>s.id===v.section_id).paragraphs.pop(),x=>x.sections.find(s=>s.id===v.section_id).source_keys.pop(),x=>x.sources.splice(x.sources.findIndex(s=>s.id===t.article_sources[0].id),1),x=>x.topic_source_claims.splice(x.topic_source_claims.findIndex(s=>s.claim_id===t.claims[0].claim_id),1)]){const x=structuredClone(a);mutate(x);assert.throws(()=>h.restoreArticle(x));}}
const t=fs.readFileSync('app.js','utf8'),selector=t.slice(t.indexOf('function publicMapRoutesAtYear('),t.indexOf('function routeAuditCatalog(')),legacy={id:'legacy',year:1497,coords:[[0,0],[1,1]]};
const select=vm.runInNewContext(selector+'\npublicMapRoutesAtYear',{longRoutes:d.routes,window:{AtlasLongRoutes:c},drakeCircumnavigation:null,seventeenthRoutesForWindow:()=>[legacy],occurredByYear:(r,y)=>r.year<=y});
for(const mode of ['year','rolling4','decade'])for(let y=1497;y<=1999;y++)assert.deepEqual(Array.from(select(y,{routes:[legacy]},mode),q=>q.id),['legacy',...d.routes.filter(q=>q.valid_years.includes(y)).map(q=>q.id)]);
assert.deepEqual(cp.execFileSync('git',['diff','--name-only',f.baseline,'HEAD','--','data','app.js','index.html','css','js'],{encoding:'utf8'}).trim().split('\n').sort(),[f.catalog_path,...f.articles.map(t=>t.path)].sort());
c.validate(d);c.verifySections(d,async p=>({ok:true,json:async()=>get(p)})).then(()=>console.log('PASS exact South Island increment, 3 routes, 9 observations, original Auckland and both voyages, 1509 calendar checks, 32 negative controls')).catch(e=>{console.error(e);process.exitCode=1;});
