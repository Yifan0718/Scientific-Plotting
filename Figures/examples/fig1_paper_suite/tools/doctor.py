"""Check a real TeX installation, including a compiled font/TikZ smoke test."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

import fitz
from tex_engine import engine_info, tex_command


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--output', type=Path, required=True, help='New diagnostics directory')
    p.add_argument('--engine', default='pdflatex')
    p.add_argument('--tex-env', type=Path)
    args = p.parse_args()
    out = args.output.resolve()
    if out.exists():
        p.error('output already exists')
    exe = shutil.which(args.engine)
    if exe is None:
        p.error('TeX engine not found: ' + args.engine)
    env = os.environ.copy()
    if args.tex_env:
        env.update(json.loads(args.tex_env.read_text(encoding='utf-8')))
    out.mkdir(parents=True)
    fonts = Path(__file__).resolve().parents[2] / 'paper_fonts.tex'
    typography = fonts.with_name('figure_typography.tex')
    shutil.copy2(fonts, out / 'paper_fonts.tex')
    shutil.copy2(typography, out / 'figure_typography.tex')
    tex = r'''\documentclass{article}
\input{paper_fonts.tex}
\input{figure_typography.tex}
\usepackage{tikz,standalone,cuted,caption,catchfile,import}
\begin{document}
Paper text. {\FigLabelFont Ordinary figure labels. {\bfseries Ours.}}
\[\mathcal L=\sum_{i=1}^n\alpha_i\lVert\mathbf h_i-\mathbf z\rVert_2^2.\]
\begin{tikzpicture}[font=\FigLabelFont]
\node[draw] (a) {Input};\node[draw,right of=a,node distance=25mm] (b) {Summary};\draw[->] (a)--(b);
\end{tikzpicture}
\end{document}
'''
    (out / 'smoke.tex').write_text(tex, encoding='utf-8')
    argv = tex_command(exe, 'smoke.tex')
    r = subprocess.run(argv, cwd=out, env=env, capture_output=True, text=True,
                       encoding='utf-8', errors='replace', timeout=120)
    (out / 'stdout.txt').write_text(r.stdout, encoding='utf-8')
    (out / 'stderr.txt').write_text(r.stderr, encoding='utf-8')
    result = {'status': 'PASS' if r.returncode == 0 else 'FAIL', 'command': argv,
              'engine': engine_info(exe),
              'shared_font_source_sha256': hashlib.sha256(fonts.read_bytes()).hexdigest(),
              'shared_typography_source_sha256': hashlib.sha256(typography.read_bytes()).hexdigest(),
              'python': sys.version, 'platform': sys.platform, 'returncode': r.returncode}
    if r.returncode == 0:
        d = fitz.open(out / 'smoke.pdf')
        result['fonts'] = [list(f) for f in d[0].get_fonts(full=True)]
        result['pdf_sha256'] = hashlib.sha256((out / 'smoke.pdf').read_bytes()).hexdigest()
        d[0].get_pixmap(dpi=144, alpha=False).save(out / 'smoke.png')
        d.close()
    (out / 'DOCTOR.json').write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(result, ensure_ascii=False))
    raise SystemExit(r.returncode)


if __name__ == '__main__':
    main()
