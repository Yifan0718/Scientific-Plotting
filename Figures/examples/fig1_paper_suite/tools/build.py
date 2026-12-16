"""Compile figure sources and real TeX manuscript pages from one small manifest.

Formal prose is read from .tex files. This script handles file staging, TeX runs,
PDF previews, measured dimensions and source hashes; it does not generate prose.
"""
from __future__ import annotations

import argparse
from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

import fitz
from tex_engine import engine_info, tex_command


PROJECT = Path(__file__).resolve().parents[1]
FONT_SOURCE = PROJECT.parent / 'paper_fonts.tex'
TYPOGRAPHY_SOURCE = PROJECT.parent / 'figure_typography.tex'
REQUIRED_TEXT = ('title.tex', 'caption.tex', 'body.tex')
DEFAULT_SOURCE_DATE_EPOCH = 1796688000  # 2026-12-08 00:00:00 UTC; project release date


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def write_json(p: Path, value: object) -> None:
    p.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def copy_inputs(source: Path, target: Path) -> list[dict]:
    """Copy project inputs without carrying previous build/output directories."""
    ignored = shutil.ignore_patterns('__pycache__', '*.pyc', 'outputs', 'qa', 'drafts', '.git', 'history')
    shutil.copytree(source, target, ignore=ignored)
    return [{'original': str(source / p.relative_to(target)), 'staged': p.relative_to(target).as_posix(),
             'sha256': sha(p), 'bytes': p.stat().st_size}
            for p in sorted(target.rglob('*')) if p.is_file()]


def load_entry(entry: dict, base: Path) -> dict:
    figure_dir = (base / entry['figure_directory']).resolve(strict=True)
    text_dir = (base / entry.get('text_directory', entry['figure_directory'])).resolve(strict=True)
    figure_file = entry.get('figure_file', 'figure.tex')
    rel = Path(figure_file)
    if rel.is_absolute() or '..' in rel.parts or not (figure_dir / rel).is_file():
        raise ValueError('figure_file must name an existing relative file inside figure_directory')
    if not re.fullmatch(r'[a-z][a-z0-9_]*', entry['id']):
        raise ValueError('entry id must be lower-case ASCII letters, digits and underscores')
    for name in REQUIRED_TEXT:
        p = text_dir / name
        if not p.is_file() or not p.read_text(encoding='utf-8').strip():
            raise ValueError(f'Missing or empty human-written TeX source: {p}')
    if entry.get('venue', 'cvpr') not in ('cvpr', 'article', 'neurips'):
        raise ValueError('venue must be cvpr, article or neurips')
    if entry.get('placement', 'teaser') not in ('teaser', 'wide_float', 'column'):
        raise ValueError('placement must be teaser, wide_float or column')
    metrics_path = (base / entry['metrics_file']).resolve(strict=True) if entry.get('metrics_file') else None
    return {**entry, 'figure_dir_path': figure_dir, 'text_dir_path': text_dir,
            'metrics_path': metrics_path,
            'figure_file': figure_file, 'venue': entry.get('venue', 'cvpr'),
            'placement': entry.get('placement', 'teaser')}


