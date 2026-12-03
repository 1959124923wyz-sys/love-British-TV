'use strict';
const fs = require('node:fs'), assert = require('node:assert/strict');
const read = p => JSON.parse(fs.readFileSync(p, 'utf8'));
const prefix='data/stories/serial/', idx=read(prefix+'index.json'), id='E20-T057-COPPERBELT-MINERAL-RIGHTS-1922-1964';
const t=idx.topics.find(e=>e.id===id), story=read(t.article_file), years=[1920,1930,1940,1950,1960];
const published=t.status==='published'&&t.publication_review==='approved';
assert(published||(t.status==='editorial_review'&&t.publication_review==='not_submitted'));
const ids=new Set(story.sources.map(s=>s.id)), events=new Map(), points=new Map();
assert.equal(ids.size,story.sources.length);
assert.equal(story.sections.length,12);
assert(story.sections.every(s=>s.paragraphs.length===3&&s.source_keys.every(k=>ids.has(k))&&s.period_start_year>=1922&&s.period_end_year<=1964));
const linkIds=[...new Set(story.sections.flatMap(s=>s.paragraphs.flatMap(p=>[...p.matchAll(/\[\[([A-Z0-9-]+)\|/g)].map(m=>m[1]))))];
assert.deepEqual(t.event_ids,linkIds);
assert.deepEqual(t.review_event_ids,linkIds.filter(e=>e!=='E20-EXIT-ZAMBIA'));
for(const y of years){
 const c=read(prefix+`chronology-${y}-${y+9}.json`);
 for(const e of c.events.filter(e=>e.id.startsWith('E20-T057-')||e.id==='E20-EXIT-ZAMBIA')){
  assert(!events.has(e.id)); events.set(e.id,e);
  if(e.id==='E20-EXIT-ZAMBIA')continue;
  assert(e.source_ids.every(k=>ids.has(k)&&c.sources.some(s=>s.id===k)));
  assert(e.year>=y&&e.year<=y+9);
  assert.equal(e.fill_authorized,false);
  assert.equal(e.area_sqkm,null);
 }
 for(const f of read(`data/twentieth-century-spatial-${y}-${y+9}.geojson`).features.filter(f=>f.id.startsWith('e20-t057-'))){
  const p=f.properties, e=events.get(p.related_event_ids[0]);
  assert.equal(f.geometry.type,'Point');
  assert.deepEqual(f.geometry.coordinates,[e.lng,e.lat]);
  assert(p.source_ids.every(k=>c.sources.some(s=>s.id===k)));
  assert.equal(p.area_sqkm,null);assert.equal(p.fill_authorized,false);assert.equal(p.territorial_claim,false);
  assert.equal(p.exclude_from_area_aggregation,true);
  points.set(f.id,f);
 }
}
assert.deepEqual(new Set(t.review_feature_ids),new Set(points.keys()));
assert.equal(points.size,2);
assert.equal(events.size,16);
assert(linkIds.every(id=>events.has(id)));
const body=fs.readFileSync('app.js','utf8');
const gate=new Function('reviewParams',body.slice(body.indexOf('function modern20cReviewGate('),body.indexOf('async function fetchModernAtlas('))+'\nreturn modern20cReviewGate;');
for(const y of years){
 const publicGate=gate({get:()=>null})(y,idx), reviewGate=gate({get:()=>'1'})(y,idx);
 assert(t.review_event_ids.every(id=>publicGate.eventIds.has(id)===!published&&!reviewGate.eventIds.has(id)));
 assert(t.review_feature_ids.every(id=>publicGate.featureIds.has(id)===!published&&!reviewGate.featureIds.has(id)));
 assert(!publicGate.eventIds.has('E20-EXIT-ZAMBIA'));
}
assert.equal(events.get('E20-T057-ROY49').year,1949);
assert.equal(events.get('E20-T057-AG50').date_label,'1950年9月14日');
assert.equal(events.get('E20-T057-RIGHT64').date_label,'1964年10月24日');
assert(story.sections[8].paragraphs.join('').includes('净收益的20%'));
console.log('PASS T057: event/source alignment, distinct dated legal records and candidate/ordinary map isolation');
