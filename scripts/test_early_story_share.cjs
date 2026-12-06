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
const serial=read('data/stories/serial/index.json').topics.filter(t=>t.status==='published'&&t.publication_review==='approved'&&Number(t.origin_year)<1700);
const metas=new Map([...legacy,...serial].map(t=>[t.id,t]));
const links=new Map();
for(const [story,meta] of metas)for(const event of meta.event_ids||[]){
  const choices=links.get(event)||[];if(!choices.includes(story))choices.push(story);links.set(event,choices);
}
const events=new Map(['1497-1509','1560-1569','1580-1589','1600-1609'].flatMap(period=>read('data/atlas-'+period+'.json').events.map(e=>[e.id,e])));
events.set('bad-prehistory',{year:1496});links.set('bad-prehistory',[id]);
events.set('future',{year:1600});links.set('future',[id]);
const f=new Function('publicEarlyStories','storyMeta','storyByEvent','eventInMemory',source.slice(start,end)+'\nreturn {parseStoryShare,storyShareUrl,validStoryShare};')(new Set(metas.keys()),metas,links,e=>events.get(e));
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
for(const q of ['?year=1497','?year=1497&story=x&event=x&event=y','?year=1496&story=x&event=x','?year=1700&story=x&event=x','?year=1568x&story=x&event=x','?year=1568&story=%3Cscript%3E&event=x'])assert.equal(f.parseStoryShare(root+q),null,q);
assert(source.includes("workspace.dataset.atlasReady!=='true'"));
assert(source.includes('init().then(restoreSharedStory)'));
console.log('PASS early share URL, real event gates, public manifest and first-frame rules');
