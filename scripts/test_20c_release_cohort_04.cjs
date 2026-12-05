'use strict';
const fs = require('node:fs');
const assert = require('node:assert/strict');
const read = f => JSON.parse(fs.readFileSync(f,'utf8'));
const path = 'data/stories/serial/';
const registry = read(path+'index.json');
const cohort = [{"id":"E20-T022-SARAWAK-NORTH-BORNEO-CHARTERED-RULE-AND-CESSION-1900-1963","n":"E20-T022","year":1946,"focus":"E20-T022-SIB46","ordinary":false,"point":"e20-t022-sibu-reference","eventIds":["E20-T022-OIL10","E20-T022-LAND30","E20-T022-CONST41","E20-T022-S46","E20-T022-N46","E20-T022-SIB46","E20-T022-CIR46","E20-T022-RES47","E20-T022-LIL47","E20-T022-LAN58","E20-T022-COB62","E20-T022-T63"],"reused":["E20-MAL-LAB","E20-EXIT-MALAYSIA"],"firstHeading":"岛屿相邻，统治机构不同","sectionCount":12,"points":["e20-t022-sibu-reference"],"pointEvents":["E20-T022-SIB46"]},{"id":"E20-T035-IRAN-OIL-CONCESSIONS-AND-REVENUES-1901-1954","n":"E20-T035","year":1912,"focus":"E20-T035-ABA12","ordinary":false,"point":"e20-t035-abadan12-city","eventIds":["E20-T035-DAR01","E20-T035-OIL08","E20-T035-COMP09","E20-T035-ABA12","E20-T035-CAP14","E20-T035-END32","E20-T035-NEW33","E20-T035-LAB46","E20-T035-NAT51","E20-T035-ICJ52","E20-T035-CONS54"],"reused":[],"firstHeading":"特许规定的是经营权，而非领土让与","sectionCount":12,"points":["e20-t035-abadan12-city"],"pointEvents":["E20-T035-ABA12"]},{"id":"E20-T048-ZANZIBAR-CLOVE-DOCKS-PROTECTORATE-1900-1964","n":"E20-T048","year":1948,"focus":"E20-T048-STR48","ordinary":false,"point":"e20-t048-str48-reference","eventIds":["E20-T048-COUNC26","E20-T048-CLOVE34","E20-T048-DEC37","E20-T048-PROT37","E20-T048-STR48","E20-T048-POL48","E20-T048-EL57","E20-T048-EL61","E20-T048-SELF63","E20-T048-END63","E20-T048-UNION64"],"reused":[],"firstHeading":"保护关系：苏丹仍在，英国驻地官主持立法","sectionCount":12,"points":["e20-t048-str48-reference"],"pointEvents":["E20-T048-STR48"]},{"id":"E20-T062-SOUTHERN-RHODESIA-LAND-1900-1980","n":"E20-T062","year":1956,"focus":"E20-T062-SANY56","ordinary":false,"point":"e20-t062-sany56-reference","eventIds":["E20-T062-COMP23","E20-T062-SELF23","E20-T062-LAA30","E20-T062-LAA31","E20-T062-MIN33","E20-T062-GOD44","E20-T062-HUS51","E20-T062-SANY56","E20-T062-UDI65","E20-T062-TEN69","E20-T062-ACT79"],"reused":["E20-EXIT-FEDERATION","E20-EXIT-ZIMBABWE"],"firstHeading":"公司治下的庄园与佃农","sectionCount":12,"points":["e20-t062-sany56-reference"],"pointEvents":["E20-T062-SANY56"]},{"id":"E20-T063-SOUTHERN-AFRICA-HIGH-COMMISSION-LAND-LABOUR-1900-1968","n":"E20-T063","year":1964,"focus":"E20-T063-NGW64","ordinary":false,"point":"e20-t063-ngw64-reference","eventIds":["E20-T063-CON06","E20-T063-PART07","E20-T063-TAT11","E20-T063-PET21","E20-T063-COURT36","E20-T063-DIA55","E20-T063-COUNT56","E20-T063-LAND59","E20-T063-EXIT61","E20-T063-EMP63","E20-T063-LAB63","E20-T063-NGW64","E20-T063-MIN67","E20-T063-LAND68"],"reused":["E20-EXIT-BOTSWANA","E20-EXIT-LESOTHO","E20-EXIT-SWAZILAND"],"firstHeading":"斯威士兰：从公司特许到土地分割","sectionCount":12,"points":["e20-t063-ngw64-reference"],"pointEvents":["E20-T063-NGW64"]},{"id":"E20-T072-BAHAMAS-BERMUDA-LABOUR-AND-CIVIC-RIGHTS-1942-1999","n":"E20-T072","year":1942,"focus":"E20-T072-PETITION","ordinary":false,"point":"e20-t072-nassau","eventIds":["E20-T072-WAGE","E20-T072-PETITION","E20-T072-RENT","E20-T072-FRAN","E20-T072-GORDON","E20-T072-GENERAL","E20-T072-CINEMA","E20-T072-BF","E20-T072-WOMEN","E20-T072-UNION","E20-T072-MAJ","E20-T072-B68","E20-T072-REF","E20-T072-UN99"],"reused":["E20-EXIT-BAHAMAS"],"firstHeading":"同属英帝国，制度并不同步","sectionCount":11,"points":["e20-t072-nassau","e20-t072-hamilton"],"pointEvents":["E20-T072-PETITION","E20-T072-RENT"]},{"id":"E20-T072-BAHAMAS-BERMUDA-LABOUR-AND-CIVIC-RIGHTS-1942-1999","n":"E20-T072","year":1944,"focus":"E20-T072-FRAN","ordinary":false,"point":"e20-t072-hamilton","eventIds":["E20-T072-WAGE","E20-T072-PETITION","E20-T072-RENT","E20-T072-FRAN","E20-T072-GORDON","E20-T072-GENERAL","E20-T072-CINEMA","E20-T072-BF","E20-T072-WOMEN","E20-T072-UNION","E20-T072-MAJ","E20-T072-B68","E20-T072-REF","E20-T072-UN99"],"reused":["E20-EXIT-BAHAMAS"],"firstHeading":"同属英帝国，制度并不同步","sectionCount":11,"points":["e20-t072-nassau","e20-t072-hamilton"],"pointEvents":["E20-T072-FRAN","E20-T072-GORDON"]},{"id":"E20-T073-CANADA-TREATY-LAND-RESIDENTIAL-SCHOOLS-1900-1996","n":"E20-T073","year":1930,"focus":"E20-T073-SHUB30","ordinary":false,"point":"e20-t073-shub30-reference","eventIds":["E20-T073-T8A00","E20-T073-T9","E20-T073-T10","E20-T073-SCHOOL20","E20-T073-T11","E20-T073-T9A","E20-T073-SHUB30","E20-T073-ABOL58","E20-T073-SHUB67","E20-T073-ADMIN69","E20-T073-BLUE70","E20-T073-CONST82","E20-T073-RCAP96"],"reused":[],"firstHeading":"第八号条约：补签怎样改变覆盖对象","sectionCount":12,"points":["e20-t073-shub30-reference","e20-t073-blue70-reference"],"pointEvents":["E20-T073-SHUB30"]},{"id":"E20-T073-CANADA-TREATY-LAND-RESIDENTIAL-SCHOOLS-1900-1996","n":"E20-T073","year":1970,"focus":"E20-T073-BLUE70","ordinary":false,"point":"e20-t073-blue70-reference","eventIds":["E20-T073-T8A00","E20-T073-T9","E20-T073-T10","E20-T073-SCHOOL20","E20-T073-T11","E20-T073-T9A","E20-T073-SHUB30","E20-T073-ABOL58","E20-T073-SHUB67","E20-T073-ADMIN69","E20-T073-BLUE70","E20-T073-CONST82","E20-T073-RCAP96"],"reused":[],"firstHeading":"第八号条约：补签怎样改变覆盖对象","sectionCount":12,"points":["e20-t073-shub30-reference","e20-t073-blue70-reference"],"pointEvents":["E20-T073-BLUE70"]},{"id":"E20-T098-COLLECTIONS-PROVENANCE-AND-RESTITUTION-1900-1999","n":"E20-T098","year":1950,"focus":"E20-T098-LAGOS","ordinary":false,"point":"e20-t098-lagos-collections","eventIds":["E20-T098-LAGOS","E20-T098-BM63","E20-T098-U70","E20-T098-U78","E20-T098-VA83","E20-T098-MAO88","E20-T098-MET91","E20-T098-U95","E20-T098-UN97","E20-T098-MAO99"],"reused":[],"firstHeading":"按单件藏品追索，而不是计算掠夺总数","sectionCount":11,"points":["e20-t098-lagos-collections"],"pointEvents":["E20-T098-LAGOS"]}];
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
console.log('PASS 20c fourth cohort: evidence references, public/review gate, 10 reference points');
