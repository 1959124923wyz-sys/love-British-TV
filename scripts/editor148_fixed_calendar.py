"""Fixed #915 publication catalog: exact ordered, year-scoped route increments only."""
import copy,hashlib,json,subprocess
from pathlib import Path
from functools import lru_cache

PIN='575dd5a145ef28ddde756ed7234847a946cd63d8'
BLOB='b39770bb6c49cfe5999a7d7e71f003d05311c2da'
FILE='data/long-running-routes.json'
NATAL=('LR04-MADRAS','LR04-CALCUTTA')

@lru_cache(None)
def fixed_routes():
    raw=subprocess.check_output(['git','show',PIN+':'+FILE])
    assert hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==BLOB
    pinned=json.loads(raw)
    live=json.loads(Path(FILE).read_text(encoding='utf-8'))
    ids={r['id'] for r in pinned['routes']}
    assert len(ids)==len(pinned['routes'])==76
    assert all(r['publication_review']=='approved' for r in pinned['routes'])
    assert [r for r in live['routes'] if r['id'] in ids]==pinned['routes'], 'Fixed published route payloads and order'
    sources={q['id'] for q in pinned['sources']}
    assert [q for q in live['sources'] if q['id'] in sources]==pinned['sources'], 'Fixed published source payloads and order'
    fixture=Path('.github/qa/editor128-burma-rice-second-evidence.json').read_bytes()
    assert hashlib.sha1(b'blob '+str(len(fixture)).encode()+b'\0'+fixture).hexdigest()=='c18dfe3da064c8c081444ca9f11ab736caa6f27a'
    f=json.loads(fixture)
    assert live['routes']==pinned['routes']+f['routes']
    assert live['sources']==pinned['sources']+f['sources']
    return pinned['routes']+f['routes']

def complete_calendar(baseline,previous,raw_candidate,remove_natal=False):
    """Retain all previously checked expectations; add only independently pinned route IDs.
    The candidate is used solely for assertions, never to construct expected data.
    """
    routes=fixed_routes()
    ids={r['id'] for r in routes}
    assert set(baseline)==set(previous)==set(raw_candidate), 'Every original device/year snapshot required'
    result=copy.deepcopy(previous)
    for key,original in baseline.items():
        year=int(key.rsplit('-',1)[-1])
        before=original['oldRoutes']
        assert not ids.intersection(before), (key,'historical baseline unexpectedly has a long-running route')
        published=[r['id'] for r in routes if year in r['valid_years']]
        # All raw long-route IDs and their order are independently fixed, including the
        # two Natal routes the original batch comparison separately verifies/removes.
        assert [r for r in raw_candidate[key]['oldRoutes'] if r in ids]==published,(key,'exact approved raw route order',published)
        omitted=set(NATAL) if remove_natal and year==1860 else set()
        additions=[r for r in published if r not in omitted]
        old_expected=previous[key]['oldRoutes']
        assert old_expected[:len(before)]==before,(key,'original route sequence changed')
        old_additions=old_expected[len(before):]
        assert len(old_additions)==len(set(old_additions)) and set(old_additions)<=set(additions),(key,'old verified increments must all remain exact',old_additions,additions)
        # Prior helper enumerated individual approvals; their relative order must also
        # match the published catalog, not the candidate. No other IDs are admitted.
        assert old_additions==[r for r in additions if r in old_additions],(key,'old approved addition order',old_additions,additions)
        result[key]['oldRoutes']=before+additions
        if additions:
            print('CALENDAR EXACT FIXED PUBLICATION',key,additions,flush=True)
    return result
