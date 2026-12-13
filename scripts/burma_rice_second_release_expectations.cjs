'use strict';
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto'),cp=require('node:child_process');
const root=path.resolve(__dirname,'..'),read=p=>fs.readFileSync(path.join(root,p),'utf8'),format=x=>JSON.stringify(x,null,2)+'\n',blobHash=s=>crypto.createHash('sha1').update('blob '+Buffer.byteLength(s)+'\0').update(s).digest('hex');
const raw=read('.github/qa/editor128-burma-rice-second-evidence.json');assert.equal(blobHash(raw),'4e8637f8f845d86c5c300828230f76a0b8e8056f','fixed second Burma rice evidence');const f=JSON.parse(raw);
function one(a,k,v){const hits=a.map((x,i)=>[x,i]).filter(([x])=>x[k]===v[k]);assert.equal(hits.length,1);assert.deepEqual(hits[0][0],v);a.splice(hits[0][1],1);}
function tail(a,b){assert.deepEqual(a.slice(-b.length),b);a.splice(-b.length,b.length);}
function restoreCatalog(d){const x=require('./east_africa_trade_release_expectations.cjs').restoreCatalog(d),r=x.routes.filter(v=>f.route_ids.includes(v.id)),s=x.sources.filter(v=>f.sources.some(q=>q.id===v.id));if(!r.length){assert.deepEqual(s,[]);return x;}assert.deepEqual(r,f.routes);assert.deepEqual(s,f.sources);for(const v of f.routes)one(x.routes,'id',v);for(const v of f.sources)one(x.sources,'id',v);return x;}
function restoreArticle(d){const x=structuredClone(d);if(x.id!==f.story_id)return x;const active=x.topic_source_claims.some(c=>f.claims.some(q=>q.claim_id===c.claim_id));if(!active){assert(!x.sources.some(q=>f.article_sources.some(v=>v.id===q.id)));for(const v of f.deltas){const s=x.sections.find(q=>q.id===v.section_id);assert(s&&!s.source_keys.some(k=>v.source_keys.includes(k))&&!s.paragraphs.some(p=>v.paragraphs.includes(p)));}return x;}for(const v of f.deltas){const s=x.sections.find(q=>q.id===v.section_id);assert(s);tail(s.paragraphs,v.paragraphs);tail(s.source_keys,v.source_keys);}tail(x.sources,f.article_sources);tail(x.topic_source_claims,f.claims);return x;}
function validateScopeIncrement(before,actualRaw,catalog){assert.equal(blobHash(before),f.original_article_blob,'frozen original T011 second batch article');const original=JSON.parse(before),expected=structuredClone(original);assert.equal(original.id,f.story_id);for(const v of f.deltas){assert.equal(expected.sections.filter(q=>q.id===v.section_id).length,1);const s=expected.sections.find(q=>q.id===v.section_id);s.paragraphs.push(...v.paragraphs);s.source_keys.push(...v.source_keys);}expected.sources.push(...f.article_sources);expected.topic_source_claims.push(...f.claims);assert.equal(actualRaw,format(expected),'T011 second batch exact append-only bytes');assert.equal(format(restoreArticle(JSON.parse(actualRaw))),before,'T011 second batch exact inverse');assert.deepEqual(catalog.routes.filter(r=>f.route_ids.includes(r.id)),f.routes);assert.deepEqual(catalog.sources.filter(s=>f.sources.some(q=>q.id===s.id)),f.sources);restoreCatalog(catalog);}
const codePaths=[['app.js','original_app_blob','reviewed_app_blob'],['js/long-route-contract.js','original_contract_blob','reviewed_contract_blob'],['index.html','original_index_blob','reviewed_index_blob']];
function prior(p){return cp.execFileSync('git',['show',f.baseline+':'+p],{cwd:root,encoding:'utf8',maxBuffer:32*1024*1024});}
// #941: reverse exactly the reviewed two-line outline delta and its app asset token.
// Both byte identities are fixed; all older Burma/Honduras assertions still apply.
const outlineBase='87b3bd71aa8c2d2b0338b211459690ad3885907b';
const outlineBlobs={
 'app.js':['e1964ce91aa1f8a2f35e6dc28eee4036c1bbf22e','184859c9ad8a1885d546944711f6731c187472ed'],
 'index.html':['d7e914db1cf00fb0e97d8dc169122c53013fa2df','b9be41a779d22042cd98c0bfe7e0bd133b3142f5']
};
function restoreOutline(p,raw){
 const pair=outlineBlobs[p];if(!pair||blobHash(raw)!==pair[1])return raw;
 const before=cp.execFileSync('git',['show',outlineBase+':'+p],{cwd:root,encoding:'utf8',maxBuffer:32*1024*1024});
 assert.equal(blobHash(before),pair[0]);
 const [a,b]=p==='app.js'?[
 'weight:maxPaper?1.7:detailed?2.15:.85,\n    opacity:maxPaper?.69:detailed?.83:.22,',
 'weight:maxPaper?1.7:detailed?2.15:1.5,\n    opacity:maxPaper?.69:detailed?.83:.65,'
 ]:['reader98-r2-blob-'+outlineBlobs['app.js'][0],'reader98-r2-blob-'+outlineBlobs['app.js'][1]];
 assert.equal(before.split(a).length,2);assert.equal(raw,before.replace(a,b),'#941 exact reviewed outline delta');
 return before;
}
function restoreCode(p,raw){
 raw=restoreOutline(p,raw);
 const spec=codePaths.find(x=>x[0]===p);assert(spec);
 const [_,oldKey,newKey]=spec;
 // A different input is not silently exempted; callers retain their old exact checks.
 if(blobHash(raw)!==f[newKey])return raw;
 const before=prior(p);assert.equal(blobHash(before),f[oldKey]);return before;
}
function validateCode(){
 const actualApp=read('app.js'),actualHtml=read('index.html');
 const appChanged=blobHash(actualApp)===outlineBlobs['app.js'][1],htmlChanged=blobHash(actualHtml)===outlineBlobs['index.html'][1];
 assert.equal(appChanged,htmlChanged,'#941 exact paired asset token and app bytes');
 for(const [p,oldKey,newKey] of codePaths){const before=prior(p),raw=read(p),live=restoreOutline(p,raw);assert.equal(blobHash(before),f[oldKey]);assert.equal(blobHash(live),f[newKey]);assert.equal(restoreCode(p,raw),before);}
 const contract=read('js/long-route-contract.js'),html=restoreOutline('index.html',actualHtml);
 for(const p of ['js/long-route-contract.js','app.js'])assert.equal(Array.from(html.matchAll(/<script\b[^>]*\bsrc=["']([^"']+)["']/gi),m=>m[1]).filter(u=>u.split('?')[0]===p)[0],p==='app.js'?Array.from(prior('index.html').matchAll(/<script\b[^>]*\bsrc=["']([^"']+)["']/gi),m=>m[1]).find(u=>u.split('?')[0]===p)+'-blob-'+blobHash(restoreOutline(p,read(p))):p+'?v=blob-'+blobHash(read(p)));
 assert(contract.includes("o.kind==='trade_imports'")&&contract.includes("o.kind==='trade_confirmed'"));
}
function checkScope(changed,baseline){require('./east_africa_trade_release_expectations.cjs').checkScope(changed,baseline);
 const active=JSON.parse(read(f.catalog_path)).routes.some(r=>f.route_ids.includes(r.id));if(!active)return;
 const live=JSON.parse(read(f.catalog_path));restoreCatalog(live);
 if([f.catalog_path,f.article_path,...codePaths.map(x=>x[0])].every(p=>changed.includes(p))){
  validateCode();
  for(const [p,oldKey] of codePaths){
   const before=cp.execFileSync('git',['show',baseline+':'+p],{cwd:root,encoding:'utf8',maxBuffer:32*1024*1024});
   if(blobHash(before)===f[oldKey]){assert.equal(changed.filter(q=>q===p).length,1);changed.splice(changed.indexOf(p),1);}
  }
 }
 if(!changed.includes(f.article_path))return;assert.equal(changed.filter(p=>p===f.article_path).length,1);
 const before=cp.execFileSync('git',['show',baseline+':'+f.article_path],{cwd:root,encoding:'utf8',maxBuffer:32*1024*1024});
 if(blobHash(before)!==f.original_article_blob)return;
 validateScopeIncrement(before,read(f.article_path),live);changed.splice(changed.indexOf(f.article_path),1);
}
function checkedScopePaths(changed,baseline){const result=changed.slice();checkScope(result,baseline);return result;}
module.exports={f,restoreCatalog,restoreArticle,validateScopeIncrement,checkScope,checkedScopePaths,validateCode,restoreCode};
