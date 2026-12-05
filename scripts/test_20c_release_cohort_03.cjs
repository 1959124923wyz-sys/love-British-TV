'use strict';
const fs = require('node:fs');
const assert = require('node:assert/strict');
const read = f => JSON.parse(fs.readFileSync(f,'utf8'));
const path = 'data/stories/serial/';
const registry = read(path+'index.json');
const cohort = [{"id":"E20-T047-TANGANYIKA-LAND-SISAL-MERU-PETITION-1916-1961","n":"E20-T047","year":1952,"focus":"E20-T047-MERU52","ordinary":false,"point":"e20-t047-meru52-reference","eventIds":["E20-T047-GOV20","E20-T047-LAND23","E20-T047-LAB23","E20-T047-CONS44","E20-T047-TRUST46","E20-T047-STR47","E20-T047-WAGE48","E20-T047-BUY49","E20-T047-WAGE50","E20-T047-MERU52","E20-T047-VOTE52","E20-T047-JOINT58"],"reused":["E20-EXIT-TANGANYIKA"],"firstHeading":"英国行政、委任与土地制度的区别","sectionCount":12,"points":["e20-t047-meru52-reference"]},{"id":"E20-T061-SOUTH-AFRICA-LAND-SEGREGATION-1910-1961","n":"E20-T061","year":1955,"focus":"E20-T061-SOPH55","ordinary":false,"point":"e20-t061-soph55-reference","eventIds":["E20-T061-H27","E20-T061-WEST31","E20-T061-TRUST36","E20-T061-AREA50","E20-T061-RESET54","E20-T061-SOPH55","E20-T061-CHART55","E20-T061-WITH61","E20-T061-REP61"],"reused":["E20-AMR-UNION","E20-AMR-SANNC","E20-AMR-SA-LAND"],"firstHeading":"帝国建立自治领","sectionCount":12,"points":["e20-t061-soph55-reference","e20-t061-chart55-reference"]},{"id":"E20-T061-SOUTH-AFRICA-LAND-SEGREGATION-1910-1961","n":"E20-T061","year":1955,"focus":"E20-T061-CHART55","ordinary":false,"point":"e20-t061-chart55-reference","eventIds":["E20-T061-H27","E20-T061-WEST31","E20-T061-TRUST36","E20-T061-AREA50","E20-T061-RESET54","E20-T061-SOPH55","E20-T061-CHART55","E20-T061-WITH61","E20-T061-REP61"],"reused":["E20-AMR-UNION","E20-AMR-SANNC","E20-AMR-SA-LAND"],"firstHeading":"帝国建立自治领","sectionCount":12,"points":["e20-t061-soph55-reference","e20-t061-chart55-reference"]},{"id":"E20-T067-CARIBBEAN-INDIAN-INDENTURE-1900-1920","n":"E20-T067","year":1917,"focus":"E20-T067-SHIP17","ordinary":false,"point":"e20-t067-ship17-reference","eventIds":["E20-T067-SYSTEM00","E20-T067-LAW06","E20-T067-TASK08","E20-T067-WAGE10","E20-T067-RETURN12","E20-T067-ROSE13","E20-T067-FUND13","E20-T067-INQ13","E20-T067-MOTION16","E20-T067-ENDRECRUIT17","E20-T067-SHIP17","E20-T067-REMAIN20","E20-T067-END20","E20-T067-RETURN20","E20-T067-GUIANA20"],"reused":[],"firstHeading":"契约如何进入糖业","sectionCount":12,"points":["e20-t067-ship17-reference"]},{"id":"E20-T077-AUSTRALIA-INDIGENOUS-CHILD-REMOVALS-1900-1979","n":"E20-T077","year":1918,"focus":"E20-T077-MR18","ordinary":false,"point":"e20-t077-mr18-reference","eventIds":["E20-T077-WA05","E20-T077-NSW09","E20-T077-SA11","E20-T077-NT11","E20-T077-NSW15","E20-T077-MR18","E20-T077-TAS35","E20-T077-ASSIM37","E20-T077-MOURN38","E20-T077-NSW40","E20-T077-JENN57","E20-T077-REF67","E20-T077-REPEAL69"],"reused":["E20-SAW-1901-FED"],"firstHeading":"谁制定和执行分离政策","sectionCount":12,"points":["e20-t077-mr18-reference"]},{"id":"E20-T095-INDENTURE-PENAL-LABOUR-AND-MIGRATION-1900-1969","n":"E20-T095","year":1920,"focus":"E20-T095-FIJI","ordinary":false,"point":"e20-t095-suva-reference","eventIds":["E20-T095-HEALTH","E20-T095-SURVEY","E20-T095-LAND","E20-T095-VOICE","E20-T095-PENAL","E20-T095-STOP","E20-T095-FIJI","E20-T095-DENOM","E20-T095-BILL","E20-T095-C29","E20-T095-C105"],"reused":[],"firstHeading":"帝国以契约组织跨洋劳动","sectionCount":11,"points":["e20-t095-suva-reference"]}];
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
  assert.deepEqual(t.review_feature_ids,r.points);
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
console.log('PASS 20c third cohort: evidence references, public/review gate, 6 reference points');
