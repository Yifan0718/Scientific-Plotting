#!/usr/bin/env python3
"""Audit actual PDF glyph placement and render a registered manuscript crop."""
from __future__ import annotations
import argparse,copy,hashlib,json,sys
from pathlib import Path
import fitz
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'examples'))
from pdf_text_placement import extract_pdf_glyphs,verify_native_placement


def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def report_pdf(doc):return {'pages':[{'page':i+1,'glyphs':extract_pdf_glyphs(p),'spans':[]} for i,p in enumerate(doc)]}


def main():
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument('--figure',type=Path,required=True);p.add_argument('--paper',type=Path,required=True)
 p.add_argument('--output',type=Path,required=True);p.add_argument('--exercise-negative',action='store_true')
 a=p.parse_args();out=a.output.resolve()
 if out.exists():p.error('Output exists; use a new directory.')
 out.mkdir(parents=True)
 figure=fitz.open(a.figure);paper=fitz.open(a.paper)
 fr=report_pdf(figure);pr=report_pdf(paper)
 result=verify_native_placement(fr,pr)
 result.update(figure_sha256=sha(a.figure),paper_sha256=sha(a.paper),
               verifier_sha256=sha(ROOT/'examples/pdf_text_placement.py'))
 if result['status']=='PASS':
  dx,dy=result['translation_pdf_bp'];page=result['page']-1
  rect=figure[0].rect;clip=fitz.Rect(rect.x0+dx,rect.y0+dy,rect.x1+dx,rect.y1+dy)
  normalized=fitz.open();dst=normalized.new_page(width=rect.width,height=rect.height)
  dst.show_pdf_page(dst.rect,paper,page,clip=clip)
  normalized.save(out/'registered_paper_figure.pdf',deflate=True,no_new_id=True)
  images=[figure[0].get_pixmap(dpi=300,alpha=False),dst.get_pixmap(dpi=300,alpha=False)]
  for name,pix in zip(('standalone_300dpi.png','registered_300dpi.png'),images):pix.save(out/name)
  arrays=[np.frombuffer(pix.samples,dtype=np.uint8).reshape(pix.height,pix.width,pix.n) for pix in images]
  difference=np.abs(arrays[0].astype(float)-arrays[1].astype(float))
  result['registered_render']={'dpi':300,'shape':list(arrays[0].shape),'mean_absolute_channel_difference_0_255':float(difference.mean()),
                               'fraction_pixels_any_channel_diff_gt_32':float((difference.max(axis=2)>32).mean())}
  # Actual small glyph evidence for the span-grouping regression, when present.
  js=[g for g in fr['pages'][0]['glyphs'] if g['text']=='j' and g['size_pdf_bp']<7]
  result['small_j_crops']=[]
  for n,g in enumerate(js,1):
   crop=fitz.Rect(g['bbox_pdf_bp'])+(-1.5,-1.5,1.5,1.5)
   image_pair=[figure[0].get_pixmap(dpi=900,clip=crop,alpha=False),dst.get_pixmap(dpi=900,clip=crop,alpha=False)]
   for prefix,pix in zip(('source','paper'),image_pair):pix.save(out/f'j_{n}_{prefix}.png')
   arr=[np.frombuffer(pix.samples,dtype=np.uint8).astype(float) for pix in image_pair]
   result['small_j_crops'].append({'glyph':g,'mean_absolute_channel_difference_0_255':float(np.abs(arr[0]-arr[1]).mean())})
  if a.exercise_negative:
   target=next((g for g in fr['pages'][0]['glyphs'] if g['text']=='j'),fr['pages'][0]['glyphs'][-1])
   expected=[target['origin_pdf_bp'][0]+dx,target['origin_pdf_bp'][1]+dy]
   candidates=[(i,g) for i,g in enumerate(pr['pages'][page]['glyphs']) if g['text']==target['text'] and g['font']==target['font']]
   position,glyph=min(candidates,key=lambda x:max(abs(a-b) for a,b in zip(x[1]['origin_pdf_bp'],expected)))
   probes={}
   omitted=copy.deepcopy(pr);omitted['pages'][page]['glyphs'].pop(position)
   probes['ledger_omitted_visible_glyph']=verify_native_placement(fr,omitted)
   moved=copy.deepcopy(pr);g=moved['pages'][page]['glyphs'][position]
   g['origin_pdf_bp'][0]+=1;g['bbox_pdf_bp'][0]+=1;g['bbox_pdf_bp'][2]+=1
   probes['ledger_glyph_shifted_one_bp']=verify_native_placement(fr,moved)
   replaced=copy.deepcopy(pr);replaced['pages'][page]['glyphs'][position]['text']='?'
   probes['ledger_wrong_character']=verify_native_placement(fr,replaced)
   result['extracted_ledger_fault_injections']={k:{'status':v['status'],'missing':v.get('missing')} for k,v in probes.items()}
   if any(v['status']!='FAIL' for v in probes.values()):result['status']='FAIL'
  normalized.close()
 (out/'PLACEMENT.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 print(json.dumps(result,ensure_ascii=False,indent=2))
 return 0 if result['status']=='PASS' else 1
if __name__=='__main__':raise SystemExit(main())
