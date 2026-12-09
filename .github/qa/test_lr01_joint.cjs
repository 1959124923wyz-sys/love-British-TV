#!/usr/bin/env node
'use strict';
const assert=require('node:assert/strict'),fs=require('node:fs'),cp=require('node:child_process'),c=require('../../js/long-route-contract.js');
const base='b6d5e6ba943da7a963a674f4e082ff204c8e5eb2',articlePath='data/stories/serial/e19-t26-opium-wars-china-treaty-ports-1839-1899.json',crisisPath='data/stories/serial/e19-opium-trade-crisis-1839.json';
const get=p=>JSON.parse(fs.readFileSync(p,'utf8')),old=p=>JSON.parse(cp.execFileSync('git',['show',base+':'+p],{encoding:'utf8',maxBuffer:32*1024*1024}));
const routePath='data/long-running-routes.json',data=get(routePath);
const released=JSON.parse(cp.execFileSync('git',['show','8b46ede31ca4abde5d8f47f0f1fcd7d048082def:'+routePath],{encoding:'utf8',maxBuffer:32*1024*1024}));
const lr01=d=>d.routes.find(r=>r.id==='LR01');
function preserveLR01(doc){
 // Validate the entire dynamic catalog, but freeze only the released LR01 and its original sources.
 c.validate(doc);
 assert.equal(doc.routes.filter(r=>r.id==='LR01').length,1,'exactly one LR01 record');
 const r=lr01(doc);
 assert.deepEqual(r,lr01(released),'complete released LR01 object must remain exact');
 for(const source of released.sources){
  assert.equal(doc.sources.filter(s=>s.id===source.id).length,1,'exactly one original source '+source.id);
  assert.deepEqual(doc.sources.find(s=>s.id===source.id),source,'original LR01 source must remain exact: '+source.id);
 }
 return r;
}
const r=preserveLR01(data);assert.equal(r.id,'LR01');
// Positive controls: the original release, actual multi-route catalog, and a future
// contract-valid in-memory record are all acceptable; never write QA routes to disk.
assert.doesNotThrow(()=>preserveLR01(released));
const future=structuredClone(data),newRoute=structuredClone(lr01(released));
newRoute.id='LR987-QA';newRoute.name='QA ONLY future catalog entry';future.routes.unshift(newRoute);
assert.doesNotThrow(()=>preserveLR01(future),'valid extra routes and a different LR01 index must pass');
const reordered=structuredClone(future);reordered.sources.reverse();
assert.doesNotThrow(()=>preserveLR01(reordered),'source lookup must be by ID, not position');
console.log('PASS LR01 dynamic catalog controls: released, live '+data.routes.length+' routes, extra QA route and reordered sources');
// These are contract-valid but must fail the historical freeze, not merely schema validation.
for(const [label,mutate] of [
 ['note',d=>{lr01(d).note+=' QA changed';}],
 ['endpoint',d=>{lr01(d).coords[0][0]+=.01;}],
 ['water geometry',d=>{lr01(d).segments[0][1][0]+=.01;}],
 ['vessel',d=>{lr01(d).observations[0].vessel+=' QA changed';}],
 ['date label',d=>{lr01(d).date_label+=' QA changed';}],
 ['source text',d=>{d.sources.find(s=>s.id===released.sources[0].id).access+=' QA changed';}],
 ['source URL',d=>{d.sources.find(s=>s.id===released.sources[0].id).url='https://example.invalid/changed';}]
]){
 const bad=structuredClone(data);mutate(bad);c.validate(bad);
 assert.throws(()=>preserveLR01(bad),/complete released LR01 object|original LR01 source must remain exact/);
 console.log('NEGATIVE_BLOCKED LR01 freeze:',label);
}
const missing=structuredClone(data);missing.routes=missing.routes.filter(x=>x.id!=='LR01');
c.validate(missing);assert.throws(()=>preserveLR01(missing),/exactly one LR01 record/);
const duplicate=structuredClone(data);duplicate.routes.push(structuredClone(lr01(data)));
assert.throws(()=>preserveLR01(duplicate),/Long route contract/);
console.log('NEGATIVE_BLOCKED LR01 missing and duplicate identity');
assert.deepEqual(r.valid_years,[1830,1831,1832]);assert.deepEqual(r.observations.map(o=>[o.year,o.vessel]),[[1830,'Jamesina'],[1831,'Red Rover'],[1832,'Sylph']]);
assert.deepEqual(r.segments,[[[20.5,88.3],[19.7,88.3],[9,92.5],[6,93.5],[6.2,96],[5.8,98],[4.5,99],[3.4,100.4],[2.675,101],[2.375,101.5],[2.05,102],[1.475,102.8],[1.3,103.2],[1.175,103.5],[1.14,103.65],[1.175,103.8],[1.25,104],[1.25,104.2],[1.3,104.4],[1.6,104.7],[3,105.6],[6,106.5],[13,113],[21.9,113.7],[22,113.7]]]);assert.deepEqual(r.gap_notes,[]);assert.equal(r.geometry_status,'continuous_inferred_trade_corridor');assert.equal(r.geometry_precision,'inferred_continuous_water_only_corridor_between_documented_endpoint_regions_not_ship_positions');assert.deepEqual(r.coords,[[22.56263,88.36304],[22.25,113.7]],'archival endpoint references unchanged');assert(r.name.includes('贸易走廊'));assert(!/远洋中段|留白|缺段|非船位|方向示意/.test(r.note));assert(r.cartographic_note.includes('not evidence'));
for(const mutate of [
 d=>{const r=lr01(d),p=r.segments[0];r.segments=[p.slice(0,2),p.slice(2)];r.gap_notes=[{after_segment:0,from:p[1],to:p[2],source_ids:[r.source_ids[0]],reason:'QA intentional break'}];r.note+=' QA intentional break';},
 d=>{const r=lr01(d);r.segments[0][1]=r.segments[0][0];},
 d=>{const r=lr01(d);delete r.cartographic_note;},
 d=>{const r=lr01(d);r.segments[0][1]=[0,-170];}
]){const bad=structuredClone(data);mutate(bad);assert.throws(()=>c.validate(bad),/Long route contract/);}
// #879: reuse the exact reviewed Editor121 finance delta, never a count-only allowance.
const financeDelta={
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
const articleBytes=x=>JSON.stringify(x,null,2)+'\n';
const originalHash='e036e9ed51e962849c3a4c9d68b518635a71e2f1';
const blobHash=raw=>cp.execFileSync('git',['hash-object','--stdin'],{input:raw,encoding:'utf8'}).trim();
function restoreFinanceArticle(live){
 const frozen=structuredClone(live),f=frozen.sections.find(s=>s.id==='finance');
 assert(f,'original finance section');
 assert.deepEqual(f.paragraphs.slice(2,4),financeDelta.paragraphs,'exact approved finance paragraphs');
 assert.deepEqual(f.source_keys.slice(-4),financeDelta.sources.map(s=>s.id),'exact approved finance source keys');
 assert.deepEqual(frozen.sources.slice(-4),financeDelta.sources,'exact approved finance sources');
 assert.deepEqual(frozen.topic_source_claims.at(-1),financeDelta.claim,'exact approved finance claim');
 assert.equal(live.sources.length,37);assert.equal(live.sections.length,14);
 assert.equal(live.sections.reduce((n,s)=>n+s.paragraphs.length,0),46);
 f.paragraphs.splice(2,2);f.paragraphs[1]+=financeDelta.tail;f.source_keys.splice(-4);
 frozen.sources.splice(-4);frozen.topic_source_claims.pop();
 assert.equal(blobHash(articleBytes(frozen)),originalHash,'exact #841 T26 article after inverse #879');
 return frozen;
}
const lr02=require('../../scripts/lr02_release_expectations.cjs');
const live=get(articlePath),financeLive=lr02.restoreArticle(live),a=restoreFinanceArticle(financeLive),b=old(articlePath),idx=get('data/stories/serial/index.json');
assert.equal(data.routes.some(r=>r.id==='LR02'),live.topic_source_claims.some(c=>c.claim_id===lr02.e.claim.claim_id),'LR02 route/claim together');
lr02.restoreCatalog(data);
assert.equal(blobHash(articleBytes(financeLive)),'aa605546ea146388f1a2fb9092603ad4b8fa08d2','exact fixed #879 article before LR02 inverse');
if(data.routes.some(r=>r.id==='LR02')){
 for(const mutate of [
  x=>{x.sections.find(s=>s.id==='finance').paragraphs.pop();},
  x=>{x.sources.at(-1).url='https://example.invalid/changed';},
  x=>{x.topic_source_claims.at(-1).publication_approval=false;},
  x=>{x.sections.find(s=>s.id==='finance').source_keys.pop();},
  x=>{x.sections[0].paragraphs[0]+=' QA';}
 ]){const bad=structuredClone(live);mutate(bad);assert.throws(()=>restoreFinanceArticle(lr02.restoreArticle(bad)),{name:'AssertionError'});}
}
assert.equal(fs.readFileSync(articlePath,'utf8'),articleBytes(live),'article bytes retain exact canonical encoding');
assert.equal(blobHash(articleBytes(a)),originalHash);
const finance=x=>x.sections.find(s=>s.id==='finance');
for(const [label,mutate] of [
 ['new paragraph',x=>{finance(x).paragraphs[2]+=' QA';}],
 ['old finance paragraph',x=>{finance(x).paragraphs[1]+=' QA';}],
 ['old unrelated paragraph',x=>{x.sections[0].paragraphs[0]+=' QA';}],
 ['new source URL',x=>{x.sources.at(-1).url='https://example.invalid/changed';}],
 ['old source URL',x=>{x.sources[0].url='https://example.invalid/changed';}],
 ['new source key',x=>{finance(x).source_keys.pop();}],
 ['new claim',x=>{x.topic_source_claims.at(-1).verification_depth+=' QA';}],
 ['old claim',x=>{x.topic_source_claims[0].claim+=' QA';}],
 ['extra paragraph',x=>{finance(x).paragraphs.push('QA');}],
 ['missing approved paragraph',x=>{finance(x).paragraphs.splice(2,1);}],
 ['extra source',x=>{x.sources.push({...x.sources.at(-1),id:'QA'});}],
 ['extra claim',x=>{x.topic_source_claims.push({...x.topic_source_claims.at(-1)});}],
 ['source order',x=>{const n=x.sources.length;[x.sources[n-2],x.sources[n-1]]=[x.sources[n-1],x.sources[n-2]];}],
 ['unapproved publication field',x=>{x.publication_review='QA';}]
]){
 const bad=structuredClone(financeLive);mutate(bad);
 assert.throws(()=>restoreFinanceArticle(bad),{name:'AssertionError'},label);
 console.log('NEGATIVE_BLOCKED #879 finance freeze:',label);
}
const meta=idx.topics.find(t=>t.id===a.id);assert.equal(meta.status,'published');assert.equal(meta.publication_review,'approved');
assert.deepEqual(require('../../scripts/zanzibar_release_expectations.cjs').restoreManifest(idx),old('data/stories/serial/index.json'));assert.deepEqual(get(crisisPath),old(crisisPath));
const hidden=idx.topics.find(t=>t.id==='E19-OPIUM-TRADE-CRISIS');assert.equal(hidden.status,'editorial_review');assert.equal(hidden.publication_review,'not_submitted');
assert.deepEqual(r.story_links,[{story_id:a.id,section_id:'finance',year:1832}]);
const tokens=s=>s.sections.flatMap(x=>x.paragraphs.flatMap(p=>Array.from(p.matchAll(/\[\[([^\]]+)\]\]/g),m=>m[1])));
assert.deepEqual(tokens(live),tokens(b));assert.deepEqual(tokens(a),tokens(b));assert.equal(tokens(a).length,99);assert.equal(a.start_year,b.start_year);assert.equal(a.end_year,b.end_year);assert.equal(a.sources.length,33);assert.deepEqual(a.sources.slice(0,29),b.sources);
assert.equal(a.sections.length,14);assert.equal(a.sections.reduce((n,s)=>n+s.paragraphs.length,0),44);
assert.equal(blobHash(articleBytes(a)),originalHash,'exact #841 T26 article');
for(const s of a.sections){const original=b.sections.find(x=>x.id===s.id);if(!['finance','humen'].includes(s.id))assert.deepEqual(s,original);}
assert.deepEqual(a.topic_source_claims.slice(0,b.topic_source_claims.length),b.topic_source_claims);
// Other historical route IDs are governed by the shared contract and their own evidence tests.
assert(!JSON.stringify(data).includes('QA ONLY'));
for(const y of [1829,1830,1831,1832,1833,1837,1838,1839])assert.equal(c.exactYear(r,y),[1830,1831,1832].includes(y));
console.log('PASS LR01: exact #841 T26, all 99 tokens, original date bounds, 33 original + 4 exact approved sources, draft crisis unchanged; 3 evidence years, one continuous 24-edge water corridor');
