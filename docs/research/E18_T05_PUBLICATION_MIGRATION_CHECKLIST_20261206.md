# E18-T05 出版迁移候选｜待正式批准

冻结依据：#798 `7d66ad4f237bbc995f0310f456c60d78680fc38f`；总控1终核后的史料放行建议由用户转达，**不是正式批准**。仿照 #725 制作 → #727 出版的分工，本PR独立准备迁移与可执行演练，不能提前登记已发布。#798 不改动、不合并；正文与证据仍以冻结版本为唯一迁移输入。

## 1. 保全与发布前签署

- [ ] Dot 核对 #798 的最终独立意见及正式批准人、批准时间、适用 SHA、审批依据与明确的点状展示范围。记录在候选 JSON 的 approval_record（目前全部 null）；未授权不得补填。
- [ ] 对照候选 JSON 的10个 Git blob：正文、事件集、控制转换说明、证据登记、原专项/浏览器/工作流、原T05母题、1126交叉表及原ZIP。确认26节79段、28来源、23原事件、13具名参考点、10无坐标、9原候选、5 A键，零控制面、零路线、零推定面积。原始档案转引不升格为直接核读。
- [ ] 同时保全 #798 证据记录第7节：Davidson 4月12日主日期及11日异文，2,248登船与2,026抵达口径，David船长群体206、Palacio 17日异文，巴利索拘押及居民自主行动。原文、source_keys、access、verification_depth、数量与坐标不得因出版迁移而改写。
- [ ] #798 已完成候选证据/桌面专项（run 47636532846），仍待正式出版批准。批准前不得把研究稿合并当作已发布，不在本PR实际启用正式字段。

## 2. 正式批准后的原子迁移范围（本PR全部不改）

| 文件 | 获授权后的最小操作 |
|---|---|
| data/stories/serial/index.json | 只加入候选 JSON 的 proposed_registry_fields 对应一行，明确 status/published 与 publication_review/approved；与冻结23个 event_ids 完全相等；保留 E6-T08 前序。不得加 public_preview。 |
| 正文 e18-t05-*.json | 采用冻结字节，仅转换 article schema 为 atlas-major-story-v1 以及经正式批准覆盖的 publication_status/publication_review/publication_approval/editorial_status；逐节 review_status 仅在批准明确覆盖时迁移。标题、段落、来源、地理导读、证据深度、历史结束字段不重写。 |
| chronology-preview-garifuna-1763-1797.json | 保留既有文件路径和 schema、统计/来源；仅把 T05 数据集及23事件的出版/编辑审核状态元组同步为正式；不影响其他数据集。不把 actual_control_polygons_approved 从0改为其他值。 |
| app.js | 只在 T05 加载段接受其原 research_only/not_submitted 状态，或经正式索引同ID、同路径、同23事件支持的 published/approved 状态。原23条数量、来源、点位与零几何检查保留；其他预览加载器原样。 |
| preview-18c-index.json、js/history-stories.js | **不占用**。现有 reader 先正式登记，后预览登记，registerStory 按ID拒绝重复；保留57条预览登记原样（含T05），既避免位置下标依赖，也避免移除其他条目。正式登记合法后 T05 优先；若正式登记撤回且恢复研究状态，原审读入口仍可用。 |
| scripts/test_serial_story_contract.js | 只在正式批准后新增 T05 的严格白名单ID；所有既有规则保留。 |
| T05专项脚本及工作流 | 原来只接受 research_only 的断言改为两种明确契约，已批准模式仍必须查真实正式登记；保留 db9b82aa 几何冻结、原始证据、逐字段比较。普通入口 gate 由 blocked 改为 published 仅发生于获批发布PR。 |

同一发布PR中完成以上联动；不把 #798 原稿和迁移候选直接合并发布，不单独先切索引。候选演练对当前 reader 与 loader 的实际代码锚点失败即停止，不扩大其他预览的门禁。cache/版本号如部署回归确证需更新，另报占用 index.html，不预先改。

## 3. 可执行演练（只在本机/CI隔离工作树）

```sh
git fetch origin refs/pull/798/head
python3 scripts/test_e18_t05_publication_migration_fixture.py
python3 -m pip install selenium==4.28.1
python3 scripts/test_e18_t05_publication_migration_fixture.py --browser --report-dir /tmp/t05-fixture-results
```

脚本只能建立 detached 临时 Git worktree；以固定 SHA 的 blob 校验并复制6份冻结文件，原ZIP及母题/交叉表只核对、不改。临时副本先执行现有 T05 专项、原档审计、严格正式契约与 ordinary blocked gate；再模拟完整状态迁移，只在临时副本生成批准标记，实际变更 article/事件集/正式索引/T05加载段及共享白名单的测试副本。没有生成可提交的正式补丁，也无写回模式、提交或部署命令。测试脚本中模拟状态值只是夹具，不是实际批准记录。

- [ ] 静态：源正文逐字段相等（仅模拟出版状态变化），全部源对象与证据深度相等；事件对象除模拟状态元组逐字段相等；原索引条目/预览索引不变；严格白名单+正式文章契约真实执行。
- [ ] Chrome普通1797：分别真点击罗阿坦、特鲁希略，显示合法唯一专题入口、导读、1796巴利索跨年定位、事件档案与返回原1797事件。浏览器原测试输出成功仅重标为 SIMULATED_FIXTURE_PASS_NOT_PRODUCTION。
- [ ] 其余预览：普通、review18c、review19c三种URL，比较其他每一预览专题的原事件入口数量，不能增减；T05单入口、23事件运行时年份和坐标逐项相等。
- [ ] 撤回：在同一临时工作树恢复正式索引、T05加载器及冻结未审数据/正文，再次真实点击1797双入口，返回 BLOCKED_AS_EXPECTED。
- [ ] 结束：删除临时工作树，源checkout的生产字段和HEAD逐项不变。保留日志/截图于临时目录或CI artifact，不把模拟登记写入任何正式字段。

## 4. Dot 正式发布与撤回

在独立批准后，基于当时最新 main、核对 #798 固定SHA及生产分支相对本候选基线的差异；协调共享文件占用，按第2节制作为独立出版PR。改动不触碰其他故事、图标、地图样式、已发布文章或其他预览。全适用CI（正式契约、空间语义、公共文案、桌面导航、T05专项、旧预览回归）必须通过。仅在获得正式合并/部署授权后由Dot发布；正式 Pages 部署成功后用无 review 参数的生产站根URL执行 `python3 scripts/browser_e18_t05_publication_gate.py --base-url https://1959124923wyz-sys.github.io/love-British-TV/ --mode published`，两处原事件均真点击通过方可登记正式上线。核验正式分享链接、刷新及返回体验，旧专题和其他预览抽查正常。部署失败/入口不通/出现额外预览时停止，不记录为上线；按独立出版提交反向恢复状态、单一正式登记及 T05 loader，原稿、点位、原始研究与预览保持。撤回后再跑 ordinary blocked gate。

**当前状态：待正式批准。只交迁移候选、隔离演练及验证清单。**
