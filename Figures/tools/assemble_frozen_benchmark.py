#!/usr/bin/env python3
"""Assemble existing actual review evidence; never generate quality judgments.

All pending/empty forms are rejected. The independently recorded six checks,
nine comparisons, restatements, style and scale observations are copied exactly.
Both existing release gates run on the assembled records before final credit.
"""
from __future__ import annotations
import argparse,copy,json
from pathlib import Path
from build_frozen_review_packet import read,write,reference
from workflow_freeze import sha,verify as verify_freeze
from source_figure_identity import safe_file
from release_gate import DIMENSIONS,ALL_SCALES,REQUIRED_KINDS,validate as validate_release
from validate_frozen_benchmark import SCHEMA,COMPARISON_DIMENSIONS,validate as validate_benchmark,parsed_time

FORMAL_STATUS={
 'INTEGRATED_APPENDICES_READ_AT_FIXED_VERSION':'IN_MAIN_DOCUMENT',
 'IN_MAIN_DOCUMENT':'IN_MAIN_DOCUMENT',
 'NO_SEPARATE_FORMAL_MATERIAL':'NO_SEPARATE_FORMAL_MATERIAL',
 'NO_SEPARATE_FORMAL_TEXT_IDENTIFIED_AT_SELECTED_SOURCE':'NO_SEPARATE_FORMAL_MATERIAL',
 'NO_SEPARATE_SUPPLEMENT_DECLARED_FOR_COMPLETE_AUTHOR_VERSION':'NO_SEPARATE_FORMAL_MATERIAL',
 'DECLARED_AUTHOR_SUPPORTING_CODE_READ_NO_SEPARATE_SI':'NO_SEPARATE_FORMAL_MATERIAL',
 'COMPLETE_FORMAL_MAIN_AND_SUPPLEMENT_REVIEWED':'SEPARATELY_FULLY_READ',
 'FORMAL_SUPPLEMENT_READ':'SEPARATELY_FULLY_READ',
 'SEPARATELY_FULLY_READ':'SEPARATELY_FULLY_READ',
 'SEPARATE_FORMAL_TEXT_OR_HTML_READ':'SEPARATELY_FULLY_READ'}


def bound_file(root,ref):
    if not isinstance(ref,dict):raise ValueError('Missing evidence reference')
    path=safe_file(root,ref.get('path'))
    if sha(path)!=ref.get('sha256'):raise ValueError('Evidence hash changed: '+str(ref.get('path')))
    return path


