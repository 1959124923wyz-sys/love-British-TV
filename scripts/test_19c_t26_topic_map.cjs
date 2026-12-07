#!/usr/bin/env node
'use strict';
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const root=path.resolve(__dirname,'..');
const load=f=>JSON.parse(fs.readFileSync(path.join(root,f),'utf8'));
const read=f=>fs.readFileSync(path.join(root,f),'utf8');
const topicID='E19-T26-OPIUM-WARS-CHINA-TREATY-PORTS';
const story=require('./lr02_release_expectations.cjs').restoreArticle(load('data/stories/serial/e19-t26-opium-wars-china-treaty-ports-1839-1899.json'));
const index=load('data/stories/serial/index.json');
const meta=index.topics.find(x=>x.id===topicID);
assert(meta&&story.id===topicID&&meta.article_file.endsWith('e19-t26-opium-wars-china-treaty-ports-1839-1899.json'));
assert.equal(meta.status,'published');assert.equal(meta.publication_review,'approved');
// Exact, reviewed Editor121 finance-only delta. The original 44/33 assertions
// remain on the frozen original; every other field must hash to its original blob.
const delta={
  "paragraphs": [
    "印度中部马尔瓦的鸦片生产分布在多个印度土邦，东印度公司无法像在恒河流域那样直接控制种植与批发。印度商人掌握相当一部分产区采购与西部贸易；欧洲私人商行也参与海外经营。公司自1821年起在孟买拍卖马尔瓦鸦片，至1830年仍未能垄断供应，随后停止拍卖。1831年起，印度和英国私人商人可缴纳通行税，经孟买出口马尔瓦鸦片。1837年刊行的贸易资料将孟买和葡属达曼分列：孟买在1821、1831及1832三个贸易季的对华出口估计分别为1,600箱、4,700箱和11,000箱；1833贸易季仅载两港合计。箱数采用原表贸易季口径。",
    "东印度公司在华档案的后出汇编记载，1831年4月1日至1832年3月31日的广州贸易统计包括伶仃洋和澳门的马尔瓦鸦片交付，接货记录并未逐箱注明孟买启运。印度商人、欧洲私人商行从商品交易中获取收益，公司从通行税取得殖民财政收入。1835年10月24日孟买命令将每箱税额从175卢比降至125卢比。清廷禁止鸦片进口及非法流通，1839年林则徐在广东推行禁烟、要求外商交出鸦片，随后在虎门销毁缴获的鸦片，直接冲击上述商贸利益和英印财政所依赖的中国市场。"
  ],
  "sources": [
    {
      "id": "E19-LR02-DOC1837",
      "publisher": "1837年《Documents Relating to Opium, &c.》／Wellcome馆藏扫描",
      "title": "Documents Relating to Opium, &c. (1837), p.79, Table III",
      "url": "https://upload.wikimedia.org/wikipedia/commons/b/b4/Documents_relating_to_opium%2C_%26c_%28IA_b28748827%29.pdf#page=87",
      "access": "主编118实读印刷第79页（PDF第87页）原图：孟买及达曼分列，Seasons；1833分港值空缺，1832及以前据Bombay Price Current 1833-03-23；页下注1835-10-24税额调整。",
      "label": "1837年《Documents Relating to Opium, &c.》／Wellcome馆藏扫描｜Documents Relating to Opium, &c. (1837), p.79, Table III"
    },
    {
      "id": "E19-LR02-OXFORD",
      "publisher": "Oxford Research Encyclopedia of Asian History",
      "title": "The Opium Trade",
      "url": "https://doi.org/10.1093/acrefore/9780190277727.013.608",
      "access": "Oxford Research Encyclopedia摘要，主编121复核：马尔瓦经孟买出口缴纳通行税，区别于孟加拉专卖。",
      "label": "Oxford Research Encyclopedia of Asian History｜The Opium Trade"
    },
    {
      "id": "E19-LR02-FAROOQUI",
      "publisher": "Amar Farooqui／Almanack",
      "title": "The Global Career of Indian Opium and Local Destinies",
      "url": "https://www.scielo.br/j/alm/a/BJ8KKLVMZk9zBYwDXNKbbXc/?lang=en",
      "access": "主编118实读全文，马尔瓦土邦生产、1821年起孟买拍卖、1830年后停止、1831年起英印私商缴税出口；引注4及有关葡属达曼、英印商贸段落。",
      "label": "Amar Farooqui／Almanack｜The Global Career of Indian Opium and Local Destinies"
    },
    {
      "id": "E19-LR02-MORSE",
      "publisher": "H. B. Morse／澳门虚拟图书馆",
      "title": "The Chronicles of the East India Company Trading to China, vol. IV (1926), pp.272–274",
      "url": "https://www.macaudata.mo/showbook?bno=b001705",
      "access": "实读在线转录：1831贸易季广州鸦片表，期初1831-04-01、期末1832-03-31，马尔瓦在Lintin与Macao交付；不识别各箱启运港，不作为孟买贸易季归年依据；原图未阅。",
      "label": "H. B. Morse／澳门虚拟图书馆｜The Chronicles of the East India Company Trading to China, vol. IV (1926), pp.272–274"
    }
  ],
  "claim": {
    "section_id": "finance",
    "claim": "马尔瓦土邦生产、印度与欧洲私人商人的经营、1821–1830孟买拍卖、1831起通行税、分港贸易季出口估计，以及中国接货与清廷禁烟。",
    "source_keys": [
      "E19-LR02-DOC1837",
      "E19-LR02-OXFORD",
      "E19-LR02-FAROOQUI",
      "E19-LR02-MORSE",
      "19C34-OP-CAM",
      "19C34-OP-HAN"
    ],
    "verification_depth": "承接主编118印刷p.79 Table III原图与Morse在线转录；主编121复核Farooqui全文、Oxford摘要；清廷禁烟沿用本节旧来源。贸易季与自然年及孟买至具体接货地的配对未证。"
  },
  "tail": "孟买出口的马尔瓦鸦片另有通行税与私商经营体系，其逐船跨年到港证据仍待补齐。"
};
let frozen=story;
if(story.sources.some(s=>s.id==='E19-LR02-DOC1837')){
 const f=story.sections.find(s=>s.id==='finance');
 assert.deepEqual(f.paragraphs.slice(2,4),delta.paragraphs);
 assert.deepEqual(f.source_keys.slice(-delta.sources.length),delta.sources.map(s=>s.id));
 assert.deepEqual(story.sources.slice(-delta.sources.length),delta.sources);
 assert.deepEqual(story.topic_source_claims.at(-1),delta.claim);
 frozen=structuredClone(story);
 const b=frozen.sections.find(s=>s.id==='finance');
 b.paragraphs.splice(2,2);b.paragraphs[1]+=delta.tail;
 b.source_keys.splice(-delta.sources.length);
 frozen.sources.splice(-delta.sources.length);frozen.topic_source_claims.pop();
 const bytes=Buffer.from(JSON.stringify(frozen,null,2)+'\n');
 const hash=require('node:crypto').createHash('sha1').update('blob '+bytes.length+'\0').update(bytes).digest('hex');
 assert.equal(hash,'e036e9ed51e962849c3a4c9d68b518635a71e2f1','only exact approved finance delta may coexist with frozen T26');
 assert.equal(story.sections.reduce((n,s)=>n+s.paragraphs.length,0),46);
 assert.equal(story.sources.length,37);
}
assert.equal(story.sections.length,14);
assert.equal(frozen.sections.reduce((n,s)=>n+s.paragraphs.length,0),44);
assert.equal(frozen.sources.length,33);
assert.deepEqual(frozen.sources.slice(-4).map(s=>s.id),['E19-LR-RISD-RED-ROVER','E19-LR-JM-CALCUTTA','E19-LR-PARL-1840','E19-LR-JM-RECEIVING']);
assert.equal(story.start_year,1839);assert.equal(story.end_year,1899);
assert.deepEqual(new Set(story.related_story_ids),new Set(['E19-OPIUM-TRADE-CRISIS','E19-OPIUM-WAR-TREATY-PORTS','E19-SECOND-OPIUM-WAR-CANTON','E19-PEKING-LOOT-AND-CONVENTION']));
const refs=new Map(story.sources.map(s=>[s.id,s]));
assert.equal(refs.size,story.sources.length);
for(const s of story.sources){assert(s.url?.startsWith('https://')&&s.label&&s.access,s.id+' source provenance');}
for(const section of story.sections){
 assert(section.source_keys.length>0&&section.source_keys.every(id=>refs.has(id)),section.id+' sources');
 assert(story.topic_source_claims.some(c=>c.section_id===section.id),section.id+' source claim');
 for(const p of section.paragraphs)assert.equal((p.match(/\[\[/g)||[]).length,(p.match(/\]\]/g)||[]).length,'unbalanced event tokens');
}
const years=[1830,1840,1850,1860,1870,1880,1890],events=new Map,geos=new Map,ids=new Set;
for(const y of years){
 const chronology=load('data/stories/serial/chronology-'+y+'-'+(y+9)+'.json'),local=new Set(chronology.sources.map(x=>x.id));
 assert(chronology.events.length>0&&local.size===chronology.sources.length,'sources unique '+y);
 for(const e of chronology.events){assert(!events.has(e.id),'duplicate cross-decade event '+e.id);events.set(e.id,e);}
 const geo=load('data/nineteenth-century-spatial-'+y+'-'+(y+9)+'.geojson');
 for(const f of geo.features.filter(f=>f.id.startsWith('t26-'))){
  assert(!ids.has(f.id),'duplicate GIS ID');ids.add(f.id);
  assert.equal(f.properties.historical_boundary_confirmed,false,f.id);
  assert.equal(f.properties.fill_authorized,false,f.id);
  assert.equal(f.properties.territorial_claim,false,f.id);
  assert.equal(f.properties.area_sqkm,null,f.id);
  assert.equal(f.properties.exclude_from_area_aggregation,true,f.id);
  assert(f.properties.start_year>=y&&f.properties.end_year<=y+9,'out-of-decade dates '+f.id);
  assert(f.properties.source_ids.length&&f.properties.source_ids.every(id=>local.has(id)),'unregistered sources '+f.id);
  assert(f.properties.source_urls.length&&f.properties.source_urls.every(url=>url.startsWith('https://')),'missing source URL '+f.id);
  assert(f.properties.mapping_method&&f.properties.named_anchors?.length,'missing mapping audit '+f.id);
  if(f.geometry.type==='Point'){
   const [lng,lat]=f.geometry.coordinates;
   assert(Number.isFinite(lng)&&Math.abs(lng)<=180&&Number.isFinite(lat)&&Math.abs(lat)<=90,f.id+' invalid coordinate');
   assert(f.properties.legal_status&&f.properties.political_controller,f.id+' must distinguish sovereign vs treaty jurisdiction');
   if(f.id.includes('-fiveport-')||f.id.includes('-chefooport-'))assert.equal(f.properties.political_controller,'qing',f.id+' treaty port is Qing territory');
  }else{
   assert.equal(f.geometry.type,'LineString',f.id+' geometry type');
   assert.equal(f.properties.dash_only,true);assert.equal(f.properties.outline_style,'dashed');
   assert.equal(f.properties.area_sqkm,null);
  }
 }
 geos.set(y,geo.features.filter(f=>f.id.startsWith('t26-')));
}
const token=/\[\[([A-Za-z0-9-]+)\|([^\]\n]{1,90})\]\]/g;
const links=story.sections.flatMap(s=>s.paragraphs.flatMap(p=>Array.from(p.matchAll(token),m=>({id:m[1],title:m[2],section:s.id}))));
assert.equal(links.length,99);assert.equal(new Set(links.map(x=>x.id)).size,99);
assert.deepEqual(new Set(meta.event_ids),new Set(links.map(x=>x.id)),'index must cover every inline link');
for(const x of links){assert(events.has(x.id),'unresolved link '+x.id);assert(x.title.trim().length>2,'meaningless anchor '+x.id);}
const fresh=[...events.values()].filter(e=>e.id.startsWith('E19-T26-'));
assert.equal(fresh.length,23,'23 new cited events');
assert.deepEqual(fresh.reduce((a,e)=>(a[Math.floor(e.year/10)*10]=(a[Math.floor(e.year/10)*10]||0)+1,a),{}),{'1840':5,'1860':8,'1870':7,'1880':3});
for(const e of fresh){
 assert(e.source_ids?.length&&e.research_v6_event_ids?.length,'new event needs original research IDs '+e.id);
 assert.equal(e.fill_authorized,false,e.id);
 assert.equal(e.area_sqkm,null,e.id);
}
for(const id of ['E19-T26-1875-MARGARY','E19-T26-1887-OPIUM-ANNOUNCE']){assert.equal(events.get(id).lat,null);assert.equal(events.get(id).lng,null);}
assert(/11月初/.test(events.get('E19-T26-1843-AMOY-OPEN').date_label),'Xiamen competing date must be retained');
assert(/约定/.test(events.get('E19-T26-1876-CHEFOO-COMPENSATION').date_label),'promised amount must not be called received');
assert(/争议/.test(events.get('E19-T26-1887-OPIUM-DISPUTE').name),'disputed retroactivity must not be receipt');
const t26=[...geos.values()].flat();
assert.equal(t26.length,48);
assert.equal(t26.filter(f=>f.geometry.type==='Point').length,46);
assert.equal(t26.filter(f=>f.geometry.type==='LineString').length,2);
const five=['canton','amoy','shanghai','ningpo','fuzhou'];
const four=['ichang','wuhu','wenzhou','beihai'];
for(const y of [1840,1850,1860,1870,1880,1890]){
 for(const id of five){let f=geos.get(y).find(f=>f.id==='t26-fiveport-'+id+'-'+y+'s');assert(f,'five ports continuity '+y+' '+id);assert(f.properties.legal_status!=='british_cession');}
 for(const id of four){let f=geos.get(y).find(f=>f.id==='t26-chefooport-'+id+'-'+y+'s');assert(Boolean(f)===Boolean(y>=1870),'Chefoo no pre-1877 retroactivity '+y+' '+id);if(f)assert(f.properties.start_year=== (y===1870?1877:y));}
}
for(const id of [...five.map(x=>'fiveport-'+x),...four.map(x=>'chefooport-'+x)]){
 const groups=t26.filter(x=>x.properties.stable_id==='t26-'+id);
 assert.equal(new Set(groups.map(x=>x.properties.stable_id)).size,1);
 assert.equal(groups.length,id.startsWith('fiveport')?6:3,id+' slices');
}
const anping=t26.find(x=>x.id==='t26-anping-fort-1860s');
assert(anping&&Math.abs(anping.geometry.coordinates[0]-120.16062)<1e-6&&Math.abs(anping.geometry.coordinates[1]-23.001509)<1e-6);
assert(/cannot be reconstructed|not surveyed 1868/.test(anping.properties.mapping_method));
const board=read('research/19c/consolidated/TOPIC_WORKBOARD.csv').split('\n').find(x=>x.startsWith('T26,'));
assert(board&&board.includes('review_ready'),'T26 status must be updated');
const reader=read('js/history-stories.js'),app=read('app.js');
assert(reader.includes('data-story-event')&&reader.includes('navigateToEventYear')&&reader.includes('doubleOpen'));
assert(app.includes('...serialPreviewByDecade.values()')&&app.includes('renderNineteenthSpatial()'));
for(const file of ['docs/research/19C_T26_CHINA_OPIUM_TREATY_PORTS_GIS_AUDIT.md','research/19c/consolidated/T26_NEXT_ACTIONS.md']){
 assert(fs.existsSync(path.join(root,file)),file+' audit/TODO required');
}
console.log('PASS T26: 14 sections, 44 paragraphs, 99 live event tokens, 23 new records, 48 map objects / six decades, Qing port continuity and source discipline');
