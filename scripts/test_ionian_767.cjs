const assert=require('node:assert/strict'),fs=require('node:fs'),{execFileSync}=require('node:child_process');
const base='4e07edc86373a584ba3308f990e1671eef335d92',ap='data/stories/serial/e19-e79-ionian-protectorate-1864.json',cp='data/stories/serial/chronology-1860-1869.json',ip='data/stories/serial/index.json';
const read=p=>JSON.parse(fs.readFileSync(p,'utf8')),old=p=>JSON.parse(execFileSync('git',['show',base+':'+p],{maxBuffer:32*1024*1024}).toString());
const a=read(ap),c=read(cp),i=read(ip),t=i.topics.find(t=>t.id===a.id),ids=t.event_ids,by=new Map(a.sources.map(s=>[s.id,s]));
assert.deepEqual(i,old(ip));assert.equal(t.status,'editorial_review');assert.equal(t.publication_review,'not_submitted');assert.notEqual(t.public_preview,true);
assert.equal(by.size,a.sources.length);assert(a.sources.every(s=>s.label&&s.url.startsWith('https://')));
assert.deepEqual(a.sections.flatMap(s=>s.paragraphs.flatMap(p=>[...p.matchAll(/\[\[([A-Z0-9-]+)\|/g)].map(m=>m[1]))),ids);
for(const s of [...a.sections,...a.topic_source_claims,a.geography_guide,...a.geography_guide.places])assert(s.source_keys.every(k=>by.has(k)));
assert.deepEqual(a.geography_guide.places.map(p=>p.event_id),ids);
const prev=old(cp);assert.deepEqual(c.events.filter(e=>!ids.includes(e.id)),prev.events.filter(e=>!ids.includes(e.id)));
for(const e of c.events.filter(e=>ids.includes(e.id))){const o=prev.events.find(x=>x.id===e.id);for(const k of Object.keys(o).filter(k=>!['description','short_description','date_label','source_ids'].includes(k)))assert.deepEqual(e[k],o[k],k);assert(e.source_ids.every(k=>by.has(k)&&c.sources.some(s=>s.id===k)));assert.equal(e.lat,null);assert.equal(e.lng,null);assert.equal(e.fill_authorized,false);}
assert.deepEqual(c.routes,prev.routes);assert.deepEqual(c.sources.slice(0,prev.sources.length),prev.sources);
assert.equal(c.events.find(e=>e.id===ids[1]).date_label,'1864年6月2日（希腊旧历5月21日）');
assert(a.sections[0].paragraphs.join('').includes('第V—VI条'));assert(a.sections[2].paragraphs.join('').includes('1859年1月29日'));
assert(a.sections[1].paragraphs.join('').includes('一年内'));assert(a.sections[1].source_keys.includes('E19-E79-IO-C1817'));
console.log('PASS Ionian primary evidence, two text-only guide nodes, chronology isolation, unchanged review and map permissions');
