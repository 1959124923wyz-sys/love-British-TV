/* Editor112 isolated tests: no production data or permissions are changed. */
'use strict';
const clone=x=>JSON.parse(JSON.stringify(x));
const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
async function run({baselineContract,contract,production,fixture,fetcher}){
 const passed=[];
 const ok=(name,condition)=>{if(!condition)throw Error(name);passed.push(name);};
 const rejects=(name,fn,pattern)=>{try{fn();}catch(e){return ok(name,pattern.test(e.message));}throw Error('unexpected acceptance: '+name);};
 const rejectsAsync=async(name,fn,pattern)=>{try{await fn();}catch(e){return ok(name,pattern.test(e.message));}throw Error('unexpected acceptance: '+name);};
 const original=clone(production);
 ok('baseline accepts original catalog',baselineContract.validate(production)===production);
 ok('candidate accepts original catalog unchanged',contract.validate(production)===production&&eq(production,original));
 let comparisons=0;
 for(const r of production.routes)for(let y=1497;y<=1999;y++){
  if(baselineContract.exactYear(r,y)!==contract.exactYear(r,y)||contract.exactYear(r,y)!==r.valid_years.includes(y))throw Error(r.id+' calendar '+y);
  comparisons++;
 }
 ok('all '+comparisons+' original route-year comparisons identical',comparisons===production.routes.length*503);
 await baselineContract.verifySections(production,fetcher);
 await contract.verifySections(production,fetcher);
 ok('original section permissions and anchors unchanged',eq(production,original));
 for(const [label,mutate,pattern] of [
  ['one named vessel',r=>r.observations.forEach(o=>o.vessel='same'),/multi-vessel/],
  ['blank vessel',r=>r.observations[0].vessel='',/multi-vessel/],
  ['unlisted year',r=>r.observations[0].year=1497,/multi-vessel/],
  ['missing observed year',r=>r.observations.shift(),/multi-vessel/],
  ['foreign source',r=>r.observations[0].source_id='missing',/multi-vessel/]
 ]){
  const d=clone(production);mutate(d.routes[0]);
  rejects('baseline rejects '+label,()=>baselineContract.validate(d),pattern);
  rejects('candidate rejects '+label,()=>contract.validate(d),pattern);
 }
 const originalFixture=clone(fixture.catalog);
 rejects('research fixture cannot pass publication gate',()=>contract.validate(fixture.catalog),/approved schematic/);
 const positive=clone(fixture.catalog);positive.routes[0].publication_review='approved';
 rejects('legacy validator rejects annual evidence',()=>baselineContract.validate(positive),/multi-vessel/);
 ok('annual route accepts explicitly approved in-memory fixture',contract.validate(positive)===positive);
 await contract.verifySections(positive,fetcher);
 ok('annual fixture uses real published section and exact link year',true);
 const r=positive.routes[0];
 ok('source research values and direction retained',eq(r.annual_records.map(o=>[o.year,o.value]),[[1690,57],[1691,78]])&&r.endpoint_geography[0].scope==='region'&&r.endpoint_geography[1].scope==='island');
 ok('no fabricated vessels',r.observations.length===0&&r.annual_records.every(o=>!Object.hasOwn(o,'vessel')));
 ok('only two exact years active',Array.from({length:503},(_,i)=>1497+i).filter(y=>contract.exactYear(r,y)).join(',')==='1690,1691');
 const combined={...clone(production),routes:[...clone(production.routes),...clone(positive.routes)],sources:[...clone(production.sources),...clone(positive.sources)]};
 ok('old and new coexist without source or route collision',contract.validate(combined)===combined);
 const exports=clone(positive);exports.routes[0].annual_records.forEach(o=>{o.kind='trade_exports';o.unit='test-unit';});
 ok('trade export shape accepted (synthetic format test only)',contract.validate(exports)===exports);
 for(const [label,mutate,pattern] of [
  ['unrecognized evidence kind',r=>r.evidence_kind='anything',/unknown or mixed/],
  ['implicit alternative',r=>delete r.evidence_kind,/unknown or mixed/],
  ['missing annual rows',r=>delete r.annual_records,/annual records/],
  ['range-only record',r=>{delete r.annual_records[0].year;r.annual_records[0].range=[1682,1688];},/annual record year/],
  ['wide period expanded',r=>{r.valid_years.unshift(1688,1689);r.year=r.start_year=1688;},/annual record for each/],
  ['extra record outside years',r=>r.annual_records[0].year=1689,/annual record year/],
  ['missing year coverage',r=>r.annual_records[1]={...r.annual_records[0],locator:r.annual_records[0].locator+' duplicate transcription'},/annual record for each/],
  ['unproven single year',r=>{r.valid_years=[1690];r.end_year=1690;},/exact observed years/],
  ['source missing',r=>r.annual_records[0].source_id='missing',/annual record year and source/],
  ['locator blank',r=>r.annual_records[0].locator='',/annual record year and source/],
  ['locator without exact year',r=>r.annual_records[0].locator='Graph 4.3 p217',/annual record year and source/],
  ['duplicate citation',r=>r.annual_records.push(clone(r.annual_records[0])),/duplicate annual citation/],
  ['reverse direction',r=>r.annual_records[0].endpoints.reverse(),/directional geography/],
  ['regional total shrunk to port',r=>r.annual_records[0].endpoints[0]={name:'Boston',scope:'port'},/directional geography/],
  ['route endpoint shrunk to port',r=>r.endpoint_geography[0].scope='port',/directional geography/],
  ['route relabeled to port',r=>r.endpoint_labels[0]='Boston',/route endpoint geography/],
  ['route coordinates changed',r=>r.coords[0]=[42,-70],/route endpoint geography/],
  ['endpoint geography missing',r=>delete r.endpoint_geography,/route endpoint geography/],
  ['invented vessel in annual row',r=>r.annual_records[0].vessel='invented',/annual record year/],
  ['mixed vessel observations',r=>r.observations=[{year:1690,vessel:'invented',source_id:r.source_ids[0],locator:'test'}],/must not contain vessel/],
  ['zero movement',r=>r.annual_records[0].value=0,/positive directional/],
  ['negative movement',r=>r.annual_records[0].value=-1,/positive directional/],
  ['fractional arrivals',r=>r.annual_records[0].value=1.5,/positive directional/],
  ['unsupported measure',r=>r.annual_records[0].kind='fleet_share',/positive directional/],
  ['unapproved route',r=>r.publication_review='pending',/approved schematic/],
  ['unauthorized fill',r=>r.fill_authorized=true,/approved schematic/],
  ['story link outside observed years',r=>r.story_links[0].year=1689,/section links/]
 ]){
  const d=clone(positive);mutate(d.routes[0]);rejects(label,()=>contract.validate(d),pattern);
 }
 rejects('unregistered calendar year',()=>contract.validate(positive,{hasYear:y=>y!==1690}),/exact observed years/);
 rejects('route ID already registered',()=>contract.validate(positive,{routeIds:new Set(['LR40'])}),/route ID/);
 rejects('source ID already registered',()=>contract.validate(positive,{sourceIds:new Set(['E111-07'])}),/source/);
 for(const mode of ['unapproved','preview','missing section']){
  const f=async(path,opts)=>{
   const result=await fetcher(path,opts), data=clone(await result.json());
   if(path==='data/stories/serial/index.json'){
    const t=data.topics.find(t=>t.id==='E6-T07-BARBADOS');
    if(mode==='unapproved')t.publication_review='pending';
    if(mode==='preview')t.public_preview=true;
   }else if(mode==='missing section')data.sections=data.sections.filter(s=>s.id!=='lasting-structure');
   return {ok:result.ok,json:async()=>data};
  };
  await rejectsAsync('story '+mode,()=>contract.verifySections(positive,f),mode==='missing section'?/unknown section/:/no published approved story/);
 }
 ok('fixture remains research-only and unchanged',eq(fixture.catalog,originalFixture));
 return {passed,comparisons};
}

