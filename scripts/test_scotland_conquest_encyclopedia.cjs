'use strict';
const A=require('node:assert/strict'),fs=require('node:fs'),cp=require('node:child_process');
const path="data/stories/serial/e6-t04-scotland-conquest-prisoners-1650-1652.json",base=process.env.ATLAS_EDITOR_BASE||'fbc38211579cc370e1c58bbb2093274bca55bfd1';
const read=p=>JSON.parse(fs.readFileSync(p,'utf8')),prior=p=>JSON.parse(cp.execFileSync('git',['show',base+':'+p],{encoding:'utf8',maxBuffer:20*1024*1024}));
const a=read(path),old=prior(path),idx=read('data/stories/serial/index.json');
const topic=idx.topics.find(t=>t.id===a.id);
A.deepEqual(idx,prior('data/stories/serial/index.json'),'shared registry unchanged');
A.equal(topic.status,'published');A.equal(topic.publication_review,'approved');A.deepEqual(topic.event_ids,a.related_event_ids);
const immutable=o=>Object.fromEntries(Object.entries(o).filter(([k])=>!['lead','reading_note','sections','topic_source_claims'].includes(k)));
const sectionMeta=s=>Object.fromEntries(Object.entries(s).filter(([k])=>!['heading','paragraphs','source_keys'].includes(k)));
const links=s=>s.paragraphs.flatMap(p=>[...p.matchAll(/\[\[([^|]+)\|[^\]]+\]\]/g)].map(m=>m[1]));
const add={"invasion":["S03"],"dunbar":["S02"],"north-castles":["S07"],"worcester":["S11"]},expected=s=>[...s.source_keys,...(add[s.section_id||s.id]||[])];
A.deepEqual(immutable(a),immutable(old));A.equal(a.sources.length,16);A.equal(a.sections.length,15);
A.deepEqual(a.sections.map(s=>s.id),old.sections.map(s=>s.id));
for(const [i,s] of a.sections.entries()){A.deepEqual(sectionMeta(s),sectionMeta(old.sections[i]));A.deepEqual(links(s),links(old.sections[i]));A.equal(s.paragraphs.length,3);A.deepEqual(s.source_keys,expected(old.sections[i]));}
A.deepEqual(a.topic_source_claims,old.topic_source_claims.map(c=>({...c,source_keys:expected(c)})));
const inline=a.sections.flatMap(links);A.equal(inline.length,12);A.deepEqual([...inline].sort(),[...topic.event_ids].sort());
const count=o=>o.sections.flatMap(s=>s.paragraphs).join('').length;A(count(a)>=5000&&count(a)<count(old));
const prose=a.lead+' '+a.reading_note+' '+a.sections.flatMap(s=>s.paragraphs).join(' ');
A(!/GPS|坐标|图钉|地图|测绘|多边形|色块|本项目|GIS|绘制|制图|炮击|火炮|侧翼|部署|阵地|突袭|战术|兵力优势|军队攻击路线/.test(prose),'reader prose contains process or tactics');
const sec=id=>a.sections.find(s=>s.id===id).paragraphs.join(' ');
for(const [id,words] of Object.entries({
 'invasion':['Committee of Estates','19,000','农业'],
 'march':['3,900','4,000','3,000—3,500','Hesilrige','3,000人','两个时点'],
 'mortality':['10月31日','逾1,600','两处合葬坑','28名个体','18人及10人','13—25岁','同位素','历史文书'],
 'transport':['John Becx','Unity','约150人','查尔斯敦'],
 'ironworks':['62人','七年','限期强制契约','终身、世袭','1657年','慈善会'],
 'southern-occupation':['Susan Gillanders','较小苏格兰市镇','爱丁堡、格拉斯哥','人员变化不大'],
 'dundee':['TC/CC/1/93','印玺','破损','传说','尚未完全证实'],
 'worcester':['John and Sara','275名','不同的运输记录'],
 'incorporation':['士兵驻宿','税收、住宿及贫困','1660年'],
 'capital-synthesis':['1707年','两国议会','5月1日','大不列颠王国']
}))for(const word of words)A(sec(id).includes(word),id+' '+word);
A.equal(a.historical_end_year,1660);A.equal(a.end_year,1652);
console.log('PASS Scottish conquest: 15 original sections/45 paragraphs/16 sources/12 event links; '+count(old)+' -> '+count(a)+' characters, historical approval/registry/geometry metadata unchanged');
