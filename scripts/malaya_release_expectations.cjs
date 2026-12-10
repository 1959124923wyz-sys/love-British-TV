'use strict';
const assert=require('node:assert/strict'),fs=require('node:fs'),cp=require('node:child_process'),crypto=require('node:crypto'),path=require('node:path');
const root=path.resolve(__dirname,'..'),read=p=>fs.readFileSync(path.join(root,p),'utf8');
const raw=read('.github/qa/editor140-malaya-evidence.json'),hash=s=>crypto.createHash('sha1').update('blob '+Buffer.byteLength(s)+'\0').update(s).digest('hex');
assert.equal(hash(raw),'67098a10840aca9af3217499a2f2ca12e97e5ac1','fixed Malaya evidence');
const f=JSON.parse(raw);
// Approved single reader-copy refinement; retain the original evidence bytes.
const readerDeltas=structuredClone(f.deltas),before='显示两个市场每年均接收这两类商品。',after='显示这两类商品每年均有输往两国的出口记录。';
const para=readerDeltas.find(x=>x.section_id==='t019-5').paragraphs;
assert.equal(para.filter(p=>p.includes(before)).length,1);
para[0]=para[0].replace(before,after);assert(para[0].includes(after));
const old=p=>cp.execFileSync('git',['show',f.baseline+':'+p],{encoding:'utf8',maxBuffer:32*1024*1024});
function one(a,key,v){assert(Object.hasOwn(v,key));const hits=a.map((x,i)=>[x,i]).filter(([x])=>Object.hasOwn(x,key)&&x[key]===v[key]);assert.equal(hits.length,1);assert.deepEqual(hits[0][0],v);a.splice(hits[0][1],1);}
function block(a,b){const hits=a.map((_,i)=>i).filter(i=>JSON.stringify(a.slice(i,i+b.length))===JSON.stringify(b));assert.equal(hits.length,1);a.splice(hits[0],b.length);}
function restoreCatalog(d){const x=structuredClone(d),active=x.routes.filter(r=>f.route_ids.includes(r.id));if(!active.length){assert(!x.sources.some(s=>f.sources.some(q=>q.id===s.id)));return x;}assert.deepEqual(active,f.routes);for(const r of f.routes)one(x.routes,'id',r);for(const s of f.sources)one(x.sources,'id',s);return x;}
function restoreArticle(d){const x=require('./malaya_additional_markets_release_expectations.cjs').restoreArticle(d);if(x.id!==f.story_id)return x;const active=x.topic_source_claims.some(c=>f.claims.some(q=>q.claim_id===c.claim_id));if(!active){assert(!x.sources.some(s=>f.article_sources.some(q=>q.id===s.id)));for(const v of readerDeltas){const s=x.sections.find(q=>q.id===v.section_id);assert(s&&!s.source_keys.some(k=>v.source_keys.includes(k))&&!s.paragraphs.some(p=>v.paragraphs.includes(p)));}return x;}
for(const v of readerDeltas){const s=x.sections.find(q=>q.id===v.section_id);assert(s);block(s.paragraphs,v.paragraphs);block(s.source_keys,v.source_keys);}for(const s of f.article_sources)one(x.sources,'id',s);for(const c of f.claims)one(x.topic_source_claims,'claim_id',c);return x;}
function assertCurrentIncrement(){const d=JSON.parse(read(f.catalog_path)),a=JSON.parse(read(f.article_file)),active=d.routes.some(r=>f.route_ids.includes(r.id));assert.equal(hash(old(f.catalog_path)),f.original_catalog_blob);assert.equal(hash(old(f.article_file)),f.original_article_blob);assert.deepEqual(require('./joint_898_release_expectations.cjs').restoreCatalog(d),JSON.parse(old(f.catalog_path)));assert.deepEqual(restoreArticle(a),JSON.parse(old(f.article_file)));assert.equal(active,a.topic_source_claims.some(c=>f.claims.some(q=>q.claim_id===c.claim_id)));return active;}
function articlePaths(){return assertCurrentIncrement()?[f.article_file]:[];}
module.exports={f,restoreCatalog,restoreArticle,assertCurrentIncrement,articlePaths};
