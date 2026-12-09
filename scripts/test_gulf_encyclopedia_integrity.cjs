'use strict';
const fs=require('node:fs'),cp=require('node:child_process'),A=require('node:assert/strict');
const paths=["data/stories/serial/e19-gulf-maritime-treaty-1820-1823.json","data/stories/serial/e19-t24-aden-gulf-oman-persian-war-1809-1899.json"];
const originalBase='9f913d01e4278a5c1b5e51be93d965d51d09f653',originalHead='6a30a37fd60f46fbb8402747c3dc879211544a4f',release='34f60a3b911d19239e52cbaa66cef68a5d7d92cf';
const descendant=cp.spawnSync('git',['merge-base','--is-ancestor',release,'HEAD']).status===0;
const base=descendant?originalBase:(process.env.ATLAS_EDITOR_BASE||originalBase);
const gitText=(sha,p)=>cp.execFileSync('git',['show',sha+':'+p],{encoding:'utf8',maxBuffer:20*1024*1024});
const gulf=require('./bushire_bombay_release_expectations.cjs');
const liveRaw=p=>{
 const raw=fs.readFileSync(p,'utf8');
 if(p!==gulf.f.article_path)return raw;
 const catalog=JSON.parse(fs.readFileSync(gulf.f.catalog_path,'utf8'));
 const cur=JSON.parse(raw);
 const active=catalog.routes.some(r=>gulf.f.route_ids.includes(r.id))||cur.topic_source_claims.some(c=>gulf.f.claims.some(q=>q.claim_id===c.claim_id));
 if(!active){gulf.restoreArticle(cur);gulf.restoreCatalog(catalog);return raw;}
 const frozen=gitText(gulf.f.baseline,p);
 gulf.validateScopeIncrement(frozen,raw,catalog);
 return frozen;
};
const read=p=>JSON.parse(liveRaw(p)),prior=p=>JSON.parse(gitText(base,p));
const changed=(from,to)=>cp.execFileSync('git',['diff','--name-only',from,to],{encoding:'utf8'}).trim().split('\n').sort();
const allowed=[...paths,'scripts/test_gulf_encyclopedia_integrity.cjs','.github/workflows/gulf-encyclopedia-integrity.yml'].sort();
if(descendant){
 A.deepEqual(changed(originalBase,originalHead),allowed,'#803 original four-file isolated path proof');
 const manifest='docs/qa/editor97-public-copy-1800-1999-exact-edits.json';
 const editor97=fs.existsSync(manifest)?require(require('node:path').resolve('scripts/editor97_exact_copy.cjs')):null;
 for(const path of paths){
  A.equal(gitText(originalHead,path),gitText(release,path),'#803 published article matches reviewed head');
  const raw=gitText(release,path);
  A.equal(liveRaw(path),editor97?editor97.expectedRaw(path,raw):raw,'live article only exact pinned editorial allowances: '+path);
 }
 console.log('PASS immutable #803 four-file path proof and exact live Gulf article bytes');
}else{
 A.deepEqual(changed(base,'HEAD'),allowed,'original standalone four-file scope');
}
const idx=read('data/stories/serial/index.json');
const links=s=>s.paragraphs.flatMap(p=>[...p.matchAll(/\[\[([^|]+)\|[^\]]+\]\]/g)].map(m=>m[1]));
const plain=o=>Object.fromEntries(Object.entries(o).filter(([k])=>!['lead','sections','sources','topic_source_claims'].includes(k)));
const sectionMeta=s=>Object.fromEntries(Object.entries(s).filter(([k])=>!['heading','paragraphs','source_keys'].includes(k)));
for(const path of paths){
 const old=prior(path),cur=read(path),t=idx.topics.find(t=>t.id===cur.id),before=prior('data/stories/serial/index.json').topics.find(t=>t.id===cur.id);
 A.deepEqual(plain(cur),plain(old));A.deepEqual(t,before);A.equal(t.status,'published');A.equal(t.publication_review,'approved');
 A.deepEqual(cur.sources.slice(0,old.sources.length),old.sources,'original source records immutable');
 A.deepEqual(cur.sections.map(s=>s.id),old.sections.map(s=>s.id));A.deepEqual(cur.topic_source_claims.map(c=>c.section_id),old.topic_source_claims.map(c=>c.section_id));
 for(const [i,s] of cur.sections.entries()){const prior=old.sections[i];A.deepEqual(sectionMeta(s),sectionMeta(prior));A.deepEqual(links(s),links(prior));A(prior.source_keys.every(k=>s.source_keys.includes(k)));A(s.source_keys.every(k=>cur.sources.some(x=>x.id===k)));A(s.paragraphs.length>=2);}
 for(const [i,c] of cur.topic_source_claims.entries()){A(old.topic_source_claims[i].source_keys.every(k=>c.source_keys.includes(k)));A(c.source_keys.every(k=>cur.sources.some(s=>s.id===k)));}
 console.log('PASS immutable article',cur.id,'anchors',cur.sections.length,'original sources',old.sources.length,'inline event links',cur.sections.flatMap(links).length,'registered events',t.event_ids.length);
}
const [a,b]=paths.map(read),s=(o,id)=>o.sections.find(x=>x.id===id).paragraphs.join('\n');
for(const word of ['柯尔','巴林','阿布扎比','沙迦','阿治曼','乌姆盖万','法拉亚'])A(s(a,'signatures').includes(word));
A(s(a,'documents').includes('第四条保留签约部族原有关系'));
for(const word of ['9月12日','穆罕默德·本·萨尼','第五条','次日','九千克兰','一万五千克兰','卡塔尔主张','巴林则认为'])A(s(a,'qatar').includes(word),word);
for(const word of ['塔尔博特','六方','伊萨·本·阿里','3月13日','14日','5月12日','迪拜领袖','波斯、卡塔尔、科威特和马斯喀特不属于'])A(s(a,'exclusivity').includes(word),word);
for(const id of ['T24-3','T24-11','T24-12']){const sec=b.sections.find(s=>s.id===id);A.equal(sec.paragraphs.length,2);A(s(b,id).includes('《波斯湾的海上管制：从采珠季停战到排他协定》'));A(sec.paragraphs.join('').length<prior(paths[1]).sections.find(s=>s.id===id).paragraphs.join('').length);}
for(const [id,words] of [['T24-5',['海恩斯','2月4日','道路','贸易']],['T24-10',['巴黎和约','最惠国待遇','没有另索战争赔款','1858年春']],['T24-14',['1898年3月7日','1891年协议','1862年','2月13日','2月17日']]])for(const word of words)A(s(b,id).includes(word),word);
console.log('PASS 1820/1868/1892 treaty scope and complementary T24 reading paths');
