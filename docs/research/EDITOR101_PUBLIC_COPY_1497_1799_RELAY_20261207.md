# 主编101｜1497–1799接力候选（未验收发布）

正式基线 9459586dab8b274e7c15155bc329fb4346f6a4ec；继承 #846 d8eaba7c39fe7b295c044aff847c004125f109dd。两支自 b6d5e6ba943da7a963a674f4e082ff204c8e5eb2 分叉，正式主线与原候选96个变更路径无交集。逐行核对原94 JSON文件的965对字符串替换、字段及内联事件ID，未发现行级非文字变更；完整嵌套和浏览器尚须执行独立脚本，不将行检查当史料终审。

## 本轮新增实质核对
- 阿尔斯特 U02 Heffernan, Irish Historical Studies 48(174), pp.226–249, DOI 10.1017/ihs.2024.42；在线摘要确认五郡、申请及选拔、奇切斯特担忧；未读付费全文。
- 魁北克 QC4 加拿大公园局 Saint-Louis Forts and Châteaux 年表；QC5 Olivier Le Jeune 官方人物资料：50 écus、1632年7月交还、1633年5月14日受洗及身份忧虑；保留出生地异文与全部事件锚点。
- NAV01 英国议会航海法规史：1651条例与复辟后1660/1662/1663制度延续。
- Garrystown：Dictionary of Irish Biography Gilbert 传确认芒斯特事件，恢复都柏林郡同名地点的区别，古址仍null，近代Connello仍保留。
- Suriname：原全部来源对象保持一致，章标题改为河岸庄园与原住民社会。荷兰国家档案馆及 Cambridge Left Behind 脚注支持1667–1668易手区分；原审批索引不改。
- Acadia：加拿大公园局 Charles Fort 史迹，保留皇家港两处旧址以及牙买加同名港的区别。

直接读取并检查的字符计数/字段：
```json
{
  "data/stories/serial/e6-t01-ulster-plantation-1603-1641.json": {
    "before": 2983,
    "after": 3057,
    "lead": 139
  },
  "data/stories/serial/e6-t10-quebec-kirke-1629-1632.json": {
    "before": 2837,
    "after": 3025,
    "lead": 172
  },
  "data/stories/serial/e6-t14-navigation-acts-anglo-dutch-wars.json": {
    "before": 4799,
    "after": 4799,
    "lead": 169
  },
  "data/stories/serial/e6-t16-suriname-1650-1667.json": {
    "before": 3286,
    "after": 3286,
    "lead": 205
  },
  "data/stories/serial/e6-t10-acadia-migmaqi-port-royal.json": {
    "before": 6216,
    "after": 6218,
    "lead": 154
  },
  "data/atlas-1560-1569.json": {
    "id": "MUN1569-GARRYSTOWN-MASSACRE",
    "fields": [
      "description",
      "short_description"
    ]
  }
}
```

