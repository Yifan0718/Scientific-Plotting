"""Render review views; this command never assigns a quality judgment."""
from pathlib import Path
import argparse, hashlib, json
import fitz
from PIL import Image, ImageDraw

def main():
 a=argparse.ArgumentParser();a.add_argument('case');a.add_argument('--original-pdf');a.add_argument('--dpi',type=float,default=96);args=a.parse_args();p=Path(args.case).resolve();s=json.loads((p/'sources.json').read_text(encoding='utf-8'));f=fitz.open(p/'figure.pdf');f[0].get_pixmap(matrix=fitz.Matrix(args.dpi/72,args.dpi/72),alpha=False).save(p/'figure_native.png');Image.open(p/'figure_native.png').convert('L').save(p/'figure_native_gray.png');paper=fitz.open(p/'paper.pdf');paper[0].get_pixmap(matrix=fitz.Matrix(args.dpi/72,args.dpi/72),alpha=False).save(p/'paper_native.png')
 if args.original_pdf:
  pdf=Path(args.original_pdf);assert hashlib.sha256(pdf.read_bytes()).hexdigest()==s['pdf_sha256'],'Wrong pinned PDF bytes';d=fitz.open(pdf);d[s['pdf_page_1based']-1].get_pixmap(clip=fitz.Rect(s['original_crop_pdf_bp']),matrix=fitz.Matrix(4,4),alpha=False).save(p/'original_reference.png')
  ims=[Image.open(p/n).convert('RGB')for n in ['original_reference.png','figure.png']];width=1060;ims=[im.resize((width,round(im.height*width/im.width)),Image.Resampling.LANCZOS)for im in ims];out=Image.new('RGB',(2160,max(im.height for im in ims)+46),'#e7edf0');draw=ImageDraw.Draw(out)
  for i,im in enumerate(ims):out.paste(im,(20+i*1080,36));draw.text((20+i*1080,10),'Pinned complete original'if i==0 else'Editable reconstruction at equal width',fill='black')
  out.save(p/'comparison_same_width.png')
 print('Review images rendered. No automatic quality decision was made.')
if __name__=='__main__':main()
