'use strict';
const assert=require('node:assert/strict'),fs=require('node:fs'),cp=require('node:child_process');
const h=require('../../scripts/lr02_1831_1838_relay_expectations.cjs'),ind=require('../../scripts/lr26_indigo_release_expectations.cjs');
const p='data/long-running-routes.json',doc=JSON.parse(fs.readFileSync(p,'utf8'));
const base=JSON.parse(cp.execFileSync('git',['show',h.f.base_sha+':'+p],{encoding:'utf8',maxBuffer:32*1024*1024}));
assert(h.assertCurrentCandidateCatalog(doc));assert.deepEqual(h.restoreCatalog(doc),base);
assert.deepEqual(h.restoreCatalog(base),base);
assert(ind.assertCurrentIncrement());h.assertReaderCode();
for(const p of Object.keys(h.readerBlobs)){const raw=fs.readFileSync(p,'utf8');assert.notEqual(h.restoreReaderCode(p,raw+' '),h.restoreReaderCode(p,raw),p+' unapproved code cannot be normalized');}
for(const mutate of [
 x=>x.routes.find(r=>r.id==='LR02').operating_periods[0].start_year--,
 x=>x.routes.find(r=>r.id==='LR02').operating_periods[0].narrative+='tampered',
 x=>x.routes.find(r=>r.id==='LR02').observations[0].vessel='invented',
 x=>x.routes.find(r=>r.id==='LR02').segments[0][0][0]+=.01,
 x=>x.routes.find(r=>r.id==='LR02').valid_years.unshift(1831),
 x=>x.routes.find(r=>r.id==='LR02').source_ids.pop(),
 x=>x.sources.find(s=>s.id===h.f.source_ids[0]).url+='tampered',
 x=>x.sources.pop(),
 x=>x.routes.push(structuredClone(x.routes.find(r=>r.id==='LR02'))),
 x=>x.routes.find(r=>r.id==='LR01').source_ids.push(h.f.source_ids[0])
]){const x=structuredClone(doc);mutate(x);assert.throws(()=>h.restoreCatalog(x));assert.throws(()=>h.assertCurrentCandidateCatalog(x));}
for(const mutate of [
 x=>x.routes.find(r=>r.id==='LR01').note+='tampered',
 x=>x.routes.pop(),x=>x.sources.shift(),x=>x.sources.reverse(),
 x=>{const r=x.routes.find(r=>r.id==='LR02');delete r.operating_periods;r.source_ids=r.source_ids.filter(id=>!h.f.source_ids.includes(id));x.sources=x.sources.filter(s=>!h.f.source_ids.includes(s.id));}
]){const x=structuredClone(doc);mutate(x);assert.throws(()=>h.assertCurrentCandidateCatalog(x));}
console.log('PASS exact LR02 inverse, original LR26 gate and 15 mutation negatives');
