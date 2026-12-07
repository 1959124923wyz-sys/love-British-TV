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

## 复验与取舍（固定 4ff684b）
[47774519690](https://github.com/1959124923wyz-sys/love-British-TV/actions/runs/47774519690) 最终专项成功；基线、候选桌面、窄桌面、键盘、模拟触屏及正式站均完成。附件 [16039938271](https://github.com/1959124923wyz-sys/love-British-TV/actions/runs/47774519690/artifacts/16039938271)。键盘打开搜索→正文→取消→原事件→再次打开搜索的最终版本已通过，原键盘回归 47774520172、原阅读回归 47774520088、原窄屏回归 47774520021、发布预检 47774520233 和公开文案 47774519708 成功。上一版键盘读取第一节时 scroll=466，但通过反向Tab到顶部搜索入口后 scroll=0，故之前的取消滚动断言只证明打开当刻保留，不能宣称保持跳转前的466。新增成对实测相同1929年巴瑟斯特、同一冈比亚正文、1949子档案返回原锚点、退出、重进同节、再进入1860纳塔尔专题；记录每阶段真实按键手势数与 Tab 数。计数定义：一次键/组合键或一次输入文本均计一手势，不代表最短路径，不模拟中文IME按键。附加首访无结果/非法年恢复，基线与候选各15年×3窗口真实逐年控件的LR04显示精确验证。没有生产代码变化。暂建议保留一个「找专题」入口：未知年份能找主题，有确切年份时原事件查找仍保留；不另增快捷键或直接跳过历史档案。具体比较以新增实测报告为准。

## 批13准确兼容交接（仅建议，不改共享检查）
证据：指定 [47774519866](https://github.com/1959124923wyz-sys/love-British-TV/actions/runs/47774519866)（candidate 4ff684b），实际水域双遮罩、史料、基线及候选四次真实桌面/模拟触屏指针均通过，最后快照断言失败。原始附件 [16040981160](https://github.com/1959124923wyz-sys/love-British-TV/actions/runs/47774519866/artifacts/16040981160)，28个键。基线日历 SHA256 fce147d823b27ce51cce3a4e90d8336c9d02a89e63b28c4f3981779c4d9557b3，候选 f22df6c0a253bb8b1be29e3a9313214587a9dee345bf43dbe76119477890fb89。
- 原冻结基线 3aa9b1acf558a2f7102bb3b3b454eaf4b6be46ca 没有 data/long-running-routes.json；正式9459586与4ff684b该文件相同 blob 6cdaaa958b6bd25bacaec0a2b869fe9827d7b78a。
- 只有4键、每键仅 oldRoutes 不同。桌面1780×1020、触屏390×844各在1866：1→2，原 B11-1866-TAEPING-FUZHOU-LONDON 后追加 B19-1866-GREAT-EASTERN-VALENTIA-HEARTS-CONTENT（现有脚本已归一）；各在1860：12→14，原最后 R24-1860-TRURO-MADRAS-DURBAN 后精确追加 LR04-MADRAS、LR04-CALCUTTA（次序相同）。其余24键、全部 rows、eventKeys 完全一致。先按既有B19规则归一，再仅替换这两个1860列表，完整对象相等已用原始附件复算。
- 这不是连续年份通融。LR04-MADRAS 实证年 [1860,1864,1878,1896,1897,1898]；LR04-CALCUTTA [1860,1864,1874,1878,1884,1896,1897,1898,1899]。1866两条均不出现。批13快照只涉及1860这一纳塔尔实证年；不修改其他年份、事件资格、B19现有规则或航线有效年。
- 集成者可在 scripts/browser_historical_routes_batch13.py 现有B19检查之后、最终 assert compared==baseline 之前插入下列最小精确断言（已部署LR04的固定版本适用，保留原全对象断言和原始截图、真实指针检查；未来其他新增仍会失败）。不在#853修改该共享脚本：

```python
    compared=dict(compared)
    for key in ('desktop1780x1020-1860','touch390x844-1860'):
        before=baseline[key]['oldRoutes']
        after=compared[key]['oldRoutes']
        added=['LR04-MADRAS','LR04-CALCUTTA']
        assert all(x not in before for x in added), (key,before)
        assert after==before+added, ('Unexpected LR04 route delta',key,before,after)
        compared[key]={**compared[key],'oldRoutes':before}
    # Existing final assert compared==baseline remains unchanged.
```

## 2026-12-07 体验线交接：065031a 实跑及 Atlas47 初始化
固定成对实跑 47779238221（artifact 16041259132）成功：同一1929年巴瑟斯特事件，读冈比亚首节、1949子档案返原锚点、回原档案、再次读同节、再读1860纳塔尔。实际按键/组合键或一次文本输入计一手势（非最短路径、非IME计数）：首次档案 61→13（Tab 55→6）；第二档案 54→40（Tab 47→33）；全部 152→90，减少62（40.8%）。其余阅读阶段手势完全相同。原版本保留；单一找专题入口有实际价值，不加新功能。首次无结果四设备均恢复，2版本×15年×3窗口90项纳塔尔年月核验通过。新增正式/候选刷新复位与未经批准专题检查，独立实测不改阅读器。
指定 47779238208（job146497085502）九幅图与注入负例先通过，后全年度原脚本在初始化 max==='1799' 150秒超时，未进入303年循环。失败附件16042820879的原截图显示1497初始空白地图、加载中、找专题按钮未出现。两版本原 app.js 与全年度脚本 blob 完全相同，故先排查共同初始化而非改上限；截图本身不能确定 CDN、JS 或数据失败。独立矩阵在固定9459586及065031a的原始 worktree、原Selenium版本、原两个脚本（固定blob校验）、原URL、原150秒条件、原全年度检查及退出状态下运行，额外采集控制台、请求失败和初始化状态。没有更改共享Atlas47脚本、工作流、A线文件、index.html、app.js或旧日历。实际回执为准，不提前判断根因。

## 新正式公共渲染集成（独立接力）
基线 24e140427fb115250cceb2bb9e703cad9b11a258（已合 #856，保全该次公共渲染/日历/真实点击及现行发布门槛）；来源 #853 固定 9d2e78e329c7e80e5437c604205cf3f838608fa9，不推原枝。JS/CSS 原 blob 不变；index 仅新增两行原引用；其余为本独立专项、说明。验收使用新基线 worktree 和候选精确 HEAD，原 #856 的新 Atlas47九图脚本及303年脚本逐blob校验，旧日历/指针逐字节保护，完整公共门槛自动触发。不复制旧的共享测试。新增单一入口数量和公开文案检查、实际卡博特1497专题到1929冈比亚的跨世纪路径；原完整键盘计数、子档案续读、退出、刷新、窄屏、触屏、无结果及未批准专题负例保留。所有旧实测仅历史记录，新结果必须以本集成 SHA 为准。

批01原独立工作流未因index加载引用触发（其path列表不含index）。本独立工作流额外原样执行该批全部证据命令、原冻结基线92cc950b6d5fdcddef1ca8e5f1852504e2c6e5aa以及#856真实鼠标/模拟触屏脚本 blob 63a4bbed00a9c03662a478100ed7ff6d87485e38，不变更共享工作流或任何断言。各批真实回执仅认最终固定集成SHA。

首轮固定 15c0e4fec437e096c53d0290f73879ebafed21de：独立47790917715的两版Atlas47原九图及303年均过；成对键盘152→94，正文刷新、窄窗、模拟触屏、权限均过。唯一新增早期用例第474行误期望未知年份必为1497。实际失败截图附件16046602617显示卡博特未知年份返回1498第二次出航；新基线专题目录含departure-1498，原年表data/atlas-1497-1500.json确认1498年、visible_from1498、标题「卡博特率船队再次出航」，因此是夹具预期问题。原模块按事件文字精确匹配优先的规则正确，不修改生产。现在严格断言departure-1498/1498，实进文章返回后再明确查1497及四个原真实登记事件，实进实退，再至1929冈比亚。保全部原门槛。
