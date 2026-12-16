"""Synthetic identity tests. No fixture is a paper reading or figure approval."""
from pathlib import Path
import copy,hashlib,json,sys,tempfile,unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import source_figure_identity as identity
from case_selection import validate_selection,SCHEMA as SELECTION_SCHEMA


class PinnedSourceIdentity(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(prefix='source identity synthetic ')
        self.addCleanup(self.tmp.cleanup);self.root=Path(self.tmp.name)
        self.main_sha='a'*64;self.old_sha='b'*64
        self.primary=self.record('analysis.json','analysis.md',self.main_sha,['F7','F10','S5'])
    def write(self,name,value):
        path=self.root/'papers/P001'/name;path.parent.mkdir(parents=True,exist_ok=True)
        path.write_text(json.dumps(value,indent=2) if isinstance(value,dict) else value,encoding='utf-8')
        return path
    def record(self,name,md,sha,items):
        text=self.write(md,'SYNTHETIC READING FIXTURE ONLY '+name)
        record={'paper_id':'P001','status':'FULL_PAPER_ANALYZED','analysis_file':md,
            'analysis_sha256':identity.sha(text),'source':{'pdf_sha256':sha,'pdf_pages':1},
            'text_read_pages_1based':[1],
            'confirmed_inventory':{'total_items':len(items),'checked_against_full_text_and_pages':True},
            'items':[{'item_id':x,'kind':'figure','pdf_page_1based':1,'actual_view_event':'view-'+sha[0]} for x in items],
            'visual_events':[{'event_id':'view-'+sha[0],'source_pdf_sha256':sha,'pdf_page_1based':1,
                              'actual_display_confirmed_by':'SYNTHETIC TEST ONLY'}]}
        self.write(name,record);return record
    def mapping(self,target='F10',namespace='',analysis='analysis.json',event_sha=None):
        native={'event_id':'native-old-view','source_pdf_sha256':event_sha or self.old_sha,
                'pdf_page_1based':1,'actual_display_confirmed_by':'SYNTHETIC TEST ONLY'}
        data={'schema_version':identity.MAP_SCHEMA,'paper_id':'P001','basis':'SYNTHETIC version comparison',
            'analysis_sha256':self.primary['analysis_sha256'],
            'source_figure_mappings':[{'source_pdf_sha256':self.old_sha,'source_label':'F9',
                'pdf_page_1based':1,'canonical_item_ids':[target],'canonical_namespace':namespace,
                'analysis_json':analysis,'actual_view_event':'native-old-view',
                'identity_relation':'SYNTHETIC equivalence or version-specific identity'}],
            'visual_events':[native]}
        self.write('source_figure_identity_map.json',data);return data
    def resolve(self,digest=None,label='7'):
        return identity.resolve(self.root,'papers/P001/analysis.json',digest or self.main_sha,label)
    def test_exact_pdf_whole_figure_and_supplement_label(self):
        self.assertEqual(self.resolve()['scientific_object_keys'],['P001/F7'])
        self.assertEqual(self.resolve(label='S5')['canonical_item_ids'],['S5'])
    def test_matching_number_in_another_pdf_is_not_assumed_equivalent(self):
        with self.assertRaisesRegex(identity.SourceIdentityError,'explicit figure identity mapping'):
            self.resolve(self.old_sha,'7')
    def test_cross_version_renumbering_uses_actual_native_view(self):
        self.mapping();result=self.resolve(self.old_sha,'9')
        self.assertEqual(result['source_local_item_ids'],['F9'])
        self.assertEqual(result['canonical_item_ids'],['F10'])
        self.assertEqual(result['scientific_object_keys'],['P001/F10'])
        self.assertFalse(result['quality_approval'])
        self.assertEqual(result['public_paper_count_increment'],0)
    def test_native_view_for_another_pdf_is_rejected(self):
        self.mapping(event_sha='c'*64)
        with self.assertRaisesRegex(identity.SourceIdentityError,'matching actual source-page view'):
            self.resolve(self.old_sha,'9')
    def test_stale_analysis_binding_is_rejected(self):
        mapping=self.mapping();mapping['analysis_sha256']='f'*64
        self.write('source_figure_identity_map.json',mapping)
        with self.assertRaisesRegex(identity.SourceIdentityError,'current primary analysis'):
            self.resolve(self.old_sha,'9')
    def test_distinct_historical_figure_keeps_version_namespace(self):
        self.record('analysis_v1.json','analysis_v1.md',self.old_sha,['F7'])
        self.mapping(target='F7',namespace='arxiv_v1',analysis='analysis_v1.json')
        resolved=self.resolve(self.old_sha,'9')
        self.assertEqual(resolved['scientific_object_keys'],['P001/arxiv_v1/F7'])
        self.assertNotEqual(resolved['scientific_object_keys'],self.resolve()['scientific_object_keys'])
        self.assertTrue(resolved['source_reading_records'][0]['path'].endswith('analysis_v1.json'))
    def test_archived_record_cannot_silently_reuse_primary_namespace(self):
        self.record('analysis_v1.json','analysis_v1.md',self.old_sha,['F7'])
        self.mapping(target='F7',analysis='analysis_v1.json')
        with self.assertRaisesRegex(identity.SourceIdentityError,'explicit canonical namespace'):
            self.resolve(self.old_sha,'9')
    def test_incomplete_archive_or_wrong_analysis_file_cannot_pass(self):
        archived=self.record('analysis_v1.json','analysis_v1.md',self.old_sha,['F7'])
        self.mapping(target='F7',namespace='arxiv_v1',analysis='analysis_v1.json')
        archived['analysis_file']='analysis.md';self.write('analysis_v1.json',archived)
        with self.assertRaisesRegex(identity.SourceIdentityError,'analysis text hash mismatch'):
            self.resolve(self.old_sha,'9')
        archived['analysis_file']='analysis_v1.md';archived['text_read_pages_1based']=[]
        self.write('analysis_v1.json',archived)
        with self.assertRaisesRegex(identity.SourceIdentityError,'coverage is incomplete'):
            self.resolve(self.old_sha,'9')
    def test_tables_and_panels_do_not_become_whole_figures(self):
        for target in ('F7a','T1'):
            self.mapping(target=target)
            with self.subTest(target=target),self.assertRaisesRegex(identity.SourceIdentityError,'complete figures'):
                self.resolve(self.old_sha,'9')
        self.mapping(target='F7');self.primary['items'][0]['kind']='table';self.write('analysis.json',self.primary)
        with self.assertRaisesRegex(identity.SourceIdentityError,'complete figure is absent'):
            self.resolve(self.old_sha,'9')
    def test_ambiguous_mapping_and_repeated_group_are_rejected(self):
        mapping=self.mapping();mapping['source_figure_mappings'].append(copy.deepcopy(mapping['source_figure_mappings'][0]))
        self.write('source_figure_identity_map.json',mapping)
        with self.assertRaisesRegex(identity.SourceIdentityError,'Ambiguous'):
            self.resolve(self.old_sha,'9')
        mapping['source_figure_mappings'][1]['source_label']='F10';self.write('source_figure_identity_map.json',mapping)
        with self.assertRaisesRegex(identity.SourceIdentityError,'repeats one canonical'):
            self.resolve(self.old_sha,'9–10 (complete two-figure comparison)')


class FinalSelection(unittest.TestCase):
    def test_exclusion_is_explicit_and_cannot_be_credit_bearing(self):
        selection={'schema_version':SELECTION_SCHEMA,'status':'SELECTED_FOR_FINAL_VALIDATION',
            'basis':'SYNTHETIC TEST ONLY','selected_case_ids':['M01'],
            'excluded_candidates':[{'case_id':'V05','paper_id':'P109','final_selection':False,
                'maximum_benchmark_credit':0,'reason':'SYNTHETIC unavailable material'}]}
        validate_selection(selection,['M01','V05'])
        selection['excluded_candidates'][0]['maximum_benchmark_credit']=1
        with self.assertRaisesRegex(ValueError,'explicit zero credit'):validate_selection(selection,['M01','V05'])
    def test_every_candidate_is_reconciled_once(self):
        selection={'schema_version':SELECTION_SCHEMA,'status':'SELECTED_FOR_FINAL_VALIDATION',
            'basis':'SYNTHETIC TEST ONLY','selected_case_ids':['M01'],'excluded_candidates':[]}
        with self.assertRaisesRegex(ValueError,'complete registered candidate inventory'):
            validate_selection(selection,['M01','V05'])


if __name__=='__main__':unittest.main(verbosity=2)
