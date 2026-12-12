const fs=require('node:fs'),assert=require('node:assert/strict'),{execFileSync}=require('node:child_process');
const base='92cc950b6d5fdcddef1ca8e5f1852504e2c6e5aa';
const load=p=>JSON.parse(fs.readFileSync(p,'utf8')),old=p=>JSON.parse(execFileSync('git',['show',base+':'+p],{encoding:'utf8',maxBuffer:32*1024*1024}));
require('./phosphate_reader_round2_expectations.cjs').assertCurrent();
const paths=['data/stories/serial/e20-t083-banaba-phosphate-1900-1997.json','data/stories/serial/e20-t084-nauru-phosphate-1906-1994.json'];
const own=new Set([...paths,'scripts/test_phosphate_reader_edit.cjs','scripts/browser_phosphate_reader_edit.py','.github/workflows/phosphate-reader-edit.yml']);
const editor97=require('./editor97_exact_copy.cjs'),release='622c76b7a562f7ef13a332515e6e98ace94c413f',isolated='a3e4e55e9c66ddd2e491cb2d3ae05b9b68218908',takeover='9459586dab8b274e7c15155bc329fb4346f6a4ec';
execFileSync('git',['merge-base','--is-ancestor',release,takeover]);
execFileSync('git',['merge-base','--is-ancestor',isolated,release]);
const published=p=>editor97.snapshot(release,p);
for(const path of paths)assert.deepEqual(published(path),editor97.snapshot(isolated,path),'#813 merged article equals exact isolated candidate');
const changed=execFileSync('git',['diff','--name-only',base,isolated],{encoding:'utf8'}).trim().split('\n');assert.deepEqual(new Set(changed),own,'exact isolated #813 changed-path set');
const idxPath='data/stories/serial/index.json',idx=load(idxPath);assert.deepEqual(published(idxPath),old(idxPath));const zanzibar=require('./zanzibar_release_expectations.cjs'),priorIndex=editor97.snapshot(takeover,idxPath);
assert.deepEqual(priorIndex.topics.find(t=>t.id===zanzibar.f.story_id),zanzibar.f.prior_topic);
assert.deepEqual(idx.topics.find(t=>t.id===zanzibar.f.story_id),zanzibar.f.approved_topic,'T048 must remain published and approved');
assert.deepEqual(zanzibar.restoreManifest(idx),priorIndex,'only the exact already published T048 manifest transition');
assert.deepEqual(idx,editor97.snapshot('a3559bd8796fb86c20af37e496cee0f748d47698',idxPath),'current approved manifest equals formal main');
for(const mutate of [x=>x.topics.find(t=>t.id===zanzibar.f.story_id).public_preview=true,x=>x.topics.find(t=>t.id===zanzibar.f.story_id).publication_review='not_submitted',x=>x.topics[0].status='research_only']){const x=structuredClone(idx);mutate(x);assert.throws(()=>{assert.deepEqual(x.topics.find(t=>t.id===zanzibar.f.story_id),zanzibar.f.approved_topic);assert.deepEqual(zanzibar.restoreManifest(x),priorIndex);});}
console.log('PASS exact published T048 transition, all other manifest fields and order preserved, 3 negative controls');
const events=new Map();for(let y=1900;y<2000;y+=10){const p='data/stories/serial/chronology-'+y+'-'+(y+9)+'.json';for(const e of load(p).events)events.set(e.id,e);}
const union=new Set(),results=[];
function prose(a){return a.sections.flatMap(s=>s.paragraphs).join('')}
function links(a){return Array.from(prose(a).matchAll(/\[\[([A-Za-z0-9-]+)\|([^\]]+)\]\]/g),m=>[m[1],m[2]])}
function chars(a){return prose(a).replace(/\[\[[^|]+\|([^\]]+)\]\]/g,'$1').length}
for(const [i,path] of paths.entries()){
 const a=load(path),b=old(path),t=idx.topics.find(t=>t.id===a.id),ls=links(a),sourceIds=new Set(a.sources.map(s=>s.id));
 assert(t&&t.status==='published'&&t.publication_review==='approved');
 const nau=require('./nauru_release_expectations.cjs'),ban=require('./banaba_release_expectations.cjs'),reader=ban.restoreArticle(nau.restoreArticle(a));if(path===nau.f.article_file)nau.assertCurrentIncrement();if(path===ban.f.article_file)ban.assertCurrentIncrement();assert.deepEqual(reader,editor97.expectedData(path,editor97.snapshot(takeover,path)),'exact original reader copy after checked Nauru inverse');
 for(const k of Object.keys(b).filter(k=>!['sections','sources','topic_source_claims'].includes(k)))assert.deepEqual(published(path)[k],b[k],k);
 assert.deepEqual(ls,links(b),'original link tokens and order');assert.deepEqual(ls.map(x=>x[0]),t.event_ids);assert.equal(ls.length,[26,21][i]);ls.forEach(x=>{assert(events.has(x[0]));union.add(x[0])});
 assert.equal(a.sections.length,[14,15][i]);assert(chars(a)>=3000);assert(chars(reader)<=chars(b),'edited prose should reduce repetition without weakening floor');
 assert.deepEqual(a.sections.map(s=>s.id),b.sections.map(s=>s.id),'stable reload/resume section IDs');
 for(let j=0;j<a.sections.length;j++){const s=a.sections[j],prev=b.sections[j];assert.equal(s.period_start_year,prev.period_start_year);assert.equal(s.period_end_year,prev.period_end_year);assert(s.paragraphs.length>=2);assert(prev.source_keys.every(k=>s.source_keys.includes(k)));assert(s.source_keys.every(k=>sourceIds.has(k)));}
 assert.equal(new Set(a.sections.map(s=>s.heading.split('｜')[0])).size,5,'five thematic reading groups');
 assert.deepEqual(a.sources.slice(0,b.sources.length),b.sources);assert.equal(sourceIds.size,a.sources.length);assert.deepEqual(a.topic_source_claims.slice(0,b.topic_source_claims.length),b.topic_source_claims);
 assert(a.topic_source_claims.every(c=>a.sections.some(s=>s.id===c.section_id)&&c.source_keys.every(k=>sourceIds.has(k))));
 const g=a.geography_guide;assert.equal(g.schema,'atlas-story-geography-guide-v1');assert(g.summary.length<=220&&g.source_keys.every(k=>sourceIds.has(k)));
 assert.equal(new Set(g.places.map(p=>p.event_id)).size,g.places.length);let located=0,unlocated=0;
 for(const p of g.places){assert(t.event_ids.includes(p.event_id));assert(p.source_keys.every(k=>sourceIds.has(k)));const e=events.get(p.event_id);if(Number.isFinite(e.lat)&&Number.isFinite(e.lng))located++;else {assert.equal(e.lat,null);assert.equal(e.lng,null);unlocated++;}}
 assert.equal(located,3);assert.equal(unlocated,[1,2][i]);const expected=[['E20-T083-DISC00',1900,-0.855,169.539],['E20-T083-ARRIVE45',1945,-16.50095,-179.9667],['E20-T083-TAR77',1977,1.3278,172.97696],['E20-T084-IND68',1968,-0.55085,166.9252],['E20-T084-AGREE67',1967,-35.283,149.128],['E20-T084-ICJ92',1992,52.077,4.299]];
 for(const [id,year,lat,lng] of expected.filter(x=>t.event_ids.includes(x[0]))){const e=events.get(id);assert.deepEqual([e.year,e.lat,e.lng],[year,lat,lng]);assert(g.places.some(p=>p.event_id===id));}
 const body=prose(a);for(const phrase of (i===0?['1900年10月2日','1901年9月28日','153户','703名','300名','25,000澳镑','150英亩','291及380英亩','公投未举行','1,450万澳元','54.24%','24,405澳镑']:['350万英镑','1,483,230英镑','一点五便士','七点五便士','1967年7月1日','1968年1月31日','1.07亿澳元','5,700万澳元','5,000万','1,200万澳元','未承认法律责任','草案未正式通过实施']))assert(body.includes(phrase),phrase);
 results.push({topic:a.id,sections:a.sections.length,charsBefore:chars(b),charsAfter:chars(a),links:ls.length,sourcesBefore:b.sources.length,sourcesAfter:a.sources.length,claims:a.topic_source_claims.length,located,unlocated});
}
assert.equal(union.size,44);console.log('PASS 47 original anchors (44 distinct), 29 stable sections, both 3000-character floors, all 49 original source objects and claims, unchanged approval/index/GIS/chronology, exact guide coordinates.');console.log(JSON.stringify(results,null,2));
