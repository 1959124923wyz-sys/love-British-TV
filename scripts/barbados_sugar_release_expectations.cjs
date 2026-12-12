'use strict';
const assert=require('node:assert/strict'),fs=require('node:fs'),cp=require('node:child_process'),crypto=require('node:crypto'),path=require('node:path');
const raw=fs.readFileSync(path.resolve(__dirname,'../.github/qa/editor143-barbados-sugar-evidence.json'),'utf8');
const hash=s=>crypto.createHash('sha1').update('blob '+Buffer.byteLength(s)+'\0').update(s).digest('hex');
assert.equal(hash(raw),'6afa4517f8fccc0dcb0463afec8d456b91b726bd','fixed Barbados sugar evidence');
const f=JSON.parse(raw),jm=require('./jamaica_sugar_release_expectations.cjs');
const get=p=>JSON.parse(fs.readFileSync(path.resolve(__dirname,'..',p),'utf8')),old=p=>cp.execFileSync('git',['show',f.baseline+':'+p],{encoding:'utf8',maxBuffer:32*1024*1024});
function one(a,k,v){const m=a.map((x,i)=>[x,i]).filter(([x])=>x[k]===v[k]);assert.equal(m.length,1);assert.deepEqual(m[0][0],v);a.splice(m[0][1],1);}
function block(a,b){const m=a.map((_,i)=>i).filter(i=>JSON.stringify(a.slice(i,i+b.length))===JSON.stringify(b));assert.equal(m.length,1);a.splice(m[0],b.length);}
function restoreCatalog(d){
 const x=jm.restoreCatalog(d),r=x.routes.filter(r=>r.id===f.route.id);
 if(!r.length){assert(!x.sources.some(s=>f.sources.some(q=>q.id===s.id)));return x;}
 assert.deepEqual(r,[f.route]);one(x.routes,'id',f.route);
 for(const s of f.sources)one(x.sources,'id',s);
 return x;
}
function restoreArticle(d){
 const x=jm.restoreArticle(d);if(x.id!==f.route.story_links[0].story_id)return x;
 const s=x.sections.find(s=>s.id===f.section_id);assert(s);
 if(!x.topic_source_claims.some(c=>c.claim_id===f.claim.claim_id)){
  assert(!x.sources.some(s=>f.article_sources.some(q=>q.id===s.id)));assert(!s.source_keys.some(k=>f.source_keys.includes(k)));assert(!s.paragraphs.some(p=>f.paragraphs.includes(p)));return x;
 }
 block(s.paragraphs,f.paragraphs);block(s.source_keys,f.source_keys);
 for(const q of f.article_sources)one(x.sources,'id',q);
 one(x.topic_source_claims,'claim_id',f.claim);
 return x;
}
function assertCurrentIncrement(){
 const d=jm.restoreCatalog(get(f.catalog_path)),a=require('./new_england_caribbean_release_expectations.cjs').restoreArticle(get(f.article_file)),before=old(f.catalog_path),prior=old(f.article_file);
 assert.equal(hash(before),f.original_catalog_blob);assert.equal(hash(prior),f.original_article_blob);
 const baseline=JSON.parse(before),article=JSON.parse(prior);
 assert.deepEqual(d,{...baseline,sources:[...baseline.sources,...f.sources],routes:[...baseline.routes,f.route]});
 assert.deepEqual(restoreCatalog(d),baseline);assert.deepEqual(restoreArticle(a),article);
 assert.deepEqual(a.sources,[...article.sources,...f.article_sources]);
 assert.deepEqual(a.topic_source_claims,[...article.topic_source_claims,f.claim]);
 const section=a.sections.find(s=>s.id===f.section_id),prev=article.sections.find(s=>s.id===f.section_id);
 assert.deepEqual(section,{...prev,paragraphs:[...prev.paragraphs,...f.paragraphs],source_keys:[...prev.source_keys,...f.source_keys]});
 assert.equal(d.routes.length,51);assert.equal(d.sources.length,217);
 return true;
}
function articlePaths(){const d=get(f.catalog_path),a=get(f.article_file),has=d.routes.some(r=>r.id===f.route.id);assert.equal(has,a.topic_source_claims.some(c=>c.claim_id===f.claim.claim_id),'Barbados route and claim together');if(!has){restoreCatalog(d);restoreArticle(a);return jm.articlePaths();}assertCurrentIncrement();return [f.article_file,...jm.articlePaths()];}
module.exports={f,restoreCatalog,restoreArticle,assertCurrentIncrement,articlePaths};
