#!/usr/bin/env python3
"""Portable native-size TeX build for semantic-comic design studies."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

from compose import BUILDERS, PALETTE, compose

ROOT = Path(__file__).resolve().parent
EXAMPLES = ROOT.parent
sys.path.insert(0, str(EXAMPLES/'fig1_paper_suite/tools'))
from tex_engine import tex_command, engine_info

PROFILES = ('paper-serif','coordinated-sans','computer-modern','latin-modern','manuscript')

def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def write(path, text):
    Path(path).write_text(text, encoding='utf-8', newline='\n')

def font_source(profile, supplied=None):
    if profile=='manuscript':
        if supplied is None:raise ValueError('--paper-fonts is required for manuscript profile')
        return Path(supplied).read_text(encoding='utf-8')
    if profile in ('paper-serif','coordinated-sans'):
        return (EXAMPLES/'paper_fonts.tex').read_text(encoding='utf-8')
    # Preserve the existing CM route (OT1 + embedded Computer Modern Type 1).
    # T1 with bare cmr selects EC; it needs a separate cm-super installation.
    common=r'''\usepackage{fix-cm}
\usepackage{amsmath,amssymb}
'''
    return common+(r'\usepackage[T1]{fontenc}'+'\n'+r'\usepackage{lmodern}'+'\n'
                   if profile=='latin-modern' else '')

def preamble():
    lines=[r'\usepackage{graphicx,xcolor,tikz}',
           r'\ifdefined\pdfinfoomitdate\pdfinfoomitdate=1\fi',
           r'\ifdefined\pdftrailerid\pdftrailerid{}\fi',
           r'\usetikzlibrary{arrows.meta,calc,positioning,shapes.geometric}',
           r'\input{figure_typography.tex}',
           r'\tikzset{every picture/.style={font=\FigLabelFont},>=Latex}']
    lines.extend(r'\definecolor{'+k+'}{HTML}{'+v+'}' for k,v in PALETTE.items())
    return '\n'.join(lines)+'\n'

def family_declaration(profile):
    if profile=='coordinated-sans':return r'\newcommand{\FigureFontFamily}{\sffamily}'+'\n'
    if profile=='manuscript':return r'\providecommand{\FigureFontFamily}{\normalfont}'+'\n'
    return ''

def standalone(profile):
    family=family_declaration(profile)
    return r'''\documentclass[tikz,border=0pt]{standalone}
\input{paper_fonts.tex}
'''+family+r'''\input{preamble.tex}
\begin{document}
\input{figure.tex}
\end{document}
'''

def paper(profile):
    family=family_declaration(profile)
    return r'''\documentclass[10pt,letterpaper]{article}
\usepackage[left=0.8125in,right=0.8125in,top=0.7in,bottom=0.75in,columnsep=0.3125in]{geometry}
\input{paper_fonts.tex}
'''+family+r'''\input{preamble.tex}
\usepackage{multicol,caption,catchfile}
\usepackage[hidelinks]{hyperref}
\captionsetup{font=small,labelfont=bf}
\brokenpenalty=10000
\widowpenalty=10000
\clubpenalty=10000
\CatchFileDef{\FigureCaption}{caption.tex}{\endlinechar=32}
\newsavebox{\ComicBox}
\AtBeginDocument{%
 \sbox{\ComicBox}{\input{figure.tex}\unskip}%
 \ifdim\wd\ComicBox>\textwidth
  \PackageError{semantic-comic}{Figure exceeds manuscript width}{Reflow the native source.}%
 \fi}
\title{\input{title.tex}}
\author{}
\date{}
\raggedbottom
\begin{document}
\maketitle
\begin{center}
\centering
\usebox{\ComicBox}
\captionof{figure}{\FigureCaption}\label{fig:overview}
\end{center}
\begin{multicols}{2}
\raggedcolumns
\input{body.tex}
\end{multicols}
\end{document}
'''

def compile_tex(executable, filename, job, env, passes=1):
    records=[]
    for number in range(passes):
        command=tex_command(executable, filename)
        p=subprocess.run(command, cwd=job, env=env, capture_output=True, text=True,
                         encoding='utf-8', errors='replace', timeout=180)
        write(job/(Path(filename).stem+f'.pass{number+1}.txt'),p.stdout+'\n'+p.stderr)
        records.append({'argv':command,'returncode':p.returncode,'pass':number+1})
        if p.returncode:
            raise RuntimeError(f'TeX failed in {job.name}/{filename}: '+p.stdout[-2400:]+p.stderr[-500:])
    return records

def audit_and_render(pdf, label, output):
    import fitz
    import numpy as np
    from PIL import Image
    d=fitz.open(pdf)
    pages=[]
    for number,p in enumerate(d,1):
        # Read text and fonts in a fixed order before rasterization.
        fonts=[]
        for font in p.get_fonts(full=True):
            try:name,ext,kind,data=d.extract_font(font[0])
            except Exception:name,ext,kind,data=font[3],None,font[2],b''
            fonts.append({'xref':font[0],'name':name,'kind':kind,'embedded_bytes':len(data)})
        text=p.get_text('dict')
        spans=[]
        for b in text['blocks']:
            for line in b.get('lines',[]):
                spans.extend({'text':s['text'],'font':s['font'],'size_pdf_bp':s['size'],
                              'flags':s['flags'],'bbox_pdf_bp':list(s['bbox'])} for s in line['spans'])
        page={'page':number,'size_mm':[p.rect.width*25.4/72,p.rect.height*25.4/72],
              'fonts':fonts,'all_fonts_embedded':all(f['embedded_bytes']>0 for f in fonts),
              'type3_count':sum(f['kind']=='Type3' for f in fonts),'spans':spans,'renders':[]}
        for dpi in ([96,300] if label=='figure' else [96,144]):
            pix=p.get_pixmap(dpi=dpi,colorspace=fitz.csRGB,alpha=False)
            path=output/f'{label}_page_{number}_{dpi}dpi.png';pix.save(path)
            page['renders'].append({'path':path.name,'dpi':dpi,'sha256':sha(path)})
            if dpi==96:
                im=Image.frombytes('RGB',[pix.width,pix.height],pix.samples)
                gp=output/f'{label}_page_{number}_{dpi}dpi_gray.png';im.convert('L').save(gp)
                page['renders'].append({'path':gp.name,'dpi':dpi,'mode':'grayscale','sha256':sha(gp)})
            if label=='figure' and dpi==300:
                a=np.frombuffer(pix.samples,dtype=np.uint8).reshape(pix.height,pix.width,3)
                yy,xx=np.where(np.min(a,axis=2)<245)
                page['visible_outer_margins_mm']={
                    'left':float(xx.min()*25.4/dpi),'right':float((pix.width-1-xx.max())*25.4/dpi),
                    'top':float(yy.min()*25.4/dpi),'bottom':float((pix.height-1-yy.max())*25.4/dpi)}
        pages.append(page)
    return {'pdf':Path(pdf).name,'sha256':sha(pdf),'pages':pages}

def verify_native_placement(figure_report,paper_report,tolerance_bp=0.12):
    """Locate every figure text span at one common translation in the manuscript.

    A successful TeX exit can still lose a full-width box through an output-routine
    conflict. Check the actual PDF, including the unscaled positions and sizes.
    """
    reference=[s for s in figure_report['pages'][0]['spans'] if s['text'].strip()]
    if not reference:return {'status':'FAIL','reason':'No auditable figure text spans'}
    first=reference[0]
    def same(a,b):
        return a['text']==b['text'] and a['font']==b['font'] and abs(a['size_pdf_bp']-b['size_pdf_bp'])<0.02
    best={'status':'FAIL','matched_spans':0,'expected_spans':len(reference)}
    for page in paper_report['pages']:
        for anchor in page['spans']:
            if not same(first,anchor):continue
            dx=anchor['bbox_pdf_bp'][0]-first['bbox_pdf_bp'][0]
            dy=anchor['bbox_pdf_bp'][1]-first['bbox_pdf_bp'][1]
            matched=0;missing=[];used=set()
            for ref in reference:
                shifted=[v+(dx if i%2==0 else dy) for i,v in enumerate(ref['bbox_pdf_bp'])]
                choices=[i for i,s in enumerate(page['spans']) if i not in used and same(ref,s)
                         and max(abs(a-b) for a,b in zip(shifted,s['bbox_pdf_bp']))<=tolerance_bp]
                if choices:matched+=1;used.add(choices[0])
                else:missing.append({'text':ref['text'],'font':ref['font'],'size_pdf_bp':ref['size_pdf_bp']})
            if matched>best['matched_spans']:
                best={'status':'PASS' if matched==len(reference) else 'FAIL','page':page['page'],
                      'matched_spans':matched,'expected_spans':len(reference),
                      'translation_pdf_bp':[dx,dy],'tolerance_pdf_bp':tolerance_bp,'missing':missing}
            if best['status']=='PASS':return best
    return best

def build_case(case, style, profile, out, executable, env, supplied=None):
    job=out/(case+'__'+style+'__'+profile)
    job.mkdir(parents=True,exist_ok=True)
    for p in (ROOT/'cases'/case).glob('*'):
        if p.is_file():shutil.copyfile(p,job/p.name)
    write(job/'paper_fonts.tex',font_source(profile,supplied))
    shutil.copyfile(EXAMPLES/'figure_typography.tex',job/'figure_typography.tex')
    write(job/'preamble.tex',preamble())
    write(job/'figure_standalone.tex',standalone(profile))
    write(job/'paper.tex',paper(profile))
    spec=compose(case,job,style)
    used_assets=sorted({a['asset'] for a in spec['illustrations']}) if style=='comic' else []
    if used_assets:
        (job/'assets').mkdir(exist_ok=True)
        for name in used_assets:
            shutil.copyfile(ROOT/'assets'/(name+'.png'),job/'assets'/(name+'.png'))
    input_names=('title.tex','caption.tex','body.tex','scientific_contract.json',
                 'paper_fonts.tex','figure_typography.tex','preamble.tex',
                 'figure_standalone.tex','paper.tex','figure.tex','composition.json')
    inputs={name:sha(job/name) for name in input_names}
    inputs.update({'assets/'+name+'.png':sha(job/'assets'/(name+'.png')) for name in used_assets})
    commands=compile_tex(executable,'figure_standalone.tex',job,env)
    (job/'figure_standalone.pdf').replace(job/'figure.pdf')
    commands+=compile_tex(executable,'paper.tex',job,env,2)
    figures=audit_and_render(job/'figure.pdf','figure',job)
    paper_report=audit_and_render(job/'paper.pdf','paper',job)
    placement=verify_native_placement(figures,paper_report)
    changed=[k for k,v in inputs.items() if sha(job/k)!=v]
    expected=spec['canvas_mm'];actual=figures['pages'][0]['size_mm']
    errors=[]
    if changed:errors.append('Build changed inputs: '+','.join(changed))
    if placement['status']!='PASS':errors.append('Figure is missing, incomplete or rescaled in manuscript')
    if any(abs(a-e)>0.03 for a,e in zip(actual,expected)):errors.append('Native size changed')
    for r in [figures,paper_report]:
        if any(not p['all_fonts_embedded'] or p['type3_count'] for p in r['pages']):errors.append('Font embedding/Type3')
    font_warnings=[]
    for log in ('figure_standalone.log','paper.log'):
        text=(job/log).read_text(encoding='utf-8',errors='replace')
        # Retain warnings verbatim; visual review decides the impact of paragraph-level underfull boxes.
        if 'Missing character:' in text:errors.append('Missing glyph in '+log)
        if 'LaTeX Font Warning:' in text:
            font_warnings.append({'file':log,'warning':'LaTeX Font Warning; inspect complete build log'})
            errors.append('Font substitution/shape warning in '+log)
    report={'case':case,'style':style,'profile':profile,'status':'PASS_BUILD' if not errors else 'FAIL',
            'canvas_mm':expected,'input_sha256':inputs,'source_prose_sha256':{n:sha(ROOT/'cases'/case/n) for n in ('caption.tex','body.tex')},
            'figure':figures,'paper':paper_report,'native_placement':placement,
            'commands':commands,'font_warnings':font_warnings,'errors':errors}
    write(job/'record.json',json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    if errors:raise RuntimeError(str(errors))
    return {'case':case,'style':style,'profile':profile,'directory':job.name,
            'figure_sha256':figures['sha256'],'paper_sha256':paper_report['sha256'],
            'paper_pages':len(paper_report['pages']),'status':report['status']}

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--case',choices=['all',*BUILDERS],default='all')
    ap.add_argument('--style',choices=['comic','lineart','technical','all'],default='comic')
    ap.add_argument('--release-suite',action='store_true',help='Eight primary studies plus two controlled style variants')
    ap.add_argument('--font-profile',choices=PROFILES,default='paper-serif')
    ap.add_argument('--paper-fonts',type=Path)
    ap.add_argument('--engine',default='pdflatex')
    ap.add_argument('--tex-env',type=Path,help='Optional environment JSON for a particular TeX installation')
    ap.add_argument('--output',type=Path,default=ROOT/'outputs')
    args=ap.parse_args()
    executable=shutil.which(args.engine) or (str(Path(args.engine).resolve()) if Path(args.engine).is_file() else None)
    if not executable:ap.error('TeX engine not found: '+args.engine)
    env=os.environ.copy()
    if args.tex_env:
        d=json.loads(args.tex_env.read_text(encoding='utf-8'))
        env.update({str(k):str(v) for k,v in d.items()})
    cases=list(BUILDERS) if args.case=='all' else [args.case]
    styles=['comic','lineart','technical'] if args.style=='all' else [args.style]
    out=args.output.resolve();out.mkdir(parents=True,exist_ok=True)
    if args.release_suite and (args.case!='all' or args.style!='comic'):
        ap.error('--release-suite uses its own case/style selection')
    selection=([(c,'comic') for c in BUILDERS]+[('memory_agent','lineart'),('feedback_repair','technical')]
               if args.release_suite else [(c,s) for c in cases for s in styles])
    reports=[]
    for case,style in selection:
        reports.append(build_case(case,style,args.font_profile,out,executable,env,args.paper_fonts))
        print(json.dumps(reports[-1],ensure_ascii=False),flush=True)
    summary={'status':'PASS_BUILD','engine':executable,'engine_info':engine_info(executable),
             'platform':sys.platform,'python':sys.version,'cases':reports,
             'scope':'Build, source identity, native dimensions, actual font streams and previews. Independent visual review is recorded separately.'}
    write(out/'BUILD_REPORT.json',json.dumps(summary,ensure_ascii=False,indent=2)+'\n')
    return 0

if __name__=='__main__':
    raise SystemExit(main())
