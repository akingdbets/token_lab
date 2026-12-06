from pathlib import Path
import sys
import unittest
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
import wikivoyage_eval as w
from wikivoyage_markdown import read_audit,AUDIT

class FormalSelectionTest(unittest.TestCase):
    def test_preregistered_size_regions_and_original_coverage(self):
        plan=w.read_json(w.PUBLIC/'pre_registration.json');bundles=w.read_json(w.BUNDLES)
        self.assertEqual(len(bundles),20)
        self.assertEqual(set(plan['region_scenarios'].values()),{4})
        self.assertEqual(len(plan['source_coverage']),48)
        self.assertEqual(plan['unique_pages'],160)
        self.assertTrue(all(len(b['pages'])==8 and b['multi_section_pages']>=2 for b in bundles.values()))
        self.assertEqual(w.digest(w.BUNDLES.read_bytes()),plan['bundles_sha256'])

    def test_no_unresolved_template_ancestors_or_quality_rejections(self):
        for b in w.read_json(w.BUNDLES).values():
            for doc in b['pages']:
                a=read_audit(AUDIT/(doc.split('/')[0]+'.json.gz'))
                p=next(p for p in a['pages'] if p['doc_id']==doc)
                self.assertTrue(p['eligible'])
                self.assertTrue(800<=p['tokens']<=2600)
                unsafe=[t for t in a['templates'] if t['disposition']=='unexpanded_preserved']
                self.assertFalse(any(t['start']<m['source_end'] and m['source_start']<t['end'] for t in unsafe for m in p['mappings']))

    def test_existing_prompt_rules_are_unchanged(self):
        base=(ROOT/'src/prompts/mt_scenario_gen_v3.md').read_text()
        variant=(ROOT/'src/prompts/mt_scenario_gen_v3_wikivoyage.md').read_text().split('\n',1)[1]
        expected=base.replace('a developer builds something with FastAPI','a traveller plans a trip using Wikivoyage').replace('Avoid general FastAPI/HTTP knowledge (what 404 means, that Depends injects dependencies).','Avoid general travel knowledge (famous landmarks, that passports are used for international travel).')
        self.assertEqual(variant,expected)

    def test_no_claim_of_human_review_or_performance_selection(self):
        plan=w.read_json(w.PUBLIC/'pre_registration.json')
        self.assertEqual(plan['human_review_status'],'not_performed')
        self.assertFalse(plan['pilot_performance_experiment'])

class FormalDatasetTest(unittest.TestCase):
    def test_all_twenty_scenarios_pass_frozen_and_provenance_checks(self):
        result=w.validate_dataset()
        self.assertEqual((result['scenarios'],result['turns']),(20,380))
        self.assertEqual(result['schema_errors'],0)
        self.assertEqual(result['grounding_errors'],0)
        expected={'new','followup','recall','update','same_doc_new_topic','synthesis'}
        self.assertTrue(all(set(r['types'])==expected for r in result['reports']))

    def test_closed_book_is_complete_without_score_selection(self):
        summary=w.read_json(w.PUBLIC/'closed_book_summary.json')
        self.assertEqual(summary['checks'],760)
        self.assertEqual(summary['excluded_by_score'],0)
        for sid in w.read_json(w.BUNDLES):
            s=w.read_json(w.OUT/(sid+'.json'))
            self.assertEqual(s['status'],'draft')
            for t in s['turns']:
                self.assertIn('closed_book_knowledge',t)
                self.assertIn('closed_book_grounded',t)
                self.assertEqual(t['closed_book_knowledge']['knowledge_prompt'],['closed_book','Wikivoyage'])

    def test_review_sheet_does_not_fabricate_human_approval(self):
        import csv
        path=ROOT/'docs/review/wikivoyage_multiturn_v2_review.csv'
        with path.open() as f:rows=list(csv.DictReader(f))
        self.assertEqual(len(rows),380)
        self.assertTrue(all(not r['reviewer'] and not r['verdict'] for r in rows))

    def test_schema_repairs_are_bounded_and_questions_unique(self):
        results=w.read_json(w.PUBLIC/'generation_checks.json')
        self.assertEqual(len(results),20)
        self.assertTrue(all(1<=len(r['attempts'])<=2 for r in results))
        self.assertTrue(all(not r['validate_errors'] and not r['grounding_errors'] for r in results))
        self.assertEqual(w.read_json(w.PUBLIC/'independence.json')['duplicate_question_occurrences'],0)
