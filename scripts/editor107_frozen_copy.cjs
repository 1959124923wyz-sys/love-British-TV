'use strict';
const assert=require('node:assert/strict');
const ledger=require('./editor107_frozen_copy.json');
function normalize(path,actual){
 const value=structuredClone(actual);
 for(const row of ledger.files[path]||[]){
  const keys=row.path;
  if(row.anchor)assert.equal(value[keys[0]][keys[1]].id,row.anchor,'frozen anchor '+path);
  let parent=value;for(const k of keys.slice(0,-1))parent=parent[k];
  const key=keys.at(-1);
  assert([row.before,row.after].includes(parent[key]),'unreviewed copy '+path+' '+keys.join('.'));
  parent[key]=row.before;
 }
 return value;
}
module.exports={normalize};
