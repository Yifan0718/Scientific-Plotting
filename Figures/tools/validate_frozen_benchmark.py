#!/usr/bin/env python3
"""Check final v1.5 benchmark credit against frozen inputs and actual reviews.

This validator checks the evidence chain. Scientific fidelity means correspondence
with the author's specified claims, methods and data, not a new peer review of
the claims. Actual visual judgments belong to independent figure reviewers.
"""
from __future__ import annotations
import argparse,json,re
from datetime import datetime
from pathlib import Path,PurePosixPath,PureWindowsPath
from workflow_freeze import verify as verify_freeze,sha
from release_gate import validate as validate_release
from source_figure_identity import resolve as resolve_source_figure,FIGURE_ID,SourceIdentityError
from case_selection import validate_selection,RELATIVE_PATH as SELECTION_PATH

SCHEMA='1.5-frozen-benchmark-1'
COMPARISON_DIMENSIONS=('scientific_fidelity','complete_information','contribution_focus',
                      'reading_path','style_execution','typography','spacing_density',
                      'detail_finish','manuscript_integration')
CLOSED_FORMAL_MATERIALS={'IN_MAIN_DOCUMENT','SEPARATELY_FULLY_READ','NO_SEPARATE_FORMAL_MATERIAL'}
CORE_FAMILIES={'methods','quantitative','qualitative','mixed'}


def parsed_time(value):
    if not isinstance(value,str):raise ValueError('Timestamp must be a string')
    out=datetime.fromisoformat(value.replace('Z','+00:00'))
    if out.tzinfo is None or out.utcoffset() is None:raise ValueError('Timezone missing')
    return out


def safe_path(root,value):
    if not isinstance(value,str) or not value or '\\' in value:
        raise ValueError('Evidence path must use relative POSIX spelling')
    p=PurePosixPath(value);w=PureWindowsPath(value)
    if p.is_absolute() or w.drive or '..' in p.parts or p.as_posix()!=value:
        raise ValueError('Unsafe evidence path: '+value)
    out=root/p
    q=out
    while q!=root:
        if q.is_symlink():raise ValueError('Symlink evidence path: '+value)
        q=q.parent
    if not out.resolve().is_relative_to(root) or not out.is_file():raise ValueError('Missing evidence: '+value)
    return out


