#!/usr/bin/env node
'use strict';
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const root=path.resolve(__dirname,'..'),read=p=>fs.readFileSync(path.join(root,p),'utf8');
const reader=require('../js/atlas-reader-copy.js');
const guard=require('../js/atlas-public-ui-guard.js');

const examples=[
 '虚线为概略历史地理参考，边界未经历史地图实测配准。',
 '区域海河贸易通道，非英国河两岸主权',
 '殖民省行政外缘不等于各地持续驻军',
 '重叠的示意区块各有独立史料，不能将多层颜色叠加计算历史占地。',
 '此处矩形参考框只是现代地图定位，不能据此计算实际占领面积。',
 '图层面积不能直接叠加来推算历史疆域',
 '边界未经实测地籍核对，仅供地图示意',
 '图中边界为近似轮廓，不代表每个村庄的英军控制',
 '地图颜色不代表持续驻军，也不能推算历史占地',
 '现代矩形仅提示殖民文件巨大声索，绝无内陆实际占据之意',
 '跨两港的商业通信路线概略，不能声称之间沙漠归公司所有',
 '区域示意为英商航线，不可据此统计历史占地',
 '研究预览，未审版图暂不展示',
 '图中区域仅作地理参考，非实际边界'
];
for(const s of examples){
 assert(guard.isWarning(s),'warning classifier missed: '+s);
 const cleaned=guard.strip(s);
 assert(!guard.isWarning(cleaned),'warning leaked: '+JSON.stringify({s,cleaned}));
 assert(!/未(?:经)?(?:实测|配准)|不代表.{0,18}控制|非英国河两岸主权/.test(cleaned),
  'unedited disclaimer leaked: '+JSON.stringify({s,cleaned}));
}
for(const [s,expected] of [
 ['1755年大普雷阿卡迪亚人遭英国殖民当局强制驱逐','1755年大普雷阿卡迪亚人遭英国殖民当局强制驱逐'],
 ['1762年英军攻占哈瓦那，1763年根据和约归还西班牙','1762年英军攻占哈瓦那，1763年根据和约归还西班牙'],
 ['1662年法国在普莱桑斯建立殖民据点','1662年法国在普莱桑斯建立殖民据点'],
 ['苏格兰的国家主权并未中断','苏格兰的国家主权并未中断'],
 ['1783年该土地仍由当地原住民社群独立治理','1783年该土地仍由当地原住民社群独立治理'],
 ['法国与英国围绕北美领土发生战争','法国与英国围绕北美领土发生战争'],
 ['英国在1770年对马萨诸塞的管辖权遭到挑战','英国在1770年对马萨诸塞的管辖权遭到挑战']
]){
 assert(!guard.isWarning(s),'historical fact misclassified: '+s);
 assert.equal(guard.strip(s),expected,'historical fact changed');
}
const chapter35=require('../js/century-chapter-narratives.js').forDecade(1840).intro;
assert.match(chapter35,/焚毁沿河聚落。夏威夷王国在英舰逼签临时割让书后恢复主权/);
assert.equal(guard.strip(chapter35),chapter35,'historical chapter copy must survive across sentence boundaries');
const withFact='1762年英军攻占哈瓦那。虚线为概略历史地理参考，边界未经历史地图实测配准。';
assert.equal(guard.strip(withFact),'1762年英军攻占哈瓦那');
const waterway=JSON.parse(read('data/eighteenth-century-b38-hudson-company.json'))
 .zones.find(x=>x.id==='B38-H-Z006');
assert(waterway&&waterway.note==='区域海河贸易通道，非英国河两岸主权');
assert.equal(guard.strip(waterway.note),'海河贸易通道');
assert.equal(reader.clean(waterway.note),'海河贸易通道');
assert.equal(guard.strip('广泛港口供应与当地商人合作关系，不代表国家主权'),'广泛港口供应与当地商人合作关系');
const html=read('index.html');
const hook='js/atlas-public-ui-guard.js?v=';
assert(html.includes(hook),'public guard must be loaded in reader HTML');
assert(html.indexOf('js/atlas-reader-copy.js?v=')<html.indexOf(hook),'copy parser must load first');
assert(html.indexOf('js/historic-overlap-dossier-1497-1699.js?v=')<html.indexOf(hook),
 'public guard must load AFTER all renderers');
