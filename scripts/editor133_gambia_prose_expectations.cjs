'use strict';
// Exact prose-only inverse, before the original #901 groundnut and political checks.
const assert=require('node:assert/strict'),fs=require('node:fs'),crypto=require('node:crypto'),cp=require('node:child_process'),path=require('node:path');
const root=path.resolve(__dirname,'..'),raw=fs.readFileSync(path.join(root,'.github/qa/editor133-gambia-prose.json'),'utf8');
const hash=s=>crypto.createHash('sha1').update('blob '+Buffer.byteLength(s)+'\0').update(s).digest('hex');
assert.equal(hash(raw),'b242d0e04c68cbe3d4848acf3832e416599940af','fixed Editor133 Gambia prose fixture');
const f=JSON.parse(raw),fmt=x=>JSON.stringify(x,null,2)+'\n',same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
function restoreArticle(d){
 const x=structuredClone(d);
 if(x.id!=='E20-T054-GAMBIA-GROUNDNUT-TAX-LABOUR-1900-1965')return x;
 // Historical snapshots and already reversed #901 articles must remain valid.
 const active=x.lead===f.lead.after||f.sections.some(q=>same(x.sections.find(s=>s.id===q.id),q.after));
 if(!active)return x;
 assert.equal(x.lead,f.lead.after,'exact approved lead');
 x.lead=f.lead.before;
 for(const q of f.sections){const i=x.sections.findIndex(s=>s.id===q.id);assert.deepEqual(x.sections[i],q.after,q.id+' exact revised prose');x.sections[i]=structuredClone(q.before);}
 assert.equal(hash(fmt(x)),f.before_blob,'all other T054 fields must remain unchanged');
 return x;
}
function assertCurrent(){
 const live=fs.readFileSync(path.join(root,f.path),'utf8'),before=cp.execFileSync('git',['show',f.base+':'+f.path],{encoding:'utf8',maxBuffer:32*1024*1024});
 assert.equal(hash(before),f.before_blob);assert.equal(hash(live),f.after_blob);
 const a=JSON.parse(live),b=JSON.parse(before);
 assert.deepEqual(restoreArticle(a),b);
 const anchors=x=>x.sections.flatMap(s=>s.paragraphs.flatMap(p=>Array.from(p.matchAll(/\[\[([A-Z0-9-]+)\|/g),m=>m[1])));
 assert.deepEqual(anchors(a),anchors(b));assert.equal(anchors(a).length,17);
 assert.equal(a.sections.length,12);assert.equal(a.sections.reduce((n,s)=>n+s.paragraphs.length,0),40);
 assert.deepEqual(a.sources,b.sources);assert.equal(a.sources.length,27);assert.deepEqual(a.topic_source_claims,b.topic_source_claims);assert.equal(a.topic_source_claims.length,14);
 assert.deepEqual(a.geography_guide,b.geography_guide);
 assert.deepEqual(a.sections.filter(s=>!f.sections.some(q=>q.id===s.id)),b.sections.filter(s=>!f.sections.some(q=>q.id===s.id)));
 for(const q of f.sections){assert.deepEqual(q.before.source_keys,q.after.source_keys);assert.equal(q.before.paragraphs.length,q.after.paragraphs.length);}
 const routeEvidence=require('./gambia_release_expectations.cjs').f;
 const cat=JSON.parse(fs.readFileSync(path.join(root,routeEvidence.catalog_path),'utf8'));
 assert.deepEqual(cat.routes.filter(r=>routeEvidence.route_ids.includes(r.id)),routeEvidence.routes);
 const section1=a.sections.find(s=>s.id==='e20-t054-1'),section5=a.sections.find(s=>s.id==='e20-t054-5');
 // Exact statistical sentence kept byte-for-byte, including all 17 amounts and year qualifiers.
 assert.equal(section1.paragraphs[3],f.sections[0].before.paragraphs[4]);
 for(const price of ['1930年每吨11英镑12先令1便士','1931年7英镑11先令6便士','1934年进一步降至5英镑7先令9便士'])assert(section5.paragraphs[0].includes(price));
 const reader=require('../js/atlas-reader-copy.js');
 for(const s of f.sections)for(const text of s.after.paragraphs)assert.equal(reader.narrative(text),text,'public reader retains all revised sentences');
 for(const mutate of [x=>x.lead+='UNREVIEWED',x=>x.sections[0].paragraphs[0]+='UNREVIEWED',x=>x.sections[4].paragraphs[0]+='UNREVIEWED',x=>x.sections[0].source_keys.pop(),x=>x.sections[11].paragraphs[0]+='UNREVIEWED',x=>x.sources[13].url+='UNREVIEWED',x=>x.geography_guide.places[0].event_id='UNREVIEWED',x=>x.topic_source_claims[0].claim+='UNREVIEWED',x=>x.sections.reverse()]){const wrong=structuredClone(a);mutate(wrong);assert.throws(()=>restoreArticle(wrong));}
 console.log('PASS Editor133 exact Gambia prose, 17 unchanged anchors, 27 sources, 14 claims, six routes and nine mutation negatives');
}
module.exports={f,restoreArticle,assertCurrent};
