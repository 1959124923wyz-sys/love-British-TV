# LR05–LR12｜跨大西洋奴隶贩运长期走廊：独立考据候选

主编91，2026-12-07。基线 8b46ede31ca4abde5d8f47f0f1fcd7d048082def（#842 已合入）。只供总控2、Dot与独审使用；本批无公开路线、无坐标几何、无生产数据、图例、索引、CI改动。路线是反复发生的强制人口迁运与相关贸易关系，不是单船航迹。保留此前独立航次为例证，不把不同船拼成闭合三角。

## 1. 就绪分层与年份

A = 多船、跨年、同航次数据库非IMP购人/抵达端点配对已核，可进入独审；不等于原件全核或发布授权。B = 馆藏/报讯证明关系，但缺原始数据库ID或日期；候选。所有英国出航港字段在数据库标为IMP，必须由航次起航日期及馆藏交叉约束；不把推断起港当原档。英国侧出航年和跨洋抵达年分列。

|编号|总控候选窗口（仅检索范围）|建议供独审核对的离散年份|结论|
|---|---|---|---|
|LR05 布里斯托尔→比夫拉湾|1700–1807|1750、1768（起航年）；1763混合港序单列|A，多个实际非洲购人点；无确切赴非日期者不填|
|LR06 利物浦→比夫拉湾|1740–1807|1744、1799（起航年）；1774 Fox馆藏证|A，原始ID与Fox互配仍待核|
|LR07 伦敦→黄金海岸|1672–1807|1708、1714（起航年），1696–97另列跨年；1714实际购人时间明确|A，王室公司档卷逐页待核|
|LR08 黄金海岸→巴巴多斯|1672–1807|1675、1680、1697、1698、1708、1714（抵达年）|A，优先；尚未逐航次阅公司原簿|
|LR09 比夫拉湾→牙买加|1700–1807|1700、1705、1744、1800（抵达年）|A，优先；另有Bristol船员册交叉证|
|LR10 比夫拉湾→圣基茨|1700–1807|1750、1764（多港）、1769（抵达年）|A，优先；Royal Briton 已取得同船数据库、英馆与美馆报讯转录互证|
|LR11 西中非→切萨皮克湾|1650–1807|1737、1739、1764（报讯/到达证据年，不自动公开）|B，具名 Johnston/Hector；具体SlaveVoyages ID未获，1764仅Virginia而非具体港|
|LR12 西中非→卡罗来纳|1700–1807|1764 Sally；Hector三航次1770–76账簿覆盖期，不逐年填|B，确证多船重复关系，ID及三航次逐笔到港日待核|

任何候选范围都不是连续有效年份；离散年也须独审后方可用。数据建议不包含可渲染 routes 数组。地图年份必须注明 departure/arrival/evidence_by_year 区别；无确证到港则不得以出口/计划替代。

## 2. 逐条航次与原档

统一数据库来源 SV = SlaveVoyages 航次独立记录，按 https://www.slavevoyages.org/voyage/数字ID 复核。页面可检索文本实读，部分直接加载JS空白；没有取得全量下载，不声称穷尽航次或完成逐年覆盖。Sources 栏为数据库列出的档案系列/编纂来源，不自动代表已阅档案原件。凡下文未给原始档号，均标为待定位。第一/第二购人地（非IMP）及第一登陆地（非IMP）与结果字段优先；不引估算人数，不把一个购人港认作所有人出生地。原始航次名保留，历史地名另作区域核对。

### LR05 布里斯托尔 → 比夫拉湾

