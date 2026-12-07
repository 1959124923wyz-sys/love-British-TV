"""Literal reader-copy exceptions for original frozen evidence checks. No field is dropped."""
import copy,json,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
LEDGER=json.loads((ROOT/'scripts/editor107_frozen_copy.json').read_text())
def normalize(path,actual):
    value=copy.deepcopy(actual)
    for row in LEDGER['files'].get(path,[]):
        keys=row['path']; parent=value
        if row.get('anchor'):
            assert value[keys[0]][keys[1]]['id']==row['anchor'],(path,keys,'anchor')
        for k in keys[:-1]: parent=parent[k]
        assert parent[keys[-1]] in (row['before'],row['after']),(path,keys,'unreviewed copy')
        parent[keys[-1]]=row['before']
    return value
def scope():
    expected=json.loads((ROOT/'scripts/editor107_scope.json').read_text())
    base=LEDGER['scope_base']
    actual=subprocess.check_output(['git','diff','--name-only',base,'HEAD'],cwd=ROOT,text=True).splitlines()
    assert sorted(actual)==expected,(sorted(set(actual)-set(expected)),sorted(set(expected)-set(actual)))
    assert subprocess.check_output(['git','merge-base',base,'HEAD'],cwd=ROOT,text=True).strip()==base
    print('PASS exact independent editor107 path scope',len(actual))
if __name__=='__main__':
    scope()
    for path,rows in LEDGER['files'].items():
        actual=json.loads((ROOT/path).read_text())
        old=json.loads(subprocess.check_output(['git','show',LEDGER['base']+':'+path],cwd=ROOT))
        for row in rows:
            p=actual; q=old
            for k in row['path']: p=p[k];q=q[k]
            assert (p,q)==(row['after'],row['before']),(path,row['path'])
        if rows:
            bad=copy.deepcopy(actual);p=bad
            for k in rows[0]['path'][:-1]: p=p[k]
            p[rows[0]['path'][-1]]+='UNREVIEWED'
            try: normalize(path,bad)
            except AssertionError: pass
            else: raise AssertionError('unreviewed wording accepted '+path)
    print('PASS exact before/after ledger and unreviewed-copy negative controls')
