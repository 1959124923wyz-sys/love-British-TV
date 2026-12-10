'use strict';
// The no-store catalog and a cacheable contract must never reuse a URL for different contract bytes.
const assert=require('node:assert/strict'),crypto=require('node:crypto'),fs=require('node:fs'),cp=require('node:child_process');
const blobHash=s=>crypto.createHash('sha1').update('blob '+Buffer.byteLength(s)+'\0').update(s).digest('hex');
const script='js/long-route-contract.js';
const expectedUrl=contract=>script+'?v=blob-'+blobHash(contract);
function assertVersion(html,contract){
 const urls=Array.from(html.matchAll(/<script\b[^>]*\bsrc=["']([^"']+)["'][^>]*>/gi),m=>m[1]).filter(u=>u.split(/[?#]/)[0]===script);
 assert.deepEqual(urls,[expectedUrl(contract)],'long-route contract cache URL must match its exact bytes; update index.html when changing the contract');
}
// Exact historical inverse for this one reviewed cache correction, not a blanket HTML exemption.
const oldUrl="js/long-route-contract.js?v=editor94-20261207-v1-corridor-v2",newUrl="js/long-route-contract.js?v=blob-0c254e80886f53c5da79bddeb8f4a690c718eba2";
const oldIndexBlob='f463276f49452f72e8f84e9d32216ad2429008b6';
function restoreIndex(html){
 html=require('./burma_rice_second_release_expectations.cjs').restoreCode('index.html',html);
 assert.equal(html.split(newUrl).length,2,'one exact editor148 resource URL');
 const restored=html.replace(newUrl,oldUrl);
 assert.equal(blobHash(restored),oldIndexBlob,'only the exact reviewed cache URL change');
 return restored;
}
function checkScope(changed,baseline){
 if(!changed.includes('index.html'))return;
 assert.equal(changed.filter(p=>p==='index.html').length,1);
 const before=cp.execFileSync('git',['show',baseline+':index.html'],{encoding:'utf8',maxBuffer:32*1024*1024});
 if(blobHash(before)!==oldIndexBlob)return;
 assert.equal(restoreIndex(fs.readFileSync('index.html','utf8')),before);
 changed.splice(changed.indexOf('index.html'),1);
}
module.exports={assertVersion,expectedUrl,restoreIndex,checkScope,blobHash};