const code=read('js/atlas-public-ui-guard.js');
assert(code.includes('MutationObserver'),'public guard must observe future rendered content');
assert(code.includes('characterData:true')&&code.includes('subtree:true'));
assert(code.includes("'title','aria-label','placeholder'"));
assert(!code.includes('source_urls=')&&!code.includes('geo_precision='),
 'UI guard must not edit original archive source/precision');
for(const p of ['AGENTS.md','docs/READER_PUBLIC_COPY_POLICY.md','.github/pull_request_template.md']){
 assert(read(p).includes('读者'),p+' missing reader-facing restrictions');
}
console.log('PASS atlas47: '+examples.length+' forbidden variants filtered, seven historical facts preserved; live DOM guard, future-agent policy and source evidence intact.');

for(const s of [
 '1894年保护地制度不能直接用现代国界显示为当时全部实控领土。',
 '不能把议员要求的统计量误认为政府已经报告的实绩。',
 '同一时期不同被告受到的指控、判决及处理方式有所区别，不能把所有当地抵抗者归入一份统一判决统计。',
 '不能编造当年已剥夺的全部寺庙土地面积。'
])assert.equal(reader.narrative(s),'',s);
assert.equal(reader.narrative('英国于1894年建立保护地。不能把现代国界画成历史边界。'),'英国于1894年建立保护地。');
assert.equal(reader.narrative('[[E19-TEST|英军攻占城镇]]。地图不代表全部实控领土。'),'[[E19-TEST|英军攻占城镇]]。');
assert.equal(reader.narrative('苏格兰王国始终保持独立。英国未取得该地的主权。'),'苏格兰王国始终保持独立。英国未取得该地的主权。');
const storyCode=read('js/history-stories.js');
assert(!storyCode.includes("return clean||String(text||'')"));
assert(!/esc\([^)]*\.warning\)/.test(storyCode));
assert(storyCode.includes('map(p=>readerFriendly(p)).filter(Boolean)'));

for(const s of ['本专题仅说明历史地理和权力结构。','本研究参考了现代资料。','地图只显示英军据点。','这一事件在地图上标为当地历史地点。','GIS绘图保留原有参考区。'])assert.equal(reader.narrative(s),'',s);
for(const s of ['原案判决后，殖民法院宣布没收土地。','本批货物从印度运往英国。','法令规定被奴役者不能自由迁徙。','史学家对实际人数有不同看法。'])assert.equal(reader.narrative(s),s,s);
assert.match(reader.narrative('英国于1894年建立保护地，[[E19-TEST|英军攻占城镇]]，地图不代表实控领土。'),/\[\[E19-TEST\|英军攻占城镇\]\]/);


// Reader-flow regressions: detached asynchronous loads and delayed clicks must
// not replace a more recent view. Keep the navigation and history-data contracts.
{
 const appCode=read('app.js'),storyCode=read('js/history-stories.js');
 assert(appCode.includes('function cancelEventListClick()'));
 assert(appCode.includes('node.isConnected&&!workspace.classList.contains'));
 assert(appCode.includes('setYear:v=>{stopPlay();setYear(v)}'));
 assert(appCode.includes('pause:()=>stopPlay()'));
 assert(storyCode.includes('loading?.isConnected&&container.firstElementChild===loading'));
 assert.equal((storyCode.match(/if\(!stillCurrent\(\)\)return;/g)||[]).length,2);
 assert(storyCode.includes('anchor.isConnected&&activeBody().contains(anchor)'));
 assert(storyCode.includes("if(e.key==='Escape'){cancelPendingClick();closePreview();}"));
 assert(storyCode.includes('bridge.pause?.()'));
 assert(appCode.includes('if(ev.detail===0)'));
 assert(storyCode.includes('if(e.detail===0)'));
}

