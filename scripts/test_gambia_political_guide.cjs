'use strict';
const fs=require('node:fs'),assert=require('node:assert/strict'),{execFileSync}=require('node:child_process');
const base='d2081924fb90fab58f34ce604c71a2e1cbe552be',d='data/stories/serial/',file=d+'e20-t054-gambia-groundnut-tax-labour-1900-1965.json';
const load=p=>JSON.parse(fs.readFileSync(p,'utf8')),old=p=>JSON.parse(execFileSync('git',['show',base+':'+p],{encoding:'utf8',maxBuffer:32*1024*1024}));
const a=load(file),b=old(file),g=a.geography_guide,section=a.sections[11],orig=b.sections[11],keys=new Set(a.sources.map(s=>s.id));
assert.equal(keys.size,a.sources.length);assert.equal(a.sources.length,b.sources.length+7);
assert.deepEqual(a.sources.slice(0,b.sources.length),b.sources);
assert.deepEqual(a.sections.slice(0,11),b.sections.slice(0,11));
assert.equal(section.paragraphs.length,3);assert(section.paragraphs.every((p,i)=>p.startsWith(orig.paragraphs[i])));
assert.deepEqual(section.source_keys.slice(0,orig.source_keys.length),orig.source_keys);
assert(section.source_keys.every(k=>keys.has(k)));assert(section.paragraphs.join('').includes('待核'));
assert.equal(section.period_start_year,1959);
assert.deepEqual(a.topic_source_claims.slice(0,11),b.topic_source_claims.slice(0,11));
assert.deepEqual(a.topic_source_claims[11].source_keys,section.source_keys);
for(const k of Object.keys(b).filter(k=>!['sections','sources','topic_source_claims'].includes(k)))assert.deepEqual(a[k],b[k]);
const idx=load(d+'index.json'),t=idx.topics.find(x=>x.id===a.id);
assert.deepEqual(t,old(d+'index.json').topics.find(x=>x.id===a.id));
assert.equal(t.status,'published');assert.equal(t.source_register_state,'candidate_production_pending_independent_review');
assert.equal(g.schema,'atlas-story-geography-guide-v1');assert(g.summary.length>=60&&g.summary.length<=180);assert(g.source_keys.every(k=>keys.has(k)));
const events=new Map();for(const y of [1900,1910,1920,1930,1940,1950,1960]){const p=d+'chronology-'+y+'-'+(y+9)+'.json',c=load(p);for(const e of c.events.filter(e=>t.event_ids.includes(e.id)))events.set(e.id,e);}
assert.deepEqual(g.places.map(p=>p.event_id),['E20-T054-UNION29','E20-T054-COOP31','E20-T054-DEV49','E20-EXIT-GAMBIA']);
for(const p of g.places){assert(t.event_ids.includes(p.event_id));assert(p.source_keys.length&&p.source_keys.every(k=>keys.has(k)));const e=events.get(p.event_id);assert(e);if(p.label.includes('文字')){assert.equal(e.lat,null);assert.equal(e.lng,null);}else{assert.equal(e.lat,13.45274);assert.equal(e.lng,-16.57803);assert.equal(e.fill_authorized,false);}}
console.log('PASS T054 political representation: 7 sources, original 36 paragraphs retained, 2 existing city actions, 2 text-only references, review metadata retained');
