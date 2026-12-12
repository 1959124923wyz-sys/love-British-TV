# 主编98｜独立读者文案漏网审计（2026-12-07）
固定基线 `b6d5e6ba943da7a963a674f4e082ff204c8e5eb2`。仅新增独立测试、独立工作流与本报告；不改生产文件、现有过滤器、地图数据、几何或样式，不合并、不部署。

## 现有门槛的结构性漏项
- AGENTS.md 与 docs/READER_PUBLIC_COPY_POLICY.md 明确覆盖所有读者界面和全部世纪。
- scripts/browser_atlas_47_all_years.py 只扫 review18c=1、1497–1799 共303年，主要用生产 guard.visibleWarnings()/isWarning()；脚本不逐个打开档案、专题、搜索、折叠区。
- .github/workflows/atlas-47-public-copy-policy.yml 在数据/专题 PR 上跳过全桌面 gate；新增的 all_years 脚本也未列入原 paths。
- js/atlas-public-ui-guard.js 只观察 title、aria-label、placeholder 属性，逐文本节点匹配；跨内联标签、aria-describedby/labelledby、alt、CSS 内容及新措辞存在盲点。其 visibleWarnings 并非独立可见性 oracle。
- 旧 scripts/browser_public_route_release_gate.py 反向强制图例包含“缺段”“方向示意”和“非实际航迹”；scripts/browser_historical_routes_batch01.py 亦要求档案含“方向示意”“不是船舶实际航迹”。修法必须与航线主编同步移除这类文字断言、保留几何及点击断言，避免为测试恢复叠甲。

## 已核实的源级漏网（以下不是运行截图）
| 入口 | 固定基线位置、原文 | 最小修法（仅建议，生产未动） |
|---|---|---|
| 常驻图例 | index.html:44 “航线为方向示意，缺段表示同一航次该段航路不详。” | 删该分号后句，保留政治界线线型 |
| 折叠图例 | index.html:80 “航线为方向示意，非实际航迹。断开的航段仍属同一航次，缺段航路不详。” | 删航线附加解释；不改开关、颜色、实虚线 |
| 地点标签 | index.html:45 “（非疆界）” | 删括注，保留地点名称及可点击操作 |
| 航线气泡、档案 | app.js:390、943 共同取 js/voyage-geometry.js:92–98 routeDisplayNote；其拼接 continuity.summary 与 gap_notes，内部几何说明可能进入读者 | 在读者输出单独使用已证历史叙述；继续保留 routeDisplayNote 及 gap 字段供技术审计；不得臆造停港 |
| 专题入口 | js/history-stories.js:215 “ · 公开初稿” | 仅去读者标签；公开资格 gate 不动 |
| 专题正文 | js/history-stories.js:496 “公开初稿 · 史料独立复核尚未完成” | 去该公开段落，私有 publication_review、public_preview 及授权不动 |
| 年份状态 | app.js:2623 “ · 含预览章节” | 建议删后缀，保留可浏览至年份与不可用年份操作反馈；待主编确认 |
| 完整题名与来源栏 | app.js:396、js/history-stories.js:497、503–510：原题名/史料 label 输出 | 按实际命中逐条纠正文案，不删完整标题功能、事件锚点、出处 URL |
| 过滤器误杀风险 | js/atlas-reader-copy.js 的 authoringOnly、label 与 guard 的 “非英国…主权” 等宽规则 | 收紧为明确制图／编审主语；保留政治主体差异、原始引文及真实历史地理争议，不机械删“非”“不详” |

