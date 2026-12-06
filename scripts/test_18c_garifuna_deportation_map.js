#!/usr/bin/env node
'use strict';
const A=require('node:assert/strict'),F=require('node:fs'),P=require('node:path'),root=P.resolve(__dirname,'..'),rd=p=>F.readFileSync(P.join(root,p),'utf8'),J=p=>JSON.parse(rd(p));
const d=J('data/stories/serial/chronology-preview-garifuna-1763-1797.json'),story=J('data/stories/serial/e18-t05-garifuna-forced-exile-1763-1797.json'),index=J('data/stories/serial/preview-18c-index.json'),raw=J('research/18c/consolidated/series/T05.json'),geo=J('research/continuity/1763-1797-garifuna/BRITISH_GARIFUNA_EXILE_LAND_CONTROL_TRANSITIONS.json'),published=J('data/stories/serial/index.json');
const app=rd('app.js'),ui=rd('js/history-stories.js'),html=rd('index.html'),css=rd('css/history-stories.css');
A(index.stories.length>=34);A.equal(index.stories[17].id,story.id);A.equal(index.stories[17].status,'research_preview');A.equal(index.stories[17].publication_review,'not_submitted');
A.equal(story.id,'E18-T05-GARIFUNA-STVINCENT-WAR-DEPORTATION-1763-1797');A.equal(story.publication_status,'published');A.equal(story.publication_approval,'approved');
A.deepEqual(story.predecessor_17c_story_ids,['E6-T08']);A(published.topics.some(x=>x.id==='E6-T08'&&x.status==='published'));
const approved=published.topics.filter(x=>x.id===story.id);A.equal(approved.length,1);A.equal(approved[0].status,'published');A.equal(approved[0].publication_review,'approved');A.deepEqual(approved[0].event_ids,story.related_event_ids);A.equal(story.schema,'atlas-major-story-v1');
A.equal(d.schema,'atlas-18c-garifuna-forced-deportation-v1');
A.equal(d.editorial_status,'published');A.equal(d.publication.status,'published');A.equal(d.publication.review,'approved');
A.equal(d.events.length,23);A.equal(d.sources.length,28);
A.equal(d.sources.filter(s=>s.original_registry_key?.startsWith('A:')).length,5);
A.equal(d.sources.filter(s=>s.original_registry_key===null).length,23);
A(d.sources.every(s=>s.url.startsWith('https://')&&s.original_manuscript_personally_inspected===false));
A.equal(d.places.length,0);A.equal(d.routes.length,0);A.equal(d.colonial_polygons.length,0);
A.equal(d.publication.actual_control_polygons_approved,0);
A.equal(story.sections.length,26);A.equal(story.sections.reduce((n,s)=>n+s.paragraphs.length,0),79);
A.deepEqual(new Set(d.sources.map(s=>s.id)),new Set(story.sources.map(s=>s.id)));
A.equal(raw.story_arc_id,'T05');A.equal(raw.groups.length,3);A.equal(raw.groups.reduce((n,g)=>n+g.original_candidate_ids.length,0),9);
A.equal(geo.schema,'atlas-18c-garifuna-exile-multiactor-control-v1');
A.equal(geo.transitions.length,23);A(geo.transitions.every(x=>x.polygon_allowed===false&&x.area_sqkm===null&&x.territorial_control_verified===false));
const sourceIds=new Set(d.sources.map(s=>s.id)),originals=new Map(raw.groups.flatMap(g=>g.candidate_subevents.map(c=>[c.original_id,{g,c}])));
const cross=rd('research/18c/consolidated/COMPLETE_1126_ARCHIVE_CROSSWALK.csv'),seen=new Map,originalIDs=new Set;
let originalNodes=0,supp=0,points=0;
for(const e of d.events){
 A(!seen.has(e.id)&&/^E18C-GAR-[A-Z0-9-]+$/.test(e.id));seen.set(e.id,e);
 A(e.year>=1763&&e.year<=1797&&e.start_year===e.year&&e.end_year===e.year);
 A.equal(e.publication_status,'published');A.equal(e.editorial_status,'published');A.equal(e.significance.review_status,'approved');
 A.equal(e.historical_control_boundary_verified,false);A.equal(e.area_sqkm,null);A.equal(e.actual_English_land_area_sqkm,null);
 A.equal(e.territorial_claim,false);A.equal(e.fill_authorized,false);A.equal(e.position_is_historical_survey,false);
 A.equal(e.exclude_point_buffer_from_area_statistics,true);
 A(e.source_ids.length>0&&e.source_ids.every(k=>sourceIds.has(k)),'missing source '+e.id);
 if(e.research_merge_group_id!==null){originalNodes++;
   A.equal(e.research_provenance_kind,'direct_editor15_T05_original');
   for(const id of e.research_original_record_ids){
     A(!originalIDs.has(id));originalIDs.add(id);
     const o=originals.get(id);A(o&&o.c.year===e.year&&o.g.id===e.research_merge_group_id,'wrong group/year '+id);
     A(cross.includes('\n'+id+','),'missing 1126 registry '+id);
   }
 }else{supp++;A.deepEqual(e.research_original_record_ids,[]);}
 if(e.lat===null){A.equal(e.lng,null);A.equal(e.representative_map_point,false);}
 else{points++;A(e.representative_map_point&&Number.isFinite(e.lat)&&Number.isFinite(e.lng));}
}
A.equal(originalNodes,9);A.equal(supp,14);A.equal(originalIDs.size,9);A.equal(points,13);
A.deepEqual(originalIDs,new Set(raw.groups.flatMap(g=>g.original_candidate_ids)));
const E=tag=>seen.get('E18C-GAR-'+tag);
A.equal(E('1795-CALLIAQUA-ASSAULT').lat,13.12867);
A.equal(E('1795-CHATEAUBELAIR-BOMBARDMENT').lng,-61.24043);
A.equal(E('1796-BALICEAUX-MASS-DETENTION').lat,12.94773);
A.equal(E('1797-APR-ROATAN-ARRIVE').lat,16.37219);
A.equal(E('1797-TRUJILLO-REBUILD').lat,15.9174115);
A.equal(E('1795-SETON-EXTIRPATION').lat,null);
A.equal(E('1795-ROEBUCK-SHELLS').lat,null);
A(E('1795-SETON-EXTIRPATION').name.includes('清除') && E('1795-SETON-EXTIRPATION').description.includes('Vaughan') && E('1795-SETON-EXTIRPATION').description.includes('更困难'));
A(E('1796-BALICEAUX-MORTALITY').description.includes('死亡'));
A(E('1797-APR-ROATAN-ARRIVE').description.includes('4月12'));
A.equal(d.statistics.Hamilton_baliceaux_displacement,4776);
A.equal(d.statistics.Gonzalez_baliceaux_registration,4338);
A.equal(d.statistics.SVG_public_banishment_report,5080);
A.equal(d.statistics.Gonzalez_march_1797_embarked,2248);
A.equal(d.statistics.Taylor_april_1797_roatan_arrival,2026);
A.equal(d.statistics.verified_all_detainee_deaths,null);
A.equal(d.statistics.Trujillo_1797_09_23_Palacio_transcription,1465);
A.equal(d.statistics.Trujillo_1797_09_23_Davidson_transcription,1490);
A.equal(d.statistics.Roatan_October_1797_reported_206,206);
A.equal(story.publication_review,'approved');
A.equal(story.topic_source_claims.length,26);
A.deepEqual(story.topic_source_claims.map(c=>c.section_id),story.sections.map(s=>s.id));
for(const c of story.topic_source_claims){A(c.verification_depth&&c.review_status==='approved');A(c.source_keys.every(k=>sourceIds.has(k)));}
for(const id of ['18CGAR-PARIS1763','18CGAR-PAPERS1773','18CGAR-GAZETTE1773','18CGAR-MAP1773'])A(sourceIds.has(id));
A(E('1797-APR-ROATAN-ARRIVE').description.includes('4月11'));
A(E('1797-TRUJILLO-REBUILD').description.includes('1,465')&&E('1797-TRUJILLO-REBUILD').description.includes('1,490'));
let links=[];
for(const s of story.sections){A.equal(s.paragraphs.length,s.id==='gar-1797-trujillo-rebuild'?4:3);A(s.source_keys.length>0&&s.source_keys.every(k=>sourceIds.has(k)));
 for(const p of s.paragraphs)for(const m of p.matchAll(/\[\[([A-Za-z0-9-]+)\|([^\]\n]+)\]\]/g)){A(seen.has(m[1]),'missing target '+m[1]);links.push(m[1]);}}
