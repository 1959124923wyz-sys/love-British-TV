"""Validate the exact Editor139 increment before excluding it from older baselines."""
import json,hashlib,copy
from pathlib import Path
raw=Path('.github/qa/editor139-caribbean-evidence.json').read_bytes()
assert hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()=='73f79e4978ac828903b289ae99f39b355e44f4ae'
f=json.loads(raw);ids={r['id'] for r in f['routes']}
def checked_routes(catalog):
    routes=[r for r in catalog['routes'] if r['id'] in ids]
    sources=[s for s in catalog['sources'] if s['id'] in {q['id'] for q in f['sources']}]
    if not routes:
        assert not sources
        return []
    assert routes==f['routes']
    assert sources==f['sources']
    return routes
def checked_public_rows(rows,catalog):
    routes=checked_routes(catalog)
    actual=[x for x in rows if x['route']['id'] in ids]
    # routeAuditCatalog visits rolling4 first, then ascending years. Python's
    # stable sort keeps the frozen catalog order for ties (both 1845 routes).
    assert all(r['year']==min(r['valid_years']) for r in routes)
    expected=[{'year':r['year'],'mode':'rolling4','route':r} for r in sorted(routes,key=lambda r:r['year'])]
    summary=lambda seq:[(x['route']['id'],x['year'],x['mode']) for x in seq]
    assert actual==expected,('Editor139 exact public rows',summary(actual),summary(expected),[x['route']['id'] for x in actual if x['route'] not in routes])
    return {r['id'] for r in routes}

def check_negative_controls(rows,catalog):
    """Real browser rows must reject wrong dates, mode, order, missing/duplicate and altered data."""
    assert checked_public_rows(rows,catalog)==ids
    positions=[i for i,x in enumerate(rows) if x['route']['id'] in ids]
    assert len(positions)==4
    assert [rows[i]['route']['id'] for i in positions]==[
        'LR139-CALCUTTA-GUIANA','LR139-CALCUTTA-TRINIDAD',
        'LR139-MADRAS-GUIANA','LR139-MADRAS-TRINIDAD']
    i,j,k,_=positions
    def swap(x,a,b):
        x[a],x[b]=x[b],x[a]
    def rejected(fn):
        try:
            fn()
        except AssertionError:
            return
        raise AssertionError('negative control unexpectedly accepted')
    for mutate in (
        lambda x:x[i].update(year=1845),
        lambda x:x[i].update(mode='year'),
        lambda x:swap(x,i,j),
        lambda x:swap(x,j,k),
        lambda x:x.pop(i),
        lambda x:x.insert(i,copy.deepcopy(x[i])),
        lambda x:x[i]['route']['valid_years'].append(1847),
        lambda x:x[i]['route']['segments'][0][1].__setitem__(0,0),
    ):
        bad=copy.deepcopy(rows);mutate(bad)
        rejected(lambda:checked_public_rows(bad,catalog))
    for field,ident in (('routes',f['routes'][0]['id']),('sources',f['sources'][0]['id'])):
        bad=copy.deepcopy(catalog)
        next(x for x in bad[field] if x['id']==ident)['note']='UNREVIEWED'
        rejected(lambda:checked_public_rows(rows,bad))
    print('PASS 10 exact public-row negative controls (including equal-year tie order)',flush=True)
