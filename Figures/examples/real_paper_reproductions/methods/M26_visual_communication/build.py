"""Build the complete visual-communication Figure 1 with native TeX labels."""
from pathlib import Path
import argparse,json,sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]/'tools'))
from method_scene_communication import scene
from method_renderer import build_case,sha
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument('--engine',default='pdflatex');p.add_argument('--tex-env',type=Path)
 p.add_argument('--font-profile',default='paper-serif',choices=['paper-serif','coordinated-sans','computer-modern','latin-modern','manuscript'])
 p.add_argument('--paper-fonts',type=Path);a=p.parse_args()
 canvas=scene(HERE)
 r=build_case(HERE,canvas,engine=a.engine,tex_env=a.tex_env,font_profile=a.font_profile,paper_fonts=a.paper_fonts)
 r['scene_builder_sha256']=sha(HERE.parents[1]/'tools/method_scene_communication.py')
 r['release_count_eligible']=False
 r['release_stage']='author development candidate; independent frozen-workflow benchmark is separate'
 (HERE/'build_report.json').write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 print(r['status'],HERE.name)
