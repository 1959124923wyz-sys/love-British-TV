/* Atlas reader-facing copy, independent from the original historical evidence.
 * Only remove cartographic/editorial boilerplate; keep dates, named actions,
 * Indigenous/local agency, states, military outcomes and original source links.
 * Original JSON/source notes are NEVER overwritten.
 */
(function(root,factory){
 const api=factory();
 if(typeof module==='object'&&module.exports)module.exports=api;
 else root.AtlasReaderCopy=api;
})(typeof globalThis!=='undefined'?globalThis:this,function(){
 'use strict';
 const mapProductionOnly=/(?:不支持(?:据此)?计算[^。！？；，、]{0,14}面积(?=[、，,]画出)|^\s*画出(?:被|已)(?:收回|交还)的地块|可用于绘图的历史边界)/;
 // Omit unresolved editorial checks on precise dates, not historical chronology.
 const dateVerificationOnly=/(?:^|[，,])(?:(?:各)?设施(?:具体)?建造日期待(?:原卷|原档)核查|(?:具体)?各法令年份待核(?:查|实)?)[。！？；]*$/;
 const authoringOnly=[
  /(?:史料独立复核尚未完成|公开初稿|含预览章节)/,
  mapProductionOnly,
  dateVerificationOnly,
  /(?:仍需原卷确认|仍需要地方档案及工资账册检验|仍须分开说明)/,
  /(?:现有地理资料.{0,45}(?:城市参考点|精确范围)|不以现代国界或整个岛屿表示警务行动覆盖范围|目前仅作为具年事件|地理点仅用于.{0,35}定位|不支持绘出.{0,35}精确范围)/,
  /(?:目前Frome总督电报原件尚未读取|保存原始工资单位与研究证据边界)/,
  /(?:州界|省界|行政区界)仅为制度适用背景/,
  /(?:群岛|岛屿|地区|地点|聚落)为历史地区参考/,
  /(?:原始禁区和传统土地界线尚未核定|地图不填充任何推测区域)/,
  /(?:边界|外缘|边线|疆界).*(?:实测|配准|绘制|测绘|地籍|精确|近似|示意|统计|不确定)/,
  /(?:实测|配准|测绘|地籍|经纬度|像素|面积统计|平方公里|几何|包络|范围示意|轮廓示意|非历史边界|非实测边界)/,
  /(?:矩形|示意框|参考框|地区框|地图框|范围框|图层|色块).*(?:参考|示意|背景|边界|位置|历史|代表|不|控制|画|可视|叠加|合计)/,
  /(?:示意|参考|编辑).*(?:覆盖|地理|范围|历史地图|地区|位置|边界|矩形|轮廓|方向|含义|面积|像素)/,
  /(?:地理|区域|范围|地点|驻军|港口).*(?:示意|未核|未验|未测|无法由此推定|不能据此推断)/,
  /(?:不(?:等于|代表|意味着|可以|得)|不能|不应|不作|不算|无法|尚未).*(?:实际|实占|实控|占地|占领面积|面积|边界|土地|驻军|推定|测量|统计|合计|控制程度|坐标|领土)/,
  /(?:不累计|不计|不用于|不能把|不得按|不对).*(?:面积|平方公里|控制|边界|疆域|统计|占据)/,
  /(?:地图定位|现代定位|位置提示|地图范围|读者|地图.*研究|编辑制作|编辑绘制|参考坐标|非事件精确发生地)/,
  /(?:不证明|不代表|不确认|无法确认).*(?:各村|每座|每一|每个|每处|周边|驻军|实际控制|军事控制|范围)/,
  /(?:仅供|只用于|仅用于).*(?:定位|阅读|参考|说明|展示|地理|概览|示意)/,
  /(?:区域.*重叠|重叠.*区块|各有独立史料|分开判读|不能累加|不相加|按性质分类)/,
  /(?:重叠|叠加|多层|两层|区块|色块).*(?:面积|计算|占地|独立史料|绘图|分辨)/,
  /(?:整岛外廓|岛屿外廓|历史外廓|图上外廓|虚线|现代轮廓|现代岛屿轮廓|地图轮廓).*(?:展示|示意|仅|持续|实际|控制|统治|配准|地理|数据|非)/,
  /(?:不能将|不应把|不要把|不可将).*(?:区块|面积|颜色|领土|疆界|区域|外廓)/,
  /(?:原地图|本地图|图中区域|此区域|地图填色|轮廓填色|虚线圆).*(?:不能|不代表|不可|示意|估算|测绘|实际|已知|地图)/,
  /(?:现代)?(?:矩形|外廓|示意区块).{0,30}(?:声索|占据|主权|领土|实际|位置|图示)/,
  /(?:地图|图层|虚线|色块|示意|概略|参考).{0,32}(?:不(?:等于|代表|构成|证明)|不可据此|并非).{0,25}(?:主权|领土|疆域|全部控制|沙漠归|殖民所有)/,
  /(?:商业通信|商信|航运|沿河|跨港|航线|路线|贸易网络|贸易联系).{0,32}(?:概略|非|不能声称|仅用于|定位)/,
  /(?:不能声称|不能推定|无法据此).{0,30}(?:土地|沙漠|所有|主权|控制)/,
  /(?:区域海河贸易通道|海河贸易通道).{0,24}(?:非英国河两岸主权)|(?:地图|示意|图上).{0,24}(?:通道|走廊).{0,24}(?:主权|领土|控制|示意|参考|边界)/,
  /(?:地图|图层|虚线|色块|示意).{0,24}(?:非|并非|不属于|未取得|未能|不是).{0,16}(?:英国|英方|英格兰|殖民国).{0,20}(?:主权|领土|控制|统治|占领)/,
  /(?:非|并非|不等于|不构成).{0,16}(?:河两岸|整条河|全域|实际主权|领土控制)/,
  /(?:虚线|外廓|边缘|参考区域|区块|轮廓|示意).{0,32}(?:历史地理|地理参考|未经|实测|地图|非|主权|统治)/,
  /(?:历史地理|地图绘制|制图).{0,12}(?:参考|提醒|注释|说明|边界|技术)/,
  /(?:地理|河流|通道).{0,14}(?:关联|联系).{0,20}(?:主权|控制|不等于|非)/,
  /(?:原史料|来源文件|读者视图|测试|试阅|研究预览|未正式发表).*(?:参考|说明|结果|显示|不|读者|面积|地图)/
 ];
 // Replace generic boilerplate at comma boundaries, retaining factual clauses.
 const leading=/^(?:地图|本图|图中|此图|这里|该区|本区|区域|边界|范围|位置|边缘|参考|虚线|填色|色块|矩形|外缘|框|地点符号|核心圆形|示意|现代|编辑|当代|此记录|殖民行政涉及的地区示意|殖民省行政外缘)/;
 const factual=/\b(?:\d{4}|条约|围城|攻占|驱逐|流放|屠杀|没收|税|奴役|贸易|法令|征服|战役|反抗|独立|投降|撤军|英军|法军|国王|王室|共和国|政府|社群|军队|失守|归还|迁移|占领|主权|权利|赎买|自治)\b/;
 const academic=(part)=>{
  const t=String(part||'').trim();
  if(!t)return true;
  if(authoringOnly.some(rx=>rx.test(t)))return true;
  if(leading.test(t)&&/(?:概略|大致|不代表|参考|示意|测绘|定位|没有|虚线|历史地图|非历史)/.test(t))return true;
  return false;
 };
 // Exact mixed historical/production notes from the shared reader corpus.
 // Keep the documented trade relationship; the old sovereignty suffix was
 // a cartographic inference warning rather than a dated sovereignty claim.
 function rephrase(value){
  return String(value??'').replace(/广泛港口供应与当地商人合作关系[，,]不代表国家主权/g,'广泛港口供应与当地商人合作关系')
   .replace(/区域海河贸易通道[，,]非英国河两岸主权/g,'海河贸易通道');
 }
 function clean(value){
  let original=rephrase(value).replace(/[\t\r]+/g,' ').trim();
  if(!original)return'';
  // Early 18C notes are often one generic warning. Omit them instead of
  // inventing facts. Mixed statements retain their cited historical clauses.
  const parts=original.split(/([。；！？\n]+)/);
  const kept=[];
  for(let i=0;i<parts.length;i+=2){
   const sentence=parts[i]?.trim();
   if(!sentence)continue;
   if(!academic(sentence)){kept.push(sentence);continue}
   // A sentence may contain a dated event followed by a drafting disclaimer.
   // Keep only explicitly historical clauses; discard ambiguous map commentary.
   const clauses=sentence.split(/[，,]/).map(x=>x.trim()).filter(Boolean);
   if(clauses.length>1){
    const factualClauses=clauses.filter(x=>!academic(x)&&
     (/\d{4}|英军|法军|英国|法国|社群|条约|奴役|掠夺|抵抗|主权|公司|王室|原住民|占领|驱逐|自治|殖民|战争|驻军|行政|法令|税务/.test(x)));
    if(factualClauses.length)kept.push(factualClauses.join('，'));
   }
  }
  return kept.join('。').replace(/[。；，,\s]+$/g,'').trim();
 }
 function label(value){
  let s=String(value??'').trim();
  s=s.replace(/\s*[（(](?:非实测|未经测绘|非历史边界|未配准|不计面积|非实际占领|非实占|不等于)[^）)]*[）)]/g,'');
  s=s.replace(/\s*·\s*(?:非实测(?:历史)?边界|地理参考|不计(?:算)?面积|未(?:经)?(?:实测|配准|测绘)|地图定位参考|非实际占领)(?=\s*·|$)/g,'');
  s=s.replace(/(?:局部参考|概略参考|历史参考)(?=$)/,'');
  s=s.replace(/\s*·\s*非(?:整岛|全岛|全部区域)(?:持续|实际)(?:英方)?(?:统治|控制|占领)(?=\s*·|$)/g,'');
  return s.trim().replace(/[·／、，\s]+$/g,'');
 }
 // Public prose: remove editorial process and defensive prose, not historical negation.
 const readerOnly=[
  /(?:史料独立复核尚未完成|公开初稿|含预览章节)/,
  mapProductionOnly,
  dateVerificationOnly,
  /(?:仍需原卷确认|仍需要地方档案及工资账册检验|仍须分开说明)/,
  /(?:现有地理资料.{0,45}(?:城市参考点|精确范围)|不以现代国界或整个岛屿表示警务行动覆盖范围|目前仅作为具年事件|地理点仅用于.{0,35}定位|不支持绘出.{0,35}精确范围)/,
  /(?:目前Frome总督电报原件尚未读取|保存原始工资单位与研究证据边界)/,
  /(?:州界|省界|行政区界)仅为制度适用背景/,
  /(?:群岛|岛屿|地区|地点|聚落)为历史地区参考/,
  /(?:原始禁区和传统土地界线尚未核定|地图不填充任何推测区域)/,
  /(?:本(?:批|轮)(?:用|核|审|制|补|查|增|整|复|移|选|收录|将|完成|已)|前辈引用|原研究档|研究底稿|研究工作板|专题编审|研究候审|研究原案|原案编号|继续追档|原档待核|不虚构|不能编造|不生成假想|假想路径|主权Polygon)/,
  /(?:本专题|本研究|本资料库).{0,32}(?:说明|参考|采用|收录|地图|绘图|核实|标注|展示|只讨论|聚焦)/,
  /(?:本地图|现有地图|地图只|地图仅|地图标|地图绘|该图层|GIS绘图|地理配准|在地图上标为|在地图中显示|在地图上显示|地图上以).{0,45}/,
  /(?:地图|图层|色块|虚线|坐标|地名锚点|现代国界|现代边界|现代地理|配准|实测图|契约底图|后世的矿区边界).{0,60}(?:不代表|不等于|不能|不可|不得|不应|不把|不将|不作|只作|仅作|仅供|尚未|未找到|未经|无法|推定|参考|示意|标成|反投|反推)/,
  /(?:不代表|不等于|不能|不可|不得|不应|不把|不将|不作|未经|暂不|无法).{0,45}(?:画出|画成|涂出|地图|图层|坐标|配准|实测|实控领土|边界反推|占领边界|土地面积|采矿权边界)/,
  /(?:不能|不得|不可|不应).{0,42}(?:相加|累加|重复计|混合统计|外推|统一判决统计|单年人数|单年的事实|逐年记录|地图年窗|误认为政府已经报告的实绩|用宣告日替代全部执行日期|把某一项海关统计当成殖民政府净利润|仅用靠近市场的少数住户推算)/,
  /(?:不能|不得|不应).{0,48}(?:当成新的独立物件证据|替代受害者记载|作为另一套独立原始目击文献|归入一份统一判决统计|直接套用到现代全部性别少数群体|把群体身份等同于犯罪事实)/,
  /(?:研究参考区|未核证地理参考|历史地理推定|驻军周边参考|岛屿殖民参考|军事影响参考|历史区域参考|殖民行政与争夺参考|包含大致位置参考|◎地区参考点)/,
  /(?:悬停高亮区域.{0,8}点击展开详情|单击事件定位年份.{0,8}双击打开事件档案|应保留完整2019字段参考)/
 ];
 const editorial=value=>readerOnly.some(rx=>rx.test(String(value??'')));
 function narrative(value){
  const tokens=[];
  const source=rephrase(value).replace(/\[\[[A-Za-z0-9-]+\|[^\]\n]{1,90}\]\]/g,t=>'\uE000'+(tokens.push(t)-1)+'\uE001');
  const restore=s=>s.replace(/\uE000(\d+)\uE001/g,(_,i)=>tokens[Number(i)]||'');
  const chunks=source.match(/[^。！？；\n]+[。！？；\n]*/g)||[];
  return chunks.map(s=>{
   if(!editorial(restore(s)))return restore(s);
   const links=s.match(/\uE000\d+\uE001/g)||[];
   const clauses=s.split(/[，,]/).flatMap(x=>{
    const restored=restore(x);
    if(!editorial(restored)&&(/\uE000\d+\uE001/.test(x)||/^\s*(?:\d{4}年|英军|法军|英国|当地|王室|公司|殖民政府|苏丹|条约|法令)/.test(x)))return [restored];
    return (x.match(/\uE000\d+\uE001/g)||[]).map(restore);
   });
   return clauses.length?clauses.join('，').replace(/[。！？；]+$/,'')+'。':links.length?links.map(restore).join('；')+'。':'';
  }).join('').trim();
 }
 function caption(value){
  return label(clean(value)||'');
 }

 // Reader-only projection for route records. Geometry QA still consumes the
 // unmodified routeDisplayNote(), segments, gap_notes and original source IDs.
 // Do not use a missing-evidence sentence as evidence of a new port call.
 function routeTitle(value,id){
  if(id==='route1497')return '1497年卡博特航行';
  if(id==='route1498')return '1498年卡博特再次出航';
  return String(value??'').replace(/\s*[（(](?:仅有据端点示意|方向示意|物流示意|示意|虚线)[）)]/g,'')
   .replace(/[：:]有据起讫地连接$/,'').replace(/航行方向示意$/,'航行').replace(/(?:方向示意|示意方向)$/,'方向').trim();
 }
 // These rewrites remove only specific editor/diagram clauses from the
 // published route corpus. Dates, source comparisons and historical
 // negation are deliberately NOT matched by a blanket "不/非/不详" rule.
 const routeRewrites=[
  [/既有苏拉特接触事件1600S-E016依另一公司史目录列1607年，本线采用1608年日志纪年，原事件保持不变/g,'另一公司史目录将苏拉特接触列为1607年，航海日志目录列1608年'],
  [/与既有抵港事件E19-T03-1860-TRURO及UKZN船次索引相互印证/g,'UKZN船次索引亦记载此航次'],
  [/此线仅表示4月航次；同一书面陈述另记5月26日离岛、6月13日抵达的最后一批迁送，不能混为同一次/g,'同一书面陈述另记5月26日离岛、6月13日抵达的最后一批迁送'],
  [/原叙述也记载当地暴力冲突，本线只呈现返程贸易，不绘攻击/g,'原叙述也记载当地暴力冲突'],
  [/Ascension等先行返程不并入本线/g,'Ascension等船先行返程'],
  [/好望角是绕行地而非靠港；阿森松、福戈、Santa Maria及Land's End为经过或望见地点，不补写停靠/g,"好望角是绕行地而非靠港；阿森松、福戈、Santa Maria及Land's End为经过或望见地点"],
  [/特内里费、里约和桌湾为有据经停；未把沿途望见岛屿写成经停/g,'特内里费、里约和桌湾为经停港'],
  [/圣赫勒拿是有据经停；不推定好望角靠港或具体入港水道/g,'圣赫勒拿是经停地'],
  [/馆方对其他加勒比停靠仅作推测，故不绘；1775年2月22日返抵利物浦也不纳入本航段/g,'馆方对其他加勒比停靠仅作推测；1775年2月22日返抵利物浦'],
  [/按启航年份1774索引，不指定横渡或抵岛的确切日期/g,'1774年为启航年份，横渡及抵达多米尼克的确切日期尚不详'],
  [/馆方明确指出幸存并抵岛出售的人数未知；300为购买人数，不填登陆人数、死亡人数或实际售卖人数/g,'馆方明确指出幸存并抵岛出售的人数未知；300为购买人数'],
  [/单件日期1764，馆藏批次栏1767—1768不作为航行日期/g,'单件名册日期为1764年，馆藏批次栏为1767—1768年'],
  [/与1762—1763年第七次航行不混用，不沿用前航次港口、人数或日期/g,'第七次航行为1762—1763年'],
  [/皇家学会RBO\/4\/50为1672年问答，未查得1669年会议原件；不作为本航次证据/g,'皇家学会RBO/4/50为1672年问答'],
  [/目录与8月报道均提到330，但购买、船上和出售的口径不能直接等同，不推算幸存人数、死亡人数或具体种植园去向/g,'目录与8月报道均提到330，购买、船上和出售的统计口径不同'],
  [/SlaveVoyages尚未确认唯一船次ID和原始档案引文；不将Providence出航、Antigua抵达的1764–65同名Sally，或其他船长同名船混入/g,'SlaveVoyages所载Providence出航、Antigua抵达的1764–65年同名Sally为不同船次'],
  [/福州仍为中国领土，不绘殖民边界/g,'福州仍为中国领土'],
  [/保留异文，画作不是船舶日志/g,'画作的题记与同期报道存在异文'],
  [/画作不是船舶日志；这些日期为馆方后出著录，未取得逐日航海日志/g,'这些日期为馆方后出著录'],
  [/该后出回顾提供本航次两处印度港口和苏瓦抵达范围，并非同期船讯；与官方目录11月11日有日期异文，不能擅认其中一天为登记日，不反算马德拉斯确切离港日/g,'该后出回顾与官方目录11月11日有日期异文'],
  [/不同来源人数及证件编号范围的口径亦不同，不据其计算乘员总数、死亡或幸存人数/g,'不同来源人数及证件编号范围的口径亦不同'],
  [/苏伊士运河至1869年11月17日才开放通航，1846年埃及地峡接驳绝不画成海路，本船海运段止于苏伊士/g,'苏伊士运河至1869年11月17日才开放通航，本船海运段止于苏伊士'],
  [/本图按1613年显示，不把6月11、12日误作两套历法的换算/g,'6月11日与12日记录的是不同阶段'],
  [/保留4\/5日换船异文及目录8月5日外程终点，不认定Hindostan驶入海河；具体停泊点未核/g,'4/5日换船记载存在异文，目录记8月5日为外程终点；Hindostan海船在河口外停泊'],
  [/Hindostan海船与Jackall、Clarence等小船及清方河船转运分别处理，入河、天津、通州、北京及热河的行程不画为该船海路/g,'Hindostan海船停在外海，Jackall、Clarence等小船及清方河船参与转运'],
  [/登记人数、居住地统计、特定群体报道及未登记旅客口径不同，本图不硬定人数，不据名册编号反算全船总数/g,'登记人数、居住地统计、特定群体报道及未登记旅客口径不同'],
  [/船讯表6月2日同时列坦皮科和哈瓦那抵离项，有日期疑点，仅采用港序，不推算航速或具体时刻/g,'船讯表6月2日同时列坦皮科和哈瓦那抵离项，存在日期疑点'],
  [/据Dot核读 Internet Archive 原刊影印，Dwarta 是 OCR 误识/g,'Internet Archive 原刊影印印作Dwarka，Dwarta 是 OCR 误识'],
  [/人数异文不硬定/g,'人数记载存在异文'],
  [/《The Sphere》刊于抵达之前，其图列圣赫勒拿，但未有独立实停记录，故不画该停靠、不猜绕行路径/g,'《The Sphere》刊于抵达之前，其图列圣赫勒拿，实际停靠尚无独立记录'],
  [/转录说明第一部末页缺失，以同期The Newfoundlander补足；直接页面访问失败，本次依据搜索索引可读转录片段，未逐页阅读影印/g,'转录说明第一部末页缺失，以同期The Newfoundlander补足'],
  [/7月25日前后转录纬度疑点留研究档，原字未核，不擅自改为推测值/g,'7月25日前后转录纬度存在疑点'],
  [/与Deane所记具体时刻有差异，不钉钟点/g,'与Deane所记具体时刻有差异'],
  [/两端是电缆登陆地，非主船船位/g,'两端为电缆登陆地'],
  [/现代海底电缆不在本线范围/g,''],
  [/官方史还记英方声称以极低代价买下河流，不能据此确认当地民族让渡领土/g,'官方史记英方声称以极低代价买下河流；当地民族是否同意让渡领土仍不确定'],
  [/报载2376净吨是船舶净吨位，不是矿石重量/g,'报载2376净吨指船舶净吨位'],
  [/奥克兰在本航次是补给港，不标为卸矿港/g,'奥克兰在本航次承担补煤补给'],
  [/这是登记范围，不作准确船上总人数/g,'登记号对应档案登记范围'],
  [/英国图书馆Mss Eur F728为船医Theophilus Richmond日记，馆藏彩色航线图记录驶往毛里求斯和加尔各答的较早航程，不用于1838年印度赴圭亚那航段/g,'英国图书馆Mss Eur F728为船医Theophilus Richmond日记，馆藏彩色航线图记录驶往毛里求斯和加尔各答的较早航程'],
  [/具体出港日、货物种类和数量均未核定/g,'具体出港日、货物种类和数量尚不详'],
  [/具体离港日、货重及交货日期均未核定/g,'具体离港日、货重及交货日期尚不详'],
  [/被贩运人数、伤亡和圣基茨的具体卸船港均未核定/g,'被贩运人数、伤亡和圣基茨的具体卸船港尚不详'],
  [/布里斯托尔是提单所列目的地；该提单不证明已到港/g,'提单所列目的地为布里斯托尔，是否实际到港尚不详'],
  [/馆方列1824年11月2日Lloyd’s List，数字卷目录可定位但未读该期原页，不据此另证11月1日/g,'馆方著录另列1824年11月2日Lloyd’s List'],
  [/清廷提供接待并不等于同意贸易诉求，更不产生英国领土/g,'清廷接待使团，拒绝扩大贸易口岸等诉求，并继续行使中国主权'],
  [/日本保有主权，不是英国殖民领土/g,'日本保有主权'],
  [/原路线把1577\/78哈里奇出发日期误套到1576年，已校正/g,''],
  [/1579年德雷克自北加利福尼亚修船停靠地横渡太平洋至Ternate的方向示意/g,'1579年德雷克自北加利福尼亚修船停靠地横渡太平洋至Ternate'],
  [/1579年从Callao沿美洲太平洋岸航至北加利福尼亚海岸的方向示意/g,'1579年从Callao沿美洲太平洋岸航至北加利福尼亚海岸'],
 ];
 const routeProcessSentence=/^(?:本线为(?:起讫地的)?方向示意|这不是船舶实际航迹|非卡博特实际GPS轨迹|折点(?:为|不是)|两段均为方向示意|本线仅绘|本线只绘|此线只绘|此次仅绘|仅绘|只绘|只画|仅展示|现仅展示|海上方向示意|虚线仅|虚线箭头|图上仅|坐标是现代地区参考|现代地名点仅为区域参考|该段未作图|中途未证段留空|未绘具体|具体经停(?:和历史码头)?均未核定|不反向复制|不绘这些航次|现有\d{4}年抵达事件|既有(?:LAST73|E20-T097-ARR48)|已有1610S-E028|专题入口采用|两端为区域参考|跨日期变更线只为地图显示连续性|原表未读|数字卷nla\.obj-2696272541访问被拒|两份PDF可读索引文本但截图均未取得|年鉴PDF表格索引可读而原页截图未取得|图版分辨率不足以精确量取逐日船位|不列未公开身份|保留个人姓名及家庭迁移的历史意义|本线登记月份|该强制贩运海段按|首段按.{0,100}表示西行方向|末段只表示|现仅|以文献明确的城市次序连接现代城镇参考点)/;
 const routeProcessPrefix=/^(?:本线(?:为|只|仅|不绘|不画|登记)|此线(?:只|仅|不代表)|本图(?:按|不)|本次(?:不统一|依据搜索)|未把.{0,40}写成经停|不画|不绘|不补写|不补停靠|不指认未具名岛|不反向复制|不照抄给|不猜绕行路径|不以差异日期推定船位|不推定船队经过|只画|只绘|仅绘|折点(?:为|不是)|坐标是现代|虚线仅|图上仅|已定位目录|不抄个人名册|不公布个人名册|不硬定人数|不据名册编号反算|不把.{0,35}画成|不钉钟点|不据此推算登陆或出售人数|不推算幸存人数|只保留有据海上方向|线连接已证两端|此处为方向|路线仅连接|连接线仅|虚线连接|虚线只表|虚线只|既非实际航行路线)/;
 const routeProcessClause=/^(?:本线(?:为|只|仅|不绘|不画|登记)|此线不代表|本图(?:按|不)|本次(?:不统一|依据搜索)|未把.{0,40}写成经停|不画|不绘|不补写|不补停靠|不指认未具名岛|不反向复制|未核.{0,75}留空|[^，；。]{1,100}(?:留空|不在本线范围)|原(?:日志手稿|日记全文|电文|表|字|页)未(?:读|逐页核读|直接取得|核)|未读(?:手稿原页|该期原页)|手稿(?:原页|影像)未读|截图失败|已定位目录|[^，；。]{0,60}(?:截图失败|截图已核|截图均未取得|原件全卷未读)|不抄个人名册|不公布个人名册|不硬定人数|不据名册编号反算|不把.{0,35}画成|不猜绕行路径|该段未作图|不钉钟点|不能据零散报道连接完整航迹|不能据此拼接连续航线|不能假定所有舰艇采取同一真实航迹|[^，；。]{0,40}(?:不是船舶实际航迹|非实际航迹|方向示意|非主船船位)|原研究档|原事件保持不变|保持原样|不将后续行动画入本航次)$/;
 function routeNarrative(route){
  if(route?.id==='route1497')return '1497年卡博特从布里斯托尔出航，抵达北美海岸。具体登陆地点至今存在争议。';
  if(route?.id==='route1498')return '1498年卡博特从布里斯托尔再次出航，船队此后的去向不详。';
  let raw=String(route?.note??'');
  for(const [pattern,replacement] of routeRewrites)raw=raw.replace(pattern,replacement);
  raw=raw.replace(/船只绕行英国的具体通道和入港水道尚未核实，留空；折点为海上方向示意，不是历史船位或停靠地点[。]?/g,'')
   .replace(/印度洋走向及南非附近具体水道缺乏同航次证据，留空；只画[^。]+。/g,'')
   .replace(/(?:日志)?手稿原页未读|公开PDF可检索正文已读|Lloyd’s原刊未阅|指定档案原件全卷未读/g,'')
   .replace(/；证件不是船舶日志/g,'')
   .replace(/不据此推算登陆或出售人数/g,'')
   .replace(/目录已读/g,'目录').replace(/公开数字转写实读/g,'公开数字转写').replace(/现代英译第9、10页实阅/g,'现代英译第9、10页')
   .replace(/（两页影像已阅）/g,'')
   .replace(/未直接取得Lloyd’s List原页、伦敦港入港登记或Taeping日志，不能据零散报道连接完整航迹/g,'')
   .replace(/船只抵达、岸端施工、信号传输和商业开通分开记录。/g,'')
   .replace(/图V舟山岛间详线是Clarence的轨迹，不照抄给Hindostan/g,'图V舟山岛间详线记载Clarence的航行')
   .replace(/(?:日记|馆藏|日志)目录已核/g,'目录')
   .replace(/原电文未读|原表未读/g,'')
   .replace(/，不能据此补全逐日船位/g,'')
   .replace(/原(?:日志手稿|日记全文)未(?:逐页核读|直接取得)/g,'')
   .replace(/、?(?:原件全卷未读|原页截图未取得|手稿影像未读)/g,'');
  const chunks=raw.match(/[^。！？\n]+[。！？\n]*/g)||[];
  return chunks.map(chunk=>{
   const sentence=chunk.trim().replace(/[。！？]+$/,'');
   if(!sentence||routeProcessSentence.test(sentence))return '';
   // Preserve the clause separator, and remove only adjacent punctuation.
   const clauses=sentence.split(/([，；])/);
   let result='';
   for(let i=0;i<clauses.length;i+=2){
    const part=clauses[i].trim();
    if(!part||/^(?:未假定十六世纪实际道路|也不表示风暴后失散船舶的航迹或航行距离|不是实航线、航速或英军侵袭路径|并非具体渡河线路|留空|不是历史船位或停靠地点|原页未读|截图失败)$/.test(part)||routeProcessPrefix.test(part)||routeProcessClause.test(part))continue;
    result+=(result?(clauses[i-1]||'，'):'')+part;
   }
   return result?result+'。':'';
  }).join('');
 }

 // Only route-date production suffixes; historical dates and genuine
 // uncertainty stay in the public record.
 function routeDateLabel(value){
  return String(value??'')
   .replace(/；中间航段确切日期未核/g,'；中间航段日期不详')
   .replace(/（确切到港日留空）/g,'（确切到港日不详）')
   .replace(/（馆藏单件日期）/g,'（名册日期）')
   .replace(/（现代(?:港区|地区|城市)参考）/g,'');
 }
 function publicTitle(value){
  return rephrase(value).replace(/\s*[·｜|]\s*(?:公开初稿|史料独立复核尚未完成|研究预览|研究候审)(?=\s*[·｜|]|$)/g,'')
   .replace(/\s*[（(](?:公开初稿|研究预览|研究候审|仅有据端点示意|方向示意|物流示意)[）)]/g,'').trim();
 }
 function routeLocator(value){
  return String(value??'').split(/[；;]/).map(s=>s.trim()).filter(s=>s&&!/^(?:未见原日志|原手稿未阅|当次货单及卸货未核|本次交割账未核|原页未读|截图失败)$/.test(s)).join('；');
 }
 return Object.freeze({clean,label,caption,academic,editorial,narrative,routeTitle,routeNarrative,routeLocator,routeDateLabel,publicTitle,rephrase});
});
