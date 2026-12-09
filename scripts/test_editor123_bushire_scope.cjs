'use strict';
// A separate, exact path proof for this new trade candidate, not an expansion
// of Editor97's historical whitelist. Its full old and new production payloads
// are checked by the existing fixed-evidence production test.
const assert=require('node:assert/strict'),fs=require('node:fs'),cp=require('node:child_process');
const h=require('./bushire_bombay_release_expectations.cjs'),f=h.f;
const base=process.env.ATLAS_EDITOR_BASE;
assert(base,'actual PR base SHA required');
const git=(...a)=>cp.execFileSync('git',a,{encoding:'utf8',maxBuffer:32*1024*1024});
git('merge-base','--is-ancestor',base,'HEAD');
const old=JSON.parse(git('show',base+':'+f.catalog_path)),live=JSON.parse(fs.readFileSync(f.catalog_path,'utf8'));
const has=d=>d.routes.some(r=>f.route_ids.includes(r.id));
if(!has(live)||has(old)){
 // The current exact Gulf article gate still runs in all cases; this isolated
 // candidate whitelist concerns only the PR introducing these IDs.
 assert.equal(has(live),has(old),'a previously published trade route cannot disappear');
 console.log('PASS Bushire new-batch path proof not applicable; no new route in this PR');
}else{
 assert.equal(base,f.baseline,'new Bushire batch must be validated against the actual reviewed baseline');
 const expected=[
  '.github/qa/audit_editor123_bushire_bombay_water.py',
  '.github/qa/browser_editor123_bushire_bombay_production.py',
  '.github/qa/browser_editor128_burma_rice_production.py',
  '.github/qa/burma_rice_browser_expectations.py',
  '.github/qa/bushire_bombay_browser_expectations.py',
  '.github/qa/editor123-bushire-bombay-evidence.json',
  '.github/qa/test_editor123_bushire_bombay_production.cjs',
  '.github/qa/test_editor128_burma_rice_production.cjs',
  '.github/workflows/editor123-bushire-bombay-production.yml',
  '.github/workflows/gulf-encyclopedia-integrity.yml',
  f.catalog_path,f.article_path,
  'docs/research/EDITOR123_BUSHIRE_BOMBAY_20261209.md',
  'scripts/burma_rice_release_expectations.cjs',
  'scripts/bushire_bombay_release_expectations.cjs',
  'scripts/test_editor123_bushire_scope.cjs',
  'scripts/test_gulf_encyclopedia_integrity.cjs'
 ].sort();
 const verify=paths=>assert.deepEqual(paths.slice().sort(),expected,'exact current candidate paths');
 const changed=git('diff','--name-only',base,'HEAD').trim().split('\n');
 verify(changed);
 for(const wrong of [[...changed,'app.js'],[...changed,'data/unreviewed.json'],changed.slice(1),[...changed,changed[0]]])assert.throws(()=>verify(wrong),{name:'AssertionError'});
 cp.execFileSync(process.execPath,['.github/qa/test_editor123_bushire_bombay_production.cjs'],{stdio:'inherit'});
 console.log('PASS current Bushire isolated '+changed.length+' paths, 4 scope negatives, exact production gate at actual PR base '+base);
}
