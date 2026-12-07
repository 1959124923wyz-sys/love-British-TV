'use strict';
const assert=require('node:assert/strict'),fs=require('node:fs'),cp=require('node:child_process'),c=require('../../js/long-route-contract.js'),h=require('../../scripts/lr02_release_expectations.cjs');
const load=p=>JSON.parse(fs.readFileSync(p,'utf8')),old=p=>JSON.parse(cp.execFileSync('git',['show','9ba4173364ab8da1f32337423406270523e02f2f'+':'+p],{encoding:'utf8',maxBuffer:32*1024*1024}));
const p='data/long-running-routes.json',a='data/stories/serial/e19-t26-opium-wars-china-treaty-ports-1839-1899.json',d=load(p),s=load(a),r=d.routes.find(x=>x.id==='LR02');
assert.deepEqual(r,h.e.route);assert.deepEqual(h.restoreCatalog(d),old(p));assert.deepEqual(h.restoreArticle(s),old(a));assert.equal(fs.readFileSync(a,'utf8'),JSON.stringify(s,null,2)+'\n');assert.deepEqual(old(p).routes.map(x=>x.id),['LR01','LR04-MADRAS','LR04-CALCUTTA','LR10','LR08','LR09','LR05','LR06','LR07','LR40','LR39','LR37']);
assert.deepEqual(r.valid_years,[1837,1838]);assert.deepEqual(r.observations.map(o=>[o.year,o.vessel]),[[1837,'Good Success（W. Durant）'],[1838,'Vansittart（McQueen）']]);assert.deepEqual(r.coords,[r.segments[0][0],r.segments[0].at(-1)]);
for(let y=1497;y<=1999;y++)assert.equal(c.exactYear(r,y),[1837,1838].includes(y));c.validate(d);
for(const mut of [r=>r.valid_years.push(1839),r=>r.observations.pop(),r=>r.note+='UNREVIEWED',r=>r.publication_review='not_submitted',r=>r.coords[0][0]+=.1,r=>r.segments[0].pop()]){const x=structuredClone(d);mut(x.routes.find(r=>r.id==='LR02'));assert.throws(()=>h.restoreCatalog(x));}
for(const mut of [s=>s.sections.find(s=>s.id==='finance').paragraphs.pop(),s=>s.sources.pop(),s=>s.topic_source_claims.at(-1).publication_approval=false]){const x=structuredClone(s);mut(x);assert.throws(()=>h.restoreArticle(x));}
assert.deepEqual(load('data/stories/serial/index.json'),old('data/stories/serial/index.json'));
const changed=cp.execFileSync('git',['diff','--name-only','9ba4173364ab8da1f32337423406270523e02f2f','HEAD','--','data','app.js','index.html','css','js'],{encoding:'utf8'}).trim().split('\n').sort();assert.deepEqual(changed,[p,a].sort());
(async()=>{await c.verifySections(d,async p=>({ok:true,json:async()=>load(p)}));console.log('PASS LR02 exact production delta, 503 years, 9 mutation negatives, prior article and catalog unchanged');})().catch(e=>{console.error(e);process.exitCode=1;});
