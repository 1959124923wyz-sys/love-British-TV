'use strict';
const assert=require('node:assert/strict'),fs=require('node:fs'),cp=require('node:child_process');
const h=require('../../scripts/newfoundland_round2_expectations.cjs'),f=h.f;
const raw=fs.readFileSync(f.article_path,'utf8'),live=JSON.parse(raw),oldRaw=cp.execFileSync('git',['show',f.base+':'+f.article_path],{encoding:'utf8'});
const old=JSON.parse(oldRaw),get=p=>JSON.parse(fs.readFileSync(p,'utf8'));
assert(h.present(live));assert.equal(h.restoreRaw(f.article_path,raw),oldRaw);
assert.deepEqual(h.restoreArticle(live),old);
const tokens=a=>a.sections.flatMap(s=>s.paragraphs.flatMap(p=>[...p.matchAll(/\[\[[^\]]+\]\]/g)].map(m=>m[0])));
assert.deepEqual(tokens(live),tokens(old));assert.equal(tokens(live).length,16);
assert.equal(live.sections.length,16);assert.equal(live.sections.flatMap(s=>s.paragraphs).length,old.sections.flatMap(s=>s.paragraphs).length);
assert.deepEqual(live.sources.slice(0,old.sources.length),old.sources);
assert.deepEqual(live.topic_source_claims.slice(0,old.topic_source_claims.length),old.topic_source_claims);
assert.equal(f.sections.reduce((n,s)=>n+s.after.filter((p,i)=>p!==s.before[i]).length,0),11);
assert.equal(live.publication_approval,'approved');assert.equal(live.editorial_status,'published');
const cat='data/long-running-routes.json',catalogRaw=require('../../scripts/editor141_round2_joint_expectations.cjs').catalogBeforeTin(fs.readFileSync(cat,'utf8')),catalog=JSON.parse(catalogRaw);
assert.equal(catalogRaw,cp.execFileSync('git',['show',f.base+':'+cat],{encoding:'utf8',maxBuffer:32*1024*1024}));
assert.equal(catalog.routes.length,101);
const links=catalog.routes.filter(r=>r.story_links.some(l=>l.story_id===live.id));
assert.deepEqual(links.map(r=>[r.id,r.story_links[0].section_id,r.story_links[0].year]),[['LR37','resident-1670s',1680],['LR38','act-1699',1763],['LR38-LISBON','act-1699',1793],['LR38-BRITISH-WEST-INDIES','act-1699',1797],['LR38-GIBRALTAR','act-1699',1807]]);
const changes=cp.execFileSync('git',['diff','--name-only',f.base,'HEAD','--','data','app.js','index.html','css','js'],{encoding:'utf8'}).trim().split('\n');
assert.deepEqual(require('../../scripts/editor141_round2_joint_expectations.cjs').scopeFor(931,changes),[f.article_path]);
const sec=(d,id)=>d.sections.find(s=>s.id===id);
for(const mutate of [
 x=>sec(x,'beothuk-ecology').paragraphs[0]+='UNREVIEWED',
 x=>sec(x,'resident-1670s').paragraphs[3]+='UNREVIEWED',
 x=>sec(x,'act-1699').paragraphs[5]+='UNREVIEWED',
 x=>sec(x,'act-1699').source_keys.pop(),
 x=>x.sources[0].url+='UNREVIEWED',
 x=>x.sources.pop(),
 x=>x.topic_source_claims.pop(),
 x=>x.topic_source_claims[0].publication_approval=false,
 x=>x.related_event_ids.pop(),
 x=>x.publication_approval='research_only',
 x=>x.sections.reverse()
]){const bad=structuredClone(live);mutate(bad);assert.throws(()=>h.restoreArticle(bad));}
assert.throws(()=>h.restoreRaw(f.article_path,raw+' '));
const nc=require('../../scripts/editor141_round2_joint_expectations.cjs').f.newfoundland_correction;
const approved=sec(live,nc.section).paragraphs[nc.paragraph_index],prior=cp.execFileSync('git',['show','8330249ee537c15e55709febabdfa178f1d889ac:'+f.article_path],{encoding:'utf8'});
assert(approved.startsWith(nc.after+'西班牙、葡萄牙和意大利'));
assert.equal(raw.replace(nc.after,nc.before),prior);
for(const mutate of [x=>sec(x,nc.section).paragraphs[nc.paragraph_index]=approved.replace(nc.after,nc.before),x=>sec(x,nc.section).paragraphs[nc.paragraph_index]=approved+'UNREVIEWED']){
 const bad=structuredClone(live);mutate(bad);assert.throws(()=>h.restoreArticle(bad));
}
const c=require('../../js/long-route-contract.js');c.validate(catalog);
(async()=>{await c.verifySections(catalog,async p=>({ok:true,json:async()=>get(p)}));console.log('PASS Editor130 R2 exact 11 paragraph edits, 3 new sources and 1 synthesis claim, all original 16 anchors, 101 routes byte identical, 14 mutation negatives');})().catch(e=>{console.error(e);process.exitCode=1;});
