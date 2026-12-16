"""Prepare same-width visual review evidence; this tool does not issue visual PASS.
The source crop and candidate are shown at a common physical width. Source crop
aspect ratio is retained, so extra height cannot be hidden by tight cropping.
"""
from __future__ import annotations
import argparse,hashlib,json
from pathlib import Path
import fitz
from PIL import Image
from matplotlib.font_manager import findfont

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def prepare(case):
    case=Path(case).resolve();s=json.loads((case/'sources.json').read_text());report=json.loads((case/'build_report.json').read_text())
    fig=fitz.open(case/'figure.pdf');fw,fh=fig[0].rect.width,fig[0].rect.height
    ref=Image.open(case/'original_reference.png');rh=fw*ref.height/ref.width
    gap=12;top=31;bottom=15
    doc=fitz.open();page=doc.new_page(width=2*fw+3*gap,height=max(fh,rh)+top+bottom)
    page.insert_font(fontname='ReviewFont',fontfile=findfont('DejaVu Sans'))
    page.insert_text((gap,12),'Original Fig. '+str(s['original_figure'])+'  |  '+s['case_id'],fontname='ReviewFont',fontsize=8)
    page.insert_text((2*gap+fw,12),'Candidate  |  '+report['font_profile'],fontname='ReviewFont',fontsize=8)
    page.insert_text((gap,24),f'Both panels: {fw*25.4/72:.2f} mm wide; complete source crop retained.',fontname='ReviewFont',fontsize=7)
    page.insert_image(fitz.Rect(gap,top,gap+fw,top+rh),filename=str(case/'original_reference.png'))
    page.show_pdf_page(fitz.Rect(2*gap+fw,top,2*gap+2*fw,top+fh),fig,0)
    doc.save(case/'comparison_same_width.pdf',garbage=4,deflate=True)
    page.get_pixmap(dpi=96,alpha=False).save(case/'comparison_same_width.png')
    geom={'case_id':s['case_id'],'original_figure':s['original_figure'],'source_reference_sha256':sha(case/'original_reference.png'),'candidate_pdf_sha256':sha(case/'figure.pdf'),'source_crop_pdf_bp':s['original_crop_pdf_bp'],'source_crop_native_mm':[(s['original_crop_pdf_bp'][2]-s['original_crop_pdf_bp'][0])*25.4/72,(s['original_crop_pdf_bp'][3]-s['original_crop_pdf_bp'][1])*25.4/72],'common_width_mm':fw*25.4/72,'source_height_at_common_width_mm':rh*25.4/72,'candidate_canvas_mm':[fw*25.4/72,fh*25.4/72],'source_to_candidate_height_ratio':fh/rh,'proof_files':['comparison_same_width.pdf','comparison_same_width.png','figure_1_96dpi.png','figure_1_300dpi.png','paper_1_144dpi.png'],'automated_scope':'Dimension and source identity evidence only; no automated visual-quality approval','release_count_eligible':False}
    (case/'comparison_geometry.json').write_text(json.dumps(geom,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    return geom
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('cases',type=Path,nargs='+');a=p.parse_args()
    for c in a.cases:
        r=prepare(c);print(r['case_id'],r['candidate_canvas_mm'],'source-height',round(r['source_height_at_common_width_mm'],2))
