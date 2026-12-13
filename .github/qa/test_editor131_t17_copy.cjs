'use strict';
const assert=require('node:assert/strict'),fs=require('node:fs'),cp=require('node:child_process'),h=require('../../scripts/editor131_t17_copy_expectations.cjs'),f=h.f,lr=require('../../scripts/lr26_indigo_release_expectations.cjs');
const old=p=>cp.execFileSync('git',['show',f.baseline+':'+p],{encoding:'utf8',maxBuffer:32*1024*1024}),raw=p=>fs.readFileSync(p,'utf8'),b=JSON.parse(old(f.article_file)),a=JSON.parse(raw(f.article_file));
assert.equal(h.hash(old(f.article_file)),f.original_blob);assert.deepEqual(a,h.apply(b));assert.equal(h.fmt(h.restore(a)),old(f.article_file));assert.equal(raw(f.article_file),h.fmt(a));
assert.deepEqual(f.edits.map(e=>e.section_id),['T17-3','T17-4','T17-5','T17-6','T17-7','T17-8','T17-9','T17-10']);
const tokens=x=>x.sections.flatMap(s=>s.paragraphs.flatMap(t=>t.match(/\[\[[^\]]+\]\]/g)||[]));assert.deepEqual(tokens(a),tokens(b));assert.equal(tokens(a).length,12);
assert.deepEqual(a.sources,b.sources);assert.deepEqual(a.topic_source_claims,b.topic_source_claims);
for(const p of [lr.f.catalog_path,'data/stories/serial/index.json','data/stories/serial/chronology-1850-1859.json','data/stories/serial/chronology-1860-1869.json','app.js','index.html'])assert.equal(p===lr.f.catalog_path?require('../../scripts/editor141_round2_joint_expectations.cjs').catalogBeforeTin(raw(p)):raw(p),old(p),p);
assert.deepEqual(require('../../scripts/editor141_round2_joint_expectations.cjs').scopeFor(926,cp.execFileSync('git',['diff','--name-only',f.baseline,'HEAD','--','data','app.js','index.html','css','js'],{encoding:'utf8'}).trim().split('\n')),[f.article_file]);
assert(lr.assertCurrentIncrement());
for(const edit of f.edits){const wrong=structuredClone(a);wrong.sections.find(s=>s.id===edit.section_id).paragraphs[1]+='未审核';assert.throws(()=>h.restore(wrong));}
for(const mutate of [x=>x.sections[0].paragraphs[0]+='未审核',x=>x.sources.pop(),x=>x.topic_source_claims.pop(),x=>x.sections[3].paragraphs.pop(),x=>x.sections[9].primary_event_id='invalid']){const wrong=structuredClone(a);mutate(wrong);assert.notDeepEqual(h.restore(wrong),b);}
console.log('PASS T17 encyclopedia exact 8 sections and lead; 12 anchors, all #925 paragraphs, 101 routes, all original sources/events/UI and 13 negative controls');
