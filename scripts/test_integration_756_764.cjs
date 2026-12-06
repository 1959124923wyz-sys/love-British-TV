'use strict';
// QA-only: compare pinned original drafts, never moving a branch or deploying.
const assert=require('node:assert/strict'),fs=require('node:fs'),{execFileSync}=require('node:child_process');
const BASE="e96e99a33d08c4d23cf41921db3e6f30f2e1d0e9";
const REFS={
  "756": "842d29a64c5be1a1aafcb9d3c35b2359ff5a2131",
  "757": "9d11d4819d80e5134fd2603da5bc382351844333",
  "758": "d0267cac1ebefd9e7e4d4b4c1e40d2dbfd2b69b8",
  "759": "5fd2c290612dc146061579cc45dc604a998c2c42",
  "760": "3439b26947f9afa1569f8a7cd97be93f12efcdee",
  "761": "f07d14b19139f6c99b5ef033709ddcfc534e1154",
  "762": "f7faab516f691a45a274b07df281e592fd711be8",
  "763": "f68433d2b5f204f40ea0f3b76bd34e99c0dd0e06",
  "764": "895ac5abd0d28b0053dad1d9c9dcea6f13000540"
};
const git=(...args)=>execFileSync('git',args,{encoding:'utf8',maxBuffer:32*1024*1024});
const read=(ref,p)=>git('show',ref+':'+p);
const load=(ref,p)=>JSON.parse(read(ref,p));
const changed=ref=>git('diff','--name-only','-z',BASE,ref).split('\0').filter(Boolean);
const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
const keymap=(arr,key)=>{const m=new Map(arr.map(x=>[x[key],x]));assert.equal(m.size,arr.length,'duplicate '+key);return m;};
const byPath=new Map();
for(const [n,ref] of Object.entries(REFS))for(const p of changed(ref)){if(!byPath.has(p))byPath.set(p,[]);byPath.get(p).push(n)}
assert.equal(byPath.size,132);
assert.equal([...byPath.values()].filter(v=>v.length>1).length,21);
const d='data/stories/serial/';
let records=0,addedEvents=0,sourceAdds=0;
function unionKeyed(base,heads,actual,key,label){
  const bm=keymap(base,key),am=keymap(actual,key),want=new Map(bm),touched=new Set();
  for(const h of heads){
    const hm=keymap(h,key);
    assert.deepEqual(h.filter(x=>bm.has(x[key])).map(x=>x[key]),base.map(x=>x[key]),label+' draft base order');
    for(const [id,v] of hm){if(eq(v,bm.get(id)))continue;assert(!touched.has(id),label+' competing edit '+id);touched.add(id);want.set(id,v)}
  }
  assert.deepEqual(actual.filter(x=>bm.has(x[key])).map(x=>x[key]),base.map(x=>x[key]),label+' base order');
  assert.equal(am.size,want.size,label+' count');
  for(const [id,v] of want)assert.deepEqual(am.get(id),v,label+' '+id);
  records+=touched.size;
  return [...touched];
}
const exactRead=(p,ref)=>assert.equal(fs.readFileSync(p,'utf8'),read(ref,p),p);
for(const [p,ns] of byPath){
  if(p===d+'index.json'||(p.startsWith(d+'chronology-')&&ns.length>1)){
    const b=load(BASE,p),hs=ns.map(n=>load(REFS[n],p)),a=JSON.parse(fs.readFileSync(p,'utf8'));
    for(const k of Object.keys(b)){
      if(!Array.isArray(b[k])){assert.deepEqual(a[k],b[k],p+' '+k);continue}
      const expectedHeads=hs.map(h=>h[k]);
      // The two Indian Ocean articles insert new anchors before independence; reorder index only, never drop IDs.
      if(k==='topics')for(const h of expectedHeads)for(const t of h.filter(t=>/^E20-T06[45]-/.test(t.id))){
        const original=load(REFS[761],t.article_file),links=[...new Set(original.sections.flatMap(z=>z.paragraphs.flatMap(p=>[...p.matchAll(/\[\[([A-Z0-9-]+)\|/g)].map(m=>m[1]))))];
        if(eq(t, b.topics.find(v=>v.id===t.id)))continue;
        assert.deepEqual([...links].sort(),[...t.event_ids].sort());t.event_ids=links;
      }
      const ids=unionKeyed(b[k],expectedHeads,a[k],'id',p+' '+k);
      if(k==='events'){
        const src=new Set(a.sources.map(s=>s.id)),old=keymap(b.events,'id');
        for(const id of ids){
          const e=a.events.find(x=>x.id===id);
          assert(e.source_ids.every(s=>src.has(s)),id+' source missing');
          if(old.has(id)){const v=old.get(id);for(const k of Object.keys({...v,...e}))if(!['description','short_description','date_label','source_ids'].includes(k))assert.deepEqual(e[k],v[k],id+' protected '+k)}
          else{addedEvents++;assert(e.year>=b.period.from&&e.year<=b.period.to);assert.equal(e.territorial_claim,false);assert.equal(e.fill_authorized,false);assert.equal(e.area_sqkm,null)}
        }
      }
      if(k==='sources')sourceAdds+=a[k].length-b[k].length;
      if(k==='topics'){
        const old=keymap(b.topics,'id');
        for(const id of ids){const t=a.topics.find(x=>x.id===id);if(old.has(id)){const v=old.get(id);for(const k of ['status','publication_review','public_preview'])assert.deepEqual(t[k],v[k],id+' '+k);for(const k of ['event_ids','review_event_ids'])assert((v[k]||[]).every(x=>t[k].includes(x)),id+' existing anchor')}else{assert.equal(t.status,'editorial_review');assert.equal(t.publication_review,'not_submitted')}}
      }
    }
    continue;
  }
  if([d+'e6-t07-barbados.json',d+'e6-t07-leeward-kalinago-colonial-wars.json'].includes(p)){
    const b=load(BASE,p),hs=ns.map(n=>load(REFS[n],p)),a=JSON.parse(fs.readFileSync(p,'utf8'));
    const keyed={sections:'id',sources:'id',topic_source_claims:'claim_id'};
    for(const k of Object.keys(b)){
      if(keyed[k])unionKeyed(b[k],hs.map(h=>h[k]),a[k],keyed[k],p+' '+k);
      else{const edits=hs.filter(h=>!eq(h[k],b[k]));assert(edits.length<=1||edits.every(h=>eq(h[k],edits[0][k])));assert.deepEqual(a[k],edits.length?edits[0][k]:b[k],p+' '+k)}
    }
    const links=x=>x.sections.flatMap(s=>s.paragraphs.flatMap(p=>[...p.matchAll(/\[\[([^|]+)\|/g)].map(m=>m[1])));
    assert.deepEqual(links(a),links(b),p+' original anchors');
    const src=new Set(a.sources.map(s=>s.id));
    for(const s of a.sections){const old=b.sections.find(x=>x.id===s.id);assert(old.paragraphs.every(p=>s.paragraphs.some(q=>q.includes(p))));assert(s.source_keys.every(k=>src.has(k)))}
    for(const c of a.topic_source_claims)assert(c.source_keys.every(k=>src.has(k)));
    continue;
  }
  if(p==='index.html'){
    const b=read(BASE,p).split('\n'),m=read(REFS[760],p).split('\n');let want=read(REFS[758],p);
    const additions=m.filter(l=>!b.includes(l));assert.equal(additions.length,2);assert(!b.some(l=>!m.includes(l)));
    for(const line of additions){assert(line.includes('atlas-mobile-narrow'));const prev=m[m.indexOf(line)-1];assert(want.includes(prev+'\n'));want=want.replace(prev+'\n',prev+'\n'+line+'\n')}
    assert.equal(fs.readFileSync(p,'utf8'),want);continue;
  }
  if(p==='scripts/test_early_atlantic_land.cjs'){
    let want=read(REFS[759],p);
    for(const [id,old,count] of [['E6-T07-LEEWARD',33,34],['E6-T07-BARBADOS',26,27]])want=want.replace(new RegExp('("id": "'+id+'",\\s+"sections": \\d+,\\s+"paragraphs": )'+old+'(,)'),(_m,a,b)=>a+count+b);
    assert.equal(fs.readFileSync(p,'utf8'),want);continue;
  }
  if(p===d+'e18-a06-jamaica-punishment-laws-1718-1788.json'){
    const want=load(REFS[ns.includes('758')?'758':ns[0]],p),src=load(REFS[762],d+'chronology-preview-jamaica-1700-1799.json').sources.find(z=>z.id==='CAR26-TACKY');
    want.sources.push({...src,label:'英国历史研究所｜Colonial History Collections（殖民史馆藏导览）'});want.sections.find(z=>z.id==='control').source_keys.push(src.id);assert.deepEqual(JSON.parse(fs.readFileSync(p,'utf8')),want);continue;
  }
  if(p==='scripts/browser_reading_navigation.py'){
    const old=read(REFS[758],p),actual=fs.readFileSync(p,'utf8');
    const target='    driver.find_element(By.CSS_SELECTOR,\'[data-story-open="cabot-bristol-atlantic-voyages-1496-1498"]\').click()';
    assert(old.includes(target));assert(actual.includes('WebDriverWait(driver,10).until(visible_cabot_button).click()'));
    assert.equal(git('hash-object',p).trim(),'437753781a15f7e79f0d8e5e431d7276e07cc16b');continue;
  }
  if(p==='scripts/test_19c_t46_australian_frontier.cjs'){
    const old=read(REFS[764],p),needle="for(const t of ['E19-T15-INDIA-1857-REPRISALS','E19-T26-OPIUM-WARS-CHINA-TREATY-PORTS'])if(notice.find(x=>x.id===t))assert.equal(notice.find(x=>x.id===t).status,'editorial_review','never prematurely approve unrelated T15/T26');";
    assert(old.includes(needle));assert.equal(fs.readFileSync(p,'utf8'),old.replace(needle,"for(const id of ['E19-T15-INDIAN-UPRISING-REPRISALS','E19-T26-OPIUM-WARS-CHINA-TREATY-PORTS'])assert(notice.some(x=>x.id===id&&x.status==='published'&&x.publication_review==='approved'),'preserve already approved topic on pinned main '+id);"));continue;
  }
  if(p===d+'e19-t10-irish-famine-evictions-estates-1842-1861.json'){
    const want=read(REFS[ns.includes('758')?'758':ns[0]],p);
    const before='1846年工赈欠薪抗议与地方施粥',after='1846年卡赫拉工赈工人到斯基伯林追讨欠薪';
    assert.equal(want.split(before).length,2);
    assert.equal(fs.readFileSync(p,'utf8'),want.replace(before,after));continue;
  }
  if(p===d+'e19-t05-morant-bay-martial-law-crown-colony-1865-1879.json'){
    // Child draft extends only the optional guide; all original integrated history stays exact.
    const a=JSON.parse(fs.readFileSync(p,'utf8')),want=load(REFS[ns.includes('758')?'758':ns[0]],p);
    assert.equal(a.geography_guide?.schema,'atlas-story-geography-guide-v1');
    delete a.geography_guide;
    assert.deepEqual(a,want,p+' original integrated article');
    continue;
  }
  exactRead(p,REFS[ns.includes('758')?'758':ns[0]]);
}
// Even if the Jamaica article is not a draft-changed path, verify the exact source registration from its event dataset.
{
 const p=d+'e18-a06-jamaica-punishment-laws-1718-1788.json',want=load(byPath.has(p)?REFS[byPath.get(p)[0]]:BASE,p),src=load(REFS[762],d+'chronology-preview-jamaica-1700-1799.json').sources.find(z=>z.id==='CAR26-TACKY');
 assert(src);want.sources.push({...src,label:'英国历史研究所｜Colonial History Collections（殖民史馆藏导览）'});want.sections.find(z=>z.id==='control').source_keys.push(src.id);assert.deepEqual(JSON.parse(fs.readFileSync(p,'utf8')),want);
}
{
 const p=d+'e18-b03-b06-bengal-awadh-company-revenue-1756-1765.json',want=load(BASE,p),src=load(REFS[763],d+'chronology-preview-bengal-1750-1779.json').sources.find(z=>z.id==='SA26-DIWANI-GEOGRAPHY');
 assert(src);want.sources.push(src);want.sections.find(z=>z.id==='allahabad').source_keys.push(src.id);assert.deepEqual(JSON.parse(fs.readFileSync(p,'utf8')),want);
}
assert.equal(addedEvents,29,'shared decade additions'); // 1950:8,1960:7,1970:9,1980:3,1860:2
assert.equal(sourceAdds,60,'shared decade source additions');
const html=fs.readFileSync('index.html','utf8'),reader=fs.readFileSync('js/history-stories.js','utf8'),app=fs.readFileSync('app.js','utf8');
new Function(reader);new Function(app);
assert(reader.includes('storyGeographyHtml(article)+relatedMarkup+storyChronologyHtml(article)+quantitativeHistoryHtml(article)+'));
assert(html.indexOf('src="js/history-stories.js?')<html.indexOf('src="js/atlas-mobile-narrow.js?'));
console.log('PASS pinned integration: 132 original paths, 21 shared paths; '+records+' keyed record edits; '+addedEvents+' shared-decade new events, '+sourceAdds+' shared-decade source registrations; original draft changes verified.');
