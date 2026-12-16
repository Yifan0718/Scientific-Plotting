#!/usr/bin/env python3
"""Render review materials and EMPTY review forms for exact built artifacts.

This command never records that an image was seen or grants any quality result.
The final run must first be copied, unchanged, into the package's qa directory.
"""
from __future__ import annotations
import argparse,copy,hashlib,html,json,os
from datetime import datetime,timezone
from pathlib import Path
import fitz
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from colorspacious import cspace_convert
from workflow_freeze import verify as verify_freeze
from source_figure_identity import resolve as resolve_source_figure,safe_file
from case_selection import load as load_final_selection,RELATIVE_PATH as SELECTION_PATH
from release_gate import DIMENSIONS,ALL_SCALES
from validate_frozen_benchmark import COMPARISON_DIMENSIONS


def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def read(path):return json.loads(Path(path).read_text(encoding='utf-8'))
def write(path,value):
    Path(path).parent.mkdir(parents=True,exist_ok=True)
    Path(path).write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def now():return datetime.now(timezone.utc).isoformat()
def reference(root,path):return {'path':Path(path).relative_to(root).as_posix(),'sha256':sha(path)}
def render(page,path,dpi,clip=None):
    page.get_pixmap(dpi=dpi,clip=clip,alpha=False,colorspace=fitz.csRGB).save(path)


def original_comparison(root,original,candidate,dest,width_mm):
    with Image.open(original) as source,Image.open(candidate) as final:
        old=source.convert('RGB');new=final.convert('RGB')
        old=old.resize((new.width,round(old.height*new.width/old.width)),Image.Resampling.LANCZOS)
        header=42;gap=24
        sheet=Image.new('RGB',(new.width*2+gap,max(old.height,new.height)+header),'white')
        painter=ImageDraw.Draw(sheet);font=ImageFont.load_default(size=23)
        painter.text((4,8),'Complete original',fill='black',font=font)
        painter.text((new.width+gap+4,8),'Candidate at the same figure width',fill='black',font=font)
        sheet.paste(old,(0,header));sheet.paste(new,(new.width+gap,header));sheet.save(dest)
    return {'original_reference':reference(root,original),'same_width_proof':reference(root,dest),
            'widths_mm':[width_mm,width_mm],
            'protocol':'Both complete figures occupy the same pixel width representing the same declared physical width. Aspect ratios are retained; individual objects are not resized to hide reflow.'}


