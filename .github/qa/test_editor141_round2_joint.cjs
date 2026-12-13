'use strict';
const assert=require('node:assert/strict'),fs=require('node:fs'),j=require('../../scripts/editor141_round2_joint_expectations.cjs');
assert(j.assertJoint());
const p='data/long-running-routes.json',raw=fs.readFileSync(p,'utf8'),d=JSON.parse(raw),fmt=x=>JSON.stringify(x,null,2)+'\n';
let negatives=0;
for(const mutate of [x=>x.routes[0].name+='UNREVIEWED',x=>x.routes.at(-1).annual_records[0].value++,x=>x.routes.splice(101,1),x=>x.routes.splice(101,0,x.routes[101]),x=>x.routes.reverse(),x=>x.sources.pop(),x=>x.sources[0].url+='UNREVIEWED']){const b=structuredClone(d);mutate(b);assert.throws(()=>j.catalogBeforeTin(fmt(b)));negatives++;}
const paths=j.entries.map(x=>x.path);
for(const wrong of [[...paths,'data/unreviewed.json'],paths.slice(1),[...paths,paths[0]]]){assert.throws(()=>j.scopeFor(928,wrong));negatives++;}
const cp=require('node:child_process');
for(const e of j.entries.filter(e=>e.pr!==934)){
 const before=cp.execFileSync('git',['show',j.f.base+':'+e.path],{encoding:'utf8',maxBuffer:32*1024*1024}),after=fs.readFileSync(e.path,'utf8');
 assert.equal(j.restoreEditorialRaw(e.path,before,after),before);
 assert.notEqual(j.restoreEditorialRaw(e.path,before,after+' '),before);
 negatives++;
}
const rc=j.f.rice_correction;const rice=fs.readFileSync(rc.path,'utf8');assert.equal(rice.split(rc.after).length,2);assert(!rice.includes(rc.before));assert.notEqual(j.restoreEditorialRaw(rc.path,'',rice.replace(rc.after,rc.before)),cp.execFileSync('git',['show',j.f.base+':'+rc.path],{encoding:'utf8'}));negatives++;
const nc=j.f.newfoundland_correction,nf=fs.readFileSync(nc.path,'utf8');
assert.equal(nf.split(nc.after).length,2);assert(!nf.includes(nc.before));
const nfPrior=cp.execFileSync('git',['show',j.f.approved_105.sha+':'+nc.path],{encoding:'utf8'});
assert.equal(nf.replace(nc.after,nc.before),nfPrior);
assert.notEqual(j.restoreEditorialRaw(nc.path,'',nfPrior),cp.execFileSync('git',['show',j.f.base+':'+nc.path],{encoding:'utf8'}));negatives++;
const mc=j.f.mauritius_correction,mu=fs.readFileSync(mc.path,'utf8'),muPrior=cp.execFileSync('git',['show',j.f.approved_105.sha+':'+mc.path],{encoding:'utf8'});
const muHelper=require('../../scripts/editor133_mauritius_prose_expectations.cjs');
assert.equal(fmt(muHelper.restoreCorrection(JSON.parse(mu))),muPrior);
assert.notEqual(j.restoreEditorialRaw(mc.path,'',muPrior),cp.execFileSync('git',['show',j.f.base+':'+mc.path],{encoding:'utf8'}));negatives++;
const mixed=[...paths,'data/unreviewed.json'];
j.stripEditorialScope(mixed,j.f.base);
assert.deepEqual(mixed,[...j.entries.filter(e=>e.pr===934).map(e=>e.path),'data/unreviewed.json']);
console.log('PASS ten exact editorial inverses and joint exact negative controls',negatives);
