'use strict';
// Joint scope is not an allowlist exemption: every other increment is verified
// against its immutable independent candidate bytes before projecting old checks.
const fs=require('node:fs'),cp=require('node:child_process'),assert=require('node:assert/strict'),crypto=require('node:crypto');
const raw=p=>fs.readFileSync(p,'utf8'),git=(...args)=>cp.execFileSync('git',args,{encoding:'utf8',maxBuffer:32*1024*1024}),blob=s=>crypto.createHash('sha1').update('blob '+Buffer.byteLength(s)+'\0').update(s).digest('hex'),fmt=x=>JSON.stringify(x,null,2)+'\n';
const manifestRaw=raw('.github/qa/editor141-round2-joint-manifest.json');
assert.equal(blob(manifestRaw),'af45032ed34b781bed6990d9a708983d4b84deea');
const f=JSON.parse(manifestRaw),entries=f.groups.flatMap(g=>g.production.map(p=>({...p,pr:g.pr}))),cat='data/long-running-routes.json',paths=entries.map(x=>x.path).sort();
function assertJoint(){
 assert.deepEqual(f.groups.map(g=>g.pr),[927,929,930,933,928,931,932,926,934]);
 assert.equal(new Set(paths).size,11);assert.equal(paths.length,11);
 assert.deepEqual(git('diff','--name-only',f.base,'HEAD','--','data','app.js','index.html','css','js','research/20c').trim().split('\n').sort(),paths,'exact joint production scope');
 for(const e of entries){assert.equal(blob(git('show',f.base+':'+e.path)),e.before,e.path+' base blob');assert.equal(blob(raw(e.path)),e.after,e.path+' reviewed candidate blob');}
 const before=JSON.parse(git('show',f.base+':'+cat)),after=JSON.parse(raw(cat)),tin=require('./straits_tin_release_expectations.cjs');
 assert.equal(before.routes.length,101);assert.equal(before.sources.length,301);assert.equal(after.routes.length,105);assert.equal(after.sources.length,302);
 assert.deepEqual(after,{...before,routes:[...before.routes,...tin.f.routes],sources:[...before.sources,...tin.f.sources]});
 assert.deepEqual(tin.restoreCatalog(after),before);
 return true;
}
function scopeFor(pr,changed){
 assertJoint();assert.deepEqual(changed.slice().sort(),paths,'complete joint scope must precede old group comparison');
 const own=entries.filter(e=>e.pr===pr).map(e=>e.path);
 assert(own.length);return changed.filter(p=>own.includes(p));
}
function catalogBeforeTin(text){
 assertJoint();const e=entries.find(e=>e.path===cat);assert.equal(blob(text),e.after);
 const before=git('show',f.base+':'+cat);assert.equal(blob(before),e.before);
 assert.equal(fmt(require('./straits_tin_release_expectations.cjs').restoreCatalog(JSON.parse(text))),before);
 return before;
}
module.exports={f,entries,assertJoint,scopeFor,catalogBeforeTin};
if(require.main===module){assertJoint();console.log('PASS exact joint fixed nine PRs / ten articles / 105 routes / 302 sources, all old objects and production scope');}