// T088 candidate timeline and GIS captions: retain the original evidence, filter only at render time.
{
 const raw='英国在澳大利亚许可下启动试验计划；群岛为历史地区参考。';
 const fact='英国在澳大利亚许可下启动试验计划';
 for(const s of [raw]){
  assert.equal(reader.clean(s),fact);
  assert.equal(guard.strip(s),fact);
  assert(reader.narrative(s).includes(fact));
  assert(!reader.narrative(s).includes('历史地区参考'));
 }
 const historical='传统土地界线仍存在争议。';
 assert.equal(reader.narrative(historical),historical);
 assert.equal(reader.narrative('原始禁区和传统土地界线尚未核定，地图不填充任何推测区域。'),'');
 const timeline=JSON.parse(read('data/stories/serial/chronology-1950-1959.json'));
 const geo=JSON.parse(read('data/twentieth-century-spatial-1950-1959.geojson'));
 const event=timeline.events.find(x=>x.id==='E20-T088-ISLANDS');
 const feature=geo.features.find(x=>x.id==='e20-t088-islands-reference');
 // Candidate data stays intact. The reader-copy parser and last-line guard are both tested.
 assert(event&&feature);
 for(const s of [event.description,event.short_description,feature.properties.summary_zh]){
  assert.equal(s,raw);
  assert.equal(reader.clean(s),fact);
  assert.equal(guard.strip(s),fact);
 }
}

// Preserve historical legal scope, suppress the editorial boundary note.
{
 const raw='1984年昆士兰实行土地权利制度。州界仅为制度适用背景。';
 const fact='1984年昆士兰实行土地权利制度';
 assert.equal(reader.clean(raw),fact);
 assert.equal(guard.strip(raw),fact);
 assert(guard.isWarning('州界仅为制度适用背景'));
 assert.equal(reader.narrative('州界仅为制度适用背景。'),'');
 assert.equal(reader.clean('昆士兰州土地法适用于该州'),'昆士兰州土地法适用于该州');
}

// T068: preserve the source article, suppress cartographic drafting notes at both render layers.
{
 const article=JSON.parse(read('data/stories/serial/e20-t068-caribbean-labour-1934-1939.json'));
 const raw=article.sections.flatMap(s=>s.paragraphs).join('\n');
 const samples=["圣文森特和牙买加的1935年记录目前仅作为具年事件，不以现代国界或整个岛屿表示警务行动覆盖范围。","现有地理资料支持在布里奇敦标出城市参考点，不支持绘出驱逐过程或抗争行动的精确范围。","地理点仅用于已知聚落和港口城市的定位。"];
 for(const s of samples){assert(raw.includes(s));assert.equal(reader.narrative(s),'',s);assert.equal(reader.clean(s),'',s);assert(guard.isWarning(s));assert.equal(guard.strip(s),'',s);}
 const fact='1937年7月26日殖民行政当局驱逐佩恩。';
 assert.equal(reader.narrative(fact+samples[1]),fact);assert.equal(guard.strip(fact+samples[1]),fact.slice(0,-1));
 assert.equal(reader.narrative('巴巴多斯政府限制了佩恩的政治活动。'),'巴巴多斯政府限制了佩恩的政治活动。');
}

// T068 SK35 event dossier: remove unfinished-research status without touching evidence.
{
 const t=JSON.parse(read('data/stories/serial/chronology-1930-1939.json')).events.find(e=>e.id==='E20-T068-SK35');
 const note='当地劳工诉求与行政处置仍需原卷确认。';
 const fact='英国殖民部1938年回顾记录圣基茨发生导致人员受伤害的动荡';
 assert(t&&t.description.includes(note)&&t.short_description.includes(note));
 assert(guard.isWarning(note));assert.equal(reader.clean(note),'');assert.equal(reader.narrative(note),'');assert.equal(guard.strip(note),'');
 for(const raw of [t.description,t.short_description]){assert.equal(reader.clean(raw),fact);assert.equal(guard.strip(raw),fact);assert(reader.narrative(raw).includes(fact));assert(!reader.narrative(raw).includes('仍需原卷确认'));}
 const historical='1938年殖民政府开始调查当地劳工诉求。';assert.equal(reader.narrative(historical),historical);assert.equal(guard.strip(historical),historical);
}

