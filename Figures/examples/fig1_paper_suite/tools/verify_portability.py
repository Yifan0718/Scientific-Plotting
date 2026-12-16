"""Exercise relocated builds, deterministic PDFs, and TeX-caption independence.

This is a focused integration probe. It records the actual operating system;
running it on Linux does not imply that Windows or macOS was executed.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys

import fitz


PROJECT = Path(__file__).resolve().parents[1]


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--output', type=Path, required=True)
    p.add_argument('--tex-env', type=Path)
    p.add_argument('--engine', default='pdflatex')
    args = p.parse_args()
    out = args.output.resolve()
    if out.exists():
        p.error('Use a new output directory')
    out.mkdir(parents=True)
    portable = out / '中文 空格 workspace' / 'project'
    portable.mkdir(parents=True)
    shutil.copy2(PROJECT.parent / 'paper_fonts.tex', portable.parent / 'paper_fonts.tex')
    shutil.copy2(PROJECT.parent / 'figure_typography.tex', portable.parent / 'figure_typography.tex')
    # Copy only the tested bridge and its shared dependencies. The figure cases
    # and plot modules stay at their normal locations in the full package.
    for directory in ('tools', 'tex', 'vendor', 'svg_bridge'):
        shutil.copytree(PROJECT / directory, portable / directory,
                        ignore=shutil.ignore_patterns('__pycache__', '*.pyc'))
    manifest = {'figures': [{'id': 'svg_bridge', 'figure_directory': 'svg_bridge/exported',
                            'text_directory': 'svg_bridge', 'figure_file': 'artwork.pdf_tex',
                            'venue': 'cvpr', 'placement': 'teaser'}]}
    (portable / 'probe.json').write_text(json.dumps(manifest, indent=2) + '\n', encoding='utf-8')
    unrelated = out / 'unrelated working directory'
    unrelated.mkdir()
    report = {'native_platform_executed': sys.platform,
              'other_native_platforms_executed': [],
              'shared_font_source_sha256': digest(portable.parent / 'paper_fonts.tex'),
              'shared_typography_source_sha256': digest(portable.parent / 'figure_typography.tex'),
              'checks': {}, 'runs': []}
    for run in ('first', 'second', 'caption_edit', 'symbol_edit'):
        if run == 'caption_edit':
            cap = portable / 'svg_bridge/caption.tex'
            text = cap.read_text(encoding='utf-8')
            # A fixture edit, not a prose-generation mechanism. It deliberately
            # touches only the human-authored caption authority.
            assert 'Local feature fields' in text
            cap.write_text(text.replace('Local feature fields', 'Aligned local feature fields', 1), encoding='utf-8')
        if run == 'symbol_edit':
            symbols = portable / 'svg_bridge/symbols.tex'
            text = symbols.read_text(encoding='utf-8')
            assert r'\mathbf{z}' in text
            symbols.write_text(text.replace(r'\mathbf{z}', r'\mathbf{s}'), encoding='utf-8')
        target = out / run
        argv = [sys.executable, str(portable / 'tools/build.py'), '--manifest', str(portable / 'probe.json'),
                '--output', str(target), '--engine', args.engine]
        if args.tex_env:
            argv += ['--tex-env', str(args.tex_env.resolve(strict=True))]
        proc = subprocess.run(argv, cwd=unrelated, capture_output=True, text=True,
                              encoding='utf-8', errors='replace', timeout=600)
        (out / (run + '.stdout.txt')).write_text(proc.stdout, encoding='utf-8')
        (out / (run + '.stderr.txt')).write_text(proc.stderr, encoding='utf-8')
        report['runs'].append({'name': run, 'command': argv, 'returncode': proc.returncode})
        if proc.returncode:
            raise RuntimeError(proc.stderr[-3000:])
    rel = Path('svg_bridge')
    def artifact(run: str, kind: str, name: str) -> Path:
        return out / run / rel / kind / name
    checks = report['checks']
    checks['unicode_and_space_paths'] = True
    checks['unrelated_working_directory'] = True
    checks['figure_pdf_byte_reproducible'] = digest(artifact('first', 'figure', 'main.pdf')) == digest(artifact('second', 'figure', 'main.pdf'))
    checks['paper_pdf_byte_reproducible'] = digest(artifact('first', 'paper', 'main.pdf')) == digest(artifact('second', 'paper', 'main.pdf'))
    checks['caption_edit_preserves_figure_pdf'] = digest(artifact('first', 'figure', 'main.pdf')) == digest(artifact('caption_edit', 'figure', 'main.pdf'))
    checks['caption_edit_changes_paper_pdf'] = digest(artifact('first', 'paper', 'main.pdf')) != digest(artifact('caption_edit', 'paper', 'main.pdf'))
    with fitz.open(artifact('caption_edit', 'paper', 'main.pdf')) as pdf:
        checks['edited_caption_reaches_paper_text'] = 'Aligned local feature fields' in ''.join(page.get_text() for page in pdf)
    checks['symbol_edit_changes_figure_pdf'] = digest(artifact('caption_edit', 'figure', 'main.pdf')) != digest(artifact('symbol_edit', 'figure', 'main.pdf'))
    checks['symbol_edit_changes_paper_pdf'] = digest(artifact('caption_edit', 'paper', 'main.pdf')) != digest(artifact('symbol_edit', 'paper', 'main.pdf'))
    import re
    for kind in ('figure', 'paper'):
        with fitz.open(artifact('symbol_edit', kind, 'main.pdf')) as pdf:
            text = ''.join(page.get_text() for page in pdf)
            checks['shared_symbol_reaches_' + kind] = bool(re.search(r'\bs\b', text)) and not bool(re.search(r'\bz\b', text))
    report['status'] = 'PASS' if all(checks.values()) else 'FAILED'
    (out / 'PORTABILITY.json').write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({'status': report['status'], 'checks': checks}, ensure_ascii=False))
    if report['status'] != 'PASS':
        raise SystemExit(1)


if __name__ == '__main__':
    main()
