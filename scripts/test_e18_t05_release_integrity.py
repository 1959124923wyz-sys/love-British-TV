#!/usr/bin/env python3
"""Compare the actual approved candidate to the exact owner-authorized review and current main."""
import json, os, re, subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
os.chdir(ROOT)
R='docs/research/E18_T05_RELEASE_APPROVAL_20261206.json'
C=json.loads(Path(R).read_bytes())
PIN=C['approved_source_commit']; BASE=os.environ.get('ATLAS_RELEASE_BASE',C['base_main'])
A='data/stories/serial/e18-t05-garifuna-forced-exile-1763-1797.json'; D='data/stories/serial/chronology-preview-garifuna-1763-1797.json'; G='research/continuity/1763-1797-garifuna/BRITISH_GARIFUNA_EXILE_LAND_CONTROL_TRANSITIONS.json'; E='docs/research/E18_T05_PUBLICATION_EVIDENCE_20261206.md'; I='data/stories/serial/index.json'; P='data/stories/serial/preview-18c-index.json'; T='scripts/test_18c_garifuna_deportation_map.js'
def git(*args):return subprocess.check_output(['git',*args])
def raw(path,ref=None):return git('show',ref+':'+path) if ref else Path(path).read_bytes()
def j(path,ref=None):return json.loads(raw(path,ref))
def drop(o,*k):return {x:y for x,y in o.items() if x not in k}
assert C['approval']['decision']=='approved_for_publication'
assert C['approval']['approver_role']=='project_owner' and C['approval']['approved_at_approx']=='2026-12-06T19:41:00+08:00'
assert PIN=='7d66ad4f237bbc995f0310f456c60d78680fc38f' and C['release_state']=='approved_candidate_not_merged_or_deployed' and C['production_verified'] is False
assert not re.search(r'chatgpt\.com/g/|/c/[0-9a-f-]{36}',Path(R).read_text())
for p,h in C['frozen_git_blobs'].items():
    assert git('rev-parse',PIN+':'+p).decode().strip()==h,p
for p in (G,E,'research/18c/consolidated/series/T05.json','research/18c/consolidated/COMPLETE_1126_ARCHIVE_CROSSWALK.csv','research/18c/consolidated/18C_Consolidated_Research_Handoff_20261108.zip'):
    assert raw(p)==raw(p,PIN),p
    if p not in (G,E):assert raw(p)==raw(p,BASE),p
a,old=j(A),j(A,PIN);d,prev=j(D),j(D,PIN)
expected=dict(old)
expected.update(schema='atlas-major-story-v1',publication_status='published',publication_review='approved',publication_approval='approved',editorial_status='published')
expected['source_verification_scope']=old['source_verification_scope'].replace('正式审批仍待独立编辑。','总控1完成独立史料复审；项目所有者已批准此固定版本公开，原档核验范围不变。')
expected['topic_source_claims']=[dict(c,review_status='approved') for c in old['topic_source_claims']]
assert a==expected,'approved article changed beyond administrative state'
expected_d=dict(prev)
expected_d.update(editorial_status='published',publication=dict(prev['publication'],status='published',review='approved'))
expected_d['events']=[dict(e,publication_status='published',editorial_status='published',significance=dict(e['significance'],review_status='approved')) for e in prev['events']]
assert d==expected_d,'approved events changed beyond editorial state'
assert len(a['sections'])==26 and sum(len(s['paragraphs']) for s in a['sections'])==79
assert len(a['sources'])==len(d['sources'])==28
ids=[e['id'] for e in d['events']]
links=[m for s in a['sections'] for p in s['paragraphs'] for m in re.findall(r'\[\[([^|\]]+)\|[^\]]+\]\]',p)]
assert len(ids)==len(set(ids))==len(links)==len(set(links))==23
assert set(ids)==set(links)==set(a['related_event_ids'])
assert sum(e['lat'] is not None for e in d['events'])==13
assert all(e['lat'] is not None or e['lng'] is None for e in d['events'])
assert not any(d[k] for k in ['places','routes','colonial_polygons'])
assert d['publication']['actual_control_polygons_approved']==0
assert all(d['statistics'][k] is None for k in ['verified_all_detainee_deaths','verified_military_killings','verified_english_actual_area_sqkm'])
assert all(not e['historical_control_boundary_verified'] and not e['territorial_claim'] and not e['fill_authorized'] and e['area_sqkm'] is None for e in d['events'])
assert d['provenance']['original_candidate_ids']==9 and d['provenance']['original_A_keys']==5
idx,before=j(I),j(I,BASE); rows=[x for x in idx['topics'] if x['id']==a['id']]
assert len(rows)==1 and rows[0]['status']=='published' and rows[0]['publication_review']=='approved'
assert rows[0]['event_ids']==a['related_event_ids'] and rows[0]['article_file']==A and not rows[0].get('public_preview')
assert [x for x in idx['topics'] if x['id']!=a['id']]==before['topics'] and drop(idx,'topics')==drop(before,'topics')
assert raw(P)==raw(P,BASE)
assert raw('js/history-stories.js')==raw('js/history-stories.js',BASE)
assert raw('css/history-stories.css')==raw('css/history-stories.css',BASE)
def app_parts(x):
    s=x.index('// 18th T05 British forced Garifuna displacement');e=x.index('// Nineteenth T06',s)
    return x[:s],x[s:e],x[e:]