def preamble(job: Path, entry: dict, standalone: bool) -> str:
    if standalone:
        head = r'\documentclass[border=0pt]{standalone}'
    elif entry['venue'] == 'cvpr':
        head = r'''\documentclass[10pt,twocolumn,letterpaper]{article}
\usepackage[pagenumbers]{cvpr}
\usepackage{cuted}
\usepackage{caption}'''
    elif entry['venue'] == 'neurips':
        head = r'''\documentclass{article}
\usepackage[preprint,nonatbib]{neurips_2026}
\usepackage{caption}'''
    else:
        columns = '' if entry.get('article_columns', 2) == 1 else ',twocolumn'
        head = r'\documentclass[10pt,letterpaper' + columns + r']{article}' + '\n' + r'''\usepackage[margin=18mm,columnsep=8mm]{geometry}
\usepackage{caption,cuted}'''
    head += '\n' + r'''\def\PaperFontSource{tex/paper_fonts.tex}
\def\FigureTypographySource{tex/figure_typography.tex}
\input{tex/figure_preamble.tex}
\usepackage{import,catchfile}
\usepackage[hidelinks]{hyperref}
\ifdefined\pdfinfoomitdate\pdfinfoomitdate=1\fi
\ifdefined\pdftrailerid\pdftrailerid{}\fi
\ifdefined\pdfsuppressptexinfo\pdfsuppressptexinfo=15\fi
\hfuzz=0pt\vfuzz=0pt
\hbadness=1000\vbadness=1000
\raggedbottom
\newcommand{\FigureAssetPath}{source/art/assets}
\newcommand{\ExperimentAssetPath}{source/art/assets}
\newcommand{\FigureSourcePath}{source/art}
\renewcommand{\PaperPlotAssetPath}{source/art}
\newcommand{\FigureData}{%
\IfFileExists{source/art/symbols.tex}{\input{source/art/symbols.tex}}{}
\IfFileExists{source/text/symbols.tex}{\input{source/text/symbols.tex}}{}
\IfFileExists{source/art/metrics.tex}{\input{source/art/metrics.tex}}{}
\IfFileExists{source/text/metrics.tex}{\input{source/text/metrics.tex}}{}
\IfFileExists{source/metadata/metrics.tex}{\input{source/metadata/metrics.tex}}{}
}
'''
    if entry['figure_file'].endswith('.pdf_tex'):
        figure_input = r'\import{source/art/}{' + entry['figure_file'] + '}'
    elif entry['figure_file'].endswith('.pdf'):
        figure_input = r'\includegraphics{source/art/' + entry['figure_file'] + '}'
    else:
        figure_input = r'\input{source/art/' + entry['figure_file'] + '}'
    head += r'\newcommand{\FigureInput}{\begingroup\FigureData\FigLabelFont ' + figure_input + r'\endgroup}' + '\n'
    head += r'''\newsavebox{\MeasuredFigure}
\AtBeginDocument{%
  \sbox{\MeasuredFigure}{\FigureInput}%
  \typeout{FIGURE-WIDTH-PT:\the\wd\MeasuredFigure}%
  \typeout{FIGURE-HEIGHT-PT:\the\ht\MeasuredFigure}%
  \typeout{FIGURE-DEPTH-PT:\the\dp\MeasuredFigure}%
  \typeout{PAPER-TEXTWIDTH-PT:\the\textwidth}%
  \typeout{PAPER-COLUMNWIDTH-PT:\the\columnwidth}%
}
'''
    if not standalone:
        head += r'\CatchFileDef{\FigureCaption}{source/text/caption.tex}{\endlinechar=32}' + '\n'
        limit = r'\columnwidth' if entry['placement'] == 'column' else r'\textwidth'
        head += r'\AtBeginDocument{\ifdim\wd\MeasuredFigure>' + limit + r'''
  \PackageError{figure-workflow}{Native figure width exceeds its manuscript slot}{Reflow the figure at the target width; the build never shrinks it automatically.}
\fi}
\title{\input{source/text/title.tex}}
\author{Scientific Figure Workflow}
\date{}
'''
    return head


def document(job: Path, entry: dict, standalone: bool) -> str:
    text = preamble(job, entry, standalone)
    if standalone:
        return text + r'\begin{document}\usebox{\MeasuredFigure}\end{document}' + '\n'
    caption = r'\caption{\FigureCaption}\label{fig:overview}\label{fig:main}'
    if entry['placement'] == 'teaser' and entry['venue'] != 'neurips':
        graphic = r'''\begin{strip}
\centering
\usebox{\MeasuredFigure}
\captionof{figure}{\FigureCaption}\label{fig:overview}\label{fig:main}
\end{strip}'''
    elif entry['placement'] == 'column' or entry['venue'] == 'neurips':
        graphic = r'\begin{figure}[htbp]\centering\usebox{\MeasuredFigure}' + '\n' + caption + r'\end{figure}'
    else:
        graphic = r'\begin{figure*}[t]\centering\usebox{\MeasuredFigure}' + '\n' + caption + r'\end{figure*}'
    return text + r'''\begin{document}
\maketitle
\begingroup\FigureData
''' + graphic + '\n' + r'''\input{source/text/body.tex}
\par\endgroup
\end{document}
'''


