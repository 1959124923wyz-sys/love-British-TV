#!/usr/bin/env node
'use strict';
// QA-only publication preparation. Never writes tracked production files.
const fs=require('node:fs'),cp=require('node:child_process'),assert=require('node:assert/strict'),os=require('node:os'),path=require('node:path');
const contract=require('../../js/long-route-contract.js');
const B=JSON.parse(fs.readFileSync('.github/qa/editor114-atlantic-evidence.json','utf8'));
const baseline='a54ebe7836158b0f5648410ec7fd6170f917e4ba';
const catalogPath='data/long-running-routes.json';
const ids=B.catalog.routes.map(r=>r.id);
const chosen=(process.env.ATLAS_ROUTES||'LR10').split(',');
assert(chosen.length&&new Set(chosen).size===chosen.length&&chosen.every(id=>ids.includes(id)),'unknown/duplicate route');
const selected=ids.filter(id=>chosen.includes(id));
const read=p=>JSON.parse(fs.readFileSync(p,'utf8'));
const clone=x=>JSON.parse(JSON.stringify(x));
const json=x=>JSON.stringify(x,null,2)+'\n';
const git=(args)=>cp.execFileSync('git',args,{encoding:'utf8',maxBuffer:32*1024*1024});
const original=p=>JSON.parse(git(['show',baseline+':'+p]));
const files=[...new Set(B.article_deltas.map(d=>d.article_file))];
const catalog0=original(catalogPath);
const manifest=read('data/stories/serial/index.json');
const source=(r)=>B.catalog.sources.filter(s=>r.source_ids.includes(s.id));
function project(catalog,articles,which,qaOnly){
 const out=clone(catalog), a=clone(articles);
 for(const r0 of B.catalog.routes.filter(r=>which.includes(r.id))){
  const r=clone(r0),d=B.article_deltas.find(d=>d.route_id===r.id);
  assert.equal(r.publication_review,'not_submitted');assert.equal(d.append_claim.publication_approval,false);
  assert(!out.routes.some(x=>x.id===r.id),'duplicate route '+r.id);
  const src=source(r);assert.equal(src.length,r.source_ids.length);
  assert(src.every(s=>!out.sources.some(x=>x.id===s.id)),'duplicate catalog source');
  const t=manifest.topics.find(t=>t.id===d.story_id);
  assert(t&&t.status==='published'&&t.publication_review==='approved'&&t.article_file===d.article_file&&t.event_ids.includes(d.ordinary_story_event),'published anchor');
  const art=a[d.article_file],section=art.sections.find(s=>s.id===d.section_id);
  assert(section&&!art.topic_source_claims.some(c=>c.claim_id===d.append_claim.claim_id));
  assert(d.append_sources.every(s=>!art.sources.some(x=>x.id===s.id)));
  assert(d.append_source_keys.every(k=>!section.source_keys.includes(k)));
  const claim=clone(d.append_claim);
  // Only an in-memory browser/test projection simulates publication.
  if(qaOnly){r.publication_review='approved';claim.publication_approval=true;}
  out.sources.push(...src);out.routes.push(r);
  section.paragraphs.push(...d.append_paragraphs);section.source_keys.push(...d.append_source_keys);
  art.sources.push(...d.append_sources);art.topic_source_claims.push(claim);
 }
 return {catalog:out,articles:a};
}
function inputs(){
 const originals=Object.fromEntries(files.map(p=>[p,original(p)]));
 const live=read(catalogPath);
 // Accept only exact already-integrated candidates, in their actual append order.
 // This is a comparison to existing live approvals, not an approval action.
 const prior=live.routes.filter(r=>ids.includes(r.id)).map(r=>r.id);
 assert(prior.every(id=>!selected.includes(id)),'selected route already exists');
 let expected={catalog:catalog0,articles:originals};
 for(const id of prior)expected=project(expected.catalog,expected.articles,[id],true);
 assert.deepEqual(live,expected.catalog,'catalog changed: rebase/review rather than overwrite');
 for(const p of files)assert.deepEqual(read(p),expected.articles[p],'article changed: rebase/review '+p);
 return {catalog:live,articles:expected.articles};
}
const input=inputs(), draft=project(input.catalog,input.articles,selected,false);
const fixture=project(input.catalog,input.articles,selected,true);
const changed=[catalogPath,...new Set(B.article_deltas.filter(d=>selected.includes(d.route_id)).map(d=>d.article_file))];
const before=p=>fs.readFileSync(p,'utf8');
const after=(x,p)=>json(p===catalogPath?x.catalog:x.articles[p]);
for(const p of changed)assert.equal(before(p),after(input,p),'unexpected JSON formatting; do not reformat '+p);
assert.throws(()=>contract.validate(draft.catalog),/Long route contract/);
contract.validate(fixture.catalog);
assert.deepEqual(draft.catalog.routes.slice(0,input.catalog.routes.length),input.catalog.routes);
assert.deepEqual(draft.catalog.sources.slice(0,input.catalog.sources.length),input.catalog.sources);
for(const p of files){
 const a=clone(draft.articles[p]),orig=input.articles[p];
 for(const d of B.article_deltas.filter(d=>selected.includes(d.route_id)&&d.article_file===p).reverse()){
  const s=a.sections.find(s=>s.id===d.section_id);
  assert.deepEqual(s.paragraphs.splice(-d.append_paragraphs.length),d.append_paragraphs);
  assert.deepEqual(s.source_keys.splice(-d.append_source_keys.length),d.append_source_keys);
  assert.deepEqual(a.sources.splice(-d.append_sources.length),d.append_sources);
  assert.deepEqual(a.topic_source_claims.pop(),d.append_claim);
 }
 assert.deepEqual(a,orig,'append-only reversal '+p);
}
if(process.argv.includes('--fixture')){
 // The browser receives only changed articles; unchanged articles use original server files.
 const articles=Object.fromEntries(changed.slice(1).map(p=>[p,fixture.articles[p]]));
 process.stdout.write(JSON.stringify({catalog:fixture.catalog,articles})); 
}else{
 const tmp=fs.mkdtempSync(path.join(os.tmpdir(),'editor114-'));
 try{
  let patch='';
  for(const p of changed){
   const a=path.join(tmp,'before'),b=path.join(tmp,'after');
   fs.writeFileSync(a,before(p));fs.writeFileSync(b,after(draft,p));
   try{cp.execFileSync('diff',['-u','--label','a/'+p,'--label','b/'+p,a,b],{encoding:'utf8'});throw Error('empty diff '+p);}
   catch(e){if(e.status!==1)throw e;patch+=e.stdout;}
  }
  cp.execFileSync('git',['apply','--check','-'],{input:patch});
  const out=path.join('browser-smoke-results','editor114-draft-'+selected.join('-')+'.patch');
  fs.mkdirSync('browser-smoke-results',{recursive:true});fs.writeFileSync(out,patch);
  console.log('PASS DRAFT ONLY',selected.join(','),changed.join(','),'git apply --check; reverse exact; approval negative; never apply to production before review');
 }finally{fs.rmSync(tmp,{recursive:true,force:true});}
}