def complete_reviews(root,paths,packet):
    """Check completeness without inferring that an available artifact was seen."""
    wanted={row['case_id']:row for row in packet['cases']};index={};records=[];contexts={}
    for path in paths:
        path=safe_file(root,Path(path).resolve().relative_to(root).as_posix());r=read(path)
        if r.get('result')!='PASS' or r.get('schema_version')!=2:
            raise ValueError('Review is pending or blocked; no judgment is synthesized: '+str(path))
        number=r.get('round')
        if number not in (1,2,3) or r.get('workflow_epoch')!=packet['workflow_epoch']:
            raise ValueError('Review round or workflow epoch differs from this final packet')
        for field in ('review_id','reviewer_id','context_id','role','evidence_note'):
            if not isinstance(r.get(field),str) or not r[field].strip():raise ValueError('Actual review field missing: '+field)
        if (r.get('fresh_context') is not True or r.get('uninvolved_in_creation') is not True
            or r.get('actual_viewing',{}).get('images_seen') is not True):
            raise ValueError('Actual independent viewing has not been affirmed by the reviewer')
        context=r['context_id']
        if context in contexts and contexts[context]!=number:raise ValueError('A reviewer context is reused between rounds')
        contexts[context]=number
        seen={}
        for art in r.get('viewed_artifacts',[]):
            bound_file(root,art)
            seen.setdefault(art.get('figure_id'),set()).add((art.get('kind'),art.get('path'),art.get('sha256'),art.get('version_id')))
        ids=[]
        for fc in r.get('figure_checks',[]):
            cid=fc.get('figure_id');row=wanted.get(cid)
            if row is None or fc.get('version_id')!=row['version_id']:raise ValueError('Review is for another figure version')
            if (cid,number) in index:raise ValueError('Duplicate whole-case review in one round: '+cid)
            ids.append(cid)
            checks=fc.get('checks',{})
            if set(checks)!=set(DIMENSIONS):raise ValueError('Every round needs all six exact-artifact checks: '+cid)
            for dim in DIMENSIONS:
                check=checks[dim]
                if check.get('status')!='PASS' or not check.get('evidence_paths') or not check.get('visible_basis'):
                    raise ValueError('Missing actual passed check and visible basis: '+cid+'/'+dim)
                for evidence in check['evidence_paths']:safe_file(root,evidence)
            comp=fc.get('original_comparison',{})
            if comp.get('review_id')!=r['review_id']:raise ValueError('Original comparison is not authored by this review')
            for key,value in row['comparison'].items():
                if comp.get(key)!=value:raise ValueError('Review changed the pinned original comparison: '+cid+'/'+key)
            if set(comp.get('dimensions',{}))!=set(COMPARISON_DIMENSIONS):raise ValueError('All nine original-comparison dimensions are required')
            for dim,item in comp['dimensions'].items():
                if item.get('judgment') not in ('MEETS_ORIGINAL','EXCEEDS_ORIGINAL') or not item.get('visible_basis'):
                    raise ValueError('Missing actual original-comparison judgment: '+cid+'/'+dim)
            style=fc.get('style_assessment',{})
            if not style.get('classification') or style.get('target_met') is not True or not style.get('visible_basis') or not style.get('coverage_tags'):
                raise ValueError('Actual visible style classification is incomplete: '+cid)
            if set(fc.get('scales_checked',[]))!=set(ALL_SCALES):raise ValueError('All six review scales must be explicitly checked: '+cid)
            assessment=fc.get('scale_assessment',{})
            if set(assessment)!=set(ALL_SCALES) or any(x.get('checked') is not True or not x.get('visible_basis') for x in assessment.values()):
                raise ValueError('Scale observations are incomplete: '+cid)
            for field in ('actual_size_method','reader_restatement_without_caption','reader_restatement_with_caption','evidence_note'):
                if not fc.get(field):raise ValueError('Actual per-case review field is missing: '+cid+'/'+field)
            start=parsed_time(fc.get('started_at'));end=parsed_time(fc.get('completed_at'))
            if start>=end or start<parsed_time(row['artifacts_frozen_at_utc']):raise ValueError('Per-case review chronology is invalid: '+cid)
            available={(a['kind'],a['path'],a['sha256'],a['version_id']) for a in row['final_artifacts']}
            if {a['kind'] for a in row['final_artifacts']}!=REQUIRED_KINDS or not available.issubset(seen.get(cid,set())):
                raise ValueError('The six exact final artifacts have not all been inspected: '+cid)
            index[cid,number]=(r,fc,reference(root,path))
        if sorted(ids)!=sorted(r.get('figure_ids',[])):raise ValueError('Review case coverage is inconsistent')
        records.append((r,reference(root,path)))
    if set(index)!={(cid,number) for cid in wanted for number in (1,2,3)}:
        raise ValueError('Actual completed reviews do not cover every case in every round')
    for cid in wanted:
        for n in (2,3):
            if parsed_time(index[cid,n][1]['started_at'])<parsed_time(index[cid,n-1][1]['completed_at']):
                raise ValueError('Later review round started before the previous one finished: '+cid)
    return records,index


def paper_references(root):
    base=root/'research/full_paper_library';scope_path=base/'formal_material_scope.json'
    scope=read(scope_path)
    audit_path=base/'STRICT_COMPLETENESS_AUDIT.json'
    if audit_path.is_file():
        audit=read(audit_path)
    else:
        import subprocess,sys,tempfile
        with tempfile.TemporaryDirectory() as temp:
            output=Path(temp)/'references.json'
            subprocess.run([sys.executable,'-B',str(root/'tools/audit_full_paper_library.py'),'--output',str(output)],check=True)
            audit=read(output)
    if audit.get('strict_core_verified',0)<150 or audit.get('failures'):
        raise ValueError('The actual strict whole-paper integrity audit is not complete')
    eligible={r['paper_id'] for r in audit['papers'] if r.get('strict_core_eligible')}
    results=[]
    for pid in sorted(eligible):
        status=scope['papers'][pid];path=base/'papers'/pid/'analysis.json';data=read(path)
        if (status.get('strict_core_eligible') is not True or data.get('status')!='FULL_PAPER_ANALYZED'
            or sha(path)!=status.get('analysis_record_sha256')):
            raise ValueError('Strict formal scope is stale for '+pid)
        original_status=status.get('material_status')
        if original_status not in FORMAL_STATUS:raise ValueError('Formal material disposition remains open: '+pid)
        results.append({**reference(root,path),'formal_materials':{
            'status':FORMAL_STATUS[original_status],'source_status':original_status,
            'basis':status['basis'],'evidence':reference(root,scope_path)}})
    return results


