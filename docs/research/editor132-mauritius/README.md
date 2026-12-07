# 主编132｜孟买、马德拉斯至毛里求斯隔离接合包
基线 5a93239b35aa27d243d0b6a591cfbc342f3b92e3；只读参考 #888 7c89989245a44939ce88ca2771fef2dceb6a92b5。编号暂沿 #888 的 LR11-CALCUTTA-MAURITIUS，采用 LR11-BOMBAY-MAURITIUS 与 LR11-MADRAS-MAURITIUS；总控可在接合前统一编号。本分支没有生产文件变化，两个 JSON 均为 not_submitted，未伪造批准。没有合并、部署、修改 #888 或权限。

- 孟买：Sarah 1834 年 7 月 5 日离孟买（同期 Bombay Courier 7/8 第1页目视）、8月1日抵路易港（TJC印155页目视）；离港40自由劳工和抵港29印度工人为不同报道口径。Mertoun 1843 年 6 月15日抵港（政府网站印13页目视）。Lavinia 1838 排除，等待逐船出发证据。
- 马德拉斯：AGTF 印65图52及印101图25图注、名册标题已读索引转录；截图和直开失败，故原图未目视。Wardha 1889 与1890同名航次分开；1889女性分派不等于签约。原图确认后方可进入候选。
- 外海示意几何是手工提出的水域路径，不是船位史料；本轮在本地 GSHHS low/intermediate 两个精度进行初步 Mercator 折线/陆地多边形相交检测，7+8段均未与陆地相交；不是项目双岸线发布门槛，仍须实跑。各包包含独立来源键、正文增量、claim、路线及现有章节入口，绝不覆盖全文。T03-17两包共存；Madras 1889在T03-18作为接收制度的后续例证，不虚构实际登陆站。
- 在 #888 获独立批准并成为正式基线后，从新批量候选分支引入本目录；运行 `python docs/research/editor132-mauritius/water.py`；然后 `node docs/research/editor132-mauritius/apply.cjs bombay` 或 `... madras` 或两者，默认为仅内存 dry-run，检查碰撞、contract及精确逆增量。仅在实际审核、水域通过后使用 --write --owner-reviewed --water-reviewed；Madras 另需 --madras-originals-reviewed。命令只写本地候选的两个共享JSON，绝不自动提交。
- 现有 #888 的 scripts/mauritius_release_expectations.cjs 对还原后的固定blob有严格哈希要求；批量集成者须在其旧还原之前精确逆掉本包的 route/source/section blocks/claims，保留所有旧固定哈希和负例。历年旧目录、各旧浏览脚本同理，只增加两个精确记录与其年份，不放宽冻结。当前隔离包没有改这些共享脚本。
- 浏览：使用#888后未改候选作8766、应用本包候选8765；对每个已应用包分别执行 EDITOR132_PACKAGE=bombay|madras ATLAS_DEVICE=mouse python docs/research/editor132-mauritius/browser.py。以真实鼠标、逐边SVG顶层命中、视觉与点击路径一致、年度三模式、原专题双向返回、旧LR38/LR04/LR11共存为门槛；可按既有发布门槛另跑 touch。另含1834/1843同屏两独立顶层像素、分别实点击、刷新、同小节返回的专项；每次回图显式重新定位后复核稳定像素。当前没有本地完整仓库与站点服务器，项目双岸线及浏览尚未实跑，不报通过；旧全量CI绿方可合并。
