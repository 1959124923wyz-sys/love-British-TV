/* Longitude-aware rendering for schematic early-modern maritime connections.
   Geographic position points remain named historical references. Interpolated
   SVG vertices are NOT dated ship observations or a navigational track.
   Source data: data/drake-circumnavigation-1577-1580.json.
*/
(function(root,factory){
  const api=factory();
  if(typeof module==='object'&&module.exports)module.exports=api;
  else root.AtlasVoyageGeometry=api;
})(typeof globalThis!=='undefined'?globalThis:this,function(){
  'use strict';
  const copiedWorldOffsets=Object.freeze([-360,0,360]);
  function unwrapCoordinates(coords){
    if(!Array.isArray(coords)||coords.length<2)throw new Error('At least two named maritime references are required');
    const result=[];
    for(const [i,p] of coords.entries()){
      if(!Array.isArray(p)||p.length!==2||!p.every(Number.isFinite)||Math.abs(p[0])>90||Math.abs(p[1])>180)
        throw new Error('Malformed [latitude,longitude] maritime reference at '+i);
      let longitude=p[1];
      if(result.length){
        const lastLongitude=result[result.length-1][1];
        while(longitude-lastLongitude>180)longitude-=360;
        while(longitude-lastLongitude< -180)longitude+=360;
      }
      result.push([p[0],longitude]);
    }
    return result;
  }
  function densifySchematicCoordinates(coords,maxStepDegrees=8){
    const line=unwrapCoordinates(coords),smooth=[line[0]];
    for(let i=1;i<line.length;i++){
      const from=line[i-1],to=line[i];
      const steps=Math.max(1,Math.ceil(Math.max(Math.abs(to[0]-from[0]),Math.abs(to[1]-from[1]))/maxStepDegrees));
      for(let j=1;j<=steps;j++){
        const part=j/steps;
        smooth.push([from[0]+(to[0]-from[0])*part,from[1]+(to[1]-from[1])*part]);
      }
    }
    return smooth;
  }
  function routeGeometryForWorldWrap(route){
    if(!route?.crosses_antimeridian)
      return route?.segments?.length?route.segments:route.coords;
    // One physical line in an unwrapped Pacific coordinate system, plus copies
    // at adjacent worlds. A world map has a seam; the same physical voyage can
    // reappear on both edges, but remains continuous if centered over Pacific.
    const line=densifySchematicCoordinates(route.coords);
    return copiedWorldOffsets.map(delta=>line.map(([lat,lon])=>[lat,lon+delta]));
  }
  // GeoJSON land rings use [longitude,latitude]. The original 110m TopoJSON
  // includes closed, non-polar rings crossing ±180 (notably Fiji and Eurasia).
  // Connecting their raw endpoints draws false land across entire oceans.
  // Unwrap only closed non-winding rings; keep the polar cap's existing closure.
  function landGeometryForWorldSeam(feature){
    if(feature?.geometry?.type!=='MultiPolygon')return feature;
    const polygons=[];
    const unwrap=ring=>{
      const out=[];
      for(const [x,y,...rest] of ring){
        let lon=x;
        if(out.length){while(lon-out.at(-1)[0]>180)lon-=360;while(lon-out.at(-1)[0]<-180)lon+=360;}
        out.push([lon,y,...rest]);
      }
      return out;
    };
    const center=ring=>(Math.min(...ring.map(p=>p[0]))+Math.max(...ring.map(p=>p[0])))/2;
    const shift=(ring,delta)=>ring.map(([x,y,...rest])=>[x+delta,y,...rest]);
    for(const polygon of feature.geometry.coordinates){
      const outer=polygon[0];
      if(!outer.some((p,i)=>i&&Math.abs(p[0]-outer[i-1][0])>180)){polygons.push(polygon);continue;}
      const unwrapped=unwrap(outer);
      if(Math.abs(unwrapped[0][0]-unwrapped.at(-1)[0])>1e-7){polygons.push(polygon);continue;}
      const middle=center(unwrapped);
      const rings=[unwrapped,...polygon.slice(1).map(h=>{const q=unwrap(h);return shift(q,360*Math.round((middle-center(q))/360));})];
      const lo=Math.min(...unwrapped.map(p=>p[0])),hi=Math.max(...unwrapped.map(p=>p[0]));
      for(let k=Math.ceil((-180-hi)/360);k<=Math.floor((180-lo)/360);k++)polygons.push(rings.map(h=>shift(h,k*360)));
    }
    return {...feature,geometry:{...feature.geometry,coordinates:polygons}};
  }
  // Evidence-reviewed display overlays. Original route dossiers and their source gates remain immutable.
  const continuity = {"B06-1603-LANCASTER-BANTAM-DOWNS":{"path":"data/historical-routes-batch06.json","before":[[[-8.8,103],[-13,97]],[[-34,48],[-34.5,40]],[[-36,19.5],[-36,17],[-34,13.5],[-29,8],[-24,-0.5],[-19,-4.7],[-17,-7.2]],[[-15.7,-7.1],[-11,-11.6],[-8.3,-13.5],[-4,-16.8],[0,-19.5],[9,-23],[13.8,-25.5],[15.5,-25.7],[17.5,-27.3],[23.44,-27],[32,-27]],[[37.6,-24.5],[42,-19],[47.8,-12]],[[49.8,-5.8],[49.85,-3.6],[50.05,-2],[50.35,-0.6],[50.65,0.65],[50.92,1.3]]],"after":[[[-8.8,103],[-13,97],[-23.44,75],[-30,58],[-34,48],[-34.5,40],[-36,30],[-36,23],[-36,19.5],[-36,17],[-34,13.5],[-29,8],[-24,-0.5],[-19,-4.7],[-17,-7.2],[-16.1,-6.15],[-15.75,-6.15],[-15.7,-7.1],[-11,-11.6],[-8.3,-13.5],[-4,-16.8],[0,-19.5],[9,-23],[13.8,-25.5],[15.5,-25.7],[17.5,-27.3],[23.44,-27],[32,-27],[37.6,-24.5],[42,-19],[47.8,-12],[49.8,-5.8],[49.85,-3.6],[50.05,-2],[50.35,-0.6],[50.65,0.65],[50.92,1.3]]],"source_ids":["B06-PURCHAS-FOSTER","B06-FOSTER-CATALOGUE","B06-GEO-BANTAM","B06-GEO-DOWNS","B06-GEO-GSHHG"],"summary":"同一航次；航向示意，逐日船位不详。巽他海峡内水道、风暴漂移、各岛近岸及Downs进锚地水道不详。","replace":["仅绘巽他海峡以外的西南方向、马达加斯加以南、好望角外海向圣赫勒拿、圣赫勒拿至北大西洋、亚速尔外海向英格兰外海及英吉利海峡的分段方向。","航海记载确认经巽他海峡以外、马达加斯加以南、好望角、圣赫勒拿、北大西洋和英吉利海峡返英。"],"evidence":"Purchas/Foster, The Homeward Voyage, pp.116–120"},"B04-1787-1788-FIRST-FLEET-PORTSMOUTH-BOTANY":{"path":"data/historical-routes-batch04.json","before":[[[50.6,-1.67],[50.3,-2.5],[49.9,-4.3],[47.833333,-12.233333],[42.4,-11.5],[32.316667,-16.35],[30.4,-15.5],[28.65,-15.95],[28.48,-16.13]],[[28.38,-16.12],[24,-19],[17,-22],[15,-23],[9.8,-23],[7.483333,-21.683333],[0,-26],[-15,-30]],[[-20,-34],[-23.6,-41.55],[-23.32,-42.45],[-23.12,-43.08]],[[-23.16,-43.08],[-26,-39],[-32,-25],[-34.666667,0],[-33.9,16.8],[-33.78,18]],[[-33.78,18],[-34.8,17.5],[-36,19],[-38.783333,22.6],[-40.35,53.116667],[-40.966667,70.2],[-41.133333,77.5],[-42,135.5],[-44.35,145.5],[-44,147.1],[-43.7,148.5],[-41.283333,150.716667],[-40,151.366667],[-38.166667,151.15],[-37.316667,151.75],[-35.8,151.6],[-34.1,151.55],[-34.04,151.3]]],"after":[[[50.6,-1.67],[50.3,-2.5],[49.9,-4.3],[47.833333,-12.233333],[42.4,-11.5],[32.316667,-16.35],[30.4,-15.5],[28.65,-15.95],[28.48,-16.13]],[[28.38,-16.12],[24,-19],[17,-22],[15,-23],[9.8,-23],[7.483333,-21.683333],[0,-26],[-15,-30],[-20,-34],[-23.6,-41.55],[-23.32,-42.45],[-23.12,-43.08]],[[-23.16,-43.08],[-26,-39],[-32,-25],[-34.666667,0],[-33.9,16.8],[-33.78,18],[-34.8,17.5],[-36,19],[-38.783333,22.6],[-40.35,53.116667],[-40.966667,70.2],[-41.133333,77.5],[-42,135.5],[-44.35,145.5],[-44,147.1],[-43.7,148.5],[-41.283333,150.716667],[-40,151.366667],[-38.166667,151.15],[-37.316667,151.75],[-35.8,151.6],[-34.1,151.55],[-34.04,151.3]]],"source_ids":["B04-BRADLEY","B04-BRADLEY-CATALOGUE","B04-FIRST-FLEET","B04-BOTANY-COUNTRY","B04-GEO-PORTSMOUTH","B04-GEO-BOTANY","B04-GEO-GSHHG"],"summary":"同一船队航次；航向示意。特内里费、里约热内卢港内水道及各船逐日位置不详。","replace":["只保留有据海上方向，未确定的港内水道及部分巴西外海段留空。","特内里费、里约热内卢的港内水道及各船具体航行位置留空。"],"evidence":"Bradley journal; First Fleet port sequence"},"B04-1845-FUTTLE-ROZACK-CALCUTTA-TRINIDAD":{"path":"data/historical-routes-batch04.json","before":[[[-35.5,19],[-34.8,15],[-27,-1],[-17,-7.2]],[[-15.7,-7.1],[-10,-20],[0,-36],[10,-52],[11.6,-60]]],"after":[[[-35.5,19],[-34.8,15],[-27,-1],[-17,-7.2],[-15.7,-7.1],[-10,-20],[0,-36],[10,-52],[11.6,-60]]],"source_ids":["B04-TT-REGISTER-A","B04-TT-ST-HELENA","B04-TT-ARRIVAL","B04-TT-PARLIAMENT","B04-GEO-GSHHG"],"summary":"同一航次；航向示意。印度洋中段及圣赫勒拿进出港水道不详。","replace":["只画南非外海至圣赫勒拿周边、圣赫勒拿周边至特立尼达外海的方向。","已知南非外海方向及圣赫勒拿补给后驶往特立尼达。"],"evidence":"Trinidad National Trust, St Helena stop"},"B07-1774-FOX-CAMEROONS-DOMINICA":{"path":"data/historical-routes-batch07.json","before":[[[1,5],[1,-9]],[[1,-15],[14.5,-58]]],"after":[[[1,5],[1,-9],[1,-15],[14.5,-58]]],"source_ids":["B07-FOX-2012.5.1","B07-FOX-TRANSCRIPTION","B07-FOX-P03","B07-GEO-GSHHG"],"summary":"同一航次；向西横渡大西洋，逐日船位不详。","replace":["只绘分离的外海方向示意。","按同一次大西洋横渡的方向示意。"],"evidence":"Smithsonian Fox wage book"},"B07-1764-BLACK-PRINCE-GOLD-COAST-ANTIGUA":{"path":"data/historical-routes-batch07.json","before":[[[3.3,-1.8],[2.9,-10]],[[3,-15],[16.5,-59]]],"after":[[[3.3,-1.8],[2.9,-10],[3,-15],[16.5,-59]]],"source_ids":["B07-BLACK-PRINCE-26","B07-BLACK-PRINCE-LIST","B07-GEO-GSHHG"],"summary":"同一航次；横渡大西洋，逐日船位不详。","replace":["只绘分离的外海方向示意。","按同一次大西洋横渡的方向示意。"],"evidence":"Bristol Black Prince muster roll"},"B13-1916-SUTLEJ-V-CALCUTTA-MADRAS-FIJI":{"path":"data/historical-routes-batch13.json","before":[[[20.5,88.3],[17.5,85.5]],[[13,81],[10.5,82]],[[-20,177.6],[-19.35,177.8]]],"after":[[[20.5,88.3],[17.5,85.5],[13,81],[10.5,82]],[[-20,177.6],[-19.35,177.8]]],"source_ids":["B13-NAF-NLA","B13-NLA-REEL","B13-LAL-2016","B13-PERSAUD","B13-LAL-ANU","B13-HANSARD-FIJI","B13-HANSARD-CROWN","B13-NATT-Q","B13-FIJI-TIMES-2016","B13-GEO-CALCUTTA","B13-GEO-SUVA","B13-GEO-GSHHG"],"summary":"同一航次；加尔各答至马德拉斯经孟加拉湾，驶向斐济的中段航经位置不详。","replace":["仅绘孟加拉湾离开加尔各答、马德拉斯外海离开印度、斐济南部开阔外海向苏瓦区域三段方向；","加尔各答至马德拉斯经孟加拉湾，斐济南部外海为驶向苏瓦区域的方向；"],"evidence":"Brij V. Lal, The Journey of Girmit"},"B14-1824-COLUMBUS-QUEBEC-LONDON":{"path":"data/historical-routes-batch14.json","before":[[[48.65,-68.9],[49,-67.8]],[[49.5,-6.8],[49.7,-5.4]],[[50.8,1.2],[51.05,1.55]]],"after":[[[48.65,-68.9],[49,-67.8]],[[49.5,-6.8],[49.7,-5.4],[49.85,-3.6],[50.05,-2],[50.35,-0.6],[50.65,0.65],[50.8,1.2],[51.05,1.55]]],"source_ids":["B14-RMG","B14-EXAMINER","B14-LLOYDS","B14-MECHANICS","B14-RIJK","B14-WILLIAMS","B14-FOREST","B14-TARIFF","B14-GEO-QUEBEC","B14-GEO-BLACKWALL","B14-GEO-GSHHG"],"summary":"同一航次；锡利群岛至Downs经英吉利海峡，大西洋中段和泰晤士河拖带水道不详。","replace":["仅绘Bersimis续航后圣劳伦斯河口、锡利群岛外海南侧向英吉利海峡及多佛海峡向Downs三段开阔水域方向。","Bersimis续航后进入圣劳伦斯河口，后经锡利群岛、英吉利海峡及多佛海峡至Downs。"],"evidence":"RMG PAF7709"}};
  const retainedGaps = {"B03-1668-NONSUCH-GRAVESEND-RUPERT":"同一航次；英格兰至哈德孙海峡、哈德孙湾岛间水道不详。","B03-1773-DARTMOUTH-LONDON-BOSTON":"同一航次；绕行英国的具体通道及进港水道不详。","B05-1926-STROMA-BANABA-AUCKLAND":"同一航次；太平洋群岛间航道及进出港水道不详。","B05-1926-STRATHLORNE-NAURU-PORT-CHALMERS":"同一航次；太平洋群岛间及奥克兰至利特尔顿的具体航道不详。","B08-1838-HESPERUS-CALCUTTA-DEMERARA":"同一航次；印度洋至大西洋的中段航经位置不详。","B09-1947-ORMONDE-TILBURY-FREMANTLE":"同一航次；远洋中段航经位置不详。","B10-1669-NONSUCH-RUPERT-LONDON":"同一航次；跨洋中段航经位置不详。","B10-1764-SALLY-ANGOLA-SOUTH-CAROLINA":"同一航次；跨洋中段航经位置不详。","B11-1866-TAEPING-FUZHOU-LONDON":"同一航次；远洋中段航经位置不详。","B12-1846-HINDOSTAN-CALCUTTA-SUEZ":"同一航次；加勒与亚丁间、曼德海峡及苏伊士湾具体航道不详。","B15-1613-CLOVE-BANTAM-BACAN-HIRADO":"同一航次；群岛间具体航道不详。","B16-1948-EMPIRE-WINDRUSH-TRINIDAD-TILBURY":"同一航次；坦皮科、哈瓦那间及跨洋中段具体航道不详。","B17-1793-HINDOSTAN-CHUSAN-TAKU":"同一航次；分航位置、庙岛间水道及避浅路线不详。","B18-1900-DWARKA-SIERRA-LEONE-MAHE":"同一航次；塞拉利昂至塞舌尔的中途航经位置不详。"};
  function approvedFor(route){
    const entry=continuity[route?.id];
    return entry&&JSON.stringify(route.segments)===JSON.stringify(entry.before)&&
      JSON.stringify(route.source_ids)===JSON.stringify(entry.source_ids)?entry:null;
  }
  // Reviewed open-water schematic segments. Port references and historic records stay unchanged.
  // A port approach omitted here is not evidence for an alternative docking place or stop.
  const geographicRepairs={
  "E6-R1602-LANCASTER-ACEH-BANTAM": {
    "path": "data/atlas-1600-1609.json",
    "before": [
      [
        [
          5.55,
          95.32
        ],
        [
          -6.03,
          106.16
        ]
      ],
      null,
      [
        "E6-R1-S01",
        "E6-R1-S02"
      ],
      1602,
      1602,
      1602
    ],
    "after": [
      [
        5.95,
        95
      ],
      [
        3.5,
        92.5
      ],
      [
        0,
        93.5
      ],
      [
        -4,
        97.8
      ],
      [
        -6.9,
        102
      ],
      [
        -6.65,
        104.45
      ],
      [
        -6.35,
        105
      ],
      [
        -6.12,
        105.25
      ],
      [
        -6.1,
        105.7
      ],
      [
        -5.95,
        105.82
      ],
      [
        -5.8,
        106
      ],
      [
        -5.8,
        106.2
      ]
    ],
    "mode": "sea"
  },
  "R15-1608-HECTOR-QALANSIYAH-SURAT": {
    "path": "data/atlas-1600-1609.json",
    "before": [
      [
        [
          12.68958,
          53.48709
        ],
        [
          21.19594,
          72.83023
        ]
      ],
      null,
      [
        "R15-BL-IOR-L-MAR-A-VIII",
        "R15-GEO-QALANSIYAH",
        "R15-GEO-SURAT",
        "1600S-S014"
      ],
      1608,
      1608,
      1608
    ],
    "after": [
      [
        12.9,
        53.25
      ],
      [
        15,
        58
      ],
      [
        18,
        65
      ],
      [
        19.8,
        70.5
      ],
      [
        20.65,
        71.8
      ]
    ]
  },
  "R18-BENCOOLEN-BATAVIA-1719": {
    "path": "data/stories/serial/chronology-preview-statia-bencoolen-1704-1786.json",
    "before": [
      [
        [
          -3.787206,
          102.251739
        ],
        [
          -6.1352053,
          106.8133
        ]
      ],
      null,
      [
        "29-LETTER",
        "29-MARLBOROUGH",
        "29-BATAVIA"
      ],
      1719,
      1719,
      1719
    ],
    "after": [
      [
        -4.1,
        101.8
      ],
      [
        -5.1,
        101.2
      ],
      [
        -7.15,
        102.4
      ],
      [
        -6.65,
        104.45
      ],
      [
        -6.35,
        105
      ],
      [
        -6.12,
        105.25
      ],
      [
        -6.1,
        105.7
      ],
      [
        -5.95,
        105.82
      ],
      [
        -5.8,
        106
      ],
      [
        -5.8,
        106.2
      ],
      [
        -5.8,
        106.8
      ]
    ],
    "mode": "sea"
  },
  "R24-1860-TRURO-MADRAS-DURBAN": {
    "path": "data/stories/serial/chronology-1860-1869.json",
    "before": [
      [
        [
          13.08784,
          80.27847
        ],
        [
          -29.8511,
          31.0255
        ]
      ],
      null,
      [
        "R24-GOVZA-TRURO",
        "R24-GEO-CHENNAI",
        "19C-T03-NAT",
        "19C-T03-NAT3",
        "19C-T03-GDU"
      ],
      1860,
      1860,
      1860
    ],
    "after": [
      [
        13,
        81
      ],
      [
        6,
        83
      ],
      [
        0,
        81
      ],
      [
        -15,
        65
      ],
      [
        -30,
        45
      ],
      [
        -30.2,
        32
      ]
    ]
  },
  "R01-1774-AFRICA-BRISTOL-NEW-CALABAR": {
    "path": "data/historical-routes-batch02.json",
    "before": [
      [
        [
          51.4545,
          -2.5879
        ],
        [
          4.57032,
          6.97427
        ]
      ],
      null,
      [
        "R02B-BRISTOL-247",
        "R02B-NEW-CALABAR-HISTORY",
        "R02B-GEO-ELEM",
        "R02B-GEO-BRISTOL"
      ],
      1774,
      1774,
      1774
    ],
    "after": [
      [
        51.4,
        -4.5
      ],
      [
        50.1,
        -6.6
      ],
      [
        47,
        -10
      ],
      [
        34,
        -15
      ],
      [
        19,
        -21
      ],
      [
        7,
        -18
      ],
      [
        2.8,
        -13
      ],
      [
        2.8,
        -6
      ],
      [
        3,
        4
      ],
      [
        3.6,
        6.7
      ]
    ]
  },
  "R02-1774-1775-AFRICA-NEW-CALABAR-ST-KITTS": {
    "path": "data/historical-routes-batch02.json",
    "before": [
      [
        [
          4.57032,
          6.97427
        ],
        [
          17.33653,
          -62.75769
        ]
      ],
      null,
      [
        "R02B-BRISTOL-247",
        "R02B-NEW-CALABAR-HISTORY",
        "R02B-GEO-ELEM",
        "R02B-GEO-KITTS"
      ],
      1774,
      1774,
      1775
    ],
    "after": [
      [
        3.6,
        6.7
      ],
      [
        2.5,
        1
      ],
      [
        1,
        -10
      ],
      [
        2,
        -19
      ],
      [
        10,
        -40
      ],
      [
        16.9,
        -61.9
      ]
    ]
  },
  "R03-1767-1768-ELEANOR-CARLISLE-BAY-BRISTOL": {
    "path": "data/historical-routes-batch02.json",
    "before": [
      [
        [
          13.08787,
          -59.61475
        ],
        [
          51.4545,
          -2.5879
        ]
      ],
      null,
      [
        "R02B-BRISTOL-AC-MU-2-12D",
        "R02B-GEO-CARLISLE",
        "R02B-GEO-BRISTOL"
      ],
      1767,
      1767,
      1768
    ],
    "after": [
      [
        13,
        -60.2
      ],
      [
        16,
        -60.2
      ],
      [
        23,
        -54
      ],
      [
        35,
        -42
      ],
      [
        42,
        -30
      ],
      [
        47,
        -18
      ],
      [
        49.8,
        -8
      ],
      [
        51.4,
        -4.5
      ]
    ]
  },
  "ch7-sea-1553-chancellor-white-sea": {
    "path": "data/atlas-1550-1559.json",
    "before": [
      [
        [
          51.5,
          -0.1
        ],
        [
          55,
          2
        ],
        [
          62,
          3
        ],
        [
          68.5,
          13
        ],
        [
          71,
          27
        ],
        [
          70,
          38
        ],
        [
          66,
          40.5
        ],
        [
          64.2,
          41.7
        ]
      ],
      null,
      [
        "RU-BRITISH-MUSEUM-MUSCOVY-CHARTER"
      ],
      1553,
      null,
      null
    ],
    "after": [
      [
        52,
        2
      ],
      [
        55,
        2
      ],
      [
        62,
        1
      ],
      [
        66,
        5
      ],
      [
        69,
        10
      ],
      [
        71.5,
        19
      ],
      [
        71.8,
        28
      ],
      [
        71.1,
        35
      ],
      [
        70.3,
        41
      ],
      [
        69.1,
        43
      ],
      [
        68.3,
        42.5
      ],
      [
        67.5,
        42.5
      ],
      [
        66.7,
        41.6
      ],
      [
        66.4,
        41
      ],
      [
        66.2,
        40.5
      ],
      [
        66,
        40
      ],
      [
        65.5,
        39.4
      ],
      [
        64.95,
        39.3
      ]
    ],
    "mode": "sea"
  },
  "ch7-sea-1553-wyndham-guinea-benin": {
    "path": "data/atlas-1550-1559.json",
    "before": [
      [
        [
          50.7,
          -2.2
        ],
        [
          42.5,
          -13
        ],
        [
          31,
          -19
        ],
        [
          19,
          -21
        ],
        [
          11,
          -18
        ],
        [
          5,
          -3
        ],
        [
          5.3,
          2.2
        ],
        [
          5.7,
          5.2
        ]
      ],
      null,
      [
        "AF-CAMBRIDGE-HAKLUYT-TOURSON"
      ],
      1553,
      null,
      null
    ],
    "after": [
      [
        49.9,
        -4.2
      ],
      [
        48,
        -8
      ],
      [
        42,
        -12
      ],
      [
        35,
        -17
      ],
      [
        24,
        -20
      ],
      [
        16,
        -21
      ],
      [
        7,
        -18
      ],
      [
        3.7,
        -14
      ],
      [
        3.5,
        -6
      ],
      [
        4,
        -1
      ],
      [
        4.4,
        5.2
      ]
    ],
    "mode": "sea"
  },
  "ch7-sea-1554-lok-guinea-sestos-elmina": {
    "path": "data/atlas-1550-1559.json",
    "before": [
      [
        [
          51.5,
          0.12
        ],
        [
          51.126,
          1.313
        ],
        [
          50.95,
          0.73
        ],
        [
          50.35,
          -3.57
        ],
        [
          33.1,
          -17.1
        ],
        [
          17,
          -18.8
        ],
        [
          8,
          -14
        ],
        [
          5.4533,
          -9.5744
        ],
        [
          4.72,
          -2.62
        ],
        [
          5.08266,
          -1.34813
        ]
      ],
      null,
      [
        "AF-HAKLUYT-JOHN-LOK-1554",
        "AF-PERSEUS-HAKLUYT-LOK-1554",
        "AF-GETTY-CESTOS-RIVER"
      ],
      1554,
      null,
      null
    ],
    "after": [
      [
        51.6,
        1.5
      ],
      [
        51.15,
        1.7
      ],
      [
        50.7,
        1
      ],
      [
        50.3,
        -1
      ],
      [
        50.05,
        -3.5
      ],
      [
        49.9,
        -4.2
      ],
      [
        48,
        -8
      ],
      [
        42,
        -12
      ],
      [
        35,
        -17
      ],
      [
        24,
        -20
      ],
      [
        16,
        -21
      ],
      [
        7,
        -18
      ],
      [
        3.7,
        -14
      ],
      [
        4.6,
        -10
      ],
      [
        3.8,
        -8.2
      ],
      [
        3.7,
        -5
      ],
      [
        4.3,
        -2.65
      ],
      [
        4.65,
        -1.5
      ]
    ],
    "mode": "sea"
  },
  "ch7-sea-1555-lok-enslaved-return": {
    "path": "data/atlas-1550-1559.json",
    "before": [
      [
        [
          4.72,
          -2.62
        ],
        [
          7,
          -12
        ],
        [
          17,
          -22
        ],
        [
          32,
          -22
        ],
        [
          43,
          -14
        ],
        [
          49.7,
          -5.2
        ]
      ],
      null,
      [
        "AF-HISTORIC-ENGLAND-JOHN-LOK",
        "AF-PERSEUS-HAKLUYT-LOK-1554"
      ],
      1555,
      null,
      null
    ],
    "after": [
      [
        4.3,
        -2.65
      ],
      [
        4,
        -10
      ],
      [
        3.7,
        -14
      ],
      [
        7,
        -18
      ],
      [
        17,
        -22
      ],
      [
        32,
        -22
      ],
      [
        43,
        -14
      ],
      [
        49.7,
        -5.2
      ]
    ],
    "mode": "sea"
  },
  "ch7-sea-1555-towerson-guinea": {
    "path": "data/atlas-1550-1559.json",
    "before": [
      [
        [
          50.701,
          -1.288
        ],
        [
          50.35,
          -3.57
        ],
        [
          33.1,
          -17.1
        ],
        [
          19,
          -21
        ],
        [
          11,
          -18
        ],
        [
          6.2,
          -9.6
        ],
        [
          4.72,
          -2.62
        ]
      ],
      null,
      [
        "AF-CAMBRIDGE-HAKLUYT-TOURSON",
        "AF-HISTORIC-ENGLAND-JOHN-LOK",
        "AF-CAM-HKL-TOWERSON-1555",
        "AF-KERR-TOWERSON-DETAILS"
      ],
      1555,
      null,
      null
    ],
    "after": [
      [
        50.3,
        -1.6
      ],
      [
        50,
        -3.5
      ],
      [
        49.9,
        -4.2
      ],
      [
        48,
        -8
      ],
      [
        42,
        -12
      ],
      [
        35,
        -17
      ],
      [
        24,
        -20
      ],
      [
        16,
        -21
      ],
      [
        7,
        -18
      ],
      [
        3.7,
        -14
      ],
      [
        4.6,
        -10
      ],
      [
        3.8,
        -8.2
      ],
      [
        3.7,
        -5
      ],
      [
        4.3,
        -2.65
      ]
    ],
    "mode": "sea"
  },
  "ch7-sea-1556-towerson-elmina": {
    "path": "data/atlas-1550-1559.json",
    "before": [
      [
        [
          51.94639,
          1.287337
        ],
        [
          49.9,
          -6.3
        ],
        [
          50.37,
          -4.14
        ],
        [
          42.5,
          -13
        ],
        [
          31,
          -19
        ],
        [
          19,
          -21
        ],
        [
          11,
          -18
        ],
        [
          6.2,
          -9.6
        ],
        [
          4.72,
          -2.62
        ],
        [
          5.08266,
          -1.34813
        ]
      ],
      null,
      [
        "AF-CAMBRIDGE-HAKLUYT-TOURSON",
        "AF-UNESCO-ELMINA-PORTUGUESE",
        "AF-CAM-HKL-TOWERSON-1556",
        "AF-KERR-TOWERSON-DETAILS",
        "UK-GAZETTEER-HARWICH-ESSEX"
      ],
      1556,
      null,
      null
    ],
    "after": [
      [
        51.8,
        1.8
      ],
      [
        51.15,
        1.7
      ],
      [
        50.7,
        1
      ],
      [
        50.3,
        -1
      ],
      [
        50,
        -3.5
      ],
      [
        49.8,
        -6.5
      ],
      [
        49.9,
        -4.2
      ],
      [
        48,
        -8
      ],
      [
        42,
        -12
      ],
      [
        35,
        -17
      ],
      [
        24,
        -20
      ],
      [
        16,
        -21
      ],
      [
        7,
        -18
      ],
      [
        3.7,
        -14
      ],
      [
        4.6,
        -10
      ],
      [
        3.8,
        -8.2
      ],
      [
        3.7,
        -5
      ],
      [
        4.3,
        -2.65
      ],
      [
        4.65,
        -1.5
      ]
    ],
    "mode": "sea"
  },
  "ch7-sea-1557-towerson-sestos": {
    "path": "data/atlas-1550-1559.json",
    "before": [
      [
        [
          50.4,
          -4.3
        ],
        [
          42.5,
          -13
        ],
        [
          31,
          -19
        ],
        [
          19,
          -21
        ],
        [
          11,
          -18
        ],
        [
          8,
          -14
        ],
        [
          5.4533,
          -9.5744
        ]
      ],
      null,
      [
        "AF-CAMBRIDGE-HAKLUYT-TOURSON",
        "AF-GETTY-CESTOS-RIVER"
      ],
      1557,
      null,
      null
    ],
    "after": [
      [
        49.9,
        -4.2
      ],
      [
        48,
        -8
      ],
      [
        42,
        -12
      ],
      [
        35,
        -17
      ],
      [
        24,
        -20
      ],
      [
        16,
        -21
      ],
      [
        7,
        -18
      ],
      [
        3.7,
        -14
      ],
      [
        4.6,
        -10
      ]
    ],
    "mode": "sea"
  },
  "ch7-coastal-guinea-benin-1553": {
    "path": "data/atlas-1550-1559.json",
    "before": [
      [
        [
          4.56,
          -2.65
        ],
        [
          4.88,
          -1.35
        ],
        [
          5.3,
          -0.15
        ],
        [
          5.84,
          1.17
        ],
        [
          5.43,
          3.1
        ],
        [
          5.47,
          5.15
        ]
      ],
      null,
      [
        "AF-CAMBRIDGE-HAKLUYT-TOURSON",
        "AF-UNESCO-ELMINA-PORTUGUESE"
      ],
      1553,
      null,
      null
    ],
    "after": [
      [
        4.3,
        -2.65
      ],
      [
        4.65,
        -1.5
      ],
      [
        4.7,
        -0.1
      ],
      [
        5.5,
        1.17
      ],
      [
        5.05,
        3.1
      ],
      [
        4.8,
        5.15
      ]
    ],
    "mode": "sea"
  },
  "ch7-coastal-sestos-gold-coast-1554": {
    "path": "data/atlas-1550-1559.json",
    "before": [
      [
        [
          5.36,
          -9.6
        ],
        [
          4.2,
          -7.73
        ],
        [
          4.55,
          -5
        ],
        [
          4.56,
          -2.65
        ],
        [
          4.88,
          -1.35
        ]
      ],
      null,
      [
        "AF-PERSEUS-HAKLUYT-LOK-1554",
        "AF-GETTY-CESTOS-RIVER"
      ],
      1554,
      null,
      null
    ],
    "after": [
      [
        5,
        -10
      ],
      [
        4.1,
        -7.73
      ],
      [
        4.1,
        -5
      ],
      [
        4.3,
        -2.65
      ],
      [
        4.65,
        -1.5
      ]
    ],
    "mode": "sea"
  },
  "ch8-1562-63-ENGLAND-SIERRALEONE": {
    "path": "data/atlas-1560-1569.json",
    "before": [
      [
        [
          50.3755,
          -4.1427
        ],
        [
          8.49,
          -13.23
        ]
      ],
      null,
      [
        "C8-S01",
        "C8-S06"
      ],
      1562,
      null,
      null
    ],
    "after": [
      [
        49.9,
        -4.2
      ],
      [
        48,
        -8
      ],
      [
        42,
        -12
      ],
      [
        35,
        -17
      ],
      [
        24,
        -20
      ],
      [
        16,
        -21
      ],
      [
        10,
        -19
      ],
      [
        8.2,
        -13.65
      ]
    ],
    "mode": "sea"
  },
  "ch8-1562-63-HISPANIOLA-ENGLAND": {
    "path": "data/atlas-1560-1569.json",
    "before": [
      [
        [
          19.1,
          -69.6
        ],
        [
          50.3755,
          -4.1427
        ]
      ],
      null,
      [
        "C8-S06",
        "C8-S03"
      ],
      1563,
      null,
      null
    ],
    "after": [
      [
        19.5,
        -69.8
      ],
      [
        23,
        -66
      ],
      [
        34,
        -45
      ],
      [
        43,
        -24
      ],
      [
        49,
        -9
      ],
      [
        49.9,
        -4.2
      ]
    ],
    "mode": "sea"
  },
  "ch8-1562-63-SIERRALEONE-HISPANIOLA": {
    "path": "data/atlas-1560-1569.json",
    "before": [
      [
        [
          8.49,
          -13.23
        ],
        [
          19.1,
          -69.6
        ]
      ],
      null,
      [
        "C8-S01",
        "C8-S03",
        "C8-S06"
      ],
      1563,
      null,
      null
    ],
    "after": [
      [
        8.2,
        -13.65
      ],
      [
        7,
        -18
      ],
      [
        11,
        -40
      ],
      [
        20,
        -62
      ],
      [
        19.5,
        -69.8
      ]
    ],
    "mode": "sea"
  },
  "ch8-1564-65-CAPVERT-SIERRALEONE": {
    "path": "data/atlas-1560-1569.json",
    "before": [
      [
        [
          14.724,
          -17.505
        ],
        [
          8.49,
          -13.23
        ]
      ],
      null,
      [
        "C8-S05",
        "C8-S01"
      ],
      1564,
      null,
      null
    ],
    "after": [
      [
        14.4,
        -18.1
      ],
      [
        13,
        -18
      ],
      [
        11,
        -17
      ],
      [
        8.2,
        -13.65
      ]
    ],
    "mode": "sea"
  },
  "ch8-1564-65-ENGLAND-CAPVERT": {
    "path": "data/atlas-1560-1569.json",
    "before": [
      [
        [
          50.3755,
          -4.1427
        ],
        [
          14.724,
          -17.505
        ]
      ],
      null,
      [
        "C8-S05"
      ],
      1564,
      null,
      null
    ],
    "after": [
      [
        49.9,
        -4.2
      ],
      [
        48,
        -8
      ],
      [
        42,
        -12
      ],
      [
        35,
        -17
      ],
      [
        24,
        -20
      ],
      [
        16,
        -21
      ],
      [
        14.4,
        -18.1
      ]
    ],
    "mode": "sea"
  },
  "ch8-1564-65-AFRICA-BORBURATA": {
    "path": "data/atlas-1560-1569.json",
    "before": [
      [
        [
          8.49,
          -13.23
        ],
        [
          10.477,
          -67.998
        ]
      ],
      null,
      [
        "C8-S05"
      ],
      1565,
      null,
      null
    ],
    "after": [
      [
        8.2,
        -13.65
      ],
      [
        7,
        -18
      ],
      [
        10,
        -40
      ],
      [
        12,
        -62
      ],
      [
        11.6,
        -66
      ],
      [
        10.65,
        -68
      ]
    ],
    "mode": "sea"
  },
  "ch8-1565-BORBURATA-CURACAO": {
    "path": "data/atlas-1560-1569.json",
    "before": [
      [
        [
          10.477,
          -67.998
        ],
        [
          12.17,
          -68.99
        ]
      ],
      null,
      [
        "C8-S05"
      ],
      1565,
      null,
      null
    ],
    "after": [
      [
        10.65,
        -68
      ],
      [
        11.4,
        -68.2
      ],
      [
        12,
        -69.1
      ]
    ],
    "mode": "sea"
  },
  "ch8-1565-CURACAO-RIOHACHA": {
    "path": "data/atlas-1560-1569.json",
    "before": [
      [
        [
          12.17,
          -68.99
        ],
        [
          11.55,
          -72.91
        ]
      ],
      null,
      [
        "C8-S05"
      ],
      1565,
      null,
      null
    ],
    "after": [
      [
        12,
        -69.1
      ],
      [
        12.6,
        -69.5
      ],
      [
        13,
        -70.7
      ],
      [
        13,
        -72.5
      ],
      [
        11.8,
        -73.1
      ]
    ],
    "mode": "sea"
  },
  "ch8-1567-68-CAPVERT-RIOGRANDE": {
    "path": "data/atlas-1560-1569.json",
    "before": [
      [
        [
          14.724,
          -17.505
        ],
        [
          11.54,
          -15.28
        ]
      ],
      null,
      [
        "C8-S04"
      ],
      1567,
      null,
      null
    ],
    "after": [
      [
        14.4,
        -18.1
      ],
      [
        13,
        -18
      ],
      [
        11.15,
        -16.4
      ]
    ],
    "mode": "sea"
  },
  "ch8-1567-68-ENGLAND-CAPVERT": {
    "path": "data/atlas-1560-1569.json",
    "before": [
      [
        [
          50.3755,
          -4.1427
        ],
        [
          14.724,
          -17.505
        ]
      ],
      null,
      [
        "C8-S03",
        "C8-S04"
      ],
      1567,
      null,
      null
    ],
    "after": [
      [
        49.9,
        -4.2
      ],
      [
        48,
        -8
      ],
      [
        42,
        -12
      ],
      [
        35,
        -17
      ],
      [
        24,
        -20
      ],
      [
        16,
        -21
      ],
      [
        14.4,
        -18.1
      ]
    ],
    "mode": "sea"
  },
  "ch8-1567-68-RIOGRANDE-SIERRALEONE": {
    "path": "data/atlas-1560-1569.json",
    "before": [
      [
        [
          11.54,
          -15.28
        ],
        [
          8.49,
          -13.23
        ]
      ],
      null,
      [
        "C8-S04"
      ],
      1567,
      null,
      null
    ],
    "after": [
      [
        11.15,
        -16.4
      ],
      [
        10,
        -15.5
      ],
      [
        8.2,
        -13.65
      ]
    ],
    "mode": "sea"
  },
  "ch8-1568-CARTAGENA-SANJUAN": {
    "path": "data/atlas-1560-1569.json",
    "before": [
      [
        [
          10.4,
          -75.5
        ],
        [
          19.21,
          -96.13
        ]
      ],
      null,
      [
        "C8-S04",
        "C8-S03"
      ],
      1568,
      null,
      null
    ],
    "after": [
      [
        10.7,
        -75.75
      ],
      [
        14,
        -79
      ],
      [
        19,
        -84
      ],
      [
        22.3,
        -86.4
      ],
      [
        21,
        -92
      ],
      [
        19.6,
        -95.7
      ]
    ],
    "mode": "sea"
  },
  "ch8-1568-DOMINICA-MARGARITA": {
    "path": "data/atlas-1560-1569.json",
    "before": [
      [
        [
          15.41,
          -61.38
        ],
        [
          11,
          -63.93
        ]
      ],
      null,
      [
        "C8-S04"
      ],
      1568,
      null,
      null
    ],
    "after": [
      [
        15.2,
        -61.7
      ],
      [
        13,
        -62.4
      ],
      [
        11.25,
        -64.1
      ]
    ],
    "mode": "sea"
  },
  "ch8-1568-MARGARITA-RIOHACHA": {
    "path": "data/atlas-1560-1569.json",
    "before": [
      [
        [
          11,
          -63.93
        ],
        [
          11.55,
          -72.91
        ]
      ],
      null,
      [
        "C8-S04"
      ],
      1568,
      null,
      null
    ],
    "after": [
      [
        11.25,
        -64.1
      ],
      [
        12.5,
        -66
      ],
      [
        13,
        -69
      ],
      [
        13,
        -71
      ],
      [
        11.8,
        -72.9
      ]
    ],
    "mode": "sea"
  },
  "ch8-1568-RIOHACHA-CARTAGENA": {
    "path": "data/atlas-1560-1569.json",
    "before": [
      [
        [
          11.55,
          -72.91
        ],
        [
          10.4,
          -75.5
        ]
      ],
      null,
      [
        "C8-S04"
      ],
      1568,
      null,
      null
    ],
    "after": [
      [
        11.8,
        -72.9
      ],
      [
        12,
        -74
      ],
      [
        11.4,
        -75.2
      ],
      [
        10.7,
        -75.75
      ]
    ],
    "mode": "sea"
  },
  "ch8-1568-SIERRALEONE-DOMINICA": {
    "path": "data/atlas-1560-1569.json",
    "before": [
      [
        [
          8.49,
          -13.23
        ],
        [
          15.41,
          -61.38
        ]
      ],
      null,
      [
        "C8-S04"
      ],
      1568,
      null,
      null
    ],
    "after": [
      [
        8.2,
        -13.65
      ],
      [
        7,
        -18
      ],
      [
        12,
        -40
      ],
      [
        15.2,
        -61.7
      ]
    ],
    "mode": "sea"
  },
  "ch9-drake-1572-England-to-Panama": {
    "path": "data/atlas-1570-1579.json",
    "before": [
      [
        [
          50.376,
          -4.143
        ],
        [
          9.565,
          -79.472
        ]
      ],
      null,
      [
        "C9-S08"
      ],
      1572,
      null,
      null
    ],
    "after": [
      [
        49.9,
        -4.2
      ],
      [
        48,
        -8
      ],
      [
        35,
        -20
      ],
      [
        23,
        -40
      ],
      [
        15.75,
        -59.5
      ],
      [
        15.75,
        -61.5
      ],
      [
        15.75,
        -63
      ],
      [
        14.6,
        -72
      ],
      [
        10,
        -78.9
      ]
    ],
    "mode": "sea"
  },
  "ch9-Frobisher-1576-1578-Harwich-Nunavut": {
    "path": "data/atlas-1570-1579.json",
    "before": [
      [
        [
          51.511,
          -0.054
        ],
        [
          60.15,
          -1.14
        ],
        [
          62.816667,
          -65.416667
        ]
      ],
      null,
      [
        "C9-S15",
        "C9-S16",
        "FR-CANADA-FROBISHER-DCB"
      ],
      1576,
      null,
      null
    ],
    "after": [
      [
        51.8,
        1.8
      ],
      [
        54,
        2
      ],
      [
        58,
        0
      ],
      [
        60.5,
        -2.5
      ],
      [
        59,
        -8
      ],
      [
        57,
        -20
      ],
      [
        57,
        -42
      ],
      [
        59,
        -56
      ],
      [
        61.5,
        -63
      ]
    ],
    "mode": "sea"
  },
  "ch9-frobisher-1577-harwich-kodlunarn-expedition": {
    "path": "data/atlas-1570-1579.json",
    "before": [
      [
        [
          51.94639,
          1.287337
        ],
        [
          62.816667,
          -65.416667
        ]
      ],
      null,
      [
        "FR-CANADA-FROBISHER-DCB",
        "FR-PARKS-KODLUNARN"
      ],
      1577,
      null,
      null
    ],
    "after": [
      [
        51.8,
        1.8
      ],
      [
        54,
        2
      ],
      [
        58,
        0
      ],
      [
        60.5,
        -2.5
      ],
      [
        59,
        -8
      ],
      [
        57,
        -20
      ],
      [
        57,
        -42
      ],
      [
        59,
        -56
      ],
      [
        61.5,
        -63
      ]
    ],
    "mode": "sea"
  },
  "ch9-frobisher-1578-harwich-kodlunarn-mining-fleet": {
    "path": "data/atlas-1570-1579.json",
    "before": [
      [
        [
          51.94639,
          1.287337
        ],
        [
          62.816667,
          -65.416667
        ]
      ],
      null,
      [
        "FR-CANADA-FROBISHER-DCB",
        "FR-PARKS-KODLUNARN"
      ],
      1578,
      null,
      null
    ],
    "after": [
      [
        51.8,
        1.8
      ],
      [
        54,
        2
      ],
      [
        58,
        0
      ],
      [
        60.5,
        -2.5
      ],
      [
        59,
        -8
      ],
      [
        57,
        -20
      ],
      [
        57,
        -42
      ],
      [
        59,
        -56
      ],
      [
        61.5,
        -63
      ]
    ],
    "mode": "sea"
  },
  "ch9-frobisher-1578-kodlunarn-to-dartford-ore": {
    "path": "data/atlas-1570-1579.json",
    "before": [
      [
        [
          62.816667,
          -65.416667
        ],
        [
          51.443,
          -0.22
        ]
      ],
      null,
      [
        "FR-PARKS-KODLUNARN",
        "FR-KENT-DARTFORD-ORE"
      ],
      1578,
      null,
      null
    ],
    "after": [
      [
        61.5,
        -63
      ],
      [
        59,
        -56
      ],
      [
        57,
        -42
      ],
      [
        57,
        -20
      ],
      [
        59,
        -8
      ],
      [
        60.5,
        -2.5
      ],
      [
        58,
        0
      ],
      [
        54,
        2
      ],
      [
        51.8,
        1.8
      ]
    ],
    "mode": "sea"
  },
  "ch9-Inuit-captive-1576-Baffin-to-London": {
    "path": "data/atlas-1570-1579.json",
    "before": [
      [
        [
          62.816667,
          -65.416667
        ],
        [
          51.5109,
          -0.07947
        ]
      ],
      null,
      [
        "C9-S47",
        "C9-S53"
      ],
      1576,
      null,
      null
    ],
    "after": [
      [
        61.5,
        -63
      ],
      [
        59,
        -56
      ],
      [
        57,
        -42
      ],
      [
        57,
        -20
      ],
      [
        59,
        -8
      ],
      [
        60.5,
        -2.5
      ],
      [
        58,
        0
      ],
      [
        54,
        2
      ],
      [
        51.8,
        1.8
      ]
    ],
    "mode": "sea"
  },
  "ch9-Inuit-captive-1577-Baffin-to-Bristol": {
    "path": "data/atlas-1570-1579.json",
    "before": [
      [
        [
          62.816667,
          -65.416667
        ],
        [
          51.454311,
          -2.596003
        ]
      ],
      null,
      [
        "C9-S47",
        "C9-S48",
        "C9-S52"
      ],
      1577,
      null,
      null
    ],
    "after": [
      [
        61.5,
        -63
      ],
      [
        59,
        -56
      ],
      [
        54,
        -40
      ],
      [
        50,
        -18
      ],
      [
        49.8,
        -8
      ],
      [
        51.4,
        -4.5
      ]
    ],
    "mode": "sea"
  },
  "ch9-Essex-1575-Carrick-Rathlin": {
    "path": "data/atlas-1570-1579.json",
    "before": [
      [
        [
          54.713,
          -5.805
        ],
        [
          55.298,
          -6.192
        ]
      ],
      null,
      [
        "C9-S03",
        "C9-S04"
      ],
      1575,
      null,
      null
    ],
    "after": [
      [
        54.71,
        -5.7
      ],
      [
        54.8,
        -5.55
      ],
      [
        55,
        -5.55
      ],
      [
        55.3,
        -6.05
      ]
    ],
    "mode": "sea"
  },
  "uls1575-drake-carrickfergus-rathlin-assault": {
    "path": "data/atlas-1570-1579.json",
    "before": [
      [
        [
          54.714,
          -5.804
        ],
        [
          55.298,
          -6.192
        ]
      ],
      null,
      [
        "C9-S03",
        "C9-S04"
      ],
      1575,
      null,
      null
    ],
    "after": [
      [
        54.71,
        -5.7
      ],
      [
        54.8,
        -5.55
      ],
      [
        55,
        -5.55
      ],
      [
        55.3,
        -6.05
      ]
    ],
    "mode": "sea"
  },
  "ch9-Drake-1578-Mocha-Valparaiso": {
    "path": "data/atlas-1570-1579.json",
    "before": [
      [
        [
          -38.375,
          -73.935
        ],
        [
          -33.047,
          -71.613
        ]
      ],
      null,
      [
        "CL-BNC-DRAKE-CHILE-1578",
        "C9-S10"
      ],
      1578,
      null,
      null
    ],
    "after": [
      [
        -38.3,
        -74.15
      ],
      [
        -35,
        -73
      ],
      [
        -33,
        -71.9
      ]
    ],
    "mode": "sea"
  },
  "ch9-Drake-1578-Valparaiso-LaSerena": {
    "path": "data/atlas-1570-1579.json",
    "before": [
      [
        [
          -33.047,
          -71.613
        ],
        [
          -29.9045,
          -71.2489
        ]
      ],
      null,
      [
        "CL-BNC-DRAKE-CHILE-1578",
        "C9-S10"
      ],
      1578,
      null,
      null
    ],
    "after": [
      [
        -33,
        -71.9
      ],
      [
        -31.5,
        -72.2
      ],
      [
        -29.9,
        -71.7
      ]
    ],
    "mode": "sea"
  },
  "ch9-drake-1573-panama-viejo-nombre-de-dios-silver-cargo": {
    "path": "data/atlas-1570-1579.json",
    "before": [
      [
        [
          9.006,
          -79.486
        ],
        [
          9.565,
          -79.472
        ]
      ],
      null,
      [
        "PA-LOC-DRAKE-CIMARRON",
        "PA-LOC-DRAKE-1572-73",
        "PA-UNESCO-PANAMA-VIEJO-LOC"
      ],
      1573,
      null,
      null
    ],
    "after": [
      [
        9.006,
        -79.486
      ],
      [
        9.565,
        -79.472
      ]
    ],
    "mode": "land"
  },
  "drake-1578-plymouth-cape-verde": {
    "path": "data/drake-circumnavigation-1577-1580.json",
    "before": [
      [
        [
          50.376,
          -4.143
        ],
        [
          14.916,
          -23.605
        ]
      ],
      null,
      [
        "C9-S10"
      ],
      1578,
      null,
      null
    ],
    "after": [
      [
        49.9,
        -4.2
      ],
      [
        48,
        -8
      ],
      [
        35,
        -17
      ],
      [
        23,
        -23
      ],
      [
        15.2,
        -24
      ]
    ],
    "mode": "sea"
  },
  "drake-1578-cape-verde-river-plate": {
    "path": "data/drake-circumnavigation-1577-1580.json",
    "before": [
      [
        [
          14.916,
          -23.605
        ],
        [
          -34.85,
          -56.25
        ]
      ],
      null,
      [
        "C9-S10"
      ],
      1578,
      null,
      null
    ],
    "after": [
      [
        15.2,
        -24
      ],
      [
        0,
        -30
      ],
      [
        -16,
        -36
      ],
      [
        -27,
        -42
      ],
      [
        -35.5,
        -55
      ]
    ],
    "mode": "sea"
  },
  "drake-1578-river-plate-st-julian": {
    "path": "data/drake-circumnavigation-1577-1580.json",
    "before": [
      [
        [
          -34.85,
          -56.25
        ],
        [
          -49.303,
          -67.72
        ]
      ],
      null,
      [
        "C9-S10"
      ],
      1578,
      null,
      null
    ],
    "after": [
      [
        -35.5,
        -55
      ],
      [
        -37.3,
        -55
      ],
      [
        -40,
        -58
      ],
      [
        -44,
        -62
      ],
      [
        -49.2,
        -66.8
      ]
    ],
    "mode": "sea"
  },
  "drake-1578-mocha-valparaiso": {
    "path": "data/drake-circumnavigation-1577-1580.json",
    "before": [
      [
        [
          -38.375,
          -73.935
        ],
        [
          -33.047,
          -71.613
        ]
      ],
      null,
      [
        "C9-S10",
        "CL-BNC-DRAKE-CHILE-1578"
      ],
      1578,
      null,
      null
    ],
    "after": [
      [
        -38.3,
        -74.15
      ],
      [
        -35,
        -73
      ],
      [
        -33,
        -71.9
      ]
    ],
    "mode": "sea"
  },
  "drake-1578-valparaiso-la-serena": {
    "path": "data/drake-circumnavigation-1577-1580.json",
    "before": [
      [
        [
          -33.047,
          -71.613
        ],
        [
          -29.9045,
          -71.2489
        ]
      ],
      null,
      [
        "C9-S10",
        "CL-BNC-DRAKE-CHILE-1578"
      ],
      1578,
      null,
      null
    ],
    "after": [
      [
        -33,
        -71.9
      ],
      [
        -31.5,
        -72.2
      ],
      [
        -29.9,
        -71.7
      ]
    ],
    "mode": "sea"
  },
  "drake-1579-la-serena-callao": {
    "path": "data/drake-circumnavigation-1577-1580.json",
    "before": [
      [
        [
          -29.9045,
          -71.2489
        ],
        [
          -12.055,
          -77.149
        ]
      ],
      null,
      [
        "C9-S10"
      ],
      1579,
      null,
      null
    ],
    "after": [
      [
        -29.9,
        -71.7
      ],
      [
        -25,
        -72.5
      ],
      [
        -20,
        -71.6
      ],
      [
        -17,
        -74
      ],
      [
        -14,
        -76.9
      ],
      [
        -12.1,
        -77.4
      ]
    ],
    "mode": "sea"
  },
  "drake-1579-callao-huatulco": {
    "path": "data/drake-circumnavigation-1577-1580.json",
    "before": [
      [
        [
          -12.055,
          -77.149
        ],
        [
          15.765,
          -96.128
        ]
      ],
      null,
      [
        "C9-S10"
      ],
      1579,
      null,
      null
    ],
    "after": [
      [
        -12.1,
        -77.4
      ],
      [
        -9,
        -81
      ],
      [
        -3,
        -84
      ],
      [
        4,
        -85
      ],
      [
        10,
        -92
      ],
      [
        15.4,
        -96.2
      ]
    ],
    "mode": "sea"
  },
  "drake-1579-huatulco-california": {
    "path": "data/drake-circumnavigation-1577-1580.json",
    "before": [
      [
        [
          15.765,
          -96.128
        ],
        [
          38.054,
          -122.954
        ]
      ],
      null,
      [
        "C9-S10"
      ],
      1579,
      null,
      null
    ],
    "after": [
      [
        15.4,
        -96.2
      ],
      [
        16,
        -103
      ],
      [
        20,
        -109
      ],
      [
        24,
        -116
      ],
      [
        32,
        -122
      ],
      [
        37.9,
        -123.4
      ]
    ],
    "mode": "sea"
  },
  "drake-1580-java-cape-good-hope": {
    "path": "data/drake-circumnavigation-1577-1580.json",
    "before": [
      [
        [
          -6.5,
          110.4
        ],
        [
          -34.357,
          18.496
        ]
      ],
      null,
      [
        "C9-S10",
        "C10-S30"
      ],
      1580,
      null,
      null
    ],
    "after": [
      [
        -6.2,
        110.4
      ],
      [
        -5.8,
        108
      ],
      [
        -5.8,
        106.2
      ],
      [
        -5.8,
        106
      ],
      [
        -5.95,
        105.82
      ],
      [
        -6.1,
        105.7
      ],
      [
        -6.12,
        105.25
      ],
      [
        -6.35,
        105
      ],
      [
        -6.65,
        104.45
      ],
      [
        -14,
        95
      ],
      [
        -27,
        65
      ],
      [
        -35.5,
        40
      ],
      [
        -35.7,
        19
      ]
    ],
    "mode": "sea"
  },
  "drake-1580-cape-good-hope-plymouth": {
    "path": "data/drake-circumnavigation-1577-1580.json",
    "before": [
      [
        [
          -34.357,
          18.496
        ],
        [
          50.376,
          -4.143
        ]
      ],
      null,
      [
        "C9-S10",
        "C10-S30"
      ],
      1580,
      null,
      null
    ],
    "after": [
      [
        -35.7,
        19
      ],
      [
        -35,
        15
      ],
      [
        -24,
        0
      ],
      [
        -10,
        -18
      ],
      [
        10,
        -26
      ],
      [
        33,
        -24
      ],
      [
        48,
        -10
      ],
      [
        49.9,
        -4.2
      ]
    ],
    "mode": "sea"
  },
  "R18-STATIA-KITTS-1781": {
    "path": "data/stories/serial/chronology-preview-statia-bencoolen-1704-1786.json",
    "before": [
      [
        [
          17.48303,
          -62.9864
        ],
        [
          17.3333,
          -62.75
        ]
      ],
      null,
      [
        "29-ABB",
        "29-ORA",
        "29-KITTS"
      ],
      1781,
      1781,
      1781
    ],
    "after": [
      [
        17.44,
        -62.93
      ],
      [
        17.4,
        -62.91
      ],
      [
        17.36,
        -62.88
      ]
    ],
    "mode": "sea"
  },
  "R18-HNV-1720-CALABAR-ANNOBON": {
    "path": "data/stories/serial/chronology-preview-archive-gaps-1719-1798.json",
    "before": [
      [
        [
          4.9333,
          8.3667
        ],
        [
          -1.40139,
          5.6325
        ]
      ],
      null,
      [
        "415-HAN"
      ],
      1720,
      1720,
      1720
    ],
    "after": [
      [
        3.6,
        8.1
      ],
      [
        3,
        7.5
      ],
      [
        1.1,
        6.5
      ],
      [
        -0.5,
        5.2
      ],
      [
        -1.2,
        5.5
      ]
    ],
    "mode": "sea"
  },
  "R18-HNV-1720-ANNOBON-BARBADOS": {
    "path": "data/stories/serial/chronology-preview-archive-gaps-1719-1798.json",
    "before": [
      [
        [
          -1.40139,
          5.6325
        ],
        [
          13.10732,
          -59.62021
        ]
      ],
      null,
      [
        "415-HAN"
      ],
      1720,
      1720,
      1720
    ],
    "after": [
      [
        -1.2,
        5.5
      ],
      [
        0,
        -6
      ],
      [
        2,
        -20
      ],
      [
        8,
        -40
      ],
      [
        13,
        -60.1
      ]
    ],
    "mode": "sea"
  },
  "R18-HNV-1720-BARBADOS-KITTS": {
    "path": "data/stories/serial/chronology-preview-archive-gaps-1719-1798.json",
    "before": [
      [
        [
          13.10732,
          -59.62021
        ],
        [
          17.3333,
          -62.75
        ]
      ],
      null,
      [
        "415-HAN"
      ],
      1720,
      1720,
      1720
    ],
    "after": [
      [
        13,
        -60.1
      ],
      [
        15.5,
        -61.8
      ],
      [
        16.5,
        -62.6
      ],
      [
        17.1,
        -62.95
      ]
    ],
    "mode": "sea"
  },
  "R18-REVENGE-NASSAU-1741": {
    "path": "data/stories/serial/chronology-preview-privateering-malacca-1702-1825.json",
    "before": [
      [
        [
          31.98333,
          -73.1
        ],
        [
          25.05823,
          -77.34306
        ]
      ],
      null,
      [
        "413-REVENGE10",
        "413-REVENGE11",
        "413-NASSAU"
      ],
      1741,
      1741,
      1741
    ],
    "after": [
      [
        31.98333,
        -73.1
      ],
      [
        28,
        -75
      ],
      [
        26.1,
        -76.3
      ],
      [
        25.35,
        -77.25
      ]
    ],
    "mode": "sea"
  },
  "E19-ROUTE-1809-RAK-LINGEH": {
    "path": "data/stories/serial/chronology-1800-1819.json",
    "before": [
      [
        [
          25.79457,
          55.94509
        ],
        [
          26.55,
          54.883333
        ]
      ],
      null,
      [
        "19C-GULF3-MAR",
        "19C-GULF3-L13",
        "19C-GULF3-IRA",
        "19C-GULF3-LPIC"
      ],
      1809,
      1809,
      1809
    ],
    "after": [
      [
        25.85,
        55.77
      ],
      [
        26.1,
        55.35
      ],
      [
        26.43,
        54.93
      ]
    ],
    "mode": "sea"
  },
  "E19-ROUTE-1858-CALCUTTA-CHATHAM-SEMIRAMIS": {
    "path": "data/stories/serial/chronology-1850-1859.json",
    "before": [
      [
        [
          22.56263,
          88.36304
        ],
        [
          11.68791093,
          92.72405313
        ]
      ],
      null,
      [
        "19C36-AND-REPORT",
        "19C36-AND-PORTMAN",
        "19C36-AND-GCAL",
        "19C36-AND-SOI",
        "19C36-AND-UNESCO"
      ],
      1858,
      1858,
      1858
    ],
    "after": [
      [
        20.5,
        88.3
      ],
      [
        17,
        89.7
      ],
      [
        15,
        93.5
      ],
      [
        11.7,
        93.2
      ]
    ],
    "mode": "sea"
  },
  "E19-ROUTE-1875-SYDNEY-LEVUKA-DIDO": {
    "path": "data/stories/serial/chronology-1870-1879.json",
    "before": [
      [
        [
          -33.85482,
          151.22249
        ],
        [
          -17.68338,
          178.83453
        ]
      ],
      null,
      [
        "19C38-FIJ-SQUIRE",
        "19C38-FIJ-MEASLES",
        "19C38-FIJ-EPID",
        "19C38-FIJ-G-SYD",
        "19C38-FIJ-UNMAP"
      ],
      1875,
      1875,
      1875
    ],
    "after": [
      [
        -33.85,
        151.65
      ],
      [
        -31,
        155
      ],
      [
        -25,
        165
      ],
      [
        -21,
        175
      ],
      [
        -19.7,
        179.6
      ],
      [
        -18.8,
        179.5
      ],
      [
        -17.7,
        179.05
      ]
    ],
    "mode": "sea"
  },
  "R29-1973-NORDVAER-PEROS-BANHOS-PORT-LOUIS": {
    "path": "data/stories/serial/chronology-1970-1979.json",
    "before": [
      [
        [
          -5.33333,
          71.85
        ],
        [
          -20.1619444,
          57.4988889
        ]
      ],
      null,
      [
        "R29-ICJ-UK-WRITTEN-STATEMENT-20180215",
        "E20-T066-SRC-COURT03",
        "E20-T066-SRC-PB",
        "E20-T066-SRC-PL"
      ],
      1973,
      1973,
      1973
    ],
    "after": [
      [
        -5.5,
        71.4
      ],
      [
        -9,
        68
      ],
      [
        -14,
        62
      ],
      [
        -19.5,
        57.2
      ],
      [
        -20.08,
        57.35
      ]
    ],
    "mode": "sea"
  }
};
  const relationshipEndpoints={
  "17c-eic-surat-bantam-textiles-commercial-market-1610": {
    "path": "data/seventeenth-century-regional-studies-1600-1699.geojson",
    "before": [
      {
        "type": "LineString",
        "coordinates": [
          [
            72.83,
            21.17
          ],
          [
            106.16,
            -6.03
          ]
        ]
      },
      "trade_market_direction_earliest_sixth_voyage_context_not_measured_navigation",
      1610,
      1610,
      [
        "https://searcharchives.bl.uk/catalog/032-000173250"
      ]
    ]
  },
  "17c-ulster-1613-derry-coleraine-corporate-plantation-relation": {
    "path": "data/seventeenth-century-regional-studies-1600-1699.geojson",
    "before": [
      {
        "type": "LineString",
        "coordinates": [
          [
            -7.319,
            54.997
          ],
          [
            -6.671045,
            55.131445
          ]
        ]
      },
      "documented_two_corporate_towns_in_same_plantation_not_transport",
      1613,
      1613,
      [
        "https://www.proni.gov.uk/files/proni/2025-12/Plantations%20in%20Ulster.pdf",
        "https://www.proni.gov.uk/publications/plantations-ulster-1600-41-collection-documents",
        "https://www.proni.gov.uk/publications/derrylondonderry-freemen-records"
      ]
    ]
  },
  "17c-eic-hooghly-kasimbazar-bengal-factory-network-1658": {
    "path": "data/seventeenth-century-regional-studies-1600-1699.geojson",
    "before": [
      {
        "type": "LineString",
        "coordinates": [
          [
            88.4,
            22.9
          ],
          [
            88.28,
            24.11
          ]
        ]
      },
      "two_attested_factories_same_region_undirected_not_ship_track",
      1658,
      1658,
      [
        "https://searcharchives.bl.uk/catalog/032-000173250"
      ]
    ]
  },
  "17c-safavid-eic-qeshm-hormuz-campaign-1622": {
    "path": "data/seventeenth-century-regional-studies-1600-1699.geojson",
    "before": [
      {
        "type": "LineString",
        "coordinates": [
          [
            56.285,
            26.92
          ],
          [
            56.458,
            27.07
          ]
        ]
      },
      "documented_campaign_sequence_schematic_connection_not_march",
      1622,
      1622,
      [
        "https://www.iranicaonline.org/articles/qeshm-island/",
        "https://www.iranicaonline.org/articles/anglo-iranian-relations-i/",
        "https://www.iranicaonline.org/articles/east-india-company-british-i-the-safavid-period/",
        "https://www.iranicaonline.org/articles/hormuz-ii/"
      ]
    ]
  },
  "17c-kinsale-1690-two-forts-surrender-sequence": {
    "path": "data/seventeenth-century-regional-studies-1600-1699.geojson",
    "before": [
      {
        "type": "LineString",
        "coordinates": [
          [
            -8.53,
            51.707
          ],
          [
            -8.498,
            51.695
          ]
        ]
      },
      "documented_two_fort_outcomes_not_measured_battle_route",
      1690,
      1690,
      [
        "https://heritageireland.ie/ga/blag/the-fall-of-charles-fort-october-1690/"
      ]
    ]
  },
  "t15-calcutta-portblair-convicts-1858": {
    "path": "data/nineteenth-century-spatial-1850-1859.geojson",
    "before": [
      {
        "type": "LineString",
        "coordinates": [
          [
            88.36304,
            22.56263
          ],
          [
            92.72405313,
            11.68791093
          ]
        ]
      },
      null,
      1858,
      1858,
      [
        "https://upload.wikimedia.org/wikipedia/commons/f/fd/Andaman_Report_%28IA_AndamanReport%29.pdf",
        "https://upload.wikimedia.org/wikipedia/commons/3/35/The_Andaman_Islands_%28IA_TheAndamanIslands%29.pdf"
      ]
    ]
  },
  "t26-anping-takao-1868": {
    "path": "data/nineteenth-century-spatial-1860-1869.geojson",
    "before": [
      {
        "type": "LineString",
        "coordinates": [
          [
            120.16062,
            23.001509
          ],
          [
            120.28,
            22.62
          ]
        ]
      },
      null,
      1868,
      1868,
      [
        "https://www.th.gov.tw/News_Content/128/3839/"
      ]
    ]
  }
};
  const staticSeaRepairs={
  "17c-eic-surat-jask-documented-cargo-1616": {
    "path": "data/seventeenth-century-regional-studies-1600-1699.geojson",
    "before": [
      {
        "type": "LineString",
        "coordinates": [
          [
            72.83,
            21.17
          ],
          [
            57.772,
            25.653
          ]
        ]
      },
      "documented_named_shipment_schematic_connection_not_sea_track",
      1616,
      1616,
      [
        "https://www.iranicaonline.org/articles/east-india-company-british-i-the-safavid-period/",
        "https://searcharchives.bl.uk/catalog/032-000173250",
        "https://www.iranicaonline.org/articles/anglo-iranian-relations-i/"
      ]
    ],
    "after": [
      [
        20.65,
        71.8
      ],
      [
        19.9,
        69
      ],
      [
        21,
        64
      ],
      [
        24.5,
        59
      ],
      [
        25.3,
        57.8
      ]
    ]
  },
  "17c-editor10-darien-leith-caledonia-1698-endpoints": {
    "path": "data/seventeenth-century-regional-studies-1600-1699.geojson",
    "before": [
      {
        "type": "LineString",
        "coordinates": [
          [
            -3.177,
            55.981
          ],
          [
            -77.7,
            8.916667
          ]
        ]
      },
      "documented_named_departure_and_arrival_endpoints_not_measured_ship_route",
      1698,
      1698,
      [
        "https://www.nls.uk/exhibitions/treasures/scotland-and-darien/",
        "https://www.nms.ac.uk/discover-catalogue/the-darien-scheme",
        "https://www.cia.gov/readingroom/document/cia-rdp01-00707r000100140015-7"
      ]
    ],
    "after": [
      [
        56.1,
        -2.5
      ],
      [
        58.5,
        -1
      ],
      [
        59.6,
        -1
      ],
      [
        59.6,
        -5
      ],
      [
        59.5,
        -10
      ],
      [
        57,
        -12
      ],
      [
        47,
        -25
      ],
      [
        30,
        -42
      ],
      [
        17,
        -65
      ],
      [
        10,
        -77.1
      ]
    ]
  },
  "17c-editor12-e6t11-hannibal-1694-whydah-barbados-attested-endpoints": {
    "path": "data/seventeenth-century-regional-studies-1600-1699.geojson",
    "before": [
      {
        "type": "LineString",
        "coordinates": [
          [
            2.086,
            6.357
          ],
          [
            -59.614,
            13.096
          ]
        ]
      },
      "documented_1694_whydah_barbados_named_endpoints_not_measured_atlantic_ship_course",
      1694,
      1694,
      [
        "https://www.brh.org.uk/site/project/the-hannibal-slave-ship/",
        "https://legacy.slavevoyages.org/blog/glossary"
      ]
    ],
    "after": [
      [
        5.8,
        2.1
      ],
      [
        3,
        -4
      ],
      [
        3,
        -15
      ],
      [
        10,
        -40
      ],
      [
        13,
        -59.3
      ]
    ]
  },
  "t37-bombay-zula-1867": {
    "path": "data/nineteenth-century-spatial-1860-1869.geojson",
    "before": [
      {
        "type": "LineString",
        "coordinates": [
          [
            72.8777,
            19.076
          ],
          [
            39.66667,
            15.25
          ]
        ]
      },
      null,
      1867,
      1867,
      [
        "https://www.nam.ac.uk/explore/abyssinia"
      ]
    ],
    "after": [
      [
        18.75,
        72.5
      ],
      [
        16,
        65
      ],
      [
        13,
        54
      ],
      [
        12.3,
        46
      ],
      [
        12.55,
        43.6
      ],
      [
        12.62,
        43.35
      ],
      [
        13.1,
        42.9
      ],
      [
        14.7,
        41.5
      ],
      [
        15.75,
        40.4
      ]
    ]
  },
  "morocco-wyndham-1552-safi-santa-cruz-order": {
    "path": "data/caribbean-maghreb-contact-raids-1551-1598.geojson",
    "before": [
      {
        "type": "LineString",
        "coordinates": [
          [
            -9.238,
            32.299
          ],
          [
            -9.5981,
            30.4277
          ]
        ]
      },
      null,
      1552,
      1552,
      [
        "https://www.perseus.tufts.edu/hopper/text?doc=Perseus%3Atext%3A1999.03.0070%3Anarrative%3D3",
        "https://hesperis-tamuda.com/Downloads/1921-1929/Hesp%C3%A9ris%20Tamuda%201929.pdf"
      ]
    ],
    "after": [
      [
        32.28,
        -9.5
      ],
      [
        31.6,
        -10.1
      ],
      [
        30.4,
        -9.9
      ]
    ]
  }
};
  function geographicRepairFor(route){
    const e=geographicRepairs[route?.id];
    return e&&JSON.stringify([route.coords,route.segments||null,route.source_ids,route.year??null,route.start_year??null,route.end_year??null])===JSON.stringify(e.before)?e:null;
  }
  function relationshipEndpointsFor(feature){
    const e=relationshipEndpoints[feature?.id], p=feature?.properties||{};
    return e&&JSON.stringify([feature.geometry,p.route_kind??null,p.start_year??null,p.end_year??null,p.source_urls??null])===JSON.stringify(e.before)?feature.geometry.coordinates:null;
  }
  function staticSeaRepairFor(feature){
    const e=staticSeaRepairs[feature?.id],p=feature?.properties||{};
    return e&&JSON.stringify([feature.geometry,p.route_kind??null,p.start_year??null,p.end_year??null,p.source_urls??null])===JSON.stringify(e.before)?e:null;
  }
  function staticGeometryForDisplay(feature){
    const e=staticSeaRepairFor(feature);
    return e?{...feature,geometry:{type:'LineString',coordinates:e.after.map(([lat,lon])=>[lon,lat])}}:feature;
  }
  function edgeKeys(geometry){
    const parts=Array.isArray(geometry?.[0]?.[0])?geometry:[geometry];
    const keys=new Set();
    for(const part of parts)for(let i=1;i<(part?.length||0);i++)keys.add([JSON.stringify(part[i-1]),JSON.stringify(part[i])].sort().join('|'));
    return keys;
  }
  function sharesRouteEdge(a,b){
    const edges=edgeKeys(a);
    return [...edgeKeys(b)].some(k=>edges.has(k));
  }
  function routeGeometryForDisplay(route){
    const repair=geographicRepairFor(route);
    if(repair)return repair.after;
    if(route?.voyage_id==='drake-circumnavigation-1577-1580'||(route?.crosses_antimeridian===true&&typeof route.seam_note==='string'&&route.seam_note.trim()))return routeGeometryForWorldWrap(route);
    return approvedFor(route)?.after||route?.segments?.length&&route.segments||route?.coords;
  }
  function routeDisplayNote(route){
    const entry=approvedFor(route);
    const note=String(route?.note||'');
    if(route?.route_scope==='long-running')return route.geometry_status==='continuous_inferred_trade_corridor'?note:'跨年多船的长期航线；方向示意，非单次船舶实际航迹。\n'+note;
    const explicitGaps=Array.isArray(route?.gap_notes)?route.gap_notes.map(g=>String(g?.reason||'').trim()).filter(Boolean):[];
    const summary=entry?.summary||retainedGaps[route?.id]||(explicitGaps.length?'同一航次；航路不详：'+explicitGaps.join('；')+'。':'')||
      (route?.travel_mode==='sea'&&route?.segments?.length>1&&route?.geometry_status?.startsWith('partial_')?'同一航次；各段之间的航经位置不详。':'');
    return (summary?summary+'\n':'')+(entry?note.replace(entry.replace[0],entry.replace[1]):note);
  }
  return Object.freeze({unwrapCoordinates,densifySchematicCoordinates,routeGeometryForWorldWrap,copiedWorldOffsets,routeGeometryForDisplay,routeDisplayNote,landGeometryForWorldSeam,geographicRepairFor,relationshipEndpointsFor,staticSeaRepairFor,staticGeometryForDisplay,sharesRouteEdge});
});
