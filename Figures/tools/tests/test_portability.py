#!/usr/bin/env python3
"""Regression checks for real cross-platform path/UTF-8 packaging defects."""
from __future__ import annotations
import hashlib
import importlib.util
import json
import os
from pathlib import Path, PureWindowsPath
import subprocess
import sys
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[2]
VERIFY=ROOT/'tools/verify_bundle.py'
s=importlib.util.spec_from_file_location('bundle_verify',VERIFY);m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
s2=importlib.util.spec_from_file_location('portable_runner',ROOT/'tools/run_examples.py');runner=importlib.util.module_from_spec(s2);s2.loader.exec_module(runner)

class Portability(unittest.TestCase):
    def test_utf8_manifest_round_trip_and_tamper(self):
        with tempfile.TemporaryDirectory(prefix='figure paths ') as tmp:
            r=Path(tmp)/'论文 handoff';(r/'子目录 with spaces').mkdir(parents=True)
            p=r/'子目录 with spaces'/'结果.txt';p.write_text('结论 +2.1 pp\nα β Δ\n',encoding='utf-8')
            env=os.environ.copy();env['PYTHONUTF8']='1'
            def call(*args):
                x=subprocess.run([sys.executable,'-X','utf8',str(VERIFY),str(r),*args],cwd=Path(tmp),env=env,capture_output=True,text=True,encoding='utf-8')
                return x.returncode,json.loads(x.stdout)
            self.assertEqual(call('--write-manifest')[0],0)
            manifest=json.loads((r/'sha256_manifest.json').read_text(encoding='utf-8'))
            self.assertEqual(manifest['files'][0]['path'],'子目录 with spaces/结果.txt')
            self.assertEqual(call()[1]['status'],'PASS')
            p.write_text('changed',encoding='utf-8');self.assertEqual(call()[1]['status'],'FAIL')
    def test_windows_drive_and_unc_rejected_on_all_hosts(self):
        with tempfile.TemporaryDirectory() as tmp:
            for value in ['C:'+chr(47)+'data/a.txt','C:a.txt','C:'+chr(92)+'data\\a.txt',chr(47)*2+'server/share/a.txt',chr(92)*2+'server\\share\\a.txt','../a.txt','x/../a.txt','./a.txt','x//a.txt']:
                with self.subTest(value=value),self.assertRaises(ValueError):m.safe_path(Path(tmp),value)
    def test_relative_posix_spelling_resolves_with_spaces(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);p=root/'图 data'/'a.txt';p.parent.mkdir();p.write_text('ok',encoding='utf-8')
            self.assertEqual(m.safe_path(root,'图 data/a.txt'),p)
            self.assertEqual(PureWindowsPath('图 data/a.txt').parts,('图 data','a.txt'))
    def test_runner_refuses_original_tree_before_mutating(self):
        with self.assertRaises(ValueError):runner.run(ROOT/'examples'/'unsafe',[],False)
        self.assertFalse((ROOT/'examples'/'unsafe').exists())
    def test_runner_retains_existing_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'existing';p.mkdir();f=p/'retain.txt';f.write_text('retained',encoding='utf-8')
            with self.assertRaises(ValueError):runner.run(p,[],False)
            self.assertEqual(f.read_text(encoding='utf-8'),'retained')

if __name__=='__main__':unittest.main(verbosity=2)
