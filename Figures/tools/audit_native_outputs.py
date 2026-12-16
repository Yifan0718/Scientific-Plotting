#!/usr/bin/env python3
"""Open and hash every native build output; do not assign visual quality PASS."""
from __future__ import annotations
import argparse,hashlib,json,platform,sys
from datetime import datetime,timezone
from pathlib import Path,PurePosixPath,PureWindowsPath
import fitz
from PIL import Image


def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def safe(root,name):
    if not isinstance(name,str) or not name or '\\' in name:raise ValueError('Nonportable output path')
    p=PurePosixPath(name);w=PureWindowsPath(name)
    if p.is_absolute() or w.drive or '..' in p.parts or p.as_posix()!=name:raise ValueError('Unsafe output path: '+name)
    result=root/p
    if not result.resolve().is_relative_to(root) or not result.is_file():raise ValueError('Missing output: '+name)
    return result


def pdf_details(path):
    with fitz.open(path) as doc:
        if doc.is_encrypted or not doc.page_count:raise ValueError('Unreadable or empty PDF')
        pages=[]
        for page in doc:
            fonts=[]
            for f in page.get_fonts(full=True):
                _,_,_,data=doc.extract_font(f[0])
                if not data:raise ValueError('Unembedded font: '+str(f[3]))
                fonts.append({'name':f[3],'kind':f[2],'embedded_bytes':len(data)})
            # Decode the complete page, not just the PDF header/metadata.
            pix=page.get_pixmap(matrix=fitz.Matrix(1,1),alpha=False)
            if pix.width<1 or pix.height<1:raise ValueError('Empty rendered page')
            pages.append({'page_1based':page.number+1,
                          'size_mm':[page.rect.width*25.4/72,page.rect.height*25.4/72],
                          'fonts':fonts,'text_characters':len(page.get_text()),
                          'decoded_rgb_sha256_72dpi':hashlib.sha256(pix.samples).hexdigest()})
        return {'pages':pages,'page_count':len(pages)}


def audit(run_root):
    run_root=Path(run_root).resolve();path=run_root/'RUN_REPORT.json'
    report=json.loads(path.read_text(encoding='utf-8'));errors=[];out=[]
    if report.get('status')!='BUILT_NOT_QUALITY_APPROVED':errors.append('Build did not complete successfully')
    if report.get('native_platform_executed')!=sys.platform:errors.append('Audit must run on the same native operating system as the build')
    if report.get('staged_input_mutations'):errors.append('Staged source inputs changed')
    selected=report.get('selected_case_ids',[]);seen=[]
    for record in report.get('records',[]):
        cid=record.get('case_id');seen.append(cid);item={'case_id':cid,'files':{}}
        if record.get('returncode')!=0:errors.append(str(cid)+': build failed')
        for name in ('figure.pdf','figure.png','paper.pdf','build_report.json'):
            try:
                reference=record.get('artifacts',{}).get(name,{})
                p=safe(run_root,reference.get('path'));digest=sha(p)
                if digest!=reference.get('sha256'):raise ValueError('Actual bytes differ from build record')
                detail={'path':reference['path'],'sha256':digest,'bytes':p.stat().st_size}
                if name.endswith('.pdf'):detail.update(pdf_details(p))
                elif name.endswith('.png'):
                    with Image.open(p) as im:
                        im.load();detail.update(size_pixels=list(im.size),mode=im.mode)
                        if min(im.size)<1:raise ValueError('Empty raster preview')
                else:
                    build=json.loads(p.read_text(encoding='utf-8'))
                    if not isinstance(build,dict):raise ValueError('Build record is not an object')
                    detail['record_status']=build.get('status')
                    if build.get('missing_glyphs') or build.get('overfull_boxes') or build.get('log_defects'):
                        raise ValueError('Unresolved typesetting defect in case build report')
                    if build.get('native_size_matches') is False or build.get('font_embedding_pass') is False:
                        raise ValueError('Native geometry or embedded-font check failed')
                    integrity=build.get('integrity',{})
                    if integrity and integrity.get('integrity_status')!='VERIFIED':raise ValueError('Scientific image integrity failed')
                    manuscript=build.get('paper_compile',{})
                    if manuscript and (manuscript.get('success') is not True or manuscript.get('overfull_boxes') or manuscript.get('missing_glyphs')):
                        raise ValueError('Manuscript compilation has an unresolved defect')
                item['files'][name]=detail
            except (OSError,ValueError,RuntimeError,KeyError,TypeError) as exc:
                errors.append(str(cid)+'/'+name+': '+str(exc))
        out.append(item)
    if len(seen)!=len(set(seen)) or set(seen)!=set(selected):errors.append('Case coverage differs from actual build selection')
    chain=report.get('workflow_freeze') or {}
    if chain and (chain.get('verified_before_build')!='INPUT_LOCK_PASS' or chain.get('verified_after_build')!='INPUT_LOCK_PASS' or chain.get('input_mutations')):
        errors.append('The frozen input verification did not pass')
    return {'schema_version':'1.5-native-output-audit-1','status':'BLOCKED' if errors else 'NATIVE_OUTPUTS_VERIFIED',
            'completed_at_utc':datetime.now(timezone.utc).isoformat(),
            'workflow_epoch':chain.get('epoch_id'),'freeze_record_sha256':chain.get('record_sha256'),
            'native_platform_executed':sys.platform,'platform':platform.platform(),'python':sys.version,
            'run_report_sha256':sha(path),'actual_files_opened_and_hashed':not errors,
            'case_ids':sorted(seen),'cases':out,'errors':errors,
            'scope':'Technical file identity, complete PDF/PNG decode, embedded fonts, input stability and case-build records. Scientific, visual and original-quality judgments remain independent review tasks.',
            'quality_approval':False,'final_benchmark_credit':0}


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--run',type=Path,required=True);p.add_argument('--output',type=Path,required=True)
    a=p.parse_args()
    if a.output.exists():p.error('Output evidence is immutable; use a new audit path')
    result=audit(a.run);a.output.parent.mkdir(parents=True,exist_ok=True)
    a.output.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:result[k] for k in ('status','native_platform_executed','case_ids','errors','quality_approval')},ensure_ascii=False,indent=2))
    return 0 if not result['errors'] else 2


if __name__=='__main__':raise SystemExit(main())
