'use strict';
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const root=path.resolve(__dirname,'..'),e=JSON.parse(fs.readFileSync(path.join(root,'.github/qa/editor123-lr02-fixed-evidence.json'),'utf8'));
function one(a,k,v,obj){const i=a.findIndex(x=>x[k]===v);assert(i>=0);assert.equal(a.filter(x=>x[k]===v).length,1);assert.deepEqual(a[i],obj);a.splice(i,1);}
function block(a,b){const ids=a.map((_,i)=>i).filter(i=>JSON.stringify(a.slice(i,i+b.length))===JSON.stringify(b));assert.equal(ids.length,1);a.splice(ids[0],b.length);}
function restoreCatalog(doc){const x=structuredClone(doc);if(!x.routes.some(r=>r.id==='LR02')){assert(!x.sources.some(s=>e.sources.some(q=>q.id===s.id)));return x;}one(x.routes,'id','LR02',e.route);for(const s of e.sources)one(x.sources,'id',s.id,s);return x;}
function restoreArticle(doc){const x=structuredClone(doc);if(!x.topic_source_claims.some(c=>c.claim_id===e.claim.claim_id)){assert(!x.sources.some(s=>e.sources.some(q=>q.id===s.id)));return x;}const s=x.sections.find(s=>s.id==='finance');block(s.paragraphs,e.paragraphs);block(s.source_keys,e.sources.map(s=>s.id));for(const src of e.sources)one(x.sources,'id',src.id,src);one(x.topic_source_claims,'claim_id',e.claim.claim_id,e.claim);return x;}
module.exports={e,restoreCatalog,restoreArticle};
