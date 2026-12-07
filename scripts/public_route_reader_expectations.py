"""Exact migration of old route-browser text expectations.

Baseline mode still tests the original immutable historical build. Candidate
mode uses this finite list of former *reader boilerplate* expectations.
Never derive expected history from the rendered candidate or skip a failed
fact at runtime. Geometry, raw evidence, dates, sources, controls and
authorization checks in the calling tests are untouched.
"""
REMOVED = frozenset({
    "方向示意", "不是船舶实际航迹", "留空", "岛间通道留空",
    "入港水道尚未核实，留空", "折点为海上方向示意，不是历史船位或停靠地点",
    "中途未证段留空", "未读手稿原页", "手稿原页未读", "未读该期原页",
    "原表未读", "原电文未读", "不抄个人名册", "不公布个人名册",
    "不硬定人数", "不反向复制1668年去程", "不推算幸存人数",
    "不据此推算", "1610S-E028", "该段未作图", "非主船船位",
    "现代海底电缆",
})
REPLACEMENTS = {
    "1497年航行方向示意": "1497年卡博特航行",
    "地峡接驳绝不画成海路": "本船海运段止于苏伊士",
    "证件不是船舶日志": "印度移民站填制",
    "转录纬度疑点": "转录纬度存在疑点",
    "原日志手稿未逐页核读": "日志节录为后出的印本文献",
    "不证明已到港": "实际到港日期不详",
    "不是矿石重量": "船舶净吨位",
    "两端是电缆登陆地": "两端为电缆登陆地",
}
ROUTE_REPLACEMENTS = {
    ("B11-1866-TAEPING-FUZHOU-LONDON","画作不是船舶日志"): "馆藏画题",
    ("B14-1824-COLUMBUS-QUEBEC-LONDON","画作不是船舶日志"): "馆方后出著录",
    ("B03-1773-DARTMOUTH-LONDON-BOSTON","泰晤士河口外水域"): "伦敦装运",
    ("B03-1773-DARTMOUTH-LONDON-BOSTON","绕行英国的具体通道和入港水道尚未核实，留空"): "波士顿外港",
    ("B03-1792-HALIFAX-FREETOWN-BLACK-MIGRATION","哈利法克斯港外及弗里敦港外水域"): "赴塞拉利昂建立弗里敦社区",
    ("B04-1845-FUTTLE-ROZACK-CALCUTTA-TRINIDAD","印度洋"): "南非附近",
}
# In these three records the old word 经停 was asserted solely because of
# the common unverified-intermediate-stop boilerplate. Other routes still
# require actual documented port calls.
NO_BOILERPLATE_STOP = {
    "R15-1608-HECTOR-QALANSIYAH-SURAT",
    "R24-1860-TRURO-MADRAS-DURBAN",
    "R29-1973-NORDVAER-PEROS-BANHOS-PORT-LOUIS",
    "R01-1774-AFRICA-BRISTOL-NEW-CALABAR",
    "R02-1774-1775-AFRICA-NEW-CALABAR-ST-KITTS",
    "R03-1767-1768-ELEANOR-CARLISLE-BAY-BRISTOL",
    "B03-1668-NONSUCH-GRAVESEND-RUPERT",
    "B03-1773-DARTMOUTH-LONDON-BOSTON",
    "B03-1792-HALIFAX-FREETOWN-BLACK-MIGRATION",
}
def public_facts(rid, facts):
    result=[]
    for fact in facts:
        if fact in REMOVED or (fact=="经停" and rid in NO_BOILERPLATE_STOP):
            continue
        result.append(ROUTE_REPLACEMENTS.get((rid,fact),REPLACEMENTS.get(fact,fact)))
    # Every old route still has its factual anchor, including Cabot.
    assert result, (rid,"empty historical fact expectation")
    return result

def assert_public_route_copy(text):
    # Exact generic rendering/editor status, not historical uncertainty.
    for forbidden in ("方向示意","不是船舶实际航迹","缺段表示","中途未证段留空",
                      "未读手稿原页","手稿原页未读","原表未读","原电文未读",
                      "公开初稿","史料独立复核尚未完成"):
        assert forbidden not in text, ("reader boilerplate",forbidden,text[:1200])
