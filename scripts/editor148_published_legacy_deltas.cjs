'use strict';
// Reverse only fixed, independently published changes when comparing older route-batch freezes.
const assert=require('node:assert/strict'),cp=require('node:child_process'),fs=require('node:fs'),crypto=require('node:crypto');
const prefix='data/stories/serial/';
const git=(...args)=>cp.execFileSync('git',args,{encoding:'utf8',maxBuffer:32*1024*1024});
const hash=raw=>crypto.createHash('sha1').update('blob '+Buffer.byteLength(raw)+'\0').update(raw).digest('hex');
const fmt=x=>JSON.stringify(x,null,2)+'\n';
const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
const ancestor=sha=>cp.spawnSync('git',['merge-base','--is-ancestor',sha,'HEAD']).status===0;
const pre907='28b9a74e06c9637c692b697addbd42efbc136bbe',post907='54c9edaae8ae3891ba5348a51bb1d0cf2ea0a8e1';
const specs={
 'index.json':['41cb238c181f4c107325b85432ff0eb27d8ae42f','264f248a4f2b8b6b09decf41f7f7187f99c30feb'],
 'chronology-1930-1939.json':['f3dd5c3514a7db6e30a08490f855191148ac71ee','29dc3323626b3e195fb2b8903ef0f6aaf3887a9a'],
 'chronology-1940-1949.json':['ed34c134ed915be589de0da57902adedbdf87f03','79feeaa23ba6fce43622d5c95806c16d1e502513'],
 'chronology-1950-1959.json':['c3ffe9dd36ea801c9847610c7409a79a6d9fe70a','c5093169c460c02aff2d74f51e692e1def0d17b1'],
 'chronology-1960-1969.json':['a26ed1f8c7cb09fb5ae658483156178356b68034','2acc4bc38ae587a8641e5fb1718c852a884e2619'],
 'e20-t048-zanzibar-clove-docks-protectorate-1900-1964.json':['e4235e6e0f44039c52bef8436819ebdb15ac4b71','7cb65e00b49cb596e8162f84c254bf90886a342a']
};
const record=(list,key,id)=>{const hits=list.filter(x=>x[key]===id);assert.equal(hits.length,1,id);return hits[0];};
function reverseRecord(a,b,c,list,key,id,fields){
 const old=record(b[list],key,id),published=record(c[list],key,id),live=record(a[list],key,id);
 const delta=[...new Set([...Object.keys(old),...Object.keys(published)])].filter(k=>!eq(old[k],published[k]));
 assert.deepEqual(delta.sort(),[...fields].sort(),id+' exact approved field set');
 assert.deepEqual(live,published,id+' exact approved record');
 const out={...live};
 for(const k of fields)if(Object.hasOwn(old,k))out[k]=structuredClone(old[k]);else delete out[k];
 assert.deepEqual(out,old,id+' exact restored record');
 a[list][a[list].indexOf(live)]=Object.fromEntries(Object.keys(old).map(k=>[k,out[k]]));
}
function removeAdded(a,b,c,list,id){
 assert(!b[list].some(x=>x.id===id),id+' absent before release');
 const published=record(c[list],'id',id),live=record(a[list],'id',id);
 assert.deepEqual(live,published,id+' exact approved addition');
 a[list].splice(a[list].indexOf(live),1);
}
function restore907(path,oldRaw,actualRaw){
 if(!path.startsWith(prefix))return actualRaw;
 const name=path.slice(prefix.length),spec=specs[name];
 if(!spec||!ancestor(post907))return actualRaw;
 const beforeRaw=git('show',pre907+':'+path),afterRaw=git('show',post907+':'+path);
 assert.equal(hash(beforeRaw),spec[0]);assert.equal(hash(afterRaw),spec[1]);
 assert.equal(actualRaw,afterRaw,path+' exact #907 published bytes');
 if(oldRaw===afterRaw)return actualRaw;
 const b=JSON.parse(beforeRaw),c=JSON.parse(afterRaw),a=JSON.parse(actualRaw);
 const event=(id,fields)=>reverseRecord(a,b,c,'events','id',id,fields);
 if(name==='index.json'){
  const z=require('./zanzibar_release_expectations.cjs');
  const id=z.f.story_id;
  assert.deepEqual(record(b.topics,'id',id),z.f.prior_topic);
  assert.deepEqual(record(c.topics,'id',id),z.f.approved_topic);
  reverseRecord(a,b,c,'topics','id',id,['status','publication_review','source_register_state','public_preview']);
  assert.deepEqual(a,z.restoreManifest(c));
 }else if(name==='chronology-1930-1939.json'){
  event('E20-T048-CLOVE34',['description','short_description']);
  event('E20-T048-PROT37',['name','description','short_description','source_ids']);
  removeAdded(a,b,c,'sources','E20-T048-SRC-BOYCOTT37');
 }else if(name==='chronology-1940-1949.json'){
  event('E20-T048-POL48',['description','short_description']);
 }else if(name==='chronology-1950-1959.json'){
  event('E20-T048-EL57',['description','short_description']);
 }else if(name==='chronology-1960-1969.json'){
  event('E20-T048-EL61',['name','description','short_description']);
  event('E20-T048-UNION64',['description','short_description','source_ids']);
 }else{
  assert.equal(a.lead,c.lead);a.lead=b.lead;
  const sectionFields=[
   ['source_keys','paragraphs'],['paragraphs'],['source_keys','paragraphs'],['heading','source_keys','paragraphs'],
   ['paragraphs'],['heading','paragraphs'],['heading','source_keys','paragraphs'],['heading','paragraphs'],
   ['paragraphs'],['heading','source_keys','paragraphs'],['heading','source_keys','paragraphs'],['heading','source_keys','paragraphs']
  ];
  const claimFields=[
   ['source_keys','verification_depth','original_document_page'],['verification_depth','original_document_page'],
   ['source_keys','verification_depth','original_document_page'],['claim','source_keys','verification_depth','original_document_page'],
   ['verification_depth','original_document_page'],['claim','verification_depth','original_document_page'],
   ['claim','source_keys','verification_depth','original_document_page'],['claim','verification_depth','original_document_page'],
   ['verification_depth','original_document_page'],['claim','source_keys','verification_depth','original_document_page'],
   ['claim','source_keys','verification_depth','original_document_page'],['claim','source_keys','verification_depth','original_document_page']
  ];
  for(let i=0;i<12;i++){
   const id='e20-t048-'+(i+1);
   reverseRecord(a,b,c,'sections','id',id,sectionFields[i]);
   reverseRecord(a,b,c,'topic_source_claims','section_id',id,claimFields[i]);
  }
  for(const suffix of ['CLOVE34','IND','STUDY','SELF','END','LOCAL','LAND37','ZACT','ZCOM','UNNOTE'])
   reverseRecord(a,b,c,'sources','id','E20-T048-SRC-'+suffix,['access']);
  for(const suffix of ['SLEITH19','BOYCOTT37','FO20','CLOVEJUN37','UNIONACT64'])
   removeAdded(a,b,c,'sources','E20-T048-SRC-'+suffix);
 }
 assert.deepEqual(a,b,path+' only approved #907 delta reversed');
 assert.equal(fmt(a),beforeRaw,path+' entire original freeze preserved');
 return fmt(a);
}
// The old batch18/19 all-serial walk also reaches these later, already approved articles.
// Reuse their original exact inverse, never replace the old batch baseline.
const later={
 'e19-t06-belize-guiana-timber-land-rights-1814-1893.json':{
  pre:'4defe7a947ceb0b5ae084f51d1f950e4aaefe708',post:'575dd5a145ef28ddde756ed7234847a946cd63d8',
  before:'95f3e895639276add55b5726b75cc7f376c1027d',after:'8d199bda2f1c793aabdb583fb07311a0e10e5c1c',
  inverse:x=>fmt(require('./logwood_release_expectations.cjs').restoreArticle(JSON.parse(x)))},
 'e19-t24-aden-gulf-oman-persian-war-1809-1899.json':{
  pre:'a3559bd8796fb86c20af37e496cee0f748d47698',post:'4defe7a947ceb0b5ae084f51d1f950e4aaefe708',
  before:'50d327b2a302c1dadf8074e9329cc793d9b37299',after:'631282f49fbc588aba17efeb9ab31a2daac2cf92',
  inverse:x=>fmt(require('./bushire_bombay_release_expectations.cjs').restoreArticle(JSON.parse(x)))},
 'e19-t18-ceylon-land-plantations-paddy-tax-1815-1892.json':{
  pre:'744aaaa4a35d228cfdbcf7a170c2edee356b4f8e',post:'8c0d056f98eaaec7cbb7e603a584de5f397d71fa',
  before:'1b7edfd97af3a522fdd1208d96a00ba00084f710',after:'92d5b62612dc203401a69427f2d7bdf40733fdec',
  intermediate:'05b914d2886c803e1edd69a5a50ff78b007ee966',
  inverse:x=>fmt(require('./ceylon_tea_release_expectations.cjs').restoreArticle(JSON.parse(x)))},
 'e20-t064-mauritius-sugar-land-indenture-1900-1968.json':{
  pre:'54317ba0a81c67cf69051aea28b04c7835debaf6',post:'c6c2329eaaec13d6918ffb9936877a5a3875fed1',
  before:'34e4ff5ef564dfecac458431b9c208dbc6d43753',after:'d9ae3bbef4dfbda08b3ce29a3dce462bd01b4069',
  inverse:(x,p)=>require('./surada_release_expectations.cjs').restoreRaw(p,x)}
};
function restoreLater(path,oldRaw,actualRaw){
 if(!path.startsWith(prefix))return actualRaw;
 const v=later[path.slice(prefix.length)];
 if(!v||!ancestor(v.post))return actualRaw;
 const before=git('show',v.pre+':'+path),after=git('show',v.post+':'+path);
 assert.equal(hash(before),v.before);assert.equal(hash(after),v.after);
 assert.equal(actualRaw,after,path+' exact approved article bytes');
 if(oldRaw===after)return actualRaw;
 if(v.intermediate){
  const mid=git('show',v.intermediate+':'+path);
  if(oldRaw===mid){
   const out=fmt(require('./ceylon_island_markets_release_expectations.cjs').restoreArticle(JSON.parse(actualRaw)));
   assert.equal(out,mid,path+' exact island-market increment');return out;
  }
 }
 const out=v.inverse(actualRaw,path);assert.equal(out,before,path+' exact approved inverse');
 return out;
}
function restore(path,oldRaw,actualRaw){actualRaw=require('./editor141_round2_joint_expectations.cjs').restoreEditorialRaw(path,oldRaw,actualRaw);const tin=require('./straits_tin_release_expectations.cjs');if(path===tin.f.article_file&&!JSON.parse(oldRaw).sources.some(s=>tin.f.article_sources.some(q=>q.id===s.id)))actualRaw=fmt(tin.restoreArticle(JSON.parse(actualRaw)));const three=require('./malaya_three_upstream_release_expectations.cjs');if(path===three.f.article_file&&!JSON.parse(oldRaw).sources.some(s=>three.f.article_sources.some(q=>q.id===s.id)))actualRaw=fmt(three.restoreArticle(JSON.parse(actualRaw)));const upstream=require('./malaya_upstream_release_expectations.cjs');if(path===upstream.f.article_file&&!JSON.parse(oldRaw).sources.some(s=>upstream.f.article_sources.some(q=>q.id===s.id)))actualRaw=fmt(upstream.restoreArticle(JSON.parse(actualRaw)));const malaya=require('./malaya_additional_markets_release_expectations.cjs');if(path===malaya.f.article_file&&!JSON.parse(oldRaw).sources.some(s=>malaya.f.article_sources.some(q=>q.id===s.id)))actualRaw=fmt(malaya.restoreArticle(JSON.parse(actualRaw)));const canada=require('./canada_sugar_release_expectations.cjs'),a=canada.f.articles.find(v=>v.path===path);if(a&&!JSON.parse(oldRaw).sources.some(s=>a.article_sources.some(q=>q.id===s.id)))actualRaw=fmt(canada.restoreArticle(JSON.parse(actualRaw)));const east=require('./east_africa_trade_release_expectations.cjs'),v=east.f.deltas.find(v=>v.path===path);if(v&&!JSON.parse(oldRaw).sources.some(s=>v.source_keys.includes(s.id)))actualRaw=fmt(east.restoreArticle(JSON.parse(actualRaw)));return restoreLater(path,oldRaw,restore907(path,oldRaw,actualRaw));}
if(require.main===module){
 assert(ancestor(post907),'published #907 must be present');
 let passed=0,negative=0;
 for(const [name,v] of [...Object.entries(specs),...Object.entries(later)]){
  const p=prefix+name,pre=Array.isArray(v)?pre907:v.pre;
  const old=git('show',pre+':'+p),raw=fs.readFileSync(p,'utf8');
  assert.equal(restore(p,old,raw),old);passed++;
  const doc=JSON.parse(raw);
  const mutations=[
   d=>{d.unreviewed=true;},
   d=>{const key=['topics','events','sections'].find(k=>Array.isArray(d[k])&&d[k].length);d[key][0].unreviewed=true;},
   d=>{const key=['topics','events','sections'].find(k=>Array.isArray(d[k])&&d[k].length>1);d[key].reverse();},
   d=>{const key=['topics','events','sections'].find(k=>Array.isArray(d[k])&&d[k].length);d[key].pop();}
  ];
  for(const mutate of mutations){const bad=structuredClone(doc);mutate(bad);assert.throws(()=>restore(p,old,fmt(bad)));negative++;}
  console.log('PASS exact published inverse and four negative controls',p);
 }
 console.log('PASS',passed,'fixed-file inverses;',negative,'negative controls; no production modifications');
}
module.exports={restore907,restore};
