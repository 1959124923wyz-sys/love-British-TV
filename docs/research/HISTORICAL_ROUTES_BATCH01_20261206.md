# 历史航线第一批｜R15 / R24 / R29 与大西洋三条暂缓候选

基线 `92cc950b6d5fdcddef1ca8e5f1852504e2c6e5aa`（#811 已合并）。只认领总控36条中的本次指定6条；不修改其他航线、事件、专题、审批、地图几何、公共索引或加里富纳。

## 可公开验收候选（在本PR内，尚未发布）

| 编号 | 显示年、船及方向 | 关联既有正式事件 | 证据及边界 |
|---|---|---|---|
| R15 | 1608 Hector，Qalansiyah → Surat | 1600S-E016；E6-T12 published/approved | [BL IOR/L/MAR/A/VIII](https://searcharchives.bl.uk/catalog/040-001104334)目录记17 Jul–19 Aug 1608；日志原件未逐页核；旧事件另依公司史目录写1607，保留不改，不把日志覆盖期等同抵港日期。 |
| R24 | 1860 Truro，Madras → Durban | E19-T03-1860-TRURO；E19-T03 published/approved | [南非政府2020纪念讲话](https://www.gov.za/news/speeches/premier-sihle-zikalala-arrival-indian-indentured-workers-south-africa-16-nov-2020)明确马德拉斯到德班及1860-11-16；[UKZN船次索引](https://gldc.ukzn.ac.za/ships-list-1860-1911/)互证抵港。未声称原始航海日志或人数已核。 |
| R29 | 1973 Nordvaer，Peros Banhos → Port Louis | E20-T066-LAST73 / RESIST73；E20-T066 published/approved | [英国当事方书面陈述](https://api.icj-cij.org/sites/default/files/case-related/169/169-20180215-WRI-01-00-EN.pdf#page=62)，2018-02-15，文件169-20180215-WRI-01-00-EN PDF页62、印页56，引2003高院案；全文索引读取，页图抓取失败。4月27日离岛与抵港拒绝下船为同一航次，5月26日至6月13日最后一批另属一航次。只绘4月航次，非ICJ裁判认定；原专题及事件保持。 |

均使用现有 `documented-endpoints-connection`、`dash_only:true`、两个现代具名地点参考点（纬度、经度顺序）；沿用原航线 SVG pane、22px hit stroke、开关及文献详情。R15 参考 GeoNames 71799 与1255364；R24 参考 GeoNames 1264527 与原德班事件点；R29 沿用原两事件的 Marine Regions 19799 与 GeoNames 934154 参考点。所有连线仅表达方向和起讫关系，即使跨越现今陆地也不应理解为航海路径；无插值经停、无控制区、无面积。详情题名以箭头表明方向；不增加箭头绘制或额外图层。按原年窗规则：仅本年或近四年/本十年至今；不跨越未发生年份。与原事件关联在数据中保留，原事件仍通过原日历/地图进入专题；现有航线详情并无跳转专题按钮，不在本批重做。

## 18世纪研究候选（仅本文登记，不加载地图，不改审批）

| 编号 | 证据支持的方向 | 来源 | 暂缓原因 |
|---|---|---|---|
| R01 | Africa，1774 布里斯托尔 → 新卡拉巴尔 | [PortCities Bristol, muster roll No.247](https://www.discoveringbristol.org.uk/browse/slavery/mustor-roll52)，Society of Merchant Venturers 档案，账期1774-09-29至1775-09-29 | 可核目录；未逐页辨读原件，未找到该船对应正式事件入口。不把账期当航程日期；新卡拉巴尔具体地点需另核，不设坐标。 |
| R02 | 同一 Africa号，新卡拉巴尔 → 圣基茨（1774–75账期内） | 同上；[同一目录列表](https://www.discoveringbristol.org.uk/browse/slavery/P700/)明确是No.247；格林纳达、牙买加及回布里斯托尔的另一条描述属No.193 Reliance，不能移入Africa | 无确切航段日期或正式事件入口，保留顺序与被奴役者在圣基茨出售的档案说明，不推测经停、具体港口或人数。 |
| R03 | Eleanor，卡莱尔湾（巴巴多斯）→ 提单目的地布里斯托尔 | [PortCities Bristol / BCC Record Office, AC MU 2 12d](https://www.discoveringbristol.org.uk/browse/slavery/st-james-fair-bristol/P1960/)，目录日期1767-06-12至1768-04-23，Thomas Whitlock、糖货 | 提单只支持装运目的地，未证明实际到港或具体航次日期；与Africa号不同船、不同时间，不合画成同船三角。无对应正式入口，暂不绘制。 |

普通入口约束：现有公开18世纪专题目录只有加里富纳，与三条贸易候选无关，不借其入口或修改其审批。后续独立史料核验应先确定各自合法公开事件、精确档案页、地名及时间范围，再单独提候选。

## 验收

新增专项对比基线和候选的三个年代数据，仅追加3航线及6份来源；原事件、原航线、原来源保持原样，索引和地图代码不变。真实浏览器分别以桌面和模拟触屏窄屏验证原1497控制、三条航线点按、史料详情、关闭/恢复开关、年份前后可见性、原事件/专题入口和点击遮挡；实际运行结果以PR CI日志及附件为准。未经核验不标记通过，不自行合并部署。