old_app=app_parts(raw('app.js',BASE).decode());new_app=app_parts(raw('app.js').decode())
assert old_app[0]==new_app[0] and old_app[2]==new_app[2]
assert "published=reg.schema==='atlas-serial-stories-v1'" in new_app[1] and "rows[0].publication_review==='approved'" in new_app[1]
assert raw('index.html').decode().count('-garifuna-owner-release-20261206')==2
assert raw('index.html').decode().replace('-garifuna-owner-release-20261206','')==raw('index.html',BASE).decode()
assert raw('js/editorial-headlines-17c.js').decode().replace(" 'E18-T05-GARIFUNA-STVINCENT-WAR-DEPORTATION-1763-1797':'圣文森特加里富纳抵抗与强迫流放',\n",'')==raw('js/editorial-headlines-17c.js',BASE).decode()
assert raw('scripts/audit_18c_1126_coverage.py').decode().replace("        assert story[\"id\"]==s[\"id\"]\n        # T05 alone has owner approval for the exact independently reviewed\n        # release. Keeping its original preview registration preserves archive\n        # coverage; it does not authorize publication of any other topic.\n        if story[\"id\"]==\"E18-T05-GARIFUNA-STVINCENT-WAR-DEPORTATION-1763-1797\" and story.get(\"publication_status\")==\"published\":\n            approval=read_json(ROOT/\"docs/research/E18_T05_RELEASE_APPROVAL_20261206.json\")\n            assert approval[\"topic_id\"]==story[\"id\"] and approval[\"approved_source_commit\"]==\"7d66ad4f237bbc995f0310f456c60d78680fc38f\"\n            assert approval[\"approval\"][\"decision\"]==\"approved_for_publication\" and approval[\"approval\"][\"approver_role\"]==\"project_owner\"\n            assert story[\"schema\"]==\"atlas-major-story-v1\" and story[\"publication_review\"]==story[\"publication_approval\"]==\"approved\"\n            published_rows=[t for t in read_json(READER/\"index.json\")[\"topics\"] if t[\"id\"]==story[\"id\"]]\n            assert len(published_rows)==1 and published_rows[0][\"status\"]==\"published\" and published_rows[0][\"publication_review\"]==\"approved\"\n            assert published_rows[0][\"article_file\"]==s[\"file\"] and published_rows[0][\"event_ids\"]==s[\"event_ids\"]==story[\"related_event_ids\"] and len(s[\"event_ids\"])==23\n        else:\n            assert story.get(\"publication_status\")==\"research_only\"","        assert story[\"id\"]==s[\"id\"] and story.get(\"publication_status\")==\"research_only\"")==raw('scripts/audit_18c_1126_coverage.py',BASE).decode()
allowed={A,D,G,E,I,'app.js','index.html','js/editorial-headlines-17c.js','scripts/audit_18c_1126_coverage.py','scripts/test_serial_story_contract.js',T,'scripts/browser_e18_t05_publication_gate.py','.github/workflows/garifuna-geography-guide.yml',R,'docs/research/E18_T05_RELEASE_20261206.md','scripts/test_e18_t05_release_integrity.py','scripts/browser_e18_t05_release.py'}
actual=set(git('diff','--name-only',BASE,'HEAD').decode().splitlines())
assert actual==allowed,(actual-allowed,allowed-actual)
print('PASS exact owner-authorized #798 blob and full article/event field equality, 26 sections/79 paragraphs/28 sources/23 events/13 points/10 unlocated, zero geometry; only one formal registry row; other previews and original research byte-identical.')
