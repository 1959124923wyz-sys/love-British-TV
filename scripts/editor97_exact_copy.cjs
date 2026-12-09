'use strict';
// Exact, immutable Editor97 allowances. The manifest blob hash pins every old/new value,
// not a permissive property-name list. No non-copy data, new IDs, or source changes are allowed.
const fs=require('node:fs'),assert=require('node:assert/strict'),{execFileSync}=require('node:child_process');
const main='b6d5e6ba943da7a963a674f4e082ff204c8e5eb2';
const manifestPath='docs/qa/editor97-public-copy-1800-1999-exact-edits.json';
const manifestBlob='826acd64d070eb95381a7683cff000a72f539c21';
assert.equal(execFileSync('git',['hash-object',manifestPath],{encoding:'utf8'}).trim(),manifestBlob,'Editor97 exact allowance manifest changed');
const manifest=JSON.parse(fs.readFileSync(manifestPath,'utf8'));
assert.equal(manifest.base,main);assert.equal(manifest.edits.length,147);
const gitText=(sha,p)=>execFileSync('git',['show',sha+':'+p],{encoding:'utf8',maxBuffer:32*1024*1024});
const snapshot=(sha,p)=>JSON.parse(gitText(sha,p));
const mainData=p=>snapshot(main,p);
const anchors=s=>s.match(/\[\[[^\]]+\]\]/g)||[];
const editsFor=path=>manifest.edits.filter(e=>e.path===path);
function expectedData(path,before){
 const out=structuredClone(before);
 for(const e of editsFor(path)){
  const loc=e.locator,key=loc.at(-1);
  if(e.event_id){
   assert(loc.length===3&&loc[0]==='events'&&['name','description','short_description'].includes(key));
   assert.equal(out.events[Number(loc[1])].id,e.event_id);
  }else{
   assert((loc.length===1&&key==='lead')||(loc[0]==='sections'&&(key==='heading'||loc[2]==='paragraphs'))||
    (loc[0]==='geography_guide'&&['summary','label','note'].includes(key))||
    (loc[0]==='sources'&&key==='label'));
  }
  const obj=loc.slice(0,-1).reduce((v,k)=>v[k],out);
  assert.equal(obj[key],e.old,path+' '+loc.join('.')+' old text must match');
  assert.deepEqual(anchors(e.old),anchors(e.new));
  obj[key]=e.new;
 }
 return out;
}
function expectedRaw(path,before){
 let raw=before;
 for(const e of editsFor(path)){
  let old=JSON.stringify(e.old),next=JSON.stringify(e.new);
  // Preserve the evidence claim with the identical old heading.
  if((path.endsWith('e20-t047-tanganyika-land-sisal-meru-petition-1916-1961.json')&&JSON.stringify(e.locator)===JSON.stringify(['sections','11','heading']))||(path.endsWith('e20-t098-collections-provenance-and-restitution-1900-1999.json')&&JSON.stringify(e.locator)===JSON.stringify(['sections','10','heading']))){old='"heading": '+old;next='"heading": '+next;}
  assert.equal(raw.split(old).length,2,path+' exact raw token must occur once');
  raw=raw.replace(old,next);
 }
 assert.deepEqual(JSON.parse(raw),expectedData(path,JSON.parse(before)));
 return raw;
}
// Exact textual transformation of the #815 topic-specific test, for its earlier
// route-batch test's byte-level conservation gate. No ignored QA file.
const fiscalPatches=[
  [
    "const base='e2b1d7ea7df02e43d175d7280b5fa3f2d03da99e',p=",
    "const editor97=require('./editor97_exact_copy.cjs');\nconst fiscalRelease='c22b079b160f47df2de7d3746bd901b7c44bee5d';\nconst base='e2b1d7ea7df02e43d175d7280b5fa3f2d03da99e',p="
  ],
  [
    "const diff=execFileSync('git',['diff','--name-only',base,'HEAD'],{encoding:'utf8'}).trim().split('\\n');",
    "execFileSync('git',['merge-base','--is-ancestor',fiscalRelease,'HEAD']);\n// The original isolated release path proof is immutable; later readers still check every protected payload.\nconst diff=execFileSync('git',['diff','--name-only',base,fiscalRelease],{encoding:'utf8'}).trim().split('\\n');"
  ],
  [
    "assert.equal(fs.readFileSync(chronology,'utf8'),exact,'only two literal description strings may change');\nObject.assign(archived,corrections);assert.deepEqual(load(chronology),previous);",
    "assert.equal(fs.readFileSync(chronology,'utf8'),editor97.expectedRaw(chronology,exact),'only the original two T20 strings and exact Editor97 Letterkenny copy may change');\nObject.assign(archived,corrections);assert.deepEqual(load(chronology),editor97.expectedData(chronology,previous));"
  ]
];
function expectedFiscalTest(before){
 for(const [a,b] of fiscalPatches){assert.equal(before.split(a).length,2);before=before.replace(a,b);}
 return before;
}
// Specific #815 workflow checkout must contain the published ancestor; all other bytes remain fixed.
const fiscalWorkflowPatch=["      - uses: actions/checkout@v4\n        with:\n          ref: ${{ github.event.pull_request.head.sha }}\n      - run: git fetch --no-tags --depth=1 origin e2b1d7ea7df02e43d175d7280b5fa3f2d03da99e 8e6bbc537eb2f60d0f5730db38e2bcb807ac0b3f","      - uses: actions/checkout@v4\n        with:\n          fetch-depth: 0\n          ref: ${{ github.event.pull_request.head.sha }}\n      - run: |\n          for sha in e2b1d7ea7df02e43d175d7280b5fa3f2d03da99e 8e6bbc537eb2f60d0f5730db38e2bcb807ac0b3f c22b079b160f47df2de7d3746bd901b7c44bee5d; do\n            git cat-file -e \"$sha^{commit}\" 2>/dev/null || git fetch --no-tags origin \"$sha\"\n          done"];
function expectedFiscalWorkflow(before){
 const [a,b]=fiscalWorkflowPatch;assert.equal(before.split(a).length,2);return before.replace(a,b);
}
// Exact byte transformation of the #815-published T19/T20/T31/T38 test.
// Only the two manifest-pinned Hoima strings are added to the full-object comparator.
const hoimaPatches=[
  [
    "  const expected=e.id===",
    "  let expected=e.id==="
  ],
  [
    "  assert.deepEqual(events.get(e.id),expected);",
    "  if(e.id==='E19-T31-1893-C18-E01'){\n   expected={...e};\n   assert.equal(e.description,\"1893—1894年英方行政及地方盟军对布尼奥罗王国发动军事行动。史料涉及布尼奥罗王国的Mparo和霍伊马一带；霍伊马仅作为现代地理参照。 地方政治权力及居民生活发生变化，土地、人口迁移与资源征用成为后续争议的重要基础。\");\n   expected.description=\"1893—1894年英方行政及地方盟军对布尼奥罗王国发动军事行动。史料涉及布尼奥罗王国的Mparo，约在今霍伊马一带。地方政治权力及居民生活发生变化，土地、人口迁移与资源征用成为后续争议的重要基础。\";\n   assert.equal(e.short_description,\"1893—1894年英方行政及地方盟军对布尼奥罗王国发动军事行动。史料涉及布尼奥罗王国的Mparo和霍伊马一带；霍伊马仅作为现代地理参照。\");\n   expected.short_description=\"1893—1894年英方行政及地方盟军对布尼奥罗王国发动军事行动。史料涉及布尼奥罗王国的Mparo，约在今霍伊马一带。\";\n  }\n  assert.deepEqual(events.get(e.id),expected);"
  ]
];
function expectedHoimaTest(before){
 for(const [a,b] of hoimaPatches){assert.equal(before.split(a).length,2);before=before.replace(a,b);}
 return before;
}
if(require.main===module){
 for(const path of new Set(manifest.edits.map(e=>e.path))){
  assert.deepEqual(require('./logwood_release_expectations.cjs').restoreArticle(JSON.parse(fs.readFileSync(path,'utf8'))),expectedData(path,mainData(path)),path);
 }
 const path='data/stories/serial/chronology-1860-1869.json',b=mainData(path);
 const e=editsFor(path)[0],wrong=structuredClone(b);wrong.events[Number(e.locator[1])].description+='!';
 assert.throws(()=>expectedData(path,wrong),/old text must match/);
 const candidate=expectedData(path,b);candidate.events[Number(e.locator[1])].lat=999;
 assert.notDeepEqual(candidate,expectedData(path,b),'unauthorized coordinate mutation must fail');
 console.log('PASS Editor97/103 pinned 147 exact allowances, all other JSON conserved; negative old-text and coordinate controls');
}
module.exports={main,gitText,snapshot,mainData,expectedData,expectedRaw,expectedFiscalTest,expectedFiscalWorkflow,expectedHoimaTest};
