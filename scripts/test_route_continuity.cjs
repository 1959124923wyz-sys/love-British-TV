#!/usr/bin/env node
'use strict';
const assert=require('node:assert/strict'),fs=require('node:fs'),cp=require('node:child_process'),vm=require('node:vm');
const base='16e2c144477b36b9ee69f936acde0dc01654f82f';
const {fixture,gaps}=JSON.parse(fs.readFileSync('docs/research/ROUTE_CONTINUITY_GEOMETRY_20261207.json','utf8'));
const geo=require('../js/voyage-geometry.js');
const clean=require('../js/atlas-reader-copy.js').clean;
assert.equal(Object.keys(fixture).length,7);
assert.equal(Object.keys(gaps).length,14);
const old=p=>cp.execFileSync('git',['show',base+':'+p],{encoding:'utf8',maxBuffer:32*1024*1024});
const changed=cp.execFileSync('git',['diff','--name-only',base,'HEAD'],{encoding:'utf8'}).trim().split('\n');
assert(!changed.some(p=>p.startsWith('data/')),'No historical dataset, map border, event or approval changes');
const allowed=new Set(['app.js','index.html','js/voyage-geometry.js','docs/research/ROUTE_CONTINUITY_GEOMETRY_20261207.json','docs/research/ROUTE_CONTINUITY_REVIEW_20261207.md','scripts/route_continuity_expectations.py','scripts/test_route_continuity.cjs','scripts/audit_route_continuity_water.py','scripts/browser_route_continuity.py','.github/workflows/route-continuity-92.yml','scripts/test_historical_routes_batch18.cjs','scripts/test_historical_routes_batch10.cjs','scripts/test_historical_routes_batch03.cjs','scripts/audit_historical_routes_batch03_water.py','.github/workflows/pages.yml','.github/workflows/atlas-48-pages-preflight.yml','.github/workflows/public-route-release-gate.yml','scripts/public_route_inventory.cjs','scripts/public_route_release_gate.py','scripts/browser_public_route_release_gate.py','scripts/test_first_group_history_stories.js','scripts/test_chronology.js','scripts/test_chapter4_published.js','scripts/validate_atlas.py','scripts/test_voyage_routes.js','docs/research/PUBLIC_ROUTE_RELEASE_GATE.md',...Array.from({length:15},(_,i)=>'scripts/browser_historical_routes_batch'+String(i+4).padStart(2,'0')+'.py')]);
assert(changed.every(p=>allowed.has(p)),changed.join(','));
for(const [id,e] of Object.entries(fixture)){
 const d=JSON.parse(old(e.path)),route=d.routes.find(r=>r.id===id);
 assert(route,id);assert.equal(fs.readFileSync(e.path,'utf8'),old(e.path));
 assert.deepEqual(route.segments,e.before);assert.deepEqual(route.source_ids,e.source_ids);
 assert.deepEqual(geo.routeGeometryForDisplay(route),e.after);
 assert(e.after.length<e.before.length,id);
 assert(route.note.includes(e.replace[0]),id);
 const note=geo.routeDisplayNote(route);
 assert(note.startsWith(e.summary)&&note.includes(e.replace[1]),id);
 assert(clean(note).includes('同一'),id);
 assert.deepEqual(geo.routeGeometryForDisplay({...route,id:'unknown-id'}),e.before);
 assert.deepEqual(geo.routeGeometryForDisplay({...route,source_ids:['unexpected']}),e.before);
 const invalid=structuredClone(route);invalid.segments[0][0][0]+=.0001;
 assert.deepEqual(geo.routeGeometryForDisplay(invalid),invalid.segments);
 assert.deepEqual(route.segments,e.before,'original records are immutable');
 console.log('SOURCE-BOUND',id,e.before.length,'->',e.after.length);
}
const all=[];
for(let i=2;i<=18;i++)all.push(...JSON.parse(fs.readFileSync('data/historical-routes-batch'+String(i).padStart(2,'0')+'.json','utf8')).routes);
for(const [p,id] of [['data/atlas-1600-1609.json','R15-1608-HECTOR-QALANSIYAH-SURAT'],['data/stories/serial/chronology-1860-1869.json','R24-1860-TRURO-MADRAS-DURBAN'],['data/stories/serial/chronology-1970-1979.json','R29-1973-NORDVAER-PEROS-BANHOS-PORT-LOUIS']])all.push(JSON.parse(fs.readFileSync(p,'utf8')).routes.find(r=>r.id===id));
assert.equal(all.length,28);assert.equal(new Set(all.map(r=>r.id)).size,28);
for(const r of all){
 if(!fixture[r.id])assert.deepEqual(geo.routeGeometryForDisplay(r),r.segments?.length?r.segments:r.coords,r.id);
 if(gaps[r.id])assert(geo.routeDisplayNote(r).startsWith(gaps[r.id]),r.id);
 console.log('ROUTE-28',r.id,fixture[r.id]?'JOIN':gaps[r.id]?'RETAIN-EVIDENCE-GAP':'RETAIN-EXISTING');
}
// Real repository topology: date-line-crossing non-polar rings must not
// span the globe. Keep non-crossing polygons and polar closure unchanged.
const top=JSON.parse(fs.readFileSync('data/natural-earth-land-110m.topojson','utf8'));
const arcs=top.arcs.map(arc=>{let x=0,y=0;return arc.map(([dx,dy])=>{x+=dx;y+=dy;return [x*top.transform.scale[0]+top.transform.translate[0],y*top.transform.scale[1]+top.transform.translate[1]];});});
const ring=refs=>refs.flatMap((r,i)=>{const a=r>=0?arcs[r]:arcs[~r].slice().reverse();return i?a.slice(1):a;});
const raw=top.objects.land.arcs.map(p=>p.map(ring));
const feature={type:'Feature',geometry:{type:'MultiPolygon',coordinates:raw}};
const fixed=geo.landGeometryForWorldSeam(feature).geometry.coordinates;
assert.equal(raw.length,125);assert.equal(fixed.length,128);
const wrapJumps=polys=>polys.flatMap(p=>p.filter(r=>r.some((a,i)=>i&&Math.abs(a[0]-r[i-1][0])>180)));
assert.equal(wrapJumps(raw).length,4);assert.equal(wrapJumps(fixed).length,1);
assert.deepEqual(wrapJumps(fixed)[0],raw[7][0],'polar cap closure unchanged');
const app=fs.readFileSync('app.js','utf8');new vm.Script(app);
assert(app.includes('routeGeometryForDisplay(r)'));
assert.equal((app.match(/smoothFactor:routeSmooth/g)||[]).length,3);
assert(app.includes("hitLine.on('add',()=>hitLine.getElement()?.setAttribute('data-route-id',r.id))"));
assert(app.includes("openDossier(r,'route')"));
console.log('PASS exact route inventory, original historical data, renderer and pointer contracts');
