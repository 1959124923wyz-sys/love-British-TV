#!/usr/bin/env python3
"""Fail-closed, repeatable route release gate. No geometry is generated here.

Legacy exceptions are recalculated ONLY from the immutable published main
16e2c144..., and only its exact per-file route, source fingerprints and
display geometry can retain the same measured defect. Every exception is
exported separately. The candidate never becomes a baseline automatically.
"""
import json
import math
import re
from pathlib import Path
from copy import deepcopy
from audit_historical_routes_batch03_water import coasts

OUT=Path('browser-smoke-results')
INVENTORY=OUT/'public-route-inventory-input.json'
MODES={'sea','land','river','mixed'}
SEA_KIND=re.compile(r'maritime|voyage|sea[-_]|coastal|shipping|naval|abduction',re.I)
FIXTURE_DOC=json.loads(Path('docs/research/ROUTE_CONTINUITY_GEOMETRY_20261207.json').read_text(encoding='utf-8'))
FIXTURE=FIXTURE_DOC['fixture']
GAPS=FIXTURE_DOC['gaps']

class GateError(AssertionError):
    pass

def segments(geometry):
    if not isinstance(geometry,list) or not geometry:return []
    return [geometry] if isinstance(geometry[0],list) and geometry[0] and isinstance(geometry[0][0],(int,float)) else geometry

def valid_segment(segment,limit):
    return isinstance(segment,list) and len(segment)>=2 and all(
        isinstance(p,list) and len(p)==2 and all(isinstance(n,(float,int)) and not isinstance(n,bool) and math.isfinite(n) for n in p)
        and abs(p[0])<85.05112878 and abs(p[1])<=limit for p in segment)

def wrap_jumps(parts):
    return any(abs(a[1]-b[1])>180 for seg in parts for a,b in zip(seg,seg[1:]))

def gap_edges(parts):
    return [(i,a[-1],b[0]) for i,(a,b) in enumerate(zip(parts,parts[1:])) if a[-1]!=b[0]]

def known_wrap(row,parts):
    r=row['route']
    if not r.get('crosses_antimeridian') or len(parts)!=3 or not all(len(s)==len(parts[1]) for s in parts):return False
    center=parts[1]
    return all(abs(a[0]-b[0])<1e-8 and abs(a[1]-(b[1]+shift))<1e-8
               for seg,shift in zip(parts,(-360,0,360)) for a,b in zip(seg,center))

def split_world_edges(parts):
    # Test physical edges once, in the reference masks' canonical longitude
    # domain. At the dateline interpolate in Web Mercator (the actual SVG
    # straight edge), never invent a different geographic course.
    def merc(lat):return math.log(math.tan(math.pi/4+math.radians(lat)/2))
    def inv(y):return math.degrees(2*math.atan(math.exp(y))-math.pi/2)
    for seg in parts:
        for a,b in zip(seg,seg[1:]):
            if abs(b[1]-a[1])>180:raise GateError('unwrapped edge spans more than 180 degrees')
            ax,bx=a[1],b[1]
            lo,hi=sorted((ax,bx))
            cuts=[0,1]
            if ax!=bx:
                for k in range(math.floor((lo+180)/360),math.floor((hi+180)/360)+1):
                    meridian=-180+k*360
                    if lo<meridian<hi:cuts.append((meridian-ax)/(bx-ax))
            cuts.sort()
            for t,u in zip(cuts,cuts[1:]):
                off=360*math.floor((ax+(bx-ax)*(t+u)/2+180)/360)
                def point(v):
                    return [inv(merc(a[0])+(merc(b[0])-merc(a[0]))*v),ax+(bx-ax)*v-off]
                yield [point(t),point(u)]

