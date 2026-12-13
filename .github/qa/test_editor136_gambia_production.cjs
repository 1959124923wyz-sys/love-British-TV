'use strict';
const assert=require('node:assert/strict'),fs=require('node:fs'),cp=require('node:child_process'),vm=require('node:vm'),h=require('../../scripts/gambia_release_expectations.cjs'),c=require('../../js/long-route-contract.js');
const f=h.f,get=p=>JSON.parse(fs.readFileSync(p,'utf8')),d=get(f.catalog_path),a=get(f.article_file);
require('../../scripts/editor133_gambia_prose_expectations.cjs').assertCurrent();
assert(h.assertCurrentIncrement());
// Terminal reader copy: exact original candidate evidence, with only the one
// visible Chinese paragraph space removed. All other fields are unchanged.
const priorRaw=cp.execFileSync('git',['show','6407bce9d1f08411bb98367741b25260c5ec299e:.github/qa/editor136-gambia-evidence.json'],{encoding:'utf8',maxBuffer:32*1024*1024});
const crypto=require('node:crypto');assert.equal(crypto.createHash('sha1').update('blob '+Buffer.byteLength(priorRaw)+'\0').update(priorRaw).digest('hex'),'50f06899351e3fb6b205dad811abe2c75e7f3ae0');
const previous=JSON.parse(priorRaw),reverted=structuredClone(f);
assert(reverted.deltas[0].paragraphs[0].includes('网络。从邻近'));
reverted.deltas[0].paragraphs[0]=reverted.deltas[0].paragraphs[0].replace('网络。从邻近','网络。 从邻近');
assert.deepEqual(reverted,previous,'only the approved public paragraph whitespace may change');
const reader=require('../../js/atlas-reader-copy.js');assert(reader.narrative(f.deltas[0].paragraphs[0]).includes('网络。从邻近'));
assert.deepEqual(d.routes.filter(r=>f.route_ids.includes(r.id)),f.routes);const ceylon=require('../../scripts/ceylon_tea_release_expectations.cjs');assert.equal(ceylon.restoreCatalog(d).routes.length,43);assert.equal(h.restoreCatalog(d).routes.length,37);
assert.deepEqual(f.annual.map(x=>x.rows),[[[1931,1595],[1932,7619],[1934,8185],[1936,9029]],[[1931,10291],[1932,3669],[1934,17085],[1936,12652]],[[1931,39476],[1932,23506]],[[1931,13746],[1934,37696],[1936,6210]],[[1934,4133],[1936,10338]],[[1934,4324],[1936,11174]]]);
assert.deepEqual(f.table_totals,[[1931,66811,1703],[1932,37315,2521],[1934,71919,496],[1936,49654,251]]);
for(const [y,total,other] of f.table_totals)assert.equal(f.annual.reduce((n,x)=>n+(x.rows.find(r=>r[0]===y)?.[1]||0),0)+other,total);
assert.equal(f.routes.reduce((n,r)=>n+r.annual_records.length,0),17);
for(const r of f.routes){const rows=f.annual.find(x=>x.id===r.id).rows;assert.deepEqual(r.coords,[r.segments[0][0],r.segments[0].at(-1)]);assert.deepEqual(r.valid_years,rows.map(x=>x[0]));assert.deepEqual(r.observations,[]);assert.deepEqual(r.annual_records.map(x=>[x.year,x.value]),rows);assert(r.annual_records.every(x=>x.kind==='trade_exports'&&x.unit==='tons'&&x.endpoints.every(g=>g.scope==='region')));assert.deepEqual(r.story_links.map(x=>[x.section_id,x.year]),[['e20-t054-1',r.year],['e20-t054-5',r.year]]);}
const lastGambia=x=>x.routes.find(r=>r.id===f.route_ids.at(-1));
for(const mut of [x=>x.routes.splice(x.routes.indexOf(lastGambia(x)),1),x=>lastGambia(x).valid_years.push(1935),x=>lastGambia(x).annual_records[0].value++,x=>lastGambia(x).annual_records[0].unit='recorded_arrivals',x=>lastGambia(x).endpoint_geography[0].scope='port',x=>lastGambia(x).segments[0][1][0]+=.1,x=>x.sources.splice(x.sources.findIndex(s=>s.id===f.sources.at(-1).id),1),x=>lastGambia(x).story_links.pop()]){const x=structuredClone(d);mut(x);assert.throws(()=>h.restoreCatalog(x));}
for(const v of f.deltas)for(const mut of [x=>x.sections.find(s=>s.id===v.section_id).paragraphs.pop(),x=>x.sections.find(s=>s.id===v.section_id).source_keys.pop(),x=>x.sources.pop(),x=>x.topic_source_claims.pop()]){const x=structuredClone(a);mut(x);assert.throws(()=>h.restoreArticle(x));}
const t=fs.readFileSync('app.js','utf8'),selector=t.slice(t.indexOf('function publicMapRoutesAtYear('),t.indexOf('function routeAuditCatalog(')),legacy={id:'legacy',year:1497,coords:[[0,0],[1,1]]};
const select=vm.runInNewContext(selector+'\npublicMapRoutesAtYear',{longRoutes:d.routes,window:{AtlasLongRoutes:c},drakeCircumnavigation:null,seventeenthRoutesForWindow:()=>[legacy],occurredByYear:(r,y)=>r.year<=y});
for(const mode of ['year','rolling4','decade'])for(let y=1497;y<=1999;y++)assert.deepEqual(Array.from(select(y,{routes:[legacy]},mode),q=>q.id),['legacy',...d.routes.filter(q=>q.valid_years.includes(y)).map(q=>q.id)]);
assert.deepEqual(require('../../scripts/ryan_markets_release_expectations.cjs').checkedScopePaths(cp.execFileSync('git',['diff','--name-only',f.baseline,'HEAD','--','data','app.js','index.html','css','js'],{encoding:'utf8'}).trim().split('\n').sort(),f.baseline),[f.catalog_path,...h.articlePaths()].sort());
c.validate(d);c.verifySections(d,async p=>({ok:true,json:async()=>get(p)})).then(()=>console.log('PASS exact Gambia six routes, 17 directional records, 37 old routes, 1509 calendar checks and 16 negative controls')).catch(e=>{console.error(e);process.exitCode=1;});
