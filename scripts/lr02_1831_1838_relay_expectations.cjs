'use strict';
const assert=require('node:assert/strict'),fs=require('node:fs'),cp=require('node:child_process'),crypto=require('node:crypto'),path=require('node:path');
const root=path.resolve(__dirname,'..'),catalogPath='data/long-running-routes.json';
const read=p=>fs.readFileSync(path.join(root,p),'utf8'),format=x=>JSON.stringify(x,null,2)+'\n';
const hash=s=>crypto.createHash('sha1').update('blob '+Buffer.byteLength(s)+'\0').update(s).digest('hex');
const evidenceRaw=read('.github/qa/editor149-lr02-period-increment.json');
assert.equal(hash(evidenceRaw),'3b47b9fe41b283c2f37d732b5a555d6cba2c67d2','fixed LR02 approved increment evidence');
const f=JSON.parse(evidenceRaw),ids=new Set(f.source_ids);
assert.equal(f.route_id,'LR02');assert.deepEqual(f.source_ids,f.operating_periods[0].source_ids);
const baselineRaw=cp.execFileSync('git',['show',f.base_sha+':'+catalogPath],{cwd:root,encoding:'utf8',maxBuffer:32*1024*1024});
assert.equal(hash(baselineRaw),f.base_catalog_blob,'fixed pre-relay catalog');
const baseline=JSON.parse(baselineRaw),baseRoute=baseline.routes.find(r=>r.id===f.route_id);
assert.deepEqual(baseRoute,f.original_route,'exact original LR02');
const expected=structuredClone(baseline),idx=expected.routes.findIndex(r=>r.id===f.route_id);
assert(idx>=0);expected.routes[idx]=f.incremented_route;expected.sources.push(...f.sources);
assert.deepEqual(expected.routes[idx].source_ids,[...baseRoute.source_ids,...f.source_ids]);
assert.deepEqual(expected.routes[idx].operating_periods,f.operating_periods);
function restoreCatalog(doc){
 const x=structuredClone(doc),matches=x.routes.filter(r=>r.id===f.route_id),i=x.routes.findIndex(r=>r.id===f.route_id);
 assert(matches.length<=1,'unique LR02 route');
 const found=x.sources.filter(s=>ids.has(s.id));
 assert(!x.routes.some(r=>r.id!==f.route_id&&r.source_ids?.some(id=>ids.has(id))),'no period source may be borrowed by another route');
 if(i<0){assert.deepEqual(found,[],'LR02 sources without their route');return x;}
 const route=x.routes[i],hasPeriod=route.operating_periods!==undefined;
 if(hasPeriod){
  assert.deepEqual(route,f.incremented_route,'LR02 must be exactly the approved operating-period increment');
  assert.deepEqual(found,f.sources,'all four LR02 period sources must match');
  assert.deepEqual(route.source_ids.slice(-f.source_ids.length),f.source_ids,'exact appended source references');
  const inverse=structuredClone(route);delete inverse.operating_periods;inverse.source_ids.splice(-f.source_ids.length);
  assert.deepEqual(inverse,f.original_route,'all original LR02 fields preserved');
  x.routes[i]=inverse;
  x.sources=x.sources.filter(s=>!ids.has(s.id));
 }else{
  assert.deepEqual(route,f.original_route,'unmigrated LR02 must remain byte-equivalent to the frozen original');
  assert.deepEqual(found,[],'orphan LR02 period sources');
 }
 return x;
}
function assertCurrentCandidateCatalog(doc=JSON.parse(read(catalogPath))){
 const restored=restoreCatalog(doc);
 assert.deepEqual(restored,baseline,'inverse LR02 must restore exact 0d9a068 catalog');
 assert.deepEqual(doc,expected,'full candidate equals original plus only the exact LR02 increment');
 assert.equal(hash(format(doc)),f.candidate_catalog_blob,'fixed candidate catalog blob');
 return true;
}
function restoreAuditRoute(route){
 const expectedProjection={...f.incremented_route,_operating_period:f.operating_periods[0],_display_year:f.operating_periods[0].start_year,date_label:f.operating_periods[0].start_year+'年 · 经营时期',note:f.operating_periods[0].narrative};
 assert.deepEqual(route,expectedProjection,'LR02 public audit row must be the exact approved 1831 projection');
 return structuredClone(f.original_route);
}
module.exports={f,hash,format,restoreCatalog,assertCurrentCandidateCatalog,restoreAuditRoute};
