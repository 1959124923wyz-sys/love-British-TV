# LR26 独立可应用增量包（非生产）
冻结基线 2309a09522679144247125b5998688140aa06453，研究稿 b129e61fa24b699ab76ba12865180c2f208d1926。Dot 已目视核指定印18/PDF167，六个卢比数固定，不重新考据。北美不入图。

- delta.json：完整三条可验证的生产对象、共用4来源、两处原小节3段正文、3个新增文章来源与2条来源声明；原专题的 NCERT / 官印请愿继续复用已有 ID。LR26 / LR26-FR / LR26-HAMBURG 为拟定ID。
- apply.cjs：默认只核验。对冻结基线的干净 detached worktree 使用 --apply，才写目录及原专题，严格逐 ID 追加；--verify-applied 检查实际文件与逆向基线逐字节一致。不会自动写活动分支或合并。执行示例（在本独立包分支根目录）：

```sh
git worktree add --detach /tmp/lr26-preview 2309a09522679144247125b5998688140aa06453
node docs/research/editor125-lr26/apply.cjs --check /tmp/lr26-preview
node docs/research/editor125-lr26/apply.cjs --apply /tmp/lr26-preview
node docs/research/editor125-lr26/apply.cjs --verify-applied /tmp/lr26-preview
cd /tmp/lr26-preview
git diff -- data/long-running-routes.json data/stories/serial/e19-t17-bengal-indigo-assam-tea-coercion-1840-1882.json > /tmp/lr26-production.patch
```

- audit_water.py：原项目双岸线50边逐边零穿陆，控制例不动。
- browser.py：同尺寸1780×1020桌面鼠标与模拟触屏，HTTP真页面，1861年的五条同屏线（含旧LR76、LR139）、1862年的四条（含旧LR76），保旧年模式窗口与SVG，对每条真实顶层触点点击；首年全50边、次年9边、两年12个真实端点；两个原小节六次原事件→正文→线路→原滚动→刷新，以及每线双向地图返链，原表链接。
- 隔离工作流只在研究分支 push 触发，临时 worktree 的目录不进入提交，不调用发布工作流。运行后以真实 job 日志为准，不能把待运行算绿。

已在本地按原项目 GSHHS-intermediate EPSG:3857 算法运行最终50边（basemap-data 2.0.0、Shapely 2.1.2、pyproj 3.7.2），全为0m；陆地控制111319.490793m，开阔水域0m。仓库实际 Natural Earth 110m 与真实浏览器通过与否另看隔离CI。初始五处陆交已调整；最终端点不变、无具名中途港、无苏伊士运河、仅虚线。不同外海参考点仅为绘图可辨。

交接：接 #924 完成后的正式主线按 ID 再排重、以实际合并基线核对旧增量，移植 delta 并对每个历史冻结门槛精确逆回本批；不要整文件覆盖、松旧断言或把隔离测试当成最新生产全量。全量发布预检需在最终合批候选真实运行。研究分支不合并不部署。
