'use strict';
// Exact inverse of the five-section Mauritius prose edit, before every existing route-delta inverse.
const assert=require('node:assert/strict'),fs=require('node:fs'),crypto=require('node:crypto'),cp=require('node:child_process'),path=require('node:path');
const root=path.resolve(__dirname,'..'),raw=fs.readFileSync(path.join(root,'.github/qa/editor133-mauritius-prose.json'),'utf8');
const hash=s=>crypto.createHash('sha1').update('blob '+Buffer.byteLength(s)+'\0').update(s).digest('hex');
assert.equal(hash(raw),'dbd1075f2df44401ae278857013dff157d67f2c8','fixed Editor133 prose delta');
const f=JSON.parse(raw),serialize=x=>JSON.stringify(x,null,2)+'\n',order=x=>x.sections.map(s=>s.id);
const correctionManifest=fs.readFileSync(path.join(root,'.github/qa/editor141-round2-joint-manifest.json'),'utf8');
const mc=JSON.parse(correctionManifest).mauritius_correction;
assert.equal(mc.path,f.path);assert.equal(mc.section,'T03-18');assert.equal(mc.insert_paragraph_index,1);assert.equal(mc.delete_paragraph_index,3);
assert.equal(mc.source_id,'LR11-MU-PORT');assert.equal(mc.source_url,'https://aapravasi.govmu.org/aapravasi/?page_id=821');
assert.equal(mc.fixture_blob,hash(raw));assert.equal(mc.prior_blob,f.after_blob);
function restoreCorrection(d){
 const x=structuredClone(d);
 if(x.id!=='E19-T03-INDIAN-INDENTURE-PLANTATION-LABOUR-1834-1899')return x;
 const sec=x.sections.find(s=>s.id===mc.section),src=x.sources.find(s=>s.id===mc.source_id);
 if(!sec||!src)return x;
 const p=sec.paragraphs[mc.insert_paragraph_index],q=sec.paragraphs[mc.delete_paragraph_index];
 if(!sec.source_keys.includes(mc.source_id)&&!p?.includes(mc.insert)&&src.access!==mc.source_after)return x;
 assert.equal(hash(serialize(x)),mc.corrected_blob,'exact approved T03-18 correction');
 assert.equal(x.sources.filter(s=>s.id===mc.source_id).length,1);assert.equal(src.url,mc.source_url);assert.equal(src.access,mc.source_after);
 assert(p.startsWith(mc.insert+'[[E19-T03-1849-PORTLOUIS-DEPOT|'));assert(!q.includes(mc.delete));
 assert.equal(sec.source_keys.at(-1),mc.source_id);assert.equal(sec.source_keys.filter(k=>k===mc.source_id).length,1);
 sec.paragraphs[mc.insert_paragraph_index]=p.slice(mc.insert.length);
 sec.paragraphs[mc.delete_paragraph_index]=q+mc.delete;
 sec.source_keys.pop();src.access=mc.source_before;
 assert.equal(hash(serialize(x)),mc.prior_blob,'exact #935 pre-correction article');
 assert.deepEqual(sec,f.sections.find(s=>s.id===mc.section).after);
 return x;
}
function restoreArticle(d){
 const x=restoreCorrection(d);
 if(x.id!=='E19-T03-INDIAN-INDENTURE-PLANTATION-LABOUR-1834-1899')return x;
 const active=f.sections.some(q=>{const s=x.sections.find(z=>z.id===q.id);return s?.heading===q.after.heading;})||x.sections.find(s=>s.id==='T03-1')?.narrative_chapter==='T03.3';
 if(!active)return x; // Earlier releases and the existing historical inverses remain valid.
 assert.deepEqual(order(x),f.after_order,'exact new section order');
 for(const q of f.sections){const i=x.sections.findIndex(s=>s.id===q.id);assert.deepEqual(x.sections[i],q.after,q.id+' exact approved prose');x.sections[i]=structuredClone(q.before);}
 assert.deepEqual(x.topic_source_claims[f.claim_index],f.claim_after);
 x.topic_source_claims[f.claim_index]=structuredClone(f.claim_before);
 const byId=new Map(x.sections.map(s=>[s.id,s]));x.sections=f.before_order.map(id=>byId.get(id));
 assert.equal(hash(serialize(x)),f.before_blob,'no unapproved change outside five sections and one existing claim');
 return x;
}
function assertCurrent(){
 const live=fs.readFileSync(path.join(root,f.path),'utf8'),before=cp.execFileSync('git',['show',f.base+':'+f.path],{encoding:'utf8',maxBuffer:32*1024*1024});
 assert.equal(hash(before),f.before_blob);assert.equal(hash(live),mc.corrected_blob);
 const d=JSON.parse(live),old=JSON.parse(before),uncorrected=restoreCorrection(d);assert.equal(hash(serialize(uncorrected)),f.after_blob);assert.deepEqual(restoreArticle(d),old);
 const anchors=x=>x.sections.flatMap(s=>s.paragraphs.flatMap(p=>Array.from(p.matchAll(/\[\[([^|]+)\|/g),m=>m[1]))).sort();
 assert.deepEqual(anchors(d),anchors(old));assert.equal(anchors(d).length,32);
 assert.deepEqual(uncorrected.sources,old.sources);assert.equal(d.sources.length,old.sources.length);assert.equal(d.sources.length,66);assert.equal(d.sections.length,32);
 assert.deepEqual(d.sections.filter(s=>!f.sections.some(q=>q.id===s.id)),old.sections.filter(s=>!f.sections.some(q=>q.id===s.id)));
 const ids=f.sections.map(q=>q.id),start=order(d).indexOf(ids[0]);assert.deepEqual(order(d).slice(start,start+ids.length),ids);
 for(const mutate of [x=>x.sections.find(s=>s.id==='T03-1').paragraphs[0]+='UNREVIEWED',x=>x.sections.find(s=>s.id==='T03-17').source_keys.pop(),x=>x.sections.find(s=>s.id==='T03-18').paragraphs.pop(),x=>x.sections.find(s=>s.id==='T03-2').paragraphs[0]+='UNREVIEWED',x=>x.sources.pop(),x=>x.topic_source_claims[f.claim_index].claim+='UNREVIEWED',x=>x.sections.reverse()]){const bad=structuredClone(d);mutate(bad);assert.throws(()=>restoreArticle(bad));}
 const s18=x=>x.sections.find(s=>s.id===mc.section),src=x=>x.sources.find(s=>s.id===mc.source_id);
 for(const mutate of [x=>s18(x).paragraphs[1]=s18(x).paragraphs[1].slice(mc.insert.length),x=>s18(x).paragraphs[3]+=mc.delete,x=>s18(x).source_keys.pop(),x=>src(x).access=mc.source_before,x=>s18(x).paragraphs[0]+=mc.insert]){const bad=structuredClone(d);mutate(bad);assert.throws(()=>restoreArticle(bad));}
 const changed=cp.execFileSync('git',['diff','--name-only',f.base,'HEAD','--','data','app.js','index.html','css','js'],{encoding:'utf8'}).trim().split('\n');assert.deepEqual(require('./editor141_round2_joint_expectations.cjs').scopeFor(929,changed),[f.path]);
 console.log('PASS Editor133 five contiguous sections, 32 event anchors, 66 sources, unchanged other sections, twelve mutation negatives and production scope');
}
module.exports={f,mc,restoreCorrection,restoreArticle,assertCurrent};
