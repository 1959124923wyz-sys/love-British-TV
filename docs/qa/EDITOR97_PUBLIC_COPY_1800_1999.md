# 主编97｜1800—1999公开文案最小批次（独立候选）

基线 `b6d5e6ba943da7a963a674f4e082ff204c8e5eb2`。按 AGENTS.md 与 docs/READER_PUBLIC_COPY_POLICY.md，限定读者正文、标题、地理导读和史料显示名。55处字段（8篇文章32处；13条事件23处，8份年表）。逐字段原文/改文/路径见 [exact-edits](editor97-public-copy-1800-1999-exact-edits.json)。不更改索引、地图、路线、几何、证据或审核字段，不合并、不部署。

## 覆盖与剩余

- 普通入口登记候选：19世纪60篇批准专题、86篇年代细档；20世纪57篇批准专题、55篇公开初稿。共258篇；另1篇E19-E79-IONIAN-PROTECTORATE-1864为需显式审阅入口。实际读者入口以Chrome和现有渲染规则核对；此数字为登记范围而非逐篇人工阅读完成数。
- 年表19份：1800—1819合卷134条，1820年代114、1830年代183、1840年代479、1850年代605、1860年代230、1870年代204、1880年代224、1890年代352、1900年代224、1910年代208、1920年代231、1930年代225、1940年代377、1950年代357、1960年代229、1970年代104、1980年代53、1990年代87。此前对全部年表的公开字段进行了窄词扫描；逐篇广扫及剩余位置由独立审计生成 artifact editor97-full-scope.json/md，调用已有Atlas46广扫并额外检查编审措辞，不盲删命中。
- T26及四篇相关细档（鸦片贸易危机、第一次鸦片战争、第二次鸦片战争广州、北京劫掠与条约）及T03及五篇相关契约劳工细档共11篇避让；清单及共享事件ID检查见exact-edits。T03原文仍有1872年枪击位置制图措辞及资金归属限定句，交主编95。T26窄扫未命中，仍须广扫复核。E20-T094-FUND25的“地图仅定位新加坡这一制度背景”暂避让鸦片相关工作。
- 尚需人工复核：T05正文其余提示、T083/T084瑙鲁及磷酸盐相关导读、1850年代史料标签19C36-AJN-GFORT、E19-T20-1869-B69-E03统计表异文及编审语，以及广扫其余候选。真实史实争议、来源异文及证据不足本身均须保留。
- 公共模板交接：js/history-stories.js 普通入口按钮“公开初稿”、文章头“公开初稿 · 史料独立复核尚未完成”、地理导读底部坐标说明；以及完整题名折叠、专题年表 title 属性。不得通过改索引或审核状态掩盖。由负责公共UI的主编处理。
- 既有公共过滤器可能早已阻止部分源文字显示；浏览器前后证据记录实际可见性，不能把静态命中等同于已暴露。
- 旧版历史专项脚本有固定基线整卷/整篇比对（如Palawa、Indian Ocean Primary、Morant Bay等）；可能把本次授权读者文案视为越界。原测试未修改、未跳过。独立字段验收逐条复原基线，精确保护所有其他字段与锚点，不替代旧门槛，若冲突交总控协调。

## 验收

独立 workflow checkout 固定 PR head，先执行现有广扫与公共文案静态测试，再逐字段复原完整JSON核对；实际Chrome 1780×1020运行基线/候选两端，普通年份进入事件、实际点击专题、正文、地理导读、展开史料、返回原事件，逐条记录 DOM、截图、锚点、来源URL、旧句可见性。浏览器初次打开事件沿用已有测试桥接；阅读按钮以真实鼠标点击。报告需以实际Actions结果为准，代码存在不等于通过；当前为候选，不得直接发布。

## 第二轮：旧专项合用修复（本次候选）

