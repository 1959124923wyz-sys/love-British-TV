'use strict';
// Exact owner-authorized LR10 append, not a general exemption from legacy assertions.
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto');
const root=path.resolve(__dirname,'..');
const read=p=>fs.readFileSync(path.join(root,p),'utf8');
const hash=s=>crypto.createHash('sha1').update('blob '+Buffer.byteLength(s)+'\0').update(s).digest('hex');
const json=x=>JSON.stringify(x,null,2)+'\n';
const target='data/stories/serial/e6-t07-leeward-kalinago-colonial-wars.json';
const catalogPath='data/long-running-routes.json';
function evidence(){
 const raw=read('.github/qa/editor114-lr10-production-evidence.json');
 assert.equal(hash(raw),'482d75b123b387998919c4fc4c82a767cb6ca214','fixed LR10 evidence and authorization record');
 return JSON.parse(raw);
}
function restoreCatalog(doc){
 if(!doc.routes.some(r=>r.id==='LR10'))return doc;
 const e=evidence(),old=structuredClone(doc);
 assert.deepEqual(old.routes.pop(),{...e.route,publication_review:'approved'},'only exact LR10 route append');
 assert.deepEqual(old.sources.splice(-e.sources.length),e.sources,'only exact LR10 source append');
 assert.equal(hash(json(old)),'6cdaaa958b6bd25bacaec0a2b869fe9827d7b78a','all pre-LR10 catalog objects unchanged');
 return old;
}
function restoreArticle(article){
 const live=JSON.parse(read(catalogPath));
 const present=live.routes.some(r=>r.id==='LR10');
 const hasClaim=article.topic_source_claims.some(c=>c.claim_id==='EDITOR104-LR10-FOLLOWUP');
 assert.equal(hasClaim,present,'LR10 route and article claim must be published together');
 if(!present)return article;
 restoreCatalog(live);
 const d=evidence().delta,old=structuredClone(article),s=old.sections.find(s=>s.id===d.section_id);
 assert(s,'original section');
 assert.deepEqual(s.paragraphs.splice(-d.append_paragraphs.length),d.append_paragraphs,'exact LR10 paragraphs');
 assert.deepEqual(s.source_keys.splice(-d.append_source_keys.length),d.append_source_keys,'exact LR10 section sources');
 assert.deepEqual(old.sources.splice(-d.append_sources.length),d.append_sources,'exact LR10 article sources');
 assert.deepEqual(old.topic_source_claims.pop(),{...d.append_claim,publication_approval:true},'exact LR10 authorized claim');
 assert.equal(hash(json(old)),'62e62bda0ddd5614c6e346bb6ae9a6f62dbcfcce','all original story fields unchanged');
 return old;
}
if(require.main===module){
 const a=JSON.parse(read(target)),d=JSON.parse(read(catalogPath));restoreArticle(a);restoreCatalog(d);
 const cases=[
  x=>{const s=x.sections.find(s=>s.id==='law-and-resistance');s.paragraphs[s.paragraphs.length-1]+='UNREVIEWED';},
  x=>{x.sections[0].paragraphs[0]+='UNREVIEWED';},
  x=>{x.topic_source_claims.at(-1).publication_approval=false;},
  x=>{x.sources.at(-1).url='https://example.invalid';},
  x=>{x.sections.find(s=>s.id==='law-and-resistance').source_keys.pop();}
 ];
 // Explicit negative controls, no old data bypass.
 for(const mutate of cases){const bad=JSON.parse(read(target));mutate(bad);assert.throws(()=>restoreArticle(bad));}
 for(const mutate of [x=>x.routes.at(-1).valid_years.push(1765),x=>x.routes[0].note+='UNREVIEWED',x=>x.sources.pop(),x=>x.routes.push({...x.routes.at(-1),id:'LR11'})]){
  const bad=JSON.parse(read(catalogPath));mutate(bad);assert.throws(()=>restoreCatalog(bad));
 }
 console.log('PASS exact LR10 compatibility; 9 mutation negatives');
}
module.exports={target,restoreArticle,restoreCatalog};
