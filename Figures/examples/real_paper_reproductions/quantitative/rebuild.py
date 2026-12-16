"""Copy only packaged inputs to a new directory, then rebuild offline."""
from pathlib import Path
import argparse, datetime, hashlib, json, shutil, subprocess, sys
HERE=Path(__file__).resolve().parent
INPUTS=['data.json','data.csv','extraction.json','sources.json','scientific_brief.md','body.tex','caption.tex','build.py','verify_source.py','original_reference_recipe.md','README.md']
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 a=argparse.ArgumentParser(description=__doc__);a.add_argument('--output',required=True);a.add_argument('--tex-env');a.add_argument('--engine');a.add_argument('--font-profile',choices=['paper-serif','coordinated-sans','computer-modern','latin-modern','manuscript'],default='paper-serif');a.add_argument('--paper-fonts');a.add_argument('--cases',nargs='*');args=a.parse_args()
 out=Path(args.output).expanduser().resolve()
 if out.exists():raise SystemExit('Output must be a new directory.')
 if out==HERE or HERE.is_relative_to(out):raise SystemExit('Output must not contain the input package.')
 cases=args.cases or sorted({p.name for root in [HERE,HERE/'cases'] if root.exists() for p in root.glob('Q[0-9][0-9]') if p.is_dir()})
 out.mkdir(parents=True)
 for n in ['render.py','render_extra.py','extract_from_pdf.py','extract_extra.py','review.py','rebuild.py']:
  if (HERE/n).exists():shutil.copy2(HERE/n,out/n)
 shutil.copytree(HERE/'_shared',out/'_shared',ignore=shutil.ignore_patterns('__pycache__','*.pyc'))
 for q in cases:
  src=HERE/q if (HERE/q).is_dir() else HERE/'cases'/q;dst=out/q;dst.mkdir()
  for n in INPUTS:
   if (src/n).exists():shutil.copy2(src/n,dst/n)
  if (src/'assets').exists():shutil.copytree(src/'assets',dst/'assets')
 font_arg=None
 if args.paper_fonts:
  fd=out/'_font_input';fd.mkdir();shutil.copy2(Path(args.paper_fonts),fd/'paper_fonts.tex');font_arg='_font_input/paper_fonts.tex'
 inputs={p.relative_to(out).as_posix():sha(p)for p in out.rglob('*')if p.is_file()}
 commands=[];exit_code=0
 for renderer,ids in [('render.py',[q for q in cases if int(q[1:])<=28]),('render_extra.py',[q for q in cases if int(q[1:])>=29])]:
  if not ids:continue
  cmd=[sys.executable,renderer,'--font-profile',args.font_profile]
  if args.engine:cmd+=['--engine',args.engine]
  if font_arg:cmd+=['--paper-fonts',font_arg]
  if args.tex_env:cmd+=['--tex-env',str(Path(args.tex_env).resolve())]
  cmd+=ids
  with (out/(renderer+'.stdout.txt')).open('w', encoding='utf-8')as f:r=subprocess.run(cmd,cwd=out,stdout=f,stderr=subprocess.STDOUT)
  commands.append({'program':renderer,'cases':ids,'tex_env_supplied':bool(args.tex_env),'font_profile':args.font_profile,'paper_fonts_supplied':bool(font_arg),'engine_argument':args.engine,'exit_code':r.returncode})
  exit_code=exit_code or r.returncode
 report={'status':'candidate_clean_rebuild_completed'if exit_code==0 else'candidate_build_failed','independent_quality_review':False,'scientific_quality_pass':False,'created_at_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'cases':cases,'inputs_sha256':inputs,'commands':commands,'exit_code':exit_code,'network_access_required':False,'original_papers_required_for_render':False}
 (out/'rebuild_report.json').write_text(json.dumps(report,indent=2), encoding='utf-8')
 print(json.dumps({'status':report['status'],'cases':len(cases),'exit_code':exit_code}))
 return exit_code
if __name__=='__main__':raise SystemExit(main())
