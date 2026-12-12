'use strict';
const assert=require('node:assert/strict'),fs=require('node:fs'),cp=require('node:child_process'),vm=require('node:vm');
const h=require('../../scripts/jamaica_sugar_release_expectations.cjs'),c=require('../../js/long-route-contract.js'),f=h.f,get=p=>JSON.parse(fs.readFileSync(p,'utf8')),d=require('../../scripts/zanzibar_release_expectations.cjs').restoreCatalog(get(f.catalog_path)),a=require('../../scripts/new_england_caribbean_release_expectations.cjs').restoreArticle(get(f.article_path));
assert(h.assertCurrentIncrement());

// Final copy review: against the last fully green production candidate, only these four note leaves may change.
const copyBase='7509cc0a1e1ff940a9617dbf37c8a56498c98ada',prior=p=>JSON.parse(cp.execFileSync('git',['show',copyBase+':'+p],{encoding:'utf8',maxBuffer:32*1024*1024}));
const copyIds=['LR143-JAMAICA-BRISTOL','LR143-JAMAICA-LONDON','LR143-JAMAICA-LIVERPOOL','LR143-JAMAICA-GLASGOW'];
for(const p of [f.catalog_path,'.github/qa/editor146-jamaica-sugar-evidence.json']){
 const original=prior(p);
 for(const id of copyIds){
  const r=original.routes.find(q=>q.id===id),suffix=' 账中所列为选定个船或庄园糖货记录。';
  assert(r.note.endsWith(suffix));r.note=r.note.slice(0,-suffix.length);
  if(id==='LR143-JAMAICA-LONDON'){const clause='1790年同页Hampden的80 puncheons为朗姆酒。';assert(r.note.includes(clause));r.note=r.note.replace(clause,'');}
 }
 assert.deepEqual(p===f.catalog_path?d:get(p),original,p+' only four exact note leaves changed');
}
assert.deepEqual(a,prior(f.article_path),'entire Jamaica article and archival citations unchanged');
console.log('PASS exact final copy delta: only four Jamaica route notes, original article and evidence fields unchanged');

assert.deepEqual(h.routes.map(r=>r.valid_years),[[1754,1788,1789],[1754,1788,1789,1790],[1754,1790],[1788,1789,1790]]);
assert.equal(h.routes.reduce((n,r)=>n+r.annual_records.length,0),12);
for(const r of h.routes){assert.equal(r.story_links.length,1);assert.equal(r.story_links[0].story_id,'E6-T08');assert.equal(r.story_links[0].section_id,'law-1696');for(const mut of [q=>q.valid_years.push(1791),q=>q.annual_records[0].value++,q=>q.segments[0][1][0]+=.1,q=>q.story_links.pop(),q=>q.publication_review='research_only']){const bad=structuredClone(d);mut(bad.routes.find(q=>q.id===r.id));assert.throws(()=>h.restoreCatalog(bad));}}
for(const mut of [x=>x.routes.pop(),x=>x.sources.pop(),x=>x.routes.push(x.routes.at(-1))]){const bad=structuredClone(d);mut(bad);assert.throws(()=>h.restoreCatalog(bad));}
for(const mut of [x=>x.sections.find(s=>s.id===f.section_id).paragraphs.pop(),x=>x.sections.find(s=>s.id===f.section_id).source_keys.pop(),x=>x.sources.pop(),x=>x.topic_source_claims.pop(),x=>x.topic_source_claims.at(-1).publication_approval=false]){const bad=structuredClone(a);mut(bad);assert.throws(()=>h.restoreArticle(bad));}
const t=fs.readFileSync('app.js','utf8'),selector=t.slice(t.indexOf('function publicMapRoutesAtYear('),t.indexOf('function routeAuditCatalog(')),legacy={id:'legacy',year:1497,coords:[[0,0],[1,1]]};
const select=vm.runInNewContext(selector+'\npublicMapRoutesAtYear',{longRoutes:d.routes,window:{AtlasLongRoutes:c},drakeCircumnavigation:null,seventeenthRoutesForWindow:()=>[legacy],occurredByYear:(r,y)=>r.year<=y});
for(const mode of ['year','rolling4','decade'])for(let y=1497;y<=1999;y++)assert.deepEqual(Array.from(select(y,{routes:[legacy]},mode),q=>q.id),['legacy',...d.routes.filter(q=>q.valid_years.includes(y)).map(q=>q.id)]);
assert.deepEqual(require('../../scripts/ryan_markets_release_expectations.cjs').checkedScopePaths(cp.execFileSync('git',['diff','--name-only',f.baseline,'HEAD','--','data','app.js','index.html','css','js'],{encoding:'utf8'}).trim().split('\n').sort(),f.baseline),[f.catalog_path,f.article_path,...require('../../scripts/zanzibar_release_expectations.cjs').scopePaths()].sort());
c.validate(d);c.verifySections(d,async p=>({ok:true,json:async()=>get(p)})).then(()=>console.log('PASS Jamaica production exact 51 old routes + 217 old sources, 12 direction-year records, original article, 1509 calendar checks and 28 mutation negatives')).catch(e=>{console.error(e);process.exitCode=1;});