// The real T068 article uses the Latin spelling, not a Chinese transliteration.
{
 const a=JSON.parse(read('data/stories/serial/e20-t068-caribbean-labour-1934-1939.json'));
 const rendered=a.sections.flatMap(s=>s.paragraphs.map(p=>guard.strip(reader.narrative(p)))).join('\n');
 for(const fact of ['工资','Clement Payne','1937年7月26日遭驱逐'])assert(rendered.includes(fact),fact);
}

// T071: keep source text in the archive, but filter cartography in every reader path.
const t071=JSON.parse(read('data/stories/serial/e20-t071-british-honduras-forest-land-labour-1900-1981.json'));
const productionNotes=[
 '现有议会记录不支持计算交地面积、画出被收回的地块，或把全部税款拖欠归到某一族群。',
 '原资料没有划出一条可用于绘图的历史边界。'
];
const prose071=t071.sections.flatMap(section=>section.paragraphs).join('');
for(const note of productionNotes){
 assert(prose071.includes(note),'retain raw evidence limitations');
 assert(guard.isWarning(note),note);
 assert.equal(reader.clean(note),'',note);
 assert.equal(reader.narrative(note),'',note);
 assert.equal(guard.strip(note),'',note);
}
for(const fact of [
 '国际决议要求推动独立进程，却不是独立日。',
 '英国议会质询没有提供交还土地的面积。',
 '殖民地测量人员画出了已收回的地块。',
 '联合国大会重申伯利兹人民的自决、独立和领土完整。'
]){
 assert(!guard.isWarning(fact),fact);
 assert.equal(reader.narrative(fact+productionNotes[1]),fact);
 assert.equal(guard.strip(fact),fact);
}

// T054: bare archive-verification sentences are not public dossier prose.
for(const [id,file,fact,note] of [
 ['E20-T054-TRADE00','chronology-1900-1909.json','以支持农产品贸易','各设施具体建造日期待原卷核查'],
 ['E20-T054-TAX14','chronology-1910-1919.json','外来农民人头税','具体各法令年份待核']
]){
 const event=JSON.parse(read('data/stories/serial/'+file)).events.find(e=>e.id===id);
 for(const raw of [event.description,event.short_description]){
  assert(raw.includes(note),'preserve the complete raw source description');
  assert(guard.isWarning(raw),note);
  for(const display of [reader.clean,reader.narrative,guard.strip]){
   assert(display(raw).includes(fact),fact);
   assert(!display(raw).includes(note),note);
  }
 }
}
assert.equal(guard.strip('1933年各区建立种用花生储备规则。'),'1933年各区建立种用花生储备规则。');


// The persistent legend, settings and modern basemap note are reader controls.
// Their rendered text must survive the public-copy guard without exception rules.
const atlasHtmlForLabels=read('index.html');
const atlasReaderLabels=[
 atlasHtmlForLabels.match(/<small id="modernBasemapNote">([^<]+)<\/small>/)?.[1],
 atlasHtmlForLabels.match(/atlas-legend-certainty[^>]*>\s*<i[^>]*><\/i>\s*<span>([^<]+)<\/span>/)?.[1],
 atlasHtmlForLabels.match(/<strong>虚线<\/strong>([^<]+)<\/span>/)?.[1]
];
for(const label of atlasReaderLabels){
 assert(label?.trim(),'missing atlas reader label');
 assert.equal(guard.strip(label),label,'atlas reader label was removed during rendering');
}


