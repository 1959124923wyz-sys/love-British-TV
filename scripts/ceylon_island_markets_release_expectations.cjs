'use strict';
const assert=require('node:assert/strict'),fs=require('node:fs'),cp=require('node:child_process'),crypto=require('node:crypto'),path=require('node:path');
const raw=fs.readFileSync(path.resolve(__dirname,'../.github/qa/editor139-ceylon-island-markets-evidence.json'),'utf8');
const hash=s=>crypto.createHash('sha1').update('blob '+Buffer.byteLength(s)+'\0').update(s).digest('hex');
assert.equal(hash(raw),'295070d9f07809da1cb1b03b8b341c1b5cd937f3','fixed three-market evidence');
const f=JSON.parse(raw);
const get=p=>JSON.parse(fs.readFileSync(path.resolve(__dirname,'..',p),'utf8')),old=p=>cp.execFileSync('git',['show',f.baseline+':'+p],{encoding:'utf8',maxBuffer:32*1024*1024});
function block(a,b){if(!b.length)return;const m=a.map((_,i)=>i).filter(i=>JSON.stringify(a.slice(i,i+b.length))===JSON.stringify(b));assert.equal(m.length,1);a.splice(m[0],b.length);}
function restoreCatalog(d){const x=require('./barbados_sugar_release_expectations.cjs').restoreCatalog(d),active=x.routes.filter(r=>f.route_ids.includes(r.id));if(!active.length)return x;assert.deepEqual(active,f.routes);assert.deepEqual(x.sources.filter(s=>f.reused_sources.some(q=>q.id===s.id)),f.reused_sources);x.routes=x.routes.filter(r=>!f.route_ids.includes(r.id));return x;}
const editorial=JSON.parse(fs.readFileSync(path.resolve(__dirname,'../.github/qa/editor142-ceylon-encyclopedia-delta.json'),'utf8'));
function restoreEditorial(d,required=false){
 const x=structuredClone(d);if(x.id!==editorial.story_id)return x;
 if(!required&&x.lead===editorial.lead.before)return x;
 assert.equal(x.lead,editorial.lead.after,'exact revised T18 lead');
 x.lead=editorial.lead.before;
 for(const v of editorial.sections){const sections=x.sections.filter(s=>s.id===v.id);assert.equal(sections.length,1);assert.deepEqual(sections[0].paragraphs,v.after,'exact revised '+v.id);sections[0].paragraphs=structuredClone(v.before);}
 const historical=JSON.parse(cp.execFileSync('git',['show',editorial.baseline+':'+editorial.article_file],{encoding:'utf8',maxBuffer:32*1024*1024}));
 assert.deepEqual(x,historical,'only approved T18 prose delta');
 return x;
}
function restoreArticle(d){const x=restoreEditorial(d);if(x.id!==f.story_id)return x;const active=x.topic_source_claims.filter(c=>f.claims.some(q=>q.claim_id===c.claim_id));if(!active.length){for(const v of f.deltas){const s=x.sections.find(q=>q.id===v.section_id);assert(s&&!s.paragraphs.some(p=>v.paragraphs.includes(p)));}return x;}assert.deepEqual(active,f.claims);for(const v of f.deltas){const s=x.sections.find(q=>q.id===v.section_id);assert(s);block(s.paragraphs,v.paragraphs);block(s.source_keys,v.source_keys);}x.topic_source_claims=x.topic_source_claims.filter(c=>!f.claims.some(q=>q.claim_id===c.claim_id));return x;}
function assertCurrentIncrement(){const d=require('./barbados_sugar_release_expectations.cjs').restoreCatalog(get(f.catalog_path)),a=get(f.article_file);assert.equal(hash(old(f.catalog_path)),f.original_catalog_blob);assert.equal(hash(old(f.article_file)),f.original_article_blob);const baseline=JSON.parse(old(f.catalog_path)),article=JSON.parse(old(f.article_file));assert.deepEqual(d,{...baseline,routes:[...baseline.routes,...f.routes]});assert.deepEqual(restoreCatalog(d),baseline);restoreEditorial(a,true);assert.deepEqual(restoreArticle(a),article);assert.deepEqual(a.sources,article.sources);assert.equal(d.routes.length,50);assert.equal(d.sources.length,213);return true;}
module.exports={f,restoreCatalog,restoreArticle,restoreEditorial,assertCurrentIncrement};