def exact_gap_note(route,index,a,b,display_note):
    records=route.get('gap_notes')
    if not isinstance(records,list):return None
    match=[x for x in records if isinstance(x,dict) and x.get('after_segment')==index]
    if len(match)!=1:return None
    n=match[0]
    refs=n.get('source_ids')
    reason=n.get('reason')
    if (n.get('from')==a and n.get('to')==b and isinstance(reason,str) and reason.strip()
        and isinstance(refs,list) and refs and all(s in (route.get('source_ids') or []) for s in refs)
        and reason in display_note):
        return reason
    return None

def inspect(row,masks,base=None):
    r=row['route'];issues={};notes=[]
    before=segments(r.get('segments') or r.get('coords'))
    after=segments(row.get('geometry'))
    if not before or not after or not all(valid_segment(s,180) for s in before) or not all(valid_segment(s,540) for s in after):
        issues['malformed_geometry']='Invalid or missing finite coordinate sequence'
        return issues,notes,{}
    mode=row.get('reviewed_geography') or r.get('travel_mode')
    kind=str(r.get('route_kind',''))
    if mode not in MODES:
        issues['travel_mode_missing']='Legacy record lacks a separate sea/land/river/mixed declaration; no new route may rely on inferred mode.'
        mode='sea' if SEA_KIND.search(kind) else 'unclassified'
    elif mode=='land' and SEA_KIND.search(kind) and row.get('reviewed_geography')!='land':
        issues['travel_mode_conflict']='Maritime kind cannot be certified as a land route'
    refs=row.get('source_refs',[])
    if not refs or any(not x[1] for x in refs):
        issues['sources_missing']='Route source IDs are absent or unresolved'
    if not str(r.get('note') or '').strip():
        issues['source_note_missing']='No reader-facing evidence statement'
    wrapped=known_wrap(row,after)
    raw_seam=wrap_jumps(before) or any(abs(a[1]-b[1])>180 for _,a,b in gap_edges(before))
    if raw_seam or r.get('crosses_antimeridian'):
        # Drake's old published seam is grandfathered by its exact old record,
        # not by the name of a voyage. New seam notes must be explicit and the
        # actual display must be a continuous physical line and its two copies.
        if not (r.get('crosses_antimeridian') is True and isinstance(r.get('seam_note'),str)
                and r['seam_note'].strip() and wrapped and not wrap_jumps(after)):
            issues['unannotated_seam']='Date-line crossing has no explicit evidence note and/or correct three-world continuous geometry'
    if wrap_jumps(after):
        issues['display_seam_jump']='Rendered geometry has an unwrapped longitude jump'
    physical=[after[1]] if wrapped else after
    exact_legacy=base is not None and row['fingerprint']==base['fingerprint']
    for index,a,b in gap_edges(physical):
        reason=exact_gap_note(r,index,a,b,row.get('display_note',''))
        if not reason and exact_legacy and row.get('reviewed'):
            e=FIXTURE[row['id']]
            if row['geometry']==e['after'] and row.get('display_note','').startswith(e['summary']):
                reason=e['summary']
        if not reason and exact_legacy and row.get('existing_gap') and row['geometry']==base['geometry']:
            if row.get('display_note','').startswith(row['existing_gap']):
                reason=row['existing_gap']
        if reason:
            notes.append({'after_segment':index,'from':a,'to':b,'reason':reason})
        else:
            issues['unannotated_gap:'+str(index)]={'from':a,'to':b,'reason':'No exact per-gap evidence statement; do not silently connect or drop the segment'}
    sea_parts=physical if mode=='sea' else []
    if mode=='mixed':
        sm=r.get('segment_modes')
        if not isinstance(sm,list) or len(sm)!=len(physical) or any(x not in {'sea','land','river'} for x in sm):
            issues['mixed_mode_missing']='Mixed route needs one explicit travel mode per physical segment'
        else:sea_parts=[s for s,m in zip(physical,sm) if m=='sea']
    overlap={}
    if sea_parts and not wrap_jumps(sea_parts):
        canonical=list(split_world_edges(sea_parts))
        for name,mask in masks.items():
            meters=round(mask.overlap_m(canonical),3)
            overlap[name]=meters
            if meters>=1:issues['land_overlap:'+name]=meters
    elif sea_parts:
        issues['sea_unchecked_seam']='Sea path has an unwrapped edge and cannot be certified as water'
    return issues,notes,overlap

