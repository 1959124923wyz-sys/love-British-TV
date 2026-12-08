'use strict';
const assert=require('node:assert/strict'),fs=require('node:fs'),cp=require('node:child_process'),vm=require('node:vm'),h=require('../../scripts/nauru_release_expectations.cjs'),c=require('../../js/long-route-contract.js');
const f=h.f,get=p=>JSON.parse(fs.readFileSync(p,'utf8')),d=get(f.catalog_path),a=get(f.article_file),r=d.routes.find(q=>q.id===f.route.id);
assert(h.assertCurrentIncrement());assert.deepEqual(r,f.route);assert.deepEqual(r.valid_years,[1925,1929]);assert.deepEqual(r.observations.map(o=>[o.year,o.vessel]),[[1925,'Radnor'],[1929,'Flowergate'],[1929,'Flowergate']]);assert.deepEqual(r.coords,[r.segments[0][0],r.segments[0].at(-1)]);
assert.deepEqual(get('data/historical-routes-batch05.json').routes.find(q=>q.id===f.legacy_route.id),f.legacy_route);
assert.deepEqual(get('data/historical-routes-batch05.json').routes.find(q=>q.id===f.legacy_stroma.id),f.legacy_stroma);
assert.equal(f.legacy_route.port_calls.find(p=>p.name==='奥克兰').role,'coal_bunkering');
assert.equal(f.radnor_readings.public_approx,7400);
assert.deepEqual(r.observations.map(o=>o.source_id),['LR138-RADNOR','LR138-FLOWERGATE-APR','LR138-FLOWERGATE-JUN']);
for(const mut of [q=>q.valid_years.push(1926),q=>q.observations[0].vessel='Strathlorne',q=>q.note+='UNREVIEWED',q=>q.segments[0][1][0]+=.1,q=>q.story_links[1].year=1928,q=>q.publication_review='research_only']){const x=structuredClone(d);mut(x.routes.find(q=>q.id===r.id));assert.throws(()=>h.restoreCatalog(x));}
for(const mut of [x=>x.sections.find(s=>s.id==='t084-3').paragraphs.pop(),x=>x.sections.find(s=>s.id==='t084-4').paragraphs.pop(),x=>x.sources.splice(x.sources.findIndex(s=>s.id===f.article_sources.at(-1).id),1),x=>x.topic_source_claims.splice(x.topic_source_claims.findIndex(s=>s.claim_id===f.claims.at(-1).claim_id),1)]){const x=structuredClone(a);mut(x);assert.throws(()=>h.restoreArticle(x));}
const t=fs.readFileSync('app.js','utf8'),selector=t.slice(t.indexOf('function publicMapRoutesAtYear('),t.indexOf('function routeAuditCatalog(')),legacy={id:'legacy',year:1497,coords:[[0,0],[1,1]]};
const select=vm.runInNewContext(selector+'\npublicMapRoutesAtYear',{longRoutes:d.routes,window:{AtlasLongRoutes:c},drakeCircumnavigation:null,seventeenthRoutesForWindow:()=>[legacy],occurredByYear:(r,y)=>r.year<=y});
for(const mode of ['year','rolling4','decade'])for(let y=1497;y<=1999;y++)assert.deepEqual(Array.from(select(y,{routes:[legacy]},mode),q=>q.id),['legacy',...d.routes.filter(q=>q.valid_years.includes(y)).map(q=>q.id)]);
assert.deepEqual(cp.execFileSync('git',['diff','--name-only',f.baseline,'HEAD','--','data','app.js','index.html','css','js'],{encoding:'utf8'}).trim().split('\n').sort(),[...new Set([f.catalog_path,...h.articlePaths(),...require('../../scripts/banaba_release_expectations.cjs').articlePaths(),...require('../../scripts/grenada_release_expectations.cjs').articlePaths(),require('../../scripts/caribbean_release_expectations.cjs').f.article_file])].sort());
assert(require('../../scripts/caribbean_release_expectations.cjs').assertCurrentIncrement());
c.validate(d);c.verifySections(d,async p=>({ok:true,json:async()=>get(p)})).then(()=>console.log('PASS exact Nauru increment, all old routes and permissions, 1509 calendar checks, 10 mutation negatives')).catch(e=>{console.error(e);process.exitCode=1;});
