# 加勒比种植园、人口贩运与居民反抗：2026-12-05 编辑交接

草稿 PR #762；基线 main e96e99a33d08c4d23cf41921db3e6f30f2e1d0e9。仅供独立审阅，不自动合并、不部署。

## 13组叙事优化

| 专题文件（data/stories/serial 下） | 段落 ID | 编辑重点与证据 |
|---|---|---|
| e6-t07-barbados.json | sugar-1640s | 甘蔗、磨坊、港口与出口的经济联系；[UNESCO 布里奇敦](https://whc.unesco.org/en/list/1376/) |
| e6-t07-leeward-kalinago-colonial-wars.json | plantation-economy | 安提瓜 Betty's Hope 庄园实物与考古，劳动力及当地生产关系；当地博物馆、Florida Press |
| e6-t11-atlantic-slave-voyages-quant-resistance.json | plantations; cohort-1680 | [SlaveVoyages](https://www.slavevoyages.org/) 航次、船旗、登船与抵达及个体记录的不同统计口径；不混加数据 |
| e18-t03-t04-jamaica-maroons-1718-1799.json | west-treaty | Accompong、Moore Town 的位置与不同自治社群；牙买加国家遗产信托 |
| 同上 | tacky-uprising | 1760 与 1765 两次反抗分别叙述；[IHR 档案目录](https://www.history.ac.uk/library/collections/colonial-history-collections)、[LoC 学术研究目录](https://www.loc.gov/item/hlas-bi2023000044/) |
| e18-t05-garifuna-forced-exile-1763-1797.json | gar-1797-trujillo-rebuild | 圣文森特、罗阿坦、特鲁希略的地理关系与流放后文化延续；UNESCO、[Yale HRAF](https://ehrafworldcultures.yale.edu/cultures/SA12/summary) |
| e19-bussa-barbados-rebellion-1816-1819.json | plans; transport | 组织者与庄园网络，布里奇敦和强制流放方向；英国国家档案馆及 UNESCO |
| e19-demerara-revolt-1823-1824.json | estates; uprising | Success、Le Resouvenir、东海岸及礼拜堂网络；学术论文和 ODNB |
| e19-jamaica-baptist-war-emancipation-1831-1838.json | strike; act | 塞缪尔·夏普、肯辛顿、浸礼会网络、废奴阶段；牙买加国家图书馆和英国议会 |
| e19-t01-abolition-compensation-apprenticeship-sugar-1801-1899.json | T01-4; T01-10 | 赔偿的受益者、安提瓜与牙买加不同的解放过程；UCL、英国议会及国家档案馆 |
| 同上 | T01-17 | 1839年维多利亚村共同购地、1845年村民文件的后世转述；[圭亚那议会](https://parliament.gov.gy/media-centre/speeches/national-day-of-villages1) |
| e19-t03-indian-indenture-plantation-labour-1834-1899.json | T03-6; T03-12 | 契约劳工抵达及登记、1872年德文郡堡抗争；[圭亚那国家信托](https://ntg.gov.gy/monument/indian-arrival-monument/) |
| e19-t05-morant-bay-martial-law-crown-colony-1865-1879.json | antecedents | Stony Gut、Morant Bay、西班牙镇的关系及居民请愿；牙买加国家遗产信托 |

每篇实际引用及证据范围均写入原有 sources/source_keys 字段。部分证据为馆藏介绍、研究摘要或后世回顾；没有将其写成已亲检原始档案。1845年文件仍须核对原件；不新增未经证实的死亡、运送人数、土地面积或利润数字。

## 事件与地图

12条既有事件仅补充描述、短描述和必要来源引用：
1640S-E006；E18C-JAM-1739-ACCOMPONG-COMMUNITY；E18C-JAM-1760-TAKY-REVOLT；E18C-GAR-1797-TRUJILLO-REBUILD；E19-BUS-RISE；E19-DEM-1823-UPRISING；E19-JAM-1831-KENSINGTON；E19-ABOL-1833-SLAVERY-ACT；E19-GUI-1838-INDENTURE-ARRIVAL；E19-T01-1839-VICTORIA；E19-T05-1865-OCT10-ARREST-ATTEMPT；E19-T03-1872-DEVONSHIRE-SHOOTING。
不新增地图几何、推定航线、领土填色或坐标；所有现有不确定边界规则及发表状态保留。18世纪预览专题和原处于审核状态的19世纪专题不借本次编辑提升状态。既有研究登记册保持原始核验快照。

## 核验与合并交接

连接器逐文件对比：11篇专题175个既有章节、223个原有正文事件链接顺序保持，新增19段；8份时间轴合计938个既有事件，仅上述12条补充文字/来源。原有来源保留，新增来源键在各自文件中可解析。Garifuna 正文与时间轴来源集合同步。四份现有专项回归脚本更新段落/来源数量合同；T01/T03核验登记册比较只对两条明确扩写的记录允许追加描述及来源，其他字段依然严格相等。
未完成完整 Node/GitHub Actions 及实际桌面浏览器验收，不标记通过。与其他尚未合并的草稿（尤其 #759 早期大西洋内容）若同文件有交集，后续须按段落 ID、事件 ID 与来源 ID 合并，不整文件覆盖。本轮不改变工作板的正式出版状态。
