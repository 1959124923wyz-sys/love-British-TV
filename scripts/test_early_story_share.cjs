'use strict';
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const source=fs.readFileSync(path.join(__dirname,'../js/history-stories.js'),'utf8');
new Function(source);
const start=source.indexOf('function parseStoryShare('),end=source.indexOf('function replaceStoryAddress(');
assert(start>=0&&end>start);
const id='cabot-bristol-atlantic-voyages-1496-1498',hawk='hawkins-lovell-atlantic-enslavement-1562-1569';
// Use the actual public manifests and chronology, not a permissive event-only mock.
const read=rel=>JSON.parse(fs.readFileSync(path.join(__dirname,'..',rel),'utf8'));
const legacy=read('data/stories/index.json').stories;
const serial=read('data/stories/serial/index.json').topics;
const drafts18=read('data/stories/serial/preview-18c-index.json').stories;
const approved=serial.filter(t=>t.status==='published'&&t.publication_review==='approved'&&!t.public_preview&&Number(t.origin_year)<=1999);
const metas=new Map([...legacy,...serial,...drafts18].map(t=>[t.id,t]));
const shareable=new Set([...legacy.filter(t=>t.status==='published'||t.status==='pilot'),...approved].map(t=>t.id));
const links=new Map();
for(const [story,meta] of metas)for(const event of meta.event_ids||[]){
  const choices=links.get(event)||[];if(!choices.includes(story))choices.push(story);links.set(event,choices);
}
const events=new Map(['1497-1509','1560-1569','1580-1589','1600-1609'].flatMap(period=>read('data/atlas-'+period+'.json').events.map(e=>[e.id,e])));
for(const file of ['chronology-preview-cape-1795-1799.json','chronology-1840-1849.json','chronology-1890-1899.json','chronology-1900-1909.json','chronology-1950-1959.json','chronology-1990-1999.json']){
  for(const event of read('data/stories/serial/'+file).events)events.set(event.id,event);
}
events.set('bad-prehistory',{year:1496});links.set('bad-prehistory',[id]);
events.set('future',{year:1600});links.set('future',[id]);
const f=new Function('publicShareStories','storyMeta','storyByEvent','eventInMemory',source.slice(start,end)+'\nreturn {parseStoryShare,storyShareUrl,validStoryShare};')(shareable,metas,links,e=>events.get(e));
const root='https://example.org/love-British-TV/';
const state={year:1497,story:id,event:'bristol-sail-1497'};
const link=f.storyShareUrl(root+'?review18c=1&other=x#old',state,true);
assert.equal(link.pathname,'/love-British-TV/');assert.equal(link.hash,'');assert.equal(link.searchParams.has('review18c'),false);
assert.deepEqual(f.parseStoryShare(link.href),state);assert(f.validStoryShare(state));
assert.equal(f.storyShareUrl(root+'?other=x',state).searchParams.get('other'),'x');
assert(f.validStoryShare({...state,event:'patent-1496'}));
assert(f.validStoryShare({year:1568,story:hawk,event:'1560S-E021'}));
assert(f.validStoryShare({year:1606,story:'E6-T05',event:'1600S-E018'}));
// This is a real, already-occurred public event belonging to another story.
// The old existence-only guard returned true even though the pair was unrelated.
const mismatch={year:1568,story:hawk,event:'bristol-sail-1497'};
assert.equal(events.get(mismatch.event).year,1497);
assert.deepEqual(links.get(mismatch.event),[id]);
assert(metas.has(hawk));
assert(!f.validStoryShare(mismatch),'past Cabot event cannot anchor the unrelated Hawkins story');
assert(!f.validStoryShare({year:1497,story:hawk,event:'1560S-E021'}),'correct pair still cannot reveal a future origin');
// Real shared 1586 event: both independently registered stories must remain valid.
const shared='1580S-E029',sharedStories=['munster-desmond-1579-1586','munster-plantation-land-grants-and-aftermath-1584-1589'];
assert.equal(events.get(shared).year,1586);
assert.deepEqual([...links.get(shared)].sort(),[...sharedStories].sort());
for(const story of sharedStories)assert(f.validStoryShare({year:1586,story,event:shared}),story);
assert(!f.validStoryShare({year:1586,story:hawk,event:shared}),'a multi-linked event still cannot anchor an unrelated story');
for(const s of [{...state,event:'bad-prehistory'},{...state,event:'future'},{...state,event:'unknown'},{...state,story:'research-only'}])assert(!f.validStoryShare(s));
for(const q of ['?year=1497','?year=1497&story=x&event=x&event=y','?year=1496&story=x&event=x','?year=2000&story=x&event=x','?year=1568x&story=x&event=x','?year=1568&story=%3Cscript%3E&event=x'])assert.equal(f.parseStoryShare(root+q),null,q);
// Later examples must have real membership, real chronology and the correct release status.
const modern=[
  [1847,'E19-T10-IRISH-FAMINE-EVICTIONS-ESTATES','E19-IR-1847-QUARTER-ACRE-RULE'],
  [1959,'E20-KEN-HOLA','E20-KEN-LAW59'],
  [1999,'E20-T089-PACIFIC-NUCLEAR-COMMUNITIES-1957-1999','E20-T089-ACT']
];
for(const [year,story,event] of modern){
  assert.equal(metas.get(story).status,'published');
  assert.equal(metas.get(story).publication_review,'approved');
  assert.equal(events.get(event).year,year);
  assert(links.get(event).includes(story));
  const state={year,story,event};
  assert.deepEqual(f.parseStoryShare(f.storyShareUrl(root,state,true).href),state);
  assert(f.validStoryShare(state),story);
  assert(!f.validStoryShare({...state,event:'bristol-sail-1497'}),'unrelated past event cannot anchor '+story);
  assert(!f.validStoryShare({...state,year:year-1}),'future event rejected');
}
for(const [year,story,event] of [
  [1795,'E18-T25-CAPE-INVASION-KHOEKHOE-XHOSA-1795-1799','E18C-CAP-1795-SIMONS-BAY-BRITISH-FLEET'],
  [1892,'E19-BENIN-PALACE-LOOTING','E19-BEN-1892-TREATY'],
  [1903,'E20-T065-SEYCHELLES-PLANTATIONS-LABOUR-EXILE-1900-1976','E20-T065-CROWN03']
]){
  assert.equal(events.get(event).year,year);
  assert(links.get(event).includes(story));
  assert.notEqual(metas.get(story).status,'published');
  assert(!f.validStoryShare({year,story,event}),'unpublished story excluded: '+story);
}
assert(!f.validStoryShare({year:1700,story:sharedStories[0],event:shared}),'legacy pilot retains only its original sharing range');
assert(!f.validStoryShare({...state,year:2000}),'upper bound enforced independently of URL parsing');
assert.deepEqual(f.parseStoryShare(root+'?year=1700&story=x&event=x'),{year:1700,story:'x',event:'x'});
assert(source.includes("workspace.dataset.atlasReady!=='true'"));
assert(source.includes('init().then(restoreSharedStory)'));
console.log('PASS early share URL, real event gates, public manifest and first-frame rules');

