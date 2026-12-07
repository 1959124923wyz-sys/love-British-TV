'use strict';
const fs=require('node:fs'),assert=require('node:assert/strict'),{execFileSync}=require('node:child_process');
const base='4678523a27c2fcda1e63c576b3c22600fdd98c4a',d='data/stories/serial/',file='data/stories/serial/e19-t45-palawa-war-removal-remains-1803-1878.json';
const load=p=>JSON.parse(fs.readFileSync(p,'utf8')),old=p=>JSON.parse(execFileSync('git',['show',base+':'+p],{encoding:'utf8',maxBuffer:32*1024*1024}));
const editor97=require('./editor97_exact_copy.cjs'),release='33e7c078c3a131970523a68efa260cf9a40aead9';
execFileSync('git',['merge-base','--is-ancestor',release,editor97.main]);
const published=p=>editor97.snapshot(release,p);
const a=load(file),b=old(file),{geography_guide:g,sources,...rest}=a;
assert.deepEqual(a,editor97.expectedData(file,editor97.mainData(file)),'live Palawa article exact copy only');
assert.deepEqual(rest,Object.fromEntries(Object.entries(b).filter(([k])=>k!=='sources')),'original narrative, claims, links, metadata unchanged');
assert.deepEqual(sources.slice(0,b.sources.length),b.sources,'all original citations unchanged');
assert.deepEqual(sources.slice(b.sources.length).map(s=>s.id),["19C-T45-GUIDE-RIS","19C-T45-GUIDE-CAPE","19C-T45-GUIDE-LINE","19C-T45-GUIDE-PETITION"]);
const idx=load(d+'index.json');assert.deepEqual(published(d+'index.json'),old(d+'index.json'),'original Palawa release preserved its index');
assert.deepEqual(idx,editor97.mainData(d+'index.json'),'all live registry and approvals equal pinned main');
const t=idx.topics.find(x=>x.id===a.id);assert.equal(t.status,'published');assert.equal(t.publication_review,'approved');assert.equal(t.event_ids.length,34);
assert.equal(g.schema,'atlas-story-geography-guide-v1');assert(g.summary.length>=60&&g.summary.length<=180);
const keys=new Set(sources.map(s=>s.id));assert.equal(keys.size,28);
assert(g.source_keys.length&&g.source_keys.every(k=>keys.has(k)));
const events=new Map();for(const p of fs.readdirSync(d).filter(p=>/^chronology-18\d\d-18\d\d\.json$/.test(p))){const c=load(d+p);assert.deepEqual(published(d+p),old(d+p),'original Palawa release chronology unchanged '+p);assert.deepEqual(c,editor97.expectedData(d+p,editor97.mainData(d+p)),'live chronology exact Editor97 copy only '+p);for(const e of c.events)events.set(e.id,e);}
assert.deepEqual(g.places.map(p=>p.event_id),["E19-RIS-FIRE","E19-TAS-1828-CAPE-GRIM-FEB","E19-TAS-1830-BLACK-LINE","E19-TAS-1846-WYBALENNA-PETITION","E19-TAS-1847-PUTALINA-REMOVAL","E19-T45-1842-N-EXECUTION"]);
let located=0;for(const p of g.places){assert(t.event_ids.includes(p.event_id));assert(p.source_keys.length&&p.source_keys.every(k=>keys.has(k)));assert(p.label&&p.note);const e=events.get(p.event_id);assert(e,p.event_id);if(Number.isFinite(e.lat)&&Number.isFinite(e.lng)){located++;assert(Math.abs(e.lat)<=90&&Math.abs(e.lng)<=180);}else{assert.equal(e.lat,null);assert.equal(e.lng,null);assert.equal(p.event_id,'E19-TAS-1830-BLACK-LINE');assert(p.label.includes('文字'));}assert.equal(e.fill_authorized,false);assert.equal(e.territorial_claim,false);}
assert.equal(located,5);
for(const p of fs.readdirSync('data').filter(p=>/^nineteenth-century-(spatial|territorial-areas).*\.geojson$/.test(p)))assert.deepEqual(load('data/'+p),old('data/'+p),'geometry unchanged '+p);
console.log('PASS Palawa guide: 5 existing coordinates, 1 text-only event, 4 archival references; all 34 original events and 102 paragraphs, flags, chronology and geometry unchanged');
