"""Frozen-corpus draft review; no network or human approval simulation."""
import copy
import importlib.util
from pathlib import Path
import unittest

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('final_review',ROOT/'scripts/springboot_final_review.py')
review=importlib.util.module_from_spec(spec);spec.loader.exec_module(review)


class FinalReviewTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report,cls.issues,cls.facts,cls.deps,cls.changes=review.build()

    def test_all_twenty_original_validators_and_exact_once_attachments(self):
        self.assertEqual((self.report['schema_errors'],self.report['grounding_errors']),(0,0))
        for row in self.report['attachments'].values():
            self.assertFalse(any(row.values()))
        self.assertTrue(self.report['all_draft'])
        self.assertTrue(self.report['derived_fields_consistent'])

    def test_only_twelve_attachment_dependency_and_derived_field_changed(self):
        self.assertEqual(len(self.changes),1)
        c=self.changes[0]
        self.assertEqual((c['scenario_id'],c['turn']),('sb_v2_20',12))
        self.assertEqual(set(c['changed_fields']),{'evidence_pages','depends_on','recall_distance'})
        self.assertEqual(c['after']['evidence_pages'],['deployment/buildpacks.md'])
        self.assertEqual(c['after']['depends_on'],[11])
        self.assertTrue(self.report['all_generation_and_scenario_metadata_preserved'])
        dep=next(d for d in self.deps if d['scenario_id']=='sb_v2_20' and d['turn']==12)
        self.assertTrue(dep['direct_dependency_evidence']['11'])
        self.assertIn('configuration/property-precedence.md',
            {e.get('page') for e in dep['direct_dependency_evidence']['11']})

    def test_attachment_check_detects_original_bug(self):
        s=copy.deepcopy(review.audit.read_data()['sb_v2_20'])
        s['turns'][12]=self.changes[0]['before']
        self.assertEqual(review.attachments(s)['duplicates'],{'configuration/property-precedence.md':2})

    def test_all_807_fact_records_have_located_or_reachable_evidence(self):
        self.assertEqual(len(self.facts),807)
        self.assertEqual(self.report['counts']['setup'],88)
        self.assertEqual(self.report['counts']['sources'],{'doc':613,'user':194})
        for f in self.facts:
            self.assertTrue(f['evidence'])
            self.assertIsNone(f['human_verdict'])
            for e in f['evidence']:
                self.assertTrue(e['location'] if 'page' in e else e['within_dependency_chain'])

    def test_existing_111_records_and_human_decisions_not_rewritten(self):
        self.assertEqual(len(self.issues),111)
        self.assertEqual(self.report['historical_after_mismatches'],[])
        self.assertEqual(self.report['issue_status_counts'],{'수정 완료':80,'미해결':1,'사람 판단 필요':30})
        self.assertTrue(all(i['human_verdict'] is None for i in self.issues))
        for uid in ['U-096','U-107','U-108']:
            self.assertEqual(next(i for i in self.issues if i['uid']==uid)['status'],'사람 판단 필요')

    def test_u008_is_real_semantic_blocker_not_false_approval(self):
        self.assertEqual(next(i for i in self.issues if i['uid']=='U-008')['status'],'미해결')
        self.assertTrue(any('same_doc_new_topic' in e for e in self.report['u008_candidate_errors']))
        self.assertFalse(self.report['human_review_completed'])
        self.assertEqual(self.report['external_model_calls'],0)

if __name__=='__main__':unittest.main()