async function prepare({baselineContract,contract,production,fixture,fetcher,oldApp,app,readerCopy,baselineArticle,manifest}){
 const results=await run({baselineContract,contract,production,fixture,fetcher});
 const ok=(name,cond)=>{if(!cond)throw Error(name);results.passed.push(name);};
 const line=s=>s.split('\n').find(l=>l.includes('const recurringDetails='));
 const oldLine=line(oldApp),newLine=line(app);
 ok('only one dossier rendering line differs in app',oldLine!==newLine&&app.replace(newLine,oldLine)===oldApp);
 const escapeHTML=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
 const render=(s,item)=>new Function('item','recurring','corridor','readerCopy','escapeHTML',s+'return recurringDetails;')(item,true,item.geometry_status==='continuous_inferred_trade_corridor',readerCopy,escapeHTML);
 for(const r of production.routes)ok('old vessel dossier byte identical '+r.id,render(oldLine,r)===render(newLine,r));
 const route=fixture.catalog.routes[0],html=render(newLine,route);
 ok('annual rows have correct heading and recorded arrivals',html.includes('<summary>同期记录</summary>')&&html.includes('1690年 · 57条到港记录')&&html.includes('1691年 · 78条到港记录')&&!html.includes('跨年多船记录')&&!html.includes('undefined')&&(html.match(/<li>/g)||[]).length===2);
 ok('annual source and missing return visible',html.includes('9月25日至12月25日')&&html.includes('CO 33/13')&&html.includes('E111-07'));
 const x=clone(route);x.annual_records[0].locator='<img src=x onerror=alert(1)> 1690';
 ok('annual records are HTML escaped',!render(newLine,x).includes('<img')&&render(newLine,x).includes('&lt;img'));
 const d=fixture.article_delta,article=clone(baselineArticle);
 const topic=manifest.topics.find(t=>t.id===d.story_id);
 ok('real topic permission and exact article file',topic.status==='published'&&topic.publication_review==='approved'&&topic.public_preview!==true&&topic.article_file===d.article_file);
 const section=article.sections.find(s=>s.id===d.section_id);
 ok('original section and date intact',section&&section.period_start_year<=1690&&section.period_end_year>=1691&&article.id===d.story_id&&!article.sources.some(s=>s.id===d.source.id));
 section.paragraphs.push(...d.append_paragraphs);
 section.source_keys.push(d.source.id);
 article.sources.push(d.source);
 const reverse=clone(article),rs=reverse.sections.find(s=>s.id===d.section_id);
 rs.paragraphs.splice(-d.append_paragraphs.length);rs.source_keys.pop();reverse.sources.pop();
 ok('article projection strictly append-only',eq(reverse,baselineArticle));
 const catalog=clone(production),candidate=clone(fixture.catalog);
 candidate.routes[0].publication_review='approved'; // disposable test response ONLY
 catalog.routes.push(...candidate.routes);catalog.sources.push(...candidate.sources);
 ok('production catalog unchanged and no LR40 present',!production.routes.some(r=>r.id==='LR40')&&eq(catalog.routes.slice(0,production.routes.length),production.routes));
 contract.validate(catalog);
 await contract.verifySections(catalog,async p=>p===d.article_file?{ok:true,json:async()=>article}:fetcher(p));
 ok('combined projected article and catalog pass exact contract',true);
 return {...results,catalog,articles:{[d.article_file]:article}};
}
module.exports=prepare;
if(require.main===module){
 const fs=require('node:fs'),cp=require('node:child_process'),path=require('node:path'),Module=require('node:module');
 const root=path.resolve(__dirname,'../..'),read=p=>fs.readFileSync(path.join(root,p),'utf8'),json=p=>JSON.parse(read(p));
 const fixture=json('.github/qa/editor115-lr40-candidate.json'),base=fixture.baseline;
 const old=p=>cp.execFileSync('git',['show',base+':'+p],{cwd:root,encoding:'utf8',maxBuffer:8*1024*1024});
 const baseline=new Module('editor115-baseline');baseline._compile(old('js/long-route-contract.js'),'editor115-baseline.js');
 const production=json('data/long-running-routes.json'),d=fixture.article_delta;
 for(const p of ['data/long-running-routes.json',d.article_file,'data/stories/serial/index.json','js/history-stories.js','js/voyage-geometry.js','index.html']){
  if(old(p)!==read(p))throw Error('unexpected production mutation '+p);
 }
 prepare({baselineContract:baseline.exports,contract:require('../../js/long-route-contract.js'),production,fixture,fetcher:async p=>({ok:true,json:async()=>json(p)}),oldApp:old('app.js'),app:read('app.js'),readerCopy:require('../../js/atlas-reader-copy.js'),baselineArticle:json(d.article_file),manifest:json('data/stories/serial/index.json')}).then(result=>{
  if(process.argv.includes('--fixture'))process.stdout.write(JSON.stringify({catalog:result.catalog,articles:result.articles}));
  else{for(const n of result.passed)console.log('PASS '+n);console.log(result.passed.length+' checks; '+result.comparisons+' old route-year comparisons');}
 }).catch(e=>{console.error(e);process.exitCode=1;});
}
