'use strict';
// Joint scope is not an allowlist exemption: every other increment is verified
// against its immutable independent candidate bytes before projecting old checks.
const fs=require('node:fs'),cp=require('node:child_process'),assert=require('node:assert/strict'),crypto=require('node:crypto');
const raw=p=>fs.readFileSync(p,'utf8'),git=(...args)=>cp.execFileSync('git',args,{encoding:'utf8',maxBuffer:32*1024*1024}),blob=s=>crypto.createHash('sha1').update('blob '+Buffer.byteLength(s)+'\0').update(s).digest('hex'),fmt=x=>JSON.stringify(x,null,2)+'\n';
const manifestRaw=raw('.github/qa/editor141-round2-joint-manifest.json');
assert.equal(blob(manifestRaw),'13826cc7511f822dd65320f31b46690aa6059ec4');
const f=JSON.parse(manifestRaw),entries=f.groups.flatMap(g=>g.production.map(p=>({...p,pr:g.pr}))),cat='data/long-running-routes.json',paths=entries.map(x=>x.path).sort();
function assertJoint(){
 assert.deepEqual(f.groups.map(g=>g.pr),[927,929,930,933,928,931,932,926,934,936]);
 assert.equal(new Set(paths).size,12);assert.equal(paths.length,12);
 assert.deepEqual(git('diff','--name-only',f.base,'HEAD','--','data','app.js','index.html','css','js','research/20c').trim().split('\n').sort(),paths,'exact joint production scope');
 for(const e of entries){assert.equal(blob(git('show',f.base+':'+e.path)),e.before,e.path+' base blob');assert.equal(blob(raw(e.path)),e.after,e.path+' reviewed candidate blob');}
 const before=JSON.parse(git('show',f.base+':'+cat)),after=JSON.parse(raw(cat)),tin=require('./straits_tin_release_expectations.cjs'),palm=require('./sierra_palm_release_expectations.cjs');
 const prior105=git('show',f.approved_105.sha+':'+cat),prior103=git('show',f.approved_103.sha+':'+cat);
 assert.equal(blob(prior105),f.approved_105.catalog_blob);assert.equal(blob(prior103),f.approved_103.catalog_blob);
 assert.equal(before.routes.length,101);assert.equal(before.sources.length,301);assert.equal(after.routes.length,107);assert.equal(after.sources.length,311);
 assert.deepEqual(after,{...before,routes:[...before.routes,...tin.f.routes,...palm.f.routes],sources:[...before.sources,...tin.f.sources,...palm.f.sources]});
 assert.equal(fmt(palm.restoreCatalog(after)),prior105);assert.equal(fmt(tin.restoreCatalog(after)),prior103);
 assert.deepEqual(tin.restoreCatalog(palm.restoreCatalog(after)),before);
 const priorManifest=git('show',f.approved_105.sha+':.github/qa/editor141-round2-joint-manifest.json');
 assert.equal(blob(priorManifest),f.approved_105.manifest_blob);
 const prev=JSON.parse(priorManifest);
 for(const e of prev.groups.flatMap(g=>g.production)){
   assert.equal(blob(git('show',f.approved_105.sha+':'+e.path)),e.after);
   if(e.path!==cat&&e.path!==f.rice_correction.path&&e.path!==f.newfoundland_correction.path&&e.path!==f.mauritius_correction.path)assert.equal(blob(raw(e.path)),e.after);
 }
 const rc=f.rice_correction,oldRice=git('show',f.approved_105.sha+':'+rc.path);
 assert.equal(blob(oldRice),rc.prior_blob);assert.equal(oldRice.split(rc.before).length,2);
 assert.equal(raw(rc.path),oldRice.replace(rc.before,rc.after));assert.equal(blob(raw(rc.path)),rc.corrected_blob);
 const nc=f.newfoundland_correction;
 assert.equal(nc.path,'data/stories/serial/e6-t10-newfoundland-beothuk-fisheries.json');assert.equal(nc.section,'act-1699');assert.equal(nc.paragraph_index,3);
 const originalNF=prev.groups.find(g=>g.pr===931).production[0],currentNF=entries.find(e=>e.pr===931);
 assert.equal(originalNF.path,nc.path);assert.equal(originalNF.after,nc.prior_blob);assert.equal(currentNF.after,nc.corrected_blob);
 const oldNF=git('show',f.approved_105.sha+':'+nc.path),newNF=raw(nc.path);
 assert.equal(blob(oldNF),nc.prior_blob);assert.equal(blob(newNF),nc.corrected_blob);
 assert.equal(oldNF.split(nc.before).length,2);assert.equal(newNF.split(nc.after).length,2);
 assert(!oldNF.includes(nc.after)&&!newNF.includes(nc.before));
 assert.equal(newNF,oldNF.replace(nc.before,nc.after));assert.equal(newNF.replace(nc.after,nc.before),oldNF);
 const p0=JSON.parse(oldNF).sections.find(s=>s.id===nc.section).paragraphs[nc.paragraph_index];
 const p1=JSON.parse(newNF).sections.find(s=>s.id===nc.section).paragraphs[nc.paragraph_index];
 assert(p0.startsWith(nc.before+'西班牙、葡萄牙和意大利'));assert.equal(p1,nc.after+p0.slice(nc.before.length));
 const oldFix=git('show',f.approved_105.sha+':'+nc.fixture_path),newFix=raw(nc.fixture_path);
 assert.equal(blob(oldFix),nc.prior_fixture_blob);assert.equal(blob(newFix),nc.corrected_fixture_blob);
 assert.equal(oldFix.split(nc.before).length,2);assert.equal(newFix.split(nc.after).length,2);
 assert.equal(newFix,oldFix.replace(nc.before,nc.after));assert.equal(newFix.replace(nc.after,nc.before),oldFix);
 assert.equal(JSON.parse(oldFix).sections.find(s=>s.id===nc.section).after[nc.paragraph_index],p0);
 assert.equal(JSON.parse(newFix).sections.find(s=>s.id===nc.section).after[nc.paragraph_index],p1);
 const mc=f.mauritius_correction,mu=require('./editor133_mauritius_prose_expectations.cjs');
 const originalMU=prev.groups.find(g=>g.pr===929).production[0],currentMU=entries.find(e=>e.pr===929);
 assert.equal(originalMU.path,mc.path);assert.equal(originalMU.after,mc.prior_blob);assert.equal(currentMU.after,mc.corrected_blob);
 const oldMU=git('show',f.approved_105.sha+':'+mc.path),newMU=raw(mc.path);
 assert.equal(blob(oldMU),mc.prior_blob);assert.equal(blob(newMU),mc.corrected_blob);
 assert.equal(fmt(mu.restoreCorrection(JSON.parse(newMU))),oldMU);
 assert.equal(fmt(mu.restoreArticle(JSON.parse(newMU))),git('show',f.base+':'+mc.path));
 const oldMUFixture=git('show',f.approved_105.sha+':'+mc.fixture_path);
 assert.equal(blob(oldMUFixture),mc.fixture_blob);assert.equal(raw(mc.fixture_path),oldMUFixture);
 const oldSection=JSON.parse(oldMU).sections.find(s=>s.id===mc.section),newSection=JSON.parse(newMU).sections.find(s=>s.id===mc.section);
 assert.equal(newSection.paragraphs[1],mc.insert+oldSection.paragraphs[1]);assert(oldSection.paragraphs[3].endsWith(mc.delete));assert.equal(newSection.paragraphs[3],oldSection.paragraphs[3].slice(0,-mc.delete.length));
 assert.deepEqual(newSection.source_keys,[...oldSection.source_keys,mc.source_id]);
 const oldSources=JSON.parse(oldMU).sources,newSources=JSON.parse(newMU).sources;
 assert.equal(newSources.length,oldSources.length);assert.equal(newSources.length,66);
 assert.deepEqual(newSources,oldSources.map(s=>s.id===mc.source_id?{...s,access:mc.source_after}:s));
 const palmEntry=entries.find(e=>e.pr===936);
 assert.equal(blob(git('show',f.approved_103.sha+':'+palmEntry.path)),palmEntry.after);
 return true;
}
function scopeFor(pr,changed){
 assertJoint();assert.deepEqual(changed.slice().sort(),paths,'complete joint scope must precede old group comparison');
 const own=entries.filter(e=>e.pr===pr).map(e=>e.path);if(pr===936)own.push(cat);
 assert(own.length);return changed.filter(p=>own.includes(p));
}
function catalogBeforeTin(text){
 assertJoint();const e=entries.find(e=>e.path===cat);assert.equal(blob(text),e.after);
 const before=git('show',f.base+':'+cat);assert.equal(blob(before),e.before);
 assert.equal(fmt(require('./sierra_palm_release_expectations.cjs').restoreCatalog(require('./straits_tin_release_expectations.cjs').restoreCatalog(JSON.parse(text)))),before);
 return before;
}