def data_scope(root,registry,row,review_ref,check,audit_ref):
    """Describe the existing reconstruction inputs, never claim model reruns."""
    cid=row['case_id'];source=registry['source_reference'];source_data=read(bound_file(root,source))
    source_dir=(root/source['path']).parent;family=registry['family']
    locator=source_data.get('pdf_url') or source_data.get('source_pdf_url') or source_data.get('source_url') or 'sha256:'+registry['paper_source_pdf_sha256']
    version=source_data.get('version') or source_data.get('examined_version') or 'pinned-pdf-sha256:'+registry['paper_source_pdf_sha256']
    def inp(path,role):return {**reference(root,path),'input_role':role,'source_kind':role,
        'source_locator':str(locator),'source_version':str(version),'provenance_evidence_paths':[source['path']]}
    definition=inp(root/source['path'],'scientific_definition')
    if family=='methods':scope='schematic';inputs=[definition];unverified=[]
    elif family=='quantitative':
        scope='plot_reproduction';inputs=[inp(source_dir/'data.json','source_summary'),definition]
        unverified=['The underlying experiments, raw-data analysis and model inference were not rerun by this figure reconstruction.']
    else:
        scope='plot_reproduction';inputs=[inp(source_dir/'asset_trace.json','model_output'),definition]
        unverified=['The published visual input/output panels were preserved; their original model inference and experiments were not rerun.']
    return {'figure_id':cid,'version_id':row['version_id'],'scope':scope,'frozen_inputs':inputs,
        'verified_operations':[check['science_data']['visible_basis'],check['reproducibility']['visible_basis']],
        'unverified_operations':unverified,'raw_observations_accessed':False,'underlying_analysis_recomputed':False,
        'evidence_paths':[source['path'],review_ref['path'],audit_ref['path']]}


