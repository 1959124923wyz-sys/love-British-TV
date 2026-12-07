# 主编96｜1497–1799公开文案独立验收（候选）

基线 b6d5e6ba943da7a963a674f4e082ff204c8e5eb2；正文固定SHA 10cead66a5f962b9d7e71413bf8e7c8004780215；本报告另提交。仅草稿，不合并、不部署。

## 实际覆盖与差异
按 AGENTS.md 与 READER_PUBLIC_COPY_POLICY，使用既有宽扫描规则及补充关键词，再按实际阅读器加载路径核对，逐段改写。以下清单为实际扫描覆盖，并非每条命中均已判定无残留。共 138 个路径，94 个JSON有改动，965 对替换行；另有独立验收脚本。所有完整差异的行级字段名及内联事件ID配对检查：异常 0；未登记修改路径 0。最终字段统计：{"date_label":18,"description":270,"short_description":233,"title":1,"name":2,"geography":67,"impact":9,"accounting":5,"context":11,"array-string":305,"lead":15,"heading":3,"label":20,"subtitle":2,"summary":1,"note":3}。不改共享索引、app.js、公共过滤器、图例、航线、坐标、研究审核字段与1800年后记录。部分JSON结构回读检查14文件250字段通过（较早候选0e021976），最终94文件完整嵌套验证尚未执行。段落/来源等完整结构复核留给独立脚本，不把行差异核查冒称完整结构验证。

## 残项及边界
- 正常历史异文、法令与执行差异、账目口径、史料自身术语应保留，例如测量报告的历史行政审核、战时据点与领土控制的区别。
- 尚未完成最终逐条宽扫描复核。此前读回发现 Fort Anne 1643年现代遗址范围的技术措辞、宾夕法尼亚图件馆藏元数据表述等仍须继续判断并清理。粗筛不能证明零残项。
- 18世纪仅经显式研究预览入口注册的55篇专题不属于普通公开正文，原研究未改；其中两篇普通入口直接开放的锡兰与开普已纳入。
- 本环境无法连接 GitHub checkout（DNS失败，公开归档下载403）；独立脚本 scripts/test_editor96_public_copy_1497_1799.py 已提交，未实际运行。它输出逐文件前后命中及残项，核验完整JSON、公开字段、源链接和事件锚点；--browser 使用桌面Chromium读取全部普通专题及展开来源，并调用既有逐年与交互测试。没有声称实际浏览通过。正文SHA的公开文案QA run 47756256717、Suriname desktop 47756257093、major pilot 47756254497、17c desktop 47756254566 查询均queued。数据-only PR的公共文案workflow可能跳过其桌面job，须在真实checkout执行独立脚本。无截图、不具备发布条件。

## 实际覆盖清单

### 旧专题（39）

