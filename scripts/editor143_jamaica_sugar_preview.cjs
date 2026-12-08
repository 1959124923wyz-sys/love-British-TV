#!/usr/bin/env node
'use strict';
/* Research-only staging: create the exact two-file increment in a disposable
 * detached worktree. No production approval or tracked public catalog is changed
 * on the candidate branch. Explicitly refuse any target inside this checkout. */
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto'),cp=require('node:child_process');
const root=path.resolve(__dirname,'..');
const f=JSON.parse(fs.readFileSync(path.join(root,'docs/research/EDITOR143_JAMAICA_SUGAR_RETURN_CANDIDATE.json'),'utf8'));
const blob=buf=>crypto.createHash('sha1').update(Buffer.from('blob '+buf.length+'\0')).update(buf).digest('hex');
const read=(dir,p)=>fs.readFileSync(path.join(dir,p));
assert.equal(f.status,'reviewed_evidence_pending_real_browser_release_qa');
const originalCatalog=read(root,f.catalog_path), originalArticle=read(root,f.article_path);
assert.equal(blob(originalCatalog),f.catalog_blob);assert.equal(blob(originalArticle),f.article_blob);
const catalog=JSON.parse(originalCatalog),article=JSON.parse(originalArticle);
assert.equal(catalog.routes.length,f.baseline_routes);assert.equal(catalog.sources.length,f.baseline_sources);
assert.equal(article.sources.length,f.baseline_article_sources);assert.equal(article.sections.length,f.baseline_article_sections);assert.equal(article.topic_source_claims.length,f.baseline_article_claims);
const section=article.sections.find(s=>s.id===f.section_id);assert.deepEqual(section,f.baseline_section);
assert.deepEqual(f.years,[1754,1788,1789,1790]);
assert.deepEqual(f.routes.map(r=>r.valid_years),[[1754,1788,1789],[1754,1788,1789,1790],[1754,1790],[1788,1789,1790]]);
assert.deepEqual(f.routes.map(r=>r.annual_records.map(x=>x.value)),[[150,1,2],[150,1,1,1],[94,1],[1,1,1]]);
assert.deepEqual(f.routes.map(r=>r.annual_records.map(x=>x.kind)),[['trade_exports','port_arrivals','port_arrivals'],['trade_exports','port_arrivals','port_arrivals','port_arrivals'],['trade_exports','port_arrivals'],['port_arrivals','port_arrivals','port_arrivals']]);
assert(!JSON.stringify(f).includes('LR143-REID'));
const ids=new Set(f.routes.map(r=>r.id)),sourceIds=new Set(f.sources.map(s=>s.id));
assert.equal(ids.size,4);assert.equal(sourceIds.size,f.sources.length);
assert(!catalog.routes.some(r=>ids.has(r.id)));assert(!catalog.sources.some(s=>sourceIds.has(s.id)));assert(!article.sources.some(s=>sourceIds.has(s.id)));
assert.equal(f.claim.publication_approval,false);assert(!article.topic_source_claims.some(s=>s.claim_id===f.claim.claim_id));
for(const r of f.routes){
 assert.equal(r.publication_review,'research_only');assert.deepEqual(r.valid_years,r.annual_records.map(x=>x.year));
 assert.deepEqual(r.annual_records.map(v=>v.year),r.valid_years);
 assert(r.annual_records.every(v=>((v.kind==='trade_exports'&&v.unit==='大桶糖（个船清关）')||(v.kind==='port_arrivals'&&v.unit==='recorded_arrivals'))&&v.value>0&&sourceIds.has(v.source_id)));
 assert(r.source_ids.every(s=>sourceIds.has(s)));
 assert.deepEqual(r.story_links,[{story_id:article.id,section_id:section.id,year:r.valid_years[0]}]);
 assert.equal(r.segments.length,1);assert.equal(r.gap_notes.length,0);
 assert.deepEqual(r.coords,[r.segments[0][0],r.segments[0].at(-1)]);
 assert.equal(r.fill_authorized,false);assert.equal(r.territorial_claim,false);assert.equal(r.dash_only,true);
}
assert.equal(f.routes.reduce((n,r)=>n+r.segments[0].length-1,0),f.local_water.edges);
const original=structuredClone({catalog,article});
catalog.routes.push(...f.routes.map(r=>({...r,publication_review:'approved'})));
catalog.sources.push(...f.sources);
article.sources.push(...f.sources.map(({id,label,url,access})=>({id,label,url,access})));
section.source_keys.push(...f.sources.map(s=>s.id));section.paragraphs.push(...f.paragraphs);
article.topic_source_claims.push({...f.claim,publication_approval:true});
require('../js/long-route-contract.js').validate(catalog);
const restored=structuredClone({catalog,article});
restored.catalog.routes=restored.catalog.routes.filter(r=>!ids.has(r.id));
restored.catalog.sources=restored.catalog.sources.filter(s=>!sourceIds.has(s.id));
restored.article.sources=restored.article.sources.filter(s=>!sourceIds.has(s.id));
restored.article.topic_source_claims=restored.article.topic_source_claims.filter(s=>s.claim_id!==f.claim.claim_id);
const rs=restored.article.sections.find(s=>s.id===f.section_id);
assert.deepEqual(rs.paragraphs.splice(-f.paragraphs.length),f.paragraphs);
assert.deepEqual(rs.source_keys.splice(-f.sources.length),f.sources.map(s=>s.id));
assert.deepEqual(restored,original);
console.log('PASS exact inverse delta: all '+original.catalog.routes.length+' old routes, '+original.catalog.sources.length+' route sources, complete E6-T08 and permissions unchanged');
const target=process.argv[2];
if(!target){console.log('PASS research fixture only; no files changed');process.exit(0);}
const dir=fs.realpathSync(target),realRoot=fs.realpathSync(root);
assert(dir!==realRoot&&!dir.startsWith(realRoot+path.sep),'must use separate disposable worktree');
assert(dir.startsWith('/tmp/editor143-'),'preview worktree must be /tmp/editor143-*');
const git=(...args)=>cp.execFileSync('git',['-C',dir,...args],{encoding:'utf8'}).trim();
assert.equal(git('rev-parse','HEAD'),f.baseline);assert.equal(git('status','--porcelain'),'');
assert(fs.statSync(path.join(dir,'.git')).isFile(),'linked worktree required');
assert.equal(blob(read(dir,f.catalog_path)),f.catalog_blob);assert.equal(blob(read(dir,f.article_path)),f.article_blob);
fs.writeFileSync(path.join(dir,f.catalog_path),JSON.stringify(catalog,null,2)+'\n');
fs.writeFileSync(path.join(dir,f.article_path),JSON.stringify(article,null,2)+'\n');
assert.deepEqual(git('diff','--name-only').split('\n').sort(),[f.catalog_path,f.article_path].sort());
console.log('PASS isolated preview only: '+catalog.routes.length+' routes; real render data, two-file delta; not approved for production');