A.equal(links.length,23);A.equal(new Set(links).size,23);
A.deepEqual(new Set(links),new Set(story.related_event_ids));A.deepEqual(new Set(links),new Set(index.stories[17].event_ids));
A(app.includes("fetch('data/stories/serial/chronology-preview-garifuna-1763-1797.json'"));
A(app.includes('garifuna18cReady=true'));
A(ui.includes('Array.isArray(draft.stories)'));
A(ui.includes("storyMeta.has('E18-T05-GARIFUNA-STVINCENT-WAR-DEPORTATION-1763-1797')"));
A(html.includes('18c18-garifuna-20261110'));
A(!ui.includes('story-reading-toolbar')&&!ui.includes('story-toc')&&!ui.includes('story-reading-progress-meter')&&!ui.includes('data-story-nav'));
A(!css.includes('.story-reading-toolbar')&&!css.includes('.story-toc'));
console.log('PASS T05: 9 original T05 candidate IDs/5 archival A source keys; 23 event nodes/28 source references, 26 chapters 79 paragraphs/23 correct links, 13 modern named-place reference points and 0 fabricated coast-control polygons or forced-shipping routes, prior 17 topics and 16C intact.');

// Total-editor review: text-only correction, no change to maps or source registry.
const sec=id=>story.sections.find(s=>s.id===id).paragraphs.join(' ');
const arrive=sec('gar-1797-apr-roatan-arrive'),oct=sec('gar-1797-oct-206-on-roatan'),truj=sec('gar-1797-trujillo-rebuild'),rossi=sec('gar-1797-rossi-spanish-talks');
for(const word of ['4月12日','11日','本人不在场','Taylor章节摘要','2,026','664','1,362','未获分别清点','返回罗阿坦'])A(arrive.includes(word),word);
for(const word of ['10月16日','exp.2025 b','David船长所属群体206人','10月17日','不能当作当时全岛人口'])A(oct.includes(word),word);
A(truj.includes('1,465')&&truj.includes('1,490')&&truj.includes('16个群体'));
A(rossi.includes('Jack')&&rossi.includes('自行造船')&&rossi.includes('不同立场'));
A(sec('gar-1796-jun-surrender').includes('只能代表自己和家人'));
A(!/GPS|坐标|地图只|未绘制|不画|审核|本轮/.test(story.sections.flatMap(s=>s.paragraphs).join('')));
A.equal(story.publication_status,'published');A.equal(story.publication_review,'approved');A.equal(story.publication_approval,'approved');
A(story.topic_source_claims.every(c=>c.review_status==='approved'));
console.log('PASS total-editor text review: April dates and provenance, bounded 206 roster, separate Trujillo counts, resident choices, no reader-facing map audit prose; owner-approved publication contract; original evidence limits preserved');