// The original scope test can still see every earlier route append. Remove
// only a pure second-round editorial leaf/path when its original comparison
// revision already contains the EXACT pre-edit article.
function stripEditorialScope(changed,baseline){
 const editorial=entries.filter(e=>e.pr!==934&&changed.includes(e.path));
 if(!editorial.length)return;
 assertJoint();
 for(const e of editorial){
  if(cp.spawnSync('git',['cat-file','-e',baseline+':'+e.path]).status!==0)continue;
  const before=git('show',baseline+':'+e.path);
  if(blob(before)!==e.before)continue;
  assert.equal(changed.filter(p=>p===e.path).length,1);
  assert.equal(restoreEditorialRaw(e.path,before,raw(e.path)),before);
  changed.splice(changed.indexOf(e.path),1);
 }
}
function restoreEditorialRaw(path,oldRaw,actualRaw){
 const e=entries.find(x=>x.path===path&&x.pr!==934);
 if(!e||oldRaw===actualRaw||blob(actualRaw)!==e.after)return actualRaw;
 assert.equal(blob(raw(path)),e.after,path+' exact live approved editorial bytes');
 const before=git('show',f.base+':'+path);assert.equal(blob(before),e.before);
 // Independently verify the exact reviewed inverse, not just a path allowlist.
 const d=JSON.parse(actualRaw);
 const inverse={
  927:()=>require('./ceylon_island_markets_release_expectations.cjs').restoreEditorial(d,true),
  929:()=>require('./editor133_mauritius_prose_expectations.cjs').restoreArticle(d),
  930:()=>require('./phosphate_reader_round2_expectations.cjs').restoreArticle(d),
  933:()=>require('./east_africa_trade_release_expectations.cjs').restoreEditorial(d,true),
  928:()=>require('./burma_rice_reader_copy_expectations.cjs').restoreArticle(d),
  931:()=>require('./newfoundland_round2_expectations.cjs').restoreArticle(d),
  932:()=>require('./editor133_gambia_prose_expectations.cjs').restoreArticle(d),
  936:()=>require('./sierra_palm_release_expectations.cjs').restoreArticle(d),
  926:()=>require('./editor131_t17_copy_expectations.cjs').restore(d)
 }[e.pr];
 assert(inverse);const restored=fmt(inverse());assert.equal(restored,before,path+' exact reviewed editorial inverse');return restored;
}

module.exports={f,entries,assertJoint,scopeFor,catalogBeforeTin,stripEditorialScope,restoreEditorialRaw};
if(require.main===module){assertJoint();console.log('PASS exact joint fixed ten PRs / eleven articles / 107 routes / 311 sources, all old objects and production scope');}
