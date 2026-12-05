# 专题地理导读短篇样板

适用于爱英TV 1497—1999年的专题阅读器，沿用 `atlas-major-story-v1`，不另建导航或地图图层。

## 写作顺序
1. 导语：约100—170字；先交代相对位置和历史范围，再写统治者的制度、具体后果与当地回应。年代范围与后续制度延续分开。
2. 地理导读：约60—180字；交代区域与邻近海洋、城市或交通关系，点出历史行政与现今地名的区别。不把现代边界当作历史控制范围。
3. 地点：3—6个，每条名称≤40字、说明≤60字；按空间或叙事顺序排列，使用既有年表ID，不能据顺序暗示实际路线。
4. 证据：导读和每条地点列出article.sources中的source_keys。没有可靠边界时不造面，不自行补经纬度；经核实的不确定界线用虚线。
5. 交互：复用现有data-story-index-event机制；缺失事件或坐标时仅显示文字，不生成无效按钮。没有此字段的文章不变。

## 数据示例（实际T10母篇摘录）
```json
{
  "schema": "atlas-story-geography-guide-v1",
  "summary": "爱尔兰海把爱尔兰与大不列颠隔开；都柏林是当时岛内行政中心，伦敦掌握联合王国立法。由西南科克向北，可沿克莱尔、戈尔韦、梅奥至多尼戈尔阅读各地救济、逐佃和失居案例。以下为已核实地点，依地理顺序排列，不是迁徙路线或灾区边界。",
  "source_keys": [
    "19C-E79-IR-ATLAS",
    "19C-E79-IR-SPATIAL",
    "19C35-IR-UNION-ACT"
  ],
  "places": [
    {
      "event_id": "E19-IR-1846-SKIBBEREEN-WAGE-MARCH",
      "label": "西南 · 斯基伯林（科克郡）",
      "note": "1846年工赈欠薪抗议与地方施粥",
      "source_keys": [
        "19C35-IR-CAHERAGH-MARCH",
        "19C35-IR-SKIB-STUDY"
      ]
    },
    {
      "event_id": "E19-IR-1849-KILRUSH-JANUARY-RETURN",
      "label": "西岸 · 基尔拉什（克莱尔郡）",
      "note": "1849年逐佃与救济报表",
      "source_keys": [
        "19C35-IR-KILRUSH-JAN",
        "19C35-IR-KILRUSH-RETURNS"
      ]
    }
  ]
}
```

完整实例：data/stories/serial/e19-t10-irish-famine-evictions-estates-1842-1861.json。

审核时确认每个ID属于该专题、存在于相应年表、坐标有既有史料支撑；所有来源键可解析，按键盘可定位且正文锚点数量不变。新专题继续走既有候审及出版机制。短导读不代替完整史料正文，也不替代历史GIS审核。
