'use strict';
// Independent editorial regression for the five agreed 1951–59 sections.
// The review baseline is the last main before this edit; git parent diff also
// ensures that this PR cannot occupy any other shared data or UI files.
const assert=require('node:assert/strict'),fs=require('node:fs'),cp=require('node:child_process');
const load=p=>JSON.parse(fs.readFileSync(p,'utf8'));
const base='51ae23d8df2107a29402031883b5276d1db59e8d';
const old=p=>JSON.parse(cp.execFileSync('git',['show',base+':'+p],{encoding:'utf8',maxBuffer:20*1024*1024}));
const land='data/stories/serial/e20-t044-kenya-land-1900-1963.json';
const hola='data/stories/serial/e20-hola-kenya-1950-1959.json';
const allowed=['.github/workflows/20c-t044-t045.yml',land,hola,'scripts/test_20c_t044_t045.cjs','scripts/test_kenya_land_hola_editorial.cjs','scripts/browser_kenya_land_hola_editorial.py'].sort();
const changed=cp.execFileSync('git',['diff','--name-only','HEAD^1','HEAD'],{encoding:'utf8'}).trim().split('\n').filter(Boolean).sort();
assert.deepEqual(changed,allowed,'only topic-specific text and QA files allowed');
const [a,h]=[land,hola].map(load),[ao,ho]=[land,hola].map(old);
const strip=(o,fields)=>Object.fromEntries(Object.entries(o).filter(([k])=>!fields.includes(k)));
const body=x=>x.sections.flatMap(s=>s.paragraphs).join('\n');
const chars=x=>body(x).replace(/\[\[[^|]+\|([^\]]+)\]\]/g,'$1').replace(/\n/g,'').length;
const links=s=>[...s.paragraphs.join('').matchAll(/\[\[([A-Z0-9-]+)\|/g)].map(m=>m[1]);
const check=(now,prev,editable,allowSource)=>{
 assert.deepEqual(strip(now,['sections','sources','topic_source_claims']),strip(prev,['sections','sources','topic_source_claims']),'article metadata or relation changed');
 assert.deepEqual(now.sections.map(s=>s.id),prev.sections.map(s=>s.id));
 for(let i=0;i<now.sections.length;i++){
  const n=now.sections[i],o=prev.sections[i];
  assert.deepEqual(links(n),links(o),'stable original event order and multiplicity: '+o.id);
  if(!editable.includes(o.id)){assert.deepEqual(n,o,'out-of-scope section '+o.id);continue;}
  assert(o.period_start_year>=1951&&o.period_end_year<=1959);
  assert.deepEqual(strip(n,['paragraphs','source_keys']),strip(o,['paragraphs','source_keys']));
  assert(o.source_keys.every(k=>n.source_keys.includes(k)),'old section evidence removed');
  assert(n.paragraphs.length>=2);
 }
 assert.deepEqual(now.sources.filter(s=>prev.sources.some(o=>o.id===s.id)),prev.sources,'every old source object/order retained');
 assert.deepEqual(now.sources.filter(s=>!prev.sources.some(o=>o.id===s.id)),allowSource);
 assert.deepEqual(now.topic_source_claims.map(c=>c.section_id),prev.topic_source_claims.map(c=>c.section_id));
 for(let i=0;i<now.topic_source_claims.length;i++){
  const n=now.topic_source_claims[i],o=prev.topic_source_claims[i];
  if(!editable.includes(o.section_id))assert.deepEqual(n,o);
  else {
   assert.deepEqual(strip(n,['source_keys']),strip(o,['source_keys']));
   assert.deepEqual(n.source_keys,now.sections.find(s=>s.id===n.section_id).source_keys);
   assert(o.source_keys.every(k=>n.source_keys.includes(k)));
  }
 }
};
const c56=ho.sources.find(s=>s.id==='E20-KEN-SRC-C56');
assert(c56);
check(a,ao,['t044-8','t044-9'],[c56]);
check(h,ho,['land-before','forfeiture','money'],[]);
assert.deepEqual(a.sections.find(s=>s.id==='t044-10'),ao.sections.find(s=>s.id==='t044-10'),'#752 1961–63 reserved paragraph and sources must not change');
assert.deepEqual(a.sources.slice(-4),ao.sources.slice(-4),'#752 append region must remain untouched');
const idx=load('data/stories/serial/index.json'),before=old('data/stories/serial/index.json');
for(const item of [a,h]){
 const t=idx.topics.find(x=>x.id===item.id);
 assert.deepEqual(t,before.topics.find(x=>x.id===item.id),'original public registry and associations');
 assert.equal(t.status,'published');assert.equal(t.publication_review,'approved');
 assert(item.sections.flatMap(links).every(id=>t.event_ids.includes(id)));
}
assert.deepEqual(a.related_story_ids,[h.id]);assert.deepEqual(h.related_story_ids,[a.id]);
// Institutional figures occur in the main article; no unique data discarded.
for(const fact of ['720万英亩','60,000英亩','1,735英亩','10,609名','100株种苗','111,746份永久产权','89.4万英镑','126.6万英镑','218.9万英镑','770万英镑']){
 assert(body(a).includes(fact),'main article loses existing fact '+fact);
 assert(!body(h).includes(fact),'duplicate institution detail '+fact);
}
// Specific community experiences and distinct emergency fiscal evidence stay.
for(const fact of ['基库尤家庭','佃工','324名领导者','3,097名成员','共有地使用权益','12.5%','25,846英长吨','1,057.7万英镑','682.6万英镑','120.3万英镑','73.6万英镑','东非合计数']){
 assert(body(h).includes(fact),'Hola loses local or distinct economic evidence '+fact);
}
assert(body(a).includes('马赛')&&body(a).includes('效忠者')&&body(a).includes('茅茅支持者'));
assert.equal(h.sections.find(s=>s.id==='money').paragraphs[0],ho.sections.find(s=>s.id==='money').paragraphs[0],'distinct tax and trade evidence stays verbatim');
assert(chars(h)<chars(ho)&&chars(a)+chars(h)<chars(ao)+chars(ho),'net prose must be shorter');
console.log('PASS Kenya editorial: five sections only; all stable IDs, all original sources, reciprocal related links and #752 scope intact; chars', [chars(ao),chars(ho)],'->',[chars(a),chars(h)]);