def enforce(row,issues,base,base_issues):
    # No prefix, batch number, ID-only, numeric tolerance or newly generated
    # whitelist: both record+sources and display geometry must equal the
    # immutable old values, and the actual defect must match exactly.
    if not issues:return {}
    exact=base is not None and row['fingerprint']==base['fingerprint'] and row['geometry']==base['geometry']
    unknown={k:v for k,v in issues.items() if not exact or k not in base_issues or base_issues[k]!=v}
    if unknown:
        raise GateError(row['path']+' '+row['id']+' NEW OR CHANGED ANOMALY '+json.dumps(unknown,ensure_ascii=False))
    return {k:v for k,v in issues.items()}

def negative_controls(masks):
    def row(id,coords,parts=None):
        r={'id':id,'coords':coords,'travel_mode':'sea','route_kind':'documented-endpoints-connection',
           'source_ids':['QA-source'],'note':'QA negative control; not historical data'}
        if parts is not None:r['segments']=parts
        return {'id':id,'path':'QA-only','route':r,'source_refs':[['QA-source',['qa']]],
                'fingerprint':'synthetic-'+id,'geometry':parts if parts is not None else coords,'display_note':r['note']}
    def must_block(r,token,old=None,old_issues=None):
        issues,_,_=inspect(r,masks,old)
        assert any(token in k for k in issues),(token,issues)
        try:enforce(r,issues,old,old_issues or {})
        except GateError as e:
            assert token in str(e),str(e)
            print('NEGATIVE_BLOCKED',token,r['id'],flush=True)
        else:raise AssertionError('Negative control passed '+token)
    gap=row('QA-gap',[[0,-30],[0,-20]],[[[0,-30],[0,-28]],[[0,-25],[0,-20]]])
    must_block(gap,'unannotated_gap')
    sea=row('QA-seam',[[-20,170],[-20,-170]])
    must_block(sea,'unannotated_seam')
    land=row('QA-land',[[48,2],[48,3]])
    must_block(land,'land_overlap')
    old_issues,_,_=inspect(land,masks)
    assert enforce(land,old_issues,land,old_issues)==old_issues
    altered=deepcopy(land);altered['fingerprint']='modified';altered['route']['coords'][1][1]=3.1;altered['geometry']=altered['route']['coords']
    must_block(altered,'land_overlap',land,old_issues)
    annotated=deepcopy(gap);annotated['route']['gap_notes']=[{'after_segment':0,'from':[0,-28],'to':[0,-25],
       'reason':'中间航路不详','source_ids':['QA-source']}];annotated['display_note']='同一航次；航路不详：中间航路不详。'
    issues,notes,overlap=inspect(annotated,masks)
    assert not issues and len(notes)==1 and all(v<1 for v in overlap.values()),(issues,notes,overlap)
    print('POSITIVE_CONTROL annotated gap remains separate and water-only',flush=True)

def inspect_static(row,masks,base=None):
    role=row['role'];g=row['geometry']
    if role=='relationship-endpoints':
        if not valid_segment(g,180):return {'invalid_relation_endpoints':True}
        return {}
    if role=='sea':
        parts=segments(g)
        if not parts or not all(valid_segment(s,180) for s in parts) or wrap_jumps(parts):
            return {'invalid_static_sea_geometry':True}
        return {'static_land_overlap:'+name:round(mask.overlap_m(list(split_world_edges(parts))),3)
                for name,mask in masks.items() if mask.overlap_m(list(split_world_edges(parts)))>=1}
    if row['route_like'] and (not base or row['fingerprint']!=base['fingerprint']):
        return {'unreviewed_new_static_route':True}
    return {}

