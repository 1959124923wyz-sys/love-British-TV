"""Exact published calendar copy deltas, verified on original #870 browser artifacts."""
import copy,json,subprocess,hashlib
from pathlib import Path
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
    live=json.loads(Path('data/long-running-routes.json').read_text(encoding='utf-8'))
    bb_raw=Path('.github/qa/editor143-barbados-sugar-evidence.json').read_bytes()
    assert hashlib.sha1(b'blob '+str(len(bb_raw)).encode()+b'\0'+bb_raw).hexdigest()=='6afa4517f8fccc0dcb0463afec8d456b91b726bd'
    bb=json.loads(bb_raw);route=bb['route']
    active=[r for r in live['routes'] if r['id']==route['id']]
    if active:
        assert active==[route]
        assert [s for s in live['sources'] if s['id'] in {q['id'] for q in bb['sources']}]==bb['sources']
        for key,snapshot in expected.items():
            year=int(key.rsplit('-',1)[-1])
            assert route['id'] not in snapshot['oldRoutes']
            if year in route['valid_years']:snapshot['oldRoutes'].append(route['id'])
    else:
        assert not any(s['id'] in {q['id'] for q in bb['sources']} for s in live['sources'])
    return expected

def expected_approved_route_calendar(baseline):
    """#873 LR10: exact 1764-only delta against these historical batch snapshots.
    Artifact 16074964557, job 146757560331, shows [] -> [LR10] in each viewport.
    No LR40 exception is applied here: these batches do not sample 1690/1691.
    """
    expected=copy.deepcopy(baseline)
    keys=('desktop1780x1020-1764','touch390x844-1764')
    assert all(k in expected for k in keys), 'Missing audited 1764 snapshots'
    fixed=json.loads(subprocess.check_output(['git','show','f21ace17123b9d94864e117f8b7a69fc5d909a45:data/long-running-routes.json']))
    live=json.loads(open('data/long-running-routes.json',encoding='utf-8').read())
    original=[r for r in fixed['routes'] if r['id']=='LR10']
    actual=[r for r in live['routes'] if r['id']=='LR10']
    assert len(original)==1 and actual==original
    assert original[0]['valid_years']==[1750,1764,1769] and original[0]['publication_review']=='approved'
    for key in keys:
        assert 'LR10' not in expected[key]['oldRoutes'], (key,'unexpected old LR10')
        expected[key]['oldRoutes'].append('LR10')
        print('CALENDAR EXACT #873 LR10 ADDITION',key,flush=True)
    # LR38 is absent from these historical snapshots. Preserve all other rows,
    # ordering and eligibility; permit only its fixed observed years.
    candidate=[r for r in live['routes'] if r['id']=='LR38']
    if candidate:
        from pathlib import Path
        import hashlib
        raw=Path('.github/qa/editor128-lr38-fixed-evidence.json').read_bytes()
        assert hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()=='4a9a881749119708790fbd0cb5170ae68bf42f13'
        entry=json.loads(raw)['registry'][0]
        assert candidate==[entry['route']]
        assert [s for s in live['sources'] if s['id'] in {q['id'] for q in entry['sources']}]==entry['sources']
        for key,snapshot in expected.items():
            year=int(key.rsplit('-',1)[-1])
            assert 'LR38' not in snapshot['oldRoutes'],(key,'unexpected old LR38')
            if year in entry['route']['valid_years']:
                snapshot['oldRoutes'].append('LR38')
                print('CALENDAR EXACT #886 LR38 ADDITION',key,flush=True)
    from pathlib import Path
    import hashlib
    # #884 LR02: raw batch18/19 artifacts 16117708722 / 16118117388
    # add precisely LR02 at 1838 in both viewports; 1837 is not sampled.
    raw=Path('.github/qa/editor123-lr02-fixed-evidence.json').read_bytes()
    assert hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()=='69edb2875f6e8af6cea4dddefee41649ca7ac2aa'
    entry=json.loads(raw)
    candidate=[r for r in live['routes'] if r['id']=='LR02']
    if candidate:
        assert candidate==[entry['route']]
        assert entry['route']['valid_years']==[1837,1838] and entry['route']['publication_review']=='approved'
        assert [s for s in live['sources'] if s['id'] in {q['id'] for q in entry['sources']}]==entry['sources']
        for key,snapshot in expected.items():
            year=int(key.rsplit('-',1)[-1])
            assert 'LR02' not in snapshot['oldRoutes'],(key,'unexpected old LR02')
            if year in entry['route']['valid_years']:
                snapshot['oldRoutes'].append('LR02')
                print('CALENDAR EXACT #884 LR02 ADDITION',key,flush=True)
    raw=Path('.github/qa/editor129-lisbon-evidence.json').read_bytes()
    assert hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()=='089d144f9ac7ad59b3cd34e2493936cc56e767e7'
    entry=json.loads(raw)['registry'][0]
    candidate=[r for r in live['routes'] if r['id']=='LR38-LISBON']
    if candidate:
        assert candidate==[entry['route']]
        assert [s for s in live['sources'] if s['id'] in {q['id'] for q in entry['sources']}]==entry['sources']
        for key,snapshot in expected.items():
            year=int(key.rsplit('-',1)[-1])
            assert 'LR38-LISBON' not in snapshot['oldRoutes']
            if year in entry['route']['valid_years']:snapshot['oldRoutes'].append('LR38-LISBON')
    raw=Path('.github/qa/editor131-mauritius-evidence.json').read_bytes()
    assert hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()=='308bc8951f5677019ec46752695f6be8e7a2bd44'
    entry=json.loads(raw); mid=entry['route']['id']
    candidate=[r for r in live['routes'] if r['id']==mid]
    if candidate:
        assert candidate==[entry['route']]
        assert [s for s in live['sources'] if s['id'] in {q['id'] for q in entry['sources']}]==entry['sources']
        for key,snapshot in expected.items():
            year=int(key.rsplit('-',1)[-1])
            assert mid not in snapshot['oldRoutes'],(key,'unexpected old Mauritius route')
            if year in (1834,1843):snapshot['oldRoutes'].append(mid)
    raw=Path('.github/qa/editor132-bombay-evidence.json').read_bytes()
    assert hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()=='711f033a4f82f9f3248b1a2a90a1f9cf626c6834'
    entry=json.loads(raw); bid=entry['route']['id']
    candidate=[r for r in live['routes'] if r['id']==bid]
    if candidate:
        assert candidate==[entry['route']]
        assert [s for s in live['sources'] if s['id'] in {q['id'] for q in entry['sources']}]==entry['sources']
        for key,snapshot in expected.items():
            year=int(key.rsplit('-',1)[-1])
            assert bid not in snapshot['oldRoutes'],(key,'unexpected old Bombay route')
            if year in (1834,1843):snapshot['oldRoutes'].append(bid)
    raw=Path('.github/qa/editor134-madras-evidence.json').read_bytes()
    assert hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()=='9398bc728fa6cbc46a3aae48d0d19901f758a96d'
    entry=json.loads(raw); madid=entry['route']['id']
    candidate=[r for r in live['routes'] if r['id']==madid]
    if candidate:
        assert candidate==[entry['route']]
        assert [s for s in live['sources'] if s['id'] in {q['id'] for q in entry['sources']}]==entry['sources']
        for key,snapshot in expected.items():
            year=int(key.rsplit('-',1)[-1])
            assert madid not in snapshot['oldRoutes'],(key,'unexpected old Madras route')
            if year in (1844,1865):snapshot['oldRoutes'].append(madid)
    rio_raw=Path('.github/qa/editor136-rio-evidence.json').read_bytes()
    assert hashlib.sha1(b'blob '+str(len(rio_raw)).encode()+b'\0'+rio_raw).hexdigest()=='b213343e8d4ea9fcaaa89674a60a3dcb532ed9e9'
    rio=json.loads(rio_raw)
    for route in rio['routes']:
        candidate=[r for r in live['routes'] if r['id']==route['id']]
        if candidate:
            assert candidate==[route]
            assert [s for s in live['sources'] if s['id'] in {q['id'] for q in rio['sources']}]==rio['sources']
            for key,snapshot in expected.items():
                year=int(key.rsplit('-',1)[-1])
                assert route['id'] not in snapshot['oldRoutes']
                if year in route['valid_years']:snapshot['oldRoutes'].append(route['id'])
    nau_raw=Path('.github/qa/editor138-nauru-evidence.json').read_bytes()
    assert hashlib.sha1(b'blob '+str(len(nau_raw)).encode()+b'\0'+nau_raw).hexdigest()=='8b739cdbfd998104ff5c2d500531aa8183b32749'
    nau=json.loads(nau_raw);route=nau['route']
    candidate=[r for r in live['routes'] if r['id']==route['id']]
    if candidate:
        assert candidate==[route]
        assert [s for s in live['sources'] if s['id'] in {q['id'] for q in nau['sources']}]==nau['sources']
        for key,snapshot in expected.items():
            year=int(key.rsplit('-',1)[-1])
            assert route['id'] not in snapshot['oldRoutes']
            if year in route['valid_years']:snapshot['oldRoutes'].append(route['id'])
    ban_raw=Path('.github/qa/editor135-banaba-evidence.json').read_bytes()
    assert hashlib.sha1(b'blob '+str(len(ban_raw)).encode()+b'\0'+ban_raw).hexdigest()=='e249985bd802329acf25a0560e19c31530e78480'
    ban=json.loads(ban_raw);route=ban['route']
    candidate=[r for r in live['routes'] if r['id']==route['id']]
    if candidate:
        assert candidate==[route]
        assert [s for s in live['sources'] if s['id'] in {q['id'] for q in ban['sources']}]==ban['sources']
        for key,snapshot in expected.items():
            year=int(key.rsplit('-',1)[-1])
            assert route['id'] not in snapshot['oldRoutes']
            if year in route['valid_years']:snapshot['oldRoutes'].append(route['id'])
    south_raw=Path('.github/qa/editor138-south-phosphate-evidence.json').read_bytes()
    assert hashlib.sha1(b'blob '+str(len(south_raw)).encode()+b'\0'+south_raw).hexdigest()=='c2f83995d26433b38e996323cc04b90ca2811d80'
    south=json.loads(south_raw)
    observed=[r for r in live['routes'] if r['id'] in south['route_ids']]
    if observed:
        assert observed==south['routes']
        assert [s for s in live['sources'] if s['id'] in {q['id'] for q in south['sources']}]==south['sources']
        for route in observed:
            for key,snapshot in expected.items():
                year=int(key.rsplit('-',1)[-1])
                assert route['id'] not in snapshot['oldRoutes']
                if year in route['valid_years']:snapshot['oldRoutes'].append(route['id'])
    grenada_raw=Path('.github/qa/editor136-grenada-evidence.json').read_bytes()
    assert hashlib.sha1(b'blob '+str(len(grenada_raw)).encode()+b'\0'+grenada_raw).hexdigest()=='53a29055129e9cd922b726527652a561d0827aa4'
    grenada=json.loads(grenada_raw)
    for route in grenada['routes']:
        candidate=[r for r in live['routes'] if r['id']==route['id']]
        if candidate:
            assert candidate==[route]
            assert [s for s in live['sources'] if s['id'] in {q['id'] for q in grenada['sources']}]==grenada['sources']
            for key,snapshot in expected.items():
                year=int(key.rsplit('-',1)[-1])
                assert route['id'] not in snapshot['oldRoutes']
                if year in route['valid_years']:snapshot['oldRoutes'].append(route['id'])
    car_path=Path('.github/qa/editor139-caribbean-evidence.json')
    if car_path.exists():
        raw=car_path.read_bytes()
        assert hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()=='73f79e4978ac828903b289ae99f39b355e44f4ae'
        car=json.loads(raw);ids={r['id'] for r in car['routes']}
        active=[r for r in live['routes'] if r['id'] in ids]
        if active:
            assert active==car['routes']
            assert [s for s in live['sources'] if s['id'] in {q['id'] for q in car['sources']}]==car['sources']
            for route in active:
                for key,snapshot in expected.items():
                    year=int(key.rsplit('-',1)[-1])
                    assert route['id'] not in snapshot['oldRoutes']
                    if year in route['valid_years']:snapshot['oldRoutes'].append(route['id'])
    malaya_raw=Path('.github/qa/editor140-malaya-evidence.json').read_bytes()
    assert hashlib.sha1(b'blob '+str(len(malaya_raw)).encode()+b'\0'+malaya_raw).hexdigest()=='67098a10840aca9af3217499a2f2ca12e97e5ac1'
    malaya=json.loads(malaya_raw)
    active=[r for r in live['routes'] if r['id'] in malaya['route_ids']]
    if active:
        assert active==malaya['routes']
        assert [s for s in live['sources'] if s['id'] in {q['id'] for q in malaya['sources']}]==malaya['sources']
        for route in active:
            for key,snapshot in expected.items():
                year=int(key.rsplit('-',1)[-1])
                assert route['id'] not in snapshot['oldRoutes']
                if year in route['valid_years']:snapshot['oldRoutes'].append(route['id'])
    else:
        assert not any(s['id'] in {q['id'] for q in malaya['sources']} for s in live['sources'])
    cocoa_raw=Path('.github/qa/editor136-gold-coast-cocoa-evidence.json').read_bytes()
    assert hashlib.sha1(b'blob '+str(len(cocoa_raw)).encode()+b'\0'+cocoa_raw).hexdigest()=='bf30ae5977075e32287b4a3075c6b63ebfb807d2'
    cocoa=json.loads(cocoa_raw)
    observed=[r for r in live['routes'] if r['id'] in cocoa['route_ids']]
    if observed:
        assert observed==cocoa['routes']
        assert [s for s in live['sources'] if s['id'] in {q['id'] for q in cocoa['sources']}]==cocoa['sources']
        for route in observed:
            for key,snapshot in expected.items():
                year=int(key.rsplit('-',1)[-1])
                assert route['id'] not in snapshot['oldRoutes']
                if year in route['valid_years']:snapshot['oldRoutes'].append(route['id'])
    gambia_raw=Path('.github/qa/editor136-gambia-evidence.json').read_bytes()
    assert hashlib.sha1(b'blob '+str(len(gambia_raw)).encode()+b'\0'+gambia_raw).hexdigest()=='6917b295f240e2cb6ac9b9d2b0e9fb22d7a823e3'
    gambia=json.loads(gambia_raw)
    observed=[r for r in live['routes'] if r['id'] in gambia['route_ids']]
    if observed:
        assert observed==gambia['routes']
        assert [s for s in live['sources'] if s['id'] in {q['id'] for q in gambia['sources']}]==gambia['sources']
        for route in observed:
            for key,snapshot in expected.items():
                year=int(key.rsplit('-',1)[-1])
                assert route['id'] not in snapshot['oldRoutes']
                if year in route['valid_years']:snapshot['oldRoutes'].append(route['id'])
    else:
        assert not any(s['id'] in {q['id'] for q in gambia['sources']} for s in live['sources'])
    ceylon_raw=Path('.github/qa/editor140-ceylon-tea-evidence.json').read_bytes()
    assert hashlib.sha1(b'blob '+str(len(ceylon_raw)).encode()+b'\0'+ceylon_raw).hexdigest()=='4be6ff9f6b62655dd78bad0b6466cf7ed16ee01e'
    ceylon=json.loads(ceylon_raw)
    observed=[r for r in live['routes'] if r['id'] in ceylon['route_ids']]
    if observed:
        assert observed==ceylon['routes']
        assert [s for s in live['sources'] if s['id'] in {q['id'] for q in ceylon['sources']}]==ceylon['sources']
        for route in observed:
            for key,snapshot in expected.items():
                year=int(key.rsplit('-',1)[-1])
                assert route['id'] not in snapshot['oldRoutes']
                if year in route['valid_years']:snapshot['oldRoutes'].append(route['id'])
    else:
        assert not any(s['id'] in {q['id'] for q in ceylon['sources']} for s in live['sources'])
    from sys import path as _path
    island_raw=Path('.github/qa/editor139-ceylon-island-markets-evidence.json').read_bytes()
    assert hashlib.sha1(b'blob '+str(len(island_raw)).encode()+b'\0'+island_raw).hexdigest()=='295070d9f07809da1cb1b03b8b341c1b5cd937f3'
    island=json.loads(island_raw)
    observed=[r for r in live['routes'] if r['id'] in island['route_ids']]
    if observed:
        assert observed==island['routes']
        assert [s for s in live['sources'] if s['id'] in {q['id'] for q in island['reused_sources']}]==island['reused_sources']
        for route in observed:
            for key,snapshot in expected.items():
                year=int(key.rsplit('-',1)[-1])
                assert route['id'] not in snapshot['oldRoutes']
                if year in route['valid_years']:snapshot['oldRoutes'].append(route['id'])
    jm_raw=Path('.github/qa/editor146-jamaica-sugar-evidence.json').read_bytes()
    assert hashlib.sha1(b'blob '+str(len(jm_raw)).encode()+b'\0'+jm_raw).hexdigest()=='f00e04a08da8a5a10dbda80f40aae3fa8c0ba29c'
    jm=json.loads(jm_raw);routes=[dict(r,publication_review='approved') for r in jm['routes']]
    observed=[r for r in live['routes'] if r['id'] in {q['id'] for q in routes}]
    if observed:
        assert observed==routes
        assert [s for s in live['sources'] if s['id'] in {q['id'] for q in jm['sources']}]==jm['sources']
        for route in observed:
            for key,snapshot in expected.items():
                year=int(key.rsplit('-',1)[-1])
                assert route['id'] not in snapshot['oldRoutes']
                if year in route['valid_years']:snapshot['oldRoutes'].append(route['id'])
    else:
        assert not any(s['id'] in {q['id'] for q in jm['sources']} for s in live['sources'])
    zraw=Path('.github/qa/editor146-zanzibar-production-evidence.json').read_bytes()
    assert hashlib.sha1(b'blob '+str(len(zraw)).encode()+b'\0'+zraw).hexdigest()=='f60fc5c7b7fd4a694b265e5b26334904d1838162'
    z=json.loads(zraw);zids={r['id'] for r in z['routes']};active=[r for r in live['routes'] if r['id'] in zids]
    if active:
        assert active==z['routes']
        assert [q for q in live['sources'] if q['id'] in {s['id'] for s in z['sources']}]==z['sources']
        for route in active:
            for key,snapshot in expected.items():
                year=int(key.rsplit('-',1)[-1])
                assert route['id'] not in snapshot['oldRoutes']
                if year in route['valid_years']:snapshot['oldRoutes'].append(route['id'])
    else:
        assert not any(s['id'] in {q['id'] for q in z['sources']} for s in live['sources'])
    palm_raw=Path('.github/qa/editor145-nigeria-palm-evidence.json').read_bytes()
    assert hashlib.sha1(b'blob '+str(len(palm_raw)).encode()+b'\0'+palm_raw).hexdigest()=='7e494787f55af6377b0ba2d892ac89c4189487a3'
    palm=json.loads(palm_raw);active=[r for r in live['routes'] if r['id'] in palm['route_ids']]
    if active:
        assert active==palm['routes']
        assert [s for s in live['sources'] if s['id'] in {q['id'] for q in palm['sources']}]==palm['sources']
        for route in active:
            for key,snapshot in expected.items():
                year=int(key.rsplit('-',1)[-1])
                assert route['id'] not in snapshot['oldRoutes']
                if year in route['valid_years']:snapshot['oldRoutes'].append(route['id'])
    else:
        assert not any(s['id'] in {q['id'] for q in palm['sources']} for s in live['sources'])
    cotton_raw=Path('.github/qa/editor145-bombay-cotton-evidence.json').read_bytes()
    assert hashlib.sha1(b'blob '+str(len(cotton_raw)).encode()+b'\0'+cotton_raw).hexdigest()=='3b8679d026ec8674b61750a000664cabc3193512'
    cotton=json.loads(cotton_raw);active=[r for r in live['routes'] if r['id'] in cotton['route_ids']]
    if active:
        assert active==cotton['routes']
        assert [s for s in live['sources'] if s['id'] in {q['id'] for q in cotton['sources']}]==cotton['sources']
        for route in active:
            for key,snapshot in expected.items():
                year=int(key.rsplit('-',1)[-1])
                assert route['id'] not in snapshot['oldRoutes']
                if year in route['valid_years']:snapshot['oldRoutes'].append(route['id'])
    else:
        assert not any(s['id'] in {q['id'] for q in cotton['sources']} for s in live['sources'])
    jute_raw=Path('.github/qa/editor145-bengal-jute-evidence.json').read_bytes()
    assert hashlib.sha1(b'blob '+str(len(jute_raw)).encode()+b'\0'+jute_raw).hexdigest()=='50cb1394222fede2256b06206c3abedf523b1192'
    jute=json.loads(jute_raw);active=[r for r in live['routes'] if r['id'] in jute['route_ids']]
    if active:
        assert active==jute['routes']
        assert [s for s in live['sources'] if s['id'] in {q['id'] for q in jute['sources']}]==jute['sources']
        for route in active:
            for key,snapshot in expected.items():
                year=int(key.rsplit('-',1)[-1])
                assert route['id'] not in snapshot['oldRoutes']
                if year in route['valid_years']:snapshot['oldRoutes'].append(route['id'])
    else:
        assert not any(s['id'] in {q['id'] for q in jute['sources']} for s in live['sources'])
    hbc_raw=Path('.github/qa/editor147-hbc-fur-evidence.json').read_bytes()
    assert hashlib.sha1(b'blob '+str(len(hbc_raw)).encode()+b'\0'+hbc_raw).hexdigest()=='f97cdb1558c73e72394051f21fb17ffce4013548'
    hbc=json.loads(hbc_raw);active=[r for r in live['routes'] if r['id'] in hbc['route_ids']]
    if active:
        assert active==hbc['routes']
        assert [s for s in live['sources'] if s['id'] in {q['id'] for q in hbc['sources']}]==hbc['sources']
        for route in active:
            for key,snapshot in expected.items():
                year=int(key.rsplit('-',1)[-1])
                assert route['id'] not in snapshot['oldRoutes']
                if year in route['valid_years']:snapshot['oldRoutes'].append(route['id'])
    else:
        assert not any(s['id'] in {q['id'] for q in hbc['sources']} for s in live['sources'])
    ryan_path=Path('.github/qa/editor128-ryan-markets-evidence.json')
    if ryan_path.exists():
        ryan_raw=ryan_path.read_bytes()
        assert hashlib.sha1(b'blob '+str(len(ryan_raw)).encode()+b'\0'+ryan_raw).hexdigest()=='f1275957dbb19904e618ec5049473441883c1bc0'
        ryan=json.loads(ryan_raw);active=[r for r in live['routes'] if r['id'] in ryan['route_ids']]
        if active:
            assert active==ryan['routes']
            assert [s for s in live['sources'] if s['id'] in {q['id'] for q in ryan['sources']}]==ryan['sources']
            for route in active:
                for key,snapshot in expected.items():
                    year=int(key.rsplit('-',1)[-1])
                    assert route['id'] not in snapshot['oldRoutes']
                    if year in route['valid_years']:snapshot['oldRoutes'].append(route['id'])
        else:
            assert not any(s['id'] in {q['id'] for q in ryan['sources']} for s in live['sources'])
    burma_path=Path('.github/qa/editor128-burma-rice-evidence.json')
    if burma_path.exists():
        burma_raw=burma_path.read_bytes()
        assert hashlib.sha1(b'blob '+str(len(burma_raw)).encode()+b'\0'+burma_raw).hexdigest()=='733df4b64370af4ba920f6f598a8bd8b2623eaa9'
        burma=json.loads(burma_raw);active=[r for r in live['routes'] if r['id'] in burma['route_ids']]
        if active:
            assert active==burma['routes']
            assert [s for s in live['sources'] if s['id'] in {q['id'] for q in burma['sources']}]==burma['sources']
            for route in active:
                for key,snapshot in expected.items():
                    year=int(key.rsplit('-',1)[-1])
                    assert route['id'] not in snapshot['oldRoutes']
                    if year in route['valid_years']:snapshot['oldRoutes'].append(route['id'])
        else:
            assert not any(s['id'] in {q['id'] for q in burma['sources']} for s in live['sources'])
    second_path=Path('.github/qa/editor128-burma-rice-second-evidence.json')
    if second_path.exists():
        second_raw=second_path.read_bytes()
        assert hashlib.sha1(b'blob '+str(len(second_raw)).encode()+b'\0'+second_raw).hexdigest()=='4e8637f8f845d86c5c300828230f76a0b8e8056f'
        second=json.loads(second_raw);active=[r for r in live['routes'] if r['id'] in second['route_ids']]
        if active:
            assert active==second['routes']
            assert [s for s in live['sources'] if s['id'] in {q['id'] for q in second['sources']}]==second['sources']
            for route in active:
                for key,snapshot in expected.items():
                    year=int(key.rsplit('-',1)[-1])
                    assert route['id'] not in snapshot['oldRoutes']
                    if year in route['valid_years']:snapshot['oldRoutes'].append(route['id'])
        else:
            assert not any(s['id'] in {q['id'] for q in second['sources']} for s in live['sources'])
    sugar_raw=Path('.github/qa/editor143-canada-sugar-evidence.json').read_bytes()
    assert hashlib.sha1(b'blob '+str(len(sugar_raw)).encode()+b'\0'+sugar_raw).hexdigest()=='e80e061d284c4daf3b389df7d1c08b9ce20f9a68'
    sugar=json.loads(sugar_raw);active=[r for r in live['routes'] if r['id'] in sugar['route_ids']]
    if active:
        assert active==sugar['routes']
        assert [s for s in live['sources'] if s['id'] in {q['id'] for q in sugar['sources']}]==sugar['sources']
        for route in active:
            for key,snapshot in expected.items():
                year=int(key.rsplit('-',1)[-1])
                assert route['id'] not in snapshot['oldRoutes']
                if year in route['valid_years']:snapshot['oldRoutes'].append(route['id'])
    else:
        assert not any(s['id'] in {q['id'] for q in sugar['sources']} for s in live['sources'])
    upstream_raw=Path('.github/qa/editor143-malaya-upstream-evidence.json').read_bytes()
    assert hashlib.sha1(b'blob '+str(len(upstream_raw)).encode()+b'\0'+upstream_raw).hexdigest()=='2e7de4485eee1f0f294982038280220aa4126fde'
    upstream=json.loads(upstream_raw);active=[r for r in live['routes'] if r['id'] in upstream['route_ids']]
    if active:
        assert active==upstream['routes']
        assert [s for s in live['sources'] if s['id'] in {q['id'] for q in upstream['sources']}]==upstream['sources']
        for route in active:
            for key,snapshot in expected.items():
                year=int(key.rsplit('-',1)[-1])
                assert route['id'] not in snapshot['oldRoutes']
                if year in route['valid_years']:snapshot['oldRoutes'].append(route['id'])
    else:
        assert not any(s['id'] in {q['id'] for q in upstream['sources']} for s in live['sources'])
    three_raw=Path('.github/qa/editor143-malaya-three-upstream-evidence.json').read_bytes()
    assert hashlib.sha1(b'blob '+str(len(three_raw)).encode()+b'\0'+three_raw).hexdigest()=='cd1041fd1a402d527f1cb46f8447e78e3da988bd'
    three=json.loads(three_raw);active=[r for r in live['routes'] if r['id'] in three['route_ids']]
    if active:
        assert active==three['routes']
        assert [s for s in live['sources'] if s['id'] in {q['id'] for q in three['sources']}]==three['sources']
        for route in active:
            for key,snapshot in expected.items():
                year=int(key.rsplit('-',1)[-1])
                assert route['id'] not in snapshot['oldRoutes']
                if year in route['valid_years']:snapshot['oldRoutes'].append(route['id'])
    else:
        assert not any(s['id'] in {q['id'] for q in three['sources']} for s in live['sources'])
    au_raw=Path('.github/qa/editor138-australia-phosphate-evidence.json').read_bytes()
    assert hashlib.sha1(b'blob '+str(len(au_raw)).encode()+b'\0'+au_raw).hexdigest()=='5a1e431c8580be74dae1ad1bd96266105b1c92e4'
    au=json.loads(au_raw);active=[r for r in live['routes'] if r['id'] in au['route_ids']]
    if active:
        assert active==au['routes']
        assert [s for s in live['sources'] if s['id'] in {q['id'] for q in au['sources']}]==au['sources']
        for route in active:
            for key,snapshot in expected.items():
                year=int(key.rsplit('-',1)[-1])
                assert route['id'] not in snapshot['oldRoutes']
                if year in route['valid_years']:snapshot['oldRoutes'].append(route['id'])
    else:
        assert not any(s['id'] in {q['id'] for q in au['sources']} for s in live['sources'])
    ne_raw=Path('.github/qa/editor139-new-england-caribbean-evidence.json').read_bytes()
    assert hashlib.sha1(b'blob '+str(len(ne_raw)).encode()+b'\0'+ne_raw).hexdigest()=='05a7d4610e845134a7fd5cd65f10f65301fc3d6c'
    ne=json.loads(ne_raw);active=[r for r in live['routes'] if r['id'] in ne['route_ids']]
    if active:
        assert active==ne['routes']
        assert [s for s in live['sources'] if s['id'] in {q['id'] for q in ne['sources']}]==ne['sources']
        for route in active:
            for key,snapshot in expected.items():
                year=int(key.rsplit('-',1)[-1])
                assert route['id'] not in snapshot['oldRoutes']
                if year in route['valid_years']:snapshot['oldRoutes'].append(route['id'])
    else:
        assert not any(s['id'] in {q['id'] for q in ne['sources']} for s in live['sources'])
    ind_raw=Path('.github/qa/editor125-lr26-evidence.json').read_bytes()
    assert hashlib.sha1(b'blob '+str(len(ind_raw)).encode()+b'\0'+ind_raw).hexdigest()=='c1fe15240537cf9c2cfc92a6f7e53f6f258eb964'
    ind=json.loads(ind_raw);active=[r for r in live['routes'] if r['id'] in ind['route_ids']]
    if active:
        assert active==ind['routes']
        assert [s for s in live['sources'] if s['id'] in {q['id'] for q in ind['sources']}]==ind['sources']
        for route in active:
            for key,snapshot in expected.items():
                year=int(key.rsplit('-',1)[-1])
                assert route['id'] not in snapshot['oldRoutes']
                if year in route['valid_years']:snapshot['oldRoutes'].append(route['id'])
    else:
        assert not any(s['id'] in {q['id'] for q in ind['sources']} for s in live['sources'])
    tin_raw=Path('.github/qa/editor138-straits-tin-evidence.json').read_bytes()
    assert hashlib.sha1(b'blob '+str(len(tin_raw)).encode()+b'\0'+tin_raw).hexdigest()=='19c78d444ac1aeeddfbf644cd8ad5cbb7003e7cb'
    tin=json.loads(tin_raw);active=[r for r in live['routes'] if r['id'] in tin['route_ids']]
    if active:
        assert active==tin['routes']
        assert [s for s in live['sources'] if s['id'] in {q['id'] for q in tin['sources']}]==tin['sources']
        for route in active:
            for key,snapshot in expected.items():
                year=int(key.rsplit('-',1)[-1])
                assert route['id'] not in snapshot['oldRoutes']
                if year in route['valid_years']:snapshot['oldRoutes'].append(route['id'])
    else:
        assert not any(s['id'] in {q['id'] for q in tin['sources']} for s in live['sources'])
    palm2_raw=Path('.github/qa/editor142-sierra-palm-kernels-evidence.json').read_bytes()
    assert hashlib.sha1(b'blob '+str(len(palm2_raw)).encode()+b'\0'+palm2_raw).hexdigest()=='1b96265c862e7f807494574fd5c836cdc39ab202'
    palm2=json.loads(palm2_raw);active=[r for r in live['routes'] if r['id'] in palm2['route_ids']]
    if active:
        assert active==palm2['routes']
        assert [s for s in live['sources'] if s['id'] in {q['id'] for q in palm2['sources']}]==palm2['sources']
        for route in active:
            for key,snapshot in expected.items():
                year=int(key.rsplit('-',1)[-1])
                assert route['id'] not in snapshot['oldRoutes']
                if year in route['valid_years']:snapshot['oldRoutes'].append(route['id'])
    else:
        assert not any(s['id'] in {q['id'] for q in palm2['sources']} for s in live['sources'])
    return expected
