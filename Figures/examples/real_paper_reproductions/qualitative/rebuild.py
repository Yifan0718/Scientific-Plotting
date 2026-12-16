#!/usr/bin/env python3
"""Rebuild bundled scientific panels offline, optionally in a new directory."""
from pathlib import Path
import argparse,datetime,hashlib,json,os,shutil,subprocess,sys
B=Path(__file__).resolve().parent
PROFILES=('paper-serif','coordinated-sans','computer-modern','latin-modern','manuscript')
CODE=('build.py','finalize.py','render_checks.py','audit.py','rebuild.py','default_paper_fonts.tex','figure_typography.tex')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def dump(p,d):Path(p).write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def main():
 ap=argparse.ArgumentParser(description=__doc__)
 ap.add_argument('ids',nargs='*');ap.add_argument('--cases',nargs='+');ap.add_argument('--output',help='Must be a new directory; copies only bundled build inputs')
 ap.add_argument('--tex-env','--tex-env-json',dest='tex_env',help='Optional TeX environment JSON')
 ap.add_argument('--engine',help='pdfLaTeX-compatible executable; defaults to PAPER_TEX_ENGINE or pdflatex')
 ap.add_argument('--font-profile',choices=PROFILES,default='paper-serif');ap.add_argument('--paper-fonts',help='Font-only manuscript preamble')
 a=ap.parse_args();defs=json.loads((B/'case_definitions.json').read_text(encoding='utf-8'));valid={c['id'] for c in defs};ids=a.cases or a.ids or [c['id'] for c in defs]
 if len(set(ids))!=len(ids) or not set(ids)<=valid:raise SystemExit('Case IDs must be unique and present in the bundled definitions')
 if a.font_profile=='manuscript' and not a.paper_fonts:raise SystemExit('manuscript requires --paper-fonts')
 out=Path(a.output).expanduser().resolve() if a.output else B
 if a.output:
  if out.exists():raise SystemExit('--output must name a new directory')
  if out==B or B.is_relative_to(out):raise SystemExit('Output cannot contain the input package')
  out.mkdir(parents=True)
  for n in CODE:shutil.copy2(B/n,out/n)
  selected=[c for c in defs if c['id'] in ids];dump(out/'case_definitions.json',selected)
  txt=json.loads((B/'case_text.json').read_text(encoding='utf-8'));dump(out/'case_text.json',{k:txt[k] for k in ids})
  for cid in ids:
   src=B/'cases'/cid;dst=out/'cases'/cid;dst.mkdir(parents=True)
   for n in ('asset_trace.json','extraction_recipe.json','original_reference.png'):shutil.copy2(src/n,dst/n)
   shutil.copytree(src/'assets',dst/'assets')
 if a.font_profile=='computer-modern':fonts='\\usepackage{fix-cm,amsmath,amssymb}\n'
 elif a.font_profile=='latin-modern':fonts='\\usepackage[T1]{fontenc}\n\\usepackage{fix-cm,lmodern,amsmath,amssymb}\n'
 else:fonts=Path(a.paper_fonts).read_text(encoding='utf-8') if a.paper_fonts else (out/'default_paper_fonts.tex').read_text(encoding='utf-8')
 if a.font_profile=='coordinated-sans':fonts+='\\providecommand{\\FigureFontFamily}{\\sffamily}\n'
 if a.font_profile=='manuscript':fonts+='\\providecommand{\\FigureFontFamily}{\\normalfont}\n'
 (out/'paper_fonts.tex').write_text(fonts,encoding='utf-8')
 options={'font_profile':a.font_profile,'paper_fonts_source_sha256':sha(Path(a.paper_fonts)) if a.paper_fonts else sha(out/'default_paper_fonts.tex'),'effective_paper_fonts_sha256':sha(out/'paper_fonts.tex'),'engine_argument':a.engine or os.environ.get('PAPER_TEX_ENGINE','pdflatex'),'tex_environment_explicitly_supplied':bool(a.tex_env)};dump(out/'BUILD_OPTIONS.json',options)
 input_files=[out/n for n in (*CODE,'case_definitions.json','case_text.json','paper_fonts.tex','BUILD_OPTIONS.json')]
 input_files += [p for cid in ids for p in (out/'cases'/cid).rglob('*') if p.is_file() and (p.parent.name=='assets' or p.name in ('asset_trace.json','extraction_recipe.json','original_reference.png'))]
 input_hashes={p.relative_to(out).as_posix():sha(p) for p in sorted(input_files)}
 opts=[]
 if a.tex_env:opts+=['--tex-env-json',str(Path(a.tex_env).expanduser().resolve())]
 if a.engine:opts+=['--engine',a.engine]
 commands=[];exit_code=0
 for script,tail in [('build.py',ids+opts),('finalize.py',[]),('render_checks.py',ids+opts),('audit.py',ids)]:
  cmd=[sys.executable,str(out/script),*tail]
  with (out/(script+'.stdout.txt')).open('w',encoding='utf-8') as log:
   r=subprocess.run(cmd,cwd=out,stdout=log,stderr=subprocess.STDOUT,env={**os.environ,'PYTHONUTF8':'1','PYTHONIOENCODING':'utf-8'})
  commands.append({'program':script,'exit_code':r.returncode,'cases':ids});print(script,'exit',r.returncode,flush=True)
  if r.returncode:exit_code=r.returncode;break
 report={'status':'candidate_clean_rebuild_completed' if a.output and exit_code==0 else 'candidate_rebuild_completed' if exit_code==0 else 'candidate_build_failed','created_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'workflow_frozen':False,'final_accepted_count':0,'scientific_quality_pass':False,'independent_quality_review':False,'cases':ids,'case_directories':{cid:'cases/'+cid for cid in ids},'inputs_sha256':input_hashes,'commands':commands,'exit_code':exit_code,'network_access_required':False,'original_papers_required_for_render':False,'build_options':options,'platform_scope':'Executed environment only; no Windows success is inferred.'};dump(out/'rebuild_report.json',report)
 print(json.dumps({'status':report['status'],'cases':len(ids),'exit_code':exit_code,'output':str(out)},ensure_ascii=False))
 return exit_code
if __name__=='__main__':raise SystemExit(main())