// Editor98: public route projection is distinct from the immutable geometry
// and archive-note contract. Preserve historical denial, dates and source
// variants rather than stripping words like 非 and 不详.
for(const s of ['当地并非英国领土。','日本保有主权，不是英国殖民领土。',
 '孟加拉鸦片输华贸易走廊','1498年船队去向不详。',
 '两份名册的日期异文仍有争议。','1767年法令规定非自由劳工不得离开庄园。']){
 assert.equal(guard.strip(s),s,s);
 assert.equal(reader.narrative(s),s,s);
 assert.equal(reader.clean(s),s.replace(/。$/,''),s);
}
for(const s of ['公开初稿 · 史料独立复核尚未完成','含预览章节']){
 assert(guard.isWarning(s),s);
 assert.equal(guard.strip(s),'',s);
}
assert.equal(reader.routeTitle('1497年航行方向示意','route1497'),'1497年卡博特航行');
assert.equal(reader.routeTitle('孟加拉鸦片输华贸易走廊｜加尔各答 → 珠江口外海','LR01'),
 '孟加拉鸦片输华贸易走廊｜加尔各答 → 珠江口外海');
const routeFixtures=[
 ['data/historical-routes-batch19.json','B19-1866-GREAT-EASTERN-VALENTIA-HEARTS-CONTENT',
  ['7月27日','7月28日','具体时刻有差异','7月23日后至纽芬兰外海的逐日航经位置不详','两端为电缆登陆地']],
 ['data/historical-routes-batch14.json','B14-1824-COLUMBUS-QUEBEC-LONDON',['PAF7709','1824年11月2日','Lloyd’s List','12月12日','Clarence']],
 ['data/historical-routes-batch17.json','B17-1793-HINDOSTAN-CHUSAN-TAKU',
  ['4/5日','异文','礼仪争议','继续行使中国主权','Add MS 35174']],
 ['data/historical-routes-batch16.json','B16-1948-EMPIRE-WINDRUSH-TRINIDAD-TILBURY',
  ['6月21日','6月22日','异文','492','802']],
 ['data/historical-routes-batch13.json','B13-1916-SUTLEJ-V-CALCUTTA-MADRAS-FIJI',
  ['11月11日','11月2日','异文','印度移民站填制','1月1日','1月2日']],
 ['data/long-running-routes.json','LR01',['贸易走廊','Jamesina','Red Rover','Sylph','1839年清廷禁烟']]
];
for(const [file,id,positives] of routeFixtures){
 const r=JSON.parse(read(file)).routes.find(x=>x.id===id),before=JSON.stringify(r);
 assert(r,id);
 const visible=guard.strip(reader.routeNarrative(r));
 for(const p of positives)assert(visible.includes(p),id+' lost '+p);
 for(const n of ['方向示意','不是船舶实际航迹','中途未证段留空','原表未读','未读手稿原页','不公布个人名册','不硬定人数','未读该期原页'])
  assert(!visible.includes(n),id+' leaked '+n);
 assert.equal(JSON.stringify(r),before,'reader projection mutated private source/geometry');
 if(id==='LR01'){
  assert(r.gap_notes.length===0&&r.segments.length===1);
  for(const o of r.observations)assert(!/(?:未见原日志|当次货单及卸货未核|本次交割账未核)/.test(reader.routeLocator(o.locator)));
  assert(reader.routeLocator(r.observations[0].locator).includes('具体日期异文'));
 }
}
assert.equal(reader.routeNarrative({note:'双方对某地主权存在争议。原档航海日志记船队去向不详。本线为方向示意。这不是船舶实际航迹。'}),
 '双方对某地主权存在争议。原档航海日志记船队去向不详。');
console.log('PASS Editor98 reader-only route projection, actual historical variants, private geometry and review status intact.');

assert.equal(reader.routeDateLabel('1774年启航的船次（1775年2月22日返英）；中间航段确切日期未核'),'1774年启航的船次（1775年2月22日返英）；中间航段日期不详');
assert.equal(reader.publicTitle('地方贸易与政治 · 公开初稿'),'地方贸易与政治');
assert.equal(reader.publicTitle('1730年当地政权仍有独立主权'),'1730年当地政权仍有独立主权');
