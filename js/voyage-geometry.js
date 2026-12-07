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
      ]
    ]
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
      ]
    ]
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
  }
};
  function geographicRepairFor(route){
    const e=geographicRepairs[route?.id];
    return e&&JSON.stringify([route.coords,route.segments||null,route.source_ids,route.year??null,route.start_year??null,route.end_year??null])===JSON.stringify(e.before)?e:null;
  }
  function relationshipEndpointsFor(feature){
    const e=relationshipEndpoints[feature?.id], p=feature?.properties||{};
    return e&&JSON.stringify([feature.geometry,p.route_kind,p.start_year,p.end_year,p.source_urls])===JSON.stringify(e.before)?feature.geometry.coordinates:null;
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
  return Object.freeze({unwrapCoordinates,densifySchematicCoordinates,routeGeometryForWorldWrap,copiedWorldOffsets,routeGeometryForDisplay,routeDisplayNote,landGeometryForWorldSeam,geographicRepairFor,relationshipEndpointsFor});
});