| 路径 | 候选差异 |
|---|---|
| `data/stories/cabot-bristol-atlantic-voyages-1496-1498.json` | 未修改 |
| `data/stories/calais-guines-english-pale-1497-1558.json` | 未修改 |
| `data/stories/kildare-gaelic-lordship-wars-1503-1519.json` | 未修改 |
| `data/stories/henry-viii-france-tournai-1513-1519.json` | +1/−1 |
| `data/stories/surrey-irish-expedition-1520-1522.json` | 未修改 |
| `data/stories/anglo-scottish-war-border-raids-1522-1523.json` | +1/−1 |
| `data/stories/john-rut-north-atlantic-voyage-1527.json` | +3/−3 |
| `data/stories/silken-thomas-kildare-rebellion-1534-1537.json` | +1/−1 |
| `data/stories/tudor-wales-ireland-legal-restructuring-1536-1542.json` | 未修改 |
| `data/stories/henry-viii-device-forts-coastal-defence-1539-1547.json` | +1/−1 |
| `data/stories/rough-wooing-anglo-scottish-war-1543-1550.json` | +16/−16 |
| `data/stories/boulogne-tudor-conquest-colonisation-withdrawal-1544-1550.json` | 未修改 |
| `data/stories/kett-rebellion-norfolk-enclosures-royal-repression-1549.json` | 未修改 |
| `data/stories/western-prayer-book-rising-royal-suppression-1549.json` | 未修改 |
| `data/stories/english-guinea-trade-enslaved-africans-1553-1557.json` | 未修改 |
| `data/stories/munster-gilbert-first-desmond-rebellion-1569.json` | 未修改 |
| `data/stories/ards-clandeboye-essex-rathlin-colonisation-1571-1575.json` | 未修改 |
| `data/stories/drake-panama-mule-train-raid-1572-1573.json` | 未修改 |
| `data/stories/sidney-pale-cess-connacht-military-campaign-1575-1578.json` | +2/−2 |
| `data/stories/frobisher-arctic-inuit-captives-mining-1576-1578.json` | 未修改 |
| `data/stories/drake-circumnavigation-privateering-resistance-1577-1580.json` | +2/−2 |
| `data/stories/munster-desmond-1579-1586.json` | +13/−13 |
| `data/stories/munster-plantation-land-grants-and-aftermath-1584-1589.json` | +2/−2 |
| `data/stories/roanoke-colony-native-conflict-disappearance-1585-1590.json` | +1/−1 |
| `data/stories/drake-great-west-indian-raid-1585-1586.json` | +3/−3 |
| `data/stories/bingham-connacht-military-exactions-1586-1591.json` | +3/−3 |
| `data/stories/brazil-coast-raids-trade-conflict-1591-1595.json` | +8/−8 |
| `data/stories/hawkins-drake-final-pacific-caribbean-1594-1596.json` | +10/−10 |
| `data/stories/laois-offaly-crown-plantation-martial-law-1547-1566.json` | +9/−9 |
| `data/stories/marian-heresy-trials-burnings-1554-1558.json` | +4/−4 |
| `data/stories/henry-viii-monasteries-dissolution-estates-repression-1535-1540.json` | +4/−4 |
| `data/stories/northern-earls-rebellion-martial-law-forfeitures-1569-1571.json` | +5/−5 |
| `data/stories/tudor-vagrancy-poor-law-racial-exclusion-1547-1598.json` | +7/−7 |
| `data/stories/spanish-armada-invasion-channel-battles-and-war-1585-1599.json` | +6/−6 |
| `data/stories/tudor-egyptians-discriminatory-laws-mobility-1531-1598.json` | +8/−8 |
| `data/stories/elizabethan-witchcraft-act-chelmsford-trials-1563-1566.json` | +9/−9 |
| `data/stories/hawkins-lovell-atlantic-enslavement-1562-1569.json` | +9/−9 |
| `data/stories/elizabethan-recusancy-fines-priests-confinement-1581-1594.json` | +7/−7 |
| `data/stories/bristol-charles-african-captives-prize-1590.json` | +15/−15 |

### 连续专题（30）

