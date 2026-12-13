'use strict';
// Exact inverse of the five-section Mauritius prose edit, before every existing route-delta inverse.
const assert=require('node:assert/strict'),fs=require('node:fs'),crypto=require('node:crypto'),cp=require('node:child_process'),path=require('node:path');
const root=path.resolve(__dirname,'..'),raw=fs.readFileSync(path.join(root,'.github/qa/editor133-mauritius-prose.json'),'utf8');
const hash=s=>crypto.createHash('sha1').update('blob '+Buffer.byteLength(s)+'\0').update(s).digest('hex');
assert.equal(hash(raw),'dbd1075f2df44401ae278857013dff157d67f2c8','fixed Editor133 prose delta');
const f=JSON.parse(raw),serialize=x=>JSON.stringify(x,null,2)+'\n',order=x=>x.sections.map(s=>s.id);
function restoreArticle(d){
 const x=structuredClone(d);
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
 assert.equal(hash(before),f.before_blob);assert.equal(hash(live),f.after_blob);
 const d=JSON.parse(live),old=JSON.parse(before);assert.deepEqual(restoreArticle(d),old);
 const anchors=x=>x.sections.flatMap(s=>s.paragraphs.flatMap(p=>Array.from(p.matchAll(/\[\[([^|]+)\|/g),m=>m[1]))).sort();
 assert.deepEqual(anchors(d),anchors(old));assert.equal(anchors(d).length,32);
 assert.deepEqual(d.sources,old.sources);assert.equal(d.sections.length,32);
 assert.deepEqual(d.sections.filter(s=>!f.sections.some(q=>q.id===s.id)),old.sections.filter(s=>!f.sections.some(q=>q.id===s.id)));
 const ids=f.sections.map(q=>q.id),start=order(d).indexOf(ids[0]);assert.deepEqual(order(d).slice(start,start+ids.length),ids);
 for(const mutate of [x=>x.sections.find(s=>s.id==='T03-1').paragraphs[0]+='UNREVIEWED',x=>x.sections.find(s=>s.id==='T03-17').source_keys.pop(),x=>x.sections.find(s=>s.id==='T03-18').paragraphs.pop(),x=>x.sections.find(s=>s.id==='T03-2').paragraphs[0]+='UNREVIEWED',x=>x.sources.pop(),x=>x.topic_source_claims[f.claim_index].claim+='UNREVIEWED',x=>x.sections.reverse()]){const bad=structuredClone(d);mutate(bad);assert.throws(()=>restoreArticle(bad));}
 const changed=cp.execFileSync('git',['diff','--name-only',f.base,'HEAD','--','data','app.js','index.html','css','js'],{encoding:'utf8'}).trim().split('\n');assert.deepEqual(require('./editor141_round2_joint_expectations.cjs').scopeFor(929,changed),[f.path]);
 console.log('PASS Editor133 five contiguous sections, 32 event anchors, 66 sources, unchanged other sections, seven mutation negatives and production scope');
}
module.exports={f,restoreArticle,assertCurrent};