def run_tex(job: Path, engine: str, env: dict) -> dict:
    runs = []
    for i in range(2):
        argv = tex_command(engine, 'main.tex')
        start = datetime.now(timezone.utc).isoformat()
        p = subprocess.run(argv, cwd=job, env=env, capture_output=True, text=True,
                           encoding='utf-8', errors='replace', timeout=240)
        (job / f'run_{i+1}.stdout.txt').write_text(p.stdout, encoding='utf-8')
        (job / f'run_{i+1}.stderr.txt').write_text(p.stderr, encoding='utf-8')
        runs.append({'command': argv, 'started_at': start, 'returncode': p.returncode})
        if p.returncode:
            raise RuntimeError(f'TeX failed in {job}:\n{p.stdout[-2500:]}\n{p.stderr[-1000:]}')
    log = (job / 'main.log').read_text(encoding='utf-8', errors='replace')
    warnings = [line.strip() for line in log.splitlines()
                if re.search(r'Overfull \\[hv]box|undefined references|Missing character|Font Warning|Rerun to get', line)]
    overfull = re.findall(r'Overfull \\[hv]box \(([0-9.]+)pt', log)
    if any(float(v) > 0.2 for v in overfull):
        raise RuntimeError(f'Overfull TeX boxes in {job}: ' + '; '.join(warnings))
    if any('undefined references' in v or 'Missing character' in v for v in warnings):
        raise RuntimeError(f'Unresolved text in {job}: ' + '; '.join(warnings))
    if any('Font Warning' in v for v in warnings):
        raise RuntimeError(f'Font substitution in {job}: ' + '; '.join(warnings))
    dimensions = {key.lower().replace('-', '_'): float(value)
                  for key, value in re.findall(r'((?:FIGURE|PAPER)-[A-Z-]+):([0-9.]+)pt', log)}
    return {'runs': runs, 'warnings': warnings, 'dimensions_tex_pt': dimensions}


def inspect_pdf(job: Path, figure: bool) -> dict:
    pdf = job / 'main.pdf'
    d = fitz.open(pdf)
    pages = []
    embedded_fonts = {}
    for i, page in enumerate(d):
        for font in page.get_fonts(full=True):
            xref, _, kind, name = font[:4]
            if xref not in embedded_fonts:
                buffer = d.extract_font(xref)[3] if xref else b''
                if not buffer or kind == 'Type3':
                    raise RuntimeError('PDF font must be embedded as outlines: ' + str((name, kind)))
                embedded_fonts[xref] = {'name': name, 'kind': kind, 'embedded_bytes': len(buffer)}
        spans = [s for b in page.get_text('dict')['blocks'] if 'lines' in b
                 for line in b['lines'] for s in line['spans'] if s['text'].strip()]
        outside = [s['text'] for s in spans if not (page.rect + (-0.5, -0.5, 0.5, 0.5)).contains(fitz.Rect(s['bbox']))]
        if outside:
            raise RuntimeError('Text outside PDF page: ' + repr(outside))
        for dpi in ((96, 300) if figure else (96, 144)):
            page.get_pixmap(dpi=dpi, alpha=False).save(job / f'page_{i+1}_{dpi}dpi.png')
        page.get_pixmap(dpi=96, colorspace=fitz.csGRAY, alpha=False).save(job / f'page_{i+1}_96dpi_gray.png')
        fonts = Counter((s['font'], round(s['size'], 3)) for s in spans)
        pages.append({'page': i+1, 'size_pt': [page.rect.width, page.rect.height],
                      'text_span_count': len(spans), 'text_outside_page': outside,
                      'fonts': [{'font': k[0], 'size_pt': k[1], 'span_count': v} for k, v in fonts.items()]})
    count = len(d)
    d.close()
    return {'pdf_sha256': sha(pdf), 'page_count': count, 'pages': pages,
            'embedded_fonts': list(embedded_fonts.values()),
            'visual_review_status': 'REQUIRES_ACTUAL_VIEW', 'geometry_check': 'PASS'}


