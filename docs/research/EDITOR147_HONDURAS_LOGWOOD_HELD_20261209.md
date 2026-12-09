# 主编147：英属洪都拉斯至英国染料木（待图验，不提产）

固定基线 `4defe7a947ceb0b5ae084f51d1f950e4aaefe708`，75条、261条长期航线来源。候选ID `LR147-BRITISH-HONDURAS-UK-LOGWOOD` 暂用，原规划ID未找到。仅关联原 E19-T06 的 T06-18（1875木材公司）；原正文、事件、所有正式目录与界面保持原样。

| 年份 | 统计表位置 | 原行 | Quantities (Tons) | Value (£) |
|---|---|---|---:|---:|
| 1871 | [印43 / PDF56](https://escoe-website.s3.amazonaws.com/wp-content/uploads/2020/09/18143209/Annual-Statement-of-Trade-of-the-United-Kingdom-1871.pdf#page=56)，右侧 General Imports (Articles Free of Duty) | Dye Woods—Logwood—British Honduras | 9,174 | 43,550 |
| 1886 | [印54 / PDF65](https://escoe-website.s3.amazonaws.com/wp-content/uploads/2021/02/11181042/Annual-Statement-of-the-Trade-of-the-United-Kingdom-1882-1886.pdf#page=65)，General Imports (Articles Free of Duty) | Dye Woods (Contd.)—Logwood (Contd.)—British Honduras | 15,591 | 96,653 |

两卷由英国海关统计处编制（1871卷扉页署1872、C.664；1886卷卷首署Custom House Statistical Office、1887年6月、C.8037），ESCoE提供数字本。文本中1871的8个来源行之和等于Logwood总数39,346 Tons及£195,801；1886的两项英国属地行（25,431＋15,591 Tons；£109,739＋£96,653）等于小计41,022 Tons及£206,392。此为文本内算术交叉核对，不替代影像。

四数字有文本支持，web截图失败、直接下载失败，未见原页影像。1886年附近British West India Islands行不能并入。进口来源地区不是单港，不推定船只、泊位、生产林地、净利润或1872—1885的连续运输。桃花心木未达到跨年证据要求，搁置。

原契约仅有贸易出口与到港记录，拟在后续独立审核时新增严格的 `trade_imports` 枚举，不冒标出口。隔离验收临时工作树才加载本候选及契约扩展；正式树未修改，fixture `map_eligible:false`、`publication_review:not_submitted`。两端均区域参照，GSHHS intermediate和仓库Natural Earth 110m初检15段无穿陆；正式双岸脚本及浏览器实际运行另记录。正文草稿只追加T06-18两段，承接原T06-12/13/14/18所证土地、木材行业、玛雅租金要求；不声称特定染料木批次使用某营地或公司。劳动史料为University Press of Colorado专著第3章检索文字。

准入前必须重新目视核两页标题、原行及列，并确认四数；若不符按原图修订，复验。隔离预览通过也不是生产准入或部署许可。