## 真实浏览器漏出与正例（当前基线的已合入候选 #836）
回读 PR #836：head `f7007c8f731ab729e3d106745fc9746c865cf7c6`，merge 正是本审计基线 `b6d5e6ba943da7a963a674f4e082ff204c8e5eb2`。同候选的 [真实桌面 Chrome 运行 #47741199475，job 146372747625](https://github.com/1959124923wyz-sys/love-British-TV/actions/runs/47741199475/job/146372747625) 结论 success；脚本 [固定版本 scripts/browser_historical_routes_batch19.py](https://github.com/1959124923wyz-sys/love-British-TV/blob/f7007c8f731ab729e3d106745fc9746c865cf7c6/scripts/browser_historical_routes_batch19.py#L190-L205) 先真实指针点击、等待对应选中 ID，再读取 #dossierBody.inner_text() 并强制全部预期字串存在；然后真点击来源折叠项并断言 URL。因而以下漏出不是猜测或注入的合成负例，旧测试反而强制通过它们：
- 1866 Great Eastern：03:22:47Z，桌面真实像素(1013,538)，18来源链接；原测试要求“原表未读”“中途未证段留空”“方向示意”“不是船舶实际航迹”“该段未作图”。必须保留原测试同时核验的“7月27日”“7月28日”“具体时刻有差异”和档案 URL。
- 1793 Hindostan：03:23:13Z，(1021,537)，13来源链接；原测试要求“未读手稿原页”“留空”“方向示意”“不是船舶实际航迹”。必须保留“异文”“4/5日”“礼仪争议”和 Add MS 35174 目录 URL。
- 1948 Empire Windrush：03:23:21Z，(1020,537)，16来源链接；原测试要求“不公布个人名册”“不硬定人数”“方向示意”“不是船舶实际航迹”。必须保留“异文”“6月21日”“6月22日”与国家档案馆来源。
- 1497 Cabot：03:25:15Z，(1014,513)，2来源链接，旧测试要求“1497年航行方向示意”。
- 1603 Lancaster：03:25:22Z，(1136,626)，5来源链接，旧测试要求“方向示意”。
- job 03:25:28Z 输出 `PASS candidate desktop1780x1020 real route pointers, archive links, year/layer controls and original event eligibility`。可查看该次运行附件历史截图；本主编没有重新下载或目视截图。新门槛将前三个真实档案中的异文/日期/来源设为永久正例，并识别这些具体负例。该证据属于已合入候选的真实浏览器断言与日志，仍需新脚本的固定头实跑核验所有其他入口。

## 新门槛
新增 scripts/browser_editor98_public_copy_audit.py：Chromium 1780×1020，普通 URL（不打开私有 review 参数）；按实际年份上限动态遍历全部年度，按年/十年抽查侧栏、搜索（含完整章档案）、事件与地图标记，1610纽芬兰和1762哈瓦那以真实鼠标补区域档案入口；逐个动态枚举公开专题（早期 published/pilot、serial published/approved、公开初稿及两个公开前代专题），打开正文及折叠详情；逐个实际 publicRouteAuditCatalog 航线走真实 SVG 鼠标命中、悬浮、点击档案、展开来源。检查可见文本、跨内联标签的块文本、title/aria/alt、关联描述、CSS 生成内容；不调用生产过滤器来判合规。记录命中全文、年份、页面、组件、截图、覆盖失败，任何命中或未完成覆盖使测试退出非零。工作流独立分片、fail-fast=false，数据/生产/测试 PR 均触发。另跑原 Atlas46 全仓宽扫描并交附件（候选，不直接判罪或批删），避免只依赖正则窄名单。其红项不能通过永久允许列表或删除史实消除。

正例固定来自公开原文：卡博特登陆地“至今没有统一答案”；Garifuna 1797年名册1,465与1,490人并列及“两种数字各有出处”。每篇专题对照源 JSON 的全部来源 URL 顺序与数量，不能用删来源来过门槛。分类器另有合成正负例，并在独立 Chromium 文档以真实展开控件验证跨标签文本、aria-label、关闭/打开折叠区（合成数据不作为真实页面证据）。基线早期索引39条、serial 147 published/approved、55 public_preview；运行时覆盖以实际普通页面、有效文章与实际航线为准，不将研究-only 自动公开。

## 验收限制与交接
本提交刻意保留真实源级问题，独立 gate 预期红，不可作为可合并候选。容器无法解析 github.com；新独立浏览器脚本运行须由 GitHub Actions 完成，报告及截图见每个分片 artifact，不能把源级发现当作已真实复现；以上 #836 的真实历史浏览器证据则可独立验证。年度扫描逐年覆盖普通页面，事件与地区/标记为抽样，不宣称每个事件、每个多重区域或每种搜索词穷尽。部分专题用现有公开 reader API 打开，而非全部从侧栏点击；真实入口仍对抽样事件检查，覆盖错误不得静默跳过。规则不是自然语言全知分类器，未来同义漏网需新增窄规则与真实正例。新增工作流是否设为分支保护 required check 由 Dot 统一决定；不得擅自变更分支保护。

## 需同步的旧发布断言
`browser_historical_routes_batch19.py` 的 16–35 行与 193–194 行逐条把编审和画法文字混在 `facts` 中；后续主编只移除这些话术的预期值，保留日期、异文、参与者、史料及链接，不能整体删断言。`scripts/browser_20c_release_cohort_01.py` 也把 `data-public-preview=true` 的可见初稿标签作为正例；应改成检验实际公开资格和文章可读、私有稿不可读，不要求可见审稿标签。原过滤器与发布 gate 均保持本 PR 不变。
