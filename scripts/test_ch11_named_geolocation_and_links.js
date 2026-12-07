#!/usr/bin/env node
'use strict';
// Test the geographical fidelity of new chapter 11 city and region references,
// and ensure historical action links never become territorial geometries.
const assert=require('node:assert/strict');
const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm');
const root=path.resolve(__dirname,'..'),read=p=>JSON.parse(fs.readFileSync(path.join(root,p),'utf8'));
const a=read('data/atlas-1590-1599.json'),notes=read('data/chapter11-detail-notes.json');
const geo=read('data/ch11-action-links-1590-1599.geojson'),sources=new Set(a.sources.map(s=>s.id));
const app=fs.readFileSync(path.join(root,'app.js'),'utf8');
new vm.Script(app,{filename:'app.js'});
const indexed=new Map(a.events.map(e=>[e.id,e]));
assert.ok(a.events.length>=39,'All verified city and 1590 Ballymote events retained');assert.ok(indexed.has('GAP1597-FAIAL'),'Independent 1597 raid must be preserved');
const verified=['E001','E002','E004','E008','E009','E010','E013','E018','E020','E023','E024','E026','E029','E033','E035','E036'].map(s=>'1590S-'+s);
assert.equal(verified.length,16);
// Exact original geographic limitations retained in research metadata; exact reviewed reader wording.
const reviewed={
  "1590S-E001": {
    "limit": "莫纳汉是土地重分行政活动涉及的具名领地；当年处决地点未确定，今莫纳汉城镇参考点绝不代表绞刑地点或被分割地界。",
    "geography": "莫纳汉领地涉及土地重分；当年处决地点不详。现代地理参考坐标：莫纳汉今Monaghan城镇为县域参照。"
  },
  "1590S-E002": {
    "limit": "1590年军队扫荡遍及西布雷夫尼；只定位相应现代利特里姆地区，不知道英军每次焚村和杀戮的具体村落，也不意味着整个郡都受到破坏。",
    "geography": "1590年军队扫荡西布雷夫尼（今利特里姆郡一带）；具体遭焚村庄不详。现代地理参考坐标：今利特里姆郡一带为西布雷夫尼的地区参照。"
  },
  "1590S-E004": {
    "limit": "史料明确奥罗克被押往伦敦处决，但此现代伦敦城市点不等于当年刑场地址。",
    "geography": "奥罗克被押往伦敦处决。现代地理参考坐标：伦敦今城市位置为参照。"
  },
  "1590S-E008": {
    "limit": "编年史记载罗斯康芒法庭处死奥康纳·罗伊；现代城镇中心只定位罗斯康芒，不是已核实的16世纪法庭或绞刑地点。",
    "geography": "编年史记载罗斯康芒法庭处死奥康纳·罗伊。现代地理参考坐标：罗斯康芒今城镇为参照。"
  },
  "1590S-E009": {
    "limit": "巴西国家图书馆证实卡文迪什舰队离开桑托斯后在圣维森特焚掠；这个现代城址仅表示历史城镇，不复原被烧毁街道和实际船舶航迹。",
    "geography": "巴西国家图书馆证实卡文迪什舰队离开桑托斯后在圣维森特焚掠。现代地理参考坐标：巴西圣保罗州São Vicente今城镇为参照。"
  },
  "1590S-E010": {
    "limit": "英王政府企图在弗马纳推进司法权属于地区事件；缺司法官实际办公处资料，不应将现代区域参考点宣传为当年驻军或法院。",
    "geography": "英王政府企图在弗马纳推进司法权。现代地理参考坐标：今弗马纳郡中心为地区参照。"
  },
  "1590S-E013": {
    "limit": "现代研究指出渡口定位存在Drumane与Sessiagh等分歧；坐标只代表阿尼河一处常用地区参考，不能据此断言战场实测中心。",
    "geography": "阿尼河渡口位置有Drumane与Sessiagh等不同说法。现代地理参考坐标：阿尼河渡口附近为争议战场的地区参照。"
  },
  "1590S-E018": {
    "limit": "1595年的军事交战与克朗蒂布雷特具名地区关联明确；村镇中心不等于伏击队形、战壕或死伤分布。",
    "geography": "1595年的军事交战发生于克朗蒂布雷特地区。现代地理参考坐标：Clontibret今村镇为参照。"
  },
  "1590S-E020": {
    "limit": "英军在法鲁夺取主教藏书这一地点明确，城市中心不能当作16世纪主教藏书馆或被焚建筑坐标。",
    "geography": "英军在法鲁夺取主教藏书。现代地理参考坐标：Faro今城市为参照。"
  },
  "1590S-E023": {
    "limit": "1597年奥唐奈军队在阿森赖周边活动；现代城镇参考点既不主张英军袭城，也不声称周围全部牲畜被夺。",
    "geography": "1597年奥唐奈军队在阿森赖周边活动。现代地理参考坐标：Athenry今城镇为参照。"
  },
  "1590S-E024": {
    "limit": "史料明确阿马英王驻军遭围困；现代城区定位不等于包围线、军营边界或城市全部被占领。",
    "geography": "阿马英王驻军遭围困。现代地理参考坐标：Armagh今城市为参照。"
  },
  "1590S-E026": {
    "limit": "1598年芒斯特广泛出现反殖民庄园起义，点只代表具名省份；项目另有省级虚线研究面，不能把区域中心当单一战斗地点或推断全省遭焚。",
    "geography": "芒斯特多个地区爆发反殖民庄园起义。现代地理参考坐标：今芒斯特省为地区参照。"
  },
  "1590S-E029": {
    "limit": "军事史研究证明英军从阿马出发前往布莱克沃特，沿途遭爱尔兰联军击溃；地面考古对具体阵地仍在研究，此点仅用于战役大致位置。",
    "geography": "英军从阿马出发前往布莱克沃特，沿途遭爱尔兰联军击溃；具体阵地仍有考古研究。现代地理参考坐标：阿马至布莱克沃特通道附近为地区参照。"
  },
  "1590S-E033": {
    "limit": "1599年英军在博伊尔附近柯鲁山隘遭伏击；现代通道参考位置不能当作确切伏击地点或部队队列。",
    "geography": "1599年英军在博伊尔附近柯鲁山隘遭伏击。现代地理参考坐标：博伊尔附近Curlew Pass为参照。"
  },
  "1590S-E035": {
    "limit": "史料记载卡斯尔梅因英军堡垒失守；现代城镇参考点不代表已识别的都铎时代驻堡围墙。",
    "geography": "卡斯尔梅因英军堡垒失守。现代地理参考坐标：今凯里郡Castlemaine城镇为参照。"
  },
  "1590S-E036": {
    "limit": "编年史记载洛赫格尔附近英军驻堡被夺；该湖参考点不是已经勘测的历史堡垒位置，且更不能把整座湖当被占领区。",
    "geography": "洛赫格尔附近英军驻堡被夺。现代地理参考坐标：Lough Gur湖泊地区为参照。"
  }
};
for(const id of verified){
 const e=indexed.get(id),note=notes.records[id];
 assert.ok(e&&note,'Missing '+id);
 assert.ok(Number.isFinite(e.lat)&&Number.isFinite(e.lng)&&Math.abs(e.lat)<=90&&Math.abs(e.lng)<=180,id+' bad modern locator');
 assert.ok(e.position_type&&e.geo_precision&&e.geolocation_limit_zh.length>30,id+' no modern reference precision');
 assert.equal(e.position_is_historical_survey,false,id+' site may not masquerade as Tudor GPS');
 assert.equal(e.exclude_point_buffer_from_area_statistics,true,id+' no radius/area');
 assert.ok(e.geolocation_reference_url.startsWith('https://'),id+' no source for modern locale');
 assert.ok(note.geography.includes('现代地理参考坐标'),id+' dossier not updated');
 assert.equal(e.geolocation_limit_zh,reviewed[id].limit,id+' original geographic limitation altered');
 assert.equal(note.geography,reviewed[id].geography,id+' reviewed named place altered');
 assert.ok(note.source_links.some(s=>s.url===e.geolocation_reference_url),id+' source missing in dossier');
 assert.equal(note.historical_site_survey_verified,false,id+' false survey');
}
assert.deepEqual(a.events.filter(e=>e.lat===null).map(e=>e.id),
 ['1590S-E006','1590S-E007','1590S-E034','DOM1596-ELIZABETH-AFRICANS-REMOVAL-ORDER','DOM1598-ELIZABETH-POOR-RELIEF-ACT','DOM1598-ELIZABETH-ROGUES-PUNISHMENT-ACT','IR1595-ROYAL-SEIZE-TRAITOR-CHATTELS','IR1595-ROYAL-POWDER-TRADE-RESTRICTION','IR1595-ROYAL-CORN-CARRIAGE-BAN','IR1596-ROYAL-PROHIBIT-SOLDIER-EXTORTION','IR1599-ELIZABETH-REVOKES-ESSEX-KNIGHTHOODS','ARM1595-CORNWALL-SPANISH-RAID','ARM1596-SPANISH-EXPEDITION-STORM','ARM1597-SPANISH-EXPEDITION-STORM','DOM1591-LANCASHIRE-RECUSANCY-REPORT','DOM1593-CATHOLIC-RECUSANTS-FIVE-MILE-LAW','DOM1593-RELIGION-CONVENTICLES-ACT','DOM1594-BURGHLEY-RECUSANT-SEIZURE-PLANS','BRI1590-CHARLES-PRIZE-AT-SEA','BRI1590-AFRICANS-SENT-SPAIN','IR1590-ROYAL-MARTIAL-LAW-RESTRAINT']);
