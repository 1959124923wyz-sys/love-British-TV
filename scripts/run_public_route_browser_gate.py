#!/usr/bin/env python3
"""Fail-closed scheduling only; each child runs the unchanged public route gate."""
import argparse
import hashlib
import json
import math
import shutil
import subprocess
import sys
import time
from collections import defaultdict
from pathlib import Path

DEVICES=('desktop1780x1020','touch390x844')
FLAGS=('desktop','touch')
ROOT=Path('browser-smoke-results')
SCRIPT=Path(__file__).with_name('browser_public_route_release_gate.py').resolve()
INPUTS=('public-route-inventory-input.json','public-route-release-report.json',
        'public-route-legacy-exceptions.json')
FILES=('public-route-pointer-results.json','public-route-evidence-results.json',
       'public-route-reader-copy-results.json')
TARGET='B06-1603-LANCASTER-BANTAM-DOWNS'

def require(ok, message):
    if not ok:raise RuntimeError(message)

def read(path):
    require(path.is_file() and path.stat().st_size>0, f'missing evidence: {path}')
    return json.loads(path.read_text(encoding='utf-8'))

def write(path, value):
    tmp=path.with_suffix(path.suffix+'.tmp')
    tmp.write_text(json.dumps(value,ensure_ascii=False,indent=2),encoding='utf-8')
    tmp.replace(path)

def hashes(root):
    return {name:hashlib.sha256((root/name).read_bytes()).hexdigest() for name in INPUTS}

def run_workers(commands, directory):
    """Wait for ALL started children; report each exit status; never auto-fallback."""
    children={}
    start=time.monotonic()
    try:
        for name,cmd in commands.items():
            dest=directory/name
            dest.mkdir(parents=True,exist_ok=False)
            with (dest/'browser.log').open('wb') as log:
                children[name]=subprocess.Popen(cmd,stdout=log,stderr=subprocess.STDOUT)
        codes={name:child.wait() for name,child in children.items()}
    finally:
        for child in children.values():
            if child.poll() is None:
                child.kill()
                child.wait()
        for name in children:
            log=directory/name/'browser.log'
            if log.exists():
                print('--- original browser log:',name,'---',flush=True)
                print(log.read_text(encoding='utf-8',errors='replace'),flush=True)
    summary={'returncodes':codes,'seconds':time.monotonic()-start}
    write(directory/'process-results.json',summary)
    print('PUBLIC_ROUTE_BROWSER_PROCESSES',json.dumps(summary),flush=True)
    require(len(codes)==len(commands) and all(code==0 for code in codes.values()),
            f'public route browser process failed: {codes}')
    return summary

def ordered(catalog):
    return sorted(catalog,key=lambda x:(x['route']['id']!=TARGET,x['year'],x['mode'],x['route']['id']))

def check_log(log, device, pointer):
    require(log.is_file() and log.stat().st_size>0, f'missing browser log: {log}')
    lines=log.read_text(encoding='utf-8').splitlines()
    require(not any(x.startswith('FAILED PUBLIC ROUTE') or 'Traceback (most recent call last)' in x for x in lines),
            f'failed browser log: {log}')
    def matching(prefix):
        return [x for x in lines if x.startswith(prefix) and device in x]
    require(matching('PUBLIC_ROUTE_REAL_POINTER ')==[
        f"PUBLIC_ROUTE_REAL_POINTER {device} {r['id']} {r['year']} parts {r['parts']} checked {r['checked_edges']}" for r in pointer],
        f'per-route real pointer log incomplete: {device}')
    require(matching('NEGATIVE_BLOCKED ')==[
        f'NEGATIVE_BLOCKED actual hit geographic mismatch {device} {pointer[0]["id"]}',
        f'NEGATIVE_BLOCKED actual clipped SVG mismatch {device} {pointer[0]["id"]}'],
        f'negative control evidence missing: {device}')
    for prefix,years in (
        ('PUBLIC_ROUTE_YEAR_BOUNDARY ',(1497,1498,1499,1511,1512,1513,1514,1515,1516,1517)),
        ('PUBLIC_ROUTE_OVERLAP_YEAR ',(1573,1574,1575,1576))):
        require([int(x.split()[2]) for x in matching(prefix)]==list(years),
                f'year boundary evidence missing: {device} {prefix}')
    require([x.split()[2] for x in matching('PUBLIC_ROUTE_SHARED_POINTER ')]==
            [r['id'] for r in pointer if r['clicked'].get('shared')],
            f'shared real pointer log incomplete: {device}')
    require(matching('PASS PUBLIC ROUTES ')==[
        f'PASS PUBLIC ROUTES {device} {len(pointer)} negative controls, restored click and legend'],
        f'completion/restoration evidence missing: {device}')
    for prefix in ('PUBLIC_ROUTE_EVIDENCE ','PUBLIC_ROUTE_COPY '):
        require(len(matching(prefix))==1, f'missing {prefix} {device}')
    require(len(matching('PUBLIC_CATALOG '))==1 and
            matching('PUBLIC_CATALOG ')[0].split()[2]==str(len(pointer)),
            f'catalog log incomplete: {device}')

