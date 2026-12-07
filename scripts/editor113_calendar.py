"""Exact published calendar copy deltas, verified on original #870 browser artifacts."""
import copy,json,subprocess
from functools import lru_cache

SURINAME='1660S-E127'
ALEXANDRIA='E19-T36-1882-C09-E03'
SURINAME_BEFORE='1668年春前后（局部驻军终止日待核）荷兰再次控制苏里南，英方堡垒驻守终止时间待核'
SURINAME_AFTER='1668年春前后荷兰再次控制苏里南'
ALEX_BEFORE='1882-07城市燃烧及地面进入 英舰队、埃及守军；各火点责任待核 本年新 关键'
ALEX_AFTER='1882-07亚历山大市区失火与地面行动 本年新 关键'

@lru_cache(None)
def verify_source(eid):
    early='034a56e0e5bbf421ff77403a67cfc5e93f5a6fe6'
    modern='9820f5e91b79411517f3a84370f293d1d09073cf'
    if eid==SURINAME:
        path='data/atlas-1660-1669.json'; a,b=modern,early
        values=[('1668年春前后（局部驻军终止日待核）','1668年荷兰再次控制苏里南，英方堡垒驻守终止时间待核'),
                ('1668年春前后','1668年荷兰再次控制苏里南')]
    else:
        assert eid==ALEXANDRIA
        path='data/stories/serial/chronology-1880-1889.json'; a,b='c875028a1b2447b3b9c614d28c36cb129874a095',modern
        values=[('1882-07','城市燃烧及地面进入 英舰队、埃及守军；各火点责任待核'),('1882-07','亚历山大市区失火与地面行动')]
    for sha,value in zip((a,b),values):
        doc=json.loads(subprocess.check_output(['git','show',sha+':'+path]))
        event=next(e for e in doc['events'] if e['id']==eid)
        assert (event['date_label'],event['name'])==value,(sha,eid)

def expected_calendar(baseline):
    expected=copy.deepcopy(baseline)
    for key,snapshot in expected.items():
        rows=snapshot['rows']; year=int(key.rsplit('-',1)[-1])
        for i,(eid,txt) in enumerate(rows):
            if eid==SURINAME:
                verify_source(eid)
                assert year in (1668,1669), (key,eid)
                suffix=' 本年新' if year==1668 else ''
                assert txt in (SURINAME_BEFORE+suffix,SURINAME_AFTER+suffix),(key,eid,txt)
                rows[i][1]=SURINAME_AFTER+suffix
                print('CALENDAR EXACT #862',key,eid,flush=True)
            elif eid==ALEXANDRIA:
                verify_source(eid)
                assert year==1882,(key,eid)
                assert txt in (ALEX_BEFORE,ALEX_AFTER),(key,eid,txt)
                if txt==ALEX_BEFORE:
                    assert i==4 and len(rows)==98,(key,i,len(rows))
                    assert [r[0] for r in rows[2:7]]==['E19-T09-1882-A17-E09','E19-T36-1882-C09-E12',ALEXANDRIA,'E19-T53-1882-LEASE','E19-T36-1882-C09-E04']
                    rows.pop(i);rows.insert(8,[eid,ALEX_AFTER])
                    assert [r[0] for r in rows[6:11]]==['E19-T36-1882-C09-E05','E19-BUR3-1882-SHAN',ALEXANDRIA,'E19-T44-1882-N14','E19-T42-1882-N03']
                    print('CALENDAR EXACT #865',key,eid,'position 4 -> 8',flush=True)
                else:
                    assert i==8,(key,eid,i)
                break
    return expected