def main():
    data=json.loads(INVENTORY.read_text(encoding='utf-8'))
    assert data['legacy']=='16e2c144477b36b9ee69f936acde0dc01654f82f'
    masks=coasts()
    for name,mask in masks.items():
        assert mask.overlap_m([[[48,2],[48,3]]])>100000,name
        assert mask.overlap_m([[[-16.5,-6.5],[-16.5,-5.9]]])<1,name
    negative_controls(masks)
    # Independent negative controls for the previously unchecked static line layer.
    qa={'role':'sea','geometry':[[48,2],[48,3]],'route_like':True,'fingerprint':'qa'}
    assert any(k.startswith('static_land_overlap:') for k in inspect_static(qa,masks))
    assert inspect_static({**qa,'role':'legacy'},masks)=={'unreviewed_new_static_route':True}
    assert not inspect_static({**qa,'role':'relationship-endpoints'},masks)
    print('STATIC_NEGATIVE_CONTROLS_PASS',flush=True)
    baseline={}
    for row in data['before']:
        issues,notes,overlap=inspect(row,masks)
        baseline[(row['path'],row['id'])]=(row,issues,notes,overlap)
    report=[];errors=[];exceptions=[]
    for row in data['after']:
        base,base_issues,_,base_overlap=baseline.get((row['path'],row['id']),(None,{},[],{}))
        issues,notes,overlap=inspect(row,masks,base)
        allowed={}
        try:allowed=enforce(row,issues,base,base_issues)
        except GateError as exc:errors.append(str(exc))
        item={'path':row['path'],'id':row['id'],'year':row['route'].get('year'),'fingerprint':row['fingerprint'],
              'source_ids':row['route'].get('source_ids',[]),'geometry':row['geometry'],
              'travel_mode':row['route'].get('travel_mode'),'land_overlap_m':overlap,'documented_gaps':notes,
              'issues':issues,'legacy_exceptions':allowed}
        report.append(item)
        if allowed or notes:
            exceptions.append({**item,'baseline_sha':data['legacy'] if allowed else None,
                'legacy_reason':'Same immutable historical endpoint/evidence record and measured defect; no new geographic assertion authorized.' if allowed else None,
                'original_evidence_note':row['route'].get('note'),'old_land_overlap_m':base_overlap if allowed else {}})
            print('ROUTE_EXCEPTION_OR_GAP',row['path'],row['id'],json.dumps({'exceptions':allowed,'gaps':notes},ensure_ascii=False),flush=True)
    (OUT/'public-route-release-report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    (OUT/'public-route-legacy-exceptions.json').write_text(json.dumps(exceptions,ensure_ascii=False,indent=2),encoding='utf-8')
    static_base={(r['path'],r['id']):r for r in data['static_before']}
    static_report=[]
    for row in data['static_after']:
        base=static_base.get((row['path'],row['id']))
        issues=inspect_static(row,masks,base)
        static_report.append({**row,'issues':issues})
        if issues:errors.append(row['path']+' '+row['id']+' STATIC '+json.dumps(issues))
    (OUT/'public-static-line-report.json').write_text(json.dumps(static_report,ensure_ascii=False,indent=2),encoding='utf-8')
    print('STATIC_LINE_RECORDS',len(static_report),'REVIEWED',sum(r['role']!='legacy' for r in static_report),'LEGACY_ROUTE_LIKE',sum(r['route_like'] and r['role']=='legacy' for r in static_report),flush=True)
    for error in errors:print(error,flush=True)
    print('RELEASE_ROUTE_RECORDS',len(report),'EXCEPTION_OR_GAP_RECORDS',len(exceptions),'NEW_ANOMALIES',len(errors),flush=True)
    if errors:raise GateError('New/changed route anomalies block release: '+str(len(errors)))

if __name__=='__main__':main()
