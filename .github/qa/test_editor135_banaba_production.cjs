'use strict';
const assert=require('node:assert/strict'),fs=require('node:fs'),cp=require('node:child_process'),vm=require('node:vm'),h=require('../../scripts/banaba_release_expectations.cjs'),c=require('../../js/long-route-contract.js');
const south=require('../../scripts/south_phosphate_release_expectations.cjs');
const f=h.f,get=p=>JSON.parse(fs.readFileSync(p,'utf8')),d=get(f.catalog_path),a=get(f.article_file),r=d.routes.find(q=>q.id===f.route.id);

// Reader-copy-only terminal review: reproduce the exact prior 70-green head,
// including the old archival source-access metadata. No route or prose changes.
const prior='996bcddf4d9bdad4ca66e10af41db9a47e82d19a',priorFile=p=>cp.execFileSync('git',['show',prior+':'+p],{encoding:'utf8',maxBuffer:32*1024*1024});
const originalEvidencePath='docs/research/EDITOR135_BANABA_ORIGINAL_EVIDENCE_20261208.json';
const originalRaw=fs.readFileSync(originalEvidencePath,'utf8');
assert.equal(originalRaw,priorFile('.github/qa/editor135-banaba-evidence.json'));
assert.equal(h.hash(originalRaw),'1b09f0822ef422f3f58534cf2a870aac3f6dc8f9');
const previous=JSON.parse(originalRaw);
const publicAccess={
  "LR135-STROMA": "1926年10月7日船讯：10月2日Stroma满载巴纳巴磷矿抵奥克兰并靠泊卸货；2376净吨为船舶登记净吨位。",
  "LR135-LADY-CHARLOTTE": "1934年8月13日船讯：Lady Charlotte于星期二（8月7日）由巴纳巴（Ocean Island）首次抵奥克兰，满载磷矿供奥克兰及旺加努伊。",
  "LR135-AGRICULTURE": "1926–27年度巴纳巴与瑙鲁两岛合计出货593340吨，1927–28年度合计501915吨。1926–27年度两岛磷矿合计到货：奥克兰78560吨、利特尔顿21986吨、查尔默斯港9537吨，六港总计139535吨。1927–28年度两岛出货按目的地统计，新西兰124270吨、澳大利亚377645吨；新西兰各港合计到货136717吨。",
  "LR135-ROYALTY": "1920年两岛进入共同经营制度。1927年英国议会答复记载巴纳巴每吨装运矿石支付一先令权利金，部分归殖民财政、部分进入岛民基金，另有土地价款。",
  "LR135-COAST": "全球海岸线地理资料。",
  "LR135-GEO-BAN": "巴纳巴岛地理坐标：-0.855,169.539。",
  "LR135-GEO-AKL": "奥克兰城市地理资料。"
};
function inverseCopy(doc,field,originalSources){
 const result=structuredClone(doc);
 for(const prev of originalSources){
   const matches=result[field].filter(s=>s.id===prev.id);
   assert.equal(matches.length,1);assert.equal(matches[0].access,publicAccess[prev.id]);
   matches[0].access=prev.access;
 }
 return result;
}
const revertedFixture=inverseCopy(inverseCopy(f,'sources',previous.sources),'article_sources',previous.article_sources);
assert.deepEqual(revertedFixture,previous,'only exact access fields may change');
assert.deepEqual(inverseCopy(require('../../scripts/nauru_release_expectations.cjs').restoreCatalog(d),'sources',previous.sources),JSON.parse(priorFile(f.catalog_path)));
assert.deepEqual(inverseCopy(south.restoreArticle(a),'sources',previous.article_sources),JSON.parse(priorFile(f.article_file)));
for(const src of [...f.sources,...f.article_sources])assert.equal(src.access,publicAccess[src.id]);
for(const mut of [q=>q.sources.find(s=>s.id==='LR135-LADY-CHARLOTTE').access=previous.sources[1].access,q=>q.sources.find(s=>s.id==='LR135-AGRICULTURE').access+='UNREVIEWED']){const bad=structuredClone(d);mut(bad);assert.throws(()=>h.restoreCatalog(bad));}
const badArticle=structuredClone(a);badArticle.sources.find(s=>s.id==='LR135-AGRICULTURE').access=previous.article_sources[2].access;assert.throws(()=>h.restoreArticle(badArticle));
console.log('PASS exact terminal reader copy, original evidence byte-for-byte preserved, prior 70-green route and article restored');

