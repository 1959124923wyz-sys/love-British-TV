#!/usr/bin/env python3
"""Isolated A/B experiment; no changes to the release gate."""
import ast, hashlib, importlib.metadata, json, os, platform, shutil, subprocess, sys, time
from pathlib import Path
from collections import Counter

BASE = '05b914d2886c803e1edd69a5a50ff78b007ee966'
DEVICES = ('desktop1780x1020', 'touch390x844')
COUNT = 235
ROOT = Path.cwd()
SOURCE = ROOT / 'scripts/browser_public_route_release_gate.py'
STATIC = ROOT / 'browser-smoke-results'
FILES = ('public-route-pointer-results.json', 'public-route-evidence-results.json',
         'public-route-reader-copy-results.json')
INPUTS = ('public-route-inventory-input.json', 'public-route-release-report.json',
          'public-route-legacy-exceptions.json')
SELF = Path(__file__).resolve()

def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def dump(p, data):
    p.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf8')

def read(p):
    assert p.is_file() and p.stat().st_size, ('missing evidence', str(p))
    return json.loads(p.read_text(encoding='utf8'))

def worker(device, out):
    start = time.monotonic()
    out.mkdir(parents=True, exist_ok=True)
    # Execute the exact module AST except its final top-level serial launcher.
    # All original functions, constants, inputs, assertions and browser options are retained.
    source = SOURCE.read_text(encoding='utf8')
    tree = ast.parse(source, filename=str(SOURCE))
    expected = ast.parse("""with sync_playwright() as pw:
    browser=pw.chromium.launch(headless=True,args=['--no-sandbox','--disable-dev-shm-usage'])
    try:run(browser,False);run(browser,True)
    finally:browser.close()
""").body[0]
    assert ast.dump(tree.body[-1]) == ast.dump(expected), 'unexpected upstream launcher'
    tree.body.pop()
    sys.path.insert(0, str(SOURCE.parent))
    ns = {'__name__': '__route_gate_experiment__', '__file__': str(SOURCE)}
    exec(compile(tree, str(SOURCE), 'exec'), ns)
    ns['OUT'] = out
    try:
        with ns['sync_playwright']() as pw:
            browser = pw.chromium.launch(headless=True,args=['--no-sandbox','--disable-dev-shm-usage'])
            try: ns['run'](browser, device == DEVICES[1])
            finally: browser.close()
    finally:
        dump(out/'worker-time.json', {'device': device, 'seconds':time.monotonic()-start})

def run_logged(cmd, log):
    start = time.monotonic()
    with log.open('wb') as f:
        result = subprocess.run(cmd, stdout=f, stderr=subprocess.STDOUT)
    return {'seconds':time.monotonic()-start, 'returncode':result.returncode}

def copy_serial(out):
    for p in STATIC.glob('public-route-*'):
        if p.name not in INPUTS:
            shutil.copy2(p,out/p.name)

def load_mode(directory, device, serial):
    catalog = read(directory/f'public-route-{device}-catalog.json')
    assert len(catalog) == COUNT
    assert len({e['key'] for e in catalog}) == COUNT
    ids = [e['route']['id'] for e in catalog]
    assert len(set(ids)) == COUNT, ('duplicate public route ID', device)
    rows = [[r for r in read(directory/name) if r['device']==device] for name in FILES]
    if not serial:
        for name, rr in zip(FILES, rows): assert read(directory/name)==rr, ('foreign device', name)
    pointer, evidence, copy = rows
    assert len(pointer)==COUNT and {r['id'] for r in pointer}==set(ids)
    assert len({r['id'] for r in pointer})==COUNT
    byid={e['route']['id']:e for e in catalog}
    for row in pointer:
        assert row['year']==byid[row['id']]['year'] and row['mode']==byid[row['id']]['mode']
        assert row['parts']>=1 and row['checked_edges']>=1
        click=row['clicked']
        assert isinstance(click,dict) and all(type(click[k]) in (int,float) for k in ('x','y','zoom'))
    assert set(ids)<={r['route'] for r in evidence}
    assert set(ids)<={r['route'] for r in copy if r['view']=='archive' and r['rows']>0}
    assert not any(r['violations'] for r in copy)
    if device==DEVICES[0]: assert set(ids)<={r['route'] for r in copy if r['view']=='hover' and r['rows']>0}
    assert {r['route'] for r in copy if r['view']=='legend' and r['rows']>0}=={'legend','legend-expanded'}
    shot=directory/f'public-route-{device}-legend.png'
    assert shot.is_file() and shot.stat().st_size>0
    assert not (directory/f'public-route-{device}-failure.png').exists()
    return catalog, pointer, evidence, copy

def lines(log,device):
    raw=log.read_text(encoding='utf8')
    assert 'FAILED PUBLIC ROUTE' not in raw and 'Traceback (most recent call last)' not in raw
    prefixes=('NEGATIVE_BLOCKED ','PUBLIC_CATALOG ','PUBLIC_ROUTE_YEAR_BOUNDARY ',
              'PUBLIC_ROUTE_OVERLAP_YEAR ','PUBLIC_ROUTE_SHARED_POINTER ',
              'PUBLIC_ROUTE_REAL_POINTER ','PASS PUBLIC ROUTES ')
    selected=[x for x in raw.splitlines() if x.startswith(prefixes) and device in x]
    expected={'NEGATIVE_BLOCKED ':2,'PUBLIC_CATALOG ':1,'PUBLIC_ROUTE_YEAR_BOUNDARY ':10,
              'PUBLIC_ROUTE_OVERLAP_YEAR ':4,'PUBLIC_ROUTE_SHARED_POINTER ':4,
              'PUBLIC_ROUTE_REAL_POINTER ':COUNT,'PASS PUBLIC ROUTES ':1}
    for prefix,n in expected.items(): assert sum(x.startswith(prefix) for x in selected)==n,(device,prefix,n)
    # Shared-stroke click pixel is captured in original logs and pointer JSON;
    # it may move under a different browser process. Compare the identity and
    # shared/top semantics separately, rather than demanding identical pixels.
    return [x.split(' {',1)[0] if x.startswith('PUBLIC_ROUTE_SHARED_POINTER ') else x for x in selected]

