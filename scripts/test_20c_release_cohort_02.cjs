'use strict';
const fs = require('node:fs');
const assert = require('node:assert/strict');
const read = f => JSON.parse(fs.readFileSync(f,'utf8'));
const path = 'data/stories/serial/';
const registry = read(path+'index.json');
const cohort = [{"id":"E20-T094-EMPIRE-OPIUM-MONOPOLIES-PUBLIC-REVENUE-1900-1947","n":"E20-T094","year":1925,"focus":"E20-T094-FUND25","ordinary":false,"point":"e20-t094-singapore-fund-reference","eventIds":["E20-T094-QING06","E20-T094-ACT06","E20-T094-IND13","E20-T094-RULE10","E20-T094-PACT11","E20-T094-HALT13","E20-T094-FUND25","E20-T094-STRAIT26","E20-T094-HK26","E20-T094-END45","E20-T094-BAN46","E20-T094-ASK46","E20-T094-EST47"],"reused":[],"firstHeading":"政府收了什么钱","sectionCount":12},{"id":"E20-T099-COLONIAL-WITHDRAWAL-AND-MIGRATED-ARCHIVES-1957-1999","n":"E20-T099","year":1963,"focus":"E20-T099-HAY63","ordinary":false,"point":"e20-t099-hay63-reference","eventIds":["E20-T099-MAL57","E20-T099-UG60","E20-T099-GUIDE61","E20-T099-DG61","E20-T099-BOR63","E20-T099-KEN63","E20-T099-HAY63","E20-T099-KEN67","E20-T099-PAR71","E20-T099-KEN74","E20-T099-ADEN82","E20-T099-HANS94","E20-T099-DEB95"],"reused":[],"firstHeading":"档案缺失并不是同一件事","sectionCount":12},{"id":"E20-T103-SOUTH-AFRICA-APARTHEID-BRITISH-TRADE-POLICY-1960-1999","n":"E20-T103","year":1990,"focus":"E20-T103-TALKS","ordinary":false,"point":"e20-t103-cape-town-parliament","eventIds":["E20-T103-U181","E20-T103-U190","E20-T103-H64","E20-T103-H70","E20-T103-H74","E20-T103-H75","E20-T103-U418","E20-T103-NASSAU","E20-T103-DEB","E20-T103-TRD","E20-T103-TALKS","E20-T103-ANC90","E20-T103-LAW91","E20-T103-UN93","E20-T103-ELEC","E20-T103-UN94","E20-T103-TRC98"],"reused":[],"firstHeading":"联合国两次表决和英国的选择","sectionCount":11}];
const app = fs.readFileSync('app.js','utf8');
const gate = new Function('reviewParams',app.slice(app.indexOf('function modern20cReviewGate('),app.indexOf('async function fetchModernAtlas('))+'\nreturn modern20cReviewGate;');
const raw = new Map(), points = new Map();
for(let y=1900;y<2000;y+=10) {
  const c = read(path+`chronology-${y}-${y+9}.json`);
  for(const event of c.events) raw.set(event.id, {event, c});
  for(const f of read(`data/twentieth-century-spatial-${y}-${y+9}.geojson`).features) points.set(f.id,{f,c});
}
for(const r of cohort) {
  const t = registry.topics.find(t=>t.id===r.id);
  assert(t, r.id);
  const eligible=(t.status==='published'&&t.publication_review==='approved')||(t.public_preview===true&&t.id.startsWith('E20-')&&t.status==='editorial_review'&&t.publication_review==='not_submitted');
  assert(eligible||(t.status==='editorial_review'&&t.publication_review==='not_submitted'));
  assert(fs.existsSync(t.source_register_path));
  assert.equal(t.review_chapter_start, Math.floor(t.origin_year/10)*10, t.id+' review decade');
  assert.deepEqual([...t.review_event_ids].sort(), [...r.eventIds].sort());
  assert.deepEqual(t.review_feature_ids,[r.point]);
  const a = read(t.article_file), keys = new Set(a.sources.map(s=>s.id));
  assert.equal(a.id,t.id);
  assert.equal(a.sections.length,r.sectionCount);
  assert(a.topic_source_claims.every(c=>c.source_keys.every(k=>keys.has(k))&&a.sections.some(s=>s.id===c.section_id)));
  const copy = require('../js/atlas-reader-copy.js');
  const text = a.sections.flatMap(s=>s.paragraphs).map(copy.narrative).join('').replace(/\[\[[^|]+\|([^\]]+)\]\]/g,'$1');
  assert(text.length>=3000, t.id+' narrative length '+text.length);
  const publicGate=gate({get:()=>null})(r.year,registry), reviewGate=gate({get:()=>'1'})(r.year,registry);
  for(const id of r.eventIds) {
    assert.equal(publicGate.eventIds.has(id),!eligible,id);
    assert.equal(reviewGate.eventIds.has(id),false,id);
    const {event,c}=raw.get(id);
    assert.equal(event.fill_authorized,false,id);
    assert.equal(event.area_sqkm,null,id);
    assert(event.source_ids.every(k=>keys.has(k)&&c.sources.some(s=>s.id===k)),id);
  }
  for(const id of r.reused) { assert(raw.has(id),id); assert.equal(publicGate.eventIds.has(id),false,id); }
  assert.equal(publicGate.featureIds.has(r.point),!eligible,r.point);
  assert.equal(reviewGate.featureIds.has(r.point),false);
  const {f,c} = points.get(r.point), p=f.properties;
  assert.equal(f.geometry.type,'Point');
  assert.equal(p.fill_authorized,false); assert.equal(p.area_sqkm,null); assert.equal(p.territorial_claim,false);
  assert.equal(p.exclude_from_area_aggregation,true);
  assert.deepEqual(p.related_event_ids,[r.focus]);
  assert(p.source_ids.every(k=>keys.has(k)&&c.sources.some(s=>s.id===k)),r.point);
}
console.log('PASS 20c second cohort: evidence references, public/review gate, 3 reference points');