assert.equal(geo.features.length,2);
assert.equal(geo.metadata.actual_territorial_geometries,0);
assert.equal(geo.metadata.area_statistics_prohibited,true);
for(const f of geo.features){
 const p=f.properties;assert.equal(f.geometry.type,'LineString');assert.equal(p.map_layer,'territory');
 assert.ok(p.source_ids.length>0&&p.source_ids.every(s=>sources.has(s)));
 assert.ok(p.source_urls?.every(u=>u.startsWith('https://')));
 assert.ok(p.related_event_ids?.length>0&&p.related_event_ids.every(id=>indexed.has(id)));
 assert.equal(p.start_year,p.end_year);assert.equal(p.territorial_claim,false);
 assert.equal(p.historical_boundary_confirmed,false);assert.equal(p.fill_authorized,false);
 assert.equal(p.area_sqkm,null);assert.equal(p.exclude_from_area_aggregation,true);
 assert.equal(p.sequence_only,true);assert.equal(p.material_impacts_not_assumed_between_waypoints,true);
 assert.ok(f.geometry.coordinates.length>=2);
}
const s1=geo.features.find(f=>f.id==='1592-cavendish-santos-sao-vicente-documented-attack-sequence');
const s2=geo.features.find(f=>f.id==='1598-armagh-yellow-ford-blackwater-relief-defeat-order');
assert.ok(s1&&s2);assert.equal(s1.properties.start_year,1592);
assert.equal(s2.properties.start_year,1598);
for(const [f,ids] of [[s1,['E005','E009']],[s2,['E024','E029','E028']]]){
 assert.deepEqual(f.geometry.coordinates,ids.map(id=>{
  const e=indexed.get('1590S-'+id);return [e.lng,e.lat];
 }),'New line endpoints must agree exactly with published chapter events');
}
assert.ok(app.includes("chapter11ActionLinks=linksData;"));
assert.ok(app.includes('window.atlasReadActionLinks=()=>Object.freeze('), 'Browser must have immutable observability hook');
const renderer=app.slice(app.indexOf('function renderChapter11ActionLinks(){'),app.indexOf('function renderNineYearsWarImpact(){'));
assert.ok(renderer.includes('groups.chapter11ActionLinks.clearLayers()'));
assert.ok(renderer.includes("!$('toggleTerritorialFootprints').checked")&&renderer.includes("!$('toggleControlAreas').checked"));
assert.ok(renderer.includes('p.start_year!==year||p.end_year!==year'));
assert.ok(renderer.includes('atlas-ch11-brazil-two-town-link')&&renderer.includes('atlas-ch11-yellow-ford-relief-link'));
assert.ok(renderer.includes("openTerritoryDossier(feat,'linked-action')"));
const refresh=app.slice(app.indexOf('function refreshHistoricalLayers(){'),app.indexOf("$('toggleHypotheses').addEventListener"));
assert.ok(refresh.includes('renderChapter11ActionLinks();'),'Territory checkbox must switch links');
assert.ok(fs.readFileSync(path.join(root,'index.html'),'utf8').includes('app.js?v=atlas46-click-notes-20261112'));
console.log('PASS chapter11: 16 named events located, 3 genuinely unresolved, 2 sourced non-territorial action-order lines');
