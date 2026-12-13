'use strict';
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto');
const raw=fs.readFileSync(path.resolve(__dirname,'../.github/qa/editor128-ryan-markets-evidence.json'),'utf8');
assert.equal(crypto.createHash('sha1').update('blob '+Buffer.byteLength(raw)+'\0').update(raw).digest('hex'),'f1275957dbb19904e618ec5049473441883c1bc0','fixed Ryan market evidence');
const f=JSON.parse(raw);
function one(a,k,v){const m=a.map((x,i)=>[x,i]).filter(([x])=>x[k]===v[k]);assert.equal(m.length,1);assert.deepEqual(m[0][0],v);a.splice(m[0][1],1);}
function block(a,b){const m=a.map((_,i)=>i).filter(i=>JSON.stringify(a.slice(i,i+b.length))===JSON.stringify(b));assert.equal(m.length,1);a.splice(m[0],b.length);}
function restoreCatalog(d){const prior=require('./lr02_1831_1838_relay_expectations.cjs').restoreCatalog(d),x=require('./burma_rice_release_expectations.cjs').restoreCatalog(prior),r=x.routes.filter(v=>f.route_ids.includes(v.id)),s=x.sources.filter(v=>f.sources.some(q=>q.id===v.id));if(!r.length){assert.deepEqual(s,[]);return x;}assert.deepEqual(r,f.routes);assert.deepEqual(s,f.sources);for(const v of f.routes)one(x.routes,'id',v);for(const v of f.sources)one(x.sources,'id',v);return x;}
function restoreArticle(d){const x=structuredClone(d);if(x.id!==f.story_id)return x;const s=x.sections.find(q=>q.id===f.section_id),v=f.deltas[0];assert(s);if(!x.topic_source_claims.some(c=>c.claim_id===f.claims[0].claim_id)){assert(!x.sources.some(q=>f.article_sources.some(z=>z.id===q.id)));assert(!s.source_keys.some(k=>v.source_keys.includes(k))&&!s.paragraphs.some(p=>v.paragraphs.includes(p)));return x;}block(s.paragraphs,v.paragraphs);block(s.source_keys,v.source_keys);for(const q of f.article_sources)one(x.sources,'id',q);one(x.topic_source_claims,'claim_id',f.claims[0]);return x;}
function articlePaths(){const d=JSON.parse(fs.readFileSync(path.resolve(__dirname,'..',f.catalog_path),'utf8'));if(!d.routes.some(r=>f.route_ids.includes(r.id)))return [];restoreCatalog(d);restoreArticle(JSON.parse(fs.readFileSync(path.resolve(__dirname,'..',f.article_path),'utf8')));return [f.article_path];}
// Only the reviewed Ryan increment may leave an older exact path comparison.
const root=path.resolve(__dirname,'..'),format=x=>JSON.stringify(x,null,2)+'\n',blobHash=s=>crypto.createHash('sha1').update('blob '+Buffer.byteLength(s)+'\0').update(s).digest('hex');
function validateScopeIncrement(before,actualRaw,catalog){
 require('./lr02_1831_1838_relay_expectations.cjs').assertCurrentCandidateCatalog(catalog);
 assert.equal(blobHash(before),f.original_article_blob,'Ryan historical article blob');
 const original=JSON.parse(before),actual=JSON.parse(actualRaw),expected=structuredClone(original);
 assert.equal(original.id,f.story_id);
 assert.equal(expected.sections.filter(q=>q.id===f.section_id).length,1);
 const section=expected.sections.find(q=>q.id===f.section_id),delta=f.deltas[0];
 section.paragraphs.push(...delta.paragraphs);section.source_keys.push(...delta.source_keys);
 expected.sources.push(...f.article_sources);expected.topic_source_claims.push(...f.claims);
 assert.equal(actualRaw,format(expected),'Ryan exact append-only article bytes; all earlier text and order retained');
 assert.equal(format(restoreArticle(actual)),before,'Ryan exact article inverse');
 assert.deepEqual(catalog.routes.filter(r=>f.route_ids.includes(r.id)),f.routes,'both exact Ryan routes required');
 assert.deepEqual(catalog.sources.filter(s=>f.sources.some(q=>q.id===s.id)),f.sources,'exact Ryan catalog sources required');
 restoreCatalog(catalog);
}
function checkScope(changed,baseline){
 require('./burma_rice_release_expectations.cjs').checkScope(changed,baseline);
 if(!changed.includes(f.article_path))return;
 assert.equal(changed.filter(p=>p===f.article_path).length,1,'unique Ryan scope path');
 const actualRaw=fs.readFileSync(path.join(root,f.article_path),'utf8'),actual=JSON.parse(actualRaw);
 if(!actual.topic_source_claims.some(c=>c.claim_id===f.claims[0].claim_id))return;
 const before=require('node:child_process').execFileSync('git',['show',baseline+':'+f.article_path],{cwd:root,encoding:'utf8',maxBuffer:32*1024*1024});
 // A different historical article is not eligible for this exception.
 if(blobHash(before)!==f.original_article_blob)return;
 validateScopeIncrement(before,actualRaw,JSON.parse(fs.readFileSync(path.join(root,f.catalog_path),'utf8')));
 changed.splice(changed.indexOf(f.article_path),1);
}
function checkedScopePaths(changed,baseline){const result=changed.slice();checkScope(result,baseline);return result;}
module.exports={f,restoreCatalog,restoreArticle,articlePaths,checkScope,checkedScopePaths,validateScopeIncrement};
