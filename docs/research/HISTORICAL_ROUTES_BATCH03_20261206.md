# 历史航线第三批｜1668 Nonsuch / 1773 Dartmouth / 1792 Halifax–Freetown / 1870 Cutty Sark
基线 `e2b1d7ea7df02e43d175d7280b5fa3f2d03da99e`（#814已合并）。按本轮项目所有者指定四项核查，均有证据，四条独立航线候选。不自行合并、部署或审批其他专题。采用B03稳定ID，不猜测总控既有编号。
 
| 航段 | 核查来源及证据层级 | 决定 |
|---|---|---|
| 1668 Nonsuch Gravesend→Rupert River | [Joseph Robson 1752节录Gillam日志，附录印页5/PDF页107](https://upload.wikimedia.org/wikipedia/commons/5/57/An_account_of_six_years_residence_in_Hudson%27s-Bay%2C_from_1733_to_1736%2C_and_1744_to_1747._By_Joseph_Robson_%28IA_accountofsixyear00robs_0%29.pdf#page=107)数字化文本索引清楚记6月3日离Gravesend、9月29日达Rupert's River，页图抓取失败；非Gillam原稿。[Manitoba Museum探索背景](https://manitobamuseum.ca/shedding-light-on-the-darker-history-of-nonsuch/)与[原住民口述历史介绍](https://manitobamuseum.ca/about-us/indigenous-connections/)索引可读，直开失败；克里人长者Louis Bird叙述相遇与帮助。 | 1668单年；[GeoNames Gravesend](https://www.geonames.org/search.html?country=GB&q=Kent)51.44206,0.37106，鲁珀特河口沿用1660S-E095 51.49,-78.76；非历史码头或实测堡址。贸易探索先于1670特许。 |
| 1773 Dartmouth London→Boston | [TNA公司1774赔偿请求](https://www.nationalarchives.gov.uk/explore-the-collection/stories/request-for-compensation-for-the-boston-tea-party/)转录索引可读、直开失败，列1773年9月托运及James Hall，涉及三艘船。[Rotch 1774-01-06函和1773-12-31运费清单，Tea Leaves印页350–352](https://www.gutenberg.org/cache/epub/24321/pg24321-images.html)全文可读，明确London→Boston。[Colonial Society of Massachusetts Hutchinson书信校编](https://www.colonialsociety.org/publications/4959/tea-ships-arrive)全文与导言支持11月28日抵外港。 | 1773单年；不把外港抵达当清关；不归用三船合计茶货数。GeoNames伦敦51.50853,-0.12574，波士顿沿用E18C-T20-1773-BOSTON 42.35843,-71.05977。 |
| 1792 Halifax→Freetown | [Parks Canada Thomas Peters](https://parks.canada.ca/culture/~/link.aspx?_id=00F7823EE12F45D79DB1136F3B5F0031&_z=z)及[Black Migrations](https://parks.canada.ca/culture/designation/evenement-event/migrations-sierra-leone)官方全文可读，土地请愿、殖民歧视及社群组织，1792年1月1196人15船出航，建立Freetown；Peters继续争取土地、自由与自治。 | 1792单年；社群在殖民压迫下作出的选择，非奴隶贩运；不混用1800年牙买加马龙迁徙。沿用E18C-SLE-1792-HALIFAX-EMBARK 44.647401,-63.590651及FREETOWN-ARRIVAL 8.48714,-13.2356（GeoNames 2409306互证）。 |
| 1870 Cutty Sark Shanghai→London | [London Museum](https://www.londonmuseum.org.uk/collections/london-stories/cutty-sark/)全文确认首航至上海、携茶10月13日返抵；[RMG茶贸专题](https://www.rmg.co.uk/stories/maritime-history/cutty-sark-tea-trade)全文交代鸦片战争后贸易扩张；[RMG官方日志目录 RSS/CL/CS/2](https://www.rmg.co.uk/collections/archive/rmgc-object-565176)全文列首航卷册1870-02-14—10-18，未逐页校读手稿。 | 1870单年；日志文书范围不作实际离港或抵港日，馆方日期分列。茶货非鸦片船。GeoNames上海1796236，31.22222,121.45806，伦敦同上。 |

去重：固定基线1660年代原路线为空，1870年代只有1875 Dido和1879 Leonidas两条，18C Sierra Leone、T12黑人自由、T20公司茶税、Zong及七年战争年代文件无路线；已核普通加载链和十份review补充（仅Statia→St Kitts、Bencoolen→Batavia、1720 Hanover三段、Codrington→Bridgetown及Revenge→Nassau等不同路线）。既有1668抵达和1792起讫、1773茶税事件保持，不新增或改动事件、地图点、共享索引、审批。未把研究事件当作公开专题授权。1870空间数据仅有上海通商背景点，并非同船航线。

独立数据 `data/historical-routes-batch03.json` 仅四条和18份来源；原#812/#814数据与加载器不变。普通URL在四个年代均可用时追加，任何畸形批次整体拒绝，部分研究预览模式（无1870年代）保留其原有范围。地理参考点的来源与事件史源分开；引用原有地名坐标不改变研究状态。四条均两端点、单年、沿用浅虚线及22px命中区和原详情，标题箭头方向，直线跨陆地也不是实际航路。未绘中途点、历史泊位、疆界、面积。没有新专题按钮。

验收：专项静态检查固定基线差异、所有证据限制、加载器恶意/缺失数据拒绝，原专题审批和原坐标不动。真实Chromium普通URL 1780×1020鼠标、390×844模拟触屏，比较基线候选四个新年及前两批七条旧线，实点路线、展开全部史料、图层恢复、单年和四年窗、直接年份URL、1668原事件及正式专题返回，1797原事件清单及地图资格对照。实际结果以CI日志及截图为准；不声称实体手机、原档影像或正式站验证。Dot统一发布。

回归脚本衔接：#814 的原专项只允许初次PR的固定差异；已正式合并后，本轮保留该原证明模式，并在其后代版本中逐字比较已发布的第二批加载块、数据与史料登记。第二批浏览器旧路线比较仅排除第三批四个精确新增ID（不排除任意前缀或未知项）；本轮专项反向以#814上线版为基线，四条新增及前两批全部路线实点回归。原第二批流程仍运行，不改其工作流、原路线和史料。
