"""Shared, finite historical-fact migration. The baseline remains unchanged."""
import ast, json
from pathlib import Path
CONFIG=json.loads(Path(__file__).with_suffix('.json').read_text(encoding='utf-8'))
REMOVED=set(CONFIG['removed'])
REPLACEMENTS=CONFIG['replacements']
ROUTE_REPLACEMENTS={(a,b):c for a,b,c in CONFIG['route_replacements']}
NO_BOILERPLATE_STOP=set(CONFIG['no_boilerplate_stop'])

def public_facts(rid, facts):
    result=[ROUTE_REPLACEMENTS.get((rid,f),REPLACEMENTS.get(f,f))
            for f in facts if f not in REMOVED and not (f=='经停' and rid in NO_BOILERPLATE_STOP)]
    result=list(dict.fromkeys(result+CONFIG['extra'].get(rid,[])))
    assert result,(rid,'empty historical fact expectation')
    return result

def assert_public_route_copy(text):
    for forbidden in CONFIG['forbidden']:
        assert forbidden not in text,('reader boilerplate',forbidden,text[:1200])

def all_case_expectations():
    out={}
    files=sorted(Path(__file__).parent.glob('browser_historical_routes_batch*.py'))
    assert len(files)>=19, 'historical route case corpus is missing'
    for path in files:
        tree=ast.parse(path.read_text(encoding='utf-8'))
        node=next(n for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='CASES' for t in n.targets))
        for year,rid,coords,events,story,facts,url in ast.literal_eval(node.value):
            row=out.setdefault(rid,{'facts':set(),'urls':set()})
            row['facts'].update(public_facts(rid,facts))
            if url:row['urls'].add(url)
    for rid,facts in CONFIG['extra'].items():
        out.setdefault(rid,{'facts':set(),'urls':set()})['facts'].update(facts)
    return out
