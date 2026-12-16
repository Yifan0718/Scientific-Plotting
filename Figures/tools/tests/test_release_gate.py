#!/usr/bin/env python3
"""Portable SYNTHETIC_TEST_ONLY CLI regression tests; no real figure review."""
from pathlib import Path
import base64, copy, hashlib, json, shutil, subprocess, sys
import tempfile


def main():
    with tempfile.TemporaryDirectory(prefix="SYNTHETIC_TEST_ONLY_") as temp_dir:
        ROOT=Path(__file__).resolve().parents[2]
        TMP=Path(temp_dir)
        TMP.mkdir(parents=True,exist_ok=True)
        GATE=ROOT/'tools/release_gate.py'
        VERIFY=ROOT/'tools/verify_bundle.py'
        DIMS=['science_data','reader_understanding','visual_style','actual_size','text_consistency','reproducibility']
        KINDS=['editable_source','publication_export','raster_preview','manuscript_page_preview','caption','manuscript_context']
        PNG=base64.b64decode('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+j1ioAAAAASUVORK5CYII=')
        NOTICE='SYNTHETIC_TEST_ONLY. No scientific or visual review occurred.\n'
        def dump(p,x):
         p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,indent=2,ensure_ascii=False)+'\n', encoding="utf-8")
        def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
        def art(p,rel,f=None,v=None,kind=None):
         x={'path':rel,'sha256':sha(p/rel)}
         if f is not None:x.update(figure_id=f,version_id=v,kind=kind)
         return x
        def make_assets(p,f,v):
         out=[]
         for kind in KINDS:
          ext='.png' if kind=='raster_preview' else '.svg' if kind in ('publication_export','manuscript_page_preview') else '.txt'
          rel=f'artifacts/{f}_{v}_{kind}{ext}'
          dest=p/rel;dest.parent.mkdir(parents=True,exist_ok=True)
          if ext=='.png':dest.write_bytes(PNG)
          elif ext=='.svg':dest.write_text('<svg xmlns="http://www.w3.org/2000/svg" width="40mm" height="20mm"><title>'+NOTICE+f+v+'</title><rect x="2" y="2" width="30" height="12" fill="#dbeafe"/></svg>', encoding="utf-8")
          else:dest.write_text(NOTICE+f+' '+v+' '+kind+'\n', encoding="utf-8")
          out.append(art(p,rel,f,v,kind))
         return out
        def make_review(p,n,role,figs,version,assets):
         science=role=='science'
         dims=['science_data','reproducibility'] if science else [x for x in DIMS if x not in ('science_data','reproducibility')]
         kinds={'editable_source','publication_export'} if science else set(KINDS)-{'editable_source'}
         hours={1:'07:00',2:'07:20',3:'08:10',4:'08:40'}
         start='2026-12-08T'+hours[n]+':00+08:00'
         end='2026-12-08T'+hours[n]+':59+08:00'
         r={'schema_version':2,'review_id':f'SYNTHETIC_R{n}_{role}', 'reviewer_id':'synthetic_'+role,'context_id':f'synthetic_context_{n}_{role}', 'round':n,'role':role,'fresh_context':True,'uninvolved_in_creation':True,'figure_ids':figs,'viewed_artifacts':[],'figure_checks':[],'started_at':start,'completed_at':end,'actual_viewing':{'images_seen':True},'evidence_note':NOTICE,'findings':[],'result':'PASS'}
         for f in figs:
          r['viewed_artifacts'] += [copy.deepcopy(a) for a in assets[(f,version)] if a['kind'] in kinds]
          checks={d:{'status':'PASS','evidence_paths':['evidence/synthetic.txt']} for d in dims}
          fc={'figure_id':f,'version_id':version,'checks':checks,'scales_checked':['full_resolution','detail'] if science else ['actual_size','manuscript_page','grayscale','color_accessibility'],'actual_size_method':NOTICE,'reader_restatement_without_caption':NOTICE,'reader_restatement_with_caption':NOTICE,'evidence_note':NOTICE}
          r['figure_checks'].append(fc)
         if n==1 and science and 'A' in figs:
          r['findings']=[{'id':'F01','defect_id':'D01','figure_id':'A','version_id':version,'severity':'P1','description':NOTICE+'Synthetic arrow defect.','evidence_paths':['evidence/synthetic.txt']}]
          r['result']='BLOCKED';r['figure_checks'][figs.index('A')]['checks']['science_data']['status']='BLOCKED'
         return r
        def base(p):
         (p/'evidence').mkdir(parents=True);(p/'evidence/synthetic.txt').write_text(NOTICE, encoding="utf-8")
         (p/'definition.txt').write_text(NOTICE+'Definition A -> B.\n', encoding="utf-8")
         (p/'raw.csv').write_text('unit,value\n0,1\n1,2\n', encoding="utf-8")
         (p/'summary.csv').write_text('group,estimate\na,1.5\n', encoding="utf-8")
         assets={(f,v):make_assets(p,f,v) for f in 'ABC' for v in ('v1','v2','v3')}
         rec={'schema_version':2,'release_id':'SYNTHETIC_NOT_ACTUAL_ACCEPTANCE','status':'READY_FOR_GATE','figure_ids':list('ABC'),'figure_versions':dict.fromkeys('ABC','v3'),'spec_files':['definition.txt'],'final_artifacts':sum([assets[(f,'v3')] for f in 'ABC'],[]),'quality_checks':[],'data_validation':[],'review_rounds':[],'defects':[],'rebuild':{'figures':[]},'packaging':{'content_policy':'FROZEN_ARTIFACTS_ONLY','regenerate_during_packaging':False},'known_scope':NOTICE}
         for f,scope,inp,role in [('A','analysis_reproduction','raw.csv','raw_observations'),('B','plot_reproduction','summary.csv','summary_table'),('C','schematic','definition.txt','scientific_definition')]:
          rec['quality_checks'].append({'figure_id':f,'version_id':'v3','checks':{d:{'status':'PASS','evidence_paths':['evidence/synthetic.txt']} for d in DIMS},'scale_requirements':{s:{'required':True} for s in ['full_resolution','detail','actual_size','manuscript_page','grayscale','color_accessibility']}})
          ai=art(p,inp);ai.update(input_role=role,source_kind=role,source_locator='synthetic-fixture://'+inp,source_version='SYNTHETIC_v1',provenance_evidence_paths=['evidence/synthetic.txt'])
          rec['data_validation'].append({'figure_id':f,'version_id':'v3','scope':scope,'frozen_inputs':[ai],'verified_operations':[NOTICE],'unverified_operations':[NOTICE+'Underlying analysis not recomputed.'] if scope=='plot_reproduction' else [],'raw_observations_accessed':scope=='analysis_reproduction','underlying_analysis_recomputed':scope=='analysis_reproduction','evidence_paths':['evidence/synthetic.txt']})
          rec['rebuild']['figures'].append({'figure_id':f,'version_id':'v3','status':'PASS','clean_directory':True,'completed_at':'2026-12-08T08:00:00+08:00','frozen_at':'2026-12-08T08:01:00+08:00','evidence_paths':['evidence/synthetic.txt'],'frozen_snapshot':[{'path':a['path'],'sha256':a['sha256']} for a in assets[(f,'v3')]]})
         for n,v in [(1,'v1'),(2,'v2'),(3,'v3')]:
          paths=[]
          for role in ('science','reader'):
           rel=f'reviews/r{n}_{role}.json';dump(p/rel,make_review(p,n,role,list('ABC'),v,assets));paths.append(rel)
          rec['review_rounds'].append({'round':n,'records':paths})
         rec['defects']=[{'id':'D01','figure_ids':['A'],'severity':'P1','source_findings':[{'review_id':'SYNTHETIC_R1_science','finding_id':'F01'}],'status':'CLOSED','resolution':NOTICE,'independently_verified':True,'verification_paths':['evidence/synthetic.txt'],'verified_at':'2026-12-08T08:05:00+08:00','verified_versions':{'A':'v3'}}]
         dump(p/'release.json',rec)
         return rec
        BASE=TMP/'baseline'
        if BASE.exists():shutil.rmtree(BASE)
        base_record=base(BASE)
        results=[]
        def run(name,expected,mutator=None,record_override=None,error_contains=None):
         p=TMP/name
         if p.exists():shutil.rmtree(p)
         shutil.copytree(BASE,p)
         rec=copy.deepcopy(base_record) if record_override is None else record_override
         if mutator:mutator(p,rec)
         dump(p/'release.json',rec)
         proc=subprocess.run([sys.executable,str(GATE),str(p/'release.json'),'--root',str(p)],capture_output=True,text=True, encoding="utf-8")
         try:out=json.loads(proc.stdout)
         except Exception:out={'stdout':proc.stdout,'stderr':proc.stderr}
         status=out.get('status');ok=status==expected and proc.returncode==(0 if expected=='TECHNICAL_RECORD_PASS' else 2)
         if error_contains:ok=ok and any(error_contains in err for err in out.get('errors',[]))
         dump(TMP/'results'/f'{name}.json',out)
         results.append({'test':name,'expected':expected,'observed':status,'exit_code':proc.returncode,'pass':ok,'first_errors':out.get('errors',[])[:3]})
        def edit_review(p,n,role,fn):
         path=p/f'reviews/r{n}_{role}.json';r=json.loads(path.read_text(encoding="utf-8"));fn(r);dump(path,r)
        def omit_fig(r,f):
         r['figure_ids'].remove(f);r['figure_checks']=[x for x in r['figure_checks'] if x['figure_id']!=f];r['viewed_artifacts']=[x for x in r['viewed_artifacts'] if x['figure_id']!=f]
        def omit_round_figure(p,r):
         for role in ('science','reader'):edit_review(p,2,role,lambda x:omit_fig(x,'C'))
        def omit_scale(p,r):
         edit_review(p,3,'reader',lambda x:x['figure_checks'][2]['scales_checked'].remove('actual_size'))
        def omit_dimension(p,r):
         edit_review(p,3,'reader',lambda x:x['figure_checks'][2]['checks'].pop('visual_style'))
        def omit_caption(p,r):
         edit_review(p,3,'reader',lambda x:x.update(viewed_artifacts=[a for a in x['viewed_artifacts'] if not(a['figure_id']=='C' and a['kind']=='caption')]))
        def stale_view(p,r):
         def fn(x):
          x['figure_checks'][2]['version_id']='v2'
          for a in x['viewed_artifacts']:
           if a['figure_id']=='C':
            a['path']=a['path'].replace('_v3_','_v2_');a['version_id']='v2';a['sha256']=sha(p/a['path'])
         edit_review(p,3,'reader',fn)
        def mismatch_image_under_final_label(p,r):
         def fn(x):
          for a in x['viewed_artifacts']:
           if a['figure_id']=='C' and a['kind']=='publication_export':
            a['path']=a['path'].replace('_v3_','_v2_');a['sha256']=sha(p/a['path'])
         edit_review(p,3,'science',fn)
        def four_rounds(p,r):
         assets={('B','v4'):make_assets(p,'B','v4')}
         r['figure_versions']['B']='v4';r['final_artifacts']=[a for a in r['final_artifacts'] if a['figure_id']!='B']+assets[('B','v4')]
         for group in ('quality_checks','data_validation'):
          for e in r[group]:
           if e['figure_id']=='B':e['version_id']='v4'
         for e in r['rebuild']['figures']:
          if e['figure_id']=='B':
           e.update(version_id='v4',completed_at='2026-12-08T08:30:00+08:00',frozen_at='2026-12-08T08:31:00+08:00',frozen_snapshot=[{'path':a['path'],'sha256':a['sha256']} for a in assets[('B','v4')]])
         paths=[]
         for role in ('science','reader'):
          rel=f'reviews/r4_{role}.json';dump(p/rel,make_review(p,4,role,['B'],'v4',assets));paths.append(rel)
         r['review_rounds'].append({'round':4,'records':paths})
        def p2_accepted(p,r):
         r['defects'][0].update(severity='P2',status='ACCEPTED_WITH_RATIONALE')
         edit_review(p,1,'science',lambda x:x['findings'][0].update(severity='P2'))
        def mixed_scope(p,r,model=False,use_spec=False):
         leaves=[]
         for pid,original in zip(['a','b','c'],copy.deepcopy(r['data_validation'])):
          original.pop('figure_id');original.pop('version_id');original['panel_id']=pid;leaves.append(original)
         if model:
          (p/'model_output.csv').write_text('prediction\n0.42\n0.81\n', encoding="utf-8")
          x=art(p,'model_output.csv');x.update(input_role='model_output',source_kind='model_output',source_locator='synthetic-fixture://reported-model-run/07',source_version='SYNTHETIC_MODEL_v1',provenance_evidence_paths=['evidence/synthetic.txt'])
          leaves[1]['frozen_inputs']=[x]
         r['data_validation'][2]={'figure_id':'C','version_id':'v3','scope':'mixed','panel_scopes':leaves}
         if use_spec:
          dump(p/'C_spec.json',{'figure_id':'C','panels':[{'panel_id':x} for x in ['a','b','c']]})
          r['figure_spec_files']={'C':'C_spec.json'}
         else:r['figure_panel_ids']={'C':['a','b','c']}
        def mixed_missing(p,r):
         mixed_scope(p,r);r['data_validation'][2]['panel_scopes'].pop()
        def mixed_duplicate(p,r):
         mixed_scope(p,r);r['data_validation'][2]['panel_scopes'][2]['panel_id']='b'
        def mixed_unexpected(p,r):
         mixed_scope(p,r);r['data_validation'][2]['panel_scopes'][2]['panel_id']='d'
        def mixed_without_inventory(p,r):
         mixed_scope(p,r);r.pop('figure_panel_ids')
        def mixed_raw_overclaim(p,r):
         mixed_scope(p,r);r['data_validation'][2]['panel_scopes'][1]['underlying_analysis_recomputed']=True
        def mixed_raw_relabel(p,r):
         mixed_scope(p,r)
         x=copy.deepcopy(r['data_validation'][0]['frozen_inputs'][0]);x['input_role']='source_summary'
         r['data_validation'][2]['panel_scopes'][1]['frozen_inputs']=[x]
        def mixed_cross_panel_relabel(p,r):
         mixed_raw_relabel(p,r);r['data_validation'][2]['panel_scopes'][1]['frozen_inputs'][0]['source_kind']='source_summary'
        def mixed_spec_disagreement(p,r):
         mixed_scope(p,r,use_spec=True);r['figure_panel_ids']={'C':['a','b']}
        def uniform_panels(p,r,omit=False):
         r['figure_panel_ids']={'C':['a','b']};r['data_validation'][2]['panel_ids']=['a'] if omit else ['a','b']
        def mixed_global_overclaim(p,r):
         mixed_scope(p,r);r['data_validation'][2]['underlying_analysis_recomputed']=True
        def mixed_analysis_without_raw(p,r):
         mixed_scope(p,r);r['data_validation'][2]['panel_scopes'][0]['raw_observations_accessed']=False
        def mixed_schematic_without_definition(p,r):
         mixed_scope(p,r);r['data_validation'][2]['panel_scopes'][2]['frozen_inputs'][0]['input_role']='summary_table'
        def same_version_sequential(p,r):
         r['defects']=[]
         for n in (1,2,3):
          for role in ('science','reader'):
           def change(x,n=n):
            x['findings']=[];x['result']='PASS'
            x['started_at']=f'2026-12-08T08:{n*10:02d}:00+08:00';x['completed_at']=f'2026-12-08T08:{n*10:02d}:59+08:00'
            for fc in x['figure_checks']:
             fc['version_id']='v3'
             for check in fc['checks'].values():check['status']='PASS'
            for a in x['viewed_artifacts']:
             a['path']=a['path'].replace('_v1_','_v3_').replace('_v2_','_v3_');a['version_id']='v3';a['sha256']=sha(p/a['path'])
           edit_review(p,n,role,change)
        def parallel_rounds(p,r):
         same_version_sequential(p,r)
         for n in (1,2,3):
          for role in ('science','reader'):edit_review(p,n,role,lambda x:x.update(started_at='2026-12-08T08:10:00+08:00',completed_at='2026-12-08T08:10:59+08:00'))
        def round3_before_round2(p,r):
         same_version_sequential(p,r)
         for role in ('science','reader'):edit_review(p,3,role,lambda x:x.update(started_at='2026-12-08T08:15:00+08:00',completed_at='2026-12-08T08:15:59+08:00'))
        def partial_round_overlap(p,r):
         same_version_sequential(p,r)
         edit_review(p,2,'science',lambda x:x.update(started_at='2026-12-08T08:10:30+08:00'))
        def late_previous_role(p,r):
         same_version_sequential(p,r)
         edit_review(p,1,'reader',lambda x:x.update(completed_at='2026-12-08T08:21:00+08:00'))
        def different_figures_interleaved(p,r):
         for n in (1,2,3):
          short={1:'07:00',2:'07:20',3:'08:10'}[n]
          late={1:'09:00',2:'09:20',3:'10:10'}[n]
          for role in ('science','reader'):
           def change(x,short=short,late=late):
            x.update(started_at='2026-12-08T'+short+':00+08:00',completed_at='2026-12-08T'+late+':59+08:00')
            for fc in x['figure_checks']:
             time=late if fc['figure_id']=='B' else short
             fc.update(started_at='2026-12-08T'+time+':00+08:00',completed_at='2026-12-08T'+time+':59+08:00')
           edit_review(p,n,role,change)
         r['rebuild']['figures'][1].update(completed_at='2026-12-08T09:54:00+08:00',frozen_at='2026-12-08T09:55:00+08:00')
        def late_finding(p,r,observed=True,closure='08:10:30'):
         def change(x):
          finding={'id':'LATE','defect_id':'D02','figure_id':'A','version_id':'v3','severity':'P2','description':NOTICE,'evidence_paths':['evidence/synthetic.txt']}
          if observed:finding['observed_at']='2026-12-08T08:10:20+08:00'
          x['findings'].append(finding)
         edit_review(p,3,'science',change)
         r['defects'].append({'id':'D02','figure_ids':['A'],'severity':'P2','source_findings':[{'review_id':'SYNTHETIC_R3_science','finding_id':'LATE'}],'status':'ACCEPTED_WITH_RATIONALE','resolution':NOTICE,'independently_verified':True,'verification_paths':['evidence/synthetic.txt'],'verified_at':'2026-12-08T'+closure+'+08:00','verified_versions':{'A':'v3'}})
        def observation_outside_interval(p,r):
         late_finding(p,r)
         edit_review(p,3,'science',lambda x:x['findings'][-1].update(observed_at='2000-01-01T00:00:00+08:00'))
        def per_figure_closure(p,r):
         different_figures_interleaved(p,r)
         edit_review(p,1,'science',lambda x:x['findings'].append({'id':'F02','defect_id':'D01','figure_id':'B','version_id':'v1','severity':'P1','description':NOTICE,'evidence_paths':['evidence/synthetic.txt']}))
         d=r['defects'][0];d.pop('verified_at');d.update(figure_ids=['A','B'],verified_versions={'A':'v3','B':'v3'},verified_at_by_figure={'A':'2026-12-08T08:05:00+08:00','B':'2026-12-08T10:05:00+08:00'})
         d['source_findings'].append({'review_id':'SYNTHETIC_R1_science','finding_id':'F02'})
        def missing_per_figure_closure(p,r):
         per_figure_closure(p,r);r['defects'][0]['verified_at_by_figure'].pop('B')
        def early_per_figure_closure(p,r):
         per_figure_closure(p,r);r['defects'][0]['verified_at_by_figure']['B']='2026-12-08T08:05:00+08:00'
        def dual_closure_fields(p,r):
         per_figure_closure(p,r);r['defects'][0]['verified_at']='2026-12-08T10:05:00+08:00'
        def subsource_workbook(p,r):
         import zipfile
         sheet_ns='http://schemas.openxmlformats.org/spreadsheetml/2006/main'
         rel_ns='http://schemas.openxmlformats.org/package/2006/relationships'
         with zipfile.ZipFile(p/'multi_source.xlsx','w',zipfile.ZIP_DEFLATED) as z:
          z.writestr('[Content_Types].xml','<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/><Override PartName="/xl/worksheets/sheet1.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/><Override PartName="/xl/worksheets/sheet2.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/></Types>')
          z.writestr('_rels/.rels',f'<Relationships xmlns="{rel_ns}"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/></Relationships>')
          z.writestr('xl/workbook.xml',f'<workbook xmlns="{sheet_ns}" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><sheets><sheet name="Raw" sheetId="1" r:id="rId1"/><sheet name="Reported" sheetId="2" r:id="rId2"/></sheets></workbook>')
          z.writestr('xl/_rels/workbook.xml.rels',f'<Relationships xmlns="{rel_ns}"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet1.xml"/><Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet2.xml"/></Relationships>')
          z.writestr('xl/worksheets/sheet1.xml',f'<worksheet xmlns="{sheet_ns}"><sheetData><row r="1"><c r="A1"><v>1</v></c></row><row r="2"><c r="A2"><v>2</v></c></row></sheetData></worksheet>')
          z.writestr('xl/worksheets/sheet2.xml',f'<worksheet xmlns="{sheet_ns}"><sheetData><row r="1"><c r="A1"><v>1.5</v></c></row></sheetData></worksheet>')
         for i,name,role in [(0,'Raw','raw_observations'),(1,'Reported','source_summary')]:
          a=art(p,'multi_source.xlsx');a.update(input_role=role,source_kind=role,source_locator='SYNTHETIC_TEST_ONLY workbook/'+name,source_version='SYNTHETIC_v1',provenance_evidence_paths=['evidence/synthetic.txt'],source_selector={'type':'sheet','name':name})
          r['data_validation'][i]['frozen_inputs']=[a]
        def workbook_same_subsource(p,r,lower=False):
         subsource_workbook(p,r);r['data_validation'][1]['frozen_inputs'][0]['source_selector']['name']='raw' if lower else 'Raw'
        def workbook_no_selectors(p,r):
         subsource_workbook(p,r)
         for entry in r['data_validation'][:2]:entry['frozen_inputs'][0].pop('source_selector')
        def workbook_mixed(p,r):
         subsource_workbook(p,r);mixed_scope(p,r)
        def workbook_no_provenance(p,r):
         subsource_workbook(p,r);r['data_validation'][0]['frozen_inputs'][0]['provenance_evidence_paths']=[]
        def blocked_without_findings(p,r):
         r['defects']=[]
         edit_review(p,1,'science',lambda x:x.update(findings=[]))
        def blocked_result_without_checks(p,r,keep_finding=False):
         if not keep_finding:blocked_without_findings(p,r)
         def change(x):
          for fc in x['figure_checks']:
           for check in fc['checks'].values():check['status']='PASS'
         edit_review(p,1,'science',change)
        def blocked_a_only_finding_for_b(p,r):
         edit_review(p,1,'science',lambda x:x['findings'][0].update(figure_id='B'))
         r['defects'][0].update(figure_ids=['B'],verified_versions={'B':'v3'})
        def blocked_a_only_finding_for_other_version(p,r):
         def change(x):
          fc=copy.deepcopy(x['figure_checks'][0]);fc['version_id']='v2'
          for check in fc['checks'].values():check['status']='PASS'
          x['figure_checks'].append(fc)
          for a in list(x['viewed_artifacts']):
           if a['figure_id']=='A':
            a=copy.deepcopy(a);a['version_id']='v2';a['path']=a['path'].replace('_v1_','_v2_');a['sha256']=sha(p/a['path']);x['viewed_artifacts'].append(a)
          x['findings'][0]['version_id']='v2'
         edit_review(p,1,'science',change)
        def blocked_second_figure_without_finding(p,r):
         edit_review(p,1,'science',lambda x:x['figure_checks'][1]['checks']['science_data'].update(status='BLOCKED'))
        def blocked_finding_in_other_review(p,r):
         source=json.loads((p/'reviews/r1_science.json').read_text(encoding="utf-8"))['findings'][0]
         edit_review(p,1,'science',lambda x:x.update(findings=[]))
         edit_review(p,1,'reader',lambda x:x['findings'].append(source))
         r['defects'][0]['source_findings'][0]['review_id']='SYNTHETIC_R1_reader'
        def valid_two_roles_same_blocked_problem(p,r):
         source=json.loads((p/'reviews/r1_science.json').read_text(encoding="utf-8"))['findings'][0]
         def change(x):
          x['findings'].append(source);x['result']='BLOCKED'
          x['figure_checks'][0]['checks']['visual_style']['status']='BLOCKED'
         edit_review(p,1,'reader',change)
         r['defects'][0]['source_findings'].append({'review_id':'SYNTHETIC_R1_reader','finding_id':'F01'})
        def valid_two_figures_each_blocked_and_tracked(p,r):
         def change(x):
          second=copy.deepcopy(x['findings'][0]);second.update(id='F02',figure_id='B');x['findings'].append(second)
          x['figure_checks'][1]['checks']['science_data']['status']='BLOCKED'
         edit_review(p,1,'science',change)
         d=r['defects'][0];d.update(figure_ids=['A','B'],verified_versions={'A':'v3','B':'v3'})
         d['source_findings'].append({'review_id':'SYNTHETIC_R1_science','finding_id':'F02'})
        def raw_alias_relabel(p,r,nested=False):
         original=r['data_validation'][0]['frozen_inputs'][0]
         if nested:
          (p/'data').mkdir();shutil.copyfile(p/'raw.csv',p/'data/raw.csv');original['path']='data/raw.csv'
         source=copy.deepcopy(original)
         source.update(path='data//./raw.csv' if nested else './raw.csv',input_role='source_summary',source_kind='source_summary',source_locator='SYNTHETIC_TEST_ONLY identity conflict')
         r['data_validation'][1]['frozen_inputs']=[source]
        def valid_same_input_alias(p,r):
         mixed_scope(p,r);r['data_validation'][2]['panel_scopes'][0]['frozen_inputs'][0]['path']='./raw.csv'
        def workbook_alias(p,r,same_selector=False):
         subsource_workbook(p,r)
         source=r['data_validation'][1]['frozen_inputs'][0];source['path']='./multi_source.xlsx'
         if same_selector:source['source_selector']['name']='Raw'
        def wrong_hash_alias(p,r):
         r['data_validation'][0]['frozen_inputs'][0].update(path='./raw.csv',sha256='0'*64)
        def outside_root_alias(p,r):
         r['data_validation'][0]['frozen_inputs'][0]['path']='../baseline/raw.csv'
        def valid_final_object_aliases(p,r):
         r['final_artifacts'][1]['path']='./artifacts/./A_v3_publication_export.svg'
         r['rebuild']['figures'][2]['frozen_snapshot'][0]['path']='./'+r['rebuild']['figures'][2]['frozen_snapshot'][0]['path']
         def change(x):
          for a in x['viewed_artifacts']:
           if a['figure_id']=='B' and a['kind']=='caption':a['path']='./'+a['path']
         edit_review(p,3,'reader',change)
        def duplicate_final_path_alias(p,r):
         alias=copy.deepcopy(r['final_artifacts'][1]);alias['path']='./'+alias['path'];r['final_artifacts'].append(alias)
        def shared_report_later_repair(p,r):
         four_rounds(p,r)
         def change(x):
          x['result']='BLOCKED';x['figure_checks'][1]['checks']['science_data']['status']='BLOCKED'
          x['findings'].append({'id':'B_R3_FIX','defect_id':'D02','figure_id':'B','version_id':'v3','severity':'P1','description':NOTICE+'Only B requires a fourth round.','evidence_paths':['evidence/synthetic.txt']})
         edit_review(p,3,'science',change)
         r['defects'].append({'id':'D02','figure_ids':['B'],'severity':'P1','source_findings':[{'review_id':'SYNTHETIC_R3_science','finding_id':'B_R3_FIX'}],'status':'CLOSED','resolution':NOTICE,'independently_verified':True,'verification_paths':['evidence/synthetic.txt'],'verified_at':'2026-12-08T08:35:00+08:00','verified_versions':{'B':'v4'}})
        def equivalent_split_shared_report(p,r):
         shared_report_later_repair(p,r)
         shared=json.loads((p/'reviews/r3_science.json').read_text(encoding="utf-8"));only_b=copy.deepcopy(shared)
         omit_fig(shared,'B');shared['findings']=[];shared['result']='PASS'
         for fid in ('A','C'):omit_fig(only_b,fid)
         only_b['review_id']='SYNTHETIC_R3_science_B'
         dump(p/'reviews/r3_science.json',shared);dump(p/'reviews/r3_science_B.json',only_b)
         r['review_rounds'][2]['records'].append('reviews/r3_science_B.json')
         r['defects'][-1]['source_findings'][0]['review_id']='SYNTHETIC_R3_science_B'
        def final_failed_entry_with_other_role_pass(p,r):
         def change(x):
          x['result']='BLOCKED';x['figure_checks'][1]['checks']['science_data']['status']='BLOCKED'
          x['findings'].append({'id':'B_FINAL','defect_id':'D02','figure_id':'B','version_id':'v3','severity':'P1','description':NOTICE+'One role still reports a failed final check.','evidence_paths':['evidence/synthetic.txt']})
         edit_review(p,3,'science',change)
         edit_review(p,3,'reader',lambda x:x['figure_checks'][1]['checks'].update(science_data={'status':'PASS','evidence_paths':['evidence/synthetic.txt']}))
         r['defects'].append({'id':'D02','figure_ids':['B'],'severity':'P1','source_findings':[{'review_id':'SYNTHETIC_R3_science','finding_id':'B_FINAL'}],'status':'CLOSED','resolution':NOTICE,'independently_verified':True,'verification_paths':['evidence/synthetic.txt'],'verified_at':'2026-12-08T08:10:59+08:00','verified_versions':{'B':'v3'}})
        def shared_report_open_defect(p,r):
         shared_report_later_repair(p,r);r['defects'][-1]['status']='OPEN'
        def shared_report_untracked_finding(p,r):
         shared_report_later_repair(p,r);r['defects'].pop()
        run('same_raw_file_dot_alias_cannot_relabel','BLOCKED',raw_alias_relabel,error_contains='same frozen subsource')
        run('same_raw_file_nested_separator_alias_cannot_relabel','BLOCKED',lambda p,r:raw_alias_relabel(p,r,nested=True),error_contains='same frozen subsource')
        run('valid_same_role_input_path_alias','TECHNICAL_RECORD_PASS',valid_same_input_alias)
        run('valid_workbook_alias_distinct_selectors','TECHNICAL_RECORD_PASS',workbook_alias)
        run('workbook_alias_same_selector_cannot_relabel','BLOCKED',lambda p,r:workbook_alias(p,r,same_selector=True),error_contains='same frozen subsource')
        run('input_path_alias_keeps_hash_validation','BLOCKED',wrong_hash_alias,error_contains='artifact hash mismatch')
        run('input_alias_outside_root_still_rejected','BLOCKED',outside_root_alias,error_contains='path must be relative and under root')
        run('valid_final_review_and_freeze_object_path_aliases','TECHNICAL_RECORD_PASS',valid_final_object_aliases)
        run('duplicate_final_artifact_path_alias','BLOCKED',duplicate_final_path_alias,error_contains='Duplicate final artifact')
        run('valid_shared_report_one_figure_repaired_later','TECHNICAL_RECORD_PASS',shared_report_later_repair)
        run('valid_equivalent_split_shared_report','TECHNICAL_RECORD_PASS',equivalent_split_shared_report)
        run('final_blocked_entry_cannot_be_masked_by_other_role','BLOCKED',final_failed_entry_with_other_role_pass,error_contains='last review round has BLOCKED assigned checks')
        run('shared_report_still_requires_defect_closure','BLOCKED',shared_report_open_defect,error_contains='unresolved defect')
        run('shared_report_still_requires_every_finding_tracked','BLOCKED',shared_report_untracked_finding,error_contains='Untracked review finding')
        run('blocked_check_and_review_cannot_drop_all_findings','BLOCKED',blocked_without_findings,error_contains='BLOCKED A/v1 has no matching finding in this review')
        run('blocked_result_without_blocked_assigned_check','BLOCKED',blocked_result_without_checks,error_contains='BLOCKED review has no BLOCKED assigned check')
        run('blocked_A_cannot_use_only_B_finding','BLOCKED',blocked_a_only_finding_for_b,error_contains='BLOCKED A/v1 has no matching finding in this review')
        run('blocked_version_cannot_use_other_version_finding','BLOCKED',blocked_a_only_finding_for_other_version,error_contains='BLOCKED A/v1 has no matching finding in this review')
        run('each_blocked_figure_needs_own_finding','BLOCKED',blocked_second_figure_without_finding,error_contains='BLOCKED B/v1 has no matching finding in this review')
        run('blocked_check_cannot_use_other_review_finding','BLOCKED',blocked_finding_in_other_review,error_contains='BLOCKED A/v1 has no matching finding in this review')
        run('blocked_result_with_finding_still_needs_failed_check','BLOCKED',lambda p,r:blocked_result_without_checks(p,r,keep_finding=True),error_contains='BLOCKED review has no BLOCKED assigned check')
        run('valid_two_roles_share_tracked_blocked_defect','TECHNICAL_RECORD_PASS',valid_two_roles_same_blocked_problem)
        run('valid_two_blocked_figures_each_finding_tracked','TECHNICAL_RECORD_PASS',valid_two_figures_each_blocked_and_tracked)
        run('valid_same_version_sequential_rounds','TECHNICAL_RECORD_PASS',same_version_sequential)
        run('rounds_cannot_be_parallel','BLOCKED',parallel_rounds,error_contains='starts before round')
        run('round3_cannot_precede_round2','BLOCKED',round3_before_round2,error_contains='starts before round')
        run('rounds_cannot_partly_overlap','BLOCKED',partial_round_overlap,error_contains='starts before round')
        run('next_round_waits_for_last_prior_role','BLOCKED',late_previous_role,error_contains='starts before round')
        run('zero_duration_review','BLOCKED',lambda p,r:edit_review(p,3,'science',lambda x:x.update(completed_at=x['started_at'])),error_contains='positive')
        run('valid_cross_figure_interleaving','TECHNICAL_RECORD_PASS',different_figures_interleaved)
        run('per_figure_interval_outside_record','BLOCKED',lambda p,r:edit_review(p,3,'science',lambda x:x['figure_checks'][0].update(started_at='2026-12-08T07:59:00+08:00',completed_at='2026-12-08T08:10:59+08:00')),error_contains='outside its review record')
        run('closure_year2000','BLOCKED',lambda p,r:r['defects'][0].update(verified_at='2000-01-01T00:00:00+08:00'),error_contains='predates')
        run('closure_before_final_freeze_only','BLOCKED',lambda p,r:r['defects'][0].update(verified_at='2026-12-08T07:59:00+08:00'),error_contains='predates the final version freeze')
        run('valid_early_observation_before_report_completion','TECHNICAL_RECORD_PASS',late_finding)
        run('closure_before_explicit_finding_observation','BLOCKED',lambda p,r:late_finding(p,r,closure='08:10:10'),error_contains='predates source finding availability')
        run('default_finding_time_is_figure_completion','BLOCKED',lambda p,r:late_finding(p,r,observed=False),error_contains='predates source finding availability')
        run('finding_observation_outside_interval','BLOCKED',observation_outside_interval,error_contains='observed_at lies outside')
        run('valid_shared_defect_per_figure_closure','TECHNICAL_RECORD_PASS',per_figure_closure)
        run('missing_per_figure_closure_time','BLOCKED',missing_per_figure_closure,error_contains='must cover exactly')
        run('early_per_figure_closure_time','BLOCKED',early_per_figure_closure,error_contains='predates')
        run('ambiguous_dual_closure_time_fields','BLOCKED',dual_closure_fields,error_contains='not both')
        run('valid_same_workbook_distinct_subsources','TECHNICAL_RECORD_PASS',subsource_workbook)
        run('valid_mixed_same_workbook_distinct_subsources','TECHNICAL_RECORD_PASS',workbook_mixed)
        run('same_workbook_same_subsource_relabel','BLOCKED',workbook_same_subsource,error_contains='same frozen subsource')
        run('same_sheet_case_change_cannot_evade_identity','BLOCKED',lambda p,r:workbook_same_subsource(p,r,lower=True),error_contains='same frozen subsource')
        run('different_source_urls_without_subselectors','BLOCKED',workbook_no_selectors,error_contains='lack internal selectors')
        run('subsource_without_provenance','BLOCKED',workbook_no_provenance,error_contains='selected subsource provenance')

        run('mixed_container_global_overclaim','BLOCKED',mixed_global_overclaim)
        run('mixed_analysis_panel_without_raw','BLOCKED',mixed_analysis_without_raw)
        run('mixed_schematic_panel_without_definition','BLOCKED',mixed_schematic_without_definition)
        run('valid_mixed_all_three_scopes','TECHNICAL_RECORD_PASS',mixed_scope)
        run('valid_mixed_reported_model_output','TECHNICAL_RECORD_PASS',lambda p,r:mixed_scope(p,r,model=True))
        run('valid_mixed_spec_panel_inventory','TECHNICAL_RECORD_PASS',lambda p,r:mixed_scope(p,r,use_spec=True))
        run('valid_uniform_scope_explicit_panels','TECHNICAL_RECORD_PASS',uniform_panels)
        run('mixed_missing_panel','BLOCKED',mixed_missing)
        run('mixed_duplicate_panel','BLOCKED',mixed_duplicate)
        run('mixed_unexpected_panel','BLOCKED',mixed_unexpected)
        run('mixed_without_inventory','BLOCKED',mixed_without_inventory)
        run('mixed_plot_panel_overclaims_analysis','BLOCKED',mixed_raw_overclaim)
        run('mixed_raw_role_relabel_conflicts_with_source','BLOCKED',mixed_raw_relabel)
        run('mixed_same_frozen_raw_input_relabelled','BLOCKED',mixed_cross_panel_relabel)
        run('mixed_spec_inventory_disagreement','BLOCKED',mixed_spec_disagreement)
        run('uniform_scope_missing_declared_panel','BLOCKED',lambda p,r:uniform_panels(p,r,omit=True))
        run('plot_input_missing_provenance','BLOCKED',lambda p,r:r['data_validation'][1]['frozen_inputs'][0].update(provenance_evidence_paths=[]))
        run('plot_input_missing_source_locator','BLOCKED',lambda p,r:r['data_validation'][1]['frozen_inputs'][0].update(source_locator=None))
        run('raw_data_alias_cannot_select_plot_scope','BLOCKED',lambda p,r:r['data_validation'][1]['frozen_inputs'][0].update(input_role='raw_data',source_kind='raw_data'))
        run('empty_template','BLOCKED',record_override=json.loads((ROOT/'templates/release_record.json').read_text(encoding="utf-8")))
        run('valid_split_roles_three_scopes','TECHNICAL_RECORD_PASS')
        run('valid_per_figure_last_round_and_freeze','TECHNICAL_RECORD_PASS',four_rounds)
        run('valid_p2_explicit_tradeoff','TECHNICAL_RECORD_PASS',p2_accepted)
        run('valid_conditional_scale_not_applicable','TECHNICAL_RECORD_PASS',lambda p,r:r['quality_checks'][2]['scale_requirements'].update(color_accessibility={'required':False,'reason':NOTICE+'No color semantic channel in the fixture.','evidence_paths':['evidence/synthetic.txt']}))
        run('core_scale_cannot_be_waived','BLOCKED',lambda p,r:r['quality_checks'][2]['scale_requirements'].update(detail={'required':False,'reason':'skip'}))
        run('conditional_waiver_needs_evidence','BLOCKED',lambda p,r:r['quality_checks'][2]['scale_requirements'].update(color_accessibility={'required':False,'reason':'skip','evidence_paths':[]}))
        run('missing_detail_scale','BLOCKED',lambda p,r:edit_review(p,3,'science',lambda x:x['figure_checks'][2]['scales_checked'].remove('detail')))
        run('missing_required_grayscale','BLOCKED',lambda p,r:edit_review(p,3,'reader',lambda x:x['figure_checks'][2]['scales_checked'].remove('grayscale')))
        run('fewer_than_three_rounds','BLOCKED',lambda p,r:r['review_rounds'].pop(2))
        run('one_figure_missing_round','BLOCKED',omit_round_figure)
        run('one_figure_missing_quality_dimension','BLOCKED',lambda p,r:r['quality_checks'][2]['checks'].pop('science_data'))
        run('one_figure_missing_final_review_dimension','BLOCKED',omit_dimension)
        run('one_figure_missing_final_actual_scale','BLOCKED',omit_scale)
        run('one_figure_caption_not_inspected','BLOCKED',omit_caption)
        run('stale_final_version','BLOCKED',stale_view)
        run('old_image_mislabeled_final_version','BLOCKED',mismatch_image_under_final_label)
        run('finding_dropped_from_defects','BLOCKED',lambda p,r:r.update(defects=[]))
        run('finding_source_link_missing','BLOCKED',lambda p,r:r['defects'][0].update(source_findings=[]))
        run('unresolved_defect','BLOCKED',lambda p,r:r['defects'][0].update(status='OPEN'))
        run('severity_downgraded','BLOCKED',lambda p,r:r['defects'][0].update(severity='P2'))
        run('defect_verified_on_old_version','BLOCKED',lambda p,r:r['defects'][0].update(verified_versions={'A':'v2'}))
        run('final_bytes_changed','BLOCKED',lambda p,r:(p/'artifacts/A_v3_publication_export.svg').write_text('changed\n', encoding="utf-8"))
        run('historical_review_bytes_changed','BLOCKED',lambda p,r:(p/'artifacts/A_v1_publication_export.svg').write_text('changed\n', encoding="utf-8"))
        run('plot_scope_overclaims_analysis','BLOCKED',lambda p,r:r['data_validation'][1].update(underlying_analysis_recomputed=True))
        run('analysis_without_raw_observations','BLOCKED',lambda p,r:r['data_validation'][0].update(raw_observations_accessed=False))
        run('schematic_without_scientific_definition','BLOCKED',lambda p,r:r['data_validation'][2]['frozen_inputs'][0].update(input_role='summary_table'))
        run('rebuild_after_final_review','BLOCKED',lambda p,r:r['rebuild']['figures'][0].update(completed_at='2026-12-08T08:30:00+08:00',frozen_at='2026-12-08T08:31:00+08:00'))
        run('regenerate_during_packaging','BLOCKED',lambda p,r:r['packaging'].update(regenerate_during_packaging=True))
        run('context_reused_across_rounds','BLOCKED',lambda p,r:edit_review(p,2,'science',lambda x:x.update(context_id='synthetic_context_1_science')))
        run('pass_record_has_blocked_check','BLOCKED',lambda p,r:edit_review(p,3,'science',lambda x:x['figure_checks'][0]['checks']['science_data'].update(status='BLOCKED')))
        run('missing_reader_restatement','BLOCKED',lambda p,r:edit_review(p,3,'reader',lambda x:x['figure_checks'][0].update(reader_restatement_without_caption=None)))
        # Manifest regression: a nested file named sha256_manifest.json must be hashed.
        m=TMP/'manifest_fixture'
        if m.exists():shutil.rmtree(m)
        (m/'nested').mkdir(parents=True)
        (m/'document.txt').write_text(NOTICE, encoding="utf-8")
        (m/'nested/sha256_manifest.json').write_text('{"historical":true}\n', encoding="utf-8")
        def manifest_run(name,expected,args=[]):
         proc=subprocess.run([sys.executable,str(VERIFY),str(m),*args],capture_output=True,text=True, encoding="utf-8")
         out=json.loads(proc.stdout);ok=out['status']==expected and proc.returncode==(2 if expected=='FAIL' else 0)
         results.append({'test':name,'expected':expected,'observed':out['status'],'exit_code':proc.returncode,'pass':ok,'first_errors':out.get('errors',[])[:3]})
         dump(TMP/'results'/f'{name}.json',out)
        manifest_run('manifest_creation','MANIFEST_WRITTEN',['--write-manifest'])
        manifest=json.loads((m/'sha256_manifest.json').read_text(encoding="utf-8"))
        listed={x['path'] for x in manifest['files']}
        results.append({'test':'only_root_manifest_excluded','pass':listed=={'document.txt','nested/sha256_manifest.json'},'listed':sorted(listed)})
        manifest_run('manifest_nested_same_name_valid','PASS')
        (m/'nested/sha256_manifest.json').write_text('{"historical":false}\n', encoding="utf-8")
        manifest_run('manifest_nested_same_name_tamper','FAIL')
        (m/'nested/sha256_manifest.json').write_text('{"historical":true}\n', encoding="utf-8")
        (m/'unlisted.txt').write_text('extra\n', encoding="utf-8")
        manifest_run('manifest_unlisted_extra','FAIL')
        (m/'unlisted.txt').unlink()
        try:
         (m/'link.txt').symlink_to(m/'document.txt')
        except OSError as exc:
         results.append({'test':'manifest_symlink','pass':None,'skipped':True,'reason':str(exc)})
        else:
         manifest_run('manifest_symlink','FAIL')
        report={'notice':NOTICE.strip(),'tests':len(results),'passed':sum(x.get('pass') is True for x in results),'skipped':[x for x in results if x.get('skipped')],'failed':[x for x in results if x.get('pass') is not True and not x.get('skipped')],'results':results,'tool_sha256':{p.name:sha(p) for p in (GATE,VERIFY)}}
        dump(TMP/'results.json',report)
        print(json.dumps({'status':'TESTS_FAILED' if report['failed'] else 'TESTS_PASS_WITH_SKIP' if report['skipped'] else 'TESTS_PASS','scope':'SYNTHETIC_TEST_ONLY: gate logic regression, not scientific or visual review.','tests':report['tests'],'passed':report['passed'],'skipped':report['skipped'],'failed':report['failed']},ensure_ascii=False,indent=2))
        return 0 if not report['failed'] else 1


if __name__ == "__main__":
    sys.exit(main())
