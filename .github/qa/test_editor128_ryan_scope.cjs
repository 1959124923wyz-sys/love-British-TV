'use strict';
const assert=require('node:assert/strict'),fs=require('node:fs'),cp=require('node:child_process'),h=require('../../scripts/ryan_markets_release_expectations.cjs'),f=h.f;
const before=cp.execFileSync('git',['show',f.baseline+':'+f.article_path],{encoding:'utf8',maxBuffer:32*1024*1024}),raw=fs.readFileSync(f.article_path,'utf8'),catalog=require('../../scripts/burma_rice_release_expectations.cjs').restoreCatalog(JSON.parse(fs.readFileSync(f.catalog_path,'utf8'))),article=JSON.parse(raw),fmt=x=>JSON.stringify(x,null,2)+'\n',section=x=>x.sections.find(s=>s.id===f.section_id);
h.validateScopeIncrement(before,raw,catalog);
const paths=['app.js',f.article_path,'data/unreviewed.json'];assert.deepEqual(h.checkedScopePaths(paths,f.baseline),['app.js','data/unreviewed.json']);assert.deepEqual(paths,['app.js',f.article_path,'data/unreviewed.json']);assert.deepEqual(h.checkedScopePaths(['data/unreviewed.json'],f.baseline),['data/unreviewed.json']);assert.throws(()=>h.checkedScopePaths([f.article_path,f.article_path],f.baseline));
let n=0;
for(const mutate of [
 x=>x.sections[0].paragraphs[0]+='tampered',
 x=>section(x).paragraphs[0]+='tampered',
 x=>section(x).paragraphs.pop(),
 x=>section(x).paragraphs.unshift(section(x).paragraphs.pop()),
 x=>section(x).source_keys.reverse(),
 x=>x.sources.pop(),
 x=>x.sources.reverse(),
 x=>x.topic_source_claims.pop(),
 x=>x.topic_source_claims.at(-1).publication_approval=false
]){const x=structuredClone(article);mutate(x);assert.throws(()=>h.validateScopeIncrement(before,fmt(x),catalog));n++;}
for(const mutate of [
 x=>x.routes=x.routes.filter(r=>!f.route_ids.includes(r.id)),
 x=>x.routes.pop(),
 x=>x.routes.find(r=>r.id===f.route_ids[0]).annual_records[0].value++,
 x=>x.sources.pop(),
 x=>x.sources.find(s=>s.id===f.sources[0].id).url+='tampered'
]){const x=structuredClone(catalog);mutate(x);assert.throws(()=>h.validateScopeIncrement(before,raw,x));n++;}
assert.throws(()=>h.validateScopeIncrement(before+' ',raw,catalog));n++;
assert.throws(()=>h.validateScopeIncrement(before,raw+' ',catalog));n++;
assert.throws(()=>h.validateScopeIncrement(before,before,catalog));n++;
console.log('PASS Ryan exact path exception, untouched unknown paths, duplicate path rejection, '+n+' content negatives');
