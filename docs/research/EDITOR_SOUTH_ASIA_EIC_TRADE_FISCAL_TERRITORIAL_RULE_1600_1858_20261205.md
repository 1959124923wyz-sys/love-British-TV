# 南亚东印度公司：贸易、财政与领土统治（1600—1858）编辑审计
日期：2026-12-05；基线：e96e99a33d08c4d23cf41921db3e6f30f2e1d0e9；独立草稿 PR #763。

## 编辑范围
本批仅扩展既有文章及地图事件文字，保留既有政治分类、地图几何、坐标、年份、事件标识、原有来源和出版状态。按15组叙事问题整理：
1. 苏拉特、莫卧儿贸易许可及印度商人网络（17世纪）。
2. 马德拉斯沿海据点、孟买转让及不同地方权力来源。
3. 1698年加尔各答三村扎明达尔权利及其有限地理范围。
4. 1726年港口法院与1813、1833年特许变化，区分商权和统治权。
5. 1765年孟加拉、比哈尔、奥里萨迪瓦尼及1772年税收管理；奥里萨沿海实际征服延至1803年，不将授权范围直接等同占领范围。
6. 1793年永久地税：政府固定地税额与农民实际租金的区别。
7. 1792、1799年迈索尔分割和残余王国，区分盟友获地与公司直辖。
8. 1798年海得拉巴附属同盟和帕莱亚卡拉尔地方反抗。
9. 马拉塔1775、1782年条约与1802年后战争、1818年政治转折。
10. 奥里萨1803年接管、1804年抗争与1817年派卡反抗。
11. 1855年桑塔尔起义的达明伊科与博格纳迪地理背景。
12. 库格1834年吞并及1837年反抗。
13. 1839年巴特那、贝拿勒斯生产管制与加尔各答拍卖的财政链。
14. 信德、旁遮普、阿瓦德不同的征服和吞并路径及地方应对。
15. 1857年起义与1858年公司统治向王室统治转移。

## 新登记来源（10个独立标识）
- SA26-SURAT-MERCHANTS https://doi.org/10.1515/9789048533381-008 ：学术研究，印度商人参与。
- SA26-SURAT-2024 https://doi.org/10.1080/03086534.2024.2370638 ：学术论文，苏拉特贸易社会。
- SA26-DIWANI-GEOGRAPHY https://www.cambridge.org/core/books/abs/bengal-the-british-bridgehead/new-regime/173941B1C52703F84536A4942E5BF68F ：P. J. Marshall 章节摘要，1765年授权与1803年征服的区别。
- SA26-PERMANENT https://en.banglapedia.org/index.php?title=Permanent_Settlement,_The ：孟加拉国百科全书，永久地税制度。
- SA26-MYSORE-ALLOC https://searcharchives.bl.uk/?q=041-000736515&sort=hierarchy ：英国图书馆目录，迈索尔割地分配安排；目录中的拟议分配不作实际交割证明。
- SA26-BASSEIN https://searcharchives.bl.uk/catalog/040-000004712 ：英国图书馆条约目录，1802年巴塞因条约。
- SA26-CUTTACK https://cuttack.odisha.gov.in/en/about-district/history ：地方政府历史概述。
- SA26-PURI https://puri.odisha.gov.in/en/about-district/history-0 ：地方政府历史概述。
- SA26-SANTAL https://sahibganj.nic.in/history/ ：地方政府历史概述，桑塔尔起义。
- SA26-CHARTER https://www.parliament.uk/about/living-heritage/evolutionofparliament/legislativescrutiny/parliament-and-empire/parliament-and-the-american-colonies-before-1765/east-india-company-and-raj-1785-1858/ ：英国议会历史概述，特许法与王室接管。

另复用既有来源。部分学术资料仅核及摘要或馆藏目录，未声称已通读原始卷宗；来源登记不等于逐地块边界证据。

## 结构差异核验
以GitHub基线与分支逐文件读取JSON、比较数据：
- 12篇专题、197节、254处正文地图标记完整保留；29处既有段落扩写，原文与原来源顺序不变；新增11条文章来源登记（其中1个ID跨文复用）。
- 14个地图/年表文件、1741条既有事件完整保留；26条事件仅扩展 description / short_description 及来源引用；新增8条年表来源登记。
- 所有修改后的段落及事件来源键可在各自文件解析；无重复来源ID；未改文章和事件原有其他字段。
- 6份既有专项测试只调整与新增来源数相关的固定计数断言，不降低地图、历史状态等断言。完整CI和实际桌面浏览器尚未验收，不宣称通过。
- 不新增未经史料坐标或历史GIS证实的地图几何；1802、1803、1818等承接节点本批只写入相关既有叙述，并非新建独立事件。相关独立事件及历史空间范围可另批研究。
- 17—19世纪正文及地图既有研究/出版状态保持原样，未合并、未部署。与其他草稿可能存在文件交集，应按事件ID、段落ID和来源ID合并。
