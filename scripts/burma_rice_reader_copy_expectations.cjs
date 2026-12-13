'use strict';
// Only the four independently pinned T011-1 reader paragraphs may be reversed.
const assert=require('node:assert/strict'),fs=require('node:fs'),cp=require('node:child_process'),crypto=require('node:crypto');
const blob=s=>crypto.createHash('sha1').update('blob '+Buffer.byteLength(s)+'\0').update(s).digest('hex');
const raw=fs.readFileSync('.github/qa/editor141-burma-rice-reader-copy.json','utf8');
assert.equal(blob(raw),'4afa17e61b3de8cef6f80424259645f1682ba0d5','fixed T011 reader copy evidence');
const f=JSON.parse(raw),fmt=x=>JSON.stringify(x,null,2)+'\n';
const joint=JSON.parse(fs.readFileSync('.github/qa/editor141-round2-joint-manifest.json','utf8')),rc=joint.rice_correction;
assert.equal(rc.prior_blob,f.revised_blob);assert.equal(rc.path,f.path);assert.equal(rc.section,'t011-2');assert.equal(rc.paragraph_index,2);
function restoreCorrection(d){const x=structuredClone(d);if(x.id!==f.story_id)return x;const s=x.sections.find(v=>v.id===rc.section);assert(s);const p=s.paragraphs[rc.paragraph_index];if(!p.includes(rc.after))return x;assert.equal(blob(fmt(x)),rc.corrected_blob,'approved one-sentence T011-2 bytes');assert(p.startsWith(rc.after));s.paragraphs[rc.paragraph_index]=p.replace(rc.after,rc.before);assert.equal(blob(fmt(x)),rc.prior_blob);return x;}
function section(d){const s=d.sections.filter(x=>x.id===f.section);assert.equal(s.length,1);return s[0];}
function restoreArticle(d){
 if(d.id!==f.story_id)return structuredClone(d);
 const x=restoreCorrection(d),s=section(x);
 if(JSON.stringify(s.paragraphs)!==JSON.stringify(f.after))return x;
 // Whole-file hashes keep every source, claim, event and other section fixed.
 assert.equal(blob(fmt(x)),f.revised_blob,'exact revised T011 bytes');
 s.paragraphs=structuredClone(f.before);
 assert.equal(blob(fmt(x)),f.original_blob,'exact original T011 bytes');
 return x;
}
function restoreRaw(raw){const d=JSON.parse(raw),r=restoreArticle(d);if(JSON.stringify(d)===JSON.stringify(r))return raw;
 assert.equal(raw,fmt(d),'canonical revised T011 bytes');return fmt(r);}
function assertCurrent(){
 const before=cp.execFileSync('git',['show',f.baseline+':'+f.path],{encoding:'utf8',maxBuffer:32*1024*1024}),after=fs.readFileSync(f.path,'utf8');
 assert.equal(blob(before),f.original_blob);assert.equal(blob(after),rc.corrected_blob);assert.equal(blob(fmt(restoreCorrection(JSON.parse(after)))),f.revised_blob);
 assert.deepEqual(section(JSON.parse(before)).paragraphs,f.before);
 assert.deepEqual(section(JSON.parse(after)).paragraphs,f.after);
 assert.equal(restoreRaw(after),before);
 return {before,after};
}
module.exports={f,rc,restoreCorrection,restoreArticle,restoreRaw,assertCurrent,blob};
