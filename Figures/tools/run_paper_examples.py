#!/usr/bin/env python3
"""Rebuild all ten paper placements in a new, independent project directory.

Uses Python argument arrays and pathlib throughout. TeX prose is copied unchanged;
the scientific scripts compute figures and numeric macros. A full TeX installation
is required. The source handoff package is never modified.
"""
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
import time

ROOT = Path(__file__).resolve().parents[1]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def snapshot(root):
    return {p.relative_to(root).as_posix(): sha(p) for p in sorted(root.rglob('*'))
            if p.is_file() and '__pycache__' not in p.parts and p.suffix != '.pyc'}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--output-dir', type=Path, required=True)
    p.add_argument('--tex-env', type=Path, help='Optional local environment JSON; ordinary installations need none')
    p.add_argument('--engine', default='pdflatex', help='pdfLaTeX executable or absolute path')
    args = p.parse_args()
    out = args.output_dir.expanduser().resolve()
    if out.exists():
        p.error('Output exists; choose a new directory.')
    if out == ROOT or out.is_relative_to(ROOT):
        p.error('Keep the clean rebuild directory outside the original handoff package.')
    engine = shutil.which(args.engine)
    if engine is None:
        p.error('pdfLaTeX not found. Install TeX Live, MacTeX or MiKTeX and run the suite doctor.')
    if Path(engine).name.lower() not in ('pdflatex', 'pdflatex.exe'):
        p.error('This pipeline uses pdfLaTeX for both PGF text measurement and manuscript compilation.')
    env = os.environ.copy()
    if args.tex_env:
        extra = json.loads(args.tex_env.resolve(strict=True).read_text(encoding='utf-8'))
        if not isinstance(extra, dict) or any(not isinstance(v,str) for v in extra.values()):
            p.error('TeX environment JSON must map names to strings.')
        env.update(extra)
    env.update(PYTHONUTF8='1', PYTHONDONTWRITEBYTECODE='1', SOURCE_DATE_EPOCH='1796688000', FORCE_SOURCE_DATE='1')
    env['PATH'] = str(Path(engine).parent)+os.pathsep+env.get('PATH','')
    out.mkdir(parents=True)
    examples = out/'examples'
    examples.mkdir()
    logs = out/'logs'
    logs.mkdir()
    cwd = out/'independent_cwd'
    cwd.mkdir()
    ignore = shutil.ignore_patterns('__pycache__', '*.pyc', 'outputs', 'paper_outputs', '*.work.json')
    for name in ('fig1_paper_suite','contribution_focus','qualitative_grid'):
        shutil.copytree(ROOT/'examples'/name, examples/name, ignore=ignore)
    for name in ('paper_plot_support.py','tex_metric_registry.py','figure_metrics.tex',
                 'paper_fonts.tex','figure_typography.tex','PAPER_CASES.json','verify_paper_plots.py'):
        shutil.copy2(ROOT/'examples'/name, examples/name)
    before = snapshot(examples)
    prose_before = {k:v for k,v in before.items() if Path(k).name in ('caption.tex','body.tex','title.tex','symbols.tex')}
    report = {'status':'RUNNING','started_at':datetime.now(timezone.utc).isoformat(),
              'platform':platform.platform(),'python':sys.version,'engine':engine,
              'packages':{n:importlib.metadata.version(n) for n in ('numpy','matplotlib','Pillow','PyMuPDF')},
              'original_package':str(ROOT),'new_project':str(out),
              'shared_font_source_sha256':sha(examples/'paper_fonts.tex'),
              'shared_typography_source_sha256':sha(examples/'figure_typography.tex'),
              'copied_input_sha256':before,'commands':[]}

    def run(label, command):
        start = time.monotonic()
        result = subprocess.run(command, cwd=cwd, env=env, capture_output=True, text=True,
                                encoding='utf-8', errors='replace')
        logfile=logs/(label+'.txt')
        logfile.write_text(result.stdout+'\n'+result.stderr,encoding='utf-8')
        item={'label':label,'argv':[str(a) for a in command],'cwd':str(cwd),
              'exit_code':result.returncode,'elapsed_seconds':round(time.monotonic()-start,3),
              'log':logfile.relative_to(out).as_posix(),'log_sha256':sha(logfile)}
        report['commands'].append(item)
        print(label+': '+('PASS' if result.returncode==0 else 'FAILED'),flush=True)
        if result.returncode:
            raise RuntimeError(label+' failed; inspect '+str(logfile))

    try:
        suite=examples/'fig1_paper_suite'
        run('doctor',[sys.executable,str(suite/'tools/doctor.py'),'--engine',engine,'--output',str(out/'doctor')])
        run('architecture_sources',[sys.executable,str(suite/'figures/build_sources.py')])
        run('experiment_sources',[sys.executable,str(suite/'figures/experimental_design/build_sources.py')])
        run('experiment_rule',[sys.executable,str(suite/'figures/experimental_design/reference_selector.py')])
        focus=examples/'contribution_focus'
        run('contribution_plots',[sys.executable,str(focus/'build_paper.py'),'--output-dir',str(focus/'paper_outputs')])
        qual=examples/'qualitative_grid'
        for name in ('with_reference','without_reference','single_column'):
            run('qualitative_'+name,[sys.executable,str(qual/'build_paper.py'),'--config',str(qual/'paper_configs'/(name+'.json')),
                                     '--output-dir',str(qual/'paper_outputs'/name)])
        run('scientific_and_pixel_checks',[sys.executable,str(examples/'verify_paper_plots.py'),'--root',str(examples),
                                           '--output-report',str(out/'PLOT_CHECKS.json')])
        run('ten_actual_paper_pages',[sys.executable,str(suite/'tools/build.py'),'--manifest',str(suite/'figures.json'),
                                      '--engine',engine,'--output',str(out/'paper_outputs')])
        after=snapshot(examples)
        altered=[name for name,digest in before.items() if after.get(name)!=digest]
        if altered:
            raise RuntimeError('Copied source was unexpectedly changed: '+', '.join(altered))
        report['copied_inputs_unchanged']=True
        report['handwritten_tex_unchanged']=all(after.get(k)==v for k,v in prose_before.items())
        report['handwritten_tex_file_count']=len(prose_before)
        report['status']='PASS_REBUILD_AND_IMPLEMENTATION_CHECKS'
        report['scope']='Ten exact paper placements rebuilt. Independent visual/scientific acceptance is recorded separately.'
        report['output_sha256']=snapshot(out/'paper_outputs')
    except Exception as error:
        report['status']='FAILED'
        report['error']=str(error)
        raise
    finally:
        report['completed_at']=datetime.now(timezone.utc).isoformat()
        (out/'RUN_REPORT.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'status':report['status'],'project':str(out),'placements':10},ensure_ascii=False))


if __name__=='__main__':
    main()