| 路径 | 候选差异 |
|---|---|
| `data/stories/serial/e6-t01-ulster-plantation-1603-1641.json` | +4/−4 |
| `data/stories/serial/e6-t02-ireland-conquest-land-finance.json` | +1/−1 |
| `data/stories/serial/e6-t03-ireland-land-1642-1698.json` | 未修改 |
| `data/stories/serial/e6-t03-williamite-ireland-war-1689-1691.json` | +5/−5 |
| `data/stories/serial/e6-t04-scotland-conquest-prisoners-1650-1652.json` | 未修改 |
| `data/stories/serial/e6-t04-glencoe.json` | 未修改 |
| `data/stories/serial/e6-t04-darien-guna-scotland.json` | +3/−3 |
| `data/stories/serial/e6-t05-virginia-powhatan-slavery.json` | +6/−6 |
| `data/stories/serial/e6-t06-new-england-indigenous-wars.json` | +4/−4 |
| `data/stories/serial/e6-t07-barbados.json` | +1/−1 |
| `data/stories/serial/e6-t07-leeward-kalinago-colonial-wars.json` | +2/−2 |
| `data/stories/serial/e6-t08-jamaica-conquest-maroons.json` | +5/−5 |
| `data/stories/serial/e6-t09-new-england-dominion-1686-1692.json` | +3/−3 |
| `data/stories/serial/e6-t09-pennsylvania-lenape-land-1681-1696.json` | +6/−6 |
| `data/stories/serial/e6-t09-carolina-land-enslavement.json` | +8/−8 |
| `data/stories/serial/e6-t09-new-netherland-new-york.json` | +8/−8 |
| `data/stories/serial/e6-t10-quebec-kirke-1629-1632.json` | +5/−5 |
| `data/stories/serial/e6-t10-acadia-migmaqi-port-royal.json` | +9/−9 |
| `data/stories/serial/e6-t10-hudson-bay-fur-trade.json` | +11/−11 |
| `data/stories/serial/e6-t10-newfoundland-beothuk-fisheries.json` | +2/−2 |
| `data/stories/serial/e6-t11-atlantic-slave-voyages-quant-resistance.json` | +5/−5 |
| `data/stories/serial/e6-t12-east-india-company.json` | +7/−7 |
| `data/stories/serial/e6-t13-royal-african-company.json` | 未修改 |
| `data/stories/serial/e6-t14-navigation-acts-anglo-dutch-wars.json` | +9/−9 |
| `data/stories/serial/e6-t15-bank-war-colonial-capital.json` | +7/−7 |
| `data/stories/serial/e6-t16-suriname-1650-1667.json` | +11/−11 |
| `data/stories/serial/e6-t16-providence-island-1630-1641.json` | +4/−4 |
| `data/stories/serial/e6-t16-bermuda-bahamas-1609-1695.json` | +8/−8 |
| `data/stories/serial/e6-t17-cape-coast-tangier-1653-1684.json` | +1/−1 |
| `data/stories/serial/e18-t05-garifuna-forced-exile-1763-1797.json` | 未修改 |

### 默认开放的18世纪专题（2）

| 路径 | 候选差异 |
|---|---|
| `data/stories/serial/e18-t25-cape-invasion-khoekhoe-xhosa-1795-1799.json` | +21/−21 |
| `data/stories/serial/e18-t24-ceylon-british-invasion-tax-rebellion-1791-1797.json` | +26/−26 |

### 年度事件（20）

| 路径 | 候选差异 |
|---|---|
| `data/atlas-1497-1509.json` | 未修改 |
| `data/atlas-1510-1519.json` | 未修改 |
| `data/atlas-1520-1529.json` | +1/−1 |
| `data/atlas-1530-1539.json` | +3/−3 |
| `data/atlas-1540-1549.json` | +60/−60 |
| `data/atlas-1550-1559.json` | +5/−5 |
| `data/atlas-1560-1569.json` | +21/−21 |
| `data/atlas-1570-1579.json` | +17/−17 |
| `data/atlas-1580-1589.json` | +18/−18 |
| `data/atlas-1590-1599.json` | +18/−18 |
| `data/atlas-1600-1609.json` | +12/−12 |
| `data/atlas-1610-1619.json` | +21/−21 |
| `data/atlas-1620-1629.json` | +16/−16 |
| `data/atlas-1630-1639.json` | +12/−12 |
| `data/atlas-1640-1649.json` | +15/−15 |
| `data/atlas-1650-1659.json` | +31/−31 |
| `data/atlas-1660-1669.json` | +37/−37 |
| `data/atlas-1670-1679.json` | +37/−37 |
| `data/atlas-1680-1689.json` | +47/−47 |
| `data/atlas-1690-1699.json` | +54/−54 |

### 补充事件（43）

