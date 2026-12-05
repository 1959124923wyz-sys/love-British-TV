'use strict';
const fs = require('node:fs'), assert = require('node:assert/strict');
const read = p => JSON.parse(fs.readFileSync(p, 'utf8'));
const prefix='data/stories/serial/', idx=read(prefix+'index.json'), id='E20-T055-TOGOLAND-CAMEROONS-MANDATES-1914-1961';
const t=idx.topics.find(e=>e.id===id), story=read(t.article_file), years=[1910,1920,1940,1950,1960];
const published=t.status==='published'&&t.publication_review==='approved';
assert(published||(t.status==='editorial_review'&&t.publication_review==='not_submitted'));
const ids=new Set(story.sources.map(s=>s.id)), events=new Map(), points=new Map();
assert.equal(ids.size,story.sources.length);
assert.equal(story.sections.length,12);
assert(story.sections.every(s=>s.paragraphs.length===({"e20-t055-8":4,"e20-t055-10":5}[s.id]||3)&&s.source_keys.every(k=>ids.has(k))&&s.period_start_year>=1914&&s.period_end_year<=1961));
const linkIds=[...new Set(story.sections.flatMap(s=>s.paragraphs.flatMap(p=>[...p.matchAll(/\[\[([A-Z0-9-]+)\|/g)].map(m=>m[1]))))];
assert.deepEqual(t.event_ids,linkIds);
assert.deepEqual(t.review_event_ids,linkIds.filter(e=>e!=='E20-KEN-GHANA'));
for(const y of years){
 const c=read(prefix+`chronology-${y}-${y+9}.json`);
 for(const e of c.events.filter(e=>e.id.startsWith('E20-T055-')||e.id==='E20-KEN-GHANA')){
  assert(!events.has(e.id)); events.set(e.id,e);
  if(e.id==='E20-KEN-GHANA')continue;
  assert(e.source_ids.every(k=>ids.has(k)&&c.sources.some(s=>s.id===k)));
  assert(e.year>=y&&e.year<=y+9);
  assert.equal(e.fill_authorized,false);
  assert.equal(e.area_sqkm,null);
 }
 for(const f of read(`data/twentieth-century-spatial-${y}-${y+9}.geojson`).features.filter(f=>f.id.startsWith('e20-t055-'))){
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
assert.equal(points.size,1);
for(const point of points.values()){
 assert.deepEqual(point.geometry.coordinates,[9.36005,4.075]);
 assert(point.properties.source_ids.includes('E20-T055-SRC-GEO'));
 assert.equal(point.properties.related_event_ids.length,1);
}
assert.equal(events.size,25);
assert(linkIds.every(id=>events.has(id)));
const body=fs.readFileSync('app.js','utf8');
const gate=new Function('reviewParams',body.slice(body.indexOf('function modern20cReviewGate('),body.indexOf('async function fetchModernAtlas('))+'\nreturn modern20cReviewGate;');
for(const y of years){
 const publicGate=gate({get:()=>null})(y,idx), reviewGate=gate({get:()=>'1'})(y,idx);
 assert(t.review_event_ids.every(id=>publicGate.eventIds.has(id)===!published&&!reviewGate.eventIds.has(id)));
 assert(t.review_feature_ids.every(id=>publicGate.featureIds.has(id)===!published&&!reviewGate.featureIds.has(id)));
 assert(!publicGate.eventIds.has('E20-KEN-GHANA'));
}
assert.equal(events.get('E20-T055-M22').date_label,'1922年7月20日');
assert.equal(events.get('E20-T055-TOGO57').date_label,'1957年3月6日');
assert.equal(events.get('E20-T055-NORTH61').date_label,'1961年6月1日');
assert.equal(events.get('E20-T055-SOUTH61').date_label,'1961年10月1日');
assert(events.get('E20-T055-TOGO56').description.includes('霍和克潘杜'));
assert(events.get('E20-T055-C61VOTE').description.includes('233,571'));
assert(events.get('E20-T055-C61VOTEN').description.includes('146,296'));
assert([...events.values()].every(e=>e.id==='E20-KEN-GHANA'||e.id==='E20-T055-TIKO61'||(e.lat===null&&e.lng===null)));
assert(!t.review_route_ids.length);
const render=require('../js/atlas-reader-copy.js');
const visible=story.sections.flatMap(s=>s.paragraphs).map(p=>render.narrative(p)).join('').replace(/\[\[[^|]+\|([^\]]+)\]\]/g,'$1');
assert(visible.length>=3000,'rendered narrative must meet the production length baseline');
assert(story.lead.length>=120&&story.sections.flatMap(s=>s.paragraphs).join('').replace(/\[\[[^|]+\|([^\]]+)\]\]/g,'$1').length>=3000);
for(const text of [visible,...[...events.values()].filter(e=>e.id.startsWith('E20-T055-')).flatMap(e=>[e.description,e.short_description])]){
 assert(!/原卷|待核|本节点仅|正式版|候审|不能把整个英属喀麦隆画|非精确事件|不画/.test(text));
}
console.log('PASS T055: five decades, sources, historical point limits and review isolation');
