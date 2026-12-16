#!/usr/bin/env python3
"""Rebuild the handoff examples into an isolated, new directory on any OS."""
from __future__ import annotations
import argparse
from datetime import datetime, timezone
import hashlib
import importlib.metadata
import json
import os
from pathlib import Path
import platform
import shutil
import subprocess
import sys

ROOT=Path(__file__).resolve().parents[1]
GROUPS=('statistics','architecture','qualitative','focus')

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def snapshot(root):
    return {p.relative_to(root).as_posix():sha(p) for p in root.rglob('*')
            if p.is_file() and '__pycache__' not in p.parts and p.suffix!='.pyc'}

def run(output, groups, verify=False, independent_svg=False):
    if sys.version_info<(3,11):
        raise ValueError('The pinned runtime requires Python 3.11 or newer; Python 3.12 is recommended.')
    output=output.expanduser().resolve()
    if output.is_relative_to(ROOT) or ROOT.is_relative_to(output):
        raise ValueError('Choose a new output directory outside the delivered bundle.')
    if output.exists():
        raise ValueError('The output directory already exists. Choose a new directory to retain the previous run.')
    before=snapshot(ROOT/'examples')
    output.mkdir(parents=True,exist_ok=False)
    work=output/'examples'
    def copy_ignore(directory, names):
        relative=Path(directory).relative_to(ROOT/'examples')
        # Historical build reports bind the original teaching-data identity.
        # They are read-only verification inputs, not outputs to regenerate.
        patterns=('__pycache__','*.pyc') if 'history' in relative.parts else ('outputs','__pycache__','*.pyc','verification','verification_work','qa')
        return shutil.ignore_patterns(*patterns)(directory,names)
    shutil.copytree(ROOT/'examples',work,ignore=copy_ignore)
    logs=output/'logs';logs.mkdir()
    # Run from a directory unrelated to the scripts; source/config paths are resolved explicitly.
    cwd=output/'working directory';cwd.mkdir()
    env=os.environ.copy();env.update(PYTHONUTF8='1',PYTHONDONTWRITEBYTECODE='1',MPLBACKEND='Agg')
    report={'status':'RUNNING','started_at':datetime.now(timezone.utc).isoformat(),'python':platform.python_version(),
            'platform':platform.platform(),'system':platform.system(),'machine':platform.machine(),
            'source_examples':str(ROOT/'examples'),'output':str(output),'groups':list(groups),'verify':verify,
            'runner_sha256':sha(Path(__file__).resolve()),'source_snapshot':before,
            'dependencies':{},'commands':[],'source_unchanged':None}
    for name in ('numpy','matplotlib','Pillow','PyMuPDF','resvg-py','colorspacious'):
        try:report['dependencies'][name]=importlib.metadata.version(name)
        except importlib.metadata.PackageNotFoundError:report['dependencies'][name]=None
    def invoke(name, script, *args):
        cmd=[sys.executable,'-X','utf8',str(script),*map(str,args)]
        p=subprocess.run(cmd,cwd=cwd,env=env,capture_output=True,text=True,encoding='utf-8',errors='strict')
        (logs/(name+'.stdout.txt')).write_text(p.stdout,encoding='utf-8')
        (logs/(name+'.stderr.txt')).write_text(p.stderr,encoding='utf-8')
        report['commands'].append({'name':name,'argv':cmd,'cwd':str(cwd),'returncode':p.returncode,
                                  'stdout':'logs/'+name+'.stdout.txt','stderr':'logs/'+name+'.stderr.txt'})
        if p.returncode:raise RuntimeError(f'{name} failed; inspect logs/{name}.stderr.txt')
    try:
        if 'statistics' in groups:
            invoke('statistics_build',work/'plot_examples.py')
            invoke('statistics_pages',work/'manuscript_demo.py')
            if verify:invoke('statistics_verify',work/'verify_examples.py')
        if 'architecture' in groups:
            a=work/'architecture_compositor'
            invoke('architecture_build',a/'build.py','--output',a/'outputs')
            if verify:
                args=['--output',a/'outputs','--report',output/'architecture_verification.json','--exercise-cli']
                if independent_svg:args+=['--independent-svg','--evidence',output/'architecture_renderer_evidence']
                invoke('architecture_verify',a/'verify.py',*args)
        if 'focus' in groups:
            a=work/'contribution_focus'
            invoke('focus_build',a/'build.py','--output-dir',a/'outputs')
            if verify:invoke('focus_verify',a/'verify.py','--output-dir',a/'outputs','--work-dir',output/'focus_checks','--report',output/'focus_verification.json')
        if 'qualitative' in groups:
            a=work/'qualitative_grid'
            for stem,target in [('demo_with_gt','with_reference'),('demo_without_gt','without_reference'),('demo_single_column','single_column')]:
                invoke('qualitative_'+target,a/'render_grid.py','--config',a/(stem+'.json'),'--output',a/'outputs'/target)
            if verify:
                invoke('qualitative_verify',a/'selfcheck.py','--report',output/'qualitative_verification.json')
        layouts=[]
        if 'architecture' in groups:layouts.append('architecture')
        if 'focus' in groups:layouts.extend(['combined','pareto','ablation'])
        if 'qualitative' in groups:layouts.extend(['qualitative-reference','qualitative-no-reference','qualitative-single'])
        if layouts:
            pages=work/'manuscript_extensions'/'outputs'
            invoke('manuscript_pages',work/'manuscript_extensions.py','--examples-dir',work,'--output-dir',pages,'--layouts',*layouts)
            if verify:
                invoke('manuscript_pages_verify',work/'manuscript_extensions'/'verify.py','--output-dir',pages,'--report',output/'manuscript_pages_verification.json')
                if 'architecture' in groups:
                    invoke('manuscript_contract_tests',work/'manuscript_extensions'/'exercise_contract.py','--work-dir',output/'manuscript_contract_checks')
        report['source_unchanged']=(before==snapshot(ROOT/'examples'))
        if not report['source_unchanged']:raise RuntimeError('Source examples changed during the isolated rebuild.')
        report['artifacts']=[{'path':p.relative_to(output).as_posix(),'bytes':p.stat().st_size,'sha256':sha(p)} for p in sorted(work.rglob('*')) if p.is_file() and p.suffix.lower() in {'.pdf','.svg','.png'} and 'outputs' in p.parts and 'history' not in p.relative_to(work).parts]
        report['status']='PASS'
    except Exception as exc:
        report['status']='FAIL';report['error']=str(exc)
        report['source_unchanged']=(before==snapshot(ROOT/'examples'))
        raise
    finally:
        report['completed_at']=datetime.now(timezone.utc).isoformat()
        (output/'RUN_REPORT.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    return report

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--output-dir',type=Path,required=True)
    ap.add_argument('--groups',nargs='+',choices=GROUPS,default=list(GROUPS))
    ap.add_argument('--verify',action='store_true')
    ap.add_argument('--independent-svg',action='store_true',help='Use the optional resvg-py renderer for architecture SVG agreement.')
    a=ap.parse_args()
    if a.independent_svg and not a.verify:ap.error('--independent-svg requires --verify')
    try:r=run(a.output_dir,a.groups,a.verify,a.independent_svg)
    except (ValueError,OSError,RuntimeError) as e:
        print(json.dumps({'status':'FAIL','error':str(e)},ensure_ascii=False));return 2
    print(json.dumps({'status':r['status'],'report':str(a.output_dir.resolve()/'RUN_REPORT.json'),'commands':len(r['commands'])},ensure_ascii=False));return 0
if __name__=='__main__':raise SystemExit(main())
