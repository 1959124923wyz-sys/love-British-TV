'use strict';
const fs=require('node:fs'),assert=require('node:assert/strict'),{execFileSync}=require('node:child_process');
const base='ab042d3e6f112c2a8d97b941a96c7530405ffda9',d='data/stories/serial/';
const load=p=>JSON.parse(fs.readFileSync(p,'utf8')),old=p=>JSON.parse(execFileSync('git',['show',base+':'+p],{encoding:'utf8',maxBuffer:32*1024*1024}));
const editor97=require('./editor97_exact_copy.cjs'),release='4e07edc86373a584ba3308f990e1671eef335d92';
execFileSync('git',['merge-base','--is-ancestor',release,editor97.main]);
const published=p=>editor97.snapshot(release,p);
assert.deepEqual(published(d+'index.json'),old(d+'index.json'),'original #771 release preserved its index');
assert.deepEqual(load(d+'index.json'),editor97.mainData(d+'index.json'),'all live publication and preview flags and all event/feature indexes preserved');
const events=new Map();
for(let y=1900;y<=1990;y+=10){const p=d+'chronology-'+y+'-'+(y+9)+'.json',a=published(p),b=old(p),live=load(p);assert.deepEqual(live,editor97.expectedData(p,editor97.mainData(p)),'live whole chronology, routes and sources exact Editor97 copy only '+p);assert.deepEqual(a.events.map(x=>x.id),b.events.map(x=>x.id));const changed=new Set(['E20-IO79-MU-SELF67','E20-IO79-MU-RES67','E20-T066-ORDER65','E20-T066-ORDER76','E20-EXIT-SEYCHELLES']);for(let i=0;i<a.events.length;i++){const e=a.events[i],o=b.events[i];events.set(e.id,live.events[i]);if(changed.has(e.id)){const {description,short_description,source_ids,...rest}=e;assert.deepEqual(rest,Object.fromEntries(Object.entries(o).filter(([k])=>!['description','short_description','source_ids'].includes(k))));assert(o.source_ids.every(k=>source_ids.includes(k)));assert.equal(description,short_description);}else assert.deepEqual(e,o);}const s=new Set(a.sources.map(x=>x.id));assert.equal(s.size,a.sources.length);for(const e of a.events)assert(e.source_ids.every(k=>s.has(k)),e.id);assert.deepEqual(load('data/twentieth-century-spatial-'+y+'-'+(y+9)+'.geojson'),old('data/twentieth-century-spatial-'+y+'-'+(y+9)+'.geojson'));}
const idx=load(d+'index.json'),guides=[['e20-t064-mauritius-sugar-land-indenture-1900-1968.json',1,3],['e20-t065-seychelles-plantations-labour-exile-1900-1976.json',1,2],['e20-t066-chagos-forced-displacement-1964-1998.json',5,1]];
const anchors=a=>a.sections.flatMap(s=>s.paragraphs.flatMap(p=>[...p.matchAll(/\[\[([A-Za-z0-9-]+)\|/g)].map(m=>m[1])));
for(const [file,n,text] of guides){const a=load(d+file),b=old(d+file),g=a.geography_guide,t=idx.topics.find(t=>t.id===a.id),sources=new Set(a.sources.map(s=>s.id));assert.deepEqual(require('./surada_release_expectations.cjs').restoreData(d+file,a),editor97.expectedData(d+file,editor97.mainData(d+file)),'live guide and article exact copy only '+file);assert.deepEqual(anchors(a),anchors(b));assert.equal(a.sections.length,b.sections.length);assert(b.sources.every(s=>sources.has(s.id)));assert.equal(sources.size,a.sources.length);assert.equal(g.schema,'atlas-story-geography-guide-v1');assert(g.summary.length>=60&&g.summary.length<=180);assert(g.source_keys.every(k=>sources.has(k)));assert.equal(g.places.length,n+text);assert.equal(new Set(g.places.map(p=>p.event_id)).size,n+text);let located=0;for(const p of g.places){assert(t.event_ids.includes(p.event_id));assert(p.source_keys.length&&p.source_keys.every(k=>sources.has(k)));const e=events.get(p.event_id);assert(e);if(Number.isFinite(e.lat)&&Number.isFinite(e.lng))located++;else assert(e.lat===null&&e.lng===null);}assert.equal(located,n);for(const s of a.sections){assert(s.source_keys.every(k=>sources.has(k)));const c=a.topic_source_claims.find(c=>c.section_id===s.id);assert(c&&c.source_keys.every(k=>sources.has(k)));} }
const mu=events.get('E20-IO79-MU-SELF67'),ret=events.get('E20-T066-ORDER76'),exit=events.get('E20-EXIT-SEYCHELLES'),start=events.get('E20-T066-ORDER65');assert(mu.description.includes('对外事务、防务和内部安全'));assert(mu.source_ids.includes('IO26-MU-UN68'));assert.equal(ret.date_label,'1976年6月28日');assert.equal(exit.date_label,'1976年6月29日');assert(ret.description.includes('第14条')&&ret.description.includes('仍由英国管理'));assert(exit.description.includes('军事准入限制')&&exit.source_ids.includes('IO26-SE-ISLANDS76'));assert(start.description.includes('单独的英国殖民地'));assert.equal(ret.lat,null);assert.equal(exit.lat,null);
console.log('PASS #767 primary sources: three guides, seven existing location buttons, six text-only legal nodes, five exact event edits, all old anchors, GIS and publication states preserved');

// Preserve the exact Surada article scope, including negative cases in the existing gate.
const surada=require('./surada_release_expectations.cjs'),suradaLive=load(surada.path);
if(suradaLive.sources.some(s=>s.id==='E20-T064-SRC-SURADA-AGTF')){
 const restored=surada.restoreData(surada.path,suradaLive);
 assert.deepEqual(restored,editor97.expectedData(surada.path,editor97.mainData(surada.path)));
 for(const mutate of [a=>a.sections[0].paragraphs[1]+='未审文字',a=>a.sections[1].paragraphs[0]+='未审文字',a=>a.sources.pop(),a=>a.topic_source_claims.pop(),a=>a.geography_guide.places[0].event_id='BAD-EVENT']){
  const bad=structuredClone(suradaLive);mutate(bad);assert.throws(()=>surada.restoreData(surada.path,bad));
 }
 console.log('PASS Surada exact article increment; five mutation negatives, other sections and geography guide unchanged');
}