def validate(record,root):
    root=Path(root).resolve();errors=[]
    def fail(label,message):errors.append(label+': '+message)
    def ref(value,label):
        if not isinstance(value,dict):fail(label,'Missing artifact reference');return None
        try:p=safe_path(root,value.get('path'))
        except (ValueError,OSError) as exc:fail(label,str(exc));return None
        digest=value.get('sha256')
        if not isinstance(digest,str) or not re.fullmatch('[0-9a-f]{64}',digest) or sha(p)!=digest:
            fail(label,'SHA-256 mismatch or missing digest');return None
        return p
    def read(value,label):
        p=ref(value,label)
        if p is None:return None
        try:return json.loads(p.read_text(encoding='utf-8'))
        except (OSError,ValueError) as exc:fail(label,'Invalid JSON: '+str(exc));return None
    def when(value,label):
        try:return parsed_time(value)
        except (TypeError,ValueError):fail(label,'Invalid timezone-aware timestamp');return None
    def later(a,b,label):
        if a is not None and b is not None and a<b:fail(label,'Precedes the required final-epoch event')
    if not isinstance(record,dict):return {'status':'BLOCKED','errors':['Benchmark record must be an object'],'eligible_count':0}
    if record.get('schema_version')!=SCHEMA:fail('benchmark','Unsupported schema')
    if record.get('status')!='READY_FOR_FINAL_GATE':fail('benchmark','Not ready for final gate')
    freeze=read(record.get('workflow_freeze'),'workflow_freeze') or {}
    locked=verify_freeze(root,freeze)
    errors.extend('workflow_freeze: '+x for x in locked['errors'])
    epoch=freeze.get('epoch_id');freeze_hash=(record.get('workflow_freeze') or {}).get('sha256')
    frozen_at=when(freeze.get('frozen_at_utc'),'workflow_freeze')
    if record.get('epoch_id')!=epoch:fail('benchmark','Wrong workflow epoch')
    def require_locked(value,label):
        if (not isinstance(value,dict)
            or freeze.get('inputs',{}).get(value.get('path'),{}).get('sha256')!=value.get('sha256')):
            fail(label,'Source evidence is not locked by this workflow freeze')

    # The original default remains two native platforms. A task-specific change
    # must be explicit, hash-bound and itself included in this workflow freeze.
    # Deferral never fabricates an execution result for the deferred platform.
    required_platforms={'linux','win32'};deferred_platforms=set()
    if 'delivery_scope' in record:
        scope_ref=record.get('delivery_scope') or {}
        scope=read(scope_ref,'delivery_scope') or {}
        if not isinstance(scope_ref,dict):scope_ref={}
        if not isinstance(scope,dict):
            fail('delivery_scope','Delivery scope must be an object');scope={}
        if scope.get('schema_version')!='1.5-delivery-scope-1':
            fail('delivery_scope','Unsupported delivery-scope schema')
        frozen_scope=freeze.get('inputs',{}).get(scope_ref.get('path'),{})
        if not frozen_scope or frozen_scope.get('sha256')!=scope_ref.get('sha256'):
            fail('delivery_scope','Delivery scope is not locked by this workflow freeze')
        if scope.get('authorization_source')!='explicit_user_instruction_in_active_conversation':
            fail('delivery_scope','Scope change requires an explicit user instruction')
        native_scope=scope.get('native_platforms',{})
        if not isinstance(native_scope,dict):
            fail('delivery_scope','Native platform scope must be an object');native_scope={}
        requested=native_scope.get('required')
        if (not isinstance(requested,list) or not requested
            or any(not isinstance(x,str) or x not in {'linux','win32'} for x in requested)
            or len(requested)!=len(set(requested)) or 'linux' not in requested):
            fail('delivery_scope','Required platforms must retain native Linux and use distinct known platform names')
        else:
            required_platforms=set(requested)
        deferred=native_scope.get('deferred',{})
        if not isinstance(deferred,dict):
            fail('delivery_scope','Deferred platform decisions must be a mapping');deferred={}
        expected_deferred={'linux','win32'}-required_platforms
        if set(deferred)!=expected_deferred:
            fail('delivery_scope','Every omitted platform needs an explicit deferral, with no extra deferrals')
        for native,decision in deferred.items():
            if (not isinstance(decision,dict) or decision.get('status')!='DEFERRED_BY_USER'
                or not isinstance(decision.get('user_instruction'),str)
                or not decision['user_instruction'].strip()
                or decision.get('execution_claimed') is not False):
                fail('delivery_scope','Deferred platforms require the user instruction and cannot claim execution')
            else:deferred_platforms.add(native)

    selection_ref=record.get('case_selection') or {}
    selection=read(selection_ref,'case_selection') or {}
    if selection_ref.get('path')!=SELECTION_PATH:
        fail('case_selection','Use the canonical final-case selection file')
    require_locked(selection_ref,'case_selection')
    try:validate_selection(selection)
    except ValueError as exc:fail('case_selection',str(exc));selection={}
    selected_ids=set(selection.get('selected_case_ids',[]))
    if selected_ids!=set(freeze.get('case_ids',[])):
        fail('case_selection','Final selection differs from the exact frozen case inventory')

    catalogue=read(record.get('paper_catalogue'),'paper_catalogue') or {}
    source_registry=read(record.get('paper_source_registry'),'paper_source_registry') or {}
    require_locked(record.get('paper_source_registry'),'paper_source_registry')
    catalogue_by_id={p['paper_id']:p for p in catalogue.get('papers',[]) if isinstance(p,dict) and 'paper_id' in p}
    papers={};paper_paths={};core_papers=[];dedup_seen={}
    for item in record.get('paper_analyses',[]):
        paper_error_start=len(errors)
        report=read(item,'paper analysis')
        if report is None:continue
        pid=report.get('paper_id');label=str(pid)
        if pid in papers:fail(label,'Duplicate paper analysis');continue
        papers[pid]=report
        paper_paths[pid]=item['path']
        if report.get('status')!='FULL_PAPER_ANALYZED':fail(label,'Full reading is incomplete');continue
        src=report.get('source',{});pages=src.get('pdf_pages')
        if not isinstance(pages,int) or pages<1 or set(report.get('text_read_pages_1based',[]))!=set(range(1,pages+1)):
            fail(label,'Full-document text-reading coverage is incomplete')
        md_path=Path(item['path']).parent/report.get('analysis_file','analysis.md')
        ref({'path':md_path.as_posix(),'sha256':report.get('analysis_sha256')},label+' analysis text')
        inventory=report.get('confirmed_inventory',{});items=report.get('items',[])
        if inventory.get('checked_against_full_text_and_pages') is not True or inventory.get('total_items')!=len(items):
            fail(label,'Whole-paper figure/table inventory is not reconciled')
        events={v.get('event_id'):v for v in report.get('visual_events',[])}
        source_hashes={src.get('pdf_sha256')};source_pages={src.get('pdf_sha256'):pages}
        # The canonical source registry reconciles historical supplementary
        # schemas (sha256/pages, source_sha256/pages and sidecar records).
        # A page-view event cannot add its own source to this trusted inventory.
        registered_hashes=set()
        for document in source_registry.get('papers',{}).get(pid,[]):
            h=document.get('pdf_sha256');n=document.get('pdf_pages')
            if isinstance(h,str) and re.fullmatch('[0-9a-f]{64}',h) and isinstance(n,int) and not isinstance(n,bool) and n>0:
                if h==src.get('pdf_sha256') and n!=pages:fail(label,'Primary PDF page count differs from the canonical source registry')
                registered_hashes.add(h);source_hashes.add(h);source_pages[h]=n
        if pid in catalogue_by_id and src.get('pdf_sha256') not in registered_hashes:
            fail(label,'Primary fixed PDF is absent from the canonical source registry')
        def find_documents(value):
            if isinstance(value,dict):
                for k,v in value.items():
                    if k=='visual_events' and isinstance(v,list):
                        events.update({e.get('event_id'):e for e in v if isinstance(e,dict)})
                    else:find_documents(v)
            elif isinstance(value,list):
                for v in value:find_documents(v)
        find_documents(report)
        if len({x.get('item_id') for x in items})!=len(items):fail(label,'Duplicate figure/table item ID')
        for x in items:
            event=events.get(x.get('actual_view_event'),{})
            if (event.get('pdf_page_1based')!=x.get('pdf_page_1based')
                or event.get('source_pdf_sha256') not in source_hashes
                or (event.get('source_pdf_sha256') in source_pages
                    and (not isinstance(event.get('pdf_page_1based'),int)
                         or not 1<=event['pdf_page_1based']<=source_pages[event['source_pdf_sha256']]))
                or not event.get('actual_display_confirmed_by')):
                fail(label+'/'+str(x.get('item_id')),'Missing matching actual image-view record')
        formal=item.get('formal_materials',{})
        if formal.get('status') not in CLOSED_FORMAL_MATERIALS or not formal.get('basis'):
            fail(label,'Formal supplementary material has no closed reading disposition')
        ref(formal.get('evidence'),label+' formal-material evidence')
        if report.get('core_150_eligible') is False:continue
        canonical=catalogue_by_id.get(pid)
        if not canonical:
            # User-supplied research may support an additional real figure; it
            # does not inflate the distinct published-paper library count.
            if item.get('user_supplied_research') is not True:fail(label,'Paper is absent from the canonical library')
            continue
        keys=canonical.get('dedup_keys',[])
        if not keys:fail(label,'Canonical deduplication identity is missing');continue
        duplicate=False
        for key in keys:
            if key in dedup_seen:fail(label,'Same paper as '+dedup_seen[key]);duplicate=True
            dedup_seen[key]=pid
        if not duplicate and len(errors)==paper_error_start:core_papers.append(pid)
    if len(core_papers)<150:fail('library',f'{len(core_papers)} fully analyzed distinct papers; at least 150 required')

    release=read(record.get('release_record'),'release_record') or {}
    legacy=validate_release(release,root)
    errors.extend('release_record: '+x for x in legacy['errors'])
    versions=release.get('figure_versions',{})
    final_by_id={}
    for art in release.get('final_artifacts',[]):
        final_by_id.setdefault(art.get('figure_id'),set()).add((art.get('kind'),art.get('path'),art.get('sha256')))
    # Final benchmark credit comes only from current frozen outputs, in every
    # qualifying review round, not merely from the last round of an old chain.
    rebuilds={x.get('figure_id'):x for x in release.get('rebuild',{}).get('figures',[])}
    reviews={}
    for rnd in release.get('review_rounds',[]):
        for path in rnd.get('records',[]):
            try:r=json.loads(safe_path(root,path).read_text(encoding='utf-8'))
            except (OSError,ValueError) as exc:fail('review',str(exc));continue
            for fc in r.get('figure_checks',[]):
                fid=fc.get('figure_id');label=f'{fid}/R{r.get("round")}'
                if r.get('workflow_epoch')!=epoch:fail(label,'Review belongs to another workflow epoch')
                if fc.get('version_id')!=versions.get(fid):fail(label,'Review inspected an earlier artifact version')
                begin=when(fc.get('started_at',r.get('started_at')),label+' start')
                complete=when(rebuilds.get(fid,{}).get('completed_at'),str(fid)+' clean rebuild end')
                later(begin,frozen_at,label);later(begin,complete,label)
                views={(v.get('kind'),v.get('path'),v.get('sha256')) for v in r.get('viewed_artifacts',[])
                       if v.get('figure_id')==fid and v.get('version_id')==versions.get(fid)}
                if not any(v in final_by_id.get(fid,set()) and v[0] in {'publication_export','raster_preview','manuscript_page_preview'} for v in views):
                    fail(label,'No image viewed at the exact final artifact identity')
                if r.get('result')!='PASS' or any(c.get('status')!='PASS' for c in fc.get('checks',{}).values()):
                    fail(label,'Final benchmark round is not fully passed')
                reviews.setdefault(fid,[]).append((r,fc))
    for defect in release.get('defects',[]):
        if defect.get('status')!='CLOSED':fail(str(defect.get('id')),'Every confirmed final-release defect must be CLOSED')

    cases={};units={};families={};styles=set();eligible=[]
    for case in record.get('cases',[]):
        before=len(errors);cid=case.get('case_id');label=str(cid)
        if cid in cases:fail(label,'Duplicate case ID');continue
        cases[cid]=case
        if cid not in versions:fail(label,'Case is absent from the reviewed release')
        if cid not in freeze.get('case_ids',[]):fail(label,'Case was not in the frozen workflow')
        if cid not in selected_ids or case.get('final_selection') is not True or case.get('maximum_benchmark_credit')!=1:
            fail(label,'Case is not selected for final validation with one maximum whole-figure credit')
        if case.get('epoch_id')!=epoch:fail(label,'Case belongs to another workflow epoch')
        if case.get('whole_original_figure') is not True:fail(label,'A panel or simplified surrogate is not a whole-figure reproduction')
        pid=case.get('paper_id');source=case.get('source_item_id')
        sources=case.get('source_item_ids',[source])
        if pid not in papers:fail(label,'The source paper has not been fully analyzed')
        if (not isinstance(sources,list) or not sources
            or any(not isinstance(x,str) or not FIGURE_ID.fullmatch(x) for x in sources)):
            fail(label,'Use the complete original figure identity, without a panel suffix')
            sources=[]
        if len(sources)!=len(set(sources)):fail(label,'Repeated source figure within one reproduction')
        if source is not None and source not in sources:fail(label,'Primary source figure differs from the complete source-figure group')
        # Resolve the native source PDF SHA and its LOCAL figure number first.
        # Numbering across versions is not a scientific-object identity. An
        # authored, actually viewed map may alias equivalent complete figures;
        # a genuinely different historical figure keeps an explicit namespace.
        source_ref=case.get('source_reference')
        source_document=read(source_ref,label+' pinned source') or {}
        require_locked(source_ref,label+' pinned source')
        source_pdf=source_document.get('pdf_sha256',source_document.get('source_pdf_sha256'))
        source_label=source_document.get('original_figure',source_document.get('figure_number'))
        resolved=None
        if pid in paper_paths:
            try:resolved=resolve_source_figure(root,paper_paths[pid],source_pdf,source_label)
            except (SourceIdentityError,OSError,ValueError) as exc:fail(label,'Source figure identity: '+str(exc))
        if resolved:
            if sources!=resolved['canonical_item_ids']:
                fail(label,'Declared source figure is not present in the fully analyzed fixed-source identity mapping')
            if case.get('paper_source_pdf_sha256')!=source_pdf:
                fail(label,'Declared PDF identity differs from the pinned source')
            if case.get('scientific_object_keys')!=resolved['scientific_object_keys']:
                fail(label,'Scientific-object identities differ from the pinned source mapping')
            if case.get('source_identity_resolution')!=resolved:
                fail(label,'Source identity resolution is absent or stale')
            for reading in resolved['source_reading_records']:require_locked(reading,label+' source-version reading record')
            if resolved.get('source_mapping'):require_locked(resolved['source_mapping'],label+' source-version mapping')
            # A group reserves every complete original but earns only one case.
            for unit in resolved['scientific_object_keys']:
                if unit in units:fail(label,'Same original figure as '+str(units[unit]))
                units[unit]=cid
        family=case.get('family')
        if family not in CORE_FAMILIES:fail(label,'Unknown scientific-figure family')
        families[cid]=family
        if not case.get('style_classification'):fail(label,'Style must be classified from the actual visible figure')
        else:styles.add(case['style_classification'])
        begin=when(case.get('clean_build_started_at'),label+' clean build start')
        later(begin,frozen_at,label+' clean build')
        build=read(case.get('clean_build_record'),label+' clean build record') or {}
        chain=build.get('workflow_freeze') or {}
        if (build.get('status')!='BUILT_NOT_QUALITY_APPROVED' or chain.get('epoch_id')!=epoch
            or chain.get('record_sha256')!=freeze_hash
            or chain.get('verified_before_build')!='INPUT_LOCK_PASS'
            or chain.get('verified_after_build')!='INPUT_LOCK_PASS'):
            fail(label,'Clean build did not execute the unchanged frozen workflow')
        if case.get('clean_build_started_at')!=build.get('started_at_utc'):
            fail(label,'Declared start differs from the executed clean build')
        built=[v for v in build.get('records',[]) if v.get('case_id')==cid]
        if len(built)!=1 or built[0].get('returncode')!=0:
            fail(label,'Case was not successfully built in the cited execution')
        else:
            digest=built[0].get('artifacts',{}).get('figure.pdf',{}).get('sha256')
            if not any(k=='publication_export' and h==digest for k,_,h in final_by_id.get(cid,set())):
                fail(label,'Publication export differs from the actual clean build')
        current=reviews.get(cid,[])
        style_checks=[fc.get('style_assessment',{}) for r,fc in current
                      if r.get('review_id')==case.get('style_review_id')]
        if (len(style_checks)!=1 or style_checks[0].get('classification')!=case.get('style_classification')
            or style_checks[0].get('target_met') is not True or not style_checks[0].get('visible_basis')):
            fail(label,'Style classification is not confirmed by the actual independent review')
        if len({r.get('round') for r,_ in current})<3:fail(label,'Fewer than three final-epoch independent review rounds')
        if len({r.get('context_id') for r,_ in current})<3:fail(label,'Fewer than three independent review contexts')
        comparison=case.get('comparison',{})
        identity=comparison.get('review_id')
        if identity not in {r.get('review_id') for r,_ in current}:fail(label,'Comparison is not bound to an independent current review')
        matches=[fc.get('original_comparison') for r,fc in current if r.get('review_id')==identity]
        if comparison not in matches:fail(label,'Comparison differs from the independent review record')
        ref(comparison.get('original_reference'),label+' original whole figure')
        ref(comparison.get('same_width_proof'),label+' same-width comparison')
        widths=comparison.get('widths_mm',[])
        if (not isinstance(widths,list) or len(widths)!=2 or any(not isinstance(v,(int,float)) or isinstance(v,bool) or v<=0 for v in widths)
            or abs(widths[0]-widths[1])>.01):fail(label,'Original and candidate are not compared at the same physical width')
        dims=comparison.get('dimensions',{})
        if set(dims)!=set(COMPARISON_DIMENSIONS):fail(label,'Incomplete per-dimension original comparison')
        for dim in COMPARISON_DIMENSIONS:
            d=dims.get(dim,{})
            if d.get('judgment') not in {'MEETS_ORIGINAL','EXCEEDS_ORIGINAL'} or not d.get('visible_basis'):
                fail(label+'/'+dim,'No evidence-based meets/exceeds-original judgment')
        if len(errors)==before:eligible.append(cid)
    if set(cases)!=set(versions):fail('cases','Benchmark and reviewed-release figure coverage differ')
    if set(cases)!=selected_ids:fail('cases','Benchmark does not exactly cover the selected final cases')
    if len(eligible)<100:fail('benchmark',f'{len(eligible)} structurally eligible whole figures; at least 100 required')
    method_count=sum(families.get(c)=='methods' for c in eligible)
    other_count=len(eligible)-method_count
    if method_count<21:fail('benchmark',f'{method_count} method figures; more than 20 required')
    if other_count<51:fail('benchmark',f'{other_count} other figures; more than 50 required')
    coverage=record.get('style_coverage',{})
    for name in ('semantic_handdrawn','lineart','standard_diagram','quantitative','qualitative'):
        ids=coverage.get(name,[])
        if not ids or not set(ids).issubset(set(eligible)):fail('style '+name,'No fully eligible real-paper cases')
        for cid in ids:
            applicable=[fc.get('style_assessment',{}).get('coverage_tags',[]) for r,fc in reviews.get(cid,[])
                        if r.get('review_id')==cases.get(cid,{}).get('style_review_id')]
            if not any(name in tags for tags in applicable):fail('style '+name,str(cid)+' has no matching independently observed style tag')

    platform_coverage={}
    for item in record.get('native_runs',[]):
        run=read(item.get('report'),'native run') or {}
        native=run.get('native_platform_executed');platform_coverage.setdefault(native,set())
        chain=run.get('workflow_freeze') or {}
        if (chain.get('epoch_id')!=epoch or chain.get('record_sha256')!=freeze_hash
            or chain.get('verified_before_build')!='INPUT_LOCK_PASS'
            or chain.get('verified_after_build')!='INPUT_LOCK_PASS' or chain.get('input_mutations')):
            fail('native '+str(native),'Run did not execute this unchanged frozen workflow')
        later(when(run.get('started_at_utc'),'native run start'),frozen_at,'native '+str(native))
        if run.get('status')!='BUILT_NOT_QUALITY_APPROVED' or run.get('staged_input_mutations'):
            fail('native '+str(native),'Native clean build failed or mutated source inputs')
        if (set(run.get('selected_case_ids',[]))!=selected_ids
            or {r.get('case_id') for r in run.get('records',[])}!=selected_ids):
            fail('native '+str(native),'Native clean build must cover exactly the selected final cases')
        if item.get('native_os_attested') is not True or item.get('emulation') is not False:
            fail('native '+str(native),'A native operating-system run is required')
        environment=read(item.get('environment'),'native environment') or {}
        if (environment.get('native_platform_executed')!=native or not environment.get('platform')
            or not environment.get('python') or not environment.get('tools')):
            fail('native '+str(native),'Native operating-system/tool identity is missing')
        audit=read(item.get('output_audit'),'native output audit') or {}
        if (audit.get('status')!='NATIVE_OUTPUTS_VERIFIED' or audit.get('workflow_epoch')!=epoch
            or audit.get('actual_files_opened_and_hashed') is not True
            or audit.get('native_platform_executed')!=native
            or audit.get('run_report_sha256')!=(item.get('report') or {}).get('sha256')
            or audit.get('freeze_record_sha256')!=freeze_hash):
            fail('native '+str(native),'Actual native outputs have not been audited')
        for r in run.get('records',[]):
            cid=r.get('case_id')
            if r.get('returncode')!=0:fail('native '+str(native),str(cid)+' failed')
            else:platform_coverage[native].add(cid)
        if not set(cases).issubset(set(audit.get('case_ids',[]))):fail('native '+str(native),'Output audit omits final cases')
    for native in sorted(required_platforms):
        if not set(cases).issubset(platform_coverage.get(native,set())):fail('native '+native,'Missing actual native build coverage')
    # A malformed global chain never yields partial "final" credit.
    return {'status':'FROZEN_BENCHMARK_RECORD_PASS' if not errors else 'BLOCKED',
            'epoch_id':epoch,'fully_analyzed_distinct_papers':len(core_papers),
            'eligible_count':len(eligible) if not errors else 0,
            'structurally_eligible_cases':eligible,'method_count':method_count,'other_count':other_count,
            'required_native_platforms':sorted(required_platforms),
            'deferred_native_platforms':sorted(deferred_platforms),
            'selected_final_case_count':len(selected_ids),
            'excluded_historical_candidate_count':len(selection.get('excluded_candidates',[])),
            'errors':errors,'scope':'Evidence, identity, chronology, coverage and count verification. Quality judgments are the actual independent reviews, not an automatic score.'}


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('record',type=Path)
    p.add_argument('--root',type=Path,default=Path(__file__).resolve().parents[1]);a=p.parse_args()
    result=validate(json.loads(a.record.read_text(encoding='utf-8')),a.root)
    print(json.dumps(result,ensure_ascii=False,indent=2));return 0 if result['status']=='FROZEN_BENCHMARK_RECORD_PASS' else 2
if __name__=='__main__':raise SystemExit(main())
