"""Validate the precise joint production scope before any old single-group comparison."""
import hashlib,json,subprocess
from pathlib import Path
def blob(raw):return hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()
raw=Path('.github/qa/editor141-round2-joint-manifest.json').read_bytes()
assert blob(raw)=='5bb3e1d8792297693d455f529a45150509934952'
f=json.loads(raw);entries=[dict(p,pr=g['pr']) for g in f['groups'] for p in g['production']]
paths=sorted(p['path'] for p in entries)
def git(*args):return subprocess.check_output(['git',*args])
def assert_joint():
    assert len(set(paths))==len(paths)==12
    assert sorted(git('diff','--name-only',f['base'],'HEAD','--','data','app.js','index.html','css','js','research/20c').decode().splitlines())==paths
    for e in entries:
        assert blob(git('show',f['base']+':'+e['path']))==e['before'],e['path']
        assert blob(Path(e['path']).read_bytes())==e['after'],e['path']
    rc=f['rice_correction'];prior=git('show',f['approved_105']['sha']+':'+rc['path'])
    assert blob(prior)==rc['prior_blob'] and prior.count(rc['before'].encode())==1
    assert Path(rc['path']).read_bytes()==prior.replace(rc['before'].encode(),rc['after'].encode())
def scope_for(pr,changed):
    assert_joint()
    assert sorted(changed)==paths
    own={e['path'] for e in entries if e['pr']==pr}
    if pr==936:own.add('data/long-running-routes.json')
    assert own
    return [p for p in changed if p in own]
def catalog_before_tin(raw):
    import straits_tin_browser_expectations as tin
    import sierra_palm_browser_expectations as palm
    assert_joint()
    e=next(e for e in entries if e['path']=='data/long-running-routes.json')
    assert blob(raw)==e['after']
    before=git('show',f['base']+':'+e['path'])
    assert blob(before)==e['before']
    b=json.loads(before);a=json.loads(raw)
    assert len(b['routes'])==101 and len(b['sources'])==301
    assert len(a['routes'])==107 and len(a['sources'])==311
    assert a['routes']==b['routes']+tin.f['routes']+palm.f['routes'] and a['sources']==b['sources']+tin.f['sources']+palm.f['sources']
    assert palm.restore_catalog(a)==json.loads(git('show',f['approved_105']['sha']+':'+e['path']))
    assert tin.restore_catalog(a)==json.loads(git('show',f['approved_103']['sha']+':'+e['path']))
    assert tin.restore_catalog(palm.restore_catalog(a))==b
    return before