assert(h.assertCurrentIncrement());assert(require('../../scripts/nauru_release_expectations.cjs').assertCurrentIncrement());
const releaseFile=p=>cp.execFileSync('git',['show',h.releaseBase+':'+p],{encoding:'utf8',maxBuffer:32*1024*1024});
assert.deepEqual(south.restoreArticle(get('data/stories/serial/e20-t084-nauru-phosphate-1906-1994.json')),JSON.parse(releaseFile('data/stories/serial/e20-t084-nauru-phosphate-1906-1994.json')));assert.equal(fs.readFileSync('data/historical-routes-batch05.json','utf8'),releaseFile('data/historical-routes-batch05.json'));
assert.deepEqual(r,f.route);assert.deepEqual(r.valid_years,[1926,1934]);assert.deepEqual(r.observations.map(o=>[o.year,o.vessel]),[[1926,'Stroma'],[1934,'Lady Charlotte']]);assert.deepEqual(r.coords,[r.segments[0][0],r.segments[0].at(-1)]);
assert.deepEqual(get('data/historical-routes-batch05.json').routes.find(q=>q.id===f.legacy_route.id),f.legacy_route);
for(const mut of [q=>q.valid_years.push(1927),q=>q.observations[0].vessel='Strathlorne',q=>q.note+='UNREVIEWED',q=>q.segments[0][1][0]+=.1,q=>q.story_links[1].year=1933,q=>q.publication_review='research_only']){const x=structuredClone(d);mut(x.routes.find(q=>q.id===r.id));assert.throws(()=>h.restoreCatalog(x));}
for(const mut of [x=>x.sections.find(s=>s.id==='t083-3').paragraphs.pop(),x=>x.sections.find(s=>s.id==='t083-4').paragraphs.pop(),x=>x.sources.splice(x.sources.findIndex(s=>s.id===f.article_sources.at(-1).id),1),x=>x.topic_source_claims.splice(x.topic_source_claims.findIndex(s=>s.claim_id===f.claims.at(-1).claim_id),1)]){const x=structuredClone(a);mut(x);assert.throws(()=>h.restoreArticle(x));}
const t=fs.readFileSync('app.js','utf8'),selector=t.slice(t.indexOf('function publicMapRoutesAtYear('),t.indexOf('function routeAuditCatalog(')),legacy={id:'legacy',year:1497,coords:[[0,0],[1,1]]};
const select=vm.runInNewContext(selector+'\npublicMapRoutesAtYear',{longRoutes:d.routes,window:{AtlasLongRoutes:c},drakeCircumnavigation:null,seventeenthRoutesForWindow:()=>[legacy],occurredByYear:(r,y)=>r.year<=y});
for(const mode of ['year','rolling4','decade'])for(let y=1497;y<=1999;y++)assert.deepEqual(Array.from(select(y,{routes:[legacy]},mode),q=>q.id),['legacy',...d.routes.filter(q=>require('../../scripts/lr02_1831_1838_relay_expectations.cjs').expectedVisibleYear(q,y)).map(q=>q.id)]);
assert.deepEqual(require('../../scripts/ryan_markets_release_expectations.cjs').checkedScopePaths(cp.execFileSync('git',['diff','--name-only',h.releaseBase,'HEAD','--','data','app.js','index.html','css','js'],{encoding:'utf8'}).trim().split('\n').sort(),h.releaseBase),[...new Set([f.catalog_path,f.article_file,...south.articlePaths(),...require('../../scripts/grenada_release_expectations.cjs').articlePaths(),require('../../scripts/caribbean_release_expectations.cjs').f.article_file])].sort());
assert(require('../../scripts/caribbean_release_expectations.cjs').assertCurrentIncrement());
c.validate(d);c.verifySections(d,async p=>({ok:true,json:async()=>get(p)})).then(()=>console.log('PASS exact Banaba increment, all old routes and permissions, 1509 calendar checks, 10 mutation negatives')).catch(e=>{console.error(e);process.exitCode=1;});
