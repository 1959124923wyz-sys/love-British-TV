'use strict';
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const root=path.resolve(__dirname,'..'),crypto=require('node:crypto');
const hash=raw=>crypto.createHash('sha1').update('blob '+Buffer.byteLength(raw)+'\0').update(raw).digest('hex');
const raw=fs.readFileSync(path.join(root,'.github/qa/editor123-lr02-fixed-evidence.json'),'utf8');
assert.equal(hash(raw),'69edb2875f6e8af6cea4dddefee41649ca7ac2aa','fixed LR02 evidence');
const e=JSON.parse(raw);
function one(a,k,v,obj){const i=a.findIndex(x=>x[k]===v);assert(i>=0);assert.equal(a.filter(x=>x[k]===v).length,1);assert.deepEqual(a[i],obj);a.splice(i,1);}
function block(a,b){const ids=a.map((_,i)=>i).filter(i=>JSON.stringify(a.slice(i,i+b.length))===JSON.stringify(b));assert.equal(ids.length,1);a.splice(ids[0],b.length);}
function restoreCatalog(doc){const verified=require('./lr02_1831_1838_relay_expectations.cjs').restoreCatalog(doc),x=require('./lr38_release_expectations.cjs').restoreCatalog(verified);if(!x.routes.some(r=>r.id==='LR02')){assert(!x.sources.some(s=>e.sources.some(q=>q.id===s.id)));return x;}one(x.routes,'id','LR02',e.route);for(const s of e.sources)one(x.sources,'id',s.id,s);return x;}
function restoreArticle(doc){const x=structuredClone(doc);if(!x.topic_source_claims.some(c=>c.claim_id===e.claim.claim_id)){assert(!x.sources.some(s=>e.sources.some(q=>q.id===s.id)));return x;}const s=x.sections.find(s=>s.id==='finance');block(s.paragraphs,e.paragraphs);block(s.source_keys,e.sources.map(s=>s.id));for(const src of e.sources)one(x.sources,'id',src.id,src);one(x.topic_source_claims,'claim_id',e.claim.claim_id,e.claim);return x;}
// Only exact T26 objects may explain a change relative to pre-#879 baselines.
function t26Changed(doc){
 const cat=JSON.parse(fs.readFileSync(path.join(root,'data/long-running-routes.json'),'utf8'));
 const live=JSON.parse(fs.readFileSync(path.join(root,e.article_file),'utf8'));
 const has=cat.routes.some(r=>r.id==='LR02');
 assert.equal(live.topic_source_claims.some(c=>c.claim_id===e.claim.claim_id),has,'LR02 route and claim together');
 restoreCatalog(cat);
 const prior=restoreArticle(live);
 const blob=hash(JSON.stringify(prior,null,2)+'\n');
 assert(['aa605546ea146388f1a2fb9092603ad4b8fa08d2','e036e9ed51e962849c3a4c9d68b518635a71e2f1'].includes(blob),'only exact approved #879 T26 may coexist');
 assert(!has||blob==='aa605546ea146388f1a2fb9092603ad4b8fa08d2','LR02 requires #879 prior text');
 return !has&&blob===hash(JSON.stringify(doc,null,2)+'\n')?[]:[e.article_file];
}
module.exports={e,restoreCatalog,restoreArticle,t26Changed};
