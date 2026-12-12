'use strict';
const assert=require('node:assert/strict'),fs=require('node:fs'),cp=require('node:child_process'),crypto=require('node:crypto'),path=require('node:path');
const raw=fs.readFileSync(path.resolve(__dirname,'../.github/qa/editor135-banaba-evidence.json'),'utf8');
const hash=s=>crypto.createHash('sha1').update('blob '+Buffer.byteLength(s)+'\0').update(s).digest('hex');
assert.equal(hash(raw),'e249985bd802329acf25a0560e19c31530e78480','fixed Editor135 evidence');
const f=JSON.parse(raw),json=x=>JSON.stringify(x,null,2)+'\n';
function one(a,key,v){const m=a.map((x,i)=>[x,i]).filter(([x])=>x[key]===v[key]);assert.equal(m.length,1);assert.deepEqual(m[0][0],v);a.splice(m[0][1],1);}
function block(a,b){const m=a.map((_,i)=>i).filter(i=>JSON.stringify(a.slice(i,i+b.length))===JSON.stringify(b));assert.equal(m.length,1);a.splice(m[0],b.length);}
function restoreCatalog(d){const x=require('./joint_898_release_expectations.cjs').restoreCatalog(d),active=x.routes.some(r=>r.id===f.route.id);if(!active){assert(!x.sources.some(s=>f.sources.some(q=>q.id===s.id)));return x;}one(x.routes,'id',f.route);for(const s of f.sources)one(x.sources,'id',s);return x;}
function restoreArticle(d){const x=require('./australia_phosphate_release_expectations.cjs').restoreArticle(d);if(x.id!==f.route.story_links[0].story_id)return x;const active=x.topic_source_claims.some(c=>f.claims.some(q=>q.claim_id===c.claim_id));if(!active){assert(!x.sources.some(s=>f.article_sources.some(q=>q.id===s.id)));for(const v of f.deltas){const s=x.sections.find(s=>s.id===v.section_id);assert(s&&!s.source_keys.some(k=>v.source_keys.includes(k))&&!s.paragraphs.some(p=>v.paragraphs.includes(p)));}return x;}
for(const v of f.deltas){const s=x.sections.find(s=>s.id===v.section_id);assert(s);block(s.paragraphs,v.paragraphs);block(s.source_keys,v.source_keys);}for(const s of f.article_sources)one(x.sources,'id',s);for(const c of f.claims)one(x.topic_source_claims,'claim_id',c);return x;}
const get=p=>JSON.parse(fs.readFileSync(path.resolve(__dirname,'..',p),'utf8'));
const old=p=>cp.execFileSync('git',['show',f.baseline+':'+p],{encoding:'utf8',maxBuffer:32*1024*1024});
const releaseBase='06cbc1f1b9640064093ef09b2fa8e9a05b1cf4a0',releaseCatalogBlob='6cbf025f74a6403121aa530f7df48303c62b2b10';
function assertCurrentIncrement(){const d=get(f.catalog_path),a=get(f.article_file),active=d.routes.some(r=>r.id===f.route.id);
assert.equal(hash(old(f.catalog_path)),f.original_catalog_blob);assert.equal(hash(old(f.article_file)),f.original_article_blob);
const south=require('./south_phosphate_release_expectations.cjs');const reverted=restoreCatalog(south.restoreCatalog(d)),published=cp.execFileSync('git',['show',releaseBase+':'+f.catalog_path],{encoding:'utf8',maxBuffer:32*1024*1024});
assert.equal(hash(published),releaseCatalogBlob);assert.deepEqual(reverted,JSON.parse(published));
assert.equal(hash(json(require('./nauru_release_expectations.cjs').restoreCatalog(reverted))),f.original_catalog_blob);assert.equal(hash(json(restoreArticle(south.restoreArticle(a)))),f.original_article_blob);
assert.equal(active,a.topic_source_claims.some(c=>f.claims.some(q=>q.claim_id===c.claim_id)));
assert.deepEqual(get('data/historical-routes-batch05.json'),JSON.parse(old('data/historical-routes-batch05.json')));
return active;}
function articlePaths(){return assertCurrentIncrement()?[f.article_file]:[];}
module.exports={f,hash,releaseBase,restoreCatalog,restoreArticle,assertCurrentIncrement,articlePaths};