- SV [17258](https://www.slavevoyages.org/voyage/17258) Black Prince：1750-03-13 Bristol起航，实际第一购人地Calabar，1750-10-15 St Kitts登陆；来源列 Bristol 贸易研究与 Lloyd’s List；未取对应报讯原页。不是已发布1764年Gold Coast→Antigua的同名船航次。
- SV [17713](https://www.slavevoyages.org/voyage/17713) Venus，George Merrick：1768-10-17 Bristol起航，Calabar购人，1769-10-15 St Kitts登陆。Bristol馆藏muster roll 95目录（https://discoveringbristol.org.uk/browse/slavery/P780/）核1768年10月与航行至非洲、圣基茨和返Bristol，非洲具体购人点靠SV；未阅名册原件。
- SV [17563](https://www.slavevoyages.org/voyage/17563) Royal Briton：1763-11-10 Bristol起航；实际先Anomabu（黄金海岸），后New Calabar（比夫拉湾），1764-11-12 St Kitts登陆。馆藏及同期报讯互证见LR10。只支持Bristol船次确实到过比夫拉湾，不主张直达或全部购人在该区。
- Bristol PortCities [Africa No.247](https://www.discoveringbristol.org.uk/browse/slavery/mustor-roll52) 1774自Bristol赴New Calabar、后在St Kitts出售；名册账期1774–75，确切赴非/抵美日未知；已上线单航次R01/R02可作例证，不另算新船。另 [King David No.19](https://www.discoveringbristol.org.uk/browse/slavery/muster-roll308) 条目日期1764，集合账期1766–67，明确Bristol—Old Calabar—Jamaica，不能按集合账期指定登陆年。
- 地理：Bristol现有城市参考（非码头），New Calabar = Elem Kalabari，Old Calabar是Cross River流域贸易点，两者不可同一化；Calabar未细分的SV记录仅给比夫拉湾区域。锚点建议沿用既有R01的Bristol参考；New Calabar只在明确的航次中用Elem Kalabari现代聚落名，不能充当所有比夫拉湾航次的精确泊位。
- 居民与制度：1698英商贸易准入扩大后，私人投资与船员保险、信用、当地贸易权力联系加强。Old Calabar以地方商业信用及人质担保（pawnship）保障交易的机制，与Bonny王权不同，不能把当地商人等同全部居民或把强制迁徙者的出生地推定为海港。
- 挂接 E6-T13 #monopoly-contest（十一、独立商人挑战王室垄断）、#1698（十三、1698年：英商垄断结束与奴役制度延续），为18世纪贸易的制度前史，不是具体18世纪航次叙述。

### LR06 利物浦 → 比夫拉湾

- SV [90128](https://www.slavevoyages.org/voyage/90128) Pardoe：Liverpool起航（1744），实际Calabar购人，1744-11-16 Kingston登陆。Sources列CO、ESRC Liverpool Trade Shipping、Rylands、Daily Gazeteer；未获逐页档号。
- SV [80405](https://www.slavevoyages.org/voyage/80405) Bacchus：1799-09-07 Liverpool起航，实际Calabar购人，1800-04-27 Montego Bay登陆；Sources列BT、LR、Liverpool Registers、PP、Royal Gazette、Lloyd's List；未阅原件。1800为美洲到达年，不是1799的同一地图字段。
- SV [90577](https://www.slavevoyages.org/voyage/90577) Lyme：Calabar仅主要购人地IMP，1755-11-11 Kingston抵达；不算严格端点配对。SV [84026](https://www.slavevoyages.org/voyage/84026) Will，仅筛选结果显示1797 Liverpool/Bonny/Kingston，未独立逐字段核，不计核心记录。
- Smithsonian NMAAHC [Fox 工资簿2012.5.1](https://nmaahc.si.edu/object/nmaahc_2012.5.1)，[同馆转录27039](https://transcription.si.edu/projects/nmaahc/27039)，[p.3](https://transcription.si.edu/projects/nmaahc/27039/NMAAHC-2012_5_1_003/view)：1774-03-08利物浦出航、喀麦隆沿海强制登船、Dominica首个加勒比登陆地、1775返港；对应SV ID未获。既有B07例证保留。此证可支持利物浦与比夫拉湾区域联系，不支持LR09牙买加。
- RMG [AML/Y/2 Molly](https://www.rmg.co.uk/collections/archive/rmgc-object-466064) 1759-02-01至04-27 Bonny账簿，确认非洲端强制交易，不能仅凭同名SV记录归到利物浦或加勒比终点。
- 地理：Liverpool港域至Calabar/Bonny/喀麦隆沿岸比夫拉湾区域；不用Fox路线反推Pardoe航道。英国商业资本、船舶制造/保险与当地交易制度联系；同LR05，区分被贩运者、地方权力与商人。挂 E6-T13 #1698、#monopoly-contest；E6-T11-VOYAGES #coasts（六、西非海岸：贸易许可证、堡垒与非自愿的人的买卖）仅为前史背景。

### LR07 伦敦 → 黄金海岸

- SV [21505](https://www.slavevoyages.org/voyage/21505) Restore/Prosper：1696-11-29 London起航，实际第一购人地Gold Coast未细分，1697-11-13 Barbados登陆；Sources列CO、Robin Law编 The English in West Africa 1691–1699、Tattersfield。1696为起航，非洲到达年份未定。
- SV [20356](https://www.slavevoyages.org/voyage/20356) Marseille Merchant：1708-01-15 London起航，实际Gold Coast未细分，1708-09-07载被奴役者离非，1708-11-15 Barbados登陆；CO/T70。1708可核非洲活动。
- SV [78901](https://www.slavevoyages.org/voyage/78901) Good Hope Gally：1714-02-14 London起航，1714-04-22购人/登船时间字段、Gold Coast未细分，1714-09-02离非、10-26 Barbados登陆；Chancery、CO、RAC、South Sea Company会议记录，未获细档号。
- SV [9688](https://www.slavevoyages.org/voyage/9688) Prosperous 及 [20001](https://www.slavevoyages.org/voyage/20001) Mary 记录见LR08；检索页提London，但不以未核的起港字段扩充本路线。
- TNA [英国跨大西洋奴隶贸易档案指南](https://www.nationalarchives.gov.uk/help-with-your-research/research-guides/british-transatlantic-slave-trade-records/) 核T70、CO、BT、CUST等原档系列；T70/1209为1695–1749航次概要追索入口（不是已确定每艘原始档号）。[Robin Law编档第三卷PDF](https://fonteshistoriaeafricanae.co.uk/wp-content/uploads/2024/02/The-English-in-West-Africa-1691-1699-Part-3.pdf) 本轮直开失败，不声称确认Restore的具体页码。
- 锚点：London泰晤士港域→Gold Coast区域；Cape Coast Castle/Anomabu仅在有具体记录的航次说明中定位，不能替代未细分区域。王室公司特许与伦敦资本、欧洲堡垒的有限控制、Fante/Agona等地方权力；不绘成整段海岸属于英国。挂 E6-T13 #charter-1672（四、1672年：公司成立与独占权的内容）、#royal-capital（五、伦敦资本、海军与公司信用）、#local-rulers（六、非洲地方权力、商路与阿戈纳女王）。

### LR08 黄金海岸 → 巴巴多斯（优先）

|SV ID / 船|实际非洲端|实际登陆与年份|数据库所列档案系列/编纂来源|
|---|---|---|---|
|[9688](https://www.slavevoyages.org/voyage/9688) Prosperous|Cape Coast Castle|1675-11-01，Barbados未细分；1674起航|CO/T70|
|[20001](https://www.slavevoyages.org/voyage/20001) Mary|Cape Coast Castle|1680-01-03，Barbados未细分；1679离非|CO/T70|
|[21505](https://www.slavevoyages.org/voyage/21505) Restore/Prosper|Gold Coast未细分|1697-11-13，Barbados未细分|CO/Law/Tattersfield|
|[16002](https://www.slavevoyages.org/voyage/16002) Betty of Exon|Gold Coast未细分|1698-11-15，Barbados未细分|CO/RAC/Law/Tattersfield|
|[20356](https://www.slavevoyages.org/voyage/20356) Marseille Merchant|Gold Coast未细分|1708-11-15，Barbados未细分|CO/T70|
|[9764](https://www.slavevoyages.org/voyage/9764) Elizabeth|Cape Coast Castle|1708-11-13，Barbados第一登陆，后Nevis|CO/T70|
|[78901](https://www.slavevoyages.org/voyage/78901) Good Hope Gally|Gold Coast未细分|1714-10-26，Barbados未细分|Chancery/CO/RAC/SSC会议记录|

上述逐航次记录为同一ID的实际购人地、抵达字段与贩运结果配对，不能把RAC所有输出或登船量认成巴巴多斯登陆量。Elizabeth多目的地，不归并全部人员。1698以后个别公司或私人航次须分别认定所有权。

独立美国馆藏：The Mariners’ Museum 所藏[Lloyd’s List转录PDF](https://catalogs.marinersmuseum.org/media/Media/00001/slaveslloyd00635822369288688217.pdf#page=12) 印页12截图实读：1764-12-21报告 Quebec，Brown，Bristol，自Anamaboe抵Barbados；上文12月14日曾报道其目的为Jamaica，实际到港与原定目的区分。该船SV ID尚未配对，1764作为另一个档案实到年，不冒充前表的原始单船互证。RAC会计资料的[Galenson 编析附录](https://www.cambridge.org/core/books/abs/traders-planters-and-slaves/royal-african-companys-homeward-bound-invoice-account-books/0A054809111383B2A405BB39E68844E1) 是公司往来账的追索路径，不替代逐船原簿。

地理：Cape Coast Castle/Anomabu及未细分黄金海岸分别标注；Barbados未细分只用岛屿/外海区域，不自指Bridgetown或Carlisle Bay。当地非洲居民受强制迁离及堡垒交易制度影响；岛上糖业、1661奴役法、1668–72财产制度及逃亡追捕共同维持种植园。被奴役者的文化与亲属关系延续、抵抗不能由交易记录推定个人经历。挂 E6-T07-BARBADOS #sugar-1640s（二、1640年代：糖业经济与奴役劳动的扩张）、#dual-1661（三、1661年：两套劳动法律与不同的人的身份）、#property-1668-1672（五、1668—1672年：把被奴役者变成可继承、可追债的财产）、#lasting-structure（九、从1692年回看：法律与财富如何共同维系种植园）。1700后数据为独立扩展背景。

### LR09 比夫拉湾 → 牙买加（优先）

|SV ID / 船|实际购人地|实际第一登陆|来源栏|
|---|---|---|---|
|[20188](https://www.slavevoyages.org/voyage/20188) Samuel and Margaret|New Calabar|1700-07-09，Jamaica未细分|CO/T70/Donnan/PCC|
|[21183](https://www.slavevoyages.org/voyage/21183) Dolphin|Calabar|1705-11-07，Jamaica未细分；1704起航|Colonial State Papers/T70/Rylands|
|[90128](https://www.slavevoyages.org/voyage/90128) Pardoe|Calabar|1744-11-16，Kingston|CO/ESRC/Rylands/Daily Gazeteer|
|[80405](https://www.slavevoyages.org/voyage/80405) Bacchus|Calabar|1800-04-27，Montego Bay；1799起航|BT/LR/Registers/PP/Royal Gazette/Lloyd’s List|

英国馆藏独立跨年交叉：[Indian Queen No.48](https://www.discoveringbristol.org.uk/browse/slavery/muster-roll491)，单件日期1752，账期1753–54，Old Calabar贸易及Jamaica实际出售；[King David No.19](https://www.discoveringbristol.org.uk/browse/slavery/muster-roll308)，单件日期1764、账期1766–67，Old Calabar及Jamaica出售；[Levant No.203](https://www.discoveringbristol.org.uk/browse/slavery/muster-roll234)，条目日期1792、账期1793–94，New Calabar及Jamaica出售。馆藏目录已读，原簿未逐页辨读；上述三船具体SV ID未定位，不把条目日期作登陆日期，不与前表的不同船拼接。美国馆藏Lloyd's List p.11的Surprize Bonny→Barbados→Jamaica仅报告已抵Barbados、继续赴Jamaica，不能当Jamaica已实到。Lyme #90577购人点仅IMP亦排除。

地理：Calabar未细分为区域；明确New/Old Calabar分开；Jamaica未细分为岛域；Kingston和Montego Bay分别核，不统一为Kingston泊位。制度：种植园劳工需求、殖民奴役法、家庭分离与逃亡追捕；马龙社群是自主政治主体，不能由某艘贩运船直接推定某一马龙群体来历。挂 E6-T11-VOYAGES #plantations、#sea-confinement（十二、船舱中的中途航程：病痛、隔离和强迫管束）、#escape-1668；E6-T08 #slavery-1662-1664（六、1662—1664年：从惩罚条例到综合奴役法）、#maroon-networks（七、1660年代：逃亡者社群、殖民追捕与岛内权力的分界）、#law-1696。

### LR10 比夫拉湾 → 圣基茨（优先，双馆藏互证最强）

- SV [17258](https://www.slavevoyages.org/voyage/17258) Black Prince，1750-03-13 Bristol起航，Calabar实际购人，1750-10-15 St Kitts实际登陆，岛内港口未细分；数据库列Bristol航次编纂/Lloyd's List，未获具体原页。
- SV [17563](https://www.slavevoyages.org/voyage/17563) Royal Briton，Thomas Watkins/Henry Lewis（数据库列两名船长），1763-11-10 Bristol起航；实际第一Anomabu、第二New Calabar；1764-11-12 St Kitts登陆。British PortCities [muster roll 141](https://www.discoveringbristol.org.uk/browse/slavery/muster-roll211) 目录强调Anamaboe购人及St Kitts，未单列New Calabar；美国 Mariners’ Museum [Lloyd’s List转录印页12](https://catalogs.marinersmuseum.org/media/Media/00001/slaveslloyd00635822369288688217.pdf#page=12) 截图实读：1765-01-22报Royal Briton、late Watkins，自New Calabar抵St Kitts。三者相合；1765是报道年，非另一个1765航次或登陆年。混合购人地，不把全部人归给比夫拉湾。
- SV [17713](https://www.slavevoyages.org/voyage/17713) Venus，1768-10-17 Bristol出航，Calabar购人，1769-10-15 St Kitts登陆；Bristol No.95名册目录互证船、起航月和美洲岛，Calabar具体点仍以数据库为据。
- 其他英国馆藏：[Kitty No.180](https://www.discoveringbristol.org.uk/browse/slavery/muster-roll351) 1766 Bristol—New Calabar—St Kitts；[Africa No.247](https://www.discoveringbristol.org.uk/browse/slavery/mustor-roll52) 1774–75账期，New Calabar至St Kitts实际出售。两船SV ID未获，未认定抵达日。
- 美国馆藏同一转录印页11截图：1764-07-27报Cato Jones自Old Calabar抵St Kitts，6月13日续往Jamaica；1764-10-02报Molly Jenkins自Bonny抵St Kitts。两者SV ID未配对；Cato不能凭续航目的地证明牙买加登陆，亦不能以过港推定全员在圣基茨出售。
- 地理：New Calabar、Old Calabar、Bonny三不同港域；圣基茨用Liamuiga岛域，不硬定Basseterre。1713以前英法分区需按既有政区证据，不反推整岛英国统治；种植园、奴役法规和此前卡利纳戈土地侵夺为制度背景。挂 E6-T07-LEEWARD #kalinago（一、殖民者抵达之前的Liamuiga）、#plantation-economy（六、早期种植园如何转向奴役劳动）、#law-and-resistance（十、1690年代仍在运作的奴役秩序）。不得把18世纪船次写作17世纪小节发生事件。

### LR11 西中非 → 切萨皮克湾（候选）

- Johnston，James Gildart/Gillart，Liverpool：Virginia Gazette 1737-04-22报已从Angola到York。Cerinda W. Evans [Some Notes on Shipbuilding and Shipping in Colonial Virginia](https://www.gutenberg.org/files/46731/46731-h/46731-h.htm) 船讯编录与NPS [Historical Overview of Africans and African Americans](https://npshistory.com/publications/colo/african-hist-overview.pdf#page=79) 检索正文互证；NPS截图失败。报道日不是确切进港日。无唯一SV ID。
- [Charles City County Freedom's Jubilee / Historic Shirley](https://freedoms-jubilee.charlescity.org/exhibit/historic-shirley/) 档案展览正文「Stolen From African Shores」第7/8页说明1738和1739两船在Shirley实际出售，1739一船来自Angola；引Virginia Gazette 1739-07-06、Charles City Court Orders 1737–51 pp.38–39及Carter通信。原船名未定位；不拿1738塞内冈比亚船作为第二艘Angola船。
- Hector（Chilcott），Mariners’ Museum[Lloyd’s List转录印页11](https://catalogs.marinersmuseum.org/media/Media/00001/slaveslloyd00635822369288688217.pdf#page=11) 影像实核1764-11-20报Angola→Virginia已抵达。具体港口和SV ID未得；不能把它与RMG 1770–76 Hector南卡航次合为同一记录。1762报另Hector从Africa赴Virginia但非洲区域不明，排除。
- 地理：Angola未细分→York River/Yorktown有据，Upper James/Shirley另有证；Virginia未细分记录暂不赋York坐标。西中非范围不是现代安哥拉行政界；切萨皮克不能扩张到所有弗吉尼亚或马里兰港。烟草种植园、代理销售与赊购、1662母系世袭身份法；Shirley考古显示文化维系的可能性（展览明确为可能的宗教缓存，不作确定个人身份）。英国殖民阶段与1776后美国主权分开，弗吉尼亚1778限制外来奴隶输入，勿把1807作为本线实证终点。
- 挂 E6-T05 #hereditary-status（十、1662—1669年：奴役身份世袭化与宗教自由通道收窄）、#conclusion（十四、17世纪末的延续：烟草、司法制度与土地纠纷并未终结）；E6-T11-VOYAGES #law、#sea-confinement。1619 White Lion/Treasurer是从葡萄牙船劫掠人口的特殊链路，不当直航例证。
- 缺口：York/James原港务记录及Virginia Gazette原版、Johnston/Hector精确SV ID、1739船名。已有不同船不同时段实际到达的证据，但不足按用户要求进入完全配对层。

### LR12 西中非 → 卡罗来纳（候选）

- Sally（Gullan/Gallan）：Bristol [No.53船员名册目录](https://www.discoveringbristol.org.uk/browse/slavery/muster-roll201) 1763出航、Angola、South Carolina出售；1763–64账期，旧档缩图疑No.52，不冒认原件。Mariners’ Museum [Lloyd’s List转录印页11](https://catalogs.marinersmuseum.org/media/Media/00001/slaveslloyd00635822369288688217.pdf#page=11) 截图核1764-08-03报道实际从Angola抵S. Carolina；1764-11-13报告返Bristol，均非确切抵达日。已有单航次B10-1764-SALLY-ANGOLA-SOUTH-CAROLINA，保留。不能混入Brown University Providence→Antigua 同名Sally。SV唯一ID仍未得。
- Hector（William Lewellis/Llewellen）：Royal Museums Greenwich [AML/Y/1](https://www.rmg.co.uk/collections/archive/rmgc-object-465104) 原始账簿馆藏目录明确John Chilcott & Company三次航行1770–1776从Bristol到Angola再到South Carolina实际出售，含投资发票、信件、账目，未阅逐次页。Mariners’ Museum同转录印页33文本，1772-12-08报Hector Llewellen由Angola经过St Kitts、目的S. Carolina；此报只是途中证据，实际出售依RMG三航次整体目录，不把1772报讯认作到港日期。第33页截图失败。与1764 Hector Chilcott Virginia记录分开。未取得三个SV ID及逐次账页，1770–76不能逐年点亮。
- 地理：Angola海岸区域→South Carolina（资料未指港）区域；待查Charleston Naval Office shipping lists和Treasurer Journal方可落Charleston具体锚点；[International African American Museum 家谱档案指南](https://iaamuseum.org/center-for-family-history/blog/resources-for-documenting-the-atlantic-slave-trade-in-charleston/) 为检索路径，不是船次确认。不能从南卡证据推到北卡。稻米种植园、非洲人强制劳动与技能、1696奴役立法，以及原住民土地侵夺和俘虏贸易；区分当地原住民及非洲裔居民，不将不同制度混同。1776前后主权变化分开。
- 挂 E6-T09-CAR #1696-slave-law（十四、1696年：重新立法、种植园劳工和大西洋奴役贸易）、#rice-and-after（十五、1690—1699年：稻米试种、贸易扩张与尚未结束的侵占）、#native-diplomacy-1674。#african-1670 是巴巴多斯输入，不用于证明西中非直航。

## 3. 可复核来源与审稿门槛

- SlaveVoyages [方法学](https://www.slavevoyages.org/voyage/about)、[历史版方法学](https://legacy.slavevoyages.org/blog/methodology-trans-atlantic)、[下载](https://legacy.slavevoyages.org/voyage/downloads)：起航年、非洲登船年、美洲抵达年三定义；IMP与实际字段分开。按Rio Nun以东至Cape Lopez含其在内为Bight of Biafra，西中非为其以南范围。非洲区域不是现代国界。
- Stephen D. Behrendt [Seasonality in the Trans-Atlantic Slave Trade](https://www.slavevoyages.org/blog/seasonality-in-the-transatlantic-slave-trade/155) 提供历史地名和航行季节背景；不拿季节模型填实际年份。
- Lovejoy/Richardson [Trust, Pawnship, and Atlantic History](https://doi.org/10.1086/ahr/104.2.332), AHR 104(2),1999,332–355（文献题录、可检索正文）；[Bonny王权、贸易与信用](https://www.cambridge.org/core/journals/journal-of-african-history/article/abs/this-horrid-hole-royal-authority-commerce-and-credit-at-bonny-16901840/9807AEA7070A7B9FAB6F4A1B9A594112) 摘要实读；二者说明不同地方信用制度，不支持为全体非洲人概括一致行为。
- 原档图像层级：Mariners’ Museum所藏Lloyd’s List转录印页11、12实见截图（这是转录页而非18世纪原报纸影像）；第33页文本可读截图失败；NPS报告截图失败；RMG、PortCities馆藏目录及Smithsonian公开转录为可定位馆藏，非所有原件影像实读。具体SV的sources栏为原档追索线索，未取得卷页就不编造。
- 英国档案馆T70/1209与 CO/BT/CUST/Rylands 等是追索方向，未取得每一航次档号。推荐先交LR10 #17563独审，LR08逐船找T70/CO明确卷页，LR09逐船找CO/海关/牙买加Naval Office。LR05–07同样须核起港IMP对应原档；LR11–12首先恢复可查ID，不凭船名相似匹配。
- 基线核对：data/stories/serial/index.json 中E6-T13、E6-T11-VOYAGES、E6-T07-BARBADOS、E6-T07-LEEWARD、E6-T08、E6-T05、E6-T09-CAR均 published/approved，已实读相应article_file及sections.id/heading。挂接为研究建议，旧17世纪段落只提供制度史上下文，不声称它们已有18世纪航次内容。未来阅读器应区分后续史料与原节年代。无虚构按钮、链接或事件ID。
- 后续制图：区域锚点不是历史船位；建议坐标须另核已有地理数据/历史地名、双岸线、真实指针与年份前后门槛。此批不建议中途停靠、不提供折点和坐标、不修改地图。尚未遍历全量数据库与查阅全部原档，不宣称全面航次覆盖。

## 4. 交付

同目录结构化研究建议 JSON；只在 docs/research，未加入生产routes数组。旧航次R01/R02、B07 Fox、B10 Sally不重复计为新的船次；相同SV ID跨两条走廊仅为同一航次不同实际航段证据，禁止相加成贸易人数。六条A供独审、两条B保留候选；A中LR10原档目录及同期报讯转录的同船互证最完整，其余不冒称逐船原件已核。无生产发布。
