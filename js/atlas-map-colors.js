/* One semantic map palette for all centuries. Geometry certainty is encoded separately. */
(function(root){
 'use strict';
 const families=Object.freeze({direct:'#8055AD',indirect:'#4B82BE',extraction:'#C49A48',violence:'#C95050',neutral:'#A4A8AE'});
 const kinds=Object.freeze({
  administration:'direct', military:'direct', wartime_occupation:'direct',
  charter:'indirect', revenue:'extraction', land_dispossession:'extraction',
  resistance:'neutral', local_governance:'indirect', trade_influence:'extraction',
  diplomacy:'indirect', foreign_occupation:'neutral', battle:'violence',
  military_impact:'violence', coercive_policy:'violence',
  physical:'neutral', neutral:'neutral', scottish:'neutral'
 });
 const colors=Object.freeze(Object.fromEntries(Object.entries(kinds).map(([k,v])=>[k,families[v]])));
 const aliases=Object.freeze({
  administrative:'administration', conquest:'wartime_occupation', occupied:'wartime_occupation',
  island:'administration', company:'trade_influence', company_post:'trade_influence',
  paper_claim:'charter', treaty_fishing:'charter', economic_network:'trade_influence',
  political:'diplomacy', conflict:'battle', displacement:'coercive_policy',
  coercion:'coercive_policy', conflict_damage:'military_impact', military_vicinity:'military_impact',
  historic_ruins:'neutral', settlement:'neutral', physical_shore:'physical', physical_coastline:'physical',
  physical_river:'physical', physical_trade_waterways:'physical', lake_shore:'physical',
  english:'administration', british:'administration', english_crown:'administration',
  french:'foreign_occupation', french_crown:'foreign_occupation', french_allied_scotland:'scottish'
 });
 const family=kind=>kinds[aliases[kind]||kind]||'neutral';
 const resolve=kind=>families[family(kind)];
 const eventKinds=Object.freeze({POL:'diplomacy',EXP:'neutral',TER:'administration',WAR:'battle',REP:'military_impact',SLV:'coercive_policy',LAB:'coercive_policy',ECO:'revenue',DIS:'coercive_policy',FAM:'neutral',RES:'resistance',ABO:'neutral',IND:'neutral',INF:'trade_influence',CLM:'charter',DOC:'neutral'});
 const eventColor=code=>resolve(eventKinds[code]||'neutral');
 const map=kinds=>Object.freeze(Object.fromEntries(kinds.map(k=>[k,resolve(k)])));
 const legend=Object.freeze([
  ['administration','直接统治、殖民行政与实际占领'],
  ['diplomacy','间接管辖、保护关系与政治声索'],
  ['revenue','经济掠夺、土地剥夺与贸易特许'],
  ['military_impact','军事暴力、镇压与强制行为'],
  ['neutral','其他政权、抵抗及地理背景']
 ]);
 const api=Object.freeze({families,kinds,colors,aliases,family,resolve,map,eventKinds,eventColor,legend});
 root.AtlasMapColors=api;
 if(root.document?.documentElement){for(const [k,v] of Object.entries(colors))root.document.documentElement.style.setProperty('--atlas-map-'+k.replaceAll('_','-'),v);}
 if(typeof module!=='undefined'&&module.exports)module.exports=api;
})(typeof window!=='undefined'?window:globalThis);
