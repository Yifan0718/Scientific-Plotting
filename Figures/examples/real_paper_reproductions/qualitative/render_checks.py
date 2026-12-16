"""Build high-resolution, grayscale and real-TeX-page candidate review artifacts.

This script performs rendering and integrity checks. It never grants visual or
independent acceptance; actual review records are written separately.
"""
from pathlib import Path
import argparse, concurrent.futures, hashlib, json, os, subprocess, sys
import fitz
from PIL import Image
B = Path(__file__).resolve().parent

def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def tex(s):
    for a, b in [('&', '\\&'), ('%', '\\%'), ('_', '\\_'), ('#', '\\#')]:
        s = s.replace(a, b)
    return s

def environment(override=None):
    from build import tex_environment
    return tex_environment(override)

def render(cid, env):
    f = B / 'cases' / cid
    c = json.loads((f / 'case.json').read_text(encoding='utf-8'))
    s = c['source']
    keep = {a['file'] for a in c['assets']}
    for p in (f / 'assets').glob('*.png'):
        if p.name not in keep:
            p.unlink()
    live = f / 'figure_live_text.svg'
    if live.exists():
        import re
        st = live.read_text(encoding='utf-8')
        for a in c['assets']:
            st = re.sub('(<image id="' + re.escape(a['id']) + '"[^>]*xlink:href=")[^"]*("/>)', lambda m: m[1] + 'assets/' + a['file'] + m[2], st)
        live.write_text(st, encoding='utf-8')
    doc = fitz.open(f / 'figure.pdf')
    p = doc[0]
    pix = p.get_pixmap(matrix=fitz.Matrix(300 / 72, 300 / 72), alpha=False)
    pix.save(f / 'figure_300dpi.png')
    im = Image.open(f / 'figure_300dpi.png').convert('RGB')
    im.convert('L').convert('RGB').save(f / 'figure_grayscale.png', optimize=True)
    ref = Image.open(f / 'original_reference.png').convert('RGB')
    ref.resize((im.width, round(ref.height * im.width / ref.width)), Image.Resampling.LANCZOS).save(f / 'original_at_same_width.png', optimize=True)
    wrapper = "#!/usr/bin/env python3\nfrom pathlib import Path\nimport subprocess,sys\nroot=Path(__file__).resolve().parents[2]\nsubprocess.run([sys.executable,str(root/'rebuild.py'),Path(__file__).resolve().parent.name,*sys.argv[1:]],check=True)\n"
    (f / 'build.py').write_text(wrapper, encoding='utf-8')
    authors = ', '.join(s['authors'])
    lines = ['\\pdfinfoomitdate=1', '\\pdftrailerid{}', '\\pdfsuppressptexinfo=15', '\\documentclass[10pt]{article}', '\\usepackage[a4paper,margin=15mm]{geometry}', '\\input{../../paper_fonts.tex}', '\\usepackage{graphicx,xcolor}', '\\usepackage[hidelinks]{hyperref}', '\\setlength{\\parindent}{0pt}', '\\setlength{\\parskip}{3pt}', '\\pagestyle{empty}', '\\begin{document}', '{\\bfseries ' + tex(cid + '  ' + c['title']) + '}\\par\\vspace{2mm}', '\\includegraphics[width=180mm]{figure.pdf}\\par', '{\\fontsize{9}{10.5}\\selectfont\\textbf{Figure.}\\enspace\\input{caption.tex}\\par}\\vspace{2mm}', '{\\normalsize\\input{body.tex}\\par}', '\\vspace{1mm}', '{\\fontsize{8}{9}\\selectfont', '\\begin{thebibliography}{1}', '\\bibitem{real_' + cid.lower() + '} ' + tex(authors) + '. ' + tex(s['title']) + '. ' + tex(s['venue']) + ', ' + str(s['year']) + '. Figure ' + tex(s['figure']) + '.', '\\end{thebibliography}', '}', '\\end{document}']
    (f / 'paper_page.tex').write_text('\n'.join(lines) + '\n', encoding='utf-8')
    for _ in range(2):
        from build import run_tex
        r = run_tex(f, 'paper_page.tex', env)
        if r.returncode:
            (f / 'paper_page_error.txt').write_text(r.stdout, encoding='utf-8')
            raise RuntimeError(cid + ': TeX page failed: ' + r.stdout[-900:])
    (f / 'paper.pdf').write_bytes((f / 'paper_page.pdf').read_bytes())
    pp = fitz.open(f / 'paper_page.pdf')
    assert len(pp) == 1, (cid, 'paper overflows to', len(pp), 'pages')
    pp[0].get_pixmap(matrix=fitz.Matrix(160 / 72, 160 / 72), alpha=False).save(f / 'paper_page.png')
    vals = {'case_id': cid, 'status': 'CANDIDATE_RENDERED_NOT_VISUALLY_ACCEPTED', 'final_accepted': False, 'independent_review': False, 'color_dpi': 300, 'paper_page_count': len(pp), 'review_files': {n: {'path': n, 'sha256': sha(f / n)} for n in ['original_reference.png', 'original_at_same_width.png', 'figure.pdf', 'figure.svg', 'figure.png', 'figure_300dpi.png', 'figure_grayscale.png', 'comparison.png', 'paper_page.tex', 'paper_page.pdf', 'paper_page.png']}}
    (f / 'review_artifacts.json').write_text(json.dumps(vals, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    for suffix in ['aux', 'log', 'out']:
        q = f / ('paper_page.' + suffix)
        if q.exists():
            q.unlink()
    print(cid, 'review artifacts rendered', flush=True)
    return cid

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('ids', nargs='*')
    ap.add_argument('--tex-env-json')
    ap.add_argument('--engine')
    a = ap.parse_args()
    env = environment(a.tex_env_json)
    if a.engine:
        env['PAPER_TEX_ENGINE'] = a.engine
    ids = a.ids or [c['id'] for c in json.loads((B / 'case_definitions.json').read_text(encoding='utf-8'))]
    with concurrent.futures.ThreadPoolExecutor(2) as pool:
        list(pool.map(lambda cid: render(cid, env), ids))
if __name__ == '__main__':
    main()
