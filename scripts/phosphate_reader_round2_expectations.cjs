'use strict';
// Exact reader-only inverse; the original route evidence remains independent.
const assert=require('node:assert/strict'),fs=require('node:fs'),crypto=require('node:crypto'),cp=require('node:child_process'),path=require('node:path');
const root=path.resolve(__dirname,'..'),read=p=>fs.readFileSync(path.join(root,p),'utf8'),fmt=x=>JSON.stringify(x,null,2)+'\n',hash=s=>crypto.createHash('sha1').update('blob '+Buffer.byteLength(s)+'\0').update(s).digest('hex');
const raw=read('.github/qa/editor138-phosphate-reader-round2-evidence.json');assert.equal(hash(raw),'e90c51b52a13dd6a50e73643da9fe5193c710e0d','fixed second-round phosphate prose');const f=JSON.parse(raw);
function slot(a,v){if(v.field==='lead')return [a,'lead'];assert.equal(v.field,'paragraph');const s=a.sections.filter(s=>s.id===v.section_id);assert.equal(s.length,1);return [s[0].paragraphs,v.index];}
function restoreArticle(a){const x=structuredClone(a),t=f.articles.find(t=>t.id===x.id);if(!t)return x;const active=t.edits.some(v=>{const [o,k]=slot(x,v);return o[k]===v.after;});if(!active)return x;
for(const v of t.edits){const [o,k]=slot(x,v);assert.equal(o[k],v.after,'exact reviewed reader edit '+t.id+' '+(v.section_id||'lead'));o[k]=v.before;}return x;}
function assertExact(t,a){const before=cp.execFileSync('git',['show',f.baseline+':'+t.path],{cwd:root,encoding:'utf8',maxBuffer:32*1024*1024});assert.equal(hash(before),t.original_blob);const expected=JSON.parse(before);
for(const v of t.edits){const [o,k]=slot(expected,v);assert.equal(o[k],v.before);assert.deepEqual(v.before.match(/\[\[[^\]]+\]\]/g),v.after.match(/\[\[[^\]]+\]\]/g));o[k]=v.after;}
assert.deepEqual(a,expected,'exact new prose and every inherited field');assert.equal(fmt(restoreArticle(a)),before,'whole original article recovered');}
function assertCurrent(){for(const t of f.articles){const a=JSON.parse(read(t.path));assertExact(t,a);for(const v of t.edits){const bad=structuredClone(a),[o,k]=slot(bad,v);o[k]+='UNREVIEWED';assert.throws(()=>assertExact(t,bad));}for(const mutate of [x=>x.sources.pop(),x=>x.topic_source_claims.pop(),x=>x.sections[0].source_keys.pop(),x=>x.geography_guide.summary+='UNREVIEWED']){const bad=structuredClone(a);mutate(bad);assert.throws(()=>assertExact(t,bad));}}
const catalog='data/long-running-routes.json';assert.equal(read(catalog),cp.execFileSync('git',['show',f.baseline+':'+catalog],{cwd:root,encoding:'utf8',maxBuffer:32*1024*1024}),'all 101 formal routes and sources unchanged');console.log('PASS two exact phosphate article edits (6 leaves), 14 negative controls, 101 unchanged routes and inherited sources');}
module.exports={f,restoreArticle,assertExact,assertCurrent};