def validate_device(directory, device, inventory, report, facts, *, combined=False):
    # Use the original geometry helpers, not an independent replacement definition.
    from public_route_release_gate import segments,known_wrap
    catalog=read(directory/f'public-route-{device}-catalog.json')
    require(isinstance(catalog,list) and bool(catalog),f'empty catalog: {device}')
    bykey=defaultdict(list)
    for row in inventory['after']:bykey[row['key']].append(row)
    keys=[x['key'] for x in catalog]
    require(len(set(keys))==len(keys) and set(keys)<=bykey.keys(),f'invalid current runtime catalog: {device}')
    require({row['key'] for row in inventory['after'] if row['route_only']}<=set(keys),
            f'route-only record absent from catalog: {device}')
    old={(r['path'],r['id']):r for r in inventory['before']}
    audited={(r['path'],r['id']):r for r in report}
    arrays=[]
    for name in FILES:
        raw=read(directory/name)
        require(isinstance(raw,list) and all(r['device'] in DEVICES for r in raw),f'invalid evidence: {name}')
        rows=[r for r in raw if r['device']==device]
        require(combined or rows==raw,f'foreign device evidence: {name}')
        arrays.append(rows)
    pointer,evidence,copy=arrays
    expected=ordered(catalog)
    require(len(pointer)==len(expected),f'incomplete pointer evidence: {device}')
    selected=[]
    for item,record in zip(expected,pointer):
        rid=item['route']['id']
        require((record['id'],record['year'],record['mode'])==(rid,item['year'],item['mode']),
                f'route/year/mode mismatch: {device} {rid}')
        candidates=bykey[item['key']]
        row=candidates[0]
        for c in candidates:
            audit=audited.get((c['path'],c['id']))
            require(audit is not None and audit['geometry']==c['geometry']==row['geometry'] and
                    audit['fingerprint']==c['fingerprint'],f'route static evidence mismatch: {rid}')
        parts=segments(row['geometry'])
        wrap=known_wrap(row,parts)
        physical=[parts[1]] if wrap else parts
        changed=any((c['path'],c['id']) not in old or
            c['fingerprint']!=old[(c['path'],c['id'])]['fingerprint'] or
            c['geometry']!=old[(c['path'],c['id'])]['geometry'] for c in candidates)
        edges=[sum(a!=b for a,b in zip(s,s[1:])) for s in physical]
        require(record['parts']==len(physical) and record['checked_edges']==(
            sum(edges) if changed else sum(n>0 for n in edges)) and sum(edges)>0,
            f'geometry check coverage mismatch: {device} {rid}')
        click=record['clicked']
        require(isinstance(click,dict) and all(type(click.get(k)) in (int,float) and math.isfinite(click[k])
            for k in ('x','y','zoom')),f'missing actual pointer: {device} {rid}')
        selected.extend([row]*(3 if wrap else 1))
    target=next(x for x in expected if x['route']['id']==TARGET)
    selected.append(bykey[target['key']][0]) # original layer-hide/restore click
    ids=[r['id'] for r in selected]
    require([r['route'] for r in evidence]==ids,f'incomplete historical/source evidence: {device}')
    for row,ev in zip(selected,evidence):
        refs=row['source_urls_by_id']
        expectation=facts.get(row['id'],{'facts':set(),'urls':set()})
        require(ev['historical_anchors']==len(expectation['facts']) and
            ev['registered_sources']==len(refs) and
            ev['unresolved_source_ids']==[sid for sid,urls in refs if not urls] and
            type(ev['visible_links']) is int and ev['visible_links']>=len(expectation['urls']),
            f'source/fact coverage mismatch: {device} {row["id"]}')
    require(all(not r['violations'] and type(r['rows']) is int and r['rows']>=0 and
        r['view'] in ('archive','expanded','hover','legend') for r in copy),f'bad reader copy: {device}')
    for view in ('archive','hover'):
        got=[r['route'] for r in copy if r['view']==view and r['rows']>0]
        require(got==(ids if view=='archive' or device==DEVICES[0] else []),
                f'incomplete {view} evidence: {device}')
    require([r['route'] for r in copy if r['view']=='legend' and r['rows']>0]==['legend','legend-expanded'],
            f'missing legend evidence: {device}')
    require(all(r['route'] in ids for r in copy if r['view']!='legend'),f'unexpected reader copy route: {device}')
    shot=directory/f'public-route-{device}-legend.png'
    require(shot.is_file() and shot.stat().st_size>0 and not
            (directory/f'public-route-{device}-failure.png').exists(),f'missing/failed screenshot: {device}')
    check_log(directory/'browser.log',device,pointer)
    return catalog,arrays

