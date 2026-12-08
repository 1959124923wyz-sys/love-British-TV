'use strict';
const assert=require('node:assert/strict'),fs=require('node:fs'),cp=require('node:child_process'),vm=require('node:vm'),h=require('../../scripts/lr10_release_expectations.cjs'),c=require('../../js/long-route-contract.js');
const base='d5563db25b56cb5cc9e2d43a981323a6c54f4098',read=p=>fs.readFileSync(p,'utf8'),get=p=>JSON.parse(read(p)),old=p=>JSON.parse(cp.execFileSync('git',['show',base+':'+p],{encoding:'utf8',maxBuffer:32*1024*1024}));
const f=get('.github/qa/editor117-north-atlantic-evidence.json'),p='data/long-running-routes.json',live=get(p),expected=old(p);
function add(a,d){const s=a.sections.find(q=>q.id===d.section_id);s.paragraphs.push(...d.append_paragraphs);s.source_keys.push(...d.append_source_keys);a.sources.push(...d.append_sources);a.topic_source_claims.push({...d.append_claim,publication_approval:true});return a;}
for(const x of f.registry){expected.routes.push({...x.route,publication_review:'approved'});expected.sources.push(...x.sources);const d=x.delta,a=require('../../scripts/lr38_release_expectations.cjs').restoreArticle(get(d.article_file));assert.deepEqual(a,add(old(d.article_file),d));assert.deepEqual(h.removeArticleDelta(a,d),old(d.article_file));h.restoreArticle(a);for(const mutate of [r=>r.valid_years.push(1690),r=>r.coords[0][0]+=.1,r=>r.note+='UNREVIEWED',r=>r.publication_review='research_only']){const bad=structuredClone(live);mutate(bad.routes.find(r=>r.id===x.route.id));assert.throws(()=>h.restoreCatalog(bad));}}
const lr02=require('../../scripts/lr02_release_expectations.cjs'),prior=lr02.restoreCatalog(live);
assert.deepEqual(prior,expected);assert.deepEqual(f.scope.reduce((v,id)=>h.removeCatalogDelta(v,id),prior),old(p));h.restoreCatalog(live);c.validate(live);
const rows=h.registry().all.filter(x=>['LR08','LR40','LR39'].includes(x.route.id));const bar=get(rows[0].delta.article_file),bare=rows.reduce((v,x)=>h.removeArticleDelta(v,x.delta),bar);
for(const a of rows)for(const b of rows.filter(x=>x!==a)){const last=rows.find(x=>x!==a&&x!==b);assert.deepEqual(h.restoreArticle([a,b,last].reduce((v,x)=>add(v,x.delta),structuredClone(bare))),bare);}
assert.deepEqual(live.routes.find(r=>r.id==='LR39').annual_records.map(o=>[o.year,o.value]),[[1684,3],[1691,10],[1697,2],[1698,6]]);
assert(!require('../../scripts/lr38_release_expectations.cjs').restoreCatalog(live).routes.some(r=>r.id==='LR38'));
const merged='81c394b02be996577fd9f4875583a822a531369d',main=p=>JSON.parse(cp.execFileSync('git',['show',merged+':'+p],{encoding:'utf8',maxBuffer:32*1024*1024}));
assert.deepEqual(f.scope,['LR39','LR37']);
assert.deepEqual(h.removeCatalogDelta(prior,'LR37'),main(p),'all 11 main routes, all 93 original sources and order retained');
const lr37=f.registry.find(x=>x.route.id==='LR37'),lr39=f.registry.find(x=>x.route.id==='LR39');
assert.deepEqual(live.routes.find(r=>r.id==='LR37').valid_years,[1680,1698]);
assert.deepEqual(live.routes.find(r=>r.id==='LR39').valid_years,[1684,1691,1697,1698]);
assert.deepEqual(live.routes.find(r=>r.id==='LR40').valid_years,[1690,1691]);
assert.deepEqual(live.routes.find(r=>r.id==='LR08').valid_years,[1675,1680,1697,1698,1708,1714]);
assert.deepEqual(get(lr39.delta.article_file),main(lr39.delta.article_file),'merged Barbados LR08/LR40/LR39 article exactly unchanged');
assert.deepEqual(h.removeArticleDelta(require('../../scripts/lr38_release_expectations.cjs').restoreArticle(get(lr37.delta.article_file)),lr37.delta),main(lr37.delta.article_file));
const scoped=cp.execFileSync('git',['diff','--name-only',merged,'HEAD','--','data','app.js','index.html','css','js'],{encoding:'utf8'}).trim().split('\n').sort();
require('../../scripts/surada_release_expectations.cjs').checkScope(scoped,merged);assert.deepEqual(scoped,[...require('../../scripts/rio_release_expectations.cjs').articlePaths(),...require('../../scripts/mauritius_release_expectations.cjs').assertCurrentIncrement(),p,lr37.delta.article_file,...lr02.t26Changed(main('data/stories/serial/e19-t26-opium-wars-china-treaty-ports-1839-1899.json'))].sort(),'only LR37 and exact reviewed subsequent production increments on merged main');
for(const id of ['LR08','LR39','LR40']){const baseRoute=main(p).routes.find(r=>r.id===id);assert.deepEqual(live.routes.find(r=>r.id===id),baseRoute);for(const sid of baseRoute.source_ids)assert.deepEqual(live.sources.find(s=>s.id===sid),main(p).sources.find(s=>s.id===sid));}
for(const row of f.registry)assert.deepEqual(row,JSON.parse(cp.execFileSync('git',['show',(row.route.id==='LR39'?merged:'1c1860dcaa8e6723dc92a6bfc8676824b2d2dcab')+':.github/qa/editor117-north-atlantic-evidence.json'],{encoding:'utf8'})).registry.find(x=>x.route.id===row.route.id));
console.log('PASS merged main LR08/LR39/LR40 exact sources, geometry, claims, years; only LR37 increment');
const changed=cp.execFileSync('git',['diff','--name-only',base,'HEAD','--','data','app.js','index.html','css','js'],{encoding:'utf8'}).trim().split('\n').sort();require('../../scripts/surada_release_expectations.cjs').checkScope(changed,base);assert.deepEqual(changed,[...require('../../scripts/rio_release_expectations.cjs').articlePaths(),...require('../../scripts/mauritius_release_expectations.cjs').assertCurrentIncrement(),p,...f.registry.map(x=>x.delta.article_file),...lr02.t26Changed(old('data/stories/serial/e19-t26-opium-wars-china-treaty-ports-1839-1899.json'))].sort());
const a=read('app.js'),selector=a.slice(a.indexOf('function publicMapRoutesAtYear('),a.indexOf('function routeAuditCatalog(')),legacy={id:'legacy',year:1497,coords:[[0,0],[1,1]]};
const select=vm.runInNewContext(selector+'\npublicMapRoutesAtYear',{longRoutes:live.routes,window:{AtlasLongRoutes:c},drakeCircumnavigation:null,seventeenthRoutesForWindow:()=>[legacy],occurredByYear:(r,y)=>r.year<=y});
let modes=0;for(const mode of ['year','rolling4','decade'])for(let y=1497;y<=1999;y++){assert.deepEqual(Array.from(select(y,{routes:[legacy]},mode),q=>q.id),['legacy',...live.routes.filter(q=>q.valid_years.includes(y)).map(q=>q.id)],y+' '+mode);modes++;}
(async()=>{await c.verifySections(live,async p=>({ok:true,json:async()=>get(p)}));console.log('PASS LR39 and LR37 exact additions, six LR08/LR40/LR39 orders, eight mutation negatives, '+modes+' real selector checks');})().catch(e=>{console.error(e);process.exitCode=1;});
