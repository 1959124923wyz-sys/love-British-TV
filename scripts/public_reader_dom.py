"""Independent visible-DOM copy rules, derived from #844 real leak audit.
No production classifier or source-data blacklist is used as the oracle.
"""
import re
# Narrow semantic phrases, not isolated negations, dates or the word 史料.
# Independent of AtlasReaderCopy and AtlasPublicCopyGuard.
RULES = {
    "editorial-status": r"史料独立复核尚未完成|公开初稿|研究(?:试阅|候审|预览)|专题编审中|原档待核|(?:尚未|等待)(?:完整)?审核|本(?:轮|批)(?:编辑|审稿|制图|核查)|含预览章节|原表未读|(?:未读|未调阅)手稿原页|手稿原页未读|原电文未读|未读该期原页|不抄个人名册|不公布个人名册|不硬定人数|原日志手稿未逐页核读|(?:中间航段确切日期未核)|确切到港日留空",
    "route-drawing": r"航线为方向示意|航(?:线|向|路)示意|中途未证段留空|该段未作图|地峡接驳绝不画成海路|不反向复制1668年去程|(?:非|不是|并非)船舶实际航迹|非实际航迹|非卡博特实际GPS轨迹|有据起讫地连接|缺段表示|断开的航段仍属同一航次|缺段航路不详|仅绘[^。；]{0,40}(?:方向|水段)|只画[^。；]{0,30}(?:水域|方向)",
    "cartography": r"(?:虚线|色块|示意框|地图|图层|几何|参考坐标|边界).{0,30}(?:未经历史地图实测配准|仅供参考|不代表真实主权|不等于实际控制|不能叠加计算|不用于计算面积)|(?:现代参考坐标|非事件现场|矩形包络|未经历史地图实测配准)",
    "technical-defence": r"(?:本图|本专题|本轮|本批|此处地图).{0,35}(?:不虚构|不编造|仅供|不作.*推定|未完成审核)|(?:不能|不得)将多层颜色叠加|不把.*画成.*疆界|广泛港口供应与当地商人合作关系[，,]不代表国家主权|区域海河贸易通道[，,]非英国河两岸主权",
}
def classify(value, surface=""):
    result = [name for name, pattern in RULES.items() if re.search(pattern, value)]
    # Pure legend explanation about non-boundary markers is not a history fact.
    if surface == "legend" and "（非疆界）" in value:
        result.append("legend-defence")
    if surface in ("route-dossier", "route-hover") and "方向示意" in value:
        result.append("route-drawing")
    return result

NEG = ["公开初稿 · 史料独立复核尚未完成",
       "航线为方向示意，缺段表示同一航次该段航路不详。",
       "虚线为概略历史地理参考，边界未经历史地图实测配准。",
       "断开的航段仍属同一航次，缺段航路不详。",
       "不是船舶实际航迹", "中途未证段留空", "未读手稿原页"]
POS = ["卡博特最先看见的究竟是哪片海岸，至今没有统一答案。",
       "两种数字各有出处。", "1498年船队去向不详。",
       "当地并非英国领土。", "1496年3月5日亨利七世授予卡博特的第一份特许状",
       "争夺范围（虚线）", "1790年尼亚加拉军事测绘原图",
       "礼仪争议", "4/5日异文", "具体时刻有差异", "中国领土", "日本保有主权"]
assert all(classify(x) for x in NEG)
assert not any(classify(x) for x in POS)

# Scan real rendered blocks, plus attributes (including screen-reader-only
# labels), not raw source, hidden research JSON, or guard-reported warnings.
# Block innerText catches phrases split over inline spans. A closed details
# is inspected only after the real summary control is opened.
SCAN = r"""() => {
 const closedAncestor=e=>{for(let d=e.closest('details:not([open])');d;d=d.parentElement?.closest('details:not([open])')){if(e!==d&&!d.querySelector(':scope > summary')?.contains(e))return true;}return false;};
 const visible=e=>!!e&&!!e.getClientRects().length&&
   !e.closest('[hidden],[inert]')&&
   getComputedStyle(e).visibility!=='hidden'&&getComputedStyle(e).display!=='none'&&!closedAncestor(e);
 const surface=e=>e.closest('#atlasPersistentLegend,#mapModeHelp')?'legend':
   e.closest('.leaflet-tooltip,.leaflet-popup')?'map-bubble':
   e.closest('.major-story-article')?'story':
   e.closest('#dossierBody')?'dossier':
   e.closest('#seventeenthEventTools')?'search':
   e.closest('#sidebar')?'sidebar':'shell';
 const rows=[];
 const add=(e,k,v)=>{if(v&&v.trim())rows.push({surface:surface(e),kind:k,
    tag:e.tagName,id:e.id||'',cls:String(e.getAttribute('class')||'').slice(0,200),
    record:e.closest('[data-eid]')?.dataset.eid||e.closest('[data-story-id]')?.dataset.storyId||'',
    value:v.trim()});};
 const skip=e=>e.closest('script,style,template,noscript,canvas');
 for(const e of document.body.querySelectorAll('*')){
  if(skip(e)||!visible(e))continue;
  const direct=[...e.childNodes].filter(n=>n.nodeType===3).map(n=>n.textContent).join('');
  if(direct.trim())add(e,'text',direct);
  if(e.matches('p,li,h1,h2,h3,h4,h5,h6,summary,button,label,td,th,a,.atlas-legend-certainty,.atlas-legend-symbol,.map-mode-help-body>div,.leaflet-tooltip,.leaflet-popup'))
    add(e,'block',e.innerText||e.textContent);
  for(const k of ['title','aria-label','aria-description','alt','placeholder','aria-valuetext','data-tooltip']){
    if(e.hasAttribute(k))add(e,k,e.getAttribute(k));
  }
  for(const k of ['aria-labelledby','aria-describedby']){
    for(const id of (e.getAttribute(k)||'').split(/\s+/)){
      const target=document.getElementById(id);
      if(target)add(e,k,target.textContent);
    }
  }
  for(const pseudo of ['::before','::after']){
    const c=getComputedStyle(e,pseudo).content;
    if(c&&c!=='none'&&c!=='normal'&&c!=='""')add(e,pseudo,c);
  }
 }
 if(document.title)rows.push({surface:'shell',kind:'document-title',value:document.title});
 return rows;
}"""
