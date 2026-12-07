#!/usr/bin/env node
'use strict';
// Independent candidate check. Run at the candidate checkout:
// node scripts/test_editor95_lr04_t03_text.cjs
// Not wired into shared CI. Compare to the fixed original T03 baseline.
// Future real LR04 routes: T03-20 -> Madras, T03-21 -> Calcutta (1860 anchors).
// T03-22/23 explain return complaints/inquiry, never activate inbound routes in 1871/72.
// Use only separately verified actual route years <=1899; no placeholder links or route IDs.
// Existing section year is its event anchor, not the whole route's period.
const fs=require('node:fs'),path=require('node:path'),cp=require('node:child_process');
const root=path.resolve(__dirname,'..');
const base='b6d5e6ba943da7a963a674f4e082ff204c8e5eb2',article='data/stories/serial/e19-t03-indian-indenture-plantation-labour-1834-1899.json',index='data/stories/serial/index.json',test='scripts/test_editor95_lr04_t03_text.cjs';
const load=p=>JSON.parse(fs.readFileSync(path.join(root,p),'utf8'));
const original=p=>JSON.parse(cp.execFileSync('git',['show',base+':'+p],{cwd:root,encoding:'utf8',maxBuffer:32*1024*1024}));
function verify(oldStory,newStory,oldIndex,newIndex,chronologies){
 const check=(x,m)=>{if(!x)throw Error(m)},eq=(a,b,m)=>check(JSON.stringify(a)===JSON.stringify(b),m);
 const clone=x=>JSON.parse(JSON.stringify(x));
 const ids=["T03-20","T03-21","T03-22","T03-23"];
 const anchors=["E19-T03-1860-TRURO","E19-T03-1860-BELVEDERE","E19-T03-1871-NATAL-COMPLAINT","E19-T03-1872-NATAL-COMMISSION"];
 const years=[1860,1860,1871,1872];
 const newKeys=["19C-T03-NAT-BHANA","19C-T03-NAT-INK","19C-T03-NAT-BEALL","19C-T03-NAT-JOURNEY"];
 const strip=clone(newStory);
 check(newStory.id==="E19-T03-INDIAN-INDENTURE-PLANTATION-LABOUR-1834-1899"&&newStory.start_year===1834&&newStory.end_year===1899,"story scope");
 check(oldStory.sections.length===32&&newStory.sections.length===32&&newStory.topic_source_claims.length===32,"32 sections and claims");
 eq(newStory.sections.map(s=>s.id),oldStory.sections.map(s=>s.id),"unchanged section order");
 eq(newStory.sources.slice(0,oldStory.sources.length),oldStory.sources,"old sources unchanged");
 eq(newStory.sources.slice(oldStory.sources.length).map(s=>s.id),newKeys,"only four added sources");
 check(newStory.sources.length===35&&new Set(newStory.sources.map(s=>s.id)).size===35,"source uniqueness");
 for(const s of newStory.sources)check(s.url.startsWith("https://")&&s.access,"source URL/access "+s.id);
 const eventLinks=s=>s.sections.flatMap(sec=>[...sec.paragraphs.join("\n").matchAll(/\[\[([^\]|]+)\|([^\]\n]+)\]\]/g)].map(m=>m[0]));
 const eventIds=s=>eventLinks(s).map(l=>l.slice(2,l.indexOf("|")));
 eq(eventLinks(newStory),eventLinks(oldStory),"exact original event links and labels");
 check(eventIds(newStory).length===32&&new Set(eventIds(newStory)).size===32,"32 unique links");
 eq(newIndex,oldIndex,"shared index and publication status unchanged");
 const entry=newIndex.topics.find(t=>t.id===newStory.id);
 check(entry?.status==="published"&&entry.publication_review==="approved"&&entry.historical_end_year===1899,"existing approval retained");
 eq(eventIds(newStory).sort(),entry.event_ids.slice().sort(),"all anchors registered");
 const events=new Map(chronologies.flatMap(c=>c.events).map(e=>[e.id,e]));
 const allKeys=new Set(newStory.sources.map(s=>s.id));
 for(const s of newStory.sections)check(s.source_keys.every(k=>allKeys.has(k)),"section source resolution "+s.id);
 for(const c of newStory.topic_source_claims)check(c.source_keys.every(k=>allKeys.has(k)),"claim source resolution "+c.section_id);
 for(const [i,id] of ids.entries()){
  const oi=oldStory.sections.findIndex(s=>s.id===id),ci=oldStory.topic_source_claims.findIndex(c=>c.section_id===id);
  const o=oldStory.sections[oi],n=newStory.sections[oi],oc=oldStory.topic_source_claims[ci],nc=newStory.topic_source_claims[ci];
  check(n.narrative_chapter==="T03.4"&&n.period_start_year===years[i]&&n.period_end_year===years[i],"original event year "+id);
  check(events.get(anchors[i])?.year===years[i],"anchor resolves in chronology "+id);
  check(n.paragraphs.length===3&&n.paragraphs.every((p,j)=>p.startsWith(o.paragraphs[j])&&p.length>o.paragraphs[j].length),"preserve 3 original paragraph prefixes "+id);
  eq(n.source_keys.slice(0,o.source_keys.length),o.source_keys,"retain old section citations "+id);
  eq(nc.source_keys.slice(0,oc.source_keys.length),oc.source_keys,"retain old claim citations "+id);
  eq(n.source_keys,nc.source_keys,"claim and section citation agreement "+id);
  check(nc.claim.startsWith(oc.claim+"；"),"retain original claim "+id);
  strip.sections[oi]={...n,paragraphs:o.paragraphs,source_keys:o.source_keys};
  strip.topic_source_claims[ci]={...nc,claim:oc.claim,source_keys:oc.source_keys};
 }
 strip.sources=oldStory.sources;
 eq(strip,oldStory,"no unrelated field or paragraph changes");
 const p=id=>newStory.sections.find(s=>s.id===id).paragraphs.join("\n");
 for(const [id,terms] of Object.entries({"T03-20":["马德拉斯","Saxon","17船次","3船次","糖业","五年"],"T03-21":["加尔各答","Blenheim I","启运港","出生地","逐船轨迹仍不详"],"T03-22":["返程","1866年后","体罚","扣薪","申诉"],"T03-23":["1867—1873","1874","B组17船次全部来自加尔各答","马德拉斯13船次、加尔各答4船次","Suffolk","1896","1897","1898","不能把该组数量全部归到1899年"]})){
   for(const term of terms)check(p(id).includes(term),id+" missing "+term);
   check(!/LR04-|https?:\/\/|(?:19[0-9]\d|20[0-9]\d)年|(?:本轮研究|本轮任务|下轮补充|GIS|地图不应画|未伪称)/.test(p(id)),"no future route link, twentieth-century year or editorial note "+id);
 }
 return "PASS: 32 unchanged sections/anchors/claims; 4 expanded sections, 35 sources; existing approval, chronology years, exact scope and date limits";
}
const old=original(article),now=load(article),oi=original(index),ni=load(index);
const chron=['1860-1869','1870-1879'].map(d=>load('data/stories/serial/chronology-'+d+'.json'));
const changed=cp.execFileSync('git',['diff','--name-only',base,'HEAD'],{cwd:root,encoding:'utf8'}).trim().split('\n').filter(Boolean).sort();
if(JSON.stringify(changed)!==JSON.stringify([article,test].sort()))throw Error('candidate changed paths: '+changed.join(', '));
console.log(verify(old,now,oi,ni,chron));
for(const [label,mutate] of [
 ['fake route link',s=>s.sections.find(x=>x.id==='T03-20').paragraphs[0]+='[[LR04-MADRAS|未来入口]]'],
 ['unrelated section',s=>s.sections[0].paragraphs[0]+='越界'],
 ['century mismatch',s=>s.sections.find(x=>x.id==='T03-23').paragraphs[2]+='1901年'],
 ['missing source',s=>s.sources.pop()]
]){
 const bad=JSON.parse(JSON.stringify(now));mutate(bad);let rejected=false;
 try{verify(old,bad,oi,ni,chron)}catch(e){rejected=true;console.log('REJECT',label,e.message)}
 if(!rejected)throw Error('negative case passed: '+label);
}
