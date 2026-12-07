'use strict';
const A=require('node:assert/strict'),fs=require('node:fs'),cp=require('node:child_process');
const paths=["data/stories/serial/e6-t17-cape-coast-tangier-1653-1684.json","data/stories/serial/e6-t13-royal-african-company.json"];
const base=process.env.ATLAS_EDITOR_BASE||'be250b419af9cb7a0ef335912ef4a95b9f54c3cf';
const read=p=>JSON.parse(fs.readFileSync(p,'utf8')),prior=p=>JSON.parse(cp.execFileSync('git',['show',base+':'+p],{encoding:'utf8',maxBuffer:20*1024*1024}));
const idx=read('data/stories/serial/index.json');
const links=s=>s.paragraphs.flatMap(p=>[...p.matchAll(/\[\[([^|]+)\|[^\]]+\]\]/g)].map(m=>m[1]));
const immutable=o=>Object.fromEntries(Object.entries(o).filter(([k])=>!['lead','reading_note','sections','topic_source_claims'].includes(k)));
const sectionMeta=s=>Object.fromEntries(Object.entries(s).filter(([k])=>!['heading','paragraphs','source_keys'].includes(k)));
for(const p of paths){
 const old=prior(p),a=p===paths[1]&&fs.existsSync('.github/qa/editor114-atlantic-publication-scope.json')?require('./lr10_release_expectations.cjs').restoreArticle(read(p)):read(p),t=idx.topics.find(x=>x.id===a.id),original=prior('data/stories/serial/index.json').topics.find(x=>x.id===a.id);
 A.deepEqual(immutable(require('./editor107_frozen_copy.cjs').normalize(p,a)),immutable(old));A.deepEqual(t,original);A.equal(t.status,'published');A.equal(t.publication_review,'approved');
 A.deepEqual(a.sections.map(s=>s.id),old.sections.map(s=>s.id));
 const add={"africa-4":["A04"],"africa-7":["A07"],"africa-10":["A08"],"charter-1672":["RAC10"]};
 const expected=(s)=>[...s.source_keys,...(add[s.section_id||s.id]||[])];
 for(const [i,s] of a.sections.entries()){A.deepEqual(sectionMeta(s),sectionMeta(old.sections[i]));A.deepEqual(links(s),links(old.sections[i]));A.equal(s.paragraphs.length,3);A.deepEqual(s.source_keys,expected(old.sections[i]));}
 A.deepEqual(a.topic_source_claims,old.topic_source_claims.map(c=>({...c,source_keys:expected(c)})));
 A(!/Atlas|GPS|坐标|地图|本项目|本轮|下轮|多边形|色块|图钉|GIS|绘制|测绘|制图/.test(a.lead+' '+a.reading_note.replace('','')+' '+a.sections.flatMap(s=>s.paragraphs).join(' ')));
 console.log('PASS immutable article',a.id,'anchors',a.sections.length,'original sources',a.sources.length,'registered events',t.event_ids.length,'inline links',a.sections.flatMap(links).length,'chars',old.sections.flatMap(s=>s.paragraphs).join('').length,'->',a.sections.flatMap(s=>s.paragraphs).join('').length);
}
const [a,b]=paths.map(read),s=(o,id)=>o.sections.find(s=>s.id===id).paragraphs.join(' ');
for(const x of ['1661年费图财政官','1664年','1663年','1659年12月20日','Acrosan','五十benda'])A(s(a,'africa-2').includes(x),x);
for(const x of ['1664','1665','不同权力变化'])A(s(a,'africa-3').includes(x),x);
for(const x of ['Tabir','栅栏','拆除','祭祀空间','被拘禁者'])A(s(a,'africa-6').includes(x),x);
for(const x of ['1661年','1471年','王室直接管理'])A(s(a,'africa-7').includes(x),x);
A(s(a,'africa-11').includes('1684年2月')&&s(a,'africa-11').includes('港堤毁弃'));
for(const x of ['1672年9月27日','布兰科角','好望角'])A(s(b,'charter-1672').includes(x),x);
A(s(b,'local-rulers').includes('蒂图巴')&&s(b,'local-rulers').includes('分别记账'));
A(s(b,'after-1688').includes('不足以确认归属皇家非洲公司'));
A(s(b,'1698').includes('百分之十')&&s(b,'1698').includes('不是公司的解散年份'));
console.log('PASS Cape Coast date variants, Fetu local authority, sacred rock resistance, separate Tangier administration, RAC monopoly and enslaved people');
