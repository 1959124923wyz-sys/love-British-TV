"""Fixed #915 publication catalog: exact ordered, year-scoped route increments only."""
import copy,hashlib,json,subprocess
from pathlib import Path
from functools import lru_cache
from editor149_lr02_period_expectations import verify_live,restore_catalog,formal_catalog,fixture as period_fixture,expected_visible

PIN='575dd5a145ef28ddde756ed7234847a946cd63d8'
BLOB='b39770bb6c49cfe5999a7d7e71f003d05311c2da'
FILE='data/long-running-routes.json'
NATAL=('LR04-MADRAS','LR04-CALCUTTA')

@lru_cache(None)
def fixed_routes():
    raw=subprocess.check_output(['git','show',PIN+':'+FILE])
    assert hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==BLOB
    pinned=json.loads(raw)
    actual=verify_live()
    live=restore_catalog(actual)
    assert live==formal_catalog()
    ids={r['id'] for r in pinned['routes']}
    assert len(ids)==len(pinned['routes'])==76
    assert all(r['publication_review']=='approved' for r in pinned['routes'])
    assert [r for r in live['routes'] if r['id'] in ids]==pinned['routes'], 'Fixed published route payloads and order'
    sources={q['id'] for q in pinned['sources']}
    assert [q for q in live['sources'] if q['id'] in sources]==pinned['sources'], 'Fixed published source payloads and order'
    fixture=Path('.github/qa/editor128-burma-rice-second-evidence.json').read_bytes()
    assert hashlib.sha1(b'blob '+str(len(fixture)).encode()+b'\0'+fixture).hexdigest()=='4e8637f8f845d86c5c300828230f76a0b8e8056f'
    f=json.loads(fixture)
    old_routes=pinned['routes']+f['routes']; old_sources=pinned['sources']+f['sources']
    route_ids={r['id'] for r in old_routes}; source_ids={q['id'] for q in old_sources}
    assert [r for r in live['routes'] if r['id'] in route_ids]==old_routes
    assert [q for q in live['sources'] if q['id'] in source_ids]==old_sources
    # Preserve the original 78 exact records; later formal approvals are pinned
    # independently to the pre-relay catalog, never inferred from the candidate.
    expected=copy.deepcopy(formal_catalog()['routes'])
    i=next(i for i,r in enumerate(expected) if r['id']=='LR02')
    assert expected[i]==period_fixture()['original_route']
    expected[i]=period_fixture()['incremented_route']
    assert actual['routes']==expected
    return expected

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
        published=[r['id'] for r in routes if expected_visible(r,year)]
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
