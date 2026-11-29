'use strict';
const fs=require('node:fs'),assert=require('node:assert/strict'),read=p=>JSON.parse(fs.readFileSync(p,'utf8'));
const idx=read('data/stories/serial/index.json'),t=idx.topics.find(t=>t.id==='E20-T058-FEDERATION-OPPOSITION-DISSOLUTION-1953-1963'),a=read(t.article_file),es=new Map(),points=new Map(),src=new Set(a.sources.map(s=>s.id));
assert.equal(t.status,'published');assert.equal(t.publication_review,'approved');assert.equal(t.review_entry_required,true);assert.equal(a.sections.length,12);assert.equal(src.size,16);
assert(a.sections.flatMap(s=>s.paragraphs).join('').replace(/\[\[[^|]+\|([^\]]+)\]\]/g,'$1').length>=3000);
for(const y of [1950,1960]){const c=read('data/stories/serial/chronology-'+y+'-'+(y+9)+'.json');for(const e of c.events.filter(e=>e.id.startsWith('E20-T058-'))){assert(!es.has(e.id));es.set(e.id,e);assert(e.source_ids.every(k=>src.has(k)&&c.sources.some(s=>s.id===k)));assert.equal(e.fill_authorized,false);assert.equal(e.area_sqkm,null);assert(e.year>=y&&e.year<=y+9);}}
const g=read('data/twentieth-century-spatial-1960-1969.geojson');for(const p of g.features.filter(p=>p.id.startsWith('e20-t058-'))){assert(!points.has(p.id));points.set(p.id,p);const e=es.get(p.properties.related_event_ids[0]);assert.deepEqual(p.geometry.coordinates,[e.lng,e.lat]);assert.equal(p.geometry.type,'Point');assert.equal(p.properties.fill_authorized,false);assert.equal(p.properties.area_sqkm,null);}
const links=[...new Set([...a.sections.flatMap(s=>s.paragraphs).join('').matchAll(/\[\[([A-Z0-9-]+)\|/g)].map(m=>m[1]))];assert.deepEqual(t.event_ids,links);assert.deepEqual(t.review_event_ids,links.filter(id=>id!=='E20-EXIT-FEDERATION'));assert.equal(es.size,18);assert(links.every(id=>es.has(id)||id==='E20-EXIT-FEDERATION'));assert.equal(points.size,1);assert.deepEqual(new Set(t.review_feature_ids),new Set(points.keys()));
assert(a.sections.every(s=>s.paragraphs.length>=2&&s.source_keys.every(k=>src.has(k))&&s.period_start_year>=a.start_year&&s.period_end_year<=a.end_year));assert(a.topic_source_claims.every(c=>c.source_keys.every(k=>src.has(k))));
const app=fs.readFileSync('app.js','utf8'),gate=app.slice(app.indexOf('function modern20cReviewGate('),app.indexOf('async function fetchModernAtlas(')),fn=new Function('reviewParams',gate+'\nreturn modern20cReviewGate;');for(const y of [1950,1960]){const pub=fn({get:()=>null})(y,idx),rev=fn({get:()=>'1'})(y,idx);assert(t.review_event_ids.every(id=>!pub.eventIds.has(id)&&!rev.eventIds.has(id)));assert([...points.keys()].every(id=>!pub.featureIds.has(id)&&!rev.featureIds.has(id)));assert(!pub.eventIds.has('E20-EXIT-FEDERATION'));}
assert(a.sections.some(s=>s.paragraphs.join('').includes('83名')&&s.paragraphs.join('').includes('105名')));assert(a.sections.some(s=>s.paragraphs.join('').includes('1.18亿')&&s.paragraphs.join('').includes('37%')));assert.equal(es.get('E20-T058-N83Y105').source_ids[0],'E20-T058-SRC-N83');
const withoutApproval=JSON.parse(JSON.stringify(idx));
const candidate=withoutApproval.topics.find(entry=>entry.id===t.id);
candidate.status='editorial_review';
candidate.publication_review='not_submitted';
for(const year of [1950,1960]){
 const ordinary=fn({get:()=>null})(year,withoutApproval);
 const review=fn({get:()=>'1'})(year,withoutApproval);
 assert(t.review_event_ids.every(id=>ordinary.eventIds.has(id)&&!review.eventIds.has(id)));
 assert(t.review_feature_ids.every(id=>ordinary.featureIds.has(id)&&!review.featureIds.has(id)));
 assert(!ordinary.eventIds.has('E20-EXIT-FEDERATION'));
}
console.log('PASS T058 two decades, sourced chronology, reference point and ordinary-entry release and simulated isolation');