## 验收
运行 `node scripts/test_serial_story_contract.js`、`node scripts/test_munster_gilbert_1569.js` 和 `python scripts/test_editor101_public_copy_1497_1799.py`；本地服务后 `python scripts/test_editor101_public_copy_1497_1799.py --browser`。旧Suriname workflow inline Python冻结整篇原始文章，旧航线批次亦冻结整个serial目录；本批不修改公共工作流或共享航线检查，需要总控按精确已核字段作集成兼容，而非放松来源、审批或其他字段。现存宽扫残项尚未穷尽，不能认定公开文字清零。本环境无法本地Git checkout，独立脚本尚未实际运行；待GitHub既有QA反馈。禁止合并、部署。
## Second pass: nested structural audit and Tudor short articles
- Reconstructed all 94 changed JSON files from the pinned base using exact diff context; recursive leaf checks found no out-of-scope paths or event-anchor changes in the first candidate. This is a structural audit, not a browser test or semantic clearance of every sentence.
- Bristol Charles: 2822 → 3228 JS narrative characters. Kaufmann, *Africans in Britain, 1500–1640*, pp. 152–153 (n.125), 277–278, Oxford repository text: https://ora.ox.ac.uk/objects/uuid%3A29fdb865-e323-4bbf-ba53-08078348919d/files/dd217qp49v . Distinguish Hopkins 30/100 from Thorne 32/135, separate 1592 case, clarify expenses. PDF screenshot endpoint failed; searchable text was available. Existing source objects and event anchors unchanged.
- Tudor Egyptians: 2945 → 3130 JS characters. Existing Taylor source https://www.ourmigrationstory.org.uk/oms/romani-gypsies-in-16th-century-britain and Morgan https://research-information.bris.ac.uk/en/publications/counterfeit-egyptians-the-construction-and-implementation-of-a-cr/ . Statutory restrictions, early arrival and discretionary enforcement; avoid exact deadline because transcription/translation diverge.
- Suriname: independent exact 12-leaf before/after allowlist against 9459586dab8b274e7c15155bc329fb4346f6a4ec; all other fields including approval and source objects exact, negative controls for source, approval, and unreviewed lead. No shared workflow changed; the old full-file snapshot is still a separate integration blocker.

## Third pass: original bespoke thresholds and historical geography
- First candidate CI actual failures: 47780380293/test_major_story_pilot.js:28 (Egyptians short, second pass repaired); 47780381195 (Navigation >5000); 47780382482, 47780382792, 47780382797, 47780380933 (New York >=4500); 47780383037, 47780380249 (Bank chapter >250); 47780380252/test_chapter11_published.js:42 (modern reference wording); 47780381252/test_drake_chile_1578.js:19 (old disclaimer phrase assertion, retain fact rather than restore phrase); 47780381224 (whole article freeze); 47780383335 and 47780382487 (old PR-specific path lists). These are first-candidate logs, not final head results.
- Third pass lengths: [{"id":"E6-T14-NAV","before":4799,"after":5127,"short":[]},{"id":"E6-T09-NY","before":4414,"after":4550,"short":[]},{"id":"E6-T15","before":4218,"after":4423,"short":[]}]. Navy history: existing Parliament, Royal Museums Greenwich (Solebay collection 1115587) and New York Courts history sources; New York legal detail: existing Hempstead Convention source. Bank: National Archives charter dated 27 September 1672, https://www.nationalarchives.gov.uk/explore-the-collection/explore-by-time-period/georgians/transatlantic-slave-trade/ ; existing BOE AC27/382 catalogue https://www.bankofengland.co.uk/calmview/Record.aspx?id=AC27%2F382&src=CalmView.Catalog (indexed excerpt). Supplementary verification URLs recorded here; source objects unmodified.
- Restore 16 actual named modern geographic references in chapter11 detail notes, based on existing map event labels, not new coordinates. All edits are exact strings, unchanged anchors and existing source objects. Old shared tests/workflows untouched. More broad reader-copy residuals remain and browser must run on final head before release.

## Fourth pass: Armada bespoke floor and Drake factual phrasing
- Actual first head job 47780382832 fails test_spanish_armada_1588_major_story.js:9, 3700 floor. Armada 3614→3782 chars; updated only two existing paragraphs using the Navy Records Society published synopsis, https://www.navyrecords.org.uk/the-expedition-of-sir-john-norris-and-sir-francis-drake-to-spain-and-portugal-1589/ (not full edited volume). Retain all section and source IDs, date and anchor IDs; no route edits.
- Drake Valparaiso and Mocha: natural historical statement of the archival scope and local society; exact descriptions checked independently; all geometry, route, sovereignty and harm-accounting fields remain unchanged. The old test_drake_chile_1578.js:19 and adjacent Mocha literal defensive wording expectations need exact integration compatibility; not edited in this isolated candidate. No claim of completed browser or release gate.
