# 主编95｜首次读者旅程（独立候选）
基线 main `9459586dab8b274e7c15155bc329fb4346f6a4ec`，正式 Pages run [47766255781](https://github.com/1959124923wyz-sys/love-British-TV/actions/runs/47766255781) build/deploy 成功。当前容器无法解析 GitHub / Pages 域名，不能冒称已操作正式页；专项同时真实打开正式网址及同 SHA 本地 worktree，记录可用性。
## 现有能力与问题
原 app.js renderEventList 按当前窗口或本章检索；1497–1599 隐藏 seventeenthEventTools。已有直接年份、世纪/十年、列表、原事件返回、窄屏停放/继续阅读及桌面键盘焦点；不要重写。初访者不知道某地在哪年发生相关事件时，须先知道年份再搜索本章。切换年代仍可能保留旧检索词。 
## 两种方案
1. 在旧事件栏扩展全站事件索引及筛选：全面，但改动 app.js 事件窗口、跨章节状态、渲染与可能的大量史料索引，容易混淆地图当前年份。
2. 单一常驻「找专题」入口，原生 dialog 以名称、地区或入口事件及可选确切年份筛现有公开专题目录。复用 eventById / setYear / activeHasEvent / focusEvent / HistoryStories 登记校验，不改地图、文章或年代。选择方案2。仅用户选择目的地时清除旧局部检索/完整章勾选，保留地图图层；取消、空结果、无效年份不改变历史时间；再次打开保留输入和结果；Esc/native focus 管理，不新增浮动阅读目录。
参考：[WHE Mapper](https://www.worldhistory.org/mapselect/)、[Atlas Temporis](https://atlastemporis.com/?lang=en) 的时间和地点检索，以及 [W3C Focus Order](https://www.w3.org/WAI/WCAG22/Understanding/focus-order.html)、[Keyboard Interface](https://www.w3.org/WAI/ARIA/apg/practices/keyboard-interface/) 焦点原则。未冒称实测参考站的交互。
## 范围
只允许 early published / serial published+approved 且实际登记入口事件；不引入初稿、研究目录、重设权限、新史料、地理或航线。搜索年份是实际地图入口事件年份，不自动假定整个历史时期每年存在事件。无确切年份时匹配已登记地点/名称优先并给出真实入口年份。
两个共享 index.html 加载行；其余生产代码独立。没有改 app.js、history-stories.js、原样式、现有工作流及任何历史数据。
## 实测设计
实际浏览器从1497首次进入、未知年份查纳塔尔，再选1860，读T03-20、返回、查1929冈比亚；另键盘专用冈比亚路径；640×850窄桌面及390×844模拟触屏。原生取消与焦点，精确年份、无匹配及错误年份不切换地图，未公开危机稿不被索引，窄屏停放阅读和恢复，真实入口事件和继续逛。基线原路径须先输入已知年份，再局部搜索并读、返回。专项输出原始截图/JSON；只以实际 CI 回执为通过证据，未合并未部署。

## 首轮浏览器记录与修复
[实跑 47773047623](https://github.com/1959124923wyz-sys/love-British-TV/actions/runs/47773047623) 确实打开正式 Pages 并完成1860纳塔尔阅读返回；固定基线桌面、窄桌面、键盘三路径通过。候选桌面、640px窄窗、390px模拟触屏完整通过；键盘在读完返回后再次 Escape 的焦点断言失败。修复：取消显式归还 masthead 入口焦点，选择目的地则仍归还档案标题；浏览器等待实际关闭和焦点状态，增加阅读时取消保留滚动的断言。首轮原始附件 16039159743。
[旧 batch02 47773047210](https://github.com/1959124923wyz-sys/love-British-TV/actions/runs/47773047210) 史料与真实指针通过、旧日历快照失败。原始附件 16038938361 的14个键逐字段比较：仅1860桌面和触屏 oldRoutes 从12增至14，分别添加 LR04-MADRAS、LR04-CALCUTTA，原顺序不变，其余字段完全相同。新增是已发布基线中的航线；本PR不改数据、旧脚本及发布门槛，交总控处理旧预期。

首轮失败截图 `reader-journey-candidate-keyboard-failure.png` 显示搜索框仍开着、查询文字被浏览器清空：Chromium 的 search input 默认 Escape 清空行为抢占了对话框关闭。显式拦截 Escape 的默认动作并关闭对话框；验证取消后查询文字亦不丢失。
