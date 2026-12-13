'use strict';
const assert=require('node:assert/strict'),fs=require('node:fs'),cp=require('node:child_process'),h=require('../../scripts/burma_rice_reader_copy_expectations.cjs');
const {f}=h,read=p=>fs.readFileSync(p,'utf8'),old=p=>cp.execFileSync('git',['show',f.baseline+':'+p],{encoding:'utf8',maxBuffer:32*1024*1024}),fmt=d=>JSON.stringify(d,null,2)+'\n';
const {before,after}=h.assertCurrent(),a=JSON.parse(after),b=JSON.parse(before),path='data/long-running-routes.json';
assert.equal(require('../../scripts/editor141_round2_joint_expectations.cjs').catalogBeforeTin(read(path)),old(path),'Entire shared catalog unchanged after exact approved Tin inverse');
assert.deepEqual(require('../../scripts/editor141_round2_joint_expectations.cjs').scopeFor(928,cp.execFileSync('git',['diff','--name-only',f.baseline,'HEAD','--','data','app.js','index.html','css','js'],{encoding:'utf8'}).trim().split('\n')),[f.path],'Only T011 production bytes may differ');
const catalog=JSON.parse(read(path)),routes=catalog.routes.filter(r=>f.route_ids.includes(r.id));
assert.deepEqual(routes.map(r=>r.id),f.route_ids);assert.equal(routes.length,6);
const approved=[...JSON.parse(read('.github/qa/editor128-burma-rice-evidence.json')).routes,...JSON.parse(read('.github/qa/editor128-burma-rice-second-evidence.json')).routes];
assert.deepEqual(routes,approved,'Every approved route, value, year, unit, source, endpoint and link unchanged');
assert.equal(routes.flatMap(r=>r.annual_records).length,12);
assert.equal(routes.flatMap(r=>r.annual_records).filter(o=>o.value===null).length,1);
assert.deepEqual(routes.flatMap(r=>r.annual_records).filter(o=>o.value===null).map(o=>[o.year,o.kind,o.unit]),[[1917,'trade_confirmed','已证实运，数量未核定']]);
const s=a.sections.find(s=>s.id===f.section),sourceKeys=new Set(a.sources.map(x=>x.id));
assert.deepEqual(s.paragraphs,f.after);
for(const r of routes){assert(r.story_links.some(l=>l.story_id===a.id&&l.section_id===f.section&&l.year===r.year));for(const o of r.annual_records)assert(sourceKeys.has(o.source_id));}
assert.deepEqual(a.sources,b.sources);assert.deepEqual(a.topic_source_claims,b.topic_source_claims);
assert.deepEqual(h.restoreCorrection(a).sections.filter(s=>s.id!==f.section),b.sections.filter(s=>s.id!==f.section));
const rc=h.rc;const corrected=a.sections.find(s=>s.id===rc.section).paragraphs[rc.paragraph_index];const prior=b.sections.find(s=>s.id===rc.section).paragraphs[rc.paragraph_index];assert.equal(corrected,prior.replace(rc.before,rc.after));assert(corrected.startsWith(rc.after));
const links=d=>d.sections.flatMap(s=>s.paragraphs.flatMap(p=>p.match(/\[\[[^|]+\|[^\]]+\]\]/g)||[]));assert.deepEqual(links(a),links(b));
const body=s.paragraphs.join('\n');for(const token of ['印度','英国','香港','荷属东印度','海峡殖民地','锡兰','1913—14','1917—18','1916—17','280,922 tons','288,552 tons','164,589 tons','1925—26','102,000 tons','77,000 tons','抵押止赎','佃农','Chettiar'])assert(body.includes(token),token);
let n=0;
for(const mutate of [x=>x.sections[0].paragraphs[0]+='篡改',x=>x.sections[0].paragraphs[2]=x.sections[0].paragraphs[2].replace('280,922','280,923'),x=>x.sections[0].paragraphs.reverse(),x=>x.sections[0].source_keys.pop(),x=>x.sources.pop(),x=>x.topic_source_claims.pop(),x=>x.sections[1].paragraphs[0]+='篡改',x=>x.sections[2].paragraphs.pop(),x=>x.lead+='篡改']){const d=structuredClone(a);mutate(d);assert.throws(()=>assert.equal(h.restoreRaw(fmt(d)),before));n++;}
assert.throws(()=>assert.equal(h.restoreRaw(after+' '),before));n++;
console.log('PASS exact editorial inverse, unchanged full catalog, six routes / twelve annual records, one qualitative shipment, all 15 sections/source claims/events, '+n+' mutation negatives');
