"""Rebuild editable figures in a new directory with the supplied case runner."""
from pathlib import Path
import argparse,sys,subprocess,os,shutil,tempfile
root=Path(__file__).resolve().parents[1]
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('output',type=Path,help='A path outside this package which does not exist yet.')
parser.add_argument('ids',nargs='*',help='Examples: M06 Q21 V24. Omit for all 101 cases.')
parser.add_argument('--jobs',type=int,default=4)
parser.add_argument('--font',choices=['paper-serif','coordinated-sans','computer-modern','latin-modern','manuscript'],default='paper-serif')
parser.add_argument('--paper-fonts',type=Path,help='Custom TeX font profile when using manuscript mode.')
parser.add_argument('--tex-env',type=Path,help='Optional TeX environment JSON.')
parser.add_argument('--local-tex',action='store_true',help='Use private format and font maps on Linux with Debian TeX Live and missing defaults.')
a=parser.parse_args()
out=a.output.resolve()
if out.exists() or out.is_relative_to(root):parser.error('Choose a new directory outside the workbench.')
if a.tex_env and a.local_tex:parser.error('Choose one environment option.')
if a.font=='manuscript' and not a.paper_fonts:parser.error('Supply --paper-fonts for manuscript mode.')
if a.jobs<1:parser.error('Supply --jobs 1 or more.')
run=[sys.executable,'-B',str(root/'tools/run_real_reproductions.py'),'--output',str(out),'--engine','pdflatex','--jobs',str(a.jobs),'--font-profile',a.font]
if a.ids:run+=['--cases']+[s.upper() for s in a.ids]
else:run+=['--final-selection']
if a.paper_fonts:run+=['--paper-fonts',str(a.paper_fonts.resolve())]
if a.tex_env:run+=['--tex-env',str(a.tex_env.resolve())]
env=os.environ.copy();env.update(OPENBLAS_NUM_THREADS='1',SOURCE_DATE_EPOCH='1796904655',PYTHONDONTWRITEBYTECODE='1')
if not shutil.which('pdflatex'):parser.error('Install TeX Live with pdfLaTeX before rebuilding.')
if a.local_tex:
 if not sys.platform.startswith('linux') or not shutil.which('kpsewhich'):parser.error('The local initialization option needs Debian-style TeX Live on Linux.')
 home=out.parent/(out.name+'_tex')
 home.mkdir(parents=True,exist_ok=False)
 entry=home/'bootstrap_native_tex_v2.py'
 shutil.copyfile(root/'workbench'/entry.name,entry)
 subprocess.run([sys.executable,'-B',str(entry)],check=True,env=env)
 run+=['--tex-env',str(home/'tex_runtime_v2/tex_env.json')]
subprocess.run(run,env=env,check=True)
subprocess.run([sys.executable,'-B',str(root/'tools/audit_native_outputs.py'),'--run',str(out),'--output',str(out/'NATIVE_OUTPUT_AUDIT.json')],check=True,env=env)
print('Outputs:',out/'workspace/examples/real_paper_reproductions')
