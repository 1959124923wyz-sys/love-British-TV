'use strict';
const fs=require('node:fs'),assert=require('node:assert/strict'),{execFileSync}=require('node:child_process');
const base='d2081924fb90fab58f34ce604c71a2e1cbe552be',d='data/stories/serial/',file=d+'e20-t054-gambia-groundnut-tax-labour-1900-1965.json';
const load=p=>JSON.parse(fs.readFileSync(p,'utf8')),old=p=>JSON.parse(execFileSync('git',['show',base+':'+p],{encoding:'utf8',maxBuffer:32*1024*1024}));
const h=require('./gambia_release_expectations.cjs'),live=load(file);
assert(h.assertCurrentIncrement(),'exact approved groundnut increment must be present');
assert.equal(h.f.article_file,file);assert.equal(h.f.article_sources.length,7);
const a=h.restoreArticle(live),b=old(file),g=a.geography_guide,section=a.sections[11],orig=b.sections[11],keys=new Set(a.sources.map(s=>s.id));
assert.equal(live.sources.length,a.sources.length+7);
assert.deepEqual(live.sources.slice(a.sources.length),h.f.article_sources);
// Negative controls: reject every changed append, and show that removing the
// registered groundnut additions never conceals modifications to old politics.
for(const mutate of [
 x=>x.sources.find(q=>q.id===h.f.article_sources[0].id).url+='UNREVIEWED',
 x=>x.sections.find(q=>q.id===h.f.deltas[0].section_id).paragraphs.pop(),
 x=>x.sections.find(q=>q.id===h.f.deltas[1].section_id).source_keys.pop(),
 x=>x.topic_source_claims.find(q=>q.claim_id===h.f.claims[0].claim_id).claim+='UNREVIEWED'
]){const bad=structuredClone(live);mutate(bad);assert.throws(()=>h.restoreArticle(bad));}
for(const mutate of [
 x=>x.sources.find(q=>q.id==='E20-T054-POL-ASSEMBLY').url+='UNREVIEWED',
 x=>{const i=x.sources.findIndex(q=>q.id==='E20-T054-POL-ASSEMBLY');[x.sources[i],x.sources[i+1]]=[x.sources[i+1],x.sources[i]];},
 x=>x.sections[0].paragraphs[0]+='UNREVIEWED',
 x=>x.topic_source_claims[0].claim+='UNREVIEWED',
 x=>x.geography_guide.places[0].event_id='UNREVIEWED'
]){const bad=structuredClone(live);mutate(bad);assert.throws(()=>assert.deepEqual(h.restoreArticle(bad),a));}
console.log('PASS exact seven-source groundnut inverse, nine negative controls; now original political assertions');
assert.equal(keys.size,a.sources.length);assert.equal(a.sources.length,b.sources.length+7);
assert.deepEqual(a.sources.slice(0,b.sources.length),b.sources);
assert.deepEqual(a.sections.slice(0,11),b.sections.slice(0,11));
assert.equal(section.paragraphs.length,3);assert(section.paragraphs.every((p,i)=>p.startsWith(orig.paragraphs[i])));
assert.deepEqual(section.source_keys.slice(0,orig.source_keys.length),orig.source_keys);
assert(section.source_keys.every(k=>keys.has(k)));
const political=section.paragraphs.join('');
for(const fact of ['1947年立法会议选举只覆盖河口巴瑟斯特（今班珠尔）和科姆博','1959年新宪制把19个直接选举席位中的12个分给保护国','1961年5月巴瑟斯特本地会议提出改革，7月伦敦会议','1962年选举使用的保护国名册随后遭司法挑战，殖民地名册则不在争议范围','1963年10月4日完整内部自治生效','1964年独立会议上，反对党要求独立前再举行选举，英国政府没有接受','1965年2月18日起','地方判决、各选区名册与村级投票分布的完整记录尚未厘清。'])assert(political.includes(fact),fact);
const politicalSources={'E20-T054-POL-ASSEMBLY':'https://assembly.gm/about/history','E20-T054-POL-PPP':'https://www.cambridge.org/core/books/abs/political-history-of-the-gambia-18161994/green-uprising-the-emergence-of-the-peoples-progressive-party-195965/F9097708B2E774CABF53258C4C947D1F','E20-T054-POL-CONF61':'https://api.parliament.uk/historic-hansard/written-answers/1961/aug/01/constitutional-conference','E20-T054-POL-REG63':'https://hansard.parliament.uk/Commons/1963-05-28/debates/313451aa-b807-4bf0-8a87-934ca1b85c49/TheGambia(Elections)','E20-T054-POL-AUT63':'https://api.parliament.uk/historic-hansard/written-answers/1963/nov/26/constitution','E20-T054-POL-IND64':'https://api.parliament.uk/historic-hansard/commons/1964/jul/30/gambia-independence','E20-T054-POL-DISPUTE63':'https://api.parliament.uk/historic-hansard/commons/1963/jul/04/the-gambia-constitution'};
assert.deepEqual(a.sources.slice(b.sources.length).map(s=>s.id),Object.keys(politicalSources));
for(const [id,url] of Object.entries(politicalSources)){assert(section.source_keys.includes(id));assert.equal(a.sources.find(s=>s.id===id).url,url);}

assert.equal(section.period_start_year,1959);
assert.deepEqual(a.topic_source_claims.slice(0,11),b.topic_source_claims.slice(0,11));
assert.deepEqual(a.topic_source_claims[11].source_keys,section.source_keys);
for(const k of Object.keys(b).filter(k=>!['sections','sources','topic_source_claims'].includes(k)))assert.deepEqual(a[k],b[k]);
const idx=load(d+'index.json'),t=idx.topics.find(x=>x.id===a.id);
assert.deepEqual(t,old(d+'index.json').topics.find(x=>x.id===a.id));
assert.equal(t.status,'published');assert.equal(t.source_register_state,'candidate_production_pending_independent_review');
assert.equal(g.schema,'atlas-story-geography-guide-v1');assert(g.summary.length>=60&&g.summary.length<=180);assert(g.source_keys.every(k=>keys.has(k)));
const events=new Map();for(const y of [1900,1910,1920,1930,1940,1950,1960]){const p=d+'chronology-'+y+'-'+(y+9)+'.json',c=load(p);for(const e of c.events.filter(e=>t.event_ids.includes(e.id)))events.set(e.id,e);}
assert.deepEqual(g.places.map(p=>p.event_id),['E20-T054-UNION29','E20-T054-COOP31','E20-T054-DEV49','E20-EXIT-GAMBIA']);
const expectedYears=[1929,1931,1949,1965];
for(const [i,p] of g.places.entries()){assert(t.event_ids.includes(p.event_id));assert(p.source_keys.length&&p.source_keys.every(k=>keys.has(k)));const e=events.get(p.event_id);assert(e);assert.equal(e.year,expectedYears[i]);assert.equal(e.fill_authorized,false);assert.equal(e.territorial_claim,false);assert.equal(e.historical_control_boundary_verified,false);assert.equal(e.area_sqkm,null);if(p.label.includes('文字')){assert.equal(e.lat,null);assert.equal(e.lng,null);}else{assert.equal(e.lat,13.45274);assert.equal(e.lng,-16.57803);assert.equal(e.fill_authorized,false);}}
console.log('PASS T054 political representation: 7 sources, original 36 paragraphs retained, 2 existing city actions, 2 text-only references, review metadata retained');
