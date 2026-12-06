'use strict';
const fs = require('node:fs'), assert = require('node:assert/strict');
const read = p => JSON.parse(fs.readFileSync(p, 'utf8'));
const prefix='data/stories/serial/', idx=read(prefix+'index.json'), id='E20-T065-SEYCHELLES-PLANTATIONS-LABOUR-EXILE-1900-1976';
const t=idx.topics.find(e=>e.id===id), story=read(t.article_file), years=[1900,1920,1930,1940,1950,1960,1970];
const published=(t.status==='published'&&t.publication_review==='approved')||(t.public_preview===true&&t.id.startsWith('E20-')&&t.status==='editorial_review'&&t.publication_review==='not_submitted');
assert(published||(t.status==='editorial_review'&&t.publication_review==='not_submitted'));
const ids=new Set(story.sources.map(s=>s.id)), events=new Map(), points=new Map();
assert.equal(ids.size,story.sources.length);
assert.equal(story.sections.length,14);
const additions=['E20-IO79-SE-CONST70','E20-IO79-SE-COAL75'];
assert(story.sections.every(s=>s.paragraphs.length===({ 'io79-se70':2,'io79-se75':2,'e20-t065-11':4,'e20-t065-12':4 }[s.id]||3)&&s.source_keys.every(k=>ids.has(k))&&s.period_start_year>=1900&&s.period_end_year<=1976));
const linkIds=[...new Set(story.sections.flatMap(s=>s.paragraphs.flatMap(p=>[...p.matchAll(/\[\[([A-Z0-9-]+)\|/g)].map(m=>m[1]))))];
assert.deepEqual(t.event_ids,linkIds);
const reused=['E20-T027-EXILE2','E20-T032-EXILE','E20-T032-RELEASE','E20-EXIT-SEYCHELLES','E20-T051-EXILE00','E20-T051-YAA01','E20-T040-EX56','E20-T040-MA56','E20-T040-REL57','E20-T066-ORDER76'];
assert.deepEqual(t.review_event_ids,linkIds.filter(e=>!reused.includes(e)));
for(const y of years){
 const c=read(prefix+`chronology-${y}-${y+9}.json`);
 for(const e of c.events.filter(e=>e.id.startsWith('E20-T065-')||additions.includes(e.id)||reused.includes(e.id))){
  assert(!events.has(e.id)); events.set(e.id,e);
  if(reused.includes(e.id))continue;
  assert(e.source_ids.every(k=>ids.has(k)&&c.sources.some(s=>s.id===k)));
  assert(e.year>=y&&e.year<=y+9);
  assert.equal(e.fill_authorized,false);
  assert.equal(e.area_sqkm,null);
 }
 for(const f of read(`data/twentieth-century-spatial-${y}-${y+9}.geojson`).features.filter(f=>f.id.startsWith('e20-t065-'))){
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
 assert.deepEqual(point.geometry.coordinates,[55.47426,-4.67643]);
 assert(point.properties.source_ids.includes('E20-T065-SRC-GEO'));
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
 assert(reused.every(re=>!publicGate.eventIds.has(re)));
}
assert.equal(events.get('E20-T065-EXILE01').year,1901);
assert.equal(events.get('E20-T065-PARTY63').year,1963);
assert.equal(events.get('E20-T065-PARTY64').year,1964);
assert(events.get('E20-T065-WAGETABLE56').description.includes('男工22卢比、女工11卢比'));
assert(events.get('E20-T065-TAX53').source_ids.includes('E20-T065-SRC-TAX'));
assert([...events.values()].every(e=>reused.includes(e.id)||e.id==='E20-T065-CIN08'||(e.lat===null&&e.lng===null)));
assert(!t.review_route_ids.length);
const render=require('../js/atlas-reader-copy.js');
const visible=story.sections.flatMap(s=>s.paragraphs).map(p=>render.narrative(p)).join('').replace(/\[\[[^|]+\|([^\]]+)\]\]/g,'$1');
assert(visible.length>=3000,'rendered narrative must meet the production length baseline');
assert(story.lead.length>=120&&story.sections.flatMap(s=>s.paragraphs).join('').replace(/\[\[[^|]+\|([^\]]+)\]\]/g,'$1').length>=3000);
for(const text of [visible,...[...events.values()].filter(e=>e.id.startsWith('E20-T065-')||additions.includes(e.id)).flatMap(e=>[e.description,e.short_description])]){
 assert(!/原卷|待核|本节点仅|正式版|候审|未调清的数字|非精确事件|不画/.test(text));
}
console.log('PASS T065: seven decades, sources, historical point limits and review isolation');
