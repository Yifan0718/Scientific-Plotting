from pathlib import Path
import os, json, subprocess, shutil, hashlib

ROOT = Path(__file__).resolve().parent
RUNTIME = ROOT / 'tex_runtime_v2'
LOCAL = RUNTIME / 'texmf'
VAR = RUNTIME / 'texmf-var'
CONFIG = RUNTIME / 'texmf-config'
for p in [LOCAL, VAR, CONFIG]:
    p.mkdir(parents=True, exist_ok=True)
env = os.environ.copy()
def tex_var(key):
    value = subprocess.check_output(['kpsewhich', '-var-value='+key], text=True).strip()
    if not value:
        raise RuntimeError('TeX Live variable missing: '+key)
    return value
distribution=Path(tex_var('TEXMFDIST'))
texmf_search=tex_var('TEXMF').removeprefix('{').removesuffix('}')
local_env = {
    'TEXMF': '{' + ','.join(map(str,[LOCAL,VAR,CONFIG])) + ','+texmf_search+'}',
    'TEXMFVAR': str(VAR),
    'TEXMFCONFIG': str(CONFIG),
    'TEXMFHOME': str(LOCAL),
    'TEXFORMATS': str(VAR / 'web2c') + '//:',
    'PYTHONPATH': str(ROOT / 'python_deps') + (':' + env['PYTHONPATH'] if env.get('PYTHONPATH') else ''),
}
env.update(local_env)
actions = []

def run(args, cwd):
    p = subprocess.run(args, cwd=cwd, env=env, text=True, capture_output=True)
    stem = f'command_{len(actions):02d}'
    (RUNTIME / f'{stem}.stdout.txt').write_text(p.stdout)
    (RUNTIME / f'{stem}.stderr.txt').write_text(p.stderr)
    actions.append({'args': args, 'cwd': str(cwd), 'returncode': p.returncode,
                    'stdout': str(RUNTIME / f'{stem}.stdout.txt'),
                    'stderr': str(RUNTIME / f'{stem}.stderr.txt')})
    print(json.dumps(actions[-1]), flush=True)
    if p.returncode:
        print(p.stdout[-4000:]); print(p.stderr[-2000:])
        raise RuntimeError(args)

lang = LOCAL / 'tex/generic/config'
lang.mkdir(parents=True, exist_ok=True)
copied = []
for src_name, dst_name in [('language.us','language.dat'),('language.us.def','language.def'),('language.us.lua','language.dat.lua')]:
    src=distribution / 'tex/generic/config' / src_name
    dst=lang / dst_name
    shutil.copyfile(src,dst)
    copied.append({'source':str(src),'destination':str(dst),'sha256':hashlib.sha256(dst.read_bytes()).hexdigest()})

cfg = CONFIG / 'web2c/updmap.cfg'
cfg.parent.mkdir(parents=True, exist_ok=True)
cfg.write_text('dvipsPreferOutline true\ndvipsDownloadBase35 true\npdftexDownloadBase14 true\nLW35 URWkb\nMixedMap cm.map\nMixedMap cmextra.map\nMixedMap cyrillic.map\nMixedMap latxfont.map\nMixedMap symbols.map\nMixedMap euler.map\nMap lm.map\nMap rsfs.map\n')
run(['updmap-user','--cnffile',str(cfg),'--nohash','--force'], RUNTIME)

fmt = VAR / 'web2c/pdftex'
fmt.mkdir(parents=True, exist_ok=True)
run(['pdftex','-ini','-interaction=nonstopmode','-halt-on-error','-jobname=pdflatex','-progname=pdflatex','-etex','pdflatex.ini'],fmt)

(RUNTIME / 'tex_env.json').write_text(json.dumps(local_env,indent=2))
(RUNTIME / 'bootstrap_manifest.json').write_text(json.dumps({'kind':'NEW_NATIVE_RUNTIME_INITIALIZATION','not_previous_runtime_identity':True,'system_packages_read_only':True,'env':local_env,'copied_language_configuration':copied,'actions':actions},indent=2))
print('READY',RUNTIME / 'tex_env.json')
