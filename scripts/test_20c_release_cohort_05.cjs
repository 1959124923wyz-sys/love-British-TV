'use strict';
const fs = require('node:fs');
const assert = require('node:assert/strict');
const read = f => JSON.parse(fs.readFileSync(f,'utf8'));
const path = 'data/stories/serial/';
const registry = read(path+'index.json');
const cohort = [{"id":"E20-T034-MIDDLE-EAST-WARTIME-PROMISES-AND-MANDATES-1915-1948","n":"E20-T034","year":1920,"focus":"E20-T034-SAN20","ordinary":false,"point":"e20-t034-sanremo20-city","eventIds":["E20-T034-COR15","E20-T034-SP16","E20-T034-SAN20","E20-T034-TR22","E20-T034-DIS39","E20-T034-JORD46","E20-T034-RES47"],"reused":["E20-T032-BAL","E20-T032-MAND","E20-T032-EFFECT","E20-T030-ADMIT","E20-T033-ACT"],"firstHeading":"战时的几条谈判线为何不能合并","sectionCount":12,"points":["e20-t034-sanremo20-city"],"pointEvents":["E20-T034-SAN20"]},{"id":"E20-T037-GULF-PROTECTORATES-OIL-INDEPENDENCE-1900-1971","n":"E20-T037","year":1916,"focus":"E20-T037-Q16","ordinary":false,"point":"e20-t037-q16-reference","eventIds":["E20-T037-BASE00","E20-T037-Q16","E20-T037-Q18","E20-T037-B33","E20-T037-K34","E20-T037-Q35","E20-T037-K61","E20-T037-EXIT68","E20-T037-EXIT71","E20-T037-UNION71","E20-T037-ABUMUSA71","E20-T037-UAE71"],"reused":["E20-EXIT-KUWAIT","E20-EXIT-BAHRAIN","E20-EXIT-QATAR","E20-EXIT-UAE"],"firstHeading":"1900年：保护关系不是统一行政区","sectionCount":12,"points":["e20-t037-q16-reference","e20-t037-q35-reference"],"pointEvents":["E20-T037-Q16"]},{"id":"E20-T037-GULF-PROTECTORATES-OIL-INDEPENDENCE-1900-1971","n":"E20-T037","year":1935,"focus":"E20-T037-Q35","ordinary":false,"point":"e20-t037-q35-reference","eventIds":["E20-T037-BASE00","E20-T037-Q16","E20-T037-Q18","E20-T037-B33","E20-T037-K34","E20-T037-Q35","E20-T037-K61","E20-T037-EXIT68","E20-T037-EXIT71","E20-T037-UNION71","E20-T037-ABUMUSA71","E20-T037-UAE71"],"reused":["E20-EXIT-KUWAIT","E20-EXIT-BAHRAIN","E20-EXIT-QATAR","E20-EXIT-UAE"],"firstHeading":"1900年：保护关系不是统一行政区","sectionCount":12,"points":["e20-t037-q16-reference","e20-t037-q35-reference"],"pointEvents":["E20-T037-Q35"]},{"id":"E20-T046-UGANDA-BUGANDA-LAND-COTTON-POLITICAL-RIGHTS-1900-1962","n":"E20-T046","year":1949,"focus":"E20-T046-STR49","ordinary":false,"point":"e20-t046-str49-reference","eventIds":["E20-T046-AGR00","E20-T046-TAX00","E20-T046-LAND14","E20-T046-RENT28","E20-T046-MARK48","E20-T046-STR49","E20-T046-GIN51","E20-T046-PRICE52","E20-T046-KAB53","E20-T046-TREAT55","E20-T046-CONS59"],"reused":["E20-EXIT-UGANDA"],"firstHeading":"1900年协议针对布干达王国","sectionCount":12,"points":["e20-t046-str49-reference"],"pointEvents":["E20-T046-STR49"]},{"id":"E20-T075-FALKLANDS-MALVINAS-DISPUTE-AND-CIVIL-LIFE-1965-1994","n":"E20-T075","year":1982,"focus":"E20-T075-CIV","ordinary":false,"point":"e20-t075-stanley-civic","eventIds":["E20-T075-U65","E20-T075-U502","E20-T075-U505","E20-T075-CIV","E20-T075-U37","E20-T075-FR","E20-T075-N83","E20-T075-C85","E20-T075-M89","E20-T075-M90","E20-T075-AR94"],"reused":[],"firstHeading":"联合国识别的是一个争议","sectionCount":10,"points":["e20-t075-stanley-civic"],"pointEvents":["E20-T075-CIV","E20-T075-C85"]},{"id":"E20-T076-SOUTH-ATLANTIC-ISLANDS-GOVERNANCE-MOBILITY-1900-1999","n":"E20-T076","year":1922,"focus":"E20-T076-ASC22","ordinary":false,"point":"e20-t076-asc22-reference","eventIds":["E20-T076-POW00","E20-T076-ASC22","E20-T076-EVAC61","E20-T076-FUT62","E20-T076-RET63","E20-T076-ADMIN64","E20-T076-NAT83","E20-T076-PERMIT97","E20-T076-LAB98","E20-T076-WHITE99"],"reused":[],"firstHeading":"三座岛屿，三种不同的流动","sectionCount":12,"points":["e20-t076-asc22-reference","e20-t076-evac61-reference","e20-t076-ret63-reference","e20-t076-admin64-reference"],"pointEvents":["E20-T076-ASC22"]},{"id":"E20-T076-SOUTH-ATLANTIC-ISLANDS-GOVERNANCE-MOBILITY-1900-1999","n":"E20-T076","year":1961,"focus":"E20-T076-EVAC61","ordinary":false,"point":"e20-t076-evac61-reference","eventIds":["E20-T076-POW00","E20-T076-ASC22","E20-T076-EVAC61","E20-T076-FUT62","E20-T076-RET63","E20-T076-ADMIN64","E20-T076-NAT83","E20-T076-PERMIT97","E20-T076-LAB98","E20-T076-WHITE99"],"reused":[],"firstHeading":"三座岛屿，三种不同的流动","sectionCount":12,"points":["e20-t076-asc22-reference","e20-t076-evac61-reference","e20-t076-ret63-reference","e20-t076-admin64-reference"],"pointEvents":["E20-T076-EVAC61"]},{"id":"E20-T076-SOUTH-ATLANTIC-ISLANDS-GOVERNANCE-MOBILITY-1900-1999","n":"E20-T076","year":1963,"focus":"E20-T076-RET63","ordinary":false,"point":"e20-t076-ret63-reference","eventIds":["E20-T076-POW00","E20-T076-ASC22","E20-T076-EVAC61","E20-T076-FUT62","E20-T076-RET63","E20-T076-ADMIN64","E20-T076-NAT83","E20-T076-PERMIT97","E20-T076-LAB98","E20-T076-WHITE99"],"reused":[],"firstHeading":"三座岛屿，三种不同的流动","sectionCount":12,"points":["e20-t076-asc22-reference","e20-t076-evac61-reference","e20-t076-ret63-reference","e20-t076-admin64-reference"],"pointEvents":["E20-T076-RET63"]},{"id":"E20-T076-SOUTH-ATLANTIC-ISLANDS-GOVERNANCE-MOBILITY-1900-1999","n":"E20-T076","year":1964,"focus":"E20-T076-ADMIN64","ordinary":false,"point":"e20-t076-admin64-reference","eventIds":["E20-T076-POW00","E20-T076-ASC22","E20-T076-EVAC61","E20-T076-FUT62","E20-T076-RET63","E20-T076-ADMIN64","E20-T076-NAT83","E20-T076-PERMIT97","E20-T076-LAB98","E20-T076-WHITE99"],"reused":[],"firstHeading":"三座岛屿，三种不同的流动","sectionCount":12,"points":["e20-t076-asc22-reference","e20-t076-evac61-reference","e20-t076-ret63-reference","e20-t076-admin64-reference"],"pointEvents":["E20-T076-ADMIN64"]},{"id":"E20-T106-EAST-TIMOR-SELF-DETERMINATION-AND-BRITISH-POLICY-1975-1999","n":"E20-T106","year":1999,"focus":"E20-T106-VOT","ordinary":false,"point":"e20-t106-dili-1999","eventIds":["E20-T106-U384","E20-T106-U389","E20-T106-H91","E20-T106-H94","E20-T106-ICJ","E20-T106-N96","E20-T106-H97","E20-T106-AGR","E20-T106-MIS","E20-T106-VOT","E20-T106-E99","E20-T106-U126","E20-T106-TRA"],"reused":[],"firstHeading":"占领、自决主张及英国的投票","sectionCount":11,"points":["e20-t106-dili-1999"],"pointEvents":["E20-T106-VOT","E20-T106-TRA"]},{"id":"E20-T107-GULF-WAR-IRAQ-SANCTIONS-CIVILIAN-NEEDS-1990-1999","n":"E20-T107","year":1996,"focus":"E20-T107-MOU","ordinary":false,"point":"e20-t107-baghdad-civic","eventIds":["E20-T107-U660","E20-T107-U678","E20-T107-U661","E20-T107-U687","E20-T107-U688","E20-T107-U986","E20-T107-MOU","E20-T107-FOOD","E20-T107-DEB","E20-T107-DIST","E20-T107-H99","E20-T107-PAN","E20-T107-U1284"],"reused":[],"firstHeading":"科威特主权进入安理会决定","sectionCount":10,"points":["e20-t107-baghdad-civic"],"pointEvents":["E20-T107-MOU","E20-T107-DIST"]}];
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
console.log('PASS 20c fifth cohort: evidence references, public/review gate, 11 reference points');
