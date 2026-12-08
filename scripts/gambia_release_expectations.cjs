'use strict';
const assert=require('node:assert/strict'),fs=require('node:fs'),cp=require('node:child_process'),crypto=require('node:crypto'),path=require('node:path');
const raw=fs.readFileSync(path.resolve(__dirname,'../.github/qa/editor136-gambia-evidence.json'),'utf8');
const hash=s=>crypto.createHash('sha1').update('blob '+Buffer.byteLength(s)+'\0').update(s).digest('hex');
assert.equal(hash(raw),'6917b295f240e2cb6ac9b9d2b0e9fb22d7a823e3','fixed Gambia evidence');
const f=JSON.parse(raw),json=x=>JSON.stringify(x,null,2)+'\n';
function one(a,key,v){const m=a.map((x,i)=>[x,i]).filter(([x])=>x[key]===v[key]);assert.equal(m.length,1);assert.deepEqual(m[0][0],v);a.splice(m[0][1],1);}
function block(a,b){const m=a.map((_,i)=>i).filter(i=>JSON.stringify(a.slice(i,i+b.length))===JSON.stringify(b));assert.equal(m.length,1);a.splice(m[0],b.length);}
function restoreCatalog(d){const x=require('./ceylon_tea_release_expectations.cjs').restoreCatalog(d),active=x.routes.filter(r=>f.route_ids.includes(r.id));if(!active.length){assert(!x.sources.some(s=>f.sources.some(q=>q.id===s.id)));return x;}assert.deepEqual(active,f.routes);for(const r of f.routes)one(x.routes,'id',r);for(const s of f.sources)one(x.sources,'id',s);return x;}
function restoreArticle(d){const x=structuredClone(d);if(x.id!==f.routes[0].story_links[0].story_id)return x;const active=x.topic_source_claims.some(c=>f.claims.some(q=>q.claim_id===c.claim_id));if(!active){assert(!x.sources.some(s=>f.article_sources.some(q=>q.id===s.id)));for(const v of f.deltas){const s=x.sections.find(s=>s.id===v.section_id);assert(s&&!s.source_keys.some(k=>v.source_keys.includes(k))&&!s.paragraphs.some(p=>v.paragraphs.includes(p)));}return x;}
for(const v of f.deltas){const s=x.sections.find(s=>s.id===v.section_id);assert(s);block(s.paragraphs,v.paragraphs);block(s.source_keys,v.source_keys);}for(const s of f.article_sources)one(x.sources,'id',s);for(const c of f.claims)one(x.topic_source_claims,'claim_id',c);return x;}
const get=p=>JSON.parse(fs.readFileSync(path.resolve(__dirname,'..',p),'utf8')),old=p=>cp.execFileSync('git',['show',f.baseline+':'+p],{encoding:'utf8',maxBuffer:32*1024*1024});
function assertCurrentIncrement(){require('./ceylon_tea_release_expectations.cjs').assertCurrentIncrement();const d=get(f.catalog_path),a=get(f.article_file);assert.equal(hash(old(f.catalog_path)),f.original_catalog_blob);assert.equal(hash(old(f.article_file)),f.original_article_blob);assert.deepEqual(restoreCatalog(d),JSON.parse(old(f.catalog_path)));assert.deepEqual(restoreArticle(a),JSON.parse(old(f.article_file)));const active=d.routes.some(r=>f.route_ids.includes(r.id));assert.equal(active,a.topic_source_claims.some(c=>f.claims.some(q=>q.claim_id===c.claim_id)));return active;}
function articlePaths(){return [...(assertCurrentIncrement()?[f.article_file]:[]),...require('./ceylon_tea_release_expectations.cjs').articlePaths()];}
module.exports={f,restoreCatalog,restoreArticle,assertCurrentIncrement,articlePaths};
