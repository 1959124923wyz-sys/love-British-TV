# 主编143｜毛里求斯、英属圭亚那→英国原糖（独立研究包，2026-12-10）

**研究状态：未启用地图。** 基线 `ccaf2a75f25bea3210139dadc28856121376e00e`（85条长期航线，含已发加拿大四线）。仅新增本说明和配套JSON；不修改生产目录、专题、地图、权限、共享工作流；交主编140独立接入，不合并不部署。

总控8独审入口：https://chatgpt.com/c/6b190e8e-c478-83ea-9e9f-d36fc2dce564?messageId=6c031b98-3bb1-4ddc-a705-ad6f231938d4

## 1. 原表、核证状态与独立旁证

加拿大自治领统计局1935年帝国糖业贸易报告，馆藏 CS32-D-63/1935E-PDF。
- [馆藏](https://publications.gc.ca/site/eng/9.831794/publication.html)
- [印21 / PDF51：英国原糖进口](https://publications.gc.ca/collections/collection_2017/statcan/CS32-D-63-1935-eng.pdf#page=51)
- [印17 / PDF43：毛里求斯、英属圭亚那出口背景](https://publications.gc.ca/collections/collection_2017/statcan/CS32-D-63-1935-eng.pdf#page=43)
- [印18 / PDF45：圭亚那续](https://publications.gc.ca/collections/collection_2017/statcan/CS32-D-63-1935-eng.pdf#page=45)
- [印22 / PDF53：表续与原表来源](https://publications.gc.ca/collections/collection_2017/statcan/CS32-D-63-1935-eng.pdf#page=53)，脚注引1932年7月帝国糖业联合会备忘录。

**未完成原影像目视核证。** 已读馆方索引文本；直接PDF、截图、下载、替代政府域名均未获得影像。不能声称已核十格原图。原页链接保留，未伪造图像或另存扫描。印17与18为同一报告背景，独立旁证另用Hansard。原表日历年截至12月31日，进口国英国按来源地区列原糖；单位为1000 long tons，保留一位小数。两条方向按岛屿/区域表示，禁止单港或航次归属。

| 年 | 毛里求斯 | 英属圭亚那 | 帝国分项合计 | 原表帝国合计 | 差额 |
|---|---:|---:|---:|---:|---:|
| 1926 | 203.9 | 34.0 | 513.9 | 511.9 | 2.0 |
| 1927 | 192.6 | 31.9 | 412.5 | 412.5 | 0.0 |
| 1928 | 184.1 | 47.5 | 552.6 | 552.6 | 0.0 |
| 1929 | 275.0 | 23.9 | 703.0 | 703.0 | 0.0 |
| 1930 | 136.0 | 33.5 | 543.2 | 543.2 | 0.0 |

1926年差2.0千英吨，优先核全列，不用合计差倒推任一目标格。1927—1930年算术一致仍须原图，不能因此自动启用。完整分项复核表见JSON。

印17的背景：毛里求斯1925—1929年年均糖出口约216千英吨，九成以上输英。英属圭亚那1930年本地产糖出口至英国24,157吨，与英国进口表33.5千英吨并列，不替换。同页对加拿大出口的85,929与86,097两处不同数暂不取舍。印18提到从加拿大进口精糖，作为精炼市场联系的背景；不增加反向航线。

[1946-12-03 英国议会](https://api.parliament.uk/historic-hansard/written-answers/1946/dec/03/sugar-imports)，HC 431 cc36–38W 问81：千英担，原表百分数按整数。

| 地区/年 | 本地出口总量 | 输英 | 比例 | 口径 |
|---|---:|---:|---:|---|
| 毛里求斯1920 | 3592 | 2681 | 75% | 殖民地本地糖出口 |
| 毛里求斯1937 | 6161 | 5702 | 93% | 殖民地本地糖出口 |
| 英属圭亚那1920 | 1675 | 377 | 23% | 脚注(b)：输英出口记录缺，用英国未精炼糖进口登记替代 |
| 英属圭亚那1937 | 3631 | 1363 | 38% | 殖民地本地糖出口 |

一般糖贸易统计不自动视为原糖；不拼接1926—30进口序列，不以1920/1937两点扩成连续有效年。1946-02-20答复另列1937毛里求斯糖进口286,570吨，但英属西印度和圭亚那合计367,800吨，不能分配圭亚那数。其1945调拨说明采购与实际英国进口不同。1930年议会有关优惠与糖价危机的讨论显示市场制度和价格风险，不据此估算利润或掠夺金额。

## 2. 可先采用的原专题追加段落（独立议会证据）

### e20-t064-2

毛里求斯糖业的土地经营与海外市场紧密相连。英国议会1946年公布的回溯统计显示，1920年毛里求斯本地糖出口为3,592千英担，其中2,681千英担输往英国，占75%；1937年分别为6,161千英担和5,702千英担，占93%。大园主、独立蔗农与佃农都依赖甘蔗进入糖厂和糖货获得销路，但拥有土地、取得信贷及参与分成的条件不同。

来源键：LR143-UK-SUGAR-HC1946-DEC03、E20-T064-SRC-LAND、E20-T064-SRC-LAW。保留原有段落、事件、时期、来源和所有加拿大贸易增量。

### e20-t064-8

英国的采购和实际运输在战时可以分开。英国食品部1946年2月说明，1945年购入的毛里求斯糖货因航运安排调拨到其他供给地区。战后采购价的分配涉及糖厂设备、生产者收入、工人工资和福利。1950年议会答复列出毛里求斯成年男性各工级平均最低日工资：1948年11月为3先令8便士，1949年为4先令1便士，1950年为4先令2便士；同一答复列出榨季约5.8万人受雇、淡季约5.1万人。每英担原糖采购价与日工资是不同的收入环节，季节性就业还影响家庭全年所得。

来源键：LR143-UK-SUGAR-HC1946-FEB20、E20-T064-SRC-SUGAR、E20-T064-SRC-WAGE。保留原有段落、事件、时期、来源和所有加拿大贸易增量。

### e20-t069-1

英属圭亚那的糖园面向多个帝国市场。英国议会1946年回溯统计显示，1937年当地本地糖出口共3,631千英担，其中1,363千英担输往英国，占38%。加拿大与英属西印度的贸易优惠安排也影响糖货销路。拥有土地、糖厂与销售渠道的庄园经营者可以取得糖货销售收入，同时承担价格波动和经营成本；当地雇工主要从劳动报酬和自家耕作取得生计。

来源键：LR143-UK-SUGAR-HC1946-DEC03、LR143-SUGAR-HC1930-PREFERENCES、E20-T069-SRC-STATE。保留原有段落、事件、时期、来源和所有加拿大贸易增量。

### e20-t069-6

1937年殖民地输英糖出口与全地区供出口糖产量是两个统计项目。1946年12月18日的英国议会答复还记载，住在糖园的家庭通常获配庄园内的小地块，许多非住园家庭拥有或租用土地种植食物；政府为土地安置购入一处可供150户家庭使用的庄园。不同工类每周平均工作3.5至5.5天。糖货采购价能否转化为足够的家庭收入，取决于工资水平、实际就业天数及取得耕地的条件。

来源键：LR143-UK-SUGAR-HC1946-DEC03、E20-T069-SRC-WAGE46、E20-T069-SRC-WAGE44。保留原有段落、事件、时期、来源和所有加拿大贸易增量。

## 3. 原图复核后才可接入的数值段

### e20-t064-2

1926至1930年，英国按来源地区登记自毛里求斯进口的原糖依次为203.9、192.6、184.1、275.0和136.0千英吨。加拿大1935年帝国糖业贸易报告还估计，1925至1929年毛里求斯年均糖出口约216千英吨，九成以上输往英国。英国精炼市场的需求与蔗地、糖厂和收购关系相连，影响大小生产者的销路。

来源：LR143-UK-RAW-SUGAR-1935-P21、LR143-UK-RAW-SUGAR-1935-P17。**待原图核证，不直接发布。**

### e20-t069-1

1926至1930年，英国按来源地区登记自英属圭亚那进口的原糖依次为34.0、31.9、47.5、23.9和33.5千英吨。同期殖民地也向加拿大输出糖货。当地庄园的销售收入受两地市场需求与贸易优惠影响；工人能否分享市场收益，还取决于雇佣条件、工资和土地机会。

来源：LR143-UK-RAW-SUGAR-1935-P21、LR143-UK-RAW-SUGAR-1935-P17、LR143-UK-RAW-SUGAR-1935-P18。**待原图核证，不直接发布。**

## 4. 接力条件

- 先做原页目视：两行十格、五列年份和千英吨表头、1926全部分项、印17/18背景；报告明确原图状态和异文，不猜值。
- 原图无疑后，按确证年度建立 `LR143-MAURITIUS-UK-RAW-SUGAR` 与 `LR143-GUIANA-UK-RAW-SUGAR`（暂定ID）；毛里求斯岛屿贸易区、英属圭亚那区域、英国沿海贸易区。只用现有 annual_directional_records / trade_imports 契约，区域端点，虚线。研究包不绘生产线。
- 原专题四个小节按ID追加，不改既有年限与事件；T069-1的加拿大段和三个来源键原样保留。
- 最终由接入主编在当时最新主线上再次排重并跑双岸、双端原生点击、正文往返和全图；当前研究包不是发布候选。
- 已证实的独立议会背景先交，原图不可见的候选数值保持待审。

## 5. 来源登记

- **LR143-UK-RAW-SUGAR-1935-P21** — The sugar industry in Canada with special reference to Empire trade (1935), printed p.21；[原件](https://publications.gc.ca/collections/collection_2017/statcan/CS32-D-63-1935-eng.pdf#page=51)；印21 / PDF51，Imports of Raw Sugar into the United Kingdom，Mauritius、British Guiana 两行，1926–1930各栏；印22 / PDF53 脚注引 The Sugar Federation of the British Empire, Memorandum on Empire Sugar, July 1932；official indexed text retrieved; screenshot and direct PDF retrieval failed; ten values not visually certified; 1926 subtotal mismatch。
- **LR143-UK-RAW-SUGAR-1935-P17** — The sugar industry in Canada with special reference to Empire trade (1935), printed p.17；[原件](https://publications.gc.ca/collections/collection_2017/statcan/CS32-D-63-1935-eng.pdf#page=43)；印17 / PDF43，Mauritius 与 British Guiana 条目；official indexed text retrieved; original scan not opened; context only。
- **LR143-UK-RAW-SUGAR-1935-P18** — The sugar industry in Canada with special reference to Empire trade (1935), printed p.18；[原件](https://publications.gc.ca/collections/collection_2017/statcan/CS32-D-63-1935-eng.pdf#page=45)；印18 / PDF45，British Guiana 条目续；official indexed text retrieved; original scan not opened; context only。
- **LR143-UK-SUGAR-HC1946-DEC03** — Sugar Imports, 3 December 1946；[原件](https://api.parliament.uk/historic-hansard/written-answers/1946/dec/03/sugar-imports)；HC Deb vol 431 cc36–38W, question 81 and footnote (b)；official parliamentary full text read; corroboration separate from 1926–30。
- **LR143-UK-SUGAR-HC1946-FEB20** — Empire Sugar, 20 February 1946；[原件](https://hansard.parliament.uk/Commons/1946-02-20/debates/458ee7d5-4cf6-4aa4-adf1-a78d44bc2d2d/EmpireSugar)；Mr Gammans / Sir B. Smith, 1937 imports and 1945 diversion；official parliamentary full text read; Guiana aggregated with British West Indies; no new raw-sugar year。
- **LR143-SUGAR-HC1930-PREFERENCES** — West Indies And Canada (Preferences), 3 December 1930；[原件](https://hansard.parliament.uk/Commons/1930-12-03/debates/6ece890a-c707-4be4-87c3-4c5eb2c4b57c/WestIndiesAndCanada%28Preferences%29)；reciprocal tariff agreements 1912, revised 1920 and 1925；official parliamentary indexed answer read。
- **LR143-SUGAR-HL1930-DEPRESSION** — West Indian Sugar Industry, 30 July 1930；[原件](https://api.parliament.uk/historic-hansard/lords/1930/jul/30/west-indian-sugar-industry)；debate on sugar price and wages, Mauritius wage cuts and Guiana concerns reportedly operating at a loss；official indexed debate; attributed claims, not audited firm profits。
- 原T064来源：E20-T064-SRC-LAND / LAW（原土地资料）；[SUGAR 1947-03-12 HC434 cc1321–2](https://api.parliament.uk/historic-hansard/commons/1947/mar/12/sugar-price)；[WAGE 1950-11-29 HC481 cc150–1W](https://api.parliament.uk/historic-hansard/written-answers/1950/nov/29/mauritius-sugar-workers)。
- 原T069来源：E20-T069-SRC-STATE（原圭亚那农业部庄园历史）；[WAGE44 HC398 cc842–3](https://api.parliament.uk/historic-hansard/commons/1944/mar/22/british-guiana-sugar-industry-wages)；[WAGE46 HC431 cc1949–51](https://api.parliament.uk/historic-hansard/commons/1946/dec/18/british-guiana-sugar-workers)；1946工资转录的美元/分单位错位，不自行恢复数字。只采用土地与就业天数及采购制度原文。
