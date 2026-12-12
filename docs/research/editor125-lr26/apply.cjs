'use strict';
// Only an explicit --apply on a clean, detached, fixed baseline worktree writes two JSON files.
// The default --check is read-only. No network, no merge/deploy, no UI changes.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict'),cp=require('node:child_process'),crypto=require('node:crypto'),vm=require('node:vm');
const f=require('./delta.json'),fmt=x=>JSON.stringify(x,null,2)+'\n',hash=s=>crypto.createHash('sha1').update('blob '+Buffer.byteLength(s)+'\0').update(s).digest('hex');
const eq=assert.deepEqual,ids=new Set(f.route_ids),src=new Set(f.sources.map(s=>s.id));
const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
function unique(a,k,v){assert.equal(a.filter(x=>x[k]===v).length,1);return a.find(x=>x[k]===v);}
function appendDistinct(a,items,k){for(const x of items){assert(!a.some(v=>v[k]===x[k]),'duplicate '+x[k]);a.push(structuredClone(x));}}
function removeExact(a,items,k){for(const x of items){const v=unique(a,k,x[k]);eq(v,x);a.splice(a.indexOf(v),1);}}
function block(a,b){const at=a.map((_,i)=>i).filter(i=>same(a.slice(i,i+b.length),b));assert.equal(at.length,1,'exact unique block');a.splice(at[0],b.length);}
function add(c,a){
 const d=structuredClone(c),t=structuredClone(a);
 appendDistinct(d.routes,f.routes,'id');appendDistinct(d.sources,f.sources,'id');
 for(const x of f.deltas){const sec=unique(t.sections,'id',x.section_id);for(const p of x.paragraphs)assert(!sec.paragraphs.includes(p));for(const k of x.source_keys)assert(!sec.source_keys.includes(k));sec.paragraphs.push(...x.paragraphs);sec.source_keys.push(...x.source_keys);}
 appendDistinct(t.sources,f.article_sources,'id');appendDistinct(t.topic_source_claims,f.claims,'claim_id');
 return [d,t];
}
function inverseCatalog(d){const x=structuredClone(d);removeExact(x.routes,f.routes,'id');removeExact(x.sources,f.sources,'id');return x;}
function inverseArticle(a){const x=structuredClone(a);for(const d of f.deltas){const sec=unique(x.sections,'id',d.section_id);block(sec.paragraphs,d.paragraphs);block(sec.source_keys,d.source_keys);}removeExact(x.sources,f.article_sources,'id');removeExact(x.topic_source_claims,f.claims,'claim_id');return x;}
function facts(){
 eq(f.years,[1861,1862]);eq(f.route_ids,['LR26','LR26-FR','LR26-HAMBURG']);eq(f.annual_values,{LR26:[11366525,7857788],'LR26-FR':[3393948,2585851],'LR26-HAMBURG':[60480,73379]});eq(f.scan.table_unit,'Rupees');eq([f.scan.printed,f.scan.pdf],[18,167]);
 const endpoints=[['United Kingdom','region'],['France','region'],['Hamburg','port']];
 for(const [i,r] of f.routes.entries()){eq(r.id,f.route_ids[i]);eq(r.valid_years,f.years);eq(r.annual_records.map(o=>[o.year,o.kind,o.value,o.unit]),f.years.map((y,j)=>[y,'trade_exports',f.annual_values[r.id][j],f.unit]));eq(r.endpoint_geography.map(g=>[g.name,g.scope]),[['Calcutta','port'],endpoints[i]]);eq(r.coords,[r.segments[0][0],r.segments[0].at(-1)]);eq(r.story_links,f.origin_entries.map(e=>({story_id:f.story_id,section_id:e.section_id,year:e.route_year})));assert(r.dash_only&&!r.fill_authorized&&!r.territorial_claim&&r.area_sqkm===null);assert(!r.observations.length&&!r.gap_notes.length);}
 eq(f.routes.reduce((n,r)=>n+r.segments[0].length-1,0),50);
}
async function main(){
 const mode=process.argv[2]||'--check',root=path.resolve(process.argv[3]||'.');assert(['--check','--apply','--verify-applied'].includes(mode));
 const read=p=>fs.readFileSync(path.join(root,p),'utf8'),git=(...args)=>cp.execFileSync('git',args,{cwd:root,encoding:'utf8',maxBuffer:32*1024*1024}),old=p=>git('show',f.baseline+':'+p);
 facts();const c0=old(f.catalog_path),a0=old(f.article_file);
 eq(hash(c0),f.original_catalog_blob);eq(hash(a0),f.original_article_blob);eq(hash(read('data/stories/serial/index.json')),f.original_index_blob);eq(hash(read('data/natural-earth-land-110m.topojson')),f.original_ne_blob);
 const c=JSON.parse(c0),a=JSON.parse(a0);eq(c.routes.length,95);eq(c.sources.length,292);eq(a.sections.length,12);
 const [d,t]=add(c,a);eq(d.routes.length,98);eq(d.sources.length,296);eq(t.sections.length,12);eq(fmt(inverseCatalog(d)),c0);eq(fmt(inverseArticle(t)),a0);
 const contract=require(path.join(root,'js/long-route-contract.js'));contract.validate(d);
 // Verify all published story links on the new catalog using actual frozen manifest and articles.
 await contract.verifySections(d,async p=>({ok:true,json:async()=>p===f.article_file?t:JSON.parse(read(p))}));
 const app=read('app.js'),selector=app.slice(app.indexOf('function publicMapRoutesAtYear('),app.indexOf('function routeAuditCatalog('));
 const legacy={id:'legacy',year:1497,coords:[[0,0],[1,1]]};const select=vm.runInNewContext(selector+'\npublicMapRoutesAtYear',{longRoutes:d.routes,window:{AtlasLongRoutes:contract},drakeCircumnavigation:null,seventeenthRoutesForWindow:()=>[legacy],occurredByYear:(r,y)=>r.year<=y});
 let n=0;for(const mode of ['year','rolling4','decade'])for(let y=1497;y<=1999;y++){const result=Array.from(select(y,{routes:[legacy]},mode),q=>q.id);eq(result,['legacy',...d.routes.filter(q=>q.valid_years.includes(y)).map(q=>q.id)]);eq(result.filter(id=>ids.has(id)),f.years.includes(y)?f.route_ids:[]);n++;}
 for(const y of f.years)eq(c.routes.filter(q=>q.valid_years.includes(y)).map(q=>q.id),f.preserved_active[y]);
 for(const e of f.origin_entries){const sec=unique(a.sections,'id',e.section_id);eq(sec.primary_event_id,e.event);const chrono=JSON.parse(read('data/stories/serial/chronology-'+Math.floor(e.year/10)*10+'-'+(Math.floor(e.year/10)*10+9)+'.json'));assert(chrono.events.some(v=>v.id===e.event&&v.year===e.year));}
 let neg=0;for(const mutate of [x=>x.routes.pop(),x=>x.routes.at(-1).annual_records[0].value++,x=>x.routes.at(-1).annual_records[0].unit='吨',x=>x.routes.at(-1).endpoint_geography[1].scope='region',x=>x.routes.at(-1).valid_years.push(1863),x=>x.routes.at(-1).segments[0][1][0]+=.1,x=>x.sources.pop(),x=>x.routes.at(-1).story_links.pop()]){const b=structuredClone(d);mutate(b);assert.throws(()=>inverseCatalog(b));neg++;}
 for(const mutate of [x=>x.sections.find(s=>s.id==='T17-4').paragraphs.pop(),x=>x.sections.find(s=>s.id==='T17-10').source_keys.pop(),x=>x.sources.pop(),x=>x.topic_source_claims.pop()]){const b=structuredClone(t);mutate(b);assert.throws(()=>inverseArticle(b));neg++;}
 // Inverse plus complete raw baseline equality catches edits outside the exact new objects.
 const bad=structuredClone(d);bad.routes[0].name+='tamper';assert.notEqual(fmt(inverseCatalog(bad)),c0);neg++;
 const badArticle=structuredClone(t);badArticle.sections[0].paragraphs[0]+='tamper';assert.notEqual(fmt(inverseArticle(badArticle)),a0);neg++;
 if(mode==='--verify-applied'){eq(read(f.catalog_path),fmt(d));eq(read(f.article_file),fmt(t));eq(git('diff','--name-only').trim().split('\n').sort(),[f.catalog_path,f.article_file].sort());}
 else {eq(read(f.catalog_path),c0);eq(read(f.article_file),a0);}
 if(mode==='--apply'){eq(git('rev-parse','HEAD').trim(),f.baseline);assert.equal(cp.spawnSync('git',['symbolic-ref','-q','HEAD'],{cwd:root}).status,1,'detached worktree required');eq(git('status','--porcelain').trim(),'');fs.writeFileSync(path.join(root,f.catalog_path),fmt(d));fs.writeFileSync(path.join(root,f.article_file),fmt(t));eq(git('diff','--name-only').trim().split('\n').sort(),[f.catalog_path,f.article_file].sort());}
 console.log('PASS',mode,'95 old routes/292 old sources exact inverse; 3 new routes/6 observations; 12 sections; '+n+' selector combinations; '+neg+' negatives; 2 original reader event entries');
}
if(require.main===module)main().catch(e=>{console.error(e);process.exitCode=1;});
module.exports={f,add,inverseCatalog,inverseArticle};
