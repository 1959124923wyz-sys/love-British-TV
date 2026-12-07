'use strict';
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const root=path.resolve(__dirname,'..');const load=p=>JSON.parse(fs.readFileSync(path.join(root,p),'utf8'));
const manifest=load('data/stories/index.json'),serial=load('data/stories/serial/index.json');
const topics=new Set([...manifest.stories.map(t=>t.id),...serial.topics.map(t=>t.id)]);
const expected=[
  {
    "file": "data/stories/cabot-bristol-atlantic-voyages-1496-1498.json",
    "id": "cabot-bristol-atlantic-voyages-1496-1498",
    "sections": 9,
    "paragraphs": 27,
    "anchors": 12,
    "newSources": 2,
    "editedSections": 2,
    "lead": 134,
    "related": 2
  },
  {
    "file": "data/stories/john-rut-north-atlantic-voyage-1527.json",
    "id": "john-rut-north-atlantic-voyage-1527",
    "sections": 9,
    "paragraphs": 28,
    "anchors": 14,
    "newSources": 2,
    "editedSections": 2,
    "lead": 127,
    "related": 2
  },
  {
    "file": "data/stories/roanoke-colony-native-conflict-disappearance-1585-1590.json",
    "id": "roanoke-colony-native-conflict-disappearance-1585-1590",
    "sections": 10,
    "paragraphs": 29,
    "anchors": 7,
    "newSources": 1,
    "editedSections": 2,
    "lead": 140,
    "related": 2
  },
  {
    "file": "data/stories/serial/e6-t05-virginia-powhatan-slavery.json",
    "id": "E6-T05",
    "sections": 14,
    "paragraphs": 42,
    "anchors": 36,
    "newSources": 2,
    "editedSections": 3,
    "lead": 149,
    "related": 4
  },
  {
    "file": "data/stories/serial/e6-t06-new-england-indigenous-wars.json",
    "id": "E6-T06",
    "sections": 12,
    "paragraphs": 36,
    "anchors": 34,
    "newSources": 2,
    "editedSections": 2,
    "lead": 137,
    "related": 5
  },
  {
    "file": "data/stories/serial/e6-t10-acadia-migmaqi-port-royal.json",
    "id": "E6-T10-ACADIA",
    "sections": 18,
    "paragraphs": 54,
    "anchors": 21,
    "newSources": 0,
    "editedSections": 1,
    "lead": 154,
    "related": 4
  },
  {
    "file": "data/stories/serial/e6-t10-newfoundland-beothuk-fisheries.json",
    "id": "E6-T10-NEWFOUNDLAND",
    "sections": 16,
    "paragraphs": 48,
    "anchors": 16,
    "newSources": 3,
    "editedSections": 2,
    "lead": 132,
    "related": 4
  },
  {
    "file": "data/stories/serial/e6-t07-leeward-kalinago-colonial-wars.json",
    "id": "E6-T07-LEEWARD",
    "sections": 11,
    "paragraphs": 34,
    "anchors": 13,
    "newSources": 0,
    "editedSections": 2,
    "lead": 148,
    "related": 5
  },
  {
    "file": "data/stories/serial/e6-t07-barbados.json",
    "id": "E6-T07-BARBADOS",
    "sections": 9,
    "paragraphs": 27,
    "anchors": 15,
    "newSources": 1,
    "editedSections": 1,
    "lead": 142,
    "related": 5
  },
  {
    "file": "data/stories/serial/e6-t16-bermuda-bahamas-1609-1695.json",
    "id": "E6-T16-ATLANTIC-ISLANDS",
    "sections": 10,
    "paragraphs": 30,
    "anchors": 9,
    "newSources": 1,
    "editedSections": 1,
    "lead": 149,
    "related": 5
  }
];
const lr10=require('./lr10_release_expectations.cjs');
for(const x of expected){const live=load(x.file),a=x.file===lr10.target?lr10.restoreArticle(live):live;assert.equal(a.id,x.id);assert(a.lead.length>=120);assert.equal(a.sections.length,x.sections);assert.equal(a.sections.reduce((n,s)=>n+s.paragraphs.length,0),x.paragraphs);assert.equal(a.sections.flatMap(s=>s.paragraphs.flatMap(p=>[...p.matchAll(/\[\[([A-Za-z0-9-]+)\|/g)])).length,x.anchors);const ids=new Set(a.sources.map(s=>s.id));assert.equal(ids.size,a.sources.length);for(const s of a.sections)assert(s.source_keys.every(k=>ids.has(k)),x.id+' '+s.id);for(const c of a.topic_source_claims||[])assert(c.source_keys.every(k=>ids.has(k)),x.id+' '+c.section_id);assert((a.related_story_ids||[]).every(id=>topics.has(id)),x.id+' related');}
const va=load(expected[3].file).sections.find(s=>s.id==='1646-treaty').paragraphs.join('');assert(va.includes('5,000英亩')&&va.includes('产权特许并未实际发出'));
console.log('PASS early Atlantic land editorial contract: ten articles, evidence keys and existing event anchors');
