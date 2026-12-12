'use strict';
const assert=require('node:assert/strict'),fs=require('node:fs'),cp=require('node:child_process'),crypto=require('node:crypto'),path=require('node:path');
const raw=fs.readFileSync(path.resolve(__dirname,'../.github/qa/editor138-south-phosphate-evidence.json'),'utf8');
const hash=s=>crypto.createHash('sha1').update('blob '+Buffer.byteLength(s)+'\0').update(s).digest('hex');
assert.equal(hash(raw),'c2f83995d26433b38e996323cc04b90ca2811d80','fixed South Island evidence');
const f=JSON.parse(raw),json=x=>JSON.stringify(x,null,2)+'\n';
const get=p=>JSON.parse(fs.readFileSync(path.resolve(__dirname,'..',p),'utf8'));
const old=p=>cp.execFileSync('git',['show',f.baseline+':'+p],{encoding:'utf8',maxBuffer:32*1024*1024});
function one(a,key,v){const m=a.map((x,i)=>[x,i]).filter(([x])=>x[key]===v[key]);assert.equal(m.length,1);assert.deepEqual(m[0][0],v);a.splice(m[0][1],1);}
function block(a,b){const m=a.map((_,i)=>i).filter(i=>JSON.stringify(a.slice(i,i+b.length))===JSON.stringify(b));assert.equal(m.length,1);a.splice(m[0],b.length);}
function restoreCatalog(d){const x=require('./grenada_release_expectations.cjs').restoreCatalog(d),active=x.routes.filter(r=>f.route_ids.includes(r.id));if(!active.length){assert(!x.sources.some(s=>f.sources.some(q=>q.id===s.id)));return x;}assert.deepEqual(active,f.routes);for(const r of f.routes)one(x.routes,'id',r);for(const s of f.sources)one(x.sources,'id',s);return x;}
function restoreArticle(d){const x=require('./australia_phosphate_release_expectations.cjs').restoreArticle(d),t=f.articles.find(q=>q.story_id===x.id);if(!t)return x;const active=x.topic_source_claims.some(c=>t.claims.some(q=>q.claim_id===c.claim_id));if(!active){assert(!x.sources.some(s=>t.article_sources.some(q=>q.id===s.id)));for(const v of t.deltas){const s=x.sections.find(q=>q.id===v.section_id);assert(s&&!s.source_keys.some(k=>v.source_keys.includes(k))&&!s.paragraphs.some(p=>v.paragraphs.includes(p)));}return x;}
for(const v of t.deltas){const s=x.sections.find(q=>q.id===v.section_id);assert(s);block(s.paragraphs,v.paragraphs);block(s.source_keys,v.source_keys);}for(const s of t.article_sources)one(x.sources,'id',s);for(const c of t.claims)one(x.topic_source_claims,'claim_id',c);return x;}
const releaseBase='2312b4145971b73c77d5e920e9cef95484a2401d',releaseBlobs={"data/long-running-routes.json":"236fc45a26e3784bf1e8f00b7f7135198ac77219","data/stories/serial/e20-t084-nauru-phosphate-1906-1994.json":"2a038a95f6bfa492229eb51147f7c0a7c936bc65","data/stories/serial/e20-t083-banaba-phosphate-1900-1997.json":"d75656779c284768cb48641fcfd0f357a7b315e0"};
const published=p=>cp.execFileSync('git',['show',releaseBase+':'+p],{encoding:'utf8',maxBuffer:32*1024*1024});
function assertCurrentIncrement(){const d=get(f.catalog_path),active=d.routes.some(r=>f.route_ids.includes(r.id)),ban=require('./banaba_release_expectations.cjs');
assert.equal(hash(old(f.catalog_path)),f.original_catalog_blob);assert.equal(hash(published(f.catalog_path)),releaseBlobs[f.catalog_path]);
const prior=restoreCatalog(d);assert.deepEqual(prior,JSON.parse(published(f.catalog_path)));assert.equal(hash(json(ban.restoreCatalog(prior))),f.original_catalog_blob);
for(const t of f.articles){const a=get(t.path),priorArticle=restoreArticle(a);assert.equal(hash(old(t.path)),t.original_blob);assert.equal(hash(published(t.path)),releaseBlobs[t.path]);assert.deepEqual(priorArticle,JSON.parse(published(t.path)));assert.equal(hash(json(ban.restoreArticle(priorArticle))),t.original_blob);assert.equal(active,a.topic_source_claims.some(c=>t.claims.some(q=>q.claim_id===c.claim_id)));}
assert.deepEqual(get('data/historical-routes-batch05.json'),JSON.parse(old('data/historical-routes-batch05.json')));return active;}
function articlePaths(){return assertCurrentIncrement()?f.articles.map(x=>x.path):[];}
module.exports={f,hash,releaseBase,restoreCatalog,restoreArticle,assertCurrentIncrement,articlePaths};
