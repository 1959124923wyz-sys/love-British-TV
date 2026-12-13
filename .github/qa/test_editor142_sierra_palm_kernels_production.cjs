'use strict';
const assert=require('node:assert/strict'),fs=require('node:fs'),cp=require('node:child_process'),vm=require('node:vm'),h=require('../../scripts/sierra_palm_release_expectations.cjs'),c=require('../../js/long-route-contract.js'),f=h.f;
const raw=p=>fs.readFileSync(p,'utf8'),get=p=>JSON.parse(raw(p)),d=get(f.catalog_path),a=get(f.article_file),old=p=>JSON.parse(cp.execFileSync('git',['show',f.baseline+':'+p],{encoding:'utf8',maxBuffer:32*1024*1024}));
assert(h.assertCurrentIncrement());assert.equal(d.routes.length,103);assert.equal(d.sources.length,310);assert.equal(a.sections.length,12);
assert.deepEqual(f.routes.map(r=>r.valid_years),[[1926,1927,1928],[1926,1927,1928]]);
assert.deepEqual(f.routes.map(r=>r.annual_records.map(o=>o.value)),[[36487,27664,25345],[28111,37314,40377]]);
for(const r of f.routes){assert.deepEqual(r.annual_records.map(o=>[o.year,o.kind,o.unit]),f.years.map(y=>[y,'trade_exports','tons']));assert(r.annual_records.every(o=>o.endpoints.every(g=>g.scope==='region')));assert(r.dash_only&&!r.fill_authorized&&!r.territorial_claim&&r.area_sqkm===null);assert.deepEqual(r.coords,[r.segments[0][0],r.segments[0].at(-1)]);assert.deepEqual(r.story_links,[{story_id:f.story_id,section_id:'e20-t053-1',year:1926}]);}
assert.equal(f.routes.reduce((n,r)=>n+r.segments[0].length-1,0),16);
assert.deepEqual(d.routes.find(r=>r.id===f.protected_existing_route),old(f.catalog_path).routes.find(r=>r.id===f.protected_existing_route));
assert.deepEqual(f.routes.map(r=>r.endpoint_geography.map(g=>g.name)),[['Sierra Leone','United Kingdom'],['Sierra Leone','Germany']]);
assert(get('data/stories/serial/chronology-1930-1939.json').events.some(e=>e.id==='E20-T053-TAX39'&&e.year===1939));
let n=0;for(const mutate of [x=>x.routes.pop(),x=>x.routes.at(-1).annual_records[0].value++,x=>x.routes.at(-1).annual_records[0].unit='tonnes',x=>x.routes.at(-1).valid_years.unshift(1920),x=>x.routes.at(-1).segments[0][1][0]+=.1,x=>x.routes.at(-1).endpoint_geography[1].scope='port',x=>x.routes.at(-1).story_links.pop(),x=>x.sources.pop()]){const b=structuredClone(d);mutate(b);assert.throws(()=>h.restoreCatalog(b));n++;}
for(const mutate of [x=>x.sections[0].paragraphs.pop(),x=>x.sections[0].source_keys.pop(),x=>x.sources.pop(),x=>x.topic_source_claims.pop()]){const b=structuredClone(a);mutate(b);assert.throws(()=>h.restoreArticle(b));n++;}
const app=raw('app.js'),selector=app.slice(app.indexOf('function publicMapRoutesAtYear('),app.indexOf('function routeAuditCatalog(')),legacy={id:'legacy',year:1497,coords:[[0,0],[1,1]]};
const select=vm.runInNewContext(selector+'\npublicMapRoutesAtYear',{longRoutes:d.routes,window:{AtlasLongRoutes:c},drakeCircumnavigation:null,seventeenthRoutesForWindow:()=>[legacy],occurredByYear:(r,y)=>r.year<=y});
for(const mode of ['year','rolling4','decade'])for(let y=1497;y<=1999;y++)assert.deepEqual(Array.from(select(y,{routes:[legacy]},mode),q=>q.id),['legacy',...d.routes.filter(q=>q.valid_years.includes(y)).map(q=>q.id)]);
assert.deepEqual(cp.execFileSync('git',['diff','--name-only',f.baseline,'HEAD','--','data','app.js','index.html','css','js','research/20c'],{encoding:'utf8'}).trim().split('\n').sort(),[f.catalog_path,f.article_file].sort());
c.validate(d);c.verifySections(d,async p=>({ok:true,json:async()=>get(p)})).then(()=>console.log('PASS exact 101 existing routes, two new regional directions and six Blue Book annual records; 1509 selectors and '+n+' negatives')).catch(e=>{console.error(e);process.exitCode=1;});
