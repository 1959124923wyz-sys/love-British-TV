'use strict';
const fs = require('node:fs');
const assert = require('node:assert/strict');
const read = f => JSON.parse(fs.readFileSync(f,'utf8'));
const path = 'data/stories/serial/';
const registry = read(path+'index.json');
const cohort = [{"id":"E20-T018-HONG-KONG-PUBLIC-ORDER-AND-ADMINISTRATIVE-DETENTION-1956-1968","n":"E20-T018","year":1967,"focus":"E20-T018-PASS67","ordinary":false,"point":"e20-t018-legislature-reference","eventIds":["E20-T018-REP56","E20-T018-CIV66","E20-T018-INQ66","E20-T018-REP67","E20-T018-NOT67","E20-T018-B67","E20-T018-PASS67","E20-T018-PET67","E20-T018-NUM68","E20-T018-REV68","E20-T018-TXT68","E20-T018-MOT66"],"reused":[],"firstHeading":"英国的官方陈述与当地案卷","sectionCount":12,"points":["e20-t018-legislature-reference"],"pointEvents":["E20-T018-PASS67"]},{"id":"E20-T025-BRUNEI-POLITICAL-CRISIS-AND-MALAYSIA-INDONESIA-DIPLOMACY-1959-1966","n":"E20-T025","year":1965,"focus":"E20-T025-B65","ordinary":false,"point":"e20-t025-brunei-reference","eventIds":["E20-T025-CON59","E20-T025-E62","E20-T025-R62","E20-T025-CO63","E20-T025-OUT63","E20-T025-MAN63","E20-T025-UN63","E20-T025-UK63","E20-T025-MY64","E20-T025-B65","E20-T025-AK66","E20-T025-ID66"],"reused":["E20-EXIT-MALAYSIA"],"firstHeading":"保护关系并未取消苏丹机关","sectionCount":12,"points":["e20-t025-brunei-reference"],"pointEvents":["E20-T025-B65"]},{"id":"E20-T026-INDONESIA-POLITICAL-PERSECUTION-BRITISH-RESPONSIBILITY-1965-1998","n":"E20-T026","year":1966,"focus":"E20-T026-BAN66","ordinary":false,"point":"e20-t026-jakarta-reference","eventIds":["E20-T026-IRD65","E20-T026-US65","E20-T026-BAN66","E20-T026-RAT66","E20-T026-ORAL93","E20-T026-BOOK98"],"reused":[],"firstHeading":"辨英国外交宣传机关，不能以国名代替责任","sectionCount":12,"points":["e20-t026-jakarta-reference"],"pointEvents":["E20-T026-BAN66","E20-T026-RAT66"]},{"id":"E20-T038-ADEN-COLONIAL-LABOUR-PRESS-EMERGENCY-1939-1967","n":"E20-T038","year":1939,"focus":"E20-T038-PRESS39","ordinary":false,"point":"e20-t038-press39-reference","eventIds":["E20-T038-PRESS39","E20-T038-UNION54","E20-T038-STRIKE56","E20-T038-EMERG58","E20-T038-DISP59","E20-T038-LABOUR60","E20-T038-ORD60","E20-T038-STAT60","E20-T038-DEB62","E20-T038-COMPL62","E20-T038-FED63","E20-T038-EMERG63","E20-T038-REVIEW66"],"reused":["E20-EXIT-ADEN"],"firstHeading":"港口、炼油和跨地区就业","sectionCount":12,"points":["e20-t038-press39-reference","e20-t038-strike56-reference","e20-t038-labour60-reference","e20-t038-fed63-reference"],"pointEvents":["E20-T038-PRESS39"]},{"id":"E20-T038-ADEN-COLONIAL-LABOUR-PRESS-EMERGENCY-1939-1967","n":"E20-T038","year":1956,"focus":"E20-T038-STRIKE56","ordinary":false,"point":"e20-t038-strike56-reference","eventIds":["E20-T038-PRESS39","E20-T038-UNION54","E20-T038-STRIKE56","E20-T038-EMERG58","E20-T038-DISP59","E20-T038-LABOUR60","E20-T038-ORD60","E20-T038-STAT60","E20-T038-DEB62","E20-T038-COMPL62","E20-T038-FED63","E20-T038-EMERG63","E20-T038-REVIEW66"],"reused":["E20-EXIT-ADEN"],"firstHeading":"港口、炼油和跨地区就业","sectionCount":12,"points":["e20-t038-press39-reference","e20-t038-strike56-reference","e20-t038-labour60-reference","e20-t038-fed63-reference"],"pointEvents":["E20-T038-STRIKE56"]},{"id":"E20-T038-ADEN-COLONIAL-LABOUR-PRESS-EMERGENCY-1939-1967","n":"E20-T038","year":1960,"focus":"E20-T038-LABOUR60","ordinary":false,"point":"e20-t038-labour60-reference","eventIds":["E20-T038-PRESS39","E20-T038-UNION54","E20-T038-STRIKE56","E20-T038-EMERG58","E20-T038-DISP59","E20-T038-LABOUR60","E20-T038-ORD60","E20-T038-STAT60","E20-T038-DEB62","E20-T038-COMPL62","E20-T038-FED63","E20-T038-EMERG63","E20-T038-REVIEW66"],"reused":["E20-EXIT-ADEN"],"firstHeading":"港口、炼油和跨地区就业","sectionCount":12,"points":["e20-t038-press39-reference","e20-t038-strike56-reference","e20-t038-labour60-reference","e20-t038-fed63-reference"],"pointEvents":["E20-T038-LABOUR60"]},{"id":"E20-T038-ADEN-COLONIAL-LABOUR-PRESS-EMERGENCY-1939-1967","n":"E20-T038","year":1963,"focus":"E20-T038-FED63","ordinary":false,"point":"e20-t038-fed63-reference","eventIds":["E20-T038-PRESS39","E20-T038-UNION54","E20-T038-STRIKE56","E20-T038-EMERG58","E20-T038-DISP59","E20-T038-LABOUR60","E20-T038-ORD60","E20-T038-STAT60","E20-T038-DEB62","E20-T038-COMPL62","E20-T038-FED63","E20-T038-EMERG63","E20-T038-REVIEW66"],"reused":["E20-EXIT-ADEN"],"firstHeading":"港口、炼油和跨地区就业","sectionCount":12,"points":["e20-t038-press39-reference","e20-t038-strike56-reference","e20-t038-labour60-reference","e20-t038-fed63-reference"],"pointEvents":["E20-T038-FED63"]},{"id":"E20-T043-SUDAN-CONDOMINIUM-TAXATION-AND-SOUTHERN-REPRESENTATION-1900-1956","n":"E20-T043","year":1947,"focus":"E20-T043-JUBA","ordinary":false,"point":"e20-t043-juba-reference","eventIds":["E20-T043-RULE","E20-T043-TAX","E20-T043-DARF","E20-T043-LEGAL","E20-T043-TREAT36","E20-T043-JUBA","E20-T043-ASSEMB48","E20-T043-STAT","E20-T043-IND","E20-T043-DEB50","E20-T043-FED54"],"reused":[],"firstHeading":"联统的法律外观和实际权力","sectionCount":13,"points":["e20-t043-juba-reference"],"pointEvents":["E20-T043-JUBA"]},{"id":"E20-T060-SOUTH-AFRICA-MINING-INDENTURE-NATAL-TAX-1900-1910","n":"E20-T060","year":1904,"focus":"E20-T060-JAC04","ordinary":false,"point":"e20-t060-jac04-locality","eventIds":["E20-T060-RECR01","E20-T060-PRO03","E20-T060-ORD04","E20-T060-DEB04","E20-T060-ARR04","E20-T060-COUNT04","E20-T060-JAC04","E20-T060-TAX06","E20-T060-MART06","E20-T060-DIST06","E20-T060-LASH06","E20-T060-PRESS06","E20-T060-BAM06","E20-T060-PETLAB06","E20-T060-END10"],"reused":["E20-AMR-UNION"],"firstHeading":"战后矿业复工与招募","sectionCount":12,"points":["e20-t060-jac04-locality","e20-t060-petlab06-mine"],"pointEvents":["E20-T060-JAC04"]},{"id":"E20-T060-SOUTH-AFRICA-MINING-INDENTURE-NATAL-TAX-1900-1910","n":"E20-T060","year":1906,"focus":"E20-T060-PETLAB06","ordinary":false,"point":"e20-t060-petlab06-mine","eventIds":["E20-T060-RECR01","E20-T060-PRO03","E20-T060-ORD04","E20-T060-DEB04","E20-T060-ARR04","E20-T060-COUNT04","E20-T060-JAC04","E20-T060-TAX06","E20-T060-MART06","E20-T060-DIST06","E20-T060-LASH06","E20-T060-PRESS06","E20-T060-BAM06","E20-T060-PETLAB06","E20-T060-END10"],"reused":["E20-AMR-UNION"],"firstHeading":"战后矿业复工与招募","sectionCount":12,"points":["e20-t060-jac04-locality","e20-t060-petlab06-mine"],"pointEvents":["E20-T060-PETLAB06"]},{"id":"E20-T101-KOREA-WAR-BRITISH-PARTICIPATION-CIVILIAN-RELIEF-1950-1953","n":"E20-T101","year":1951,"focus":"E20-T101-RET","ordinary":false,"point":"e20-t101-busan-civil","eventIds":["E20-T101-U82","E20-T101-U83","E20-T101-U84","E20-T101-AT","E20-T101-R1","E20-T101-UNR","E20-T101-RET","E20-T101-H51","E20-T101-H52","E20-T101-TALK","E20-T101-ARM","E20-T101-POST"],"reused":[],"firstHeading":"安理会三份文件不能当作单一授权","sectionCount":10,"points":["e20-t101-busan-civil"],"pointEvents":["E20-T101-RET"]},{"id":"E20-T104-BIAFRA-NIGERIA-BRITISH-DIPLOMACY-AND-RELIEF-1967-1970","n":"E20-T104","year":1970,"focus":"E20-T104-END","ordinary":false,"point":"e20-t104-lagos-reconciliation","eventIds":["E20-T104-DEC","E20-T104-OAU67","E20-T104-DEB68","E20-T104-REL","E20-T104-AUG","E20-T104-VOLS","E20-T104-COORD","E20-T104-APR","E20-T104-JUN","E20-T104-OAU69","E20-T104-END"],"reused":[],"firstHeading":"比夫拉声明与当地政治诉求","sectionCount":13,"points":["e20-t104-lagos-reconciliation"],"pointEvents":["E20-T104-END"]}];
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
  // The loader validates candidate map links before filtering the current decade.
  // Earlier gated candidate events do not exist in its ordinary preloaded chapters.
  const decade = Math.floor(r.year/10)*10;
  for(const related of p.related_event_ids) {
    const {event} = raw.get(related);
    assert(event.year>=decade || !publicGate.eventIds.has(related), r.point+' ordinary earlier-event dependency');
  }
  assert(p.source_ids.every(k=>keys.has(k)&&c.sources.some(s=>s.id===k)),r.point);
}
console.log('PASS 20c seventh cohort: evidence references, public/review gate, 12 reference points');
