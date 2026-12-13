'use strict';
// #939: exactly two fixed reader-copy changes. Reverse only a complete validated
// delta; older historical snapshots and unchanged routes still compare exactly.
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto');
const raw=fs.readFileSync(path.resolve(__dirname,'../.github/qa/editor129-939-cod-copy.json'),'utf8');
assert.equal(crypto.createHash('sha1').update('blob '+Buffer.byteLength(raw)+'\0').update(raw).digest('hex'),'487b7ed7af451d7e0fc59778c564119cdb5b6048','fixed #939 evidence');
const f=JSON.parse(raw);
function restoreCatalog(doc){
 const x=structuredClone(doc);
 for(const e of f.entries){
  const hits=x.routes.map((r,i)=>[r,i]).filter(([r])=>r.id===e.id);
  const additions=x.sources.filter(s=>e.added_sources.some(q=>q.id===s.id));
  assert(hits.length<=1,'unique route '+e.id);
  if(!hits.length){assert.deepEqual(additions,[]);continue;}
  const [r,i]=hits[0];
  if(!additions.length){assert.deepEqual(r,e.before,'unchanged exact '+e.id);continue;}
  assert.deepEqual(r,e.after,'reviewed exact copy '+e.id);
  assert.deepEqual(additions,e.added_sources,'complete exact added sources '+e.id);
  x.routes[i]=structuredClone(e.before);
  for(const s of additions){const j=x.sources.findIndex(q=>q.id===s.id);x.sources.splice(j,1);}
 }
 return x;
}
module.exports={f,restoreCatalog};
