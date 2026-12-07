'use strict';
/* Dry-run by default. This file never changes permissions or runs deploy. */
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const root=path.resolve(__dirname,'../../..'), read=p=>JSON.parse(fs.readFileSync(path.join(root,p),'utf8'));
const catPath='data/long-running-routes.json';
const keys=['bombay','madras'];
const args=process.argv.slice(2), selection=args.filter(x=>keys.includes(x));assert(selection.length&&new Set(selection).size===selection.length,'specify distinct packages');
const write=args.includes('--write'), reviewed=args.includes('--owner-reviewed'), images=args.includes('--madras-originals-reviewed');
const originalCat=read(catPath), packages=selection.map(k=>read('docs/research/editor132-mauritius/'+k+'.json'));
const artPath=packages[0].article_file, originalArt=read(artPath), cat=structuredClone(originalCat), art=structuredClone(originalArt);
const exact=(a,k,v)=>a.filter(x=>x[k]===v);
function append(a,key,obj){assert.equal(exact(a,key,obj[key]).length,0,'collision '+obj[key]);a.push(structuredClone(obj));}
function block(a,b){assert(b.length&&b.every(x=>!a.includes(x)),'duplicate section increment');a.push(...b);}
function popExact(a,key,obj){const matches=exact(a,key,obj[key]);assert.equal(matches.length,1);assert.deepEqual(matches[0],obj);a.splice(a.indexOf(matches[0]),1);}
function removeBlock(a,b){const matches=a.map((_,i)=>i).filter(i=>JSON.stringify(a.slice(i,i+b.length))===JSON.stringify(b));assert.equal(matches.length,1);a.splice(matches[0],b.length);}
const cal=exact(cat.routes,'id','LR11-CALCUTTA-MAURITIUS');
assert.equal(cal.length,1,'stage only after #888; do not write its branch');
assert.deepEqual(cal[0].valid_years,[1834,1843]);
assert(art.topic_source_claims.some(c=>c.claim_id==='EDITOR131-MU-1')&&art.topic_source_claims.some(c=>c.claim_id==='EDITOR131-MU-2'),'preserve #888 article increments');
for(const p of packages){assert.equal(p.article_file,artPath);assert.equal(p.route.publication_review,'not_submitted');assert.deepEqual(p.route.valid_years,p.deltas.map(d=>d.route_year));const route={...p.route,publication_review:'approved'};append(cat.routes,'id',route);for(const s of p.sources)append(cat.sources,'id',s);for(const s of p.article_sources)append(art.sources,'id',s);for(const c of p.claims)append(art.topic_source_claims,'claim_id',c);for(const d of p.deltas){const s=exact(art.sections,'id',d.section_id);assert.equal(s.length,1);block(s[0].paragraphs,d.paragraphs);block(s[0].source_keys,d.source_keys);}}
require(path.join(root,'js/long-route-contract.js')).validate(cat);
const rc=structuredClone(cat),ra=structuredClone(art);
for(const p of packages.slice().reverse()){popExact(rc.routes,'id',{...p.route,publication_review:'approved'});for(const s of p.sources)popExact(rc.sources,'id',s);for(const s of p.article_sources)popExact(ra.sources,'id',s);for(const c of p.claims)popExact(ra.topic_source_claims,'claim_id',c);for(const d of p.deltas){const s=exact(ra.sections,'id',d.section_id)[0];removeBlock(s.paragraphs,d.paragraphs);removeBlock(s.source_keys,d.source_keys);}}
assert.deepEqual(rc,originalCat);assert.deepEqual(ra,originalArt);
if(write){const branch=require('node:child_process').execFileSync('git',['branch','--show-current'],{cwd:root,encoding:'utf8'}).trim();assert(branch&&branch!=='main'&&!branch.startsWith('editor131/'),'write only on separate integration candidate');assert(reviewed,'explicit owner review required');assert(!selection.includes('madras')||images,'Madras primary images must be independently reviewed');assert(args.includes('--water-reviewed'),'both existing water masks must be green before write');for(const [p,v] of [[catPath,cat],[artPath,art]])fs.writeFileSync(path.join(root,p),JSON.stringify(v,null,2)+'\n');}
console.log(write?'APPLIED to local working tree only':'DRY RUN: exact append and reversal, nothing written',selection);
