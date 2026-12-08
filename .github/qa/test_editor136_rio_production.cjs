'use strict';
const assert=require('node:assert/strict'),fs=require('node:fs'),cp=require('node:child_process'),vm=require('node:vm'),h=require('../../scripts/rio_release_expectations.cjs'),c=require('../../js/long-route-contract.js');
const f=h.f,get=p=>JSON.parse(fs.readFileSync(p,'utf8')),d=get(f.catalog_path),a=get(f.article_file);
h.assertCurrentIncrement();assert.deepEqual(d.routes.filter(r=>f.route_ids.includes(r.id)),f.routes);
assert.deepEqual(f.annual.map(x=>x.rows),[[[1842,563],[1844,145],[1849,111],[1852,113]],[[1844,504],[1847,52],[1849,323]]]);
assert.deepEqual(f.departure_arrival.map(x=>[x.departed,x.arrived]),[[112,111],[116,113]]);
for(const r of f.routes){assert.deepEqual(r.coords,[r.segments[0][0],r.segments[0].at(-1)]);assert.deepEqual(r.valid_years,f.annual.find(x=>x.route_id===r.id).rows.map(x=>x[0]));}
for(const mut of [x=>x.routes.splice(x.routes.findIndex(r=>r.id===f.route_ids.at(-1)),1),x=>x.routes.find(r=>r.id===f.route_ids.at(-1)).valid_years.push(1850),x=>x.routes.find(r=>r.id===f.route_ids.at(-1)).observations[0].locator+='changed',x=>x.routes.find(r=>r.id===f.route_ids.at(-1)).segments[0][1][0]+=.1,x=>x.sources.splice(x.sources.findIndex(s=>s.id===f.sources.at(-1).id),1)]){const x=structuredClone(d);mut(x);assert.throws(()=>h.restoreCatalog(x));}
for(const mut of [x=>x.sections.find(s=>s.id===f.section_id).paragraphs.pop(),x=>x.sources.pop(),x=>x.topic_source_claims.pop(),x=>{const s=x.sections.find(s=>s.id===f.section_id);s.paragraphs[s.paragraphs.indexOf(h.copyAfter)]=h.copyBefore;},x=>{const s=x.sections.find(s=>s.id===f.section_id);s.paragraphs[s.paragraphs.indexOf(h.copyAfter)]+='UNREVIEWED';}]){const x=structuredClone(a);mut(x);assert.throws(()=>h.restoreArticle(x));}
const t=fs.readFileSync('app.js','utf8'),selector=t.slice(t.indexOf('function publicMapRoutesAtYear('),t.indexOf('function routeAuditCatalog(')),legacy={id:'legacy',year:1497,coords:[[0,0],[1,1]]};
const select=vm.runInNewContext(selector+'\npublicMapRoutesAtYear',{longRoutes:d.routes,window:{AtlasLongRoutes:c},drakeCircumnavigation:null,seventeenthRoutesForWindow:()=>[legacy],occurredByYear:(r,y)=>r.year<=y});
for(const mode of ['year','rolling4','decade'])for(let y=1497;y<=1999;y++)assert.deepEqual(Array.from(select(y,{routes:[legacy]},mode),q=>q.id),['legacy',...d.routes.filter(q=>q.valid_years.includes(y)).map(q=>q.id)]);
assert(require('../../scripts/caribbean_release_expectations.cjs').assertCurrentIncrement());
assert.deepEqual(cp.execFileSync('git',['diff','--name-only',h.releaseBase,'HEAD','--','data','app.js','index.html','css','js'],{encoding:'utf8'}).trim().split('\n').sort(),[f.catalog_path,...h.articlePaths(),require('../../scripts/caribbean_release_expectations.cjs').f.article_file].sort());
c.validate(d);c.verifySections(d,async p=>({ok:true,json:async()=>get(p)})).then(()=>console.log('PASS exact Rio batch, unchanged old data, 1509 calendar checks and 10 negative controls')).catch(e=>{console.error(e);process.exitCode=1;});
