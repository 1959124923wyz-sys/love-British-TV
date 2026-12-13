'use strict';
const assert=require('node:assert/strict'),fs=require('node:fs'),cp=require('node:child_process'),vm=require('node:vm');
const h=require('../../scripts/editor129_939_copy_expectations.cjs'),c=require('../../js/long-route-contract.js'),reader=require('../../js/atlas-reader-copy.js'),f=h.f;
const p=f.catalog_path,read=p=>JSON.parse(fs.readFileSync(p,'utf8')),old=JSON.parse(cp.execFileSync('git',['show',f.baseline+':'+p],{encoding:'utf8',maxBuffer:32*1024*1024})),live=read(p);
assert.equal(live.routes.length,101);assert.deepEqual(h.restoreCatalog(live),old);
assert.deepEqual(live.sources.slice(-f.sources.length),f.sources);
for(const e of f.entries){
 const r=live.routes.find(r=>r.id===e.id);assert.deepEqual(r,e.after);assert.deepEqual(old.routes.find(r=>r.id===e.id),e.before);
 assert.deepEqual(Object.keys(e.after),Object.keys(e.before));
 const permitted=new Set(['note','exploitation_mechanism','date_label','source_ids','annual_records']);
 for(const k of Object.keys(r))if(!permitted.has(k))assert.deepEqual(r[k],e.before[k],e.id+' '+k);
 assert.equal(r.annual_records.length,e.before.annual_records.length);
 for(let i=0;i<r.annual_records.length;i++){
  const now=r.annual_records[i],prev=e.before.annual_records[i];assert(now.locator.startsWith(prev.locator));
  assert.deepEqual({...now,locator:prev.locator},prev);
 }
 assert.deepEqual(r.source_ids,[...e.before.source_ids,...e.added_sources.map(s=>s.id)]);
 assert.equal(reader.routeNarrative(r),r.note);assert.equal(reader.routeDateLabel(r.date_label),r.date_label);
 for(const mutate of [q=>q.note+='未经复核',q=>q.exploitation_mechanism+='未经复核',q=>q.coords[0][0]+=.01,q=>q.valid_years.push(1813),q=>q.annual_records[0].value++,q=>q.annual_records[0].locator+='未经复核',q=>q.source_ids.pop(),q=>q.story_links[0].section_id='other']){
  const bad=structuredClone(live);mutate(bad.routes.find(x=>x.id===e.id));assert.throws(()=>h.restoreCatalog(bad));
 }
}
const changed=cp.execFileSync('git',['diff','--name-only',f.baseline,'HEAD','--','data','app.js','index.html','css','js'],{encoding:'utf8'}).trim().split('\n');
assert.deepEqual(changed,[p],'no topic, rendering, UI, or other data touched');
for(const mutate of [d=>d.sources.pop(),d=>d.sources.at(-1).url='https://example.invalid',d=>d.sources.push(d.sources.at(-1))]){const bad=structuredClone(live);mutate(bad);assert.throws(()=>h.restoreCatalog(bad));}
c.validate(live);
const t=fs.readFileSync('app.js','utf8'),s=t.slice(t.indexOf('function publicMapRoutesAtYear('),t.indexOf('function routeAuditCatalog(')),legacy={id:'legacy',year:1497,coords:[[0,0],[1,1]]};
const select=vm.runInNewContext(s+'\npublicMapRoutesAtYear',{longRoutes:live.routes,window:{AtlasLongRoutes:c},drakeCircumnavigation:null,seventeenthRoutesForWindow:()=>[legacy],occurredByYear:(r,y)=>r.year<=y});
for(const mode of ['year','rolling4','decade'])for(let y=1497;y<=1999;y++)assert.deepEqual(Array.from(select(y,{routes:[legacy]},mode),r=>r.id),['legacy',...old.routes.filter(r=>r.valid_years.includes(y)).map(r=>r.id)]);
c.verifySections(live,async p=>({ok:true,json:async()=>read(p)})).then(()=>console.log('PASS 101 routes, 2 exact text-only deltas, 99 unchanged, 1509 actual selector cases, 19 mutation negatives, existing section links')).catch(e=>{console.error(e);process.exitCode=1;});
