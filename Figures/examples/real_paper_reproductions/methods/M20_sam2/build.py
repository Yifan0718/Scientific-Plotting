"""Portable rebuild for this complete real-paper figure."""
from pathlib import Path
import argparse,sys,json,hashlib
HERE=Path(__file__).resolve().parent
TOOLS=HERE.parents[1]/'tools'
sys.path.insert(0,str(TOOLS))
from method_renderer import build_case
from method_scenes_b import CASES
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--engine',default='pdflatex')
    p.add_argument('--tex-env',type=Path)
    p.add_argument('--font-profile',default='paper-serif',choices=['paper-serif','coordinated-sans','computer-modern','latin-modern','manuscript'])
    p.add_argument('--paper-fonts',type=Path)
    a=p.parse_args()
    result=build_case(HERE,CASES['M20'](HERE),engine=a.engine,tex_env=a.tex_env,font_profile=a.font_profile,paper_fonts=a.paper_fonts)
    result['scene_builder_sha256']=hashlib.sha256((TOOLS/'method_scenes_b.py').read_bytes()).hexdigest()
    result['release_count_eligible']=False
    result['release_stage']='candidate; final workflow freeze and clean rebuild precede independent release signoff'
    (HERE/'build_report.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(result['status'],HERE.name)
