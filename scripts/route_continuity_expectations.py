"""Independent expected coordinates, not computed by the production renderer."""
import json
from pathlib import Path
FIXTURE=json.loads((Path(__file__).resolve().parents[1]/'docs/research/ROUTE_CONTINUITY_GEOMETRY_20261207.json').read_text(encoding='utf-8'))['fixture']
def expected_display_geometry(route, mode):
    raw=route.get('segments') or route['coords']
    e=FIXTURE.get(route['id'])
    if mode=='candidate' and e and raw==e['before'] and route['source_ids']==e['source_ids']:
        return e['after']
    return raw
