"""Validate the precise joint production scope before any old single-group comparison."""
import hashlib,json,subprocess
from pathlib import Path
def blob(raw):return hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()
raw=Path('.github/qa/editor141-round2-joint-manifest.json').read_bytes()
assert blob(raw)=='13826cc7511f822dd65320f31b46690aa6059ec4'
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
    nc=f['newfoundland_correction']
    assert nc['path']=='data/stories/serial/e6-t10-newfoundland-beothuk-fisheries.json' and nc['section']=='act-1699' and nc['paragraph_index']==3
    old_nf=git('show',f['approved_105']['sha']+':'+nc['path']);new_nf=Path(nc['path']).read_bytes()
    old_fix=git('show',f['approved_105']['sha']+':'+nc['fixture_path']);new_fix=Path(nc['fixture_path']).read_bytes()
    old_sentence=nc['before'].encode();new_sentence=nc['after'].encode()
    for before,after,h0,h1 in ((old_nf,new_nf,nc['prior_blob'],nc['corrected_blob']),(old_fix,new_fix,nc['prior_fixture_blob'],nc['corrected_fixture_blob'])):
        assert blob(before)==h0 and blob(after)==h1
        assert before.count(old_sentence)==1 and after.count(new_sentence)==1
        assert new_sentence not in before and old_sentence not in after
        assert after==before.replace(old_sentence,new_sentence,1) and before==after.replace(new_sentence,old_sentence,1)
    p0=next(s for s in json.loads(old_nf)['sections'] if s['id']==nc['section'])['paragraphs'][nc['paragraph_index']]
    p1=next(s for s in json.loads(new_nf)['sections'] if s['id']==nc['section'])['paragraphs'][nc['paragraph_index']]
    assert p0.startswith(nc['before']+'西班牙、葡萄牙和意大利') and p1==nc['after']+p0[len(nc['before']):]
    assert next(s for s in json.loads(old_fix)['sections'] if s['id']==nc['section'])['after'][nc['paragraph_index']]==p0
    assert next(s for s in json.loads(new_fix)['sections'] if s['id']==nc['section'])['after'][nc['paragraph_index']]==p1
    prior_manifest_raw=git('show',f['approved_105']['sha']+':.github/qa/editor141-round2-joint-manifest.json')
    assert blob(prior_manifest_raw)==f['approved_105']['manifest_blob']
    prior_nf=next(g for g in json.loads(prior_manifest_raw)['groups'] if g['pr']==931)['production'][0]
    current_nf=next(e for e in entries if e['pr']==931)
    assert prior_nf['path']==current_nf['path']==nc['path'] and prior_nf['after']==nc['prior_blob'] and current_nf['after']==nc['corrected_blob']
    import editor133_mauritius_prose_browser as mu
    mc=f['mauritius_correction'];old_mu=git('show',f['approved_105']['sha']+':'+mc['path']);new_mu=Path(mc['path']).read_bytes()
    assert blob(old_mu)==mc['prior_blob'] and blob(new_mu)==mc['corrected_blob']
    assert mu.serialize(mu.restore_correction(json.loads(new_mu)))==old_mu
    fixture=git('show',f['approved_105']['sha']+':'+mc['fixture_path'])
    assert blob(fixture)==mc['fixture_blob'] and Path(mc['fixture_path']).read_bytes()==fixture
    original_mu=next(g for g in json.loads(prior_manifest_raw)['groups'] if g['pr']==929)['production'][0]
    current_mu=next(e for e in entries if e['pr']==929)
    assert original_mu['path']==current_mu['path']==mc['path'] and original_mu['after']==mc['prior_blob'] and current_mu['after']==mc['corrected_blob']
    a,b=json.loads(old_mu),json.loads(new_mu)
    old_sec=next(s for s in a['sections'] if s['id']==mc['section']);new_sec=next(s for s in b['sections'] if s['id']==mc['section'])
    assert new_sec['paragraphs'][1]==mc['insert']+old_sec['paragraphs'][1]
    assert old_sec['paragraphs'][3].endswith(mc['delete']) and new_sec['paragraphs'][3]==old_sec['paragraphs'][3][:-len(mc['delete'])]
    assert new_sec['source_keys']==old_sec['source_keys']+[mc['source_id']]
    assert len(a['sources'])==len(b['sources'])==66
    assert b['sources']==[dict(s,access=mc['source_after']) if s['id']==mc['source_id'] else s for s in a['sources']]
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
