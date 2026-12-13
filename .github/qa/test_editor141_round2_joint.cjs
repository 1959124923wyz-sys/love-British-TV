'use strict';
const assert=require('node:assert/strict'),fs=require('node:fs'),j=require('../../scripts/editor141_round2_joint_expectations.cjs');
assert(j.assertJoint());
const p='data/long-running-routes.json',raw=fs.readFileSync(p,'utf8'),d=JSON.parse(raw),fmt=x=>JSON.stringify(x,null,2)+'\n';
let negatives=0;
for(const mutate of [x=>x.routes[0].name+='UNREVIEWED',x=>x.routes.at(-1).annual_records[0].value++,x=>x.routes.splice(101,1),x=>x.routes.splice(101,0,x.routes[101]),x=>x.routes.reverse(),x=>x.sources.pop(),x=>x.sources[0].url+='UNREVIEWED']){const b=structuredClone(d);mutate(b);assert.throws(()=>j.catalogBeforeTin(fmt(b)));negatives++;}
const paths=j.entries.map(x=>x.path);
for(const wrong of [[...paths,'data/unreviewed.json'],paths.slice(1),[...paths,paths[0]]]){assert.throws(()=>j.scopeFor(928,wrong));negatives++;}
console.log('PASS joint exact negative controls',negatives);
