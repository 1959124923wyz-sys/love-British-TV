'use strict';
const assert=require('node:assert/strict'),fs=require('node:fs'),cp=require('node:child_process'),c=require('../../js/long-route-contract.js');
const get=p=>JSON.parse(fs.readFileSync(p,'utf8')),base='8b46ede31ca4abde5d8f47f0f1fcd7d048082def',old=p=>JSON.parse(cp.execFileSync('git',['show',base+':'+p],{encoding:'utf8',maxBuffer:32*1024*1024}));
const path='data/long-running-routes.json',ap='data/stories/serial/e19-t03-indian-indenture-plantation-labour-1834-1899.json',d=get(path),b=old(path),a=require('../../scripts/mauritius_release_expectations.cjs').restoreArticle(get(ap)),o=old(ap);
require('../../scripts/mauritius_release_expectations.cjs').assertCurrentIncrement();c.validate(d);assert.deepEqual(d.routes.slice(0,b.routes.length),b.routes);assert.deepEqual(d.sources.slice(0,b.sources.length),b.sources);
const spec={'LR04-MADRAS':[[1860,1864,1878,1896,1897,1898],'T03-20','E19-T03-1860-TRURO',6],'LR04-CALCUTTA':[[1860,1864,1874,1878,1884,1896,1897,1898,1899],'T03-21','E19-T03-1860-BELVEDERE',11]};
const original=require('../../scripts/lr10_release_expectations.cjs').restoreCatalog(d);
assert.deepEqual(original.routes.slice(b.routes.length).map(r=>r.id),Object.keys(spec));
for(const r of original.routes.slice(b.routes.length)){
 const [years,section,event,n]=spec[r.id];
 assert.deepEqual(r.valid_years,years);assert.equal(r.observations.length,n);assert.deepEqual(r.story_links,[{story_id:a.id,section_id:section,year:1860}]);assert.deepEqual(r.related_event_ids,[event]);
 assert.equal(r.segments.length,1);assert.equal(r.segments[0].length,9);assert.deepEqual(r.gap_notes,[]);assert.equal(r.geometry_status,'continuous_inferred_trade_corridor');
 for(let y=1859;y<=1911;y++)assert.equal(c.exactYear(r,y),years.includes(y));
 for(const mut of [x=>x.valid_years.splice(2,0,1867),x=>x.observations.pop(),x=>x.segments=[x.segments[0].slice(0,2),x.segments[0].slice(2)],x=>x.story_links[0].year=1871,x=>x.no_intermediate_stops_implied=false]){const bad=structuredClone(d);mut(bad.routes.find(q=>q.id===r.id));assert.throws(()=>c.validate(bad),/Long route contract/);}
}
const tokens=x=>x.sections.flatMap(s=>s.paragraphs.flatMap(p=>Array.from(p.matchAll(/\[\[([^\]]+)\]\]/g),m=>m[1])));
assert.deepEqual(tokens(a),tokens(o));assert.equal(tokens(a).length,32);assert.equal(a.sections.length,32);assert.equal(a.sources.length,40);assert.deepEqual(a.sources.slice(0,o.sources.length),o.sources);
assert.deepEqual(a.sections.map(s=>[s.id,s.paragraphs.length]),o.sections.map(s=>[s.id,s.paragraphs.length]));
for(const s of a.sections)if(!['T03-20','T03-21','T03-22','T03-23'].includes(s.id))assert.deepEqual(s,o.sections.find(q=>q.id===s.id));
assert.deepEqual(require('../../scripts/zanzibar_release_expectations.cjs').restoreManifest(get('data/stories/serial/index.json')),old('data/stories/serial/index.json'));
assert.equal(require('../../scripts/mauritius_release_expectations.cjs').hash(JSON.stringify(a,null,2)+'\n'),'44ca70d554ddeec7577a3af16cc65a7223edc447');
(async()=>{await c.verifySections(d,async p=>({ok:true,json:async()=>get(p)}));console.log('PASS LR04: 2 routes, 15 route-years, 17 observations; original LR01, T03 anchors, index unchanged; 10 negative cases');})().catch(e=>{console.error(e);process.exitCode=1;});