const resumeStart=source.indexOf('function sameReadingShare('),resumeEnd=source.indexOf('function captureReadingPosition(');
assert(resumeStart>=0&&resumeEnd>resumeStart);
const payload={share:state,scroll:2500,section:{id:'story-section-example',offset:32},chronologyExpanded:true,chronologyScroll:120};
const key='atlas.reader.reload.v1';
let stored=JSON.stringify(payload),kind='reload';
const fakeWindow={sessionStorage:{getItem:k=>{assert.equal(k,key);return stored;},removeItem:k=>{assert.equal(k,key);stored=null;}},performance:{getEntriesByType:()=>[{type:kind}]}};
const resume=new Function('window','READING_RESUME_KEY',source.slice(resumeStart,resumeEnd)+'\nreturn {takeTabReadingPosition,matchingTabReading};')(fakeWindow,key);
assert.deepEqual(resume.takeTabReadingPosition(),payload);
assert.equal(stored,null,'snapshot is consumed');
assert.equal(resume.takeTabReadingPosition(),null);
for(const type of ['navigate','back_forward']){
  stored=JSON.stringify(payload);kind=type;assert.equal(resume.takeTabReadingPosition(),null);assert.equal(stored,null);
}
kind='reload';stored='invalid json';assert.equal(resume.takeTabReadingPosition(),null);assert.equal(stored,null);
assert.deepEqual(resume.matchingTabReading(state,payload),payload);
for(const mismatch of [{...state,year:1498},{...state,story:hawk},{...state,event:'patent-1496'}])assert.equal(resume.matchingTabReading(mismatch,payload),null);
for(const bad of [{...payload,scroll:-1},{...payload,chronologyScroll:Infinity},{...payload,section:{id:'other',offset:0}},{...payload,section:{id:'story-section-x',offset:-3}},{...payload,chronologyExpanded:'true'}])assert.equal(resume.matchingTabReading(state,bad),null);
Object.defineProperty(fakeWindow,'sessionStorage',{get(){throw new Error('denied')}});
assert.equal(resume.takeTabReadingPosition(),null);
assert(!source.includes('localStorage'),'no persistent reading-history store');
assert(source.includes("window.addEventListener('pagehide',saveTabReadingPosition)"));
console.log('PASS tab-session snapshot: consume once, reload only, exact share identity, malformed/blocked storage');