def assemble(root,packet_path,review_paths,output,defects_path=None):
    root=Path(root).resolve();output=Path(output).resolve();packet_path=Path(packet_path).resolve()
    if not output.is_relative_to(root/'qa') or output.exists():raise ValueError('Choose a new output directory under package qa/')
    packet=read(packet_path)
    if packet.get('development_only') or packet.get('status')!='REVIEW_MATERIALS_READY_NO_JUDGMENT':
        raise ValueError('A development packet cannot be assembled as a final benchmark')
    freeze_path=bound_file(root,packet['workflow_freeze']);freeze=read(freeze_path)
    checked=verify_freeze(root,freeze)
    if checked['status']!='INPUT_LOCK_PASS':raise ValueError('Frozen source changed: '+'; '.join(checked['errors'][:10]))
    run_path=bound_file(root,packet['run_report']);run=read(run_path)
    audit_path=bound_file(root,packet['native_output_audit']);audit=read(audit_path)
    if run.get('status')!='BUILT_NOT_QUALITY_APPROVED' or audit.get('status')!='NATIVE_OUTPUTS_VERIFIED':raise ValueError('Native execution chain is incomplete')
    if audit.get('run_report_sha256')!=sha(run_path):raise ValueError('Native output audit is stale')
    registry_data=read(bound_file(root,packet['case_registry']));registry={r['case_id']:r for r in registry_data['cases']}
    reviews,index=complete_reviews(root,review_paths,packet)
    defects=read(defects_path) if defects_path else []
    if isinstance(defects,dict):defects=defects.get('defects',[])
    if any(r.get('findings') for r,_ in reviews) and not defects:raise ValueError('Actual review findings require explicit independent defect-closure evidence')
    output.mkdir(parents=True)
    release={'schema_version':2,'release_id':packet['workflow_epoch'],'status':'READY_FOR_GATE',
        'figure_ids':packet['selected_case_ids'],'figure_versions':{r['case_id']:r['version_id'] for r in packet['cases']},
        'spec_files':['AUTHOR_CLAIM_FIDELITY.md','examples/real_paper_reproductions/CASE_REGISTRY.json'],
        'final_artifacts':[copy.deepcopy(a) for r in packet['cases'] for a in r['final_artifacts']],
        'quality_checks':[],'data_validation':[],'rebuild':{'figures':[]},
        'review_rounds':[{'round':n,'records':[ref['path'] for r,ref in reviews if r['round']==n]} for n in (1,2,3)],
        'defects':defects,'packaging':{'content_policy':'FROZEN_ARTIFACTS_ONLY','regenerate_during_packaging':False},
        'known_scope':'Whole original-figure reconstructions from fixed author sources. The actual per-case data scopes distinguish schematic definitions and published quantitative/visual outputs from experiments or model inference. Native execution scope follows the hash-bound DELIVERY_SCOPE.json; author claim fidelity is preserved.',
        'assembly_policy':'Actual review judgments copied exactly. No missing judgment, actual view, timestamp or independence claim is synthesized.'}
    cases=[];coverage={name:[] for name in ('semantic_handdrawn','lineart','standard_diagram','quantitative','qualitative')}
    for row in packet['cases']:
        cid=row['case_id'];review,fc,review_ref=index[cid,3];case=registry[cid]
        release['quality_checks'].append({'figure_id':cid,'version_id':row['version_id'],
            'checks':copy.deepcopy(fc['checks']),'scale_requirements':{s:{'required':True} for s in sorted(ALL_SCALES)}})
        release['data_validation'].append(data_scope(root,case,row,review_ref,fc['checks'],packet['native_output_audit']))
        release['rebuild']['figures'].append({'figure_id':cid,'version_id':row['version_id'],'status':'PASS',
            'clean_directory':True,'completed_at':run['completed_at_utc'],'frozen_at':row['artifacts_frozen_at_utc'],
            'evidence_paths':[packet['run_report']['path'],packet['native_output_audit']['path']],
            'frozen_snapshot':[{'path':a['path'],'sha256':a['sha256']} for a in row['final_artifacts']]})
        cases.append({**copy.deepcopy(case),'epoch_id':packet['workflow_epoch'],'whole_original_figure':True,
            'style_classification':fc['style_assessment']['classification'],'style_review_id':review['review_id'],
            'comparison':copy.deepcopy(fc['original_comparison']),
            'clean_build_started_at':run['started_at_utc'],'clean_build_record':copy.deepcopy(packet['run_report'])})
        for tag in fc['style_assessment']['coverage_tags']:
            if tag in coverage:coverage[tag].append(cid)
    write(output/'RELEASE_RECORD.json',release)
    environment={'native_platform_executed':run['native_platform_executed'],'platform':run['platform'],
        'python':run['python'],'machine':run.get('machine'),'packages':run.get('packages'),
        'tools':{'tex_engine':run['engine'],'tex_env_sha256':run.get('tex_env_sha256'),'runner_sha256':run['runner_sha256']},
        'basis':'Operating-system and tool identity recorded by the actual native subprocess runner; copied without alteration.'}
    write(output/'NATIVE_ENVIRONMENT.json',environment)
    record={'schema_version':SCHEMA,'status':'READY_FOR_FINAL_GATE','epoch_id':packet['workflow_epoch'],
        'workflow_freeze':packet['workflow_freeze'],
        'case_selection':packet['case_selection'],'paper_catalogue':reference(root,root/'research/full_paper_library/catalogue.json'),
        'paper_source_registry':reference(root,root/'research/full_paper_library/source_registry.json'),
        'paper_analyses':paper_references(root),'release_record':reference(root,output/'RELEASE_RECORD.json'),
        'cases':cases,'style_coverage':coverage,'native_runs':[{'report':packet['run_report'],
            'output_audit':packet['native_output_audit'],'environment':reference(root,output/'NATIVE_ENVIRONMENT.json'),
            'native_os_attested':True,'emulation':False}]}
    if (root/'DELIVERY_SCOPE.json').is_file():
        record['delivery_scope']=reference(root,root/'DELIVERY_SCOPE.json')
    write(output/'BENCHMARK_RECORD.json',record)
    legacy=validate_release(release,root);result=validate_benchmark(record,root)
    write(output/'RELEASE_GATE_RESULT.json',legacy);write(output/'FROZEN_BENCHMARK_RESULT.json',result)
    receipt={'schema_version':'1.5-actual-review-assembly-1','packet':reference(root,packet_path),
        'review_inputs':[ref for _,ref in reviews],'assembler_sha256':sha(__file__),
        'review_judgments_modified':False,'new_review_judgments_generated':False,
        'status':result['status'],'eligible_count':result['eligible_count'],
        'record':reference(root,output/'BENCHMARK_RECORD.json'),'gate_result':reference(root,output/'FROZEN_BENCHMARK_RESULT.json')}
    write(output/'ASSEMBLY_RECEIPT.json',receipt)
    return result


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root',type=Path,default=Path(__file__).resolve().parents[1])
    p.add_argument('--packet',type=Path,required=True);p.add_argument('--reviews',nargs='+',type=Path,required=True)
    p.add_argument('--output',type=Path,required=True);p.add_argument('--defects',type=Path)
    a=p.parse_args();result=assemble(a.root,a.packet,a.reviews,a.output,a.defects)
    print(json.dumps(result,ensure_ascii=False,indent=2));return 0 if result['status']=='FROZEN_BENCHMARK_RECORD_PASS' else 2


if __name__=='__main__':raise SystemExit(main())