def colour_proofs(image_path,directory):
    im=Image.open(image_path).convert('RGB');rgb=np.asarray(im,dtype=float)/255
    cells=[('Original sRGB',im)];variants=[]
    for name in ('protanomaly','deuteranomaly','tritanomaly'):
        space={'name':'sRGB1+CVD','cvd_type':name,'severity':100}
        neutrals=np.repeat(np.array([0.,.25,.5,.75,1.])[:,None],3,axis=1)
        delta=float(np.max(np.abs(cspace_convert(neutrals,space,'sRGB1')-neutrals)))
        if delta>1e-4:raise ValueError('CVD neutral control failed')
        converted=cspace_convert(rgb,space,'sRGB1')
        if not np.isfinite(converted).all():raise ValueError('Nonfinite CVD simulation')
        proof=Image.fromarray(np.round(np.clip(converted,0,1)*255).astype('uint8'))
        path=directory/(name+'.png');proof.save(path)
        cells.append((name+' 100',proof));variants.append({'kind':name,'path':path.name,'sha256':sha(path),'neutral_control_max_delta':delta})
    w,h=im.size;header=26;gap=12
    sheet=Image.new('RGB',(2*w+gap,2*(h+header)+gap),'white');draw=ImageDraw.Draw(sheet)
    for i,(label,cell) in enumerate(cells):
        x=(i%2)*(w+gap);y=(i//2)*(h+header+gap)
        draw.text((x+3,y+4),label,fill='black');sheet.paste(cell,(x,y+header))
    path=directory/'color_accessibility.png';sheet.save(path)
    return {'file':path,'method':'colorspacious sRGB1+CVD -> sRGB1, severity 100, clipped to display gamut',
            'source_srgb_confirmed':'PyMuPDF RGB rendering, composited on white','variants':variants,'quality_approval':False}


def empty_review(number,family,rows,epoch):
    rid=f'{epoch}-R{number}-{family}'
    checks=[]
    for row in rows:
        comparison={**row['comparison'],'review_id':rid,
            'dimensions':{name:{'judgment':None,'visible_basis':''} for name in COMPARISON_DIMENSIONS}}
        checks.append({'figure_id':row['case_id'],'version_id':row['version_id'],
            'started_at':None,'completed_at':None,
            'checks':{name:{'status':'PENDING','evidence_paths':[],'visible_basis':''} for name in DIMENSIONS},
            'scales_checked':[],
            'scale_assessment':{name:{'checked':None,'visible_basis':''} for name in sorted(ALL_SCALES)},
            'actual_size_method':'','reader_restatement_without_caption':'','reader_restatement_with_caption':'',
            'evidence_note':'','original_comparison':comparison,
            'style_assessment':{'classification':'','coverage_tags':[],'target_met':None,'visible_basis':''}})
    return {'schema_version':2,'review_id':rid,'round':number,'workflow_epoch':epoch,
        'reviewer_id':'','context_id':'','role':'independent whole-figure reviewer',
        'fresh_context':None,'uninvolved_in_creation':None,'started_at':None,'completed_at':None,
        'result':'PENDING','evidence_note':'','actual_viewing':{'images_seen':None},
        'figure_ids':[r['case_id'] for r in rows],'viewed_artifacts':[],
        'actual_view_events':[],'figure_checks':checks,'findings':[],
        'template_notice':'EMPTY FORM. Prepopulated paths/hashes identify available files, not files actually seen. Fill only after actual reading/display. No judgment, independence attestation or timestamp is supplied by this generator.'}


INSTRUCTIONS='''# Independent review sequence

This packet provides exact source and output identities. It does not certify quality, record a display event, or populate any PASS/MEETS judgment.

Read `AUTHOR_CLAIM_FIDELITY.md` from the source package. Scientific fidelity means correspondence with the author's chosen claims, methods, data and stated strength. Do not introduce peer-review objections, weaken a claim, or add limitations to the scientific caption/body. Correct clear numerical transcription and visual mapping errors; keep research-only source notes in QA.

Start with a blind-reading pass over every case assigned to this reviewer. Open only each `blind/figure.png` and save its actual `reader_restatement_without_caption` before reading any source page, shared renderer, caption, manuscript or case-specific source metadata. Shared source pages and renderer files can expose later cases, so finish and save the entire assigned blind pass first. Then, case by case, read the editable TeX source, caption, body and manuscript PDF/page image. Record `reader_restatement_with_caption` and inspect the complete original at the same overall figure width. Review full resolution, detail tiles, the explicit actual-size PDF/96-dpi proof, manuscript page, grayscale and colour-vision proofs. Preserve any accidental prior exposure as a protocol deviation; never relabel an informed view as a blind view. A screenshot displayed at a fit-to-window zoom is not a physical-size calibration; state the actual-size method used.

Every review round covers all six gate dimensions and all nine original-comparison dimensions for every assigned case. The style classification, all six scale assessments, visible evidence, per-case start/end times, and exact artifacts actually read/displayed must be recorded explicitly. Copy the six available `final_artifacts` into `viewed_artifacts` only after those specific files have actually been inspected. Keep any additional actual views in `actual_view_events` with their precise paths and hashes.

Each round uses a new clean reviewer context uninvolved in creating or editing those figures. R2 starts after R1 has completed for the same case, and R3 starts after R2. All rounds must inspect the same exact workflow epoch and final output hashes after the frozen clean build. Development inspections are not reused. Any confirmed content or workflow change requires a new freeze, clean build and fresh three-round final review chain.

An observed defect creates a concrete finding with figure/version identity, severity, evidence and defect ID. Do not fill an unconditional PASS from successful compilation or from a previous review. The benchmark assembler transports actual review records; it does not generate judgments.
'''


def build(root,run,output,development=False):
    root=Path(root).resolve();run=Path(run).resolve();output=Path(output).resolve()
    for path in (run,output):
        if not path.is_relative_to(root/'qa'):raise ValueError('Run and review packet must be under the package qa directory')
        if path.is_symlink():raise ValueError('Symlink evidence directories are not supported')
    if output.exists():raise ValueError('Review packet already exists; choose a new directory')
    report=read(run/'RUN_REPORT.json');audit=read(run/'NATIVE_OUTPUT_AUDIT.json')
    if report.get('status')!='BUILT_NOT_QUALITY_APPROVED' or audit.get('status')!='NATIVE_OUTPUTS_VERIFIED':
        raise ValueError('Actual clean build and native output audit must complete before packet generation')
    if audit.get('run_report_sha256')!=sha(run/'RUN_REPORT.json'):raise ValueError('Native output audit is for another run')
    ids=report.get('selected_case_ids',[])
    selection=load_final_selection(root)
    registry=read(root/'examples/real_paper_reproductions/CASE_REGISTRY.json')
    rows_by_id={r['case_id']:r for r in registry['cases']}
    if set(ids)!={r.get('case_id') for r in report['records']}:raise ValueError('Actual run records do not cover the selected IDs')
    epoch='DEVELOPMENT_ONLY';frozen=None
    if not development:
        frozen=read(run/'WORKFLOW_FREEZE.json');checked=verify_freeze(root,frozen)
        if checked['status']!='INPUT_LOCK_PASS':raise ValueError('Workflow changed: '+'; '.join(checked['errors'][:10]))
        if (set(ids)!=set(selection['selected_case_ids']) or set(ids)!=set(frozen['case_ids'])
            or report.get('workflow_freeze',{}).get('record_sha256')!=sha(run/'WORKFLOW_FREEZE.json')
            or report['workflow_freeze'].get('verified_after_build')!='INPUT_LOCK_PASS'):
            raise ValueError('Run is not the complete unchanged frozen final selection')
        epoch=frozen['epoch_id']
    output.mkdir(parents=True);started=now();records=[]
    for executed in sorted(report['records'],key=lambda r:r['case_id']):
        cid=executed['case_id'];row=rows_by_id[cid]
        if row.get('final_selection') is not True:raise ValueError('Excluded candidate cannot enter a final review packet: '+cid)
        identity=resolve_source_figure(root,row['canonical_paper_reading_record_path'],row['paper_source_pdf_sha256'],row['source_figure_label'])
        if identity!=row.get('source_identity_resolution'):raise ValueError('Stale case registry source identity: '+cid)
        directory=run/executed['directory'];dest=output/cid;dest.mkdir()
        native={name:safe_file(root,(directory/name).relative_to(root).as_posix()) for name in ['figure.pdf','figure.png','figure.tex','paper.pdf','caption.tex','body.tex']}
        for name in ['figure.pdf','figure.png','paper.pdf']:
            if sha(native[name])!=executed['artifacts'][name]['sha256']:raise ValueError('Executed output changed: '+cid+'/'+name)
        native_before={name:sha(path) for name,path in native.items()}
        figure=fitz.open(native['figure.pdf']);paper=fitz.open(native['paper.pdf'])
        if len(figure)!=1:raise ValueError('Figure PDF must have one complete canvas')
        version=f'{epoch}-{sha(native["figure.pdf"])[:16]}'
        page=figure[0];width_mm=page.rect.width*25.4/72
        blind=dest/'blind';blind.mkdir();(blind/'figure.png').write_bytes(native['figure.png'].read_bytes())
        render(page,dest/'full_resolution.png',300);render(page,dest/'actual_size_96dpi.png',96)
        full=Image.open(dest/'full_resolution.png').convert('RGB');full.convert('L').convert('RGB').save(dest/'grayscale.png')
        details=[]
        for name,rect in [('top_left',(0,0,.55,.55)),('top_right',(.45,0,1,.55)),
                          ('bottom_left',(0,.45,.55,1)),('bottom_right',(.45,.45,1,1))]:
            clip=fitz.Rect(rect[0]*page.rect.width,rect[1]*page.rect.height,rect[2]*page.rect.width,rect[3]*page.rect.height)
            path=dest/('detail_'+name+'.png');render(page,path,450,clip)
            details.append({**reference(root,path),'clip_pdf_pt':list(clip),'dpi':450})
        page_images=[]
        for number,manuscript_page in enumerate(paper,1):
            path=dest/f'paper_page_{number:02}.png';render(manuscript_page,path,160)
            page_images.append(reference(root,path))
        if len(page_images)!=1:raise ValueError('Expected the complete manuscript example to fit one page: '+cid)
        source_dir=root/'examples/real_paper_reproductions'/row['directory']
        original=safe_file(root,(source_dir/'original_reference.png').relative_to(root).as_posix())
        comparison=original_comparison(root,original,dest/'full_resolution.png',dest/'same_width_comparison.png',width_mm)
        colours=colour_proofs(dest/'actual_size_96dpi.png',dest)
        for variant in colours['variants']:
            variant['path']=(dest/variant['path']).relative_to(root).as_posix()
        final=[]
        for kind,path in [('editable_source',native['figure.tex']),('publication_export',native['figure.pdf']),
                          ('raster_preview',native['figure.png']),('manuscript_page_preview',root/page_images[0]['path']),
                          ('caption',native['caption.tex']),('manuscript_context',native['body.tex'])]:
            final.append({**reference(root,path),'figure_id':cid,'version_id':version,'kind':kind})
        result={'case_id':cid,'family':row['family'],'paper_id':row['paper_id'],'version_id':version,
            'native_directory':directory.relative_to(root).as_posix(),'source_identity_resolution':identity,
            'author_style_target':row['author_style_classification'],'final_artifacts':final,
            'blind_figure':reference(root,blind/'figure.png'),'native_manuscript_pdf':reference(root,native['paper.pdf']),
            'full_resolution':reference(root,dest/'full_resolution.png'),
            'actual_size':{**reference(root,dest/'actual_size_96dpi.png'),'dpi':96,'native_width_mm':width_mm,
                'native_height_mm':page.rect.height*25.4/72,'note':'Review with the PDF physical dimensions; record the actual viewing/calibration method.'},
            'detail_tiles':details,'manuscript_page_images':page_images,'grayscale':reference(root,dest/'grayscale.png'),
            'color_accessibility':{**reference(root,colours.pop('file')),**colours},
            'comparison':comparison,'actual_review':False,'quality_approval':False}
        result['artifacts_frozen_at_utc']=now()
        if any(sha(native[name])!=before for name,before in native_before.items()):raise ValueError('Packet generation modified an input')
        write(dest/'AVAILABLE_ARTIFACTS.json',result);records.append(result);figure.close();paper.close()
        print(cid,'REVIEW_MATERIALS_ONLY',flush=True)
    manifest={'schema_version':'1.5-frozen-review-packet-1','status':'REVIEW_MATERIALS_READY_NO_JUDGMENT',
        'development_only':development,'workflow_epoch':epoch,'created_started_at_utc':started,'completed_at_utc':now(),
        'run_report':reference(root,run/'RUN_REPORT.json'),'native_output_audit':reference(root,run/'NATIVE_OUTPUT_AUDIT.json'),
        'workflow_freeze':reference(root,run/'WORKFLOW_FREEZE.json') if frozen else None,
        'case_registry':reference(root,root/'examples/real_paper_reproductions/CASE_REGISTRY.json'),
        'case_selection':reference(root,root/SELECTION_PATH),'generator_sha256':sha(__file__),
        'selected_case_ids':ids,'cases':records,'independent_reviews_completed':0,'quality_approval':False}
    write(output/'PACKET_MANIFEST.json',manifest)
    for number in (1,2,3):
        for family in ('methods','quantitative','qualitative'):
            group=[row for row in records if row['family']==family]
            if group:write(output/'empty_review_forms'/f'R{number}_{family}.json',empty_review(number,family,group,epoch))
    (output/'REVIEW_INSTRUCTIONS.md').write_text(INSTRUCTIONS,encoding='utf-8')
    links=[]
    for row in records:
        cid=row['case_id'];links.append(f'<tr><td>{cid}</td><td>{html.escape(row["family"])}</td><td><a href="{cid}/blind/figure.png">Blind figure first</a></td><td><a href="{cid}/AVAILABLE_ARTIFACTS.json">Paths and SHA identities</a></td><td><a href="{cid}/same_width_comparison.png">Original comparison after blind reading</a></td><td><a href="{cid}/paper_page_01.png">Manuscript page</a></td></tr>')
    (output/'INDEX.html').write_text('<!doctype html><meta charset="utf-8"><title>Frozen figure review packet</title><style>body{font:17px system-ui;margin:2rem;line-height:1.5}td,th{padding:.6rem;text-align:left;border-bottom:1px solid #ccc}a{color:#07569b}</style><h1>Exact-output review materials</h1><p>No image-view event or quality judgment is generated here. Open each blind figure before its caption and original comparison. Review forms are deliberately empty.</p><p><a href="REVIEW_INSTRUCTIONS.md">Review sequence</a> · <a href="PACKET_MANIFEST.json">Artifact manifest</a></p><table><tr><th>ID</th><th>Family</th><th>First view</th><th>Evidence</th><th>Comparison</th><th>Integration</th></tr>'+''.join(links)+'</table>',encoding='utf-8')
    return manifest


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root',type=Path,default=Path(__file__).resolve().parents[1])
    p.add_argument('--run',type=Path,required=True);p.add_argument('--output',type=Path,required=True)
    p.add_argument('--development',action='store_true',help='Materials-only smoke test from a development run; never eligible for final review credit.')
    a=p.parse_args();result=build(a.root,a.run,a.output,a.development)
    print(json.dumps({'status':result['status'],'cases':len(result['cases']),'development_only':result['development_only'],'quality_approval':False},indent=2))
    return 0


if __name__=='__main__':raise SystemExit(main())
