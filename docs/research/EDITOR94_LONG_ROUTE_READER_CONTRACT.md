# 主编94：长期殖民掠夺航线与专题双向联动（技术契约 v1）

基线 b6d5e6ba943da7a963a674f4e082ff204c8e5eb2。本候选不提供历史结论、线路坐标、实际年份、正文或史料。生产登记 `data/long-running-routes.json` 仅登记联合候选 LR01；其他夹具不入公开数据，测试仅通过 Playwright 本地请求替换注入合成数据；没有 URL 测试开关。不得复制测试记录到生产数据。保持原图例、线型、面板及既有发布门槛。

## 其他编辑窗口最小接口
只在独立考据完成后向该目录的 `long-running-routes.json` 合用已核记录，提交独立 PR；共享程序不用为每条新线改写。顶层 `schema=atlas-long-running-routes-v1`、`scope=route_dossiers_only`、`sources`、`routes`。每条 route：

- `id`：稳定 LR01/LR02…，可附后缀。 `route_scope=long-running`、`publication_review=approved`（须实际获授权，不能自批）、`category=voyage`、`travel_mode=sea`、`route_kind=documented-endpoints-connection`。
- `name,date_label,note,exploitation_mechanism,endpoint_confidence,endpoint_labels`：中文说明、端点类型和不确定程度、公司财税/私商等角色、掠夺机制。endpoint_labels 恰好两项，coords 为对应两项 [lat,lng] 地理参照，不冒称实际船位。
- `valid_years`：有明确同向同端点证据的升序整年（至少两个），`year=start_year=valid_years[0]`，`end_year=valid_years[-1]`。中间无证年份不画，滚动四年与十年模式也不外推。观察记录 `observations:[{year,vessel,source_id,locator}]` 覆盖每个实证年、至少两艘不同船；locator 应含原页/卷/条号及该船同向到达证据。不能用产区总表或单船例证替代。
- `source_ids` 必须指向同文件 sources，source 至少有唯一 id,publisher,title,url(HTTPS),access（确实读到的程度）。不要与现有来源 ID 重复。
- `segments` 是有据的水域折线数组；缺段用 `gap_notes:[{after_segment,from,to,source_ids,reason}]` 精确对应两段端点，reason 同时入 note。禁止自动把 coords 连线。v1 暂不接受跨日期线线路（必须另做经核实的分段/世界缝契约，不能补画）。保留 `dash_only:true,fill_authorized:false,territorial_claim:false,area_sqkm:null,exclude_from_area_aggregation:true,position_is_historical_survey:false,historical_control_boundary_verified:false,no_intermediate_stops_implied:true`。
- `related_event_ids`：已登记的关联事件 ID（可空数组）。 `story_links:[{story_id,section_id,year}]`：专题真实 ID、正文 section.id、对应实证年份，不能用未来事件年份替代；同专题同节一条。允许记录待批准专题引用，但直到该专题正式 approved/published 才出现入口。档案→专题定位当前航线来源节；专题→航线定位 link.year。全部引用在加载时核查 manifest 与 section，每条至少挂一个已批准公开专题，错误全目录拒绝并保留旧地图。真实新增必须通过原 public-route inventory、水域、缺段、实际 SVG 与点击门槛。

## 本次样板挂接（只用于接口，不构成史实批准）
| LR | 专题 ID / section.id |
| --- | --- |
| LR01–03 | E19-OPIUM-TRADE-CRISIS / auction 或 canton；E19-T26-OPIUM-WARS-CHINA-TREATY-PORTS / finance 或 humen。确切节由史料编辑确定。 |
| LR04 | E19-T03-INDIAN-INDENTURE-PLANTATION-LABOUR-1834-1899 / T03-20 或 T03-21；不预设时期或端点。 |

在指定基线，短篇 crisis 是 editorial_review/not_submitted；T26 与 T03 才是 published/approved。测试应证实短篇不通过新公开入口。除非得到正式批准，不将其改为 published；不修改正文或 manifest。地图档案保留实证年、来源与多船记录；专题按节复用既有按钮样式。URL 使用 year/story/route/section 四元组，原 event 分享路径独立；直接航线档案可 year/route 恢复。回原航线时恢复同年和当前标签页记录的原视窗，刷新共享链接采用有据线段定位。专题点击航线档案后可按原阅读路径返回；切换年份清除上一帧航线选择和旧地址；只在该年有证时才能重新选择。任何改变不得跳过旧航线回归与原发布闸门。

## QA
`node .github/qa/test_long_route_contract.cjs`；`python3 .github/qa/browser_long_route_reader.py`（本地 HTTP 8765）。测试生成器及浏览器脚本位于 Pages 默认排除的隐藏 `.github/qa/` 目录；测试注入是隔离的 QA 数据，并非历史数据；普通无注入页面只显示经审核的真实 LR 记录。测试脚本使用真实鼠标、桌面触屏模拟，并通过现有永久发布工作流的独立必过 job 执行。旧公开目录测试不跳过：仅在早期年份固定期望中独立叠加实证年份新线路。没有真机测试。Batch19 旧专项延续既有后继批次冻结方式：其原始精确范围断言对已发布 SHA 继续执行，候选仍要求 batch19 loader 和数据、考据档逐字不变。

### 12:47 更新：连续贸易走廊
LR01 现按明确用户指令改为 `continuous_inferred_trade_corridor`，一条segments序列、gap_notes空；推定几何记录在 geometry_precision、certainty、cartographic_note 中，历史端点/年份及来源独立。原有分段路线仍按原契约校验精确缺口；连续走廊不允许分段或隐藏接缝。公开文案不重复几何免责声明，不新增图例。详见 EDITOR94_LR01_JOINT_RELEASE_20261207.md；旧 d115907 不发布。
