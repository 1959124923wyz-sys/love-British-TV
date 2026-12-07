'use strict';
// Archive requirements are still exact. Reader requirements use the same
// finite migration table as all nineteen real-browser batch tests.
const assert=require('node:assert/strict');
const reader=require('../js/atlas-reader-copy.js');
const guard=require('../js/atlas-public-ui-guard.js');
const cfg=require('./public_route_reader_expectations.json');
const removed=new Set(cfg.removed),stops=new Set(cfg.no_boilerplate_stop);
const replacements=new Map(cfg.route_replacements.map(([a,b,c])=>[JSON.stringify([a,b]),c]));
function assertArchiveAndReaderFacts(r,facts){
 const raw=String(r.note??'');
 for(const f of facts)assert(raw.includes(f),r.id+' archive fact missing: '+f);
 const body=[reader.routeTitle(r.name,r.id),reader.routeDateLabel(r.date_label||r.year+'年'),reader.routeNarrative(r)].map(guard.strip).join('\n');
 for(const f of facts){
  if(removed.has(f)||(f==='经停'&&stops.has(r.id)))continue;
  const wanted=replacements.get(JSON.stringify([r.id,f]))??cfg.replacements[f]??f;
  assert(body.includes(wanted),r.id+' reader fact missing: '+wanted+' (original '+f+')');
 }
 for(const f of cfg.extra[r.id]||[])assert(body.includes(f),r.id+' reader anchor missing: '+f);
 for(const f of cfg.forbidden)assert(!body.includes(f),r.id+' leaked reader boilerplate: '+f);
}
module.exports={assertArchiveAndReaderFacts};
