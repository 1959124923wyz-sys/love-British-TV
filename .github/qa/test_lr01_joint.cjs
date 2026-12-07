#!/usr/bin/env node
'use strict';
const assert=require('node:assert/strict'),fs=require('node:fs'),cp=require('node:child_process'),c=require('../../js/long-route-contract.js');
const base='b6d5e6ba943da7a963a674f4e082ff204c8e5eb2',articlePath='data/stories/serial/e19-t26-opium-wars-china-treaty-ports-1839-1899.json',crisisPath='data/stories/serial/e19-opium-trade-crisis-1839.json';
const get=p=>JSON.parse(fs.readFileSync(p,'utf8')),old=p=>JSON.parse(cp.execFileSync('git',['show',base+':'+p],{encoding:'utf8',maxBuffer:32*1024*1024}));
const data=get('data/long-running-routes.json');c.validate(data);
assert.equal(data.routes.length,1);const r=data.routes[0];assert.equal(r.id,'LR01');assert.deepEqual(r.valid_years,[1830,1831,1832]);assert.deepEqual(r.observations.map(o=>[o.year,o.vessel]),[[1830,'Jamesina'],[1831,'Red Rover'],[1832,'Sylph']]);
assert.deepEqual(r.segments,[[[20.5,88.3],[19.7,88.3]],[[21.9,113.7],[22,113.7]]]);assert.deepEqual(r.gap_notes[0].from,r.segments[0].at(-1));assert.deepEqual(r.gap_notes[0].to,r.segments[1][0]);assert(r.note.includes(r.gap_notes[0].reason));assert.equal(r.gap_notes.length,1);assert.equal(r.gap_notes[0].reason,'孟加拉湾外海与珠江口外海之间的远洋中段及共同经停无据，留白；两端短线仅表示已证港区和交易海域的出入方向；珠江口端仅保留南部已证外海范围内的纯水短示意，岛屿附近及更内侧水道均留白');assert.deepEqual(r.coords,[[22.56263,88.36304],[22.25,113.7]],'archival endpoint references unchanged');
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
console.log('PASS LR01: exact #841 T26, all 99 tokens, original date bounds, 33 sources, draft crisis unchanged; 3 evidence years, 2 separate regional cues');