- 58处精确公开文案：原55处中的T081、T099、T074修订及T099第8节三处新增逐字段替换。T081现有来源E20-T081-SRC-PASS馆藏指南（What information is in passes及馆藏讲座五年契约、十年返程条件）；T099现有E20-T099-SRC-PARJAN及E20-T099-SRC-PAR的1971-01-20、03-26原始议会问答。保留原3000字门槛、所有来源/锚点/段落数量、审核字段，不添加填充性免责。
- T074旧句断言改为包含机构自报804、530、194、另18及独立估计约549的连续原句核对；保留原#809发布的三路径精确证明（40dbcd65ef3acf5110c7c32456115e2769767856）与所有其他事实及34锚点断言。
- 首批航线及#815：仅允许E19-IR-1861-LETTERKENNY-RELIEF-APPEALS的一个description从精确旧串变为新串；原#815两字段修订、路线路径、来源、许可、原始文件字节、原独立发布路径验证照旧；#815测试文件自身只接受预定的三处逐字转换。
- Palawa及印度洋旧索引/年表检查：在原历史发布固定SHA上保留原索引、历史事件及年表约束（33e7c078c3a131970523a68efa260cf9a40aead9、4e07edc86373a584ba3308f990e1671eef335d92），当前数据另外逐份完整比对已固定的主线b6d5e6b并仅应用本批精确文案；此前正式主线已有Garifuna索引、首批航线及T20纠正，不把它们算作本批变化。GIS、锚点、来源ID、发布许可等原断言保留。
- scripts/editor97_exact_copy.cjs 固定精确变更清单的Git blob a32901e6ba79bba548bdd615b62aa5b93dce4f85，拒绝旧值不同、清单篡改、坐标变化。独立路径白名单含本批确切旧专项脚本和T074专用workflow（不涉及共用发布workflow）。
- 此批仍须独立验收：与其他批次合用时若同一受保护整卷或索引有另行批准修改，由Dot精确集成；不把未知差异概括为允许。所有CI与浏览器以新SHA实际执行记录为准。

### 浅克隆与合用说明

T20原专项浅克隆缺少原发布SHA c22b079…，故仅在T20专项工作流完整取历史并按确切SHA补取；首批航线旧字节比较精确纳入这两处取数修改，未改变任一测试命令或发布步骤。#845独立路径校验仍严格等值；独立候选路径证明固定于b64e5128…（该次提交尚无T20专用工作流取数改动）。合用PR中保留该历史证明并要求本批全部精确路径存在、整份生产JSON及许可/锚点/来源数据仍精确比对；额外路径只登记为别的编辑负责、未获本检查认可，交Dot整体集成门槛。本批不改公共发布工作流。共同long-route-reader若缺少#842的.test脚本由Dot核实整合，不在本批补入。

## 主编100独立接力（2026-12-07）

正式基线 `9459586dab8b274e7c15155bc329fb4346f6a4ec`，继承 #845 `017311f753171ef53aca1e4176ca40d574934582` 的28个路径（旧候选与正式主线各自修改路径无交集）；本批 73 个精确字段，保留旧清单原值、来源、锚点、审批、坐标与非文案字段。霍伊马两字段改为“史料涉及布尼奥罗王国的Mparo，约在今霍伊马一带。”，旧T31固定事件整对象断言仅接受这两处字面替换。T083/T084再清理地理导读及一处正文，保留3000字下限和法律裁决差异，原#813发布路径约束固定在622c76b7…，当前文件另做整对象精确核验。仅改本批独立审计及两专题专项验证，不改公共渲染、公开发布门槛、T03/T26。原共同long-route-reader缺脚本问题由正式基线提供 .github/qa/test_long_route_contract.cjs；不绕过公共检查。独立Chrome基线更新为正式9459586，补霍伊马及两磷矿专题。此处为候选实施说明；真实Actions结果须单独查验。未完成全部宽扫人工裁决与逐篇页面复扫，不可视为全批验收。

### 交叉回归修补（首轮候选CI实际失败）

47776467770 evidence 在 #815 发布文件字节级比对发现本批 T31 测试发生精确授权修改。新增 expectedHoimaTest：仅将固定旧测试的 const 改为 let，并在原完整对象断言前插入本批两字段旧值/新值精确断言。原发布路径、所有其他测试字节、史料、几何、路线与权限检查全部保留。无跳过或通配符放行。

## 主编100第二轮：全范围候选中可确切改写的残项

依据 #845 实际扫描附件（259 个专题/细档、19 份年表、4620 事件、635+144 候选），新增 22 处，累计 95 处精确白名单。包括霍伊马正文同步、帕拉瓦导读及其他地图/编务话术；保留史料异文、法律区别、旧坐标、源链接及锚点。每份新改正文按去锚语法字数核查 ≥3000。新增浏览器案例由已修改专题的公开注册事件产生，仍须真实 CI 结果确认。

- e19-t45-palawa-war-removal-remains-1803-1878.json：1 处，正文 6003 字
- e19-t41-matabeleland-conquest-cattle-chimurenga-1888-1899.json：2 处，正文 7730 字
- e19-t47-australian-incarceration-removal-labour-1838-1899.json：4 处，正文 6047 字
- e19-t51-pacific-labour-guano-jurisdiction-1843-1899.json：6 处，正文 4489 字
- e19-t29-malaya-north-borneo-1824-1898.json：2 处，正文 3369 字
- e19-t22-indian-frontier-expeditions-1861-1898.json：2 处，正文 3569 字
- e20-t071-british-honduras-forest-land-labour-1900-1981.json：1 处，正文 3322 字
- e19-t06-belize-guiana-timber-land-rights-1814-1893.json：2 处，正文 4142 字
- e20-t054-gambia-groundnut-tax-labour-1900-1965.json：2 处，正文 3694 字

