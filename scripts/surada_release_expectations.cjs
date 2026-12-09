'use strict';
// Exact independent T064 prose increment; never admit a changed event, map or other section.
const assert=require('node:assert/strict'),crypto=require('node:crypto'),cp=require('node:child_process');
const path='data/stories/serial/e20-t064-mauritius-sugar-land-indenture-1900-1968.json',base='54317ba0a81c67cf69051aea28b04c7835debaf6',before='34e4ff5ef564dfecac458431b9c208dbc6d43753',after='d9ae3bbef4dfbda08b3ce29a3dce462bd01b4069';
const hash=raw=>crypto.createHash('sha1').update('blob '+Buffer.byteLength(raw)+'\0').update(raw).digest('hex');
function restoreRaw(p,raw){if(p!==path)return raw;const h=hash(raw);if(h===before)return raw;assert.equal(h,after,'exact complete Surada article required');const original=cp.execFileSync('git',['show',base+':'+path],{encoding:'utf8',maxBuffer:32*1024*1024});assert.equal(hash(original),before);return original;}
function restoreData(p,obj){return p===path?JSON.parse(restoreRaw(p,JSON.stringify(obj,null,2)+'\n')):obj;}
function checkScope(changed,baseline){require('./ryan_markets_release_expectations.cjs').checkScope(changed,baseline);if(!changed.includes(path))return;const raw=require('node:fs').readFileSync(path,'utf8'),original=cp.execFileSync('git',['show',baseline+':'+path],{encoding:'utf8',maxBuffer:32*1024*1024});assert.equal(hash(original),before,'scope baseline must be pre-Surada');assert.equal(restoreRaw(path,raw),original);assert.equal(hash(raw),after,'only the exact approved Surada update');changed.splice(changed.indexOf(path),1);}
module.exports={path,restoreRaw,restoreData,checkScope};
