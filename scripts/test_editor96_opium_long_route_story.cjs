#!/usr/bin/env node
'use strict';
// Standalone editorial candidate check, not wired into CI.
// Run on this isolated candidate: node scripts/test_editor96_opium_long_route_story.cjs
// Baseline and evidence: b6d5e6ba943da7a963a674f4e082ff204c8e5eb2; editor91 #839,
// 051ef9d109db405108a03aeebf3c0471bfd19820. No public route IDs or geometry authorized.
// Handoff: T26 finance (story-section-finance), humen (story-section-humen);
// crisis auction (story-section-auction), canton (story-section-canton).
// Crisis is editorial_review/not_submitted in index; T26 is published/approved.
// Public linkage must prefer T26 until crisis is independently approved; 1830–1838
// is a historical observation window, not a registered route's availability.
// Preserve story dates: both linkable sections are 1839 background sections.
// Do not generate route entry until actual public route ID + evidence year exist.
const assert=require('node:assert/strict');
const {execFileSync}=require('node:child_process');
const path=require('node:path');
const root=path.resolve(__dirname,'..');
const base='b6d5e6ba943da7a963a674f4e082ff204c8e5eb2';
const dir='data/stories/serial/';
const files=[dir+'e19-opium-trade-crisis-1839.json',dir+'e19-t26-opium-wars-china-treaty-ports-1839-1899.json'];
const self='scripts/test_editor96_opium_long_route_story.cjs';
const git=(...args)=>execFileSync('git',args,{cwd:root,encoding:'utf8',maxBuffer:64*1024*1024});
const load=(rev,f)=>JSON.parse(git('show',rev+':'+f));
const oldIndex=load(base,dir+'index.json'), index=load('HEAD',dir+'index.json');
assert.deepEqual(index,oldIndex);
assert.equal(git('merge-base',base,'HEAD').trim(),base);
assert.deepEqual(git('diff','--name-only',base,'HEAD').trim().split('\n').sort(),[...files,self].sort());
const tokens=x=>x.sections.flatMap(s=>s.paragraphs.flatMap(p=>[...p.matchAll(/\[\[([A-Za-z0-9-]+)\|([^\]]+)\]\]/g)].map(m=>m[0])));
for(const [i,f] of files.entries()){
 const old=load(base,f),now=load('HEAD',f),allowed=i?['finance','humen']:['auction','canton'];
 assert.deepEqual(Object.keys(now),Object.keys(old));
 for(const k of Object.keys(old))if(!['sections','sources','topic_source_claims'].includes(k))assert.deepEqual(now[k],old[k],k);
 assert.deepEqual(now.sections.map(s=>s.id),old.sections.map(s=>s.id));
 assert.deepEqual(now.sources.slice(0,old.sources.length),old.sources);
 assert.deepEqual(now.topic_source_claims.slice(0,old.topic_source_claims.length),old.topic_source_claims);
 assert.deepEqual(tokens(now),tokens(old));
 const keys=new Set(now.sources.map(s=>s.id));assert.equal(keys.size,now.sources.length);
 for(const [j,s] of now.sections.entries()){
  const o=old.sections[j];
  if(!allowed.includes(s.id))assert.deepEqual(s,o,s.id);
  else{
   for(const k of Object.keys(o).filter(k=>!['paragraphs','source_keys'].includes(k)))assert.deepEqual(s[k],o[k],s.id+':'+k);
   assert.deepEqual(s.source_keys.slice(0,o.source_keys.length),o.source_keys);
   for(const p of o.paragraphs)assert(s.paragraphs.some(q=>q.startsWith(p)),'original prose lost');
  }
  assert(s.source_keys.every(k=>keys.has(k)));
  assert(s.period_start_year>=now.start_year&&s.period_end_year<=now.end_year);
 }
 for(const c of now.topic_source_claims){
  assert(now.sections.some(s=>s.id===c.section_id));
  assert(c.source_keys.every(k=>keys.has(k))&&c.verification_depth);
 }
 for(const s of now.sources)assert(s.url.startsWith('https://')&&s.label&&s.access);
 const meta=index.topics.find(t=>t.id===now.id);
 assert.deepEqual([...new Set(tokens(now).map(t=>t.split('|')[0].slice(2)))].sort(),[...meta.event_ids].sort());
 assert.equal(meta.status,i?'published':'editorial_review');
 assert.equal(meta.publication_review,i?'approved':'not_submitted');
 assert(!/\[\[LR0|(?:https?:\/\/)|(?:route_id|routeId)/.test(now.sections.flatMap(s=>s.paragraphs).join('\n')));
 assert.equal(now.sections.length,i?14:5);
 assert.equal(now.sections.reduce((n,s)=>n+s.paragraphs.length,0),i?44:12);
 assert.equal(now.sources.length,i?33:26);
 assert.equal(tokens(now).length,i?99:7);
 const prose=now.sections.filter(s=>allowed.includes(s.id)).flatMap(s=>s.paragraphs).join('\n');
 assert(prose.includes('1830—1838')&&prose.includes('伶仃洋')&&prose.includes('孟买')&&prose.includes('待'));
 if(!i)for(const evidence of ['Jamesina','Red Rover','Sylph','尚未返回','交货账尚未核见'])assert(prose.includes(evidence));
 console.log('PASS',now.id,'sections, source/claim integrity, exact original event tokens, status and scope');
}
console.log('PASS editor96 isolated story candidate; no route links or registry changes');
// Known separate gate: scripts/test_19c_t26_topic_map.cjs hardcodes sources.length===29.
// New traceable sources make that count 33. Do not bypass, silently remove sources,
// or modify the shared test/CI within this candidate. Coordinator must update that
// assertion with independent review; all existing 99 event tokens/44 paragraphs remain.
// Actual remote readback: 229 individual assertions passed on body-only head
// 9fcf6b64c3774939f86f58c57a433bf586530324. Native Node/browser not run here
// (container cannot resolve github.com); this script is supplied for checkout validation.
