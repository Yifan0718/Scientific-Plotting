#!/usr/bin/env python3
"""Build an alternate object/action layout of a real, complete paper figure.

A style variant preserves the original figure identity and never adds another
benchmark case. The output directory must be new; all labels are native TeX.
"""
from pathlib import Path
import argparse,json,shutil,sys
ROOT=Path(__file__).resolve().parents[1]
SUITE=ROOT/'examples/real_paper_reproductions'
sys.path.insert(0,str(SUITE/'tools'))
from method_scene_semantic import BUILDERS
from method_renderer import build_case,sha


def main():
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument('--case',choices=sorted(BUILDERS),required=True)
 p.add_argument('--output',type=Path,required=True)
 p.add_argument('--engine',default='pdflatex');p.add_argument('--tex-env',type=Path)
 p.add_argument('--font-profile',default='paper-serif',choices=['paper-serif','coordinated-sans','computer-modern','latin-modern','manuscript'])
 p.add_argument('--paper-fonts',type=Path);a=p.parse_args()
 out=a.output.expanduser().resolve()
 if out.exists():p.error('Output must be a new directory')
 if ROOT.is_relative_to(out):p.error('Output must not contain the source package')
 if a.font_profile=='manuscript' and a.paper_fonts is None:p.error('manuscript requires --paper-fonts')
 src=next((SUITE/'methods').glob(a.case+'_*'));out.mkdir(parents=True)
 for name in ('title.tex','caption.tex','body.tex','sources.json','scientific_brief.md','original_reference.png','original_reference.pdf','original_reference_recipe.md'):
  if (src/name).is_file():shutil.copyfile(src/name,out/name)
 shutil.copytree(src/'assets',out/'assets')
 record=json.loads((out/'sources.json').read_text(encoding='utf-8'))
 record['style_variant']='object_action_illustration'
 record['same_scientific_figure_as']=a.case
 record['reproduction_count_contribution']=0
 (out/'sources.json').write_text(json.dumps(record,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 with (out/'scientific_brief.md').open('a',encoding='utf-8') as f:
  f.write('\n## Alternate object/action layout\n\nThis variant preserves the same complete source figure. Object carriers and explicit transitions express the mechanism, while precise TeX labels and true image pixels remain independent. Its current classification is object/action illustration, not an automatically approved semantic comic. It is not a second reproduction case.\n')
 canvas=BUILDERS[a.case](out)
 result=build_case(out,canvas,engine=a.engine,tex_env=a.tex_env,font_profile=a.font_profile,paper_fonts=a.paper_fonts)
 result.update(style_variant='object_action_illustration',same_scientific_figure_as=a.case,
               scene_builder_sha256=sha(SUITE/'tools/method_scene_semantic.py'),
               release_count_eligible=False,reproduction_count_contribution=0)
 (out/'build_report.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 print(result['status'],a.case,'object/action layout')
 return 0

if __name__=='__main__':raise SystemExit(main())
