"""SYNTHETIC schema-only end-to-end assembly tests, not actual figure reviews.

Temporary fake files and explicit TEST_ONLY observation strings exercise record
transport and refusal of incomplete reviews. No test fixture enters delivery.
"""
from pathlib import Path
from unittest import mock
import copy,json,sys,unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
sys.path.insert(0,str(Path(__file__).resolve().parent))
import assemble_frozen_benchmark as assembly
import source_figure_identity as identity
import test_frozen_benchmark_integrity as fixtures
from release_gate import DIMENSIONS,ALL_SCALES,REQUIRED_KINDS

NOTICE='SYNTHETIC_TEST_ONLY: metadata transport, no actual reading or visual judgment.'


class ReviewAssembly(unittest.TestCase):
    def setUp(self):
        self.fixture=fixtures.EvidenceChain('test_consistent_technical_fixture');self.fixture.setUp()
        self.addCleanup(self.fixture.doCleanups)
        # Exercise the real release validator as well as the real frozen gate;
        # only the physical source-tree freeze is mocked for temporary fixtures.
        self.fixture.release_patch.stop()
        patch=mock.patch.object(assembly,'verify_freeze',return_value={'status':'INPUT_LOCK_PASS','errors':[]})
        patch.start();self.addCleanup(patch.stop)
        f=self.fixture;self.root=f.root;base='research/full_paper_library';scopes={};audit=[]
        for old in f.record['paper_analyses']:
            report=assembly.read(self.root/old['path']);pid=report['paper_id'];old_dir=(self.root/old['path']).parent
            md=f.write(f'{base}/papers/{pid}/analysis.md',(old_dir/'analysis.md').read_text())
            ref=f.write(f'{base}/papers/{pid}/analysis.json',report);f.lock_reference(md);f.lock_reference(ref)
            scopes[pid]={'strict_core_eligible':True,'material_status':'NO_SEPARATE_FORMAL_MATERIAL',
                'basis':NOTICE,'analysis_record_sha256':ref['sha256']}
            audit.append({'paper_id':pid,'strict_core_eligible':True})
        f.write(base+'/formal_material_scope.json',{'papers':scopes})
        f.write(base+'/STRICT_COMPLETENESS_AUDIT.json',{'strict_core_verified':150,'failures':[],'papers':audit,'notice':NOTICE})
        f.write(base+'/catalogue.json',assembly.read(self.root/f.record['paper_catalogue']['path']))
        f.write('AUTHOR_CLAIM_FIDELITY.md',NOTICE)
        f.write('sources/data.json',{'notice':NOTICE,'values':[1,2]})
        f.write('sources/asset_trace.json',{'notice':NOTICE,'assets':[]})
        rows=[];registry=[]
        old_release=assembly.read(self.root/'release.json')
        originals={a['figure_id']:a for a in old_release['final_artifacts']}
        for case in f.record['cases']:
            cid=case['case_id'];pid=case['paper_id'];path=f'{base}/papers/{pid}/analysis.json'
            resolved=identity.resolve(self.root,path,case['paper_source_pdf_sha256'],'1')
            for ref in resolved['source_reading_records']:f.lock_reference(ref)
            registry.append({**copy.deepcopy(case),'canonical_paper_reading_record_path':path,
                'source_item_ids':['F1'],'source_identity_resolution':resolved})
            arts=[originals[cid]]
            for kind in sorted(REQUIRED_KINDS-{'publication_export'}):
                ref=f.write(f'qa/assembly_fixture/artifacts/{cid}_{kind}.txt',NOTICE+' '+cid+' '+kind)
                arts.append({**ref,'figure_id':cid,'version_id':'final-v1','kind':kind})
            comp={k:v for k,v in case['comparison'].items() if k not in ('review_id','dimensions')}
            rows.append({'case_id':cid,'family':case['family'],'version_id':'final-v1','final_artifacts':arts,
                'artifacts_frozen_at_utc':'2026-01-01T00:02:01+00:00','comparison':comp})
        registry_ref=f.write('examples/real_paper_reproductions/CASE_REGISTRY.json',{'cases':registry})
        f.lock_reference(registry_ref)
        self.reviews=[]
        for number in (1,2,3):
            r=assembly.read(self.root/f'reviews/R{number}.json')
            r.update(schema_version=2,reviewer_id='SYNTHETIC_REVIEWER',role='SYNTHETIC_ONLY',fresh_context=True,
                uninvolved_in_creation=True,evidence_note=NOTICE,actual_viewing={'images_seen':True},
                figure_ids=[row['case_id'] for row in rows],findings=[],viewed_artifacts=[a for row in rows for a in row['final_artifacts']])
            for fc in r['figure_checks']:
                fc.update(started_at=r['started_at'],completed_at=r['completed_at'],
                    checks={dim:{'status':'PASS','visible_basis':NOTICE,'evidence_paths':['proof.txt']} for dim in DIMENSIONS},
                    scales_checked=sorted(ALL_SCALES),scale_assessment={s:{'checked':True,'visible_basis':NOTICE} for s in ALL_SCALES},
                    actual_size_method=NOTICE,reader_restatement_without_caption=NOTICE,reader_restatement_with_caption=NOTICE,evidence_note=NOTICE)
                fc['original_comparison']['review_id']=r['review_id']
            f.write(f'reviews/R{number}.json',r);self.reviews.append(self.root/f'reviews/R{number}.json')
        f.record['native_runs']=f.record['native_runs'][:1]
        f.install_delivery_scope()
        f.update_json('run_linux.json',lambda r:r.update(platform=NOTICE,python=NOTICE,engine=NOTICE,runner_sha256='a'*64))
        f.rebind_freeze()
        self.packet={'status':'REVIEW_MATERIALS_READY_NO_JUDGMENT','development_only':False,'workflow_epoch':f.record['epoch_id'],
            'workflow_freeze':f.record['workflow_freeze'],'run_report':f.record['native_runs'][0]['report'],
            'native_output_audit':f.record['native_runs'][0]['output_audit'],'case_registry':registry_ref,
            'case_selection':f.record['case_selection'],'selected_case_ids':[row['case_id'] for row in rows],'cases':rows,
            'notice':NOTICE}
        self.packet_path=self.root/'qa/assembly_fixture/PACKET.json';assembly.write(self.packet_path,self.packet)
    def test_complete_synthetic_chain_transports_judgments_and_passes_both_record_gates(self):
        output=self.root/'qa/assembled'
        result=assembly.assemble(self.root,self.packet_path,self.reviews,output)
        self.assertEqual(result['errors'],[]);self.assertEqual(result['eligible_count'],100)
        self.assertEqual(assembly.read(output/'RELEASE_GATE_RESULT.json')['errors'],[])
        release=assembly.read(output/'RELEASE_RECORD.json')
        original=assembly.read(self.reviews[2])['figure_checks'][0]
        self.assertEqual(release['quality_checks'][0]['checks'],original['checks'])
        self.assertFalse(assembly.read(output/'ASSEMBLY_RECEIPT.json')['new_review_judgments_generated'])
    def reject(self,mutator,fragment):
        p=self.reviews[0];r=assembly.read(p);mutator(r);assembly.write(p,r)
        with self.assertRaisesRegex(ValueError,fragment):assembly.complete_reviews(self.root,self.reviews,self.packet)
    def test_empty_review_is_not_upgraded(self):
        self.reject(lambda r:r.update(result='PENDING'),'pending or blocked')
    def test_available_caption_is_not_inferred_to_have_been_read(self):
        self.reject(lambda r:r.update(viewed_artifacts=[a for a in r['viewed_artifacts'] if not(a['figure_id']=='M01' and a['kind']=='caption')]),'six exact final artifacts')
    def test_missing_visible_basis_cannot_be_filled_from_another_round(self):
        self.reject(lambda r:r['figure_checks'][0]['original_comparison']['dimensions']['typography'].update(visible_basis=''),'Missing actual original-comparison')
    def test_blind_restatement_is_mandatory(self):
        self.reject(lambda r:r['figure_checks'][0].update(reader_restatement_without_caption=''),'reader_restatement_without_caption')
    def test_actual_scale_observation_cannot_be_auto_filled(self):
        self.reject(lambda r:r['figure_checks'][0]['scale_assessment']['detail'].update(checked=None),'Scale observations are incomplete')
    def test_development_packet_never_gets_final_assembly(self):
        packet=copy.deepcopy(self.packet);packet['development_only']=True;assembly.write(self.packet_path,packet)
        with self.assertRaisesRegex(ValueError,'development packet'):
            assembly.assemble(self.root,self.packet_path,self.reviews,self.root/'qa/assembled')


if __name__=='__main__':unittest.main(verbosity=2)
