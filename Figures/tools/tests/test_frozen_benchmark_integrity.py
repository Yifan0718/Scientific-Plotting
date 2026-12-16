"""Technical evidence-chain tests; synthetic metadata is NOT paper validation.

These temporary records exercise rejection of stale, duplicated or unsupported
credit. They contain no scientific figures and never enter the real benchmark.
"""
from pathlib import Path
from unittest import mock
import copy,hashlib,json,sys,tempfile,unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import validate_frozen_benchmark as gate
import workflow_freeze
from source_figure_identity import resolve as resolve_source_figure
from case_selection import RELATIVE_PATH as SELECTION_PATH,SCHEMA as SELECTION_SCHEMA

class EvidenceChain(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(prefix='benchmark technical fixtures 中文 ')
        self.root=Path(self.tmp.name)
        self.freeze_patch=mock.patch.object(gate,'verify_freeze',return_value={'status':'INPUT_LOCK_PASS','errors':[]})
        self.release_patch=mock.patch.object(gate,'validate_release',return_value={'status':'TECHNICAL_RECORD_PASS','errors':[]})
        self.freeze_patch.start();self.release_patch.start()
        self.addCleanup(self.freeze_patch.stop);self.addCleanup(self.release_patch.stop);self.addCleanup(self.tmp.cleanup)
        self.make_fixture()
    def write(self,path,data):
        p=self.root/path;p.parent.mkdir(parents=True,exist_ok=True)
        if isinstance(data,(dict,list)):data=json.dumps(data,ensure_ascii=False,indent=2)
        p.write_text(data,encoding='utf-8')
        return {'path':path,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
    def update_json(self,path,fn):
        x=json.loads((self.root/path).read_text());fn(x);return self.write(path,x)
    def lock_reference(self,reference):
        self.frozen_inputs[reference['path']]={'sha256':reference['sha256'],'bytes':(self.root/reference['path']).stat().st_size}
    def rebind_freeze(self):
        frozen=self.update_json('freeze.json',lambda f:f.update(inputs=self.frozen_inputs))
        self.record['workflow_freeze']=frozen
        for native in self.record['native_runs']:
            run=native['report']['path']
            native['report']=self.update_json(run,lambda r:r['workflow_freeze'].update(record_sha256=frozen['sha256']))
            native['output_audit']=self.update_json(native['output_audit']['path'],
                lambda r:r.update(freeze_record_sha256=frozen['sha256'],run_report_sha256=native['report']['sha256']))
            if run=='run_linux.json':
                for case in self.record['cases']:case['clean_build_record']=native['report']
    def reset_case_source(self,index,pid=None,label='1'):
        case=self.record['cases'][index];pid=pid or case['paper_id']
        path=f'papers/{pid}/analysis.json';paper=json.loads((self.root/path).read_text())
        native=self.write('sources/'+case['case_id']+'.json',{'source_pdf_sha256':paper['source']['pdf_sha256'],'figure_number':label})
        resolved=resolve_source_figure(self.root,path,paper['source']['pdf_sha256'],label)
        case.update(paper_id=pid,source_item_id=resolved['canonical_item_ids'][0],source_item_ids=resolved['canonical_item_ids'],
                    paper_source_pdf_sha256=paper['source']['pdf_sha256'],source_reference=native,
                    scientific_object_keys=resolved['scientific_object_keys'],source_identity_resolution=resolved)
        self.lock_reference(native)
        for ref in resolved['source_reading_records']:self.lock_reference(ref)
        if resolved.get('source_mapping'):self.lock_reference(resolved['source_mapping'])
        self.rebind_freeze()
    def make_fixture(self):
        ids=[f'M{i:02}' for i in range(1,26)]+[f'Q{i:02}' for i in range(1,41)]+[f'V{i:02}' for i in range(1,36)]
        self.frozen_inputs={}
        epoch='TEST_ONLY_EPOCH';freeze=self.write('freeze.json',{'epoch_id':epoch,'frozen_at_utc':'2026-01-01T00:00:00+00:00','case_ids':ids})
        cats=[];papers=[];source_documents={}
        for n in range(1,151):
            pid=f'P{n:03}';md=self.write(f'papers/{pid}/analysis.md','TEST FIXTURE ONLY '+pid)
            h=hashlib.sha256(pid.encode()).hexdigest()
            source_documents[pid]=[{'pdf_sha256':h,'pdf_pages':1}]
            paper={'paper_id':pid,'status':'FULL_PAPER_ANALYZED','source':{'pdf_sha256':h,'pdf_pages':1},
                   'text_read_pages_1based':[1],'analysis_file':'analysis.md','analysis_sha256':md['sha256'],
                   'confirmed_inventory':{'checked_against_full_text_and_pages':True,'total_items':1},
                   'items':[{'item_id':'F1','kind':'figure','pdf_page_1based':1,'actual_view_event':'test-v1'}],
                   'visual_events':[{'event_id':'test-v1','pdf_page_1based':1,'source_pdf_sha256':h,'actual_display_confirmed_by':'TEST_ONLY'}]}
            r=self.write(f'papers/{pid}/analysis.json',paper)
            self.lock_reference(r);self.lock_reference(md)
            r['formal_materials']={'status':'NO_SEPARATE_FORMAL_MATERIAL','basis':'TEST ONLY','evidence':md};papers.append(r)
            cats.append({'paper_id':pid,'dedup_keys':['test-paper:'+str(n)]})
        final=[];built=[];cases=[];rounds={}
        dummyproof=self.write('proof.txt','TEST ONLY - NOT AN IMAGE')
        for i,cid in enumerate(ids,1):
            pid=f'P{i:03}';source_sha=hashlib.sha256(pid.encode()).hexdigest()
            native=self.write('sources/'+cid+'.json',{'source_pdf_sha256':source_sha,'figure_number':'1'})
            self.lock_reference(native)
            resolved=resolve_source_figure(self.root,f'papers/{pid}/analysis.json',source_sha,'1')
            art=self.write('artifacts/'+cid+'.pdf','TEST ONLY - NOT A PDF '+cid)
            final.append({**art,'figure_id':cid,'version_id':'final-v1','kind':'publication_export'})
            built.append({'case_id':cid,'returncode':0,'artifacts':{'figure.pdf':art}})
            tag='semantic_handdrawn' if cid=='M01' else 'lineart' if cid=='M02' else 'standard_diagram' if cid.startswith('M') else 'quantitative' if cid.startswith('Q') else 'qualitative'
            family='methods' if cid.startswith('M') else 'quantitative' if cid.startswith('Q') else 'qualitative'
            comp={'review_id':'test-R2','original_reference':dummyproof,'same_width_proof':dummyproof,
                  'widths_mm':[174,174],'dimensions':{d:{'judgment':'MEETS_ORIGINAL','visible_basis':'TEST METADATA ONLY'} for d in gate.COMPARISON_DIMENSIONS}}
            cases.append({'case_id':cid,'epoch_id':epoch,'paper_id':f'P{i:03}','source_item_id':'F1','family':family,
                          'source_reference':native,'paper_source_pdf_sha256':source_sha,
                          'source_identity_resolution':resolved,'scientific_object_keys':resolved['scientific_object_keys'],
                          'final_selection':True,'maximum_benchmark_credit':1,
                          'whole_original_figure':True,'style_classification':tag,'style_review_id':'test-R2',
                          'clean_build_started_at':'2026-01-01T00:01:00+00:00','comparison':comp})
        selection=self.write(SELECTION_PATH,{'schema_version':SELECTION_SCHEMA,'status':'SELECTED_FOR_FINAL_VALIDATION',
            'basis':'SYNTHETIC TECHNICAL TEST ONLY','selected_case_ids':ids,'excluded_candidates':[]})
        self.lock_reference(selection)
        source_registry=self.write('research/full_paper_library/source_registry.json',{'papers':source_documents})
        self.lock_reference(source_registry)
        freeze=self.update_json('freeze.json',lambda f:f.update(inputs=self.frozen_inputs))
        chain={'epoch_id':epoch,'record_sha256':freeze['sha256'],'verified_before_build':'INPUT_LOCK_PASS','verified_after_build':'INPUT_LOCK_PASS','input_mutations':[]}
        run={'status':'BUILT_NOT_QUALITY_APPROVED','workflow_freeze':chain,'started_at_utc':'2026-01-01T00:01:00+00:00',
             'completed_at_utc':'2026-01-01T00:02:00+00:00','records':built,'selected_case_ids':ids,'staged_input_mutations':[],'native_platform_executed':'linux'}
        runref=self.write('run_linux.json',run)
        for c in cases:c['clean_build_record']=runref
        for number in (1,2,3):
            checks=[]
            for c in cases:
                checks.append({'figure_id':c['case_id'],'version_id':'final-v1','checks':{'science_data':{'status':'PASS'}},
                               'original_comparison':c['comparison'],'style_assessment':{'classification':c['style_classification'],
                               'coverage_tags':[c['style_classification']],'target_met':True,'visible_basis':'TEST ONLY'}})
            rounds[number]={'review_id':f'test-R{number}','round':number,'workflow_epoch':epoch,'result':'PASS',
                            'context_id':f'test-context-{number}','started_at':f'2026-01-01T00:0{number*2+1}:00+00:00',
                            'completed_at':f'2026-01-01T00:0{number*2+2}:00+00:00','figure_checks':checks,'viewed_artifacts':final}
            self.write(f'reviews/R{number}.json',rounds[number])
        release={'figure_versions':{c:'final-v1' for c in ids},'final_artifacts':final,
                 'review_rounds':[{'round':n,'records':[f'reviews/R{n}.json']} for n in (1,2,3)],
                 'rebuild':{'figures':[{'figure_id':c,'completed_at':run['completed_at_utc']} for c in ids]},'defects':[]}
        native=[]
        for platform in ('linux','win32'):
            rr=copy.deepcopy(run);rr['native_platform_executed']=platform
            rref=self.write('run_'+platform+'.json',rr)
            audit=self.write('audit_'+platform+'.json',{'status':'NATIVE_OUTPUTS_VERIFIED','workflow_epoch':epoch,'actual_files_opened_and_hashed':True,'case_ids':ids,
                'native_platform_executed':platform,'run_report_sha256':rref['sha256'],'freeze_record_sha256':freeze['sha256']})
            env=self.write('env_'+platform+'.json',{'native_platform_executed':platform,'platform':'TEST ONLY','python':'TEST ONLY','tools':{'tex':'TEST ONLY'}})
            native.append({'report':rref,'native_os_attested':True,'emulation':False,'output_audit':audit,'environment':env})
        self.record={'schema_version':gate.SCHEMA,'status':'READY_FOR_FINAL_GATE','epoch_id':epoch,'workflow_freeze':freeze,
                     'case_selection':selection,
                     'paper_source_registry':source_registry,
                     'paper_catalogue':self.write('catalogue.json',{'papers':cats}),'paper_analyses':papers,
                     'release_record':self.write('release.json',release),'cases':cases,'native_runs':native,
                     'style_coverage':{'semantic_handdrawn':['M01'],'lineart':['M02'],'standard_diagram':['M03'],'quantitative':['Q01'],'qualitative':['V01']}}
    def result(self):return gate.validate(self.record,self.root)
    def blocked(self,fragment):
        r=self.result();self.assertEqual(r['status'],'BLOCKED');self.assertEqual(r['eligible_count'],0)
        self.assertTrue(any(fragment in x for x in r['errors']),r['errors'][:20])
    def test_consistent_technical_fixture(self):
        r=self.result();self.assertEqual(r['errors'],[]);self.assertEqual(r['eligible_count'],100)
    def test_debug_build_dated_before_freeze_is_rejected(self):
        self.record['cases'][0]['clean_build_started_at']='2025-12-31T23:00:00+00:00';self.blocked('Precedes')
    def test_old_review_epoch_cannot_be_reused(self):
        self.update_json('reviews/R1.json',lambda r:r.update(workflow_epoch='OLD_DEBUG_EPOCH'));self.blocked('another workflow epoch')
    def test_all_review_rounds_must_follow_clean_build(self):
        self.update_json('reviews/R1.json',lambda r:r.update(started_at='2026-01-01T00:00:30+00:00'));self.blocked('Precedes')
    def test_a_font_variant_cannot_count_as_another_original(self):
        self.reset_case_source(1,pid='P001');self.blocked('Same original figure')
    def test_panel_identity_is_not_whole_figure(self):
        self.record['cases'][0]['source_item_id']='F1a';self.blocked('without a panel suffix')
    def test_unreviewed_source_figure_is_rejected(self):
        self.record['cases'][0]['source_item_id']='F999';self.blocked('not present in the fully analyzed')
    def add_second_source_figure(self):
        def change(r):
            r['confirmed_inventory']['total_items']=2
            r['items'].append({'item_id':'F2','kind':'figure','pdf_page_1based':1,'actual_view_event':'test-v1'})
        updated=self.update_json('papers/P001/analysis.json',change)
        self.record['paper_analyses'][0].update(updated)
        self.lock_reference(updated)
    def test_group_of_whole_figures_counts_as_one_case(self):
        self.add_second_source_figure()
        self.reset_case_source(0,label='1–2 (complete two-figure comparison)')
        r=self.result();self.assertEqual(r['errors'],[]);self.assertEqual(r['eligible_count'],100)
    def test_whole_figure_group_cannot_overlap_another_case(self):
        self.add_second_source_figure()
        self.reset_case_source(0,label='1–2 (complete two-figure comparison)')
        self.reset_case_source(1,pid='P001',label='2')
        self.blocked('Same original figure')
    def test_group_cannot_hide_a_partial_figure(self):
        self.record['cases'][0]['source_item_ids']=['F1','F2a'];self.blocked('without a panel suffix')
    def test_stale_publication_export_is_rejected(self):
        self.record['release_record']=self.update_json('release.json',lambda r:r['final_artifacts'][0].update(sha256='0'*64));self.blocked('differs from the actual clean build')
    def test_unread_formal_supplement_prevents_release(self):
        self.record['paper_analyses'][0]['formal_materials']['status']='UNAVAILABLE';self.blocked('no closed reading disposition')
    def test_one_of_nine_quality_dimensions_cannot_be_traded_off(self):
        self.record['cases'][0]['comparison']['dimensions']['spacing_density']['judgment']='WORSE';self.blocked('spacing_density')
    def test_style_tag_is_not_a_style_review(self):
        self.record['style_coverage']['semantic_handdrawn']=['M03'];self.blocked('independently observed style tag')
    def test_linux_cannot_stand_in_for_native_windows(self):
        self.record['native_runs']=self.record['native_runs'][:1];self.blocked('native win32')
    def install_delivery_scope(self,scope=None,freeze_scope=True):
        scope=scope or {'schema_version':'1.5-delivery-scope-1',
            'authorization_source':'explicit_user_instruction_in_active_conversation',
            'native_platforms':{'required':['linux'],'deferred':{'win32':{
                'status':'DEFERRED_BY_USER','user_instruction':'SYNTHETIC TEST ONLY: defer Windows',
                'execution_claimed':False}}}}
        reference=self.write('DELIVERY_SCOPE.json',scope)
        self.record['delivery_scope']=reference
        if freeze_scope:self.lock_reference(reference)
        else:self.frozen_inputs.pop(reference['path'],None)
        self.rebind_freeze()
    def test_explicit_frozen_user_deferral_changes_only_required_platform(self):
        self.install_delivery_scope();self.record['native_runs']=self.record['native_runs'][:1]
        result=self.result();self.assertEqual(result['errors'],[])
        self.assertEqual(result['required_native_platforms'],['linux'])
        self.assertEqual(result['deferred_native_platforms'],['win32'])
        self.assertEqual(result['eligible_count'],100)
    def test_scope_added_after_freeze_cannot_remove_windows_gate(self):
        self.install_delivery_scope(freeze_scope=False);self.record['native_runs']=self.record['native_runs'][:1]
        self.blocked('not locked by this workflow freeze')
    def test_mutated_scope_does_not_keep_its_old_authorization_hash(self):
        self.install_delivery_scope();(self.root/'DELIVERY_SCOPE.json').write_text('{}')
        self.blocked('SHA-256 mismatch')
    def test_deferral_cannot_remove_actual_linux_execution(self):
        self.install_delivery_scope();self.record['native_runs']=[]
        self.blocked('native linux')
    def test_scope_cannot_omit_explicit_user_instruction(self):
        scope={'schema_version':'1.5-delivery-scope-1','authorization_source':'automatic_agent_preference',
            'native_platforms':{'required':['linux'],'deferred':{'win32':{'status':'DEFERRED_BY_USER',
                'user_instruction':'','execution_claimed':False}}}}
        self.install_delivery_scope(scope);self.blocked('explicit user instruction')
    def test_deferred_platform_cannot_be_marked_executed(self):
        scope={'schema_version':'1.5-delivery-scope-1','authorization_source':'explicit_user_instruction_in_active_conversation',
            'native_platforms':{'required':['linux'],'deferred':{'win32':{'status':'DEFERRED_BY_USER',
                'user_instruction':'SYNTHETIC TEST ONLY','execution_claimed':True}}}}
        self.install_delivery_scope(scope);self.blocked('cannot claim execution')
    def test_required_platforms_cannot_be_empty_or_untyped(self):
        for required in ([],[{}],['win32']):
            with self.subTest(required=required):
                scope={'schema_version':'1.5-delivery-scope-1','authorization_source':'explicit_user_instruction_in_active_conversation',
                    'native_platforms':{'required':required,'deferred':{}}}
                self.install_delivery_scope(scope);self.blocked('retain native Linux')
    def test_optional_native_report_still_needs_true_platform_identity(self):
        self.install_delivery_scope();item=self.record['native_runs'][1]
        item['environment']=self.update_json('env_win32.json',lambda r:r.update(native_platform_executed='linux'))
        self.blocked('operating-system/tool identity')
    def test_native_os_claim_needs_matching_environment(self):
        item=self.record['native_runs'][1]
        item['environment']=self.update_json('env_win32.json',lambda r:r.update(native_platform_executed='linux'))
        self.blocked('operating-system/tool identity')
    def test_native_audit_must_belong_to_the_actual_run(self):
        item=self.record['native_runs'][1]
        item['output_audit']=self.update_json('audit_win32.json',lambda r:r.update(run_report_sha256='0'*64))
        self.blocked('Actual native outputs have not been audited')
    def test_confirmed_p2_cannot_remain_open(self):
        self.record['release_record']=self.update_json('release.json',lambda r:r.update(defects=[{'id':'test-p2','status':'ACCEPTED_WITH_RATIONALE'}]))
        self.blocked('must be CLOSED')
    def test_changed_artifact_bytes_cannot_be_certified_by_old_hash(self):
        (self.root/'proof.txt').write_text('changed',encoding='utf-8');self.blocked('SHA-256 mismatch')
    def test_excluded_candidate_cannot_receive_final_credit(self):
        self.record['cases'][0]['final_selection']=False;self.blocked('not selected for final validation')
    def test_changed_native_source_cannot_keep_old_identity(self):
        c=self.record['cases'][0]
        c['source_reference']=self.update_json(c['source_reference']['path'],lambda r:r.update(source_pdf_sha256='f'*64))
        self.lock_reference(c['source_reference']);self.rebind_freeze()
        self.blocked('requires an explicit figure identity mapping')
    def test_source_mapping_evidence_must_be_frozen(self):
        c=self.record['cases'][0];self.frozen_inputs.pop(c['source_reference']['path']);self.rebind_freeze()
        self.blocked('Source evidence is not locked')
    def test_stale_source_resolution_is_rejected(self):
        self.record['cases'][0]['source_identity_resolution']['scientific_object_keys']=['P001/F99']
        self.blocked('resolution is absent or stale')
    def test_native_build_cannot_add_unselected_candidates(self):
        item=self.record['native_runs'][0]
        item['report']=self.update_json(item['report']['path'],lambda r:r['selected_case_ids'].append('V99'))
        item['output_audit']=self.update_json(item['output_audit']['path'],lambda r:r.update(run_report_sha256=item['report']['sha256']))
        for case in self.record['cases']:case['clean_build_record']=item['report']
        self.blocked('exactly the selected final cases')
    def test_registered_sidecar_supplement_source_is_recognized(self):
        extra='c'*64
        def change(r):
            r['confirmed_inventory']['total_items']=2
            r['items'].append({'item_id':'ST1','kind':'table','pdf_page_1based':2,'actual_view_event':'supplement-view'})
            r['visual_events'].append({'event_id':'supplement-view','pdf_page_1based':2,'source_pdf_sha256':extra,'actual_display_confirmed_by':'SYNTHETIC ONLY'})
            r['supplementary_reading']='supplementary_reading.json'
        updated=self.update_json('papers/P150/analysis.json',change);self.record['paper_analyses'][149].update(updated);self.lock_reference(updated)
        source_ref=self.update_json('research/full_paper_library/source_registry.json',lambda r:r['papers']['P150'].append({'pdf_sha256':extra,'pdf_pages':2}))
        self.record['paper_source_registry']=source_ref;self.lock_reference(source_ref);self.rebind_freeze()
        result=self.result();self.assertEqual(result['errors'],[]);self.assertEqual(result['fully_analyzed_distinct_papers'],150)
    def test_unregistered_supplement_event_cannot_whitelist_its_own_hash(self):
        def change(r):
            r['visual_events'][0]['source_pdf_sha256']='c'*64
        updated=self.update_json('papers/P150/analysis.json',change);self.record['paper_analyses'][149].update(updated);self.lock_reference(updated);self.rebind_freeze()
        self.blocked('Missing matching actual image-view record')
    def test_supplement_view_cannot_exceed_registered_page_count(self):
        def change(r):
            r['items'][0]['pdf_page_1based']=2;r['visual_events'][0]['pdf_page_1based']=2
        updated=self.update_json('papers/P150/analysis.json',change);self.record['paper_analyses'][149].update(updated);self.lock_reference(updated);self.rebind_freeze()
        self.blocked('Missing matching actual image-view record')
    def test_inline_unregistered_document_cannot_whitelist_unknown_source(self):
        def change(r):
            r['visual_events'][0]['source_pdf_sha256']='d'*64
            r['unregistered_document']={'pdf_sha256':'d'*64,'pdf_pages':1}
        updated=self.update_json('papers/P150/analysis.json',change);self.record['paper_analyses'][149].update(updated);self.lock_reference(updated);self.rebind_freeze()
        self.blocked('Missing matching actual image-view record')

class PathsAndInputLock(unittest.TestCase):
    def test_portable_path_aliases_do_not_bypass_identity(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            for value in ['C:'+chr(47)+'x','C:x',chr(92)*2+'server\\share','../x','x/../a','a//b','./x']:
                with self.subTest(value=value),self.assertRaises(ValueError):gate.safe_path(root,value)
    def test_new_or_changed_rule_requires_new_epoch(self):
        record={'schema_version':workflow_freeze.SCHEMA,'status':'FROZEN_FOR_VALIDATION','epoch_id':'TEST',
                'frozen_at_utc':'2026-01-01T00:00:00+00:00','case_ids':['M01'],
                'inputs':{'handbook/rule.md':{'sha256':'a','bytes':1},'language_guidance/README.md':{'sha256':'sample','bytes':1}}}
        changed=copy.deepcopy(record['inputs']);changed['handbook/rule.md']['sha256']='b';changed['handbook/new.md']={'sha256':'c','bytes':1}
        with mock.patch.object(workflow_freeze,'collect_inputs',return_value=(changed,['M01'])):
            r=workflow_freeze.verify(Path('.'),record)
        self.assertEqual(r['status'],'BLOCKED');self.assertTrue(any('changed' in x for x in r['errors']));self.assertTrue(any('added' in x for x in r['errors']))

if __name__=='__main__':unittest.main(verbosity=2)
