'use strict';
const assert=require('node:assert/strict'),fs=require('node:fs'),crypto=require('node:crypto'),path=require('node:path');
const raw=fs.readFileSync(path.resolve(__dirname,'../.github/qa/editor134-madras-evidence.json'),'utf8');
const hash=s=>crypto.createHash('sha1').update('blob '+Buffer.byteLength(s)+'\0').update(s).digest('hex');
assert.equal(hash(raw),'9398bc728fa6cbc46a3aae48d0d19901f758a96d','fixed Editor134 evidence');
const f=JSON.parse(raw);
function one(a,key,obj){const m=a.map((x,i)=>[x,i]).filter(([x])=>x[key]===obj[key]);assert.equal(m.length,1);assert.deepEqual(m[0][0],obj);a.splice(m[0][1],1);}
function block(a,b){const m=a.map((_,i)=>i).filter(i=>JSON.stringify(a.slice(i,i+b.length))===JSON.stringify(b));assert.equal(m.length,1);a.splice(m[0],b.length);}
function restoreCatalog(d){const x=require('./rio_release_expectations.cjs').restoreCatalog(d);if(!x.routes.some(r=>r.id===f.route.id)){assert(!x.sources.some(s=>f.sources.some(q=>q.id===s.id)));return x;}one(x.routes,'id',f.route);for(const s of f.sources)one(x.sources,'id',s);return x;}
function restoreArticle(d){const x=require('./caribbean_release_expectations.cjs').restoreArticle(d);if(x.id!==f.route.story_links[0].story_id)return x;if(!x.topic_source_claims.some(c=>c.claim_id===f.claims[0].claim_id)){assert(!x.sources.some(s=>f.article_sources.some(q=>q.id===s.id)));assert(!x.topic_source_claims.some(c=>f.claims.some(q=>q.claim_id===c.claim_id)));for(const d of f.deltas){const s=x.sections.find(s=>s.id===d.section_id);assert(!s.source_keys.some(k=>d.source_keys.includes(k)));assert(!s.paragraphs.some(p=>d.paragraphs.includes(p)));}return x;}
for(const d of f.deltas){const s=x.sections.find(s=>s.id===d.section_id);assert(s);block(s.paragraphs,d.paragraphs);block(s.source_keys,d.source_keys);}for(const s of f.article_sources)one(x.sources,'id',s);for(const c of f.claims)one(x.topic_source_claims,'claim_id',c);return x;}
function assertCurrentIncrement(){const read=p=>JSON.parse(fs.readFileSync(path.resolve(__dirname,'..',p),'utf8'));const cat=read('data/long-running-routes.json'),art=read(f.article_file);if(!cat.routes.some(r=>r.id===f.route.id)){restoreCatalog(cat);assert(!art.topic_source_claims.some(c=>c.claim_id===f.claims[0].claim_id));restoreArticle(art);return false;}assert.equal(hash(JSON.stringify(restoreCatalog(cat),null,2)+'\n'),f.original_catalog_blob);assert.equal(hash(JSON.stringify(restoreArticle(art),null,2)+'\n'),f.original_article_blob);return true;}
module.exports={f,hash,restoreCatalog,restoreArticle,assertCurrentIncrement};