def build_one(entry: dict, target: Path, engine: str, env: dict) -> dict:
    target.mkdir()
    sources = {}
    for kind in ('figure', 'paper'):
        job = target / kind
        (job / 'source').mkdir(parents=True)
        sources[kind] = {'art': copy_inputs(entry['figure_dir_path'], job / 'source/art'),
                         'text': copy_inputs(entry['text_dir_path'], job / 'source/text')}
        if entry.get('metrics_path'):
            (job / 'source/metadata').mkdir()
            shutil.copy2(entry['metrics_path'], job / 'source/metadata/metrics.tex')
            sources[kind]['metrics'] = {'original': str(entry['metrics_path']),
                                         'staged': 'source/metadata/metrics.tex',
                                         'sha256': sha(entry['metrics_path'])}
        # Avoid defining identical symbols or metrics twice when both input roots
        # are the same directory. The .tex authority itself remains unchanged.
        if entry['figure_dir_path'] == entry['text_dir_path']:
            for name in ('symbols.tex', 'metrics.tex'):
                (job / 'source/text' / name).unlink(missing_ok=True)
            sources[kind]['text'] = [r for r in sources[kind]['text'] if r['staged'] not in ('symbols.tex', 'metrics.tex')]
        shutil.copytree(PROJECT / 'tex', job / 'tex')
        shutil.copy2(FONT_SOURCE, job / 'tex/paper_fonts.tex')
        shutil.copy2(TYPOGRAPHY_SOURCE, job / 'tex/figure_typography.tex')
        if entry['venue'] == 'cvpr':
            shutil.copy2(PROJECT / 'vendor/cvpr/cvpr.sty', job / 'cvpr.sty')
        if entry['venue'] == 'neurips':
            shutil.copy2(PROJECT / 'vendor/neurips/neurips_2026.sty', job / 'neurips_2026.sty')
        (job / 'main.tex').write_text(document(job, entry, kind == 'figure'), encoding='utf-8')
        result = run_tex(job, engine, env)
        result['pdf'] = inspect_pdf(job, kind == 'figure')
        write_json(job / 'build.json', result)
    record = {'id': entry['id'], 'venue': entry['venue'], 'placement': entry['placement'],
              'status': 'BUILT_AND_GEOMETRY_CHECKED', 'sources': sources,
              'figure': json.loads((target/'figure/build.json').read_text(encoding='utf-8')),
              'paper': json.loads((target/'paper/build.json').read_text(encoding='utf-8'))}
    write_json(target / 'record.json', record)
    return record


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--manifest', type=Path, required=True)
    p.add_argument('--output', type=Path, required=True, help='New build directory')
    p.add_argument('--engine', default='pdflatex')
    p.add_argument('--only', nargs='*', help='Optional entry ids')
    p.add_argument('--tex-env', type=Path, help='Optional local TeX environment JSON; normal installations need none')
    args = p.parse_args()
    manifest = args.manifest.resolve(strict=True)
    out = args.output.resolve()
    if out.exists():
        p.error('output already exists; choose a new directory')
    engine = shutil.which(args.engine)
    if not engine:
        p.error('TeX engine not found: ' + args.engine)
    env = os.environ.copy()
    if args.tex_env:
        env.update(json.loads(args.tex_env.read_text(encoding='utf-8')))
    raw = json.loads(manifest.read_text(encoding='utf-8'))
    epoch = int(raw.get('source_date_epoch', DEFAULT_SOURCE_DATE_EPOCH))
    env.update(SOURCE_DATE_EPOCH=str(epoch), FORCE_SOURCE_DATE='1', TZ='UTC')
    if args.only:
        unknown = set(args.only) - {e['id'] for e in raw['figures']}
        if unknown:
            p.error('Unknown figure ids: ' + ', '.join(sorted(unknown)))
    entries = [load_entry(e, manifest.parent) for e in raw['figures'] if not args.only or e['id'] in args.only]
    if not entries:
        p.error('No figure entries selected')
    ids = [e['id'] for e in entries]
    if len(ids) != len(set(ids)):
        p.error('Duplicate figure ids')
    for entry in entries:
        for source in (entry['figure_dir_path'], entry['text_dir_path']):
            if out == source or out.is_relative_to(source):
                p.error('output must be outside all figure/text input directories')
    out.mkdir(parents=True)
    report = {'status': 'RUNNING', 'started_at': datetime.now(timezone.utc).isoformat(),
              'manifest_sha256': sha(manifest), 'engine': engine, 'python': sys.version,
              'engine_info': engine_info(engine),
              'tool_source_sha256': {f.name: sha(f) for f in sorted((PROJECT / 'tools').glob('*.py'))},
              'shared_preamble_sha256': sha(PROJECT / 'tex/figure_preamble.tex'),
              'shared_font_source_sha256': sha(FONT_SOURCE),
              'shared_typography_source_sha256': sha(TYPOGRAPHY_SOURCE),
              'source_date_epoch': epoch,
              'platform': sys.platform, 'entries': []}
    try:
        for e in entries:
            report['entries'].append(build_one(e, out / e['id'], engine, env))
        report['status'] = 'PASS_BUILD_AND_GEOMETRY'
    except Exception as err:
        report['status'] = 'FAILED'
        report['error'] = str(err)
        raise
    finally:
        report['completed_at'] = datetime.now(timezone.utc).isoformat()
        write_json(out / 'BUILD_REPORT.json', report)
    print(json.dumps({'status': report['status'], 'figures': len(entries), 'output': str(out)}, ensure_ascii=False))


if __name__ == '__main__':
    main()
