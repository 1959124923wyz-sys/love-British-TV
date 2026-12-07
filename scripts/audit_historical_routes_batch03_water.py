#!/usr/bin/env python3
"""Batch03 only: exact projected sea-line/modern land intersection, never historical ship positions.

The renderer is Leaflet EPSG:3857. Test each segment independently, not the
straight join of the archival endpoint cities or an invented join across a gap.
The intermediate GSHHS coastline (basemap-data 2.0.0) and the repository's
actual Natural Earth 110m land fallback are independent modern reference masks.
This is an atlas-scale land-crossing check, not a chart, tide or navigation proof.
"""
import json
from importlib.metadata import distribution
from pathlib import Path
import numpy as np
from pyproj import Transformer
from shapely import make_valid
from shapely.affinity import translate
import math
from shapely.geometry import LineString, Polygon, box
from shapely.ops import transform, unary_union
from shapely.strtree import STRtree

PROJECT = Transformer.from_crs(4326, 3857, always_xy=True)
LAND_FILE = Path('data/natural-earth-land-110m.topojson')
ROUTES_FILE = Path('data/historical-routes-batch03.json')

def gshhs_polygons():
    root = Path(distribution('basemap-data').locate_file('mpl_toolkits/basemap_data'))
    blob = (root / 'gshhs_i.dat').read_bytes()
    for row in (root / 'gshhsmeta_i.dat').read_text().splitlines():
        level, area, count, south, north, offset, size, ident = row.split()
        if level != '1':
            continue
        coords = np.frombuffer(blob, dtype='<f4', count=int(count)*2, offset=int(offset)).reshape(-1, 2)
        if len(coords) >= 3:
            geom = make_valid(Polygon(coords))
            if not geom.is_empty:
                yield geom

def natural_earth_polygons():
    top = json.loads(LAND_FILE.read_text(encoding='utf-8'))
    sx, sy = top['transform']['scale']
    tx, ty = top['transform']['translate']
    arcs = []
    for arc in top['arcs']:
        x = y = 0
        out = []
        for dx, dy in arc:
            x += dx
            y += dy
            out.append((x*sx+tx, y*sy+ty))
        arcs.append(out)
    def ring(refs):
        out = []
        for ref in refs:
            arc = arcs[ref] if ref >= 0 else list(reversed(arcs[~ref]))
            out.extend(arc if not out else arc[1:])
        return out
    assert top['objects']['land']['type'] == 'MultiPolygon'
    # Topology is the actual map fallback. Its Fiji and Eurasia rings have
    # ±180 seam jumps: treating those as straight world-spanning edges creates
    # fictitious land (e.g. a 16°S band through the Atlantic and Indian oceans).
    # Normalize only closed, non-winding rings; preserve the polar cap closure.
    def unwrap(points):
        out=[]
        for x,y in points:
            if out:
                while x-out[-1][0]>180:x-=360
                while x-out[-1][0]<-180:x+=360
            out.append((x,y))
        return out
    def center(points):
        return (min(p[0] for p in points)+max(p[0] for p in points))/2
    for poly in top['objects']['land']['arcs']:
        outer=ring(poly[0])
        holes=[ring(h) for h in poly[1:]]
        if any(abs(a[0]-b[0])>180 for a,b in zip(outer,outer[1:])):
            candidate=unwrap(outer)
            if abs(candidate[0][0]-candidate[-1][0])<1e-7:
                outer=candidate
                middle=center(outer)
                holes=[[(x+360*round((middle-center(h))/360),y) for x,y in h] for h in map(unwrap,holes)]
                geom=make_valid(Polygon(outer,holes))
                if geom.is_empty:continue
                lo,_,hi,_=geom.bounds
                for k in range(math.ceil((-180-hi)/360),math.floor((180-lo)/360)+1):
                    yield translate(geom,xoff=k*360)
                continue
        geom=make_valid(Polygon(outer,holes))
        if not geom.is_empty:yield geom

class Coast:
    def __init__(self, polygons):
        self.polygons = list(polygons)
        self.index = STRtree(self.polygons)
    def overlap_m(self, segments, margin_m=0):
        total = 0.0
        for seg in segments:
            for a, b in zip(seg, seg[1:]):
                lo, hi = sorted((a[1], b[1]))
                south, north = sorted((a[0], b[0]))
                # Clip the candidate shoreline to a generously padded regional
                # envelope before Mercator projection (avoid unrelated poles).
                pad = max(.25, margin_m / 40000 + .25)
                area = box(lo-pad, south-pad, hi+pad, north+pad)
                nearby = []
                for i in self.index.query(area):
                    piece = self.polygons[int(i)].intersection(area)
                    if not piece.is_empty:
                        projected = make_valid(transform(PROJECT.transform, piece))
                        if not projected.is_empty:
                            nearby.append(projected)
                if not nearby:
                    continue
                land = unary_union(nearby)
                if margin_m:
                    land = land.buffer(-margin_m)
                line = LineString([PROJECT.transform(a[1], a[0]), PROJECT.transform(b[1], b[0])])
                total += line.intersection(land).length
        return total

def coasts():
    return {'GSHHS-intermediate': Coast(gshhs_polygons()), 'Natural-Earth-110m': Coast(natural_earth_polygons())}

def main():
    doc = json.loads(ROUTES_FILE.read_text(encoding='utf-8'))
    held = json.loads(Path('docs/research/HISTORICAL_ROUTES_BATCH03_R20_WITHHELD.json').read_text(encoding='utf-8'))
    assert len(doc['routes']) == 3 and held['map_eligible'] is False
    masks = coasts()
    for r in doc['routes']:
        assert r['segments'] and r['no_intermediate_stops_implied'] is True
        for name, coast in masks.items():
            meters = coast.overlap_m(r['segments'])
            print('WATER_ONLY',r['id'],name,'projected land overlap m',round(meters,3),flush=True)
            assert meters < 1.0, (r['id'],name,meters)
    # Positive controls: demonstrate that the actual previous straight-line
    # defect is detected. These are never new renderable paths.
    for r in [doc['routes'][0], doc['routes'][1], held['route']]:
        meters = masks['GSHHS-intermediate'].overlap_m([r['coords']])
        print('LAND_CROSSING_POSITIVE_CONTROL',r['id'],round(meters/1000,1),'projected km',flush=True)
        assert meters > 10000, (r['id'],meters)
    print('PASS water-only segments on two modern land masks; original straight-line defects detected',flush=True)

if __name__ == '__main__':
    main()
