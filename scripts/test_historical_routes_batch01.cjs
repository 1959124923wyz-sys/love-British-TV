#!/usr/bin/env node
'use strict';
const assert=require('node:assert/strict'),fs=require('node:fs'),cp=require('node:child_process');
const clean=require('../js/atlas-reader-copy.js').clean;
const base='92cc950b6d5fdcddef1ca8e5f1852504e2c6e5aa';
const read=p=>JSON.parse(fs.readFileSync(p,'utf8')),old=p=>JSON.parse(cp.execFileSync('git',['show',base+':'+p],{encoding:'utf8',maxBuffer:32*1024*1024}));
const items=[
 ['data/atlas-1600-1609.json','R15-1608-HECTOR-QALANSIYAH-SURAT',1608,3,'E6-T12',['1600S-E016'],[[12.68958,53.48709],[21.19594,72.83023]],['1608','1607','IOR/L/MAR/A/VIII']],
 ['data/stories/serial/chronology-1860-1869.json','R24-1860-TRURO-MADRAS-DURBAN',1860,2,'E19-T03-INDIAN-INDENTURE-PLANTATION-LABOUR-1834-1899',['E19-T03-1860-TRURO'],[[13.08784,80.27847],[-29.8511,31.0255]],['1860年11月16日','契约劳工','马德拉斯']],
 ['data/stories/serial/chronology-1970-1979.json','R29-1973-NORDVAER-PEROS-BANHOS-PORT-LOUIS',1973,1,'E20-T066-CHAGOS-FORCED-DISPLACEMENT-1964-1998',['E20-T066-LAST73','E20-T066-RESIST73'],[[-5.33333,71.85],[-20.1619444,57.4988889]],['4月27日','拒绝下船','5月26日','6月13日','当事方']]
];
const index='data/stories/serial/index.json',idx=read(index);
assert.deepEqual(idx,old(index),'shared registry/approval unchanged');
for(const [path,id,year,sourceAdd,story,events,coords,facts] of items){
 const o=old(path),n=read(path),r=n.routes.at(-1);
 assert.deepEqual({...n,routes:o.routes,sources:o.sources},o,'non-route/source fields changed: '+path);
 assert.deepEqual(n.routes.slice(0,-1),o.routes);
 assert.deepEqual(n.sources.slice(0,o.sources.length),o.sources);
 assert.equal(n.sources.length,o.sources.length+sourceAdd);
 assert.equal(n.routes.length,o.routes.length+1);
 assert.equal(new Set(n.routes.map(x=>x.id)).size,n.routes.length);
 assert.equal(new Set(n.sources.map(x=>x.id)).size,n.sources.length);
 assert.equal(r.id,id);assert.equal(r.year,year);assert.equal(r.start_year,year);assert.equal(r.end_year,year);
 assert.deepEqual(r.valid_years,[year]);assert.equal(r.travel_mode,'sea');assert.equal(r.route_kind,'documented-endpoints-connection');
 assert.deepEqual(r.coords,coords);assert.equal(r.coords.length,2);assert.equal(r.segments,undefined);
 assert.equal(r.dash_only,true);assert.equal(r.position_is_historical_survey,false);assert.equal(r.historical_control_boundary_verified,false);
 assert.equal(r.territorial_claim,false);assert.equal(r.fill_authorized,false);assert.equal(r.area_sqkm,null);assert.equal(r.exclude_from_area_aggregation,true);
 assert.equal(r.story_id,story);assert.deepEqual(r.related_event_ids,events);
 const owner=idx.topics.find(x=>x.id===story);assert.equal(owner.status,'published');assert.equal(owner.publication_review,'approved');
 for(const eid of events){assert(owner.event_ids.includes(eid),eid);assert(n.events.some(e=>e.id===eid),eid);}
 assert(r.source_ids.every(id=>n.sources.some(s=>s.id===id&&s.url.startsWith('https://'))));
 assert(n.sources.slice(o.sources.length).every(s=>r.source_ids.includes(s.id)));
 const publicText=clean(r.note);
 for(const fact of [...facts,'方向示意','不是船舶实际航迹','经停'])assert(publicText.includes(fact),id+' public text lost '+fact+' : '+publicText);
 console.log('PASS',id,'exact old data and approved event crosswalk; '+sourceAdd+' new sources; visible direction/track distinction');
}
const doc=fs.readFileSync('docs/research/HISTORICAL_ROUTES_BATCH01_20261206.md','utf8');
for(const term of ['No.247','AC MU 2 12d','R01','R02','R03','未证明实际到港','不合画成同船三角','不加载地图'])assert(doc.includes(term),term);
const allowed=[...items.map(x=>x[0]),'docs/research/HISTORICAL_ROUTES_BATCH01_20261206.md','scripts/test_editor6_17c_spatial_batch01.js','scripts/test_historical_routes_batch01.cjs','scripts/browser_historical_routes_batch01.py','.github/workflows/historical-routes-batch01.yml'].sort();
const changed=cp.execFileSync('git',['diff','--name-only',base,'HEAD'],{encoding:'utf8'}).trim().split('\n').sort();
assert.deepEqual(changed,allowed,'only three chronological datasets, evidence register and isolated tests');
console.log('PASS R01/R02/R03 research-only; no event, index, map UI, Garifuna or old route mutation');
