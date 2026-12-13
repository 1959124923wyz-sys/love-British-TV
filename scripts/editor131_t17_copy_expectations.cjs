'use strict';
// Fixed reader-copy inverse, retaining every other old LR26 assertion.
const assert=require('node:assert/strict'),fs=require('node:fs'),crypto=require('node:crypto'),path=require('node:path');
const raw=fs.readFileSync(path.resolve(__dirname,'../.github/qa/editor131-t17-copy.json'),'utf8');
const hash=s=>crypto.createHash('sha1').update('blob '+Buffer.byteLength(s)+'\0').update(s).digest('hex'),fmt=x=>JSON.stringify(x,null,2)+'\n';
assert.equal(hash(raw),'8be4151d0b1ec55792ccd1b4b61513d70dc6b755','fixed T17 encyclopedia copy');
const f=JSON.parse(raw);
function restore(d){const x=structuredClone(d);if(x.id!=='E19-T17-BENGAL-INDIGO-ASSAM-TEA-COERCION-1840-1882')return x;
 const mode=x.lead===f.lead.after?'after':'before';assert.equal(x.lead,f.lead[mode]);x.lead=f.lead.before;
 for(const v of f.edits){const s=x.sections.find(q=>q.id===v.section_id);assert(s);assert.deepEqual(s.paragraphs.slice(0,3),v[mode],'exact T17 paragraph copy '+v.section_id);s.paragraphs.splice(0,3,...v.before);}
 return x;
}
function apply(d){const x=structuredClone(d);assert.equal(x.lead,f.lead.before);x.lead=f.lead.after;for(const v of f.edits){const s=x.sections.find(q=>q.id===v.section_id);assert.deepEqual(s.paragraphs.slice(0,3),v.before);s.paragraphs.splice(0,3,...v.after);}return x;}
module.exports={f,hash,fmt,restore,apply};
