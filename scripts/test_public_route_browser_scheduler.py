#!/usr/bin/env python3
"""Focused orchestration regressions: no synthetic rows are used by the real gate."""
import copy
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import run_public_route_browser_gate as gate

class SchedulerTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name)
        self.work=self.root/'workers';self.work.mkdir()
        self.dirs=[self.work/d for d in gate.DEVICES]
        self.catalog=[]
        self.inventory={'before':[],'after':[]}
        self.report=[]
        self.facts={}
        for rid in (gate.TARGET,'another-current-route'):
            item={'key':rid,'year':1603,'mode':'rolling4','route':{'id':rid}}
            row={'id':rid,'key':rid,'path':'fixture','route':{'id':rid},'geometry':[[1,1],[2,2]],
                 'route_only':True,'fingerprint':rid,'source_urls_by_id':[['s',['https://example.invalid/']]]}
            self.catalog.append(item);self.inventory['after'].append(row)
            self.report.append({'path':'fixture','id':rid,'geometry':row['geometry'],'fingerprint':rid})
            self.facts[rid]={'facts':{'fixture fact'},'urls':{'https://example.invalid/'}}
        for d,dev in zip(self.dirs,gate.DEVICES):
            d.mkdir()
            gate.write(d/f'public-route-{dev}-catalog.json',self.catalog)
            pointer=[{'device':dev,'id':x['route']['id'],'year':x['year'],'mode':x['mode'],
                'parts':1,'checked_edges':1,'clicked':{'x':10,'y':20,'zoom':4}} for x in self.catalog]
            ids=[x['id'] for x in pointer]+[gate.TARGET]
            ev=[{'device':dev,'route':rid,'historical_anchors':1,'registered_sources':1,
                 'visible_links':1,'unresolved_source_ids':[]} for rid in ids]
            cp=[{'device':dev,'route':rid,'view':'legend','rows':1,'violations':[]} for rid in ('legend','legend-expanded')]
            for rid in ids:
                if dev==gate.DEVICES[0]:cp.append({'device':dev,'route':rid,'view':'hover','rows':1,'violations':[]})
                cp.append({'device':dev,'route':rid,'view':'archive','rows':1,'violations':[]})
            for name,rows in zip(gate.FILES,(pointer,ev,cp)):gate.write(d/name,rows)
            (d/f'public-route-{dev}-legend.png').write_bytes(b'fixture')
            lines=[f'PUBLIC_CATALOG {dev} 2 all data records 2',
                f'NEGATIVE_BLOCKED actual hit geographic mismatch {dev} {gate.TARGET}',
                f'NEGATIVE_BLOCKED actual clipped SVG mismatch {dev} {gate.TARGET}']
            for prefix,years in [('PUBLIC_ROUTE_YEAR_BOUNDARY',(1497,1498,1499,1511,1512,1513,1514,1515,1516,1517)),
                                 ('PUBLIC_ROUTE_OVERLAP_YEAR',(1573,1574,1575,1576))]:
                lines += [f'{prefix} {dev} {y} []' for y in years]
            lines += [f"PUBLIC_ROUTE_REAL_POINTER {dev} {r['id']} {r['year']} parts 1 checked 1" for r in pointer]
            lines += [f'PUBLIC_ROUTE_EVIDENCE {dev} archives 3',f'PUBLIC_ROUTE_COPY {dev} archives 3',
                      f'PASS PUBLIC ROUTES {dev} 2 negative controls, restored click and legend']
            (d/'browser.log').write_text('\n'.join(lines)+'\n',encoding='utf-8')

    def merge(self):
        gate.merge(self.root,self.dirs,self.inventory,self.report,self.facts)

    def assert_no_canonical(self):
        for name in gate.FILES:self.assertFalse((self.root/name).exists())

    def test_complete_two_devices_dynamic_catalog_and_original_output_order(self):
        self.merge()
        self.assertEqual(len(gate.read(self.root/gate.FILES[0])),4)
        for name in gate.FILES:
            self.assertEqual(gate.read(self.root/name),sum([gate.read(d/name) for d in self.dirs],[]))
        for d,dev in zip(self.dirs,gate.DEVICES):
            name=f'public-route-{dev}-catalog.json'
            self.assertEqual(gate.read(self.root/name),gate.read(d/name))

    def test_explicit_serial_same_complete_output(self):
        serial=self.work/'serial';serial.mkdir()
        for name in gate.FILES:gate.write(serial/name,sum([gate.read(d/name) for d in self.dirs],[]))
        for d,dev in zip(self.dirs,gate.DEVICES):
            for suffix in ('catalog.json','legend.png'):
                name=f'public-route-{dev}-{suffix}';(serial/name).write_bytes((d/name).read_bytes())
        (serial/'browser.log').write_text(''.join((d/'browser.log').read_text() for d in self.dirs))
        gate.merge(self.root,[serial,serial],self.inventory,self.report,self.facts,combined=True)
        self.assertEqual(len(gate.read(self.root/gate.FILES[0])),4)

    def test_each_worker_failure_is_fatal_no_fallback(self):
        for failed in gate.DEVICES:
            with self.subTest(failed=failed):
                dest=self.root/failed;dest.mkdir()
                commands={d:[sys.executable,'-c',f'import sys; sys.exit({7 if d==failed else 0})'] for d in gate.DEVICES}
                with self.assertRaisesRegex(RuntimeError,'process failed'):gate.run_workers(commands,dest)
                self.assertEqual(gate.read(dest/'process-results.json')['returncodes'],
                    {d:7 if d==failed else 0 for d in gate.DEVICES})
                self.assert_no_canonical()

    def test_both_worker_processes_succeed(self):
        dest=self.root/'success';dest.mkdir()
        commands={d:[sys.executable,'-c','print("real subprocess test")'] for d in gate.DEVICES}
        self.assertEqual(gate.run_workers(commands,dest)['returncodes'],dict.fromkeys(gate.DEVICES,0))

    def test_every_required_artifact_missing_on_either_device(self):
        for d,dev in zip(self.dirs,gate.DEVICES):
            for name in (*gate.FILES,f'public-route-{dev}-catalog.json',f'public-route-{dev}-legend.png','browser.log'):
                with self.subTest(device=dev,file=name):
                    p=d/name;old=p.read_bytes();p.unlink()
                    try:
                        with self.assertRaises(RuntimeError):self.merge()
                        self.assert_no_canonical()
                    finally:p.write_bytes(old)

    def test_missing_per_route_rows_and_bad_geometry(self):
        for d in self.dirs:
            for name in gate.FILES:
                p=d/name;old=p.read_bytes();rows=gate.read(p)
                rows.pop()
                gate.write(p,rows)
                try:
                    with self.subTest(device=d.name,file=name):
                        with self.assertRaises(RuntimeError):self.merge()
                        self.assert_no_canonical()
                finally:p.write_bytes(old)
        p=self.dirs[0]/gate.FILES[0];rows=gate.read(p);rows[0]['checked_edges']=0;gate.write(p,rows)
        with self.assertRaisesRegex(RuntimeError,'geometry'):self.merge()
        self.assert_no_canonical()

    def test_missing_negative_and_nonzero_despite_pass(self):
        p=self.dirs[1]/'browser.log'
        p.write_text('\n'.join(x for x in p.read_text().splitlines() if 'clipped SVG mismatch' not in x))
        with self.assertRaisesRegex(RuntimeError,'negative control'):self.merge()
        self.assert_no_canonical()

    def test_catalog_different_with_same_count(self):
        d,dev=self.dirs[1],gate.DEVICES[1]
        p=d/f'public-route-{dev}-catalog.json';rows=gate.read(p);rows[0]['route']['extra']='changed';gate.write(p,rows)
        with self.assertRaisesRegex(RuntimeError,'catalogs differ'):self.merge()
        self.assert_no_canonical()

if __name__=='__main__':unittest.main(verbosity=2)
