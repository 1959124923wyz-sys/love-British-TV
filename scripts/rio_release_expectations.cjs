'use strict';
const assert=require('node:assert/strict'),fs=require('node:fs'),cp=require('node:child_process'),crypto=require('node:crypto'),path=require('node:path');
const raw=fs.readFileSync(path.resolve(__dirname,'../.github/qa/editor136-rio-evidence.json'),'utf8');
const f=JSON.parse(raw);
const hash=s=>crypto.createHash('sha1').update('blob '+Buffer.byteLength(s)+'\0').update(s).digest('hex');
assert.equal(hash(raw),'b213343e8d4ea9fcaaa89674a60a3dcb532ed9e9','fixed Editor136 source evidence');
const json=x=>JSON.stringify(x,null,2)+'\n';
function one(a,key,v){const m=a.map((x,i)=>[x,i]).filter(([x])=>x[key]===v[key]);assert.equal(m.length,1);assert.deepEqual(m[0][0],v);a.splice(m[0][1],1);}
function block(a,b){const hits=a.map((_,i)=>i).filter(i=>JSON.stringify(a.slice(i,i+b.length))===JSON.stringify(b));assert.equal(hits.length,1);a.splice(hits[0],b.length);}
function restoreCatalog(d){const x=structuredClone(d);const active=x.routes.filter(r=>f.route_ids.includes(r.id));if(!active.length){assert(!x.sources.some(s=>f.sources.some(q=>q.id===s.id)));return x;}assert.deepEqual(active,f.routes);for(const r of f.routes)one(x.routes,'id',r);for(const s of f.sources)one(x.sources,'id',s);return x;}
function restoreArticle(d){const x=structuredClone(d);if(x.id!==f.routes[0].story_links[0].story_id)return x;const s=x.sections.find(s=>s.id===f.section_id);assert(s);const active=x.topic_source_claims.some(c=>f.claims.some(q=>q.claim_id===c.claim_id));if(!active){assert(!x.sources.some(s=>f.article_sources.some(q=>q.id===s.id)));assert(!s.source_keys.some(k=>f.source_keys.includes(k)));assert(!s.paragraphs.some(p=>f.paragraphs.includes(p)));return x;}block(s.paragraphs,f.paragraphs);block(s.source_keys,f.source_keys);for(const v of f.article_sources)one(x.sources,'id',v);for(const v of f.claims)one(x.topic_source_claims,'claim_id',v);return x;}
function assertCurrentIncrement(){const get=p=>JSON.parse(fs.readFileSync(path.resolve(__dirname,'..',p),'utf8'));const old=p=>cp.execFileSync('git',['show',f.baseline+':'+p],{encoding:'utf8',maxBuffer:32*1024*1024});const d=get(f.catalog_path),a=get(f.article_file);assert.equal(hash(old(f.catalog_path)),f.original_catalog_blob);assert.equal(hash(old(f.article_file)),f.original_article_blob);assert.deepEqual(restoreCatalog(d),JSON.parse(old(f.catalog_path)));assert.deepEqual(restoreArticle(a),JSON.parse(old(f.article_file)));return true;}
function articlePaths(){assertCurrentIncrement();return [f.article_file];}
module.exports={f,restoreCatalog,restoreArticle,assertCurrentIncrement,articlePaths};
