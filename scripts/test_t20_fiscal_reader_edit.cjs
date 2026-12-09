const fs=require('node:fs'),assert=require('node:assert/strict'),{execFileSync}=require('node:child_process');
const editor97=require('./editor97_exact_copy.cjs');
const fiscalRelease='c22b079b160f47df2de7d3746bd901b7c44bee5d';
const base='e2b1d7ea7df02e43d175d7280b5fa3f2d03da99e',p='data/stories/serial/e19-t20-india-fiscal-railway-resource-transfer-1849-1899.json';
const allowed=new Set([p,'data/stories/serial/chronology-1860-1869.json','scripts/test_19c_t19_t20_t31_t38.cjs','scripts/test_historical_routes_batch01.cjs','scripts/test_t20_fiscal_reader_edit.cjs','scripts/browser_t20_fiscal_reader_edit.py','.github/workflows/t20-fiscal-reader-edit.yml']);
execFileSync('git',['merge-base','--is-ancestor',fiscalRelease,'HEAD']);
// The original isolated release path proof is immutable; later readers still check every protected payload.
const diff=execFileSync('git',['diff','--name-only',base,fiscalRelease],{encoding:'utf8'}).trim().split('\n');
assert.deepEqual(diff.slice().sort(),[...allowed].sort(),'#815 exact independent change paths');
const load=p=>JSON.parse(fs.readFileSync(p,'utf8')),old=p=>JSON.parse(execFileSync('git',['show',base+':'+p],{encoding:'utf8',maxBuffer:32*1024*1024}));
const cotton=require('./bombay_cotton_release_expectations.cjs');cotton.assertCurrentIncrement();const a=cotton.restoreArticle(load(p)),b=old(p);
// Check whole-file equality to the exact two replacements in the previous approved candidate.
const prior='8e6bbc537eb2f60d0f5730db38e2bcb807ac0b3f', chronology='data/stories/serial/chronology-1860-1869.json', target='E19-T20-1869-B69-E03';
const raw=execFileSync('git',['show',prior+':'+chronology],{encoding:'utf8',maxBuffer:32*1024*1024});
const previous=JSON.parse(raw), archived=previous.events.find(e=>e.id===target);
assert(archived.description.includes('97%')&&archived.short_description.includes('97%'));
const corrections={description:"Bogart与Chaudhary整理的1869年3月31日铁路公司资料显示，样本公司多数股东登记在英格兰。研究正文与表1所列比例不一致，1868—1869年铁路报告Statement No.1原页尚未确核，暂不确定具体比例。各公司简单平均并非全体股东或股本加权比例，登记地也不等于国籍。印度财政承担保息差额风险。",short_description:"1869年样本铁路公司多数股东登记在英格兰；研究正文与表1所列比例不一致，原报告Statement No.1待核，暂不定具体比例。"};
let exact=raw;for(const [k,v] of Object.entries(corrections)){const token=JSON.stringify(archived[k]);assert.equal(exact.split(token).length,2);exact=exact.replace(token,JSON.stringify(v));}
assert.equal(fs.readFileSync(chronology,'utf8'),editor97.expectedRaw(chronology,exact),'only the original two T20 strings and exact Editor97 Letterkenny copy may change');
Object.assign(archived,corrections);assert.deepEqual(load(chronology),editor97.expectedData(chronology,previous));
assert.equal(JSON.stringify(a,null,2)+'\n',execFileSync('git',['show',prior+':'+p],{encoding:'utf8'}),'previous article byte identical');
console.log('PASS exact two-field public chronology correction; prior article and all other data unchanged');
const idxPath='data/stories/serial/index.json',idx=load(idxPath);assert.deepEqual(require('./zanzibar_release_expectations.cjs').restoreManifest(idx),old(idxPath));
const t=idx.topics.find(x=>x.id===a.id);assert(t&&t.status==='published'&&t.publication_review==='approved');
assert.deepEqual(Object.keys(a),Object.keys(b));
for(const k of Object.keys(b).filter(k=>!['lead','sections','topic_source_claims'].includes(k)))assert.deepEqual(a[k],b[k],k);
assert.equal(a.sources.length,31);assert.deepEqual(a.sources,b.sources);
assert.equal(b.sections.length,19);assert.equal(a.sections.length,19);
assert.deepEqual(a.sections.map(s=>s.id),b.sections.map(s=>s.id));
assert.equal(a.sections.reduce((n,s)=>n+s.paragraphs.length,0),57);
const keys=new Set(a.sources.map(s=>s.id));
function links(s){return Array.from(s.paragraphs.join('\n').matchAll(/\[\[([A-Za-z0-9-]+)\|([^\]]+)\]\]/g),m=>[m[1],m[2]])}
for(const [i,s] of a.sections.entries()){
 const q=b.sections[i];assert.deepEqual(Object.keys(s),Object.keys(q));
 for(const k of Object.keys(q).filter(k=>!['heading','paragraphs','source_keys'].includes(k)))assert.deepEqual(s[k],q[k],k);
 assert.equal(s.paragraphs.length,3);assert.deepEqual(links(s),links(q));
 assert(q.source_keys.every(k=>s.source_keys.includes(k))&&s.source_keys.every(k=>keys.has(k)));
}
assert.deepEqual(a.sections.flatMap(links).map(x=>x[0]),t.event_ids);
assert.equal(new Set(t.event_ids).size,19);
assert.deepEqual(a.topic_source_claims.slice(0,b.topic_source_claims.length),b.topic_source_claims);
assert(a.topic_source_claims.every(c=>a.sections.some(s=>s.id===c.section_id)&&c.source_keys.every(k=>keys.has(k))));
const prose=x=>x.sections.flatMap(s=>s.paragraphs).join('').replace(/\[\[[^|]+\|([^\]]+)\]\]/g,'$1');
const text=prose(a);assert(text.length>=3000);assert(a.lead.length>=120);
assert.deepEqual([...new Set(a.sections.map(s=>s.heading.split('｜')[0]))],['铁路与财政','地方税收与债务','土地与森林']);
for(const q of ['孟买至塔那','德干苏帕','桑巴尔盐湖','旁遮普杰纳布灌渠','上缅甸','仰光与毛淡棉','伦敦'])assert(a.lead.includes(q),q);
for(const q of ['5%','1,768,744英镑','75,020,436英镑','3,494,317英镑','77%至95%','86.3%','2年8个月','125英镑','16,091,200英镑','1899—1900年度','每maund二卢比八安那','3.5%','一万英亩','每英亩45卢比','149,285英亩','204,857原表吨','15,247,258卢比','2,217,987及2,277,389卢比'])assert(text.includes(q),q);
const reg=load('research/19c/consolidated/T20_VERIFIED_EVENT_GIS_REGISTER.json');
assert.deepEqual(reg,old('research/19c/consolidated/T20_VERIFIED_EVENT_GIS_REGISTER.json'));
assert.deepEqual(reg.links.map(l=>l.id),t.event_ids);assert.equal(reg.features.length,9);
assert.equal(reg.events.filter(e=>e.lat===null&&e.lng===null).length,6);
assert.equal(reg.events.filter(e=>Number.isFinite(e.lat)&&Number.isFinite(e.lng)).length,13);
console.log('PASS exact 19 original section IDs and event tokens, 57 paragraphs, 31 original source objects, 19 original claims, approved registry, exact authorized two-field chronology edit, unchanged map/route/research');
console.log(JSON.stringify({originalSections:b.sections.length,sections:a.sections.length,originalReadableChars:prose(b).length,readableChars:text.length,originalSources:b.sources.length,sources:a.sources.length,claims:a.topic_source_claims.length,located:13,unlocated:6,pointRecords:9,changedFiles:diff},null,2));
