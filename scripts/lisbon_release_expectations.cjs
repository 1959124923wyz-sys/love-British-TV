'use strict';
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto');
const raw=fs.readFileSync(path.resolve(__dirname,'../.github/qa/editor129-lisbon-evidence.json'),'utf8');
assert.equal(crypto.createHash('sha1').update('blob '+Buffer.byteLength(raw)+'\0').update(raw).digest('hex'),'089d144f9ac7ad59b3cd34e2493936cc56e767e7','fixed Lisbon evidence');
const f=JSON.parse(raw),{route,sources,delta}=f.registry[0];
function one(a,k,v,obj){const m=a.map((x,i)=>[x,i]).filter(([x])=>x[k]===v);assert.equal(m.length,1);assert.deepEqual(m[0][0],obj);a.splice(m[0][1],1);}
function block(a,b){const m=a.map((_,i)=>i).filter(i=>JSON.stringify(a.slice(i,i+b.length))===JSON.stringify(b));assert.equal(m.length,1);a.splice(m[0],b.length);}
function restoreCatalog(doc){const x=require('./mauritius_release_expectations.cjs').restoreCatalog(require('./editor129_939_copy_expectations.cjs').restoreCatalog(doc));if(!x.routes.some(r=>r.id===route.id)){assert(!x.sources.some(s=>sources.some(q=>q.id===s.id)));return x;}one(x.routes,'id',route.id,route);for(const s of sources)one(x.sources,'id',s.id,s);return x;}
function restoreArticle(doc){const x=require('./ryan_markets_release_expectations.cjs').restoreArticle(require('./mauritius_release_expectations.cjs').restoreArticle(doc));if(x.id!==delta.story_id)return x;if(!x.topic_source_claims.some(c=>c.claim_id===delta.append_claim.claim_id)){assert(!x.sources.some(s=>sources.some(q=>q.id===s.id)));return x;}const s=x.sections.find(s=>s.id===delta.section_id);block(s.paragraphs,delta.append_paragraphs);block(s.source_keys,delta.append_source_keys);for(const src of delta.append_sources)one(x.sources,'id',src.id,src);one(x.topic_source_claims,'claim_id',delta.append_claim.claim_id,delta.append_claim);return x;}
module.exports={f,route,sources,delta,restoreCatalog,restoreArticle};
