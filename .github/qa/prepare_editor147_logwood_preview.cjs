'use strict';
// Isolated local worktree only. Never write to repository production files.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict'),cp=require('node:child_process'),crypto=require('node:crypto');
const f=JSON.parse(fs.readFileSync('.github/qa/editor147-logwood-held-evidence.json','utf8'));
const target=path.resolve(process.argv[2]||'.');
assert(target.startsWith('/tmp/editor147-logwood-preview-')&&target!==process.cwd()&&fs.existsSync(path.join(target,'.git')),'isolated Git worktree required');
const cmd=(...a)=>cp.execFileSync('git',a,{encoding:'utf8',cwd:target}).trim();
assert.equal(cmd('rev-parse','HEAD'),f.baseline);
assert.equal(cmd('status','--porcelain'),'');
assert.deepEqual(f.review.status,'held_pending_image_review');assert.equal(f.review.visual_verified,false);assert.equal(f.review.map_eligible,false);
const read=p=>fs.readFileSync(path.join(target,p),'utf8'),get=p=>JSON.parse(read(p)),write=(p,v)=>fs.writeFileSync(path.join(target,p),JSON.stringify(v,null,2)+'\n'),hash=s=>crypto.createHash('sha1').update('blob '+Buffer.byteLength(s)+'\0').update(s).digest('hex');
assert.equal(hash(read(f.catalog_path)),f.original_catalog_blob);assert.equal(hash(read(f.article_path)),f.original_article_blob);
const cat=get(f.catalog_path),article=get(f.article_path),route=JSON.parse(JSON.stringify(f.routes[0]));
assert.equal(cat.routes.length,75);assert.equal(cat.sources.length,261);assert.equal(article.sections.length,24);assert.equal(route.publication_review,'not_submitted');assert.deepEqual(route.valid_years,[1871,1886]);
assert(!cat.routes.some(r=>r.id===route.id));assert(f.sources.every(s=>!cat.sources.some(q=>q.id===s.id)));
assert.deepEqual(route.annual_records.map(o=>[o.year,o.kind,o.value,o.unit]),[[1871,'trade_imports',9174,'Tons（染料木进口量）'],[1871,'trade_imports',43550,'英镑（进口货值）'],[1886,'trade_imports',15591,'Tons（染料木进口量）'],[1886,'trade_imports',96653,'英镑（进口货值）']]);
assert(route.annual_records.every(o=>o.endpoints.every(e=>e.scope==='region')));assert.deepEqual(route.story_links,[{story_id:f.story_id,section_id:'T06-18',year:1871}]);
const contract='js/long-route-contract.js',raw=read(contract),old=require(path.join(target,contract));const research={schema:cat.schema,scope:cat.scope,sources:f.sources,routes:[route]};assert.throws(()=>old.validate(research));
route.publication_review='approved';assert.throws(()=>old.validate(research)); // only preview: acceptance must explicitly distinguish import evidence.
const before="(o.kind==='trade_exports')",after="(o.kind==='trade_exports'||o.kind==='trade_imports')";
assert.equal(raw.split(before).length,2);fs.writeFileSync(path.join(target,contract),raw.replace(before,after));
delete require.cache[require.resolve(path.join(target,contract))];const c=require(path.join(target,contract));c.validate(research);
for(const mutate of [r=>r.annual_records[0].kind='unrecognized',r=>r.annual_records[0].value=0,r=>r.annual_records[0].endpoints[0].scope='port',r=>r.annual_records.pop()&&r.annual_records.pop(),r=>r.valid_years.push(1887)]){const d=structuredClone(research);mutate(d.routes[0]);assert.throws(()=>c.validate(d));}
cat.routes.push(route);cat.sources.push(...f.sources);const d=f.deltas[0],s=article.sections.find(s=>s.id===d.section_id);assert(s);s.paragraphs.push(...d.paragraphs);s.source_keys.push(...d.source_keys);article.sources.push(...f.article_sources);article.topic_source_claims.push(...f.claims);
write(f.catalog_path,cat);write(f.article_path,article);c.validate(cat);
const getResponse=async p=>({ok:fs.existsSync(path.join(target,p)),json:async()=>get(p)});
c.verifySections(cat,getResponse).then(()=>{assert.deepEqual(cmd('diff','--name-only').split('\n').sort(),[f.catalog_path,f.article_path,contract].sort());console.log('PASS isolated preview only: all 75 original routes, 261 sources, 24 sections; explicit imports, 4 measures, negatives, exact T06-18, no production changes');}).catch(e=>{console.error(e);process.exitCode=1;});
