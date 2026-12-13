# 主编104｜LR08–10独立公开准备审查（2026-12-07 UTC）

## 决策与范围

只读审查对象 [#850](https://github.com/1959124923wyz-sys/love-British-TV/pull/850) 固定 `2846ceb954827e86a8f0c9a5d77c814177e14575`；正式基线 `9459586dab8b274e7c15155bc329fb4346f6a4ec`。本分支只提交此研究报告，不修改原PR、#852、生产正文、地图、共享脚本、工作流或审批。原候选 publication_review=not_submitted，append_claim.publication_approval=false。

**决策：LR10优先交Dot作单条公开准备及业主审批；LR08和LR09继续隔离。三条都不是已批准上线。** 14条SV船名、实际购人地、第一登陆地区及 Date vessel arrived with captives 字段全部独立重查到对应索引字段；当前SV直接页面动态渲染不可读取时采用其搜索索引中的完整字段，不把网页索引说成原始档案。日期字段是船携被奴役者抵达的日期，不能扩大成逐人上岸/售卖的日期。13个不同年份（LR08六、LR09四、LR10三）。原始史料等级如下：A=可查同船原始历史报讯的馆藏转录/馆藏说明与数据库对应；B=数据库实际字段可核及其他同线路馆藏支持；C=待原卷或同船标识补查。A也不等同已阅原件。

## LR10｜优先：比夫拉湾—圣基茨

|船名与SV|购人地（实际字段）|抵达日期 / 第一登陆地区|本轮证据等级|
|---|---|---|---|
|[Black Prince 17258](https://www.slavevoyages.org/voyage/17258)|Calabar|1750-10-15 / St. Kitts, port unspecified|B；William Miller，1750-03-13起航，Lloyd's List原期未取|
|[Royal Briton 17563](https://www.slavevoyages.org/voyage/17563)|第一 Anomabu；第二 New Calabar|1764-11-12 / St. Kitts, port unspecified|A；同船馆藏册141及船讯p12|
|[Venus 17713](https://www.slavevoyages.org/voyage/17713)|Calabar|1769-10-15 / St. Kitts, port unspecified|B+；George Merrick，1768-10-17起航，册95支持航期及目的岛，非洲具体地依SV|

Royal Briton 的身份链：SV 17563列 Thomas Watkins、Henry Lewis 为船长，T Sims 为投资者；1763-11-10起航，1764-11-12抵达，1765-02-07离开，1765-04-11返抵布里斯托尔。第一/第二购人地是实际字段，主要购人地 New Calabar 为IMP字段，不用后者抹去Anomabu。第一登陆地区为圣基茨，港口未细分。SV总登船230、总登陆197为IMP字段，但首港抵达197是独列非IMP字段；两购人港人数均为空；不能按区域拆分、不能将197说成实际出售数。馆藏册说明的230与SV估计总登船相同，不能相加或归纳为New Calabar购人数。SV页面另有名为Percentage却列33的可疑字段，与IISH派生的14%存在口径差异；不发布死亡率，不从差值推出精确死亡数。Black Prince与Venus的IMP人数相同，不宜加以外推。

- [Bristol PortCities / SMV muster roll 141](https://www.discoveringbristol.org.uk/browse/slavery/muster-roll211)：账册覆盖1763-09-29至1764-09-29，单件标1763；目录指Royal Briton从Bristol至Anamaboe购买被奴役者，继而到圣基茨。覆盖期并非抵达日期。权利人为Society of Merchant Venturers。已核目录文字，不声称核读手稿。
- [Mariners' Museum, Slave Ships, 印页12](https://catalogs.marinersmuseum.org/media/Media/00001/slaveslloyd00635822369288688217.pdf#page=12)：本轮实际查看PDF影像；1765-01-22 Lloyd's List记Royal Briton（late Watkins）从New Calabar抵St Kitts，197名被奴役者。船名、Watkins、端点、197及时间窗对应SV17563。报讯日不是抵达日，1765不入valid_years。原刊仍未核。三渠道并不宣称完全独立，因为SV也列Lloyd's List为来源；另[IISH DHA](https://dha.iisr.nl/stories/24890)重现1764-11-12和出航日，明确它是SV派生转录，不另算独立档案。
- [SMV roll 95](https://discoveringbristol.org.uk/browse/slavery/P780/)：页面找到具体第95号，1768年10月条目、1769–70册期；Venus Bristol—Africa—St Kitts—Bristol。需核原件是否为George Merrick及确切非洲地点；目录不能单独确认Calabar。
- [SMV roll 180 Kitty](https://www.discoveringbristol.org.uk/browse/slavery/muster-roll351)：1766条目/1766–67册期，Bristol—New Calabar—圣基茨；人数及确切日期未列。 [SMV roll 247 Africa](https://www.discoveringbristol.org.uk/browse/slavery/mustor-roll52)：1774–75册期，1774起航，经New Calabar在圣基茨出售被奴役者；不把现有R02当另一船。
- [Mariners' Museum 印页11](https://catalogs.marinersmuseum.org/media/Media/00001/slaveslloyd00635822369288688217.pdf#page=11)：本轮实际查看PDF影像。1764-07-27报道Cato（Jones）从Old Calabar已抵圣基茨，6月13日再出航往牙买加；不能当牙买加抵达。1764-10-02报道Molly（Jenkins）从Bonny抵圣基茨，不是1759年同名船。两者只佐证1764关系，不增地图年份或SV船次。

### LR10 新发现（隔离研究，不修改14船候选）

[The Mountravers Plantation Community, Part 2 ch.4, 印页391–392 / PDF页141–142](https://seis.bristol.ac.uk/~emceee/mountravers~part2chapter4.pdf#page=141) 检索及PDF可读文本指出：Bristol Gally于1767-02-05抵圣基茨，Kitty六天后（02-11）抵达；两船曾到Bonny，Kitty亦至New Calabar，船长分别John Barker与James Nixon，Kitty 1766-06-22从Bristol出发，1767-03-16离圣基茨。脚注115具体指SMV Ships' Muster Rolls 1762–1768中两条船长名；与BR180很有希望相合，但本轮PDF截图请求失败，仅核提取文字；未找到Kitty本航次确切SV ID，不能把脚注114的其他航次号猜作本船。研究把1767年圣基茨购买的九名儿童与这两船联系作为推测，不能将任何儿童确定归船。建议下轮以James Nixon、出航/抵达/返港三日期核原册180及旧SV CD-ROM，确认后才另提1767年增量及复测；当前保持[1750,1764,1769]。不要混同1765年由Brown指挥、从Angola抵Barbados的Kitty（船讯p12），或1767年后Nixon的另一航次。

## LR08｜黄金海岸—巴巴多斯（B，保持隔离）

|SV|船|实际购人地|抵达日期 / 首登陆地区|
|---|---|---|---|
|[9688](https://www.slavevoyages.org/voyage/9688)|Prosperous|Cape Coast Castle|1675-11-01 / Barbados|
|[20001](https://www.slavevoyages.org/voyage/20001)|Mary|Cape Coast Castle|1680-01-03 / Barbados|
|[21505](https://www.slavevoyages.org/voyage/21505)|Restore (a) Prosper|Gold Coast, port unspecified|1697-11-13 / Barbados|
|[16002](https://www.slavevoyages.org/voyage/16002)|Betty of Exon|Gold Coast, port unspecified|1698-11-15 / Barbados|
|[20356](https://www.slavevoyages.org/voyage/20356)|Marseille Merchant|Gold Coast, port unspecified|1708-11-15 / Barbados|
|[9764](https://www.slavevoyages.org/voyage/9764)|Elizabeth|Cape Coast Castle|1708-11-13 / Barbados|
|[78901](https://www.slavevoyages.org/voyage/78901)|Good Hope Gally|Gold Coast, port unspecified|1714-10-26 / Barbados|

7条全部重查到实际购人、首登陆及抵达字段；Prosperous、Mary的标题年1674/1679分别是起航年，保持1675/1680。Elizabeth有第二登陆地Nevis，且首港抵达与各港登陆人数分别记载，不能全部归巴巴多斯；其出航地IMP为Barbados，具体日期空，勿添加英国港。Good Hope Gally投资者South Sea Company。候选前两船RAC投资说法可用数据库投资者字段核，注意仅投资者不等于船籍/唯一经营者。候选未增人数，本轮不增。

船讯第11–12页跨页（已看截图）：1764-12-14称Quebec（Brown）8月5日从Annamaboe出航前往牙买加；1764-12-21明确实际抵达Barbados。仅据此支持黄金海岸—巴巴多斯的关系，不能把原计划牙买加变成抵达。未找到同航次SV ID与实际抵达日，1764保持不入LR08；不得把印页日期当到港日。源列CO/T70/RAC、The English in West Africa 1691–1699、Tattersfield及South Sea Company minutes；原始逐船卷页未取，下一轮优先取9688/20001同船账册。保持六个离散年[1675,1680,1697,1698,1708,1714]。

## LR09｜比夫拉湾—牙买加（B，保持隔离）

|SV|船|实际购人地|抵达日期 / 首登陆地区|
|---|---|---|---|
|[20188](https://www.slavevoyages.org/voyage/20188)|Samuel and Margaret|New Calabar|1700-07-09 / Jamaica, unspecified|
|[21183](https://www.slavevoyages.org/voyage/21183)|Dolphin|Calabar|1705-11-07 / Jamaica, unspecified|
|[90128](https://www.slavevoyages.org/voyage/90128)|Pardoe|Calabar|1744-11-16 / Kingston|
|[80405](https://www.slavevoyages.org/voyage/80405)|Bacchus|Calabar|1800-04-27 / Montego Bay|

实际购人地/首登陆/抵达字段均重查。Samuel and Margaret 1699-11-29起航，Dolphin 1704-11-12起航；Bacchus 1799-09-07起航，不能用1799取代1800。Pardoe船长Thomas Fryer；[IISH派生条目](https://dha.iisr.nl/stories/16748)与日期一致，不另算独立史料。Bacchus记录Captain包括James Bachope、James Lea、John Ford；同航次SV引用BT、LR、Liverpool Registers、PP、Royal Gazette、Lloyd's List，需补原始刊号/页码；另有该同名船先靠Barbados的二手线索，未独立确证，保持“首登陆地区”语义而非“直达无停靠”。不挪用其他船的原件。

本轮直接重读馆藏：
- [BR48 Indian Queen](https://www.discoveringbristol.org.uk/browse/slavery/muster-roll491)：1752单件、1753–54册期；Old Calabar交易及牙买加出售。
- [BR19 King David](https://www.discoveringbristol.org.uk/browse/slavery/muster-roll308)：1764单件、1766–67册期；Old Calabar及牙买加出售。不得与1750年从Old Calabar拟赴圣基茨、实际改抵瓜德罗普的同名船相混（Mariners' Museum p2）。
- [BR203 Levant](https://www.discoveringbristol.org.uk/browse/slavery/muster-roll234)：1792单件、1793–94册期；New Calabar及牙买加出售。三册均支持走廊关系但未配同航次ID；单件/册期不作抵达年，不将其当上述4船的互证。
- Cato、Surprize船讯只证明前一加勒比岛抵达及赴牙买加意向；Lyme仅推定字段排除。Pardoe/Bacchus仍需真正同船原卷或同船同期出版物；他船档案不替代。保持[1700,1705,1744,1800]。

## 精确专题挂接和LR10供审批正文

直接读取正式基线的 data/stories/serial/index.json，三者均 status=published, publication_review=approved，事件ID在各自白名单；逐篇原JSON确认真实section ID与blob。这里的历史批准仅属旧专题，未延伸至新增claim。

|LR|专题ID / section|普通事件入口 / 路线年|原文章blob|
|---|---|---|---|
|LR10|E6-T07-LEEWARD / law-and-resistance|1694 1690S-E022 / 1764|3b92b97975428cb826b10fdf18e1ee74243dd0ee|
|LR08|E6-T07-BARBADOS / lasting-structure|1692 1690S-E016 / 1680|df62876ff582ed353308a380f208d3bfc19a0142|
|LR09|E6-T08 / law-1696|1696 1690S-E090 / 1700|8c20fc901eed7ab47976b4c32549bd7da263ee68|

LR10路径 `data/stories/serial/e6-t07-leeward-kalinago-colonial-wars.json`，现小节标题“十、1690年代仍在运作的奴役秩序”，原期1672–1694、专题1623–1699、原3段。建议用明确“进入18世纪后”的回顾段落，不改变原section period、专题end_year、原事件token。普通1694锚点是安提瓜奴役审判法，不是1764船事件。对照#850的LR10两段候选，建议独立审过的精简正文如下（本报告仅存文本，不写入生产）：

> 进入18世纪后，圣基茨的种植园奴役制度延续。Black Prince号于1750年10月15日、Venus号于1769年10月15日抵达圣基茨，两船的购人地均记为Calabar。Royal Briton号1763年11月10日从布里斯托尔启航，先后在黄金海岸Anomabu和比夫拉湾New Calabar购入被奴役者，1764年11月12日抵岛。1765年1月22日《劳合船讯》报道该船从New Calabar抵圣基茨时载有197名被奴役者。
>
> 布里斯托尔船员册还记载Kitty号和Africa号经New Calabar前往圣基茨的贩运活动。非洲沿岸的人口买卖与加勒比种植园相连，奴役者通过土地占有、强制劳动与法律管制维持生产。此前17世纪背风群岛的法律已将被奴役者纳入财产和刑罚制度，而逃亡、互助与跨岛移动是被奴役者争取自由的方式。

第二段制度与抵抗为原section L02/L06/L08的历史衔接，不声称某船乘员抵岛后的具体行动；不把Kitty的未定ID/新年份写进正文。若只整合LR10，可直接从#850复制该route及其引用source定义，保已有几何与3条observations，选用上述经独审文本替代原候选append_paragraphs；这会形成新版本，必须按最终精确文本重新验收。源键沿原：LR10-SV-17258、LR10-SV-17563、LR10-SV-17713、LR10-BR95、LR10-BR141、LR10-MM12-RB、LR10-BR180、LR10-BR247；地图档案如保留原Cato/Molly佐证则保LR10-MM11-C、LR10-MM11-M及原方法/地理键。原段落、事件token、source keys、claims及出版审核字段全部原样；新claim独立待审。不得把本报告作为业主授权。若#846或其他已批准修改先更新正文，按section ID和精确旧/新值做append-only，不覆整文件。

LR08与LR09同样使用上述小节，但跨出专题17世纪末的证据必须写为后续制度延续，而非倒填1692/1696事件；保持原公开入口与审核。正文原blob与#850基线一致，若A/B线先整合需重读。

## 地图与验收：真实证据，非本轮新跑

[Actions 47771298941](https://github.com/1959124923wyz-sys/love-British-TV/actions/runs/47771298941)，直接查询固定SHA对应run和两job日志：实际checkout均为2846ceb954827e86a8f0c9a5d77c814177e14575。touch job [146468157607](https://github.com/1959124923wyz-sys/love-British-TV/actions/runs/47771298941/job/146468157607)，mouse job [146468157935](https://github.com/1959124923wyz-sys/love-British-TV/actions/runs/47771298941/job/146468157935)。均completed/success。两份日志分别明确14 records、13 exact arrival years、3 append-only proposals、1200 mode/year checks、5 negative controls、original production files unchanged；25 physical edges x 2 original coast masks zero overlap；140366 UTF-8 bytes完整夹具；191旧路线目录和旧路线操作通过，108实际年/模式断言每设备；LR08六边、LR09十一边、LR10八边各设备均有最终PASS。脚本使用真实鼠标/桌面模拟触屏首中尾及端点操作、专题往返刷新、错误年份/锚点拒绝、生产未授权入口拒绝；仅隔离response内存投影审批，未部署、未真机、本轮未重跑。另固定SHA的approved map UI contract run47771298942为success。两套岸线验证仅证明水域几何；保浅色虚线、地域外海现代锚点及原字段，不赋岛内港、海上具体船位或领土面积。LR10原coords [3.7,7.1]→[17.45,-62.45]，valid_years [1750,1764,1769]。任何新增1767或正文替换后须重跑真实候选浏览。单条正式整合后需跑不拦截生产数据、旧LR01/LR04、全图发布门槛与公开文案门槛；无共享脚本变动建议，公共回归归Dot。

## 公共许可与剩余阻碍

[SlaveVoyages Legal](https://legacy-aws.slavevoyages.org/blog/legal) 区分历史文献事实数据（public domain）与IMP推定数据（CC BY-NC 3.0 US）；链接可用，独立署名引用数据库与访问日2026-12-07，若涉及推定数据再核非商业用途/授权。本建议正文用实际购人地、抵达日期及船讯人数，不采用IMP人数/死亡率，不复制原始图像或大段原文。 [PortCities版权规则](https://www.discoveringbristol.org.uk/legal/)及册页均保权利标识；手稿图片再利用另取权利人书面许可，Museum原刊转录图不公开复制。用户尚未批准新claim；原船员册和Lloyd's List原期、Black Prince原期、Venus具体非洲地原件、Kitty匹配ID及原册、LR08 CO/T70、LR09逐船卷页/同期报刊、Quebec ID和真实到港日仍缺。未能取得的材料不标为已核。没有新增地图年份、生产变化或新部署。本报告自选优先最小LR10审批包，未擅自扩大范围。
