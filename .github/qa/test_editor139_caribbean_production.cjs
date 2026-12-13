'use strict';
const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm'),h=require('../../scripts/caribbean_release_expectations.cjs'),c=require('../../js/long-route-contract.js');
const f=h.f,get=p=>JSON.parse(fs.readFileSync(p,'utf8')),d=get(f.catalog_path),a=get(f.article_file);
assert(h.assertCurrentIncrement());assert(require('../../scripts/joint_898_release_expectations.cjs').assertCurrentIncrement());
assert.deepEqual(f.routes.map(r=>r.valid_years),[[1845,1858],[1858,1859,1860,1861,1873],[1838,1845,1846,1858],[1845,1846]]);
assert.equal(f.routes.reduce((n,r)=>n+r.observations.length,0),24);
for(const mut of [r=>r.valid_years.push(1847),r=>r.observations[0].vessel+='X',r=>r.segments[0][1][0]+=.1,r=>r.story_links[0].year=1847,r=>r.publication_review='research_only']){const x=structuredClone(d);mut(x.routes.find(r=>r.id===f.routes[0].id));assert.throws(()=>h.restoreCatalog(x));}
for(const mut of [x=>x.sections.find(s=>s.id==='T03-6').paragraphs.pop(),x=>x.sources.pop(),x=>x.topic_source_claims.pop()]){const x=structuredClone(a);mut(x);assert.throws(()=>h.restoreArticle(x));}
const t=fs.readFileSync('app.js','utf8'),selector=t.slice(t.indexOf('function publicMapRoutesAtYear('),t.indexOf('function routeAuditCatalog(')),legacy={id:'legacy',year:1497,coords:[[0,0],[1,1]]};
const select=vm.runInNewContext(selector+'\npublicMapRoutesAtYear',{longRoutes:d.routes,window:{AtlasLongRoutes:c},drakeCircumnavigation:null,seventeenthRoutesForWindow:()=>[legacy],occurredByYear:(r,y)=>r.year<=y});
for(const mode of ['year','rolling4','decade'])for(let y=1497;y<=1999;y++)assert.deepEqual(Array.from(select(y,{routes:[legacy]},mode),q=>q.id),['legacy',...d.routes.filter(q=>require('../../scripts/lr02_1831_1838_relay_expectations.cjs').expectedVisibleYear(q,y)).map(q=>q.id)]);
c.validate(d);c.verifySections(d,async p=>({ok:true,json:async()=>get(p)})).then(()=>console.log('PASS exact four-corridor increment, 1509 calendar checks, old routes and article retained, mutation negatives')).catch(e=>{console.error(e);process.exitCode=1;});
