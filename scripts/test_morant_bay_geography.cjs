'use strict';
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const {execFileSync}=require('node:child_process');
const root=path.resolve(__dirname,'..'),read=p=>fs.readFileSync(path.join(root,p),'utf8'),load=p=>JSON.parse(read(p));
const base='0c80d9defa179728ff54953b197289b35ff76be4';
const storyPath='data/stories/serial/e19-t05-morant-bay-martial-law-crown-colony-1865-1879.json';
const story=load(storyPath),g=story.geography_guide;
const original=JSON.parse(execFileSync('git',['show',base+':'+storyPath],{cwd:root,encoding:'utf8'}));
const {geography_guide,...rest}=story;
assert.deepEqual(rest,original,'only optional guide may change');
const ch=load('data/stories/serial/chronology-1860-1869.json');
const meta=load('data/stories/serial/index.json').topics.find(t=>t.id===story.id);
assert.equal(meta.status,'published');
const sources=new Set(story.sources.map(s=>s.id));
const cite=keys=>assert(Array.isArray(keys)&&keys.length&&keys.every(k=>sources.has(k)));
assert.equal(g.schema,'atlas-story-geography-guide-v1');
assert(g.summary.length>=60&&g.summary.length<=180);
assert(g.summary.includes('排除金斯敦')&&g.summary.includes('村社请愿'));
cite(g.source_keys);
const expected=[
 ['E19-T05-1865-OCT10-PETITION',17.934921,-76.435375],
 ['E19-T05-1865-OCT17-GORDON-SURRENDER',17.997,-76.794],
 ['E19-T05-1865-OCT21-GORDON-TRIAL',17.881448,-76.409267],
 ['E19-T05-1865-OCT13-MARTIAL-LAW',null,null]
];
assert.deepEqual(g.places.map(p=>p.event_id),expected.map(e=>e[0]));
for(const [i,[id,lat,lng]] of expected.entries()){
 const p=g.places[i],e=ch.events.find(e=>e.id===id);
 assert(meta.event_ids.includes(id)&&e);
 assert.deepEqual(Object.keys(p).sort(),['event_id','label','note','source_keys']);
 assert(p.label.length<=40&&p.note.length<=60);
 cite(p.source_keys);
 assert.equal(e.year,1865);assert.equal(e.lat,lat);assert.equal(e.lng,lng);
 assert.equal(e.fill_authorized,false);assert.equal(e.territorial_claim,false);
 assert.equal(e.area_sqkm,null);
}
assert.deepEqual(Object.keys(g).sort(),['places','schema','source_keys','summary']);
console.log('PASS T05 geography: original article preserved, 3 sourced existing pins, 1 text-only jurisdiction, no new coordinates or boundaries');
