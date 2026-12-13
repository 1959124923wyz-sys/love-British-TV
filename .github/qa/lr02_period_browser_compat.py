"""Strict QA-only inverse for the approved LR02 increment, not a browser mock."""
import copy,sys
from pathlib import Path
from functools import lru_cache
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'scripts'))
from editor149_lr02_period_expectations import fixture,restore_catalog,verify_live,verify_public_row,formal_catalog

@lru_cache(None)
def candidate():
    return verify_live()

def restore_public_rows(rows):
    # Check the complete production catalog independently before restoring the
    # sole changed audit row. All other objects and their relative order remain.
    candidate()
    verify_public_row(rows)
    f=fixture()
    original={'year':1837,'mode':'rolling4','route':f['original_route']}
    ordered=[r['id'] for r in formal_catalog()['routes']]
    rank={rid:i for i,rid in enumerate(ordered)}
    result=[copy.deepcopy(x) for x in rows if x['route']['id']!='LR02']
    for i,x in enumerate(result):
        if x['mode']!='rolling4' or x['year']>1837 or (x['year']==1837 and rank.get(x['route']['id'],-1)>rank['LR02']):
            result.insert(i,original);break
    else:result.append(original)
    assert len(result)==len(rows)
    return result

def visible_candidate(r,y):
    if r['id']=='LR02':
        f=fixture()
        assert r in (f['original_route'],f['incremented_route'])
        candidate()
        return 1831<=y<=1838
    return y in r['valid_years']
