'use strict';
const assert=require('node:assert/strict'),fs=require('node:fs'),cp=require('node:child_process'),vm=require('node:vm'),h=require('../../scripts/gold_coast_cocoa_release_expectations.cjs'),c=require('../../js/long-route-contract.js');
const f=h.f,get=p=>JSON.parse(fs.readFileSync(p,'utf8')),d=get(f.catalog_path),a=get(f.article_file);
h.assertCurrentIncrement();assert.deepEqual(d.routes.filter(r=>f.route_ids.includes(r.id)),f.routes);
assert.deepEqual(f.annual.map(x=>x.values),[[48288,51214,46389,42486],[60529,52737,84947,37129],[44040,54330,48044,56285],[38953,43042,36006,39753]]);
assert.deepEqual(f.table_totals,[209910,219822,232490,186772]);
for(let i=0;i<4;i++)assert.equal(f.annual.reduce((n,x)=>n+x.values[i],0)+f.other_rows[i].reduce((a,b)=>a+b,0),f.table_totals[i]);
assert.equal(f.all_modes_1930-f.overland_1930,f.table_totals[3]);
for(const r of f.routes){assert.deepEqual(r.coords,[r.segments[0][0],r.segments[0].at(-1)]);assert.deepEqual(r.valid_years,[1927,1928,1929,1930]);assert.deepEqual(r.observations,[]);assert.deepEqual(r.annual_records.map(x=>x.value),f.annual.find(x=>x.id===r.id).values);assert(r.annual_records.every(x=>x.kind==='trade_exports'&&x.unit==='tons'&&x.endpoints.every(g=>g.scope==='region')));}
const lastCocoa=x=>x.routes.find(r=>r.id===f.route_ids.at(-1));
for(const mut of [x=>x.routes.splice(x.routes.indexOf(lastCocoa(x)),1),x=>lastCocoa(x).valid_years.push(1931),x=>lastCocoa(x).annual_records[0].value++,x=>lastCocoa(x).annual_records[0].unit='recorded_arrivals',x=>lastCocoa(x).endpoint_geography[0].scope='port',x=>lastCocoa(x).segments[0][1][0]+=.1,x=>x.sources.splice(x.sources.findIndex(s=>s.id===f.sources.at(-1).id),1)]){const x=structuredClone(d);mut(x);assert.throws(()=>h.restoreCatalog(x));}
for(const mut of [x=>x.sections.find(s=>s.id===f.section_id).paragraphs.pop(),x=>x.sources.pop(),x=>x.topic_source_claims.pop(),x=>x.sections.find(s=>s.id===f.section_id).source_keys.pop()]){const x=structuredClone(a);mut(x);assert.throws(()=>h.restoreArticle(x));}
const t=fs.readFileSync('app.js','utf8'),selector=t.slice(t.indexOf('function publicMapRoutesAtYear('),t.indexOf('function routeAuditCatalog(')),legacy={id:'legacy',year:1497,coords:[[0,0],[1,1]]};
const select=vm.runInNewContext(selector+'\npublicMapRoutesAtYear',{longRoutes:d.routes,window:{AtlasLongRoutes:c},drakeCircumnavigation:null,seventeenthRoutesForWindow:()=>[legacy],occurredByYear:(r,y)=>r.year<=y});
for(const mode of ['year','rolling4','decade'])for(let y=1497;y<=1999;y++)assert.deepEqual(Array.from(select(y,{routes:[legacy]},mode),q=>q.id),['legacy',...d.routes.filter(q=>q.valid_years.includes(y)).map(q=>q.id)]);
assert.deepEqual(require('../../scripts/ryan_markets_release_expectations.cjs').checkedScopePaths(cp.execFileSync('git',['diff','--name-only',h.releaseBase,'HEAD','--','data','app.js','index.html','css','js'],{encoding:'utf8'}).trim().split('\n').sort(),h.releaseBase),[f.catalog_path,...require('../../scripts/joint_898_release_expectations.cjs').articlePaths()].sort());
c.validate(d);c.verifySections(d,async p=>({ok:true,json:async()=>get(p)})).then(()=>console.log('PASS exact Gold Coast cocoa batch, four regional routes, 16 directional records, unchanged old data, 1509 calendar checks and 11 negative controls')).catch(e=>{console.error(e);process.exitCode=1;});