暂未修改候选：[["e19-t31-east-africa-company-protectorates-railway-1884-1899.json","body below 3000",2724]]。本次不等同逐篇逐事件真实页面验收；共享渲染残项仍交主编98。

## 第三轮：霍伊马正文与可核史料内容及公开初稿残项

T31原正文去锚语法不足3000字，第二轮暂缓；此轮仅依据该篇已有来源中的公报刊期、议会辩论、旧档案及条约研究等明确记载扩充历史叙述，并同步霍伊马正文。新增 22 处，累计 117 处；原引用、锚点、发布状态不变。每份新改正文去锚语法核查 ≥3000 字。

- e19-t31-east-africa-company-protectorates-railway-1884-1899.json：9 处，正文 3279 字
- e19-t10-irish-famine-evictions-estates-1842-1861.json：1 处，正文 6976 字
- e19-t40-southern-africa-mines-labour-war-1866-1899.json：1 处，正文 5732 字
- e20-t047-tanganyika-land-sisal-meru-petition-1916-1961.json：1 处，正文 3060 字
- e20-t035-iran-oil-concessions-and-revenues-1901-1954.json：1 处，正文 3138 字
- e20-t076-south-atlantic-islands-governance-mobility-1900-1999.json：3 处，正文 3079 字
- e20-t078-australia-frontier-wages-land-rights-1900-1979.json：2 处，正文 3447 字
- e20-t102-congo-crisis-british-diplomacy-1960-1965.json：2 处，正文 3089 字
- e20-t097-britain-colonial-migration-nationality-entry-1948-1999.json：2 处，正文 3010 字

暂未改：[["e19-t15-indian-uprising-reprisals-1857-1859.json","body below 3000",2826],["e20-t047-tanganyika-land-sisal-meru-petition-1916-1961.json","sections.11.heading","nonunique or anchor"],["e20-t098-collections-provenance-and-restitution-1900-1999.json","body below 3000",2988]]。公开初稿权限原样保留。

## 真实 CI 前一轮及磷矿历史路径修正

f12cc630 的 run 47776809765：desktop-before-after 成功；exact-and-inventory 中73处精确数据和 T19/T20/T31/T38 全部通过；随后磷矿保护失败，因为 #813 的合并提交 622c76b 含并行航线变更。通过 GitHub compare 核实原始独立候选 a3e4e55e9c66ddd2e491cb2d3ae05b9b68218908 相对 92cc950 恰好变更原有五个文件。现仅将历史隔离路径检查固定在此 SHA，另验证合并版本两篇文章与原候选全对象一致；当前全文仍对正式9459586逐字段核对。未放松门槛。

## T51 旧段落最低长度回归

运行 47778963821 的 primary-source-and-gis 在原测试第14行发现两段19及17字低于20字门槛。保持原测试不变，按该节已有Moore返乡研究及1864年FRUS外交回函的已记录史实展开为两段完整历史叙述。仅改同两处精确新值，仍共117处，无新增字段；所有T51段落本地数据检查≥20字。


## 主编103 独立接力 #854

固定继承 `1409545ef6682e42de419ca69634e003c2c212de`。原117条清单原样保留；新增 20 条，累计 137。只改五篇公开导语、T06交接、T08正文及三事件长短描述、T047标题和正文。T08依据已有19C-T08-A20-S02（FRUS 1894 d243，1894-07-13格雷沙姆致贝亚德）和19C-T08-A20-S03（联合国RIAA XXVIII pp.333–337，1897仲裁条约第I–V条及换约时间），保留真实历史争议。T047只改section heading，不改同值证据claim。新改正文去锚语法长度：{"e19-t36-egypt-sudan-conquest-1875-1899.json":5519,"e19-t41-matabeleland-conquest-cattle-chimurenga-1888-1899.json":7730,"e19-t40-southern-africa-mines-labour-war-1866-1899.json":5732,"e19-t34-gold-coast-asante-conquest-1844-1899.json":7095,"e19-t22-indian-frontier-expeditions-1861-1898.json":3569,"e19-t06-belize-guiana-timber-land-rights-1814-1893.json":4166,"e19-t08-falklands-guiana-boundary-1832-1899.json":3185,"e20-t047-tanganyika-land-sisal-meru-petition-1916-1961.json":3089}。所有来源、审批、锚点及非文案字段由固定精确清单回归核验。

