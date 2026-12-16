"""Build the same real BYOL figure in all five supported typography modes."""
from __future__ import annotations
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import sys

PACKAGE=Path(__file__).resolve().parents[1]
SUITE=PACKAGE/'examples/real_paper_reproductions'
sys.path.insert(0,str(SUITE/'tools'))
from root_method_cases import byol
from method_renderer import build_case

PROFILES=('paper-serif','coordinated-sans','computer-modern','latin-modern','manuscript')

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--output',type=Path,required=True,help='A new output directory')
    ap.add_argument('--engine',default='pdflatex')
    ap.add_argument('--tex-env',type=Path)
    ap.add_argument('--paper-fonts',type=Path,help='Your manuscript font-only TeX preamble')
    args=ap.parse_args()
    out=args.output.resolve()
    if out.exists():raise SystemExit('Choose a new output directory; existing evidence is preserved.')
    out.mkdir(parents=True)
    manuscript=args.paper_fonts.resolve() if args.paper_fonts else out/'manuscript_font_fixture.tex'
    if args.paper_fonts is None:
        manuscript.write_text('% Explicit sample manuscript font source, shared with its proof page.\n'
            '\\usepackage[T1]{fontenc}\n\\usepackage{fix-cm,lmodern,amsmath,amssymb}\n'
            '\\newcommand{\\FigureFontFamily}{\\sffamily}\n',encoding='utf-8',newline='\n')
    source=SUITE/'methods/M05_byol'
    records=[]
    for profile in PROFILES:
        target=out/profile;target.mkdir()
        for name in ('caption.tex','body.tex','title.tex','sources.json'):
            shutil.copyfile(source/name,target/name)
        r=build_case(target,byol(),engine=args.engine,tex_env=args.tex_env,
            font_profile=profile,paper_fonts=manuscript if profile=='manuscript' else None)
        records.append({'profile':profile,'status':r['status'],'figure_pdf':str((target/'figure.pdf').relative_to(out)),
            'figure_sha256':r['pdfs']['figure']['sha256'],'paper_sha256':r['pdfs']['paper']['sha256'],
            'font_embedding_pass':r['font_embedding_pass'],'native_placement':r['native_placement']['status'],
            'fonts':[f['name'] for f in r['pdfs']['figure']['pages'][0]['fonts']]})
        print(profile,r['status'],flush=True)
    import fitz
    combined=fitz.open()
    for profile in PROFILES:
        with fitz.open(out/profile/'paper.pdf') as part:combined.insert_pdf(part)
    combined.save(out/'BYOL_FIVE_FONT_PAGES.pdf',garbage=4,deflate=True)
    payload={'status':'BUILT_FOR_VISUAL_REVIEW','case':'M05 BYOL Figure 2',
        'same_science_and_geometry':True,'count_as_distinct_reproductions':False,
        'manuscript_font_source_sha256':hashlib.sha256(manuscript.read_bytes()).hexdigest(),
        'manuscript_source_kind':'user_supplied' if args.paper_fonts else 'explicit_fixture',
        'profiles':records}
    (out/'FONT_PROOF_MANIFEST.json').write_text(json.dumps(payload,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')

if __name__=='__main__':main()
