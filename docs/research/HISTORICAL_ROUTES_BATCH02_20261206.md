# 历史航线第二批｜R01、R02、R03
基线 `622c76b7a562f7ef13a332515e6e98ace94c413f`（#812 与 #813 已合并）。接 [第一批史料登记](HISTORICAL_ROUTES_BATCH01_20261206.md) 的暂缓候选。本候选按项目所有者本轮任务明确限定的三条航线制作；不自行合并部署，不声称独立审查或正式站已上线。此前缺少正式事件入口，本轮改为独立航线档案卡（不是新事件、专题、或审批）。

| 航线 | 档案及阅读层级 | 地点及日期约束 |
|---|---|---|
| R01 Africa，布里斯托尔 → 新卡拉巴尔 | [Society of Merchant Venturers 船员名册 No.247](https://www.discoveringbristol.org.uk/browse/slavery/mustor-roll52)，独立馆藏目录全文，未逐页辨读原件 | 目录明载1774年自布里斯托尔至New Calabar；账期1774-09-29—1775-09-29，不当作确切出港/抵港日；不列货种或货量。 |
| R02 Africa，新卡拉巴尔 → 圣基茨 | 同一名册目录，随后赴圣基茨出售被奴役的非洲人 | 账期1774—1775，航段具体日、年未进一步确定；两年均可在单年窗口查阅这一份跨年证据，非连续航行或两次航次。岛屿级参考，不指认港口、人数、伤亡。 |
| R03 Eleanor，卡莱尔湾 → 布里斯托尔（提单目的地） | [BCC Record Office 糖货提单 AC MU 2 12d](https://www.discoveringbristol.org.uk/browse/slavery/bill-of-lading-for-sugar7)，独立馆藏目录全文，未逐页辨读原件 | Thomas Whitlock 承运糖货；1767-06-12—1768-04-23 是目录日期范围，不是航程起讫日；无抵港证据。不同船、不同时间，非Africa号返程。 |

历史地名：[SlaveVoyages / Stephen D. Behrendt](https://www.slavevoyages.org/blog/seasonality-in-the-transatlantic-slave-trade/155) 确认 New Calabar 即 Elem Kalabari，不是 Old Calabar；[GeoNames 2343495](https://www.geonames.org/2343495/elem-kalabari.html) 现代聚落参考 4.57032,6.97427。布里斯托尔沿用1497航线现代城市参考 51.4545,-2.5879；[GeoNames 圣基茨岛](https://www.geonames.org/advanced-search.html?q=islands&startRow=4500) 17.33653,-62.75769；[GeoNames 卡莱尔湾](https://www.geonames.org/advanced-search.html?q=Bridgetown%2F&startRow=0) 13.08787,-59.61475。均非历史泊位。史源核对日期2026-12-06。目录证据和现代地理证据分开，GeoNames只证明现代参考。三段每条仅两个端点，虚线是方向关系（即使穿越当代陆地也不是航迹）；不推测绕行或经停，不作面积、主权或实际控制。R02和R03的有效年份仅是证据窗口；滚动四年规则与第一批一致。

## 公开入口与安全范围
独立 `data/historical-routes-batch02.json` 仅含三条路线与七条来源。普通年份读取，不需 review 参数。加载顺序在现有18C研究补充之后，避免旧数据覆盖；只在三个固定ID、日期范围、来源、非领土语义等校验全通过时追加到原年代航线列表与史料字典；缺失或畸形整体拒绝，原地图继续运行。没有任何新事件ID、专题ID、坐标点图层或索引/审批修改。原 renderer、浅色虚线、22px命中区、开关、详情卡沿用；方向在原卡标题以箭头表达。R03标题和正文说明“目的地”与未证实到港。

## 验收范围与状态
专项静态检查验证差异只涉及三条航线数据、局部加载逻辑和脚本版本、本文与专项验收；验证读者清理后的正文仍保留关键限定，加载器拒绝畸形数据且原事件保持原值。复用第一批实际 Chromium 鼠标/390×844模拟触屏方法，对比固定基线和候选普通页面，实际点浅虚线命中区、展开史料、确认精确独立目录链接、验证单年及四年窗、恢复事件层、保留1497和第一批三线并比较原事件清单和地图事件资格；另对1797原入口清单作对照。模拟触屏不是实体手机。实际结果以 PR Actions 日志和截图附件为准；失败或未完成不称通过，不合并部署。交 Dot 集中验收发布。
