"""Exact ten-route candidate. Keep public anchor order distinct from active calendar order."""
from caribbean_browser_expectations import checked_routes as car_routes, checked_public_rows as car_rows
from malaya_browser_expectations import checked_routes as malaya_routes, checked_public_rows as malaya_rows
from gold_coast_cocoa_browser_expectations import checked_routes as cocoa_routes, checked_public_rows as cocoa_rows
from gambia_browser_expectations import checked_routes as gambia_routes, checked_public_rows as gambia_rows
from ceylon_tea_browser_expectations import checked_routes as ceylon_routes, checked_public_rows as ceylon_rows
from barbados_sugar_browser_expectations import checked_routes as bb_routes, checked_public_rows as bb_rows
def checked_routes(catalog):
    expected=car_routes(catalog)+malaya_routes(catalog)+cocoa_routes(catalog)+gambia_routes(catalog)+ceylon_routes(catalog)+__import__('ceylon_island_markets_browser_expectations').checked_routes(catalog)+bb_routes(catalog)
    ids={r['id'] for r in expected}
    assert [r for r in catalog['routes'] if r['id'] in ids]==expected
    return expected
def checked_public_rows(rows,catalog):
    routes=checked_routes(catalog)
    ids=car_rows(rows,catalog)|malaya_rows(rows,catalog)|cocoa_rows(rows,catalog)|gambia_rows(rows,catalog)|ceylon_rows(rows,catalog)|bb_rows(rows,catalog)
    assert ids=={r['id'] for r in routes}
    expected=[{'year':r['year'],'mode':'rolling4','route':r} for r in sorted(routes,key=lambda r:r['year'])]
    assert [x for x in rows if x['route']['id'] in ids]==expected
    return ids