| 路径 | 候选差异 |
|---|---|
| `data/stories/serial/chronology-preview-1600-1699.json` | +1/−1 |
| `data/stories/serial/chronology-preview-1700-1769.json` | +18/−18 |
| `data/stories/serial/chronology-preview-bengal-1750-1779.json` | +8/−8 |
| `data/stories/serial/chronology-preview-jamaica-1700-1799.json` | 未修改 |
| `data/stories/serial/chronology-preview-atlantic-zong-1700-1799.json` | +2/−2 |
| `data/stories/serial/chronology-preview-ireland-1700-1799.json` | +12/−12 |
| `data/stories/serial/chronology-preview-australia-1700-1799.json` | +10/−10 |
| `data/stories/serial/chronology-preview-scotland-1700-1799.json` | +14/−14 |
| `data/stories/serial/chronology-preview-mysore-1700-1799.json` | 未修改 |
| `data/stories/serial/chronology-preview-maratha-rohilla-awadh-1700-1799.json` | +4/−4 |
| `data/stories/serial/chronology-preview-carnatic-hyderabad-1700-1799.json` | +9/−9 |
| `data/stories/serial/chronology-preview-manila-1700-1799.json` | +9/−9 |
| `data/stories/serial/chronology-preview-cape-1795-1799.json` | +4/−4 |
| `data/stories/serial/chronology-preview-west-africa-1727-1792.json` | +2/−2 |
| `data/stories/serial/chronology-preview-sierra-leone-1728-1799.json` | +2/−2 |
| `data/stories/serial/chronology-preview-india-opium-salt-1761-1799.json` | +2/−2 |
| `data/stories/serial/chronology-preview-ceylon-coastal-invasion-1791-1797.json` | 未修改 |
| `data/stories/serial/chronology-preview-australia-frontier-1788-1799.json` | 未修改 |
| `data/stories/serial/chronology-preview-garifuna-1763-1797.json` | 未修改 |
| `data/stories/serial/chronology-preview-fedon-grenada-haiti-1789-1798.json` | +2/−2 |
| `data/stories/serial/chronology-preview-t11-slavery-law-resistance-1702-1741.json` | +2/−2 |
| `data/stories/serial/chronology-preview-t09-tuscarora-yamasee-1702-1732.json` | 未修改 |
| `data/stories/serial/chronology-preview-t08-seven-years-1740-1775.json` | +10/−10 |
| `data/stories/serial/chronology-preview-t10-walking-purchase-1734-1762.json` | 未修改 |
| `data/stories/serial/chronology-preview-t12-revolution-black-freedom-1764-1796.json` | 未修改 |
| `data/stories/serial/chronology-preview-t13-hbc-beothuk-dene-1700-1792.json` | +1/−1 |
| `data/stories/serial/chronology-preview-t15-bengal-famine-tax-1770-1772.json` | 未修改 |
| `data/stories/serial/chronology-preview-t16-permanent-settlement-1760-1799.json` | 未修改 |
| `data/stories/serial/chronology-preview-t20-eic-parliament-loan-monopoly-1702-1793.json` | 未修改 |
| `data/stories/serial/chronology-preview-t23-penang-kedah-moluccas-1768-1796.json` | +4/−4 |
| `data/stories/serial/chronology-preview-t28-havana-egmont-malta-1762-1799.json` | 未修改 |
| `data/stories/serial/chronology-preview-t33-scotland-slavery-courts-1707-1792.json` | 未修改 |
| `data/stories/serial/chronology-preview-r33-three-archival-gaps-1761-1790.json` | 未修改 |
| `data/stories/serial/chronology-preview-acadia-jamaica-1704-1774.json` | 未修改 |
| `data/stories/serial/chronology-preview-archive-gaps-1719-1798.json` | 未修改 |
| `data/stories/serial/chronology-preview-deportation-and-slave-laws-1755-1788.json` | 未修改 |
| `data/stories/serial/chronology-preview-ship-resistance-and-company-treaties-1722-1765.json` | 未修改 |
| `data/stories/serial/chronology-preview-final-priority-records-1700-1798.json` | 未修改 |
| `data/stories/serial/chronology-preview-west-africa-archive-followup-1722-1779.json` | 未修改 |
| `data/stories/serial/chronology-preview-barbados-west-india-regiments-1701-1807.json` | 未修改 |
| `data/stories/serial/chronology-preview-privateering-malacca-1702-1825.json` | 未修改 |
| `data/stories/serial/chronology-preview-statia-bencoolen-1704-1786.json` | 未修改 |
| `data/stories/serial/chronology-preview-antigua-bermuda-bahamas-1701-1796.json` | 未修改 |

### 详情史料栏（4）

| 路径 | 候选差异 |
|---|---|
| `data/historical-detail-notes.json` | +43/−43 |
| `data/chapter9-detail-notes.json` | +2/−2 |
| `data/chapter10-detail-notes.json` | +24/−24 |
| `data/chapter11-detail-notes.json` | +23/−23 |
