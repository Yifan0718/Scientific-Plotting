from pathlib import Path
import argparse,json,hashlib,fitz
p=Path(__file__).resolve().parent
a=argparse.ArgumentParser();a.add_argument("pdf");a.add_argument("--render",action="store_true");args=a.parse_args()
s=json.loads((p/"sources.json").read_text(encoding='utf-8'));e=json.loads((p/"extraction.json").read_text(encoding='utf-8'));pdf=Path(args.pdf)
assert hashlib.sha256(pdf.read_bytes()).hexdigest()==s["pdf_sha256"],"Wrong PDF version"
doc=fitz.open(pdf);page=doc[s["pdf_page_1based"]-1];paths=page.get_drawings()
def conv(x):
 if isinstance(x,(fitz.Point,fitz.Rect,fitz.Quad)):return conv(list(x))
 if isinstance(x,(tuple,list)):return [conv(v)for v in x]
 return x
def same(a,b):
 if isinstance(a,list):return len(a)==len(b)and all(same(x,y)for x,y in zip(a,b))
 if isinstance(a,(float,int))and isinstance(b,(float,int)):return abs(a-b)<1e-4
 return a==b
for i,expected in e["selected_paths"].items():
 actual=conv(paths[int(i)]["items"]);assert same(actual,expected["items"]),f"Vector path mismatch {i}"
if args.render:page.get_pixmap(clip=fitz.Rect(s["original_crop_pdf_bp"]),matrix=fitz.Matrix(4,4),alpha=False).save(p/"original_reference.png")
print("Pinned bytes and",len(e["selected_paths"]),"selected paths verified")
