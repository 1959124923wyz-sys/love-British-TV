#!/usr/bin/env node
'use strict';
const assert=require('node:assert/strict'),fs=require('node:fs'),cp=require('node:child_process'),c=require('../../js/long-route-contract.js');
const base='b6d5e6ba943da7a963a674f4e082ff204c8e5eb2',articlePath='data/stories/serial/e19-t26-opium-wars-china-treaty-ports-1839-1899.json',crisisPath='data/stories/serial/e19-opium-trade-crisis-1839.json';
const get=p=>JSON.parse(fs.readFileSync(p,'utf8')),old=p=>JSON.parse(cp.execFileSync('git',['show',base+':'+p],{encoding:'utf8',maxBuffer:32*1024*1024}));
const data=get('data/long-running-routes.json');c.validate(data);
assert.equal(data.routes.length,1);const r=data.routes[0];assert.equal(r.id,'LR01');assert.deepEqual(r.valid_years,[1830,1831,1832]);assert.deepEqual(r.observations.map(o=>[o.year,o.vessel]),[[1830,'Jamesina'],[1831,'Red Rover'],[1832,'Sylph']]);
assert.deepEqual(r.segments,[[[20.5,88.3],[19.7,88.3],[9,92.5],[6,93.5],[6.2,96],[5.8,98],[4.5,99],[3.4,100.4],[2.675,101],[2.375,101.5],[2.05,102],[1.475,102.8],[1.3,103.2],[1.175,103.5],[1.14,103.65],[1.175,103.8],[1.25,104],[1.25,104.2],[1.3,104.4],[1.6,104.7],[3,105.6],[6,106.5],[13,113],[21.9,113.7],[22,113.7]]]);assert.deepEqual(r.gap_notes,[]);assert.equal(r.geometry_status,'continuous_inferred_trade_corridor');assert.equal(r.geometry_precision,'inferred_continuous_water_only_corridor_between_documented_endpoint_regions_not_ship_positions');assert.deepEqual(r.coords,[[22.56263,88.36304],[22.25,113.7]],'archival endpoint references unchanged');assert(r.name.includes('贸易走廊'));assert(!/远洋中段|留白|缺段|非船位|方向示意/.test(r.note));assert(r.cartographic_note.includes('not evidence'));
for(const mutate of [
 d=>{const r=d.routes[0],p=r.segments[0];r.segments=[p.slice(0,2),p.slice(2)];r.gap_notes=[{after_segment:0,from:p[1],to:p[2],source_ids:[r.source_ids[0]],reason:'QA intentional break'}];r.note+=' QA intentional break';},
 d=>{const r=d.routes[0];r.segments[0][1]=r.segments[0][0];},
 d=>{const r=d.routes[0];delete r.cartographic_note;},
 d=>{const r=d.routes[0];r.segments[0][1]=[0,-170];}
]){const bad=structuredClone(data);mutate(bad);assert.throws(()=>c.validate(bad),/Long route contract/);}
const a=get(articlePath),b=old(articlePath),idx=get('data/stories/serial/index.json');
const meta=idx.topics.find(t=>t.id===a.id);assert.equal(meta.status,'published');assert.equal(meta.publication_review,'approved');
assert.deepEqual(idx,old('data/stories/serial/index.json'));assert.deepEqual(get(crisisPath),old(crisisPath));
const hidden=idx.topics.find(t=>t.id==='E19-OPIUM-TRADE-CRISIS');assert.equal(hidden.status,'editorial_review');assert.equal(hidden.publication_review,'not_submitted');
assert.deepEqual(r.story_links,[{story_id:a.id,section_id:'finance',year:1832}]);
const tokens=s=>s.sections.flatMap(x=>x.paragraphs.flatMap(p=>Array.from(p.matchAll(/\[\[([^\]]+)\]\]/g),m=>m[1])));
assert.deepEqual(tokens(a),tokens(b));assert.equal(tokens(a).length,99);assert.equal(a.start_year,b.start_year);assert.equal(a.end_year,b.end_year);assert.equal(a.sources.length,33);assert.deepEqual(a.sources.slice(0,29),b.sources);
assert.equal(a.sections.length,14);assert.equal(a.sections.reduce((n,s)=>n+s.paragraphs.length,0),44);
assert.equal(cp.execFileSync('git',['hash-object',articlePath],{encoding:'utf8'}).trim(),'e036e9ed51e962849c3a4c9d68b518635a71e2f1','exact #841 T26 article');
for(const s of a.sections){const original=b.sections.find(x=>x.id===s.id);if(!['finance','humen'].includes(s.id))assert.deepEqual(s,original);}
assert.deepEqual(a.topic_source_claims.slice(0,b.topic_source_claims.length),b.topic_source_claims);
assert(!data.routes.some(r=>/LR0[23]/.test(r.id)));assert(!JSON.stringify(data).includes('QA ONLY'));
for(const y of [1829,1830,1831,1832,1833,1837,1838,1839])assert.equal(c.exactYear(r,y),[1830,1831,1832].includes(y));
console.log('PASS LR01: exact #841 T26, all 99 tokens, original date bounds, 33 sources, draft crisis unchanged; 3 evidence years, one continuous 24-edge water corridor');
