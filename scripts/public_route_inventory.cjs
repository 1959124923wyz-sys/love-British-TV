#!/usr/bin/env node
'use strict';
// Every tracked JSON with a top-level routes array is discoverable, including
// a new decade/batch or a file introduced in the current PR. Actual public
// membership is checked independently against the ordinary browser catalog.
const fs=require('node:fs'),cp=require('node:child_process'),crypto=require('node:crypto');
const geo=require('../js/voyage-geometry.js');
const legacy='16e2c144477b36b9ee69f936acde0dc01654f82f';
const root='docs/research/ROUTE_CONTINUITY_GEOMETRY_20261207.json';
const {fixture,gaps}=JSON.parse(fs.readFileSync(root,'utf8'));
const cmd=(...args)=>cp.execFileSync('git',args,{encoding:'utf8',maxBuffer:128*1024*1024});
const old=p=>cmd('show',legacy+':'+p);
const stable=o=>Array.isArray(o)?o.map(stable):o&&typeof o==='object'?Object.fromEntries(Object.keys(o).sort().map(k=>[k,stable(o[k])])):o;
const digest=o=>crypto.createHash('sha256').update(JSON.stringify(stable(o))).digest('hex');
const routeKey=r=>JSON.stringify([r.id,r.coords,r.segments||null,r.source_ids||[]]);
const paths=ref=>(ref?cmd('ls-tree','-r','--name-only',ref,'data'):cmd('ls-files','--cached','--others','--exclude-standard','data')).trim().split('\n').filter(p=>p.endsWith('.json'));
function inventory(ref){
 const files=[],sources=new Map(),sourceURLs=new Map(),rows=[];
 for(const p of [...new Set(paths(ref))].sort()){
  const d=JSON.parse(ref?old(p):fs.readFileSync(p,'utf8'));
  if(!d||typeof d!=='object'||Array.isArray(d))continue;
  if(Array.isArray(d.sources))for(const s of d.sources)if(s&&typeof s.id==='string'){
   if(!sources.has(s.id))sources.set(s.id,new Set());sources.get(s.id).add(digest(s));
   if(typeof s.url==='string'&&s.url){if(!sourceURLs.has(s.id))sourceURLs.set(s.id,new Set());sourceURLs.get(s.id).add(s.url);}
  }
  if(!Array.isArray(d.routes))continue;
  files.push({p,d});
 }
 for(const {p,d} of files){
  const seen=new Set();
  for(const r of d.routes){
   if(!r||typeof r!=='object'||typeof r.id!=='string'||!r.id.trim()||seen.has(r.id))throw Error('Malformed or duplicate route record '+p+' '+JSON.stringify(r?.id));
   seen.add(r.id);
   const local=new Map((Array.isArray(d.sources)?d.sources:[]).filter(s=>s&&typeof s.id==='string').map(s=>[s.id,s]));
   const source_refs=(Array.isArray(r.source_ids)?r.source_ids:[]).map(id=>[id,local.has(id)?[digest(local.get(id))]:[...(sources.get(id)||[])].sort()]);
   const key=routeKey(r);
   const source_urls_by_id=(r.source_ids||[]).map(id=>[id,local.get(id)?.url?[local.get(id).url]:[...(sourceURLs.get(id)||[])].sort()]);
   const fingerprint=digest({r,source_refs});
   const oldGeometry=r.voyage_id==='drake-circumnavigation-1577-1580'?geo.routeGeometryForWorldWrap(r):r.segments?.length?r.segments:r.coords;
   const geometry=ref?oldGeometry:geo.routeGeometryForDisplay(r);
   const approved=fixture[r.id];
   const reviewed=approved&&approved.path===p&&JSON.stringify(r.segments)===JSON.stringify(approved.before)&&JSON.stringify(r.source_ids)===JSON.stringify(approved.source_ids);
   const existingGap=gaps[r.id]||null;
   rows.push({path:p,id:r.id,route:r,key,fingerprint,geometry,source_refs,source_urls_by_id,route_only:d.scope==='route_dossiers_only',reviewed:!!reviewed,reviewed_geography:!ref&&geo.geographicRepairFor(r)?.path===p?(geo.geographicRepairFor(r).mode||'sea'):null,existing_gap:existingGap,display_note:ref?String(r.note||''):geo.routeDisplayNote(r)});
  }
 }
 return rows;
}
if(require.main===module){
 // Keep the old exception calculations anchored to an immutable shoreline;
 // a changed coast must be independently reviewed, not silently recalibrate.
 const shoreline='data/natural-earth-land-110m.topojson';
 if(fs.readFileSync(shoreline,'utf8')!==old(shoreline))throw Error('Coast reference changed; independent shoreline/legacy exception review required');
 const before=inventory(legacy),after=inventory(null);
 for(const [id,e] of Object.entries(fixture)){
  const rows=after.filter(r=>r.id===id&&r.path===e.path);
  if(rows.length!==1||!rows[0].reviewed||JSON.stringify(rows[0].geometry)!==JSON.stringify(e.after))throw Error('Seven reviewed geometries must remain exact: '+id);
 }
 fs.mkdirSync('browser-smoke-results',{recursive:true});
 fs.writeFileSync('browser-smoke-results/public-route-inventory-input.json',JSON.stringify({legacy,before,after}));
 console.log('DISCOVERED_ROUTE_RECORDS',after.length,'unique IDs',new Set(after.map(r=>r.id)).size,'source files',new Set(after.map(r=>r.path)).size);
}
module.exports={inventory,routeKey,digest};
