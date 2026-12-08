'use strict';
// Each group's immutable evidence remains independent. Only its exact increment
// can be removed; the combined release must restore the entire published catalog.
const assert=require('node:assert/strict'),fs=require('node:fs'),cp=require('node:child_process'),crypto=require('node:crypto'),path=require('node:path');
const baseline='b5dbe4eff67585f02fc77946b9c454d65ead399e',catalogPath='data/long-running-routes.json';
const groups=()=>[require('./caribbean_release_expectations.cjs'),require('./malaya_release_expectations.cjs'),require('./gold_coast_cocoa_release_expectations.cjs')];
function restoreCatalog(d){return groups().reduce((x,h)=>h.restoreCatalog(x),require('./gambia_release_expectations.cjs').restoreCatalog(d));}
function assertCurrentIncrement(){
 const raw=cp.execFileSync('git',['show',baseline+':'+catalogPath],{encoding:'utf8',maxBuffer:32*1024*1024});
 assert.equal(crypto.createHash('sha1').update('blob '+Buffer.byteLength(raw)+'\0').update(raw).digest('hex'),'411da98129a997da4d0845f1b7873e5eb31e3077');
 const old=JSON.parse(raw),live=JSON.parse(fs.readFileSync(path.resolve(__dirname,'..',catalogPath),'utf8'));
 const expected=structuredClone(old);
 for(const h of groups()){expected.routes.push(...h.f.routes);expected.sources.push(...h.f.sources);}
 assert.equal(expected.routes.length,37);assert.equal(new Set(expected.routes.map(r=>r.id)).size,37);
 assert.equal(new Set(expected.sources.map(s=>s.id)).size,expected.sources.length);
 const gambia=require('./gambia_release_expectations.cjs');
 assert.deepEqual(gambia.restoreCatalog(live),expected,'all 27 published routes and 10 fixed increments in exact order');
 assert(gambia.assertCurrentIncrement());
 assert.deepEqual(restoreCatalog(live),old);
 for(const h of groups())assert(h.assertCurrentIncrement());
 return true;
}
function tradeArticlePaths(){return [...groups().slice(1).map(h=>{assert(h.assertCurrentIncrement());return h.f.article_file;}),...require('./gambia_release_expectations.cjs').articlePaths()];}
function articlePaths(){assertCurrentIncrement();return [...groups().map(h=>h.f.article_file),...require('./gambia_release_expectations.cjs').articlePaths()];}
module.exports={baseline,restoreCatalog,assertCurrentIncrement,tradeArticlePaths,articlePaths};
