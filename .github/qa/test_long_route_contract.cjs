#!/usr/bin/env node
'use strict';
// Test data is synthesized here, never written to data/ or accessible via a public feature flag.
const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm');
const c=require('../../js/long-route-contract.js'),geo=require('../../js/voyage-geometry.js');
const read=p=>JSON.parse(fs.readFileSync(p,'utf8'));
const CRISIS='E19-OPIUM-TRADE-CRISIS',T26='E19-T26-OPIUM-WARS-CHINA-TREATY-PORTS',T03='E19-T03-INDIAN-INDENTURE-PLANTATION-LABOUR-1834-1899';
const source='LRQA-SOURCE',link=(story_id,section_id,year)=>({story_id,section_id,year});
const fixture={schema:c.schema,scope:'route_dossiers_only',sources:[{id:source,publisher:'QA ONLY',title:'Synthetic test document, not evidence',url:'https://example.invalid/qa-only',access:'QA ONLY'}],routes:[]};
const specs=[
 ['LR01-QA',[1837,1839,1841],[link(T26,'finance',1839),link(CRISIS,'auction',1839)],['E19-OP-1839-CALCUTTA-AUCTIONS']],
 ['LR02-QA',[1838,1840],[link(T26,'finance',1840),link(CRISIS,'auction',1838)],[]],
 ['LR03-QA',[1839,1842],[link(T26,'humen',1842),link(CRISIS,'canton',1839)],[]],
 ['LR04-QA',[1860,1862],[link(T03,'T03-20',1862),link(T03,'T03-21',1860)],['E19-T03-1860-TRURO']]
];
for(const [i,[id,years,links,events]] of specs.entries()){
 // Deliberately unrelated open-ocean geometry; no purported historic route.
 const lat=-35-i*5,lon=-145+i*8,coords=[[lat,lon],[lat+1,lon+4]];
 fixture.routes.push({id,route_scope:'long-running',publication_review:'approved',category:'voyage',travel_mode:'sea',route_kind:'documented-endpoints-connection',dash_only:true,fill_authorized:false,territorial_claim:false,area_sqkm:null,exclude_from_area_aggregation:true,position_is_historical_survey:false,historical_control_boundary_verified:false,no_intermediate_stops_implied:true,
 name:'QA ONLY '+id,date_label:'QA ONLY',note:'QA ONLY 合成测试数据，不是史料',exploitation_mechanism:'QA ONLY',endpoint_confidence:'QA ONLY',endpoint_labels:['QA A','QA B'],
 year:years[0],start_year:years[0],end_year:years.at(-1),valid_years:years,coords,segments:[coords],gap_notes:[],source_ids:[source],
 observations:years.map((year,i)=>({year,vessel:'QA VESSEL '+i,source_id:source,locator:'QA ONLY '+i})),related_event_ids:events,story_links:links});
}
if(process.argv.includes('--fixture')){process.stdout.write(JSON.stringify(fixture));process.exit(0);}
const fetchFile=async p=>({ok:fs.existsSync(p),json:async()=>read(p)});
async function main(){
 // The permanent Pages gate checks the actual HTML resource URL, not just require() of fresh bytes.
 const cache=require('../../scripts/long_route_asset_version.cjs'),html=fs.readFileSync('index.html','utf8'),contract=fs.readFileSync('js/long-route-contract.js','utf8'),url=cache.expectedUrl(contract);
 cache.assertVersion(html,contract);
 for(const bad of [html.replace(url,'js/long-route-contract.js?v=stale'),html.replace(url,'js/other.js'),html+'<script src="'+url+'"></script>'])assert.throws(()=>cache.assertVersion(bad,contract));
 assert.throws(()=>cache.assertVersion(html,contract+'\n'));
 console.log('PASS contract content-bound cache URL and four stale/missing/duplicate/changed-byte negatives');
 const live=read('data/long-running-routes.json');
 c.validate(live);await c.verifySections(live,fetchFile);
 assert(!JSON.stringify(live).includes('LRQA-SOURCE')&&!live.routes.some(r=>/-QA$/.test(r.id)||r.source_ids.some(s=>s.includes('QA-'))),'fixture leaked into production');
 c.validate(fixture);await c.verifySections(fixture,fetchFile);
 for(const fn of [
  d=>d.routes[0].publication_review='not_submitted',
  d=>d.routes[0].valid_years=[1839],
  d=>d.routes[0].observations.forEach(o=>o.vessel='same vessel'),
  d=>d.routes[0].observations.pop(),
  d=>d.routes[0].observations[0].source_id='unknown',
  d=>d.routes[0].observations[0].locator='',
  d=>d.routes[0].story_links[0].year=1838,
  d=>d.routes[0].story_links.push(d.routes[0].story_links[0]),
  d=>d.routes[0].segments=[],
  d=>d.routes[0].segments.push([[1,1],[2,2]]),
  d=>d.routes[0].segments[0][1]=[0,170],
  d=>d.routes[0].fill_authorized=true,
  d=>d.routes[0].route_scope='single-voyage',
  d=>d.routes[0].story_entry_event_id='old',
  d=>d.routes.push(d.routes[0]),
  d=>d.sources[0].url='javascript:alert(1)'
 ]){
  const bad=structuredClone(fixture);fn(bad);assert.throws(()=>c.validate(bad),/Long route contract/);
 }
 assert.throws(()=>c.validate(fixture,{routeIds:new Set([fixture.routes[0].id])}));
 assert.throws(()=>c.validate(fixture,{sourceIds:new Set([source])}));
 assert.throws(()=>c.validate(fixture,{hasYear:y=>y!==1841}));
 assert.throws(()=>c.validate(fixture,{hasEvent:()=>false}));
 for(const fn of [d=>d.routes[0].story_links[0].section_id='nonexistent',d=>d.routes[0].story_links.push(link('BAD-STORY','finance',1839)),d=>d.routes[0].story_links=[link(CRISIS,'auction',1839)]]){
  const bad=structuredClone(fixture);fn(bad);
  // A crisis-only route may become valid after independent publication, so the
  // last case uses a deliberately unapproved response, not a frozen real status.
  const fetcher=async p=>{const res=await fetchFile(p);if(p.endsWith('/index.json')){const j=await res.json();const t=j.topics.find(t=>t.id===CRISIS);t.status='editorial_review';t.publication_review='not_submitted';return {ok:true,json:async()=>j};}return res;};
  await assert.rejects(c.verifySections(bad,fetcher),/Long route contract/);
 }
 const app=fs.readFileSync('app.js','utf8'),selector=app.slice(app.indexOf('function publicMapRoutesAtYear('),app.indexOf('function routeAuditCatalog('));
 const select=vm.runInNewContext(selector+'\npublicMapRoutesAtYear',{longRoutes:fixture.routes,window:{AtlasLongRoutes:c},drakeCircumnavigation:null,seventeenthRoutesForWindow:()=>[{id:'legacy',coords:[[0,0],[1,1]]}],occurredByYear:(r,y)=>r.year<=y});
 for(const mode of ['year','rolling4','decade'])for(let y=1836;y<=1863;y++){
  assert.deepEqual(Array.from(select(y,{},mode),r=>r.id),['legacy',...fixture.routes.filter(r=>r.valid_years.includes(y)).map(r=>r.id)],y+' '+mode);
 }
 for(const r of fixture.routes){assert.deepEqual(geo.routeGeometryForDisplay(r),r.segments);assert(geo.routeDisplayNote(r).startsWith('跨年多船'));assert(!geo.routeDisplayNote(r).includes('同一航次'));}
 // Every old script remains syntactically executable without a browser.
 for(const p of ['app.js','js/history-stories.js','js/long-route-contract.js','js/voyage-geometry.js'])new vm.Script(fs.readFileSync(p,'utf8'),{filename:p});
 console.log('PASS: production contract, section validation, 16 malformed catalog cases, exact-year all modes, immutable geometry and legacy route');
}
main().catch(e=>{console.error(e);process.exitCode=1});