// Final review: identical factual scope across reader text, event cards and derivative evidence.
for(const [tag,words] of Object.entries({
 '1795-CALLIAQUA-ASSAULT':['一带抵抗者','Hamilton'],
 '1796-COUNT-CONFLICTS':['拘押及捕获人数的不同记载','4,338','4,776','5,080'],
 '1797-MAR11-2248-EMBARK':['3月11日登船表登记2,248人','统计节点','3月12日'],
 '1797-APR-ROATAN-ARRIVE':['4月12日','4月11日','非在场','Taylor章节摘要','2,026','未获分别清点','军事冲突及俘虏交换','返回罗阿坦'],
 '1797-OCT-206-ON-ROATAN':['David船长所属群体','10月16日','exp.2025 b','10月17日','并非全岛人口统计'],
 '1797-TRUJILLO-REBUILD':['1,465','1,490','16组名册'],
 '1796-JUN-SURRENDER':['只能代表自己和家人']
})){const e=E(tag),t=geo.transitions.find(x=>x.related_event_id===e.id);for(const word of words)A((e.name+' '+e.description).includes(word),tag+' '+word);A.equal(e.short_description,e.description);A.equal(t.evidence,e.description);A.equal(t.control_state,e.control_state);}
for(const e of d.events)A(!/九磅|六磅|30人登陆|Calliaqua村落|岛上余206人/.test(e.name+' '+e.description+' '+e.short_description));
A(E('1796-JUN-SURRENDER').source_ids.includes('18CGAR-HONDURAS'));
A(E('1797-OCT-206-ON-ROATAN').historical_context_limit.includes('仅为David船长所属群体'));
A(sec('gar-1795-seton-extirpation').includes('Vaughan')&&sec('gar-1795-seton-extirpation').includes('更困难'));
A(arrive.includes('军事冲突及俘虏交换'));
for(const registry of [d.sources,story.sources]){const t=registry.find(s=>s.id==='18CGAR-TAYLOR-ROATAN');A(t.access.includes('4月11日')&&t.access.includes('10.14325/mississippi/9781617033100.003.0009'));A.equal(t.original_manuscript_personally_inspected,false);}
A(!story.source_verification_scope.includes('。；'));
console.log('PASS final #798 review: event cards, roster scope, source access notes and derivative evidence agree');
