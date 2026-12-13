'use strict';
// Only reviewed, already published leaf edits from #865 and #862.
// The original per-batch baseline is never replaced by a later tree.
const assert=require('node:assert/strict'),cp=require('node:child_process'),fs=require('node:fs');
const git=(...args)=>cp.execFileSync('git',args,{encoding:'utf8',maxBuffer:32*1024*1024});
const merges=[
 ['c875028a1b2447b3b9c614d28c36cb129874a095','9820f5e91b79411517f3a84370f293d1d09073cf'],
 ['9820f5e91b79411517f3a84370f293d1d09073cf','034a56e0e5bbf421ff77403a67cfc5e93f5a6fe6']
];
const isData=p=>/^data\/(?:atlas-\d{4}-\d{4}|stories\/serial\/[^/]+)\.json$/.test(p);
const releases=merges.filter(([,to])=>cp.spawnSync('git',['merge-base','--is-ancestor',to,'HEAD']).status===0)
 .map(([from,to])=>({from,to,paths:new Set(git('diff','--name-only',from,to,'--','data').trim().split('\n'))}));
const allowed=loc=>/^(?:events\.\d+\.(?:name|description|short_description|date_label)|sources\.\d+\.(?:label|title|publisher)|title|subtitle|lead|sections\.\d+\.(?:heading|paragraphs\.\d+)|geography_guide\.(?:summary|places\.\d+\.(?:label|note)))$/.test(loc.join('.'));
const anchors=s=>s.match(/\[\[[^|\]]+(?=\||\]\])/g)||[];
function changes(a,b,loc=[],out=[]){
 if(Object.is(a,b))return out;
 if(a&&b&&typeof a==='object'&&typeof b==='object'){
  assert.equal(Array.isArray(a),Array.isArray(b),loc.join('.'));
  assert.deepEqual(Object.keys(a),Object.keys(b),'Published structure changed '+loc.join('.'));
  for(const k of Object.keys(a))changes(a[k],b[k],[...loc,k],out);
 }else{
  assert.equal(typeof a,'string',loc.join('.'));assert.equal(typeof b,'string',loc.join('.'));
  assert(allowed(loc),'Non-reader field in approved diff: '+loc.join('.'));
  assert.deepEqual(anchors(a),anchors(b),'Event links changed: '+loc.join('.'));
  out.push({loc,before:a,after:b});
 }
 return out;
}
const cache=new Map();
function edits(path){
 if(!isData(path))return [];
 if(!cache.has(path)){
  const rows=[];
  for(const {from,to,paths} of releases){
   if(!paths.has(path))continue;
   const before=JSON.parse(git('show',from+':'+path)),after=JSON.parse(git('show',to+':'+path));
   for(const row of changes(before,after))rows.push({...row,from,to});
  }
  cache.set(path,rows);
 }
 return cache.get(path);
}
function expectedData(path,oldRaw){
 const expected=JSON.parse(oldRaw);
 for(const {loc,before,after} of edits(path)){
  const obj=loc.slice(0,-1).reduce((v,k)=>v[k],expected),key=loc.at(-1);
  assert(obj[key]===before||obj[key]===after,path+' unexpected original value '+loc.join('.'));
  obj[key]=after;
 }
 return expected;
}
function assertPublishedCopy(path,oldRaw,actualRaw){
 const riceReader=require('./burma_rice_reader_copy_expectations.cjs');if(path===riceReader.f.path&&oldRaw!==actualRaw)actualRaw=riceReader.restoreRaw(actualRaw);
 const nf=require('./newfoundland_round2_expectations.cjs');if(path===nf.f.article_path&&!nf.present(JSON.parse(oldRaw)))actualRaw=nf.restoreRaw(path,actualRaw);
 const gambiaProse=require('./editor133_gambia_prose_expectations.cjs');if(path===gambiaProse.f.path&&oldRaw!==actualRaw)actualRaw=JSON.stringify(gambiaProse.restoreArticle(JSON.parse(actualRaw)),null,2)+'\n';
 actualRaw=require('./editor141_round2_joint_expectations.cjs').restoreEditorialRaw(path,oldRaw,actualRaw);
 const tin=require('./straits_tin_release_expectations.cjs');if(path===tin.f.article_file&&!JSON.parse(oldRaw).topic_source_claims.some(c=>tin.f.claims.some(q=>q.claim_id===c.claim_id))&&JSON.parse(actualRaw).topic_source_claims.some(c=>tin.f.claims.some(q=>q.claim_id===c.claim_id))){tin.assertCurrentIncrement();actualRaw=JSON.stringify(tin.restoreArticle(JSON.parse(actualRaw)),null,2)+'\n';}
 const sp=require('./sierra_palm_release_expectations.cjs');if(path===sp.f.article_file&&!JSON.parse(oldRaw).topic_source_claims.some(c=>sp.f.claims.some(q=>q.claim_id===c.claim_id))&&JSON.parse(actualRaw).topic_source_claims.some(c=>sp.f.claims.some(q=>q.claim_id===c.claim_id))){sp.assertCurrentIncrement();actualRaw=JSON.stringify(sp.restoreArticle(JSON.parse(actualRaw)),null,2)+'\n';}
 const ind=require('./lr26_indigo_release_expectations.cjs');if(path===ind.f.article_file&&!JSON.parse(oldRaw).topic_source_claims.some(c=>ind.f.claims.some(q=>q.claim_id===c.claim_id))&&JSON.parse(actualRaw).topic_source_claims.some(c=>ind.f.claims.some(q=>q.claim_id===c.claim_id))){ind.assertCurrentIncrement();actualRaw=JSON.stringify(ind.restoreArticle(JSON.parse(actualRaw)),null,2)+'\n';}
 const ne=require('./new_england_caribbean_release_expectations.cjs'),nt=ne.f.articles.find(t=>t.path===path);if(nt&&!JSON.parse(oldRaw).topic_source_claims.some(c=>nt.claims.some(q=>q.claim_id===c.claim_id))&&JSON.parse(actualRaw).topic_source_claims.some(c=>nt.claims.some(q=>q.claim_id===c.claim_id))){ne.assertCurrentIncrement();actualRaw=JSON.stringify(ne.restoreArticle(JSON.parse(actualRaw)),null,2)+'\n';}
 const au=require('./australia_phosphate_release_expectations.cjs'),at=au.f.articles.find(t=>t.path===path);if(at&&!JSON.parse(oldRaw).topic_source_claims.some(c=>at.claims.some(q=>q.claim_id===c.claim_id))&&JSON.parse(actualRaw).topic_source_claims.some(c=>at.claims.some(q=>q.claim_id===c.claim_id))){au.assertCurrentIncrement();actualRaw=JSON.stringify(au.restoreArticle(JSON.parse(actualRaw)),null,2)+'\n';}
 const second=require('./burma_rice_second_release_expectations.cjs');if(path===second.f.article_path&&!JSON.parse(oldRaw).topic_source_claims.some(c=>second.f.claims.some(q=>q.claim_id===c.claim_id))&&JSON.parse(actualRaw).topic_source_claims.some(c=>second.f.claims.some(q=>q.claim_id===c.claim_id))){actualRaw=JSON.stringify(second.restoreArticle(JSON.parse(actualRaw)),null,2)+'\n';}
 actualRaw=require('./editor148_published_legacy_deltas.cjs').restore(path,oldRaw,actualRaw);
 const burma=require('./burma_rice_release_expectations.cjs');if(path===burma.f.article_path&&!JSON.parse(oldRaw).topic_source_claims.some(c=>burma.f.claims.some(q=>q.claim_id===c.claim_id))&&JSON.parse(actualRaw).topic_source_claims.some(c=>burma.f.claims.some(q=>q.claim_id===c.claim_id))){actualRaw=JSON.stringify(burma.restoreArticle(JSON.parse(actualRaw)),null,2)+'\n';}
 const ryan=require('./ryan_markets_release_expectations.cjs');if(path===ryan.f.article_path&&!JSON.parse(oldRaw).topic_source_claims.some(c=>c.claim_id===ryan.f.claims[0].claim_id)&&JSON.parse(actualRaw).topic_source_claims.some(c=>c.claim_id===ryan.f.claims[0].claim_id)){actualRaw=JSON.stringify(ryan.restoreArticle(JSON.parse(actualRaw)),null,2)+'\n';}
 const hbc=require('./hbc_fur_release_expectations.cjs');if(path===hbc.f.article_path&&!JSON.parse(oldRaw).topic_source_claims.some(c=>hbc.f.claims.some(q=>q.claim_id===c.claim_id))&&JSON.parse(actualRaw).topic_source_claims.some(c=>hbc.f.claims.some(q=>q.claim_id===c.claim_id))){hbc.assertCurrentIncrement();actualRaw=JSON.stringify(hbc.restoreArticle(JSON.parse(actualRaw)),null,2)+'\n';}
 const jute=require('./bengal_jute_release_expectations.cjs');if(path===jute.f.article_path&&!JSON.parse(oldRaw).topic_source_claims.some(c=>jute.f.claims.some(q=>q.claim_id===c.claim_id))&&JSON.parse(actualRaw).topic_source_claims.some(c=>jute.f.claims.some(q=>q.claim_id===c.claim_id))){jute.assertCurrentIncrement();actualRaw=JSON.stringify(jute.restoreArticle(JSON.parse(actualRaw)),null,2)+'\n';}
 const cotton=require('./bombay_cotton_release_expectations.cjs');if(path===cotton.f.article_path&&!JSON.parse(oldRaw).topic_source_claims.some(c=>cotton.f.claims.some(q=>q.claim_id===c.claim_id))&&JSON.parse(actualRaw).topic_source_claims.some(c=>cotton.f.claims.some(q=>q.claim_id===c.claim_id))){cotton.assertCurrentIncrement();actualRaw=JSON.stringify(cotton.restoreArticle(JSON.parse(actualRaw)),null,2)+'\n';}
 const palm=require('./nigeria_palm_release_expectations.cjs');if(path===palm.f.article_path&&!JSON.parse(oldRaw).topic_source_claims.some(c=>palm.f.claims.some(q=>q.claim_id===c.claim_id))&&JSON.parse(actualRaw).topic_source_claims.some(c=>palm.f.claims.some(q=>q.claim_id===c.claim_id))){palm.assertCurrentIncrement();actualRaw=JSON.stringify(palm.restoreArticle(JSON.parse(actualRaw)),null,2)+'\n';}
 const jm=require('./jamaica_sugar_release_expectations.cjs');if(path===jm.f.article_path&&!JSON.parse(oldRaw).topic_source_claims.some(c=>c.claim_id===jm.claim.claim_id)&&JSON.parse(actualRaw).topic_source_claims.some(c=>c.claim_id===jm.claim.claim_id)){actualRaw=JSON.stringify(jm.restoreArticle(JSON.parse(actualRaw)),null,2)+'\n';}
 const bb=require('./barbados_sugar_release_expectations.cjs');if(path===bb.f.article_file&&!JSON.parse(oldRaw).topic_source_claims.some(c=>c.claim_id===bb.f.claim.claim_id)&&JSON.parse(actualRaw).topic_source_claims.some(c=>c.claim_id===bb.f.claim.claim_id)){actualRaw=JSON.stringify(bb.restoreArticle(JSON.parse(actualRaw)),null,2)+'\n';}
 const gambia=require('./gambia_release_expectations.cjs');if(path===gambia.f.article_file&&!JSON.parse(oldRaw).topic_source_claims.some(c=>gambia.f.claims.some(q=>q.claim_id===c.claim_id))&&JSON.parse(actualRaw).topic_source_claims.some(c=>gambia.f.claims.some(q=>q.claim_id===c.claim_id))){gambia.assertCurrentIncrement();actualRaw=JSON.stringify(gambia.restoreArticle(JSON.parse(actualRaw)),null,2)+'\n';}
 const malaya=require('./malaya_release_expectations.cjs');if(path===malaya.f.article_file&&!JSON.parse(oldRaw).topic_source_claims.some(c=>malaya.f.claims.some(q=>q.claim_id===c.claim_id))&&JSON.parse(actualRaw).topic_source_claims.some(c=>malaya.f.claims.some(q=>q.claim_id===c.claim_id))){malaya.assertCurrentIncrement();actualRaw=JSON.stringify(malaya.restoreArticle(JSON.parse(actualRaw)),null,2)+'\n';}
 const cocoa=require('./gold_coast_cocoa_release_expectations.cjs');if(path===cocoa.f.article_file&&!JSON.parse(oldRaw).topic_source_claims.some(c=>cocoa.f.claims.some(q=>q.claim_id===c.claim_id))&&JSON.parse(actualRaw).topic_source_claims.some(c=>cocoa.f.claims.some(q=>q.claim_id===c.claim_id))){cocoa.assertCurrentIncrement();actualRaw=JSON.stringify(cocoa.restoreArticle(JSON.parse(actualRaw)),null,2)+'\n';}
 const south=require('./south_phosphate_release_expectations.cjs'),st=south.f.articles.find(t=>t.path===path);if(st&&!JSON.parse(oldRaw).topic_source_claims.some(c=>st.claims.some(q=>q.claim_id===c.claim_id))&&JSON.parse(actualRaw).topic_source_claims.some(c=>st.claims.some(q=>q.claim_id===c.claim_id))){south.assertCurrentIncrement();actualRaw=JSON.stringify(south.restoreArticle(JSON.parse(actualRaw)),null,2)+'\n';}
 const ban=require('./banaba_release_expectations.cjs');if(path===ban.f.article_file&&!JSON.parse(oldRaw).topic_source_claims.some(c=>ban.f.claims.some(q=>q.claim_id===c.claim_id))&&JSON.parse(actualRaw).topic_source_claims.some(c=>ban.f.claims.some(q=>q.claim_id===c.claim_id))){ban.assertCurrentIncrement();actualRaw=JSON.stringify(ban.restoreArticle(JSON.parse(actualRaw)),null,2)+'\n';}
 const nau=require('./nauru_release_expectations.cjs');if(path===nau.f.article_file&&!JSON.parse(oldRaw).topic_source_claims.some(c=>nau.f.claims.some(q=>q.claim_id===c.claim_id))&&JSON.parse(actualRaw).topic_source_claims.some(c=>nau.f.claims.some(q=>q.claim_id===c.claim_id))){nau.assertCurrentIncrement();actualRaw=JSON.stringify(nau.restoreArticle(JSON.parse(actualRaw)),null,2)+'\n';}
 const rio=require('./rio_release_expectations.cjs');if(path===rio.f.article_file&&JSON.parse(actualRaw).topic_source_claims.some(c=>rio.f.claims.some(q=>q.claim_id===c.claim_id))){actualRaw=JSON.stringify(rio.restoreArticle(JSON.parse(actualRaw)),null,2)+'\n';}
 const mu=require('./mauritius_release_expectations.cjs');if(path===mu.f.article_file&&JSON.parse(actualRaw).topic_source_claims.some(c=>c.claim_id===mu.f.claims[0].claim_id)){mu.assertCurrentIncrement();actualRaw=JSON.stringify(mu.restoreArticle(JSON.parse(actualRaw)),null,2)+'\n';}
 const rows=edits(path);
 // #873/#874 are already on the fixed production base; #875 is the inherited
 // LR40 candidate. Validate the entire registered catalog and article first,
 // then reverse ONLY complete registered increments absent from this old snapshot.
 // Original copy leaf assertions and all other fields remain exact.
 if(/^data\/stories\/serial\//.test(path)&&cp.spawnSync('git',['merge-base','--is-ancestor','60424302b9cfe0e13958344cdef35780721a9705','HEAD']).status===0){
  const h=require('./lr10_release_expectations.cjs');
  const {all,ids}=h.registry();
  const increments=all.filter(x=>x.delta.article_file===path&&ids.includes(x.route.id));
  if(increments.length){
   const expected=expectedData(path,oldRaw),actual=JSON.parse(actualRaw);
   h.restoreArticle(actual);
   let restored=actual;
   const lisbon=require('./lisbon_release_expectations.cjs');
   if(path===lisbon.delta.article_file&&!expected.topic_source_claims.some(c=>c.claim_id===lisbon.delta.append_claim.claim_id)) restored=lisbon.restoreArticle(restored);
   const lr38=require('./lr38_release_expectations.cjs');
   if(path===lr38.delta.article_file&&!expected.topic_source_claims.some(c=>c.claim_id===lr38.delta.append_claim.claim_id)){
    restored=lr38.restoreArticle(restored);
    console.log('EXACT APPROVED ARTICLE ADDITION',path,'LR38');
   }
   for(const {route,delta} of increments){
    if(!expected.topic_source_claims.some(c=>c.claim_id===delta.append_claim.claim_id)){
     restored=h.removeArticleDelta(restored,delta);
     console.log('EXACT APPROVED ARTICLE ADDITION',path,route.id);
    }
   }
   assert.deepEqual(restored,expected,path+' exact published/candidate route increments; every other field preserved');
   return;
  }
 }
 if(!rows.length){assert.equal(actualRaw,oldRaw,path);return;}
 assert.deepEqual(JSON.parse(actualRaw),expectedData(path,oldRaw),path+' only #865/#862 exact reader leaf edits allowed');
 console.log('APPROVED COPY',path,rows.length,'exact fields; all remaining fields preserved');
}
if(require.main===module){
 const path='data/atlas-1610-1619.json';
 const oldRaw=git('show',merges[1][0]+':'+path);
 const candidate=fs.readFileSync(path,'utf8');
 assert(edits(path).length>0);
 assertPublishedCopy(path,oldRaw,candidate);
 const row=edits(path)[0];
 const bad=JSON.parse(candidate);const parent=row.loc.slice(0,-1).reduce((v,k)=>v[k],bad);parent[row.loc.at(-1)]+='UNREVIEWED';
 assert.throws(()=>assertPublishedCopy(path,oldRaw,JSON.stringify(bad)));
 for(const mutate of [d=>d.events[0].lat=999,d=>d.events[0].source_ids.push('UNREVIEWED'),d=>d.events[0].id='UNREVIEWED',d=>d.publication={approved:false},d=>d.routes.push({id:'UNREVIEWED'})]){
  const wrong=JSON.parse(candidate);mutate(wrong);assert.throws(()=>assertPublishedCopy(path,oldRaw,JSON.stringify(wrong)));
 }
 console.log('PASS exact copy, unreviewed text, geography, source, event, publication and route negative controls');
}
module.exports={assertPublishedCopy,edits,expectedData};
