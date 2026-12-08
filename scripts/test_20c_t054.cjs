'use strict';
const fs = require('node:fs'), assert = require('node:assert/strict');
const read = p => JSON.parse(fs.readFileSync(p, 'utf8'));
const prefix='data/stories/serial/', idx=read(prefix+'index.json'), id='E20-T054-GAMBIA-GROUNDNUT-TAX-LABOUR-1900-1965';
const t=idx.topics.find(e=>e.id===id), story=require('./gambia_release_expectations.cjs').restoreArticle(read(t.article_file)), years=[1900,1910,1920,1930,1940,1950,1960];
const published=t.status==='published'&&t.publication_review==='approved';
assert(published||(t.status==='editorial_review'&&t.publication_review==='not_submitted'));
const ids=new Set(story.sources.map(s=>s.id)), events=new Map(), points=new Map();
assert.equal(ids.size,story.sources.length);
assert.equal(story.sections.length,12);
assert(story.sections.every(s=>s.paragraphs.length===3&&s.source_keys.every(k=>ids.has(k))&&s.period_start_year>=1900&&s.period_end_year<=1965));
const linkIds=[...new Set(story.sections.flatMap(s=>s.paragraphs.flatMap(p=>[...p.matchAll(/\[\[([A-Z0-9-]+)\|/g)].map(m=>m[1]))))];
assert.deepEqual(t.event_ids,linkIds);
assert.deepEqual(t.review_event_ids,linkIds.filter(e=>e!=='E20-EXIT-GAMBIA'));
for(const y of years){
 const c=read(prefix+`chronology-${y}-${y+9}.json`);
 for(const e of c.events.filter(e=>e.id.startsWith('E20-T054-')||e.id==='E20-EXIT-GAMBIA')){
  assert(!events.has(e.id)); events.set(e.id,e);
  if(e.id==='E20-EXIT-GAMBIA')continue;
  assert(e.source_ids.every(k=>ids.has(k)&&c.sources.some(s=>s.id===k)));
  assert(e.year>=y&&e.year<=y+9);
  assert.equal(e.fill_authorized,false);
  assert.equal(e.area_sqkm,null);
 }
 for(const f of read(`data/twentieth-century-spatial-${y}-${y+9}.geojson`).features.filter(f=>f.id.startsWith('e20-t054-'))){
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
assert.equal(points.size,4);
for(const point of points.values()){
 assert.deepEqual(point.geometry.coordinates,[-16.57803,13.45274]);
 assert(point.properties.source_ids.includes('E20-T054-SRC-G'));
 assert.equal(point.properties.related_event_ids.length,1);
}
assert.equal(events.size,17);
assert(linkIds.every(id=>events.has(id)));
const body=fs.readFileSync('app.js','utf8');
const gate=new Function('reviewParams',body.slice(body.indexOf('function modern20cReviewGate('),body.indexOf('async function fetchModernAtlas('))+'\nreturn modern20cReviewGate;');
for(const y of years){
 const publicGate=gate({get:()=>null})(y,idx), reviewGate=gate({get:()=>'1'})(y,idx);
 assert(t.review_event_ids.every(id=>publicGate.eventIds.has(id)===!published&&!reviewGate.eventIds.has(id)));
 assert(t.review_feature_ids.every(id=>publicGate.featureIds.has(id)===!published&&!reviewGate.featureIds.has(id)));
 assert(!publicGate.eventIds.has('E20-EXIT-GAMBIA'));
}
assert.equal(events.get('E20-T054-TAX14').date_label,'1914—1945年');
assert.equal(events.get('E20-T054-COOP31').date_label,'1931—1932年前后');
assert(story.sections.some(s=>s.paragraphs.join('').includes('待运库存')));
assert(story.sections.some(s=>s.paragraphs.join('').includes('9015和5757人')));
assert(story.sources.some(x=>x.access.includes('CRN1/7')&&x.url.includes('/bitstream/')));
assert.equal(events.get('E20-EXIT-GAMBIA').source_ids[0],'20EXIT-UN');
const render=require('../js/atlas-reader-copy.js');
const visible=story.sections.flatMap(s=>s.paragraphs).map(p=>render.narrative(p)).join('').replace(/\[\[[^|]+\|([^\]]+)\]\]/g,'$1');
assert(visible.length>=3000,'rendered narrative must meet the production length baseline');
assert(story.lead.length>=120&&story.sections.flatMap(s=>s.paragraphs).join('').replace(/\[\[[^|]+\|([^\]]+)\]\]/g,'$1').length>=3000);
console.log('PASS T054: seven decades, sources, historical point limits and review isolation');