冈比亚旧专项47779787161第11行「待核」改为正向史实、七个来源URL、四事件年份、地理与填色许可检查，原段落、源对象及公开状态断言保留。首批航线47779787544 artifact 16042927927逐字段比较：24组22组相同，仅两设备1860 oldRoutes尾部新增LR04-MADRAS、LR04-CALCUTTA（11→13），368 rows、295 eventKeys均相同。已交A线#856 comment 7477152290，不改公共测试。#854固定版独立正文47779789636、T51 47779787682、preflight 47779787459均成功；新SHA以新CI为准。

## 主编103 交叉回归与短稿补足

2de7965 的冈比亚专项 47788088567 evidence/desktop 均通过；独立精确检查 47788088450 的137项字段与非文案数据约束通过。共同test_serial_story_contract.js:139发现T22导语118字，保持原120字门槛及公共脚本不变，以该篇既有图姆隆赔款与那加税役史实补足。另依既有来源19C-T15-NAM-INDIA、19C-T24-PERIM-WATER及19C-T24-KUWAIT（QDL 1857档案说明、1899协议原件转录）、E20-T098-SRC-M/K/L/T/I（Met/NCMM联合声明、Te Papa、UNESCO）补足T15、T24和T098，改写编务和制图句，保留不确定的史实。T098只改公开标题，保留证据claim。累计 147 个精确字段；正文和导语长度：[{"path":"data/stories/serial/e19-t22-indian-frontier-expeditions-1861-1898.json","lead":154,"body":3569,"minParagraph":39},{"path":"data/stories/serial/e19-t15-indian-uprising-reprisals-1857-1859.json","lead":130,"body":3043,"minParagraph":61},{"path":"data/stories/serial/e19-t24-aden-gulf-oman-persian-war-1809-1899.json","lead":200,"body":3146,"minParagraph":44},{"path":"data/stories/serial/e20-t098-collections-provenance-and-restitution-1900-1999.json","lead":153,"body":3388,"minParagraph":77}]。实际新SHA回归另查CI。

### 固定候选与新正式主线的集成交接

2de7965 的独立 workflow 47788088450 两 job 成功：精确137项及真实Chrome前后对照；附件16045563848为259篇/19卷/4620事件全期扫描，16046087928为桌面证据。最终正文878f60a逐字段校验：相对于#854，原117项精确清单完全相同；四篇追加修改的对象经指定字段替换后与当前JSON完整相等。原独立正式基线9459586，当前主线24e140427fb115250cceb2bb9e703cad9b11a258较其推进5提交。Git compare证实主线变动65路径、正文候选58路径仅交集scripts/test_historical_routes_batch01.cjs；此路径是#854继承旧校验修改，本轮未编辑，A线集成必须保留当前主线assertArchiveAndReaderFacts、原公开路线门槛以及正文精确expectedData/expectedRaw、#815历史快照和财政/霍伊马原检查。不得以任何一边整份覆写。#858关闭留档、#859为同一独立枝唯一开放草稿；主线前进及新CI触发异常均不等同候选已集成验收。当前宽扫仍留T27、T042、T075、T095、T037等后续实质史料裁决，历史争议及T03/T26保持。


## 主编106：新主线独立集成

基于 24e140427fb115250cceb2bb9e703cad9b11a258，精确移植 #859 01bbe5682c1d3d508e14375bf9f0d0480e47f5c3 的147项清单及其他独立验收；唯一重叠脚本以新主线为底，加入 manifest 固定的 expectedData/expectedRaw 及 #815 三个测试/工作流精确转换，保留 assertArchiveAndReaderFacts。独立审计路径基线及桌面前后对照改用新 main，增加冈比亚原专项调用；其余公共脚本（含LR04精确日历和真实点击）原样保留。新候选须以本SHA实际CI证明，不合并、不部署。


### 主编106：#861 三项旧专项验收纠偏

原固定 1dc7894 的 Gulf 47791322551 在原四文件范围比较即失败；#803 原独立 head 6a30a37fd60f46fbb8402747c3dc879211544a4f / base 9f913d01e4278a5c1b5e51be93d965d51d09f653 的四路径精确等值保留；已合 34f60a3b911d19239e52cbaa66cef68a5d7d92cf 的两篇原文与原候选字节相等，现行T24只允许 manifest 精确两字段。独立批次范围仍由 audit 全路径等值约束，原测试的史料/锚点/来源/三节压缩证明保留。印度洋47791322849、塞舌尔47791322674的证据均通过、旧标牌DOM断言失败；改为实际普通入口、登记状态、批准专题分享正例、T065公开预览分享负例、真实review-only普通入口负例，继续原来源/地理/链接/返回。新增同一新脚本对24e1404与候选的成对真实桌面工作流；未改147项正文、原公共渲染及旧航线。新固定SHA结果以CI为准。
