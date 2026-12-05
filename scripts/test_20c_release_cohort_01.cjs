'use strict';
const fs = require('node:fs');
const assert = require('node:assert/strict');
const read = f => JSON.parse(fs.readFileSync(f,'utf8'));
const path = 'data/stories/serial/';
const registry = read(path+'index.json');
const cohort = [{"id":"E20-T081-FIJI-GIRMIT-SUGAR-LABOUR-1900-1920","n":"E20-T081","year":1903,"focus":"E20-T081-MILL03","ordinary":false,"point":"e20-t081-mill03-reference","eventIds":["E20-T081-COND00","E20-T081-MILL03","E20-T081-RECRUIT03","E20-T081-INQ13","E20-T081-TOT13","E20-T081-VIS15","E20-T081-SHIP16","E20-T081-TRANS17","E20-T081-BAN17","E20-T081-CANCEL20"],"reused":[],"firstHeading":"劳力需求由企业提出，强制规则由政府制定"},{"id":"E20-T087-GILBERT-ELLICE-RELOCATION-PHOSPHATE-INDEPENDENCE-1916-1979","n":"E20-T087","year":1963,"focus":"E20-T087-WAG64","ordinary":false,"point":"e20-t087-wag64-reference","eventIds":["E20-T087-COL16","E20-T087-MOVE38","E20-T087-LAND57","E20-T087-WAG64","E20-T087-VOTE74","E20-T087-FISC75","E20-T087-SEP75","E20-T087-DISP78","E20-T087-INDEP78","E20-T087-BILL79","E20-T087-INDEP79"],"reused":[],"firstHeading":"合并行政不等于合并了人民的选择"},{"id":"E20-T096-COLONIAL-WAR-FINANCE-AND-STERLING-RESERVES-1939-1968","n":"E20-T096","year":1967,"focus":"E20-T096-DEVAL67","ordinary":false,"point":"e20-t096-london-devaluation-reference","eventIds":["E20-T096-RBI39","E20-T096-FOOD42","E20-T096-HOLD47","E20-T096-UN47","E20-T096-REV48","E20-T096-COL49","E20-T096-DOL50","E20-T096-WP52","E20-T096-AREA56","E20-T096-MAL67","E20-T096-DEVAL67","E20-T096-AGR68"],"reused":["E20-MAL-POOL","E20-KEN-RES59"],"firstHeading":"英属印度以卢比支付战时开支"},{"id":"E20-T017-HONG-KONG-LAND-RESIDENCE-AND-LABOUR-1900-1997","n":"E20-T017","year":1904,"focus":"E20-T017-PEAK04","ordinary":false,"point":"e20-t017-peak-reference","eventIds":["E20-T017-NT00","E20-T017-PEAK04","E20-T017-R18","E20-T017-CH22","E20-T017-MUI23","E20-T017-MUI29","E20-T017-FACT32","E20-T017-END46","E20-T017-UN48","E20-T017-RES54","E20-T017-LAB68","E20-T017-REG82","E20-T017-JD85"],"reused":["E20-EXIT-HKRETURN"],"firstHeading":"新界丈量与集体批契"},{"id":"E20-T079-AOTEAROA-MAORI-LAND-RIGHTS-1900-1979","n":"E20-T079","year":1977,"focus":"E20-T079-BAST77","ordinary":false,"point":"e20-t079-bast77-headland-reference","eventIds":["E20-T079-COUNCIL00","E20-T079-BOARD05","E20-T079-INQ07","E20-T079-PET09","E20-T079-ORA13","E20-T079-ORA14","E20-T079-ROHE22","E20-T079-ORA30","E20-T079-ORA39","E20-T079-ORA52","E20-T079-ACT53","E20-T079-ACT67","E20-T079-MARCH75","E20-T079-TRIB75","E20-T079-BAST77","E20-T079-BAST78"],"reused":[],"firstHeading":"土地行政议会与毛利代表权"},{"id":"E20-T082-FIJI-SUGAR-LAND-TRUST-REPRESENTATION-1920-1970","n":"E20-T082","year":1970,"focus":"E20-EXIT-FIJI","ordinary":true,"point":"e20-t082-suva70-parliament-city","eventIds":["E20-T082-CUT22","E20-T082-TAX23","E20-T082-CHIEF36","E20-T082-LAND40","E20-T082-INQ44","E20-T082-CONTRACT50","E20-T082-DRAFT59","E20-T082-NEG60","E20-T082-REG60","E20-T082-SPLIT60","E20-T082-AID60","E20-T082-SYS64","E20-T082-CONST65","E20-T082-MIN67","E20-T082-DEN69"],"reused":["E20-EXIT-FIJI"],"firstHeading":"工人解约后，糖厂与蔗农如何联系"},{"id":"E20-T097-BRITAIN-COLONIAL-MIGRATION-NATIONALITY-ENTRY-1948-1999","n":"E20-T097","year":1948,"focus":"E20-T097-ARR48","ordinary":false,"point":"e20-t097-arr48-reference","eventIds":["E20-T097-ARR48","E20-T097-NAT48","E20-T097-ACT62","E20-T097-VOUCH64","E20-T097-ACT68","E20-T097-ACT71","E20-T097-EFFECT73","E20-T097-NAT81","E20-T097-FAMILY88"],"reused":[],"firstHeading":"一趟航程与更广泛的战后迁移"}];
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
  assert.equal(a.sections.length,12);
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
console.log('PASS 20c first cohort: evidence references, public/review gate, 7 reference points');
