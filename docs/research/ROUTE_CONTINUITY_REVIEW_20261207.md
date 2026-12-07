# 主编92：全图航线连续性候选（2026-12-07）

固定基线 `16e2c144477b36b9ee69f936acde0dc01654f82f` (#832 后、#833 未引入)。独立草稿，不合并、不部署。正式页由 Dot 报告1603航线六段；本次读取基线数据确认，当前环境未能直接打开正式 Pages。浏览器以固定 main 工作树与候选工作树分别运行，区分桌面鼠标和模拟触屏。

## 一、原因与修复

* 原数据中 `segments` 是独立子线，不是连续坐标的显示丢失。不能无条件 flatten 或连线。只对史料明确且有双岸线门禁的七个 ID 增加绘制层修订，原始 JSON、来源、事件、专题、年代、地图疆界不动。
* 1603：澳门虚拟图书馆 Foster 编 Purchas [The Homeward Voyage pp.116–120](https://www.macaudata.mo/showbook?bno=b001894) 网页全文核读：2月20日离万丹，22—23日巽他海峡，26日出诸岛；28日南纬8°40′，3月13日越南回归线，4月14日南纬34°且马达加斯加在北；5月风暴失舵，近40°S、绕过好望角，无法靠非洲岸，6月16日见圣赫勒拿；7月5日离岛向西北，13日过阿森松、19日越赤道、29日见福戈未能自东过，8月12日越北回归线，29日过Santa Maria，9月7日Land's End外、11日Downs。仅连开阔海域的示意方向；不补具体风暴漂移、巽他海峡水道、停泊和沿岛水道。原书影印PDF未成功取得，使用馆方网页转写。
* 其他依据：William Bradley 的第一舰队航海日志、澳洲新南威尔士州图书馆第一舰队航次；Trinidad and Tobago National Trust 的 Futtle Rozack 圣赫勒拿补给；Smithsonian Fox wage book、Bristol Black Prince 船员名册；Brij V. Lal《The Journey of Girmit》；Royal Museums Greenwich Columbus PAF7709。每条复用原档案列明的 source_ids。坐标是海上方向的绘图控制点，不是原史料逐日坐标。
* 明确保留不确知的近岸、群岛、选择不同海峡、中途停靠和船次差异。地图悬停和同一详情显示简短航经位置不详。七条补连仅在原 ID、原 segments 和原 source_ids 精确匹配时有效。
* 原样保留虚线、颜色、笔宽、透明宽点击层、原图层优先级、Drake日期变更线多世界绘制。对原有显式海运分段关闭 Leaflet 线简化，防缩放把水上折点抹成穿陆；可见线与命中线同几何。修复图层重新加入后 SVG route ID 丢失：每次 add 重设 DOM ID。正常视口裁剪照旧。物理底图的非极地跨日期线环同时正确展开，避免假陆地；颜色、图层、原始地理数据均保持。
* 1846 Hindostan 尝试的加勒—亚丁补连在本地双岸线初查发现穿陆（斯里兰卡及其他陆地），舍弃，避免臆测绕岛哪一侧。没有将1846海运穿过1869才启用的苏伊士运河。
* 实证接缝缺陷：仓库 Natural Earth 110m 原始 125 个陆地多边形中，四个环存在 >180° 跳跃。斐济环第16号横跨全球，在南纬约16—17°形成假陆地带；欧亚环第90号及另一北极环也有错误接缝。原直接解码的投影交集使1603候选误报193441.089米；首轮旧浏览器在zoom4实际SVG交集误报37027.498米。修正三个非极地闭合环，经展开和相邻世界复制后为128个多边形；南极环原极地闭合保留、地理原文件不动。实测仓库原拓扑经修正后的独立投影相交计算：七条均0米；法国实陆111319.491米、斐济实陆33395.847米，圣赫勒拿以南的开阔大西洋0米。另以本地 GSHHS-i 独立检验七条均0米；本机 Natural Earth lowres 国界替代数据亦0米。专用 CI 使用仓库原拓扑及其独立 Python seam 解码再验收；不是通过删除岸线或放宽穿陆阈值实现。

## 二、28条新航线逐线决定

| ID | 决定 | 缺口与理由 |
|---|---|---|
| R15-1608-HECTOR-QALANSIYAH-SURAT | 保留端点 | 英国图书馆日志目录确认航次、具体逐日船位和近岸进出不详；尚待原卷。 |
| R24-1860-TRURO-MADRAS-DURBAN | 保留端点 | 官方抵港记载，未证斯里兰卡附近经过哪侧；不虚构。 |
| R29-1973-NORDVAER-PEROS-BANHOS-PORT-LOUIS | 保留端点 | 4月航次、5—6月另一次迁送区分；泊位、实测路线未知。 |
| R01-1774-AFRICA-BRISTOL-NEW-CALABAR | 保留端点 | 名册证明起讫，未证经过的海峡或具体码头。 |
| R02-1774-1775-AFRICA-NEW-CALABAR-ST-KITTS | 保留端点 | 名册证明强制横渡；装卸港、日期不详。 |
| R03-1767-1768-ELEANOR-CARLISLE-BAY-BRISTOL | 保留端点 | 提单目的地而非已抵港，不添加已完成航次。 |
| B03-1668-NONSUCH-GRAVESEND-RUPERT | 保留2段 | 英国至哈德孙海峡、岛间通道不详。 |
| B03-1773-DARTMOUTH-LONDON-BOSTON | 保留2段 | 绕行英国的具体路线不详。 |
| B03-1792-HALIFAX-FREETOWN-BLACK-MIGRATION | 保留1段 | 原已连续的海上方向，不加未经核停靠。 |
| B04-1787-1788-FIRST-FLEET-PORTSMOUTH-BOTANY | 5→3 | 大西洋开阔段、桌湾外海共同顶点补连；特内里费及里约港内水道留空。 |
| B04-1845-FUTTLE-ROZACK-CALCUTTA-TRINIDAD | 2→1 | 南非—圣赫勒拿—特立尼达方向，印度洋中段未知。 |
| B05-1926-STROMA-BANABA-AUCKLAND | 保留2段 | 群岛之间具体航道不详。 |
| B05-1926-STRATHLORNE-NAURU-PORT-CHALMERS | 保留2段 | 奥克兰至利特尔顿和太平洋中间段不详。 |
| B06-1603-LANCASTER-BANTAM-DOWNS | 6→1 | pp.116–120证实主要海域和航向；逐日漂移、进出港仍未知。 |
| B07-1774-FOX-CAMEROONS-DOMINICA | 2→1 | 同一次大西洋西向横渡，具体船位未知。 |
| B07-1764-BLACK-PRINCE-GOLD-COAST-ANTIGUA | 2→1 | 同一次横渡，装卸港未知。 |
| B08-1838-HESPERUS-CALCUTTA-DEMERARA | 保留2段 | 印度洋至大西洋中段未证。 |
| B09-1947-ORMONDE-TILBURY-FREMANTLE | 保留2段 | 远洋中段未证。 |
| B10-1669-NONSUCH-RUPERT-LONDON | 保留2段 | 返程跨洋中段未证。 |
| B10-1764-SALLY-ANGOLA-SOUTH-CAROLINA | 保留2段 | 中段未证。 |
| B11-1866-TAEPING-FUZHOU-LONDON | 保留2段 | 中段航路未证；不与同年的另条航次混合。 |
| B12-1846-HINDOSTAN-CALCUTTA-SUEZ | 保留4段 | 岛间、曼德海峡、苏伊士湾具体水路不详；测试补连穿陆被拒。 |
| B13-1916-SUTLEJ-V-CALCUTTA-MADRAS-FIJI | 3→2 | 孟加拉湾补连；印度—斐济中段与抵港日期异文保留。 |
| B14-1824-COLUMBUS-QUEBEC-LONDON | 3→2 | 锡利群岛—Downs的英吉利海峡开阔航段；大西洋中段、泰晤士拖带路线未知。 |
| B15-1613-CLOVE-BANTAM-BACAN-HIRADO | 保留3段 | 群岛间通道未证。 |
| B16-1948-EMPIRE-WINDRUSH-TRINIDAD-TILBURY | 保留4段 | 坦皮科、哈瓦那、英国绕行及跨洋细节未证。 |
| B17-1793-HINDOSTAN-CHUSAN-TAKU | 保留3段 | 分航、庙岛水道、避浅和河船转运另列。 |
| B18-1900-DWARKA-SIERRA-LEONE-MAHE | 保留2段 | 未证经圣赫勒拿实停、绕好望角或经其他海域。 |

## 三、旧航线审计与验收口径

逐线机器清单 `route92-inventory.tsv/json` 由 `scripts/audit_route_continuity_water.py` 读取 Git 跟踪的 data JSON 所有 routes；按 ID、文件、前后段数、缺口距离、航海类别、两岸线重叠、日期线和处理决定列出，重复档案分别记录。包含早期 Cabot、Drake、陆路、旧海上起讫示意和后期年表，不能将存档记录数量当作当前年份地图活跃数量。

原旧端点直线若穿陆，必须列入后续地理证据审核，不能仅凭两个城市生成假想海路；本候选未宣称全部旧海上端点线已水域化。既有Drake世界接缝保持原路径并实测两侧。候选双岸线以精确投影线段交集为准，新增连接不得穿陆；浏览器检查实际裁剪后 SVG 路径、鼠标与触屏选中精确 ID、来源链接、缩放、图层开关恢复以及当前 main 年表全结构和原 route IDs 顺序。

原历史批次浏览器以独立 fixture 精确预期已授权几何，不放松旧点击或原日历比较。第10批旧脚本的严格对照仅额外允许两行精确坐标期望替换；第18批原路径白名单固定到其发布 SHA，原 loader 与 archive 继续逐字核对。本候选自身严格路径白名单并禁止任何 data 文件改动。旧批次相对于更早历史基线若出现新增 route ID 窗口冲突，不在本次擅改快照比较。

## 四、验收状态

草稿候选。CI 尚须实跑并核查最终固定 SHA；未宣称正式部署或全部真实指针通过。
