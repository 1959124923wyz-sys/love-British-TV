'use strict';
const fs = require('node:fs');
const assert = require('node:assert/strict');
const read = f => JSON.parse(fs.readFileSync(f,'utf8'));
const path = 'data/stories/serial/';
const registry = read(path+'index.json');
const cohort = [{"id":"E20-T039-OMAN-POLITICAL-STATUS-BRITISH-INTERVENTION-1955-1976","n":"E20-T039","year":1975,"focus":"E20-T039-DHOF75","ordinary":false,"point":"e20-t039-salalah-reference","eventIds":["E20-T039-INT55","E20-T039-LEGAL57","E20-T039-REQUEST57","E20-T039-AGR58","E20-T039-REP59","E20-T039-FIN60","E20-T039-UN63","E20-T039-UN65","E20-T039-OM70","E20-T039-APP71","E20-T039-MEM71","E20-T039-SECOND72","E20-T039-PEACE74","E20-T039-DHOF75"],"reused":[],"firstHeading":"阿曼内陆与南部佐法尔不是同一地区","sectionCount":12,"points":["e20-t039-salalah-reference"],"pointEvents":["E20-T039-DHOF75"]},{"id":"E20-T042-SOMALILAND-PROTECTORATE-DERVISH-1900-1920","n":"E20-T042","year":1910,"focus":"E20-T042-WITHDRAW","ordinary":false,"point":"e20-t042-berbera-policy","eventIds":["E20-T042-RES","E20-T042-COMM","E20-T042-PACT","E20-T042-OFFIC","E20-T042-ORDER","E20-T042-WITHDRAW","E20-T042-CONSULT","E20-T042-REVIEW","E20-T042-REPORT"],"reused":[],"firstHeading":"港口、条约和保护国的形成","sectionCount":11,"points":["e20-t042-berbera-policy"],"pointEvents":["E20-T042-WITHDRAW"]},{"id":"E20-T049-NORTHERN-NIGERIA-SOKOTO-LAND-AND-COLONIAL-AMALGAMATION-1900-1914","n":"E20-T049","year":1903,"focus":"E20-T049-KANO","ordinary":false,"point":"e20-t049-kano-reference","eventIds":["E20-T049-COMP","E20-T049-KANO","E20-T049-SOKOTO","E20-T049-TAX","E20-T049-PAY04","E20-T049-LAW06","E20-T049-RATE09","E20-T049-LAND","E20-T049-FINE11","E20-T049-PLAN13"],"reused":["E20-AMR-NIGERIA"],"firstHeading":"公司特许和英国政府接管","sectionCount":12,"points":["e20-t049-kano-reference","e20-t049-sokoto-reference"],"pointEvents":["E20-T049-KANO"]},{"id":"E20-T049-NORTHERN-NIGERIA-SOKOTO-LAND-AND-COLONIAL-AMALGAMATION-1900-1914","n":"E20-T049","year":1903,"focus":"E20-T049-SOKOTO","ordinary":false,"point":"e20-t049-sokoto-reference","eventIds":["E20-T049-COMP","E20-T049-KANO","E20-T049-SOKOTO","E20-T049-TAX","E20-T049-PAY04","E20-T049-LAW06","E20-T049-RATE09","E20-T049-LAND","E20-T049-FINE11","E20-T049-PLAN13"],"reused":["E20-AMR-NIGERIA"],"firstHeading":"公司特许和英国政府接管","sectionCount":12,"points":["e20-t049-kano-reference","e20-t049-sokoto-reference"],"pointEvents":["E20-T049-SOKOTO"]},{"id":"E20-T100-GREEK-CIVIL-WAR-BRITISH-POLICY-AND-RIGHTS-1946-1949","n":"E20-T100","year":1946,"focus":"E20-T100-ELE","ordinary":false,"point":"e20-t100-athens-institutions","eventIds":["E20-T100-ELE","E20-T100-REG","E20-T100-NOTICE","E20-T100-TRU","E20-T100-AID","E20-T100-DET","E20-T100-TRI","E20-T100-UN","E20-T100-K48","E20-T100-K49","E20-T100-QA49"],"reused":[],"firstHeading":"希腊战后的政治裂痕","sectionCount":10,"points":["e20-t100-athens-institutions"],"pointEvents":["E20-T100-ELE","E20-T100-REG"]},{"id":"E20-T102-CONGO-CRISIS-BRITISH-DIPLOMACY-1960-1965","n":"E20-T102","year":1960,"focus":"E20-T102-SPEECH","ordinary":false,"point":"e20-t102-kinshasa-reference","eventIds":["E20-T102-SPEECH","E20-T102-U143","E20-T102-U145","E20-T102-U146","E20-T102-GA","E20-T102-UK60","E20-T102-U161","E20-T102-UK61","E20-T102-U169","E20-T102-CONST","E20-T102-SANC","E20-T102-AID","E20-T102-65"],"reused":[],"firstHeading":"独立日发言：国家由谁来定义","sectionCount":11,"points":["e20-t102-kinshasa-reference"],"pointEvents":["E20-T102-SPEECH"]}];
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
  assert.deepEqual(p.related_event_ids,r.pointEvents);
  assert(p.source_ids.every(k=>keys.has(k)&&c.sources.some(s=>s.id===k)),r.point);
}
console.log('PASS 20c eighth cohort: evidence references, public/review gate, 6 reference points');
