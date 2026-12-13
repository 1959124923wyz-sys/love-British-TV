'use strict';
const assert=require('node:assert/strict'),fs=require('node:fs'),cp=require('node:child_process'),vm=require('node:vm');
const c=require('../../js/long-route-contract.js');
const base='87b3bd71aa8c2d2b0338b211459690ad3885907b',joint='796fc277ac96c0a25c3178e7a2c97983fa9f0a62';
const read=(ref,path)=>cp.execFileSync('git',['show',ref+':'+path],{encoding:'utf8',maxBuffer:40*1024*1024});
const path='data/long-running-routes.json';
const old=JSON.parse(cp.execFileSync('node',['.github/qa/test_long_route_contract.cjs','--fixture'],{encoding:'utf8'}));
const fixture=structuredClone(old);
const period=(start_year,end_year,narrative,geometry)=>({start_year,end_year,boundary_precision:'year',boundary_note:'QA ONLY synthetic boundary; not history',source_ids:['LRQA-SOURCE'],locator:'QA ONLY',narrative,...(geometry?{geometry}:{})});
fixture.routes[0].operating_periods=[period(1836,1842,'QA ONLY 连续经营夹具')];
fixture.routes[1].operating_periods=[period(1837,1838,'QA ONLY 经营阶段一'),period(1840,1840,'QA ONLY 恢复'),period(1841,1842,'QA ONLY 改端点',{coords:[[-40,-137],[-37,-130]],segments:[[[-40,-137],[-37,-130]]],endpoint_labels:['QA A','QA NEW B']})];
const early=structuredClone(old.routes[3]);early.id='LR05-QA';early.name='QA ONLY EARLY';early.valid_years=[1550,1552];early.year=early.start_year=1550;early.end_year=1552;early.observations=early.valid_years.map((year,i)=>({year,vessel:'QA EARLY '+i,source_id:'LRQA-SOURCE',locator:'QA ONLY'}));early.story_links=[{...early.story_links[0],year:1550}];early.related_event_ids=[];early.operating_periods=[period(1549,1553,'QA ONLY 早期末尾过滤')];fixture.routes.push(early);
if(process.argv.includes('--fixture')){process.stdout.write(JSON.stringify(fixture));process.exit(0);}
const app=fs.readFileSync('app.js','utf8'),oldApp=read(base,'app.js');
function selector(source,routes,api){
 const s=source.slice(source.indexOf('function publicMapRoutesAtYear('),source.indexOf('function routeAuditCatalog('));
 const once={id:'QA-single',year:1838,start_year:1838,end_year:1838,valid_years:[1838],coords:[[1,2],[3,4]]};
 return vm.runInNewContext(s+'\npublicMapRoutesAtYear',{longRoutes:routes,window:{AtlasLongRoutes:api},drakeCircumnavigation:null,seventeenthRoutesForWindow:y=>y===1838?[once]:[],occurredByYear:(r,y)=>r.year<=y});
}
const ctx={module:{exports:{}}};vm.runInNewContext(read(base,'js/long-route-contract.js'),ctx);const oldC=ctx.module.exports;
for(const [ref,count] of [[base,101],[joint,107]]){
 const doc=JSON.parse(read(ref,path));assert.equal(doc.routes.length,count);c.validate(doc);
 const a=selector(oldApp,doc.routes,oldC),b=selector(app,doc.routes,c);
 for(let y=1497;y<=1999;y++)for(const mode of ['year','rolling4','decade'])assert.equal(JSON.stringify(a(y,{},mode)),JSON.stringify(b(y,{},mode)),ref+' '+y+' '+mode);
 console.log('PASS unchanged all '+count+' routes, all 503 years and 3 windows',ref);
}
// Exact inverse of the approved LR02 delta, then retain every original fixture/negative.
const actual=JSON.parse(fs.readFileSync(path,'utf8')),frozen=JSON.parse(read(base,path));
const ids149=['LR02-PERIOD-FAROOQUI','LR02-PERIOD-GUPTA','LR02-PERIOD-ZHENG-5','LR02-PERIOD-ZHENG-6'];
const lr02=actual.routes.find(r=>r.id==='LR02');
assert.equal(actual.routes.length,101);assert.equal(actual.sources.length,305);
assert.deepEqual(actual.sources.slice(-4).map(s=>s.id),ids149);
assert.deepEqual(lr02.valid_years,[1837,1838]);assert.equal(lr02.operating_periods.length,1);
assert.deepEqual([lr02.operating_periods[0].start_year,lr02.operating_periods[0].end_year],[1831,1838]);
assert.deepEqual(lr02.operating_periods[0].source_ids,ids149);
assert.equal(lr02.operating_periods[0].narrative.split(/\n\s*\n/).length,2);
const inverse=structuredClone(actual);inverse.sources=inverse.sources.filter(s=>!ids149.includes(s.id));
const inverted=inverse.routes.find(r=>r.id==='LR02');delete inverted.operating_periods;
inverted.source_ids=inverted.source_ids.filter(s=>!ids149.includes(s));assert.deepEqual(inverse,frozen);
c.validate(actual);
for(const ref of [base,joint]){
 const original=JSON.parse(read(ref,path)),modified=structuredClone(original);
 modified.routes=modified.routes.map(r=>r.id==='LR02'?lr02:r);modified.sources.push(...actual.sources.slice(-4));
 c.validate(modified);
 const before=selector(oldApp,original.routes,oldC),after=selector(app,modified.routes,c);
 for(let y=1497;y<=1999;y++)for(const mode of ['year','rolling4','decade']){
  const a=before(y,{},mode),b=after(y,{},mode);
  assert.equal(JSON.stringify(a.filter(r=>r.id!=='LR02')),JSON.stringify(b.filter(r=>r.id!=='LR02')),ref+' untouched '+y+' '+mode);
  assert.equal(b.some(r=>r.id==='LR02'),y>=1831&&y<=1838,ref+' LR02 '+y+' '+mode);
  assert.equal(a.some(r=>r.id==='LR02'),[1837,1838].includes(y));
  assert.equal(c.currentEvidence(lr02,y).length,[1837,1838].includes(y)?1:0);
 }
}
console.log('PASS LR02 exact inverse and 101/107 route catalogs, 1509 year/window combinations each; no adjacent-year evidence');
c.validate(fixture);
const a=selector(oldApp,fixture.routes,oldC),b=selector(app,fixture.routes,c);
const ids=(select,y,mode)=>Array.from(select(y,{},mode),r=>r.id);
const expected={ 'LR01-QA':[1836,1837,1838,1839,1840,1841,1842], 'LR02-QA':[1837,1838,1840,1841,1842], 'LR03-QA':[1839,1842], 'LR04-QA':[1860,1862], 'LR05-QA':[1549,1550,1551,1552,1553]};
for(const y of [...Array.from({length:29},(_,i)=>1835+i),1548,1549,1550,1551,1552,1553,1554].concat([1843,1842,1841,1840,1839,1838,1837,1836,1835]))for(const mode of ['year','rolling4','decade']){
 const e=fixture.routes.filter(r=>expected[r.id].includes(y)).map(r=>r.id);
 if(y===1838)e.unshift('QA-single');
 assert.deepEqual(ids(b,y,mode),e,y+' '+mode);
 const r=fixture.routes[0];assert.equal(c.exactYear(r,y),r.valid_years.includes(y));assert.equal(c.currentEvidence(r,y).length,r.valid_years.includes(y)?1:0);
}
assert.deepEqual(c.routeAt(fixture.routes[1],1841).coords,[[-40,-137],[-37,-130]]);
assert.equal(c.routeAt(fixture.routes[1],1839),null);
assert.equal(c.routeAt(fixture.routes[0],1836).observations.length,3);
assert.equal(c.currentEvidence(fixture.routes[0],1836).length,0);
for(const fn of [
 d=>d.routes[0].operating_periods=[],
 d=>d.routes[0].operating_periods[0].source_ids=['MISSING'],
 d=>d.routes[0].operating_periods[0].boundary_note='',
 d=>d.routes[0].operating_periods[0].boundary_precision='unknown',
 d=>d.routes[0].operating_periods[0].start_year=1843,
 d=>d.routes[0].operating_periods[0].end_year=2000,
 d=>d.routes[0].operating_periods.push(period(1839,1845,'overlap')),
 d=>d.routes[1].operating_periods[2].start_year=1840,
 d=>d.routes[1].operating_periods[2].geometry.coords[1]=[-35,-130],
 d=>d.routes[1].operating_periods[2].geometry.segments[0][1]=[-37,80],
 d=>d.routes[1].operating_periods[2].geometry.endpoint_labels=[''],
 d=>d.routes[0].valid_years.push(1842)
]){const d=structuredClone(fixture);fn(d);assert.throws(()=>c.validate(d),/Long route contract/);}
assert.throws(()=>c.validate(fixture,{hasYear:y=>y!==1836}),/Long route contract/);
for(const r of fixture.routes.slice(0,4))for(const k of ['valid_years','annual_records','observations'])assert.deepEqual(r[k],old.routes.find(q=>q.id===r.id)[k]);
console.log('PASS fixture continuous, interruption, resumption, changed endpoint, 16C final filter, forward/reverse, exact records, legacy/single route and 13 negatives');