def compare(out):
    report={}
    for dev in DEVICES:
        s=load_mode(out/'serial',dev,True)
        p=load_mode(out/'parallel'/dev,dev,False)
        assert s[0]==p[0], ('catalog rows differ',dev)
        def semantic(rows):
            return [{**r,'clicked':{k:v for k,v in r['clicked'].items() if k not in ('x','y','zoom')}} for r in rows]
        assert semantic(s[1])==semantic(p[1]), ('route geometry/real pointer evidence differs',dev)
        assert s[2]==p[2], ('per-route historical/source evidence differs',dev)
        assert s[3]==p[3], ('per-route reader copy evidence differs',dev)
        assert lines(out/'serial'/'browser.log',dev)==lines(out/'parallel'/dev/'browser.log',dev),('boundary/negative/pointer log differs',dev)
        report[dev]={'catalog_rows':len(s[0]),'pointer_rows':len(s[1]),'evidence_rows':len(s[2]),
            'copy_rows':len(s[3]),'negative_controls':2,'boundary_checks':10,'overlap_boundary_checks':4,
            'shared_pointer_checks':4,'pixel_or_zoom_differences':[a['id'] for a,b in zip(s[1],p[1]) if a['clicked']!=b['clicked']],
            'per_route_equivalent':True}
    assert read(out/'serial'/f'public-route-{DEVICES[0]}-catalog.json')==read(out/'serial'/f'public-route-{DEVICES[1]}-catalog.json')
    return report

def main(out):
    out.mkdir(parents=True,exist_ok=True)
    assert subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()==BASE
    assert importlib.metadata.version('playwright')=='1.51.0'
    subprocess.run(['git','diff','--exit-code'],check=True)
    assert all((STATIC/x).is_file() for x in INPUTS)
    hashes={x:digest(STATIC/x) for x in INPUTS}
    for x in INPUTS:shutil.copy2(STATIC/x,out/x)
    # Keep the entire original static audit, including its negative controls, once.
    staticlog=(out/'static-audit.log').read_text(encoding='utf8')
    for token in ('unannotated_gap','unannotated_seam','land_overlap'):
        assert 'NEGATIVE_BLOCKED '+token in staticlog
    assert staticlog.count('NEGATIVE_BLOCKED ')==4
    assert 'POSITIVE_CONTROL annotated gap remains separate and water-only' in staticlog
    assert 'NEW_ANOMALIES 0' in staticlog
    meta={'base':BASE,'playwright':importlib.metadata.version('playwright'),'python':sys.version,
          'platform':platform.platform(),'logical_cpu':os.cpu_count(),'source_sha256':digest(SOURCE),
          'static_sha256':hashes}
    dump(out/'environment.json',meta)
    serial=out/'serial';serial.mkdir()
    # Serial baseline is the unmodified production script, literally.
    sr=run_logged([sys.executable,'-u',str(SOURCE)],serial/'browser.log')
    copy_serial(serial)
    print('SERIAL',sr,flush=True)
    parallel=out/'parallel';parallel.mkdir()
    children=[];start=time.monotonic()
    try:
        for dev in DEVICES:
            d=parallel/dev;d.mkdir()
            f=(d/'browser.log').open('wb')
            try: child=subprocess.Popen([sys.executable,'-u',str(SELF),'worker',dev,str(d)],stdout=f,stderr=subprocess.STDOUT)
            finally:f.close()
            children.append((dev,child))
        codes={dev:child.wait() for dev,child in children}
    finally:
        for dev,child in children:
            if child.poll() is None: child.kill();child.wait()
    pr={'seconds':time.monotonic()-start,'returncodes':codes}
    print('PARALLEL',pr,flush=True)
    results={'serial':sr,'parallel':pr,'equivalent':False}
    dump(out/'comparison.json',results)
    try:
        assert sr['returncode']==0 and all(v==0 for v in codes.values()),'browser process failed'
        assert hashes=={x:digest(STATIC/x) for x in INPUTS},'static inputs mutated'
        assert digest(SOURCE)==meta['source_sha256']
        subprocess.run(['git','diff','--exit-code'],check=True)
        results['devices']=compare(out)
        results['parallel_worker_times']={d:read(parallel/d/'worker-time.json') for d in DEVICES}
        results['speedup']=sr['seconds']/pr['seconds']
        results['wall_time_reduction_pct']=100*(1-pr['seconds']/sr['seconds'])
        results['equivalent']=True
        print('PASS FULL SCALE EQUIVALENCE',json.dumps(results,ensure_ascii=False),flush=True)
    except BaseException as e:
        results['error']=repr(e)
        raise
    finally:dump(out/'comparison.json',results)

if __name__=='__main__':
    if sys.argv[1]=='worker':worker(sys.argv[2],Path(sys.argv[3]))
    else:main(Path(sys.argv[1]).resolve())
