#!/usr/bin/env python3
"""Rebuild historical full-page rasters from exact source PDFs.

This is an evidence-cache utility. It never records a human/agent viewing event,
never upgrades reading status and never substitutes a full page for an unknown
historical crop. Original hashes and reviewer identities remain unchanged.
"""
from pathlib import Path
import argparse,json,hashlib,re,datetime
import fitz

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--project-root',type=Path,required=True);ap.add_argument('--library',type=Path,default=Path(__file__).resolve().parents[1]/'research/full_paper_library');ap.add_argument('--paper',action='append');ap.add_argument('--all',action='store_true');ap.add_argument('--output',type=Path);a=ap.parse_args()
 if not a.all and not a.paper:ap.error('Choose --paper P001 (repeatable) or --all explicitly.')
 root=a.project_root.resolve();lib=a.library.resolve();report=json.loads((lib/'STRICT_COMPLETENESS_AUDIT.json').read_text());reg=json.loads((lib/'source_registry.json').read_text())['papers'];out=a.output or root/'v15_work/full_paper_library/reconstructed_evidence';out.mkdir(parents=True,exist_ok=True);records=[];verified={}
 for p in report['papers']:
  pid=p['paper_id']
  if not a.all and pid not in a.paper:continue
  sources={s['pdf_sha256']:s for s in reg[pid]}
  for e in p.get('legacy_render_cache_absent',[]):
   h=e.get('source_pdf_sha256');s=sources.get(h);n=e.get('pdf_page_1based');dpi=e.get('render_dpi');r={'paper_id':pid,'event_id':e['event_id'],'original_render_sha256':e['render_sha256'],'new_viewing_claim':False};records.append(r)
   if not s or not n or not dpi:r['result']='INSUFFICIENT_RENDER_METADATA';continue
   scope=str(e.get('scope','')).lower()
   if 'crop' in scope or '裁' in scope:r['result']='HISTORICAL_CROP_RECT_NOT_RECORDED_SKIP';continue
   src=root/s['source_path_relative_to_project']
   if str(src) not in verified:verified[str(src)]=sha(src)
   if verified[str(src)]!=h:r['result']='SOURCE_HASH_MISMATCH';continue
   dest=out/pid/(re.sub(r'[^A-Za-z0-9_.-]','_',e['event_id'])+'.png');dest.parent.mkdir(parents=True,exist_ok=True);doc=fitz.open(src);doc[n-1].get_pixmap(dpi=dpi,alpha=False).save(dest);doc.close();got=sha(dest);r.update({'path':str(dest.relative_to(root)),'reconstructed_sha256':got,'result':'EXACT_HASH_MATCH' if got==e['render_sha256'] else 'RENDER_HASH_DIFF_REQUIRES_REVIEW'})
 target=out/'reconstruction_manifest.json';target.write_text(json.dumps({'generated_at_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'operation':'cache_reconstruction_only_no_reading_or_display_assertion','records':records},ensure_ascii=False,indent=2)+'\n');print(str(target));print('Records',len(records))
if __name__=='__main__':main()
