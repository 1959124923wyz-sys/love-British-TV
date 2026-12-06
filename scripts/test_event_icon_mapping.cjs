'use strict';
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const root=path.join(__dirname,'..'),read=p=>fs.readFileSync(path.join(root,p),'utf8');
const mapColors=require(path.join(root,'js/atlas-map-colors.js'));
const catalog=JSON.parse(read('data/icon-categories.json')).categories;
const approved=new Set(catalog.map(c=>c.code));
const symbols=[...read('assets/atlas-icons.svg').matchAll(/<symbol\b[^>]*\bid="([^"]+)"/g)].map(m=>m[1]);
assert.equal(approved.size,16);assert.equal(symbols.length,16);
assert.deepEqual([...approved].sort(),[...symbols].sort());
assert.deepEqual([...approved].sort(),Object.keys(mapColors.eventKinds).sort());
const app=read('app.js'),start=app.indexOf('const fallbackCodes='),end=app.indexOf('const svgIcon=',start);
assert(start>=0&&end>start);
const iconMeta=new Function('mapColors',app.slice(start,end)+'\nreturn iconMeta;')(mapColors);
const expected=[
 ['MIL','military','WAR'],['MIL','repression','REP'],['LAW','law','POL'],['ECN','economic','ECO'],
 ['ECN','infrastructure','INF'],['LAND','land_dispossession','ECO'],['SOC','social','REP'],
 ['TRADE','economic','ECO'],['POLITICAL','political','POL'],
 [' mil ','repression','REP'],[' war ','political','WAR'],
 ['UNKNOWN','resistance','RES'],['UNKNOWN','unknown','DOC'],[null,'royal_charter','POL'],
 [null,'economic','ECO'],['constructor','__proto__','DOC'],['toString','toString','DOC'],
 ['MIL','unknown','WAR'],['TRADE','unknown','ECO'],
 ['SLA','enslavement','SLV'],['DIP','diplomacy','POL'],['FIN','financial_infrastructure','ECO'],
 ['PORT','slave_ship_arrival','SLV'],['JUS','insurance_litigation','POL'],
 ['GOV','peace_treaty','POL'],['GOV','colonial_administration_transfer','TER'],
 ['TAX','economic_extraction','ECO'],['EXL','british_colonial_deportation_land_dispossession_and_garifuna_resistance','DIS'],
 ['OPI','colonial_opium_monopoly_and_peasant_rights','ECO'],['EIC','eic_parliament_state_loan_trade_monopoly','ECO'],
 ['FORT','west_africa_archive_followup','INF'],['HUM','colonial_economy_famine_human_harm','FAM'],
 ['MIL','ceylon_indigenous_resistance_and_military_repression','REP'],
 ['TRA',null,'DOC'],['COL','colonial_slave_trade_resistance','DOC']
];
for(const [icon_code,category,code] of expected){
 assert.deepEqual(iconMeta({icon_code,category}),{code,color:mapColors.eventColor(code)},icon_code+' / '+category);
}
for(const c of catalog){
 assert.deepEqual(iconMeta({icon_code:c.code,category:'military'}),{code:c.code,color:mapColors.eventColor(c.code)});
 assert.equal(iconMeta({category:c.key}).code,c.code,c.key);
}
const counts={},fixtures={};
let checked=0;
function walk(dir){
 for(const e of fs.readdirSync(dir,{withFileTypes:true})){
  const file=path.join(dir,e.name);
  if(e.isDirectory()){walk(file);continue;}
  if(!e.name.endsWith('.json'))continue;
  const obj=JSON.parse(fs.readFileSync(file,'utf8'));
  for(const record of [...(Array.isArray(obj.events)?obj.events:[]),...(Array.isArray(obj.places)?obj.places:[])]){
   if(!record||typeof record!=='object')continue;
   const result=iconMeta(record);checked++;
   assert(approved.has(result.code),file+' '+record.id);
   assert.equal(result.color,mapColors.eventColor(result.code));
   if(approved.has(record.icon_code))assert.equal(result.code,record.icon_code,'valid explicit code changed');
   if(record.icon_code&&!approved.has(record.icon_code)){
    const key=record.icon_code+' / '+record.category+' -> '+result.code;counts[key]=(counts[key]||0)+1;
   }
   if(['E19-T33-1851-LAGOS-ATTACK','E19-T37-1867-BOMBAY-DEPART','E19-T29-1890-B51-E02'].includes(record.id))fixtures[record.id]=result.code;
  }
 }
}
walk(path.join(root,'data'));
assert(checked>1000);
assert.deepEqual(fixtures,{'E19-T33-1851-LAGOS-ATTACK':'WAR','E19-T37-1867-BOMBAY-DEPART':'WAR','E19-T29-1890-B51-E02':'ECO'});
console.log('PASS approved 16-code sprite/catalog/palette parity, canonical precedence, alias/category/unknown fallbacks, '+checked+' source event/place entries');
console.log('LEGACY',JSON.stringify(counts));
