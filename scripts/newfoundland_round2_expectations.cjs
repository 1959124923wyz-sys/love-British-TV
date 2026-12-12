'use strict';
// Exact inverse of the second-round E6-T10 reader revision; no route/registry changes.
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto');
const raw=fs.readFileSync(path.resolve(__dirname,'../.github/qa/editor130-newfoundland-revision.json'),'utf8');
const fmt=x=>JSON.stringify(x,null,2)+'\n';
const hash=x=>crypto.createHash('sha1').update('blob '+Buffer.byteLength(x)+'\0').update(x).digest('hex');
assert.equal(hash(raw),'0ba8de491f9dcffc2a9565b4eb0b388abc2bfefd','fixed second-round Newfoundland evidence');
const f=JSON.parse(raw),ids=new Set(f.added_sources.map(x=>x.id)),claim=f.added_claim;
const changedText=f.sections.flatMap(s=>s.after.filter((p,i)=>p!==s.before[i]));
function present(a){
 if(a.id!==f.story_id)return false;
 return a.topic_source_claims.some(c=>c.claim_id===claim.claim_id)||a.sources.some(s=>ids.has(s.id))||
  a.sections.some(s=>s.source_keys.some(k=>ids.has(k))||s.paragraphs.some(p=>changedText.includes(p)));
}
function restoreArticle(doc){
 if(!present(doc))return doc;
 const a=structuredClone(doc);
 for(const row of f.sections){
  const matches=a.sections.filter(s=>s.id===row.id);assert.equal(matches.length,1,row.id);
  const s=matches[0];assert.deepEqual(s.paragraphs,row.after,row.id+' exact reviewed text');
  assert.deepEqual(s.source_keys,row.after_source_keys,row.id+' exact reviewed source order');
  s.paragraphs=structuredClone(row.before);s.source_keys=structuredClone(row.before_source_keys);
 }
 assert.deepEqual(a.sources.slice(-f.added_sources.length),f.added_sources,'exact added grade/credit sources');
 a.sources.splice(-f.added_sources.length);
 assert.deepEqual(a.topic_source_claims.at(-1),claim,'exact new synthesis claim');a.topic_source_claims.pop();
 assert.equal(hash(fmt(a)),f.baseline_blob,'all original Newfoundland fields, source objects, event anchors and order');
 return a;
}
function restoreRaw(p,text){
 if(p!==f.article_path)return text;
 const a=JSON.parse(text);if(!present(a))return text;
 assert.equal(text,fmt(a),'exact canonical revised article bytes');
 return fmt(restoreArticle(a));
}
module.exports={f,present,restoreArticle,restoreRaw};
