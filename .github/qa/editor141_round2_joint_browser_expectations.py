"""Validate the precise joint production scope before any old single-group comparison."""
import hashlib,json,subprocess
from pathlib import Path
def blob(raw):return hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()
raw=Path('.github/qa/editor141-round2-joint-manifest.json').read_bytes()
assert blob(raw)=='af45032ed34b781bed6990d9a708983d4b84deea'
f=json.loads(raw);entries=[dict(p,pr=g['pr']) for g in f['groups'] for p in g['production']]
paths=sorted(p['path'] for p in entries)
def git(*args):return subprocess.check_output(['git',*args])
def assert_joint():
    assert len(set(paths))==len(paths)==11
    assert sorted(git('diff','--name-only',f['base'],'HEAD','--','data','app.js','index.html','css','js','research/20c').decode().splitlines())==paths
    for e in entries:
        assert blob(git('show',f['base']+':'+e['path']))==e['before'],e['path']
        assert blob(Path(e['path']).read_bytes())==e['after'],e['path']
def scope_for(pr,changed):
    assert_joint()
    assert sorted(changed)==paths
    own={e['path'] for e in entries if e['pr']==pr}
    assert own
    return [p for p in changed if p in own]
def catalog_before_tin(raw):
    import straits_tin_browser_expectations as tin
    assert_joint()
    e=next(e for e in entries if e['path']=='data/long-running-routes.json')
    assert blob(raw)==e['after']
    before=git('show',f['base']+':'+e['path'])
    assert blob(before)==e['before']
    b=json.loads(before);a=json.loads(raw)
    assert len(b['routes'])==101 and len(b['sources'])==301
    assert a['routes']==b['routes']+tin.f['routes'] and a['sources']==b['sources']+tin.f['sources']
    assert tin.restore_catalog(a)==b
    return before
