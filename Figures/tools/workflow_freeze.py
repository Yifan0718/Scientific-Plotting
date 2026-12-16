#!/usr/bin/env python3
"""Freeze the workflow inputs before a clean benchmark build.

This is an input/version lock, not a quality judgment. Re-freezing creates a new
epoch; final benchmark reviews from an earlier epoch cannot be carried forward.
"""
from __future__ import annotations
import argparse,ast,hashlib,json,re
from datetime import datetime,timezone
from pathlib import Path
from case_selection import load as load_final_selection,RELATIVE_PATH as SELECTION_PATH

SCHEMA='1.5-workflow-freeze-1'

SOURCE_SUFFIXES={'.py','.mjs','.js','.md','.json','.tex','.bib','.csv','.toml','.yml','.yaml','.txt','.lock','.sty','.cls','.cfg','.def'}


def sha(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as f:
        for chunk in iter(lambda:f.read(1024*1024),b''):h.update(chunk)
    return h.hexdigest()


def literal(path,name):
    for node in ast.parse(Path(path).read_text(encoding='utf-8')).body:
        if isinstance(node,ast.Assign) and any(isinstance(t,ast.Name) and t.id==name for t in node.targets):
            value=ast.literal_eval(node.value)
            if not isinstance(value,(list,tuple)) or not all(isinstance(x,str) for x in value):
                raise ValueError(f'{path}: {name} must be a literal string sequence')
            return value
    raise ValueError(f'{path}: source input contract {name} not found')


def collect_inputs(root):
    root=Path(root).resolve();files=set()
    def add(path,required=False):
        path=Path(path)
        if path.is_symlink():raise ValueError('Symbolic-link input is not permitted: '+str(path))
        if path.is_file():
            if not path.resolve().is_relative_to(root):raise ValueError('Input outside package')
            if '__pycache__' not in path.parts and path.suffix!='.pyc':files.add(path)
        elif required:raise FileNotFoundError(path)
    def tree(path,source_only=False):
        path=Path(path)
        if path.is_symlink():raise ValueError('Symbolic-link input directory: '+str(path))
        for p in path.rglob('*'):
            if p.is_symlink():raise ValueError('Symbolic-link input: '+str(p))
            if not source_only or p.suffix in SOURCE_SUFFIXES:add(p)
    # Normative instructions and their data, sources, templates and validators.
    for folder in ('handbook','templates','prompts','tools','ci','references','research'):
        tree(root/folder,folder in ('tools','ci'))
    for p in root.iterdir():
        if p.suffix in SOURCE_SUFFIXES and p.name not in {'sha256_manifest.json','release_manifest.json'}:add(p)
    add(root/'language_guidance/README.md',True)
    for name in ('paper_fonts.tex','figure_typography.tex','pdf_text_placement.py','paper_plot_support.py'):
        add(root/'examples'/name,True)
    for folder in ('tools','tex','vendor'):
        tree(root/'examples/fig1_paper_suite'/folder)
    suite=root/'examples/real_paper_reproductions'
    tree(suite/'tools')
    add(suite/'STYLE_CLASSIFICATION.json',True)
    add(suite/'CASE_REGISTRY.json',True)
    add(suite/'CASE_INDEX.md',True)
    add(root/SELECTION_PATH,True)
    add(suite/'README.md',True)
    runner=root/'tools/run_real_reproductions.py'
    method_names=literal(runner,'METHOD_INPUTS')
    case_ids=[]
    for case in sorted((suite/'methods').glob('M[0-9][0-9]_*')):
        case_ids.append(case.name.split('_')[0])
        for name in method_names:add(case/name)
        tree(case/'assets')
    quant=suite/'quantitative'
    for p in quant.iterdir():
        if p.suffix=='.py' or p.name in ('requirements.txt','case_index.json'):add(p)
    tree(quant/'_shared')
    quant_names=literal(quant/'rebuild.py','INPUTS')
    for directory in (quant,quant/'cases'):
        for case in sorted(directory.glob('Q[0-9][0-9]')):
            if not case.is_dir():continue
            case_ids.append(case.name)
            for name in quant_names:add(case/name)
            # Whole-original visual references are review inputs as well as
            # provenance. Lock them consistently with method/qualitative cases
            # when the source package supplies them, even though plotting uses
            # the numeric extraction rather than these reference pixels.
            for name in ('original_reference.png','original_reference.pdf'):
                add(case/name)
            tree(case/'assets')
    qual=suite/'qualitative'
    for name in (*literal(qual/'rebuild.py','CODE'),'case_definitions.json','case_text.json','ASSET_RIGHTS_LEDGER.json'):
        add(qual/name,True)
    for case in sorted((qual/'cases').glob('V[0-9][0-9]')):
        if not case.is_dir():continue
        case_ids.append(case.name)
        for name in ('asset_trace.json','extraction_recipe.json','original_reference.png','sources.json'):add(case/name,True)
        tree(case/'assets')
    if len(case_ids)!=len(set(case_ids)):raise ValueError('Duplicate whole-figure case ID')
    selection=load_final_selection(root,case_ids)
    return {p.relative_to(root).as_posix():{'sha256':sha(p),'bytes':p.stat().st_size}
            for p in sorted(files)},selection['selected_case_ids']


def verify(root,record):
    errors=[]
    if record.get('schema_version')!=SCHEMA:errors.append('Unknown workflow-freeze schema')
    if record.get('status')!='FROZEN_FOR_VALIDATION':errors.append('Workflow is not frozen for validation')
    if not isinstance(record.get('epoch_id'),str) or not record['epoch_id'].strip():errors.append('Missing epoch ID')
    try:
        when=datetime.fromisoformat(record['frozen_at_utc'].replace('Z','+00:00'))
        if when.tzinfo is None or when.utcoffset() is None:raise ValueError()
    except (KeyError,TypeError,ValueError):errors.append('Invalid timezone-aware freeze time')
    try:current,cases=collect_inputs(root)
    except (ValueError,OSError,SyntaxError) as exc:return {'status':'BLOCKED','errors':errors+[str(exc)]}
    locked=record.get('inputs',{})
    if not isinstance(locked,dict):return {'status':'BLOCKED','errors':errors+['inputs must be a mapping']}
    for name in sorted(set(current)|set(locked)):
        if name not in current:errors.append('Frozen input missing: '+name)
        elif name not in locked:errors.append('Unfrozen input added: '+name)
        elif current[name]!=locked[name]:errors.append('Frozen input changed: '+name)
    if cases!=record.get('case_ids'):errors.append('Whole-figure case inventory changed')
    return {'status':'INPUT_LOCK_PASS' if not errors else 'BLOCKED','epoch_id':record.get('epoch_id'),
            'checked_input_count':len(current),'case_count':len(cases),'errors':errors}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('action',choices=('freeze','verify'));p.add_argument('--root',type=Path,default=Path(__file__).resolve().parents[1])
    p.add_argument('--record',type=Path,required=True);p.add_argument('--epoch')
    a=p.parse_args()
    if a.action=='verify':
        result=verify(a.root,json.loads(a.record.read_text(encoding='utf-8')))
        print(json.dumps(result,ensure_ascii=False,indent=2));return 0 if result['status']=='INPUT_LOCK_PASS' else 2
    if a.record.exists():p.error('A freeze record is immutable; use a new record path and epoch')
    resolved_root=a.root.resolve();resolved_record=a.record.resolve()
    if resolved_record.is_relative_to(resolved_root):
        relative=resolved_record.relative_to(resolved_root)
        if len(relative.parts)<2 or relative.parts[0]!='qa':
            p.error('Store an in-package freeze record under qa/, outside the frozen source inputs')
    if not a.epoch or not re.fullmatch(r'[A-Za-z0-9_.-]+',a.epoch):p.error('Use a unique --epoch with letters, digits, dots, underscores or hyphens')
    inputs,cases=collect_inputs(a.root)
    now=datetime.now(timezone.utc)
    record={'schema_version':SCHEMA,'status':'FROZEN_FOR_VALIDATION','epoch_id':a.epoch,
            'frozen_at_utc':now.isoformat(),'source_date_epoch':int(now.timestamp()),
            'case_ids':cases,'inputs':inputs,'quality_approval':False,'final_reproduction_count':0,
            'counting_rule':'Only clean builds and all independent final reviews after this exact freeze can count. A new workflow epoch invalidates prior final-benchmark credit.'}
    a.record.parent.mkdir(parents=True,exist_ok=True)
    a.record.write_text(json.dumps(record,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'status':record['status'],'epoch_id':a.epoch,'inputs':len(inputs),'cases':len(cases),'sha256':sha(a.record)},indent=2))
    return 0

if __name__=='__main__':raise SystemExit(main())