def merge(root, dirs, inventory, report, facts, *, combined=False):
    validated=[validate_device(d,dev,inventory,report,facts,combined=combined) for d,dev in zip(dirs,DEVICES)]
    require(validated[0][0]==validated[1][0],'device runtime catalogs differ')
    def without_device(rows):
        return [{k:v for k,v in row.items() if k!='device'} for row in rows]
    require(without_device(validated[0][1][1])==without_device(validated[1][1][1]),
            'device historical/source evidence differs')
    # Write only after both children, all artifacts and cross-device comparisons pass.
    for directory,dev in zip(dirs,DEVICES):
        for suffix in ('catalog.json','legend.png'):
            name=f'public-route-{dev}-{suffix}'
            shutil.copy2(directory/name,root/name)
    for i,name in enumerate(FILES):
        write(root/name,validated[0][1][i]+validated[1][1][i])
    print('PASS PUBLIC ROUTE MERGED EVIDENCE',*[f'{dev}={len(v[0])}' for dev,v in zip(DEVICES,validated)],flush=True)

def schedule(root,mode):
    from public_route_reader_expectations import all_case_expectations
    require(mode in ('parallel','serial'),f'invalid browser mode: {mode}')
    static=hashes(root)
    inventory=read(root/INPUTS[0]);report=read(root/INPUTS[1])
    work=root/'public-route-browser-workers'
    if work.exists():shutil.rmtree(work)
    work.mkdir()
    # Prevent stale canonical artifacts from hiding a failed/incomplete new run.
    for name in FILES:
        (root/name).unlink(missing_ok=True)
    for device in DEVICES:
        for suffix in ('catalog.json','legend.png','failure.png'):
            (root/f'public-route-{device}-{suffix}').unlink(missing_ok=True)
    names=DEVICES if mode=='parallel' else ('serial',)
    flags=FLAGS if mode=='parallel' else ('serial',)
    commands={name:[sys.executable,'-u',str(SCRIPT),'--device',flag,'--output-dir',str((work/name).resolve())]
              for name,flag in zip(names,flags)}
    run_workers(commands,work)
    require(hashes(root)==static,'shared static audit input changed')
    dirs=[work/name for name in names] if mode=='parallel' else [work/'serial']*2
    merge(root,dirs,inventory,report,all_case_expectations(),combined=mode=='serial')

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--mode',choices=('parallel','serial'),default='parallel')
    schedule(ROOT,parser.parse_args().mode)
