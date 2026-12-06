import gzip,json,socket,sys,unittest
from pathlib import Path
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
import wikivoyage_results as w
class FormalAnalysisTest(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.rows=[json.loads(x) for x in gzip.decompress((ROOT/'docs/analysis/wikivoyage-experiment/trial_metrics.jsonl.gz').read_bytes()).splitlines()]
 def test_full_matrix_and_no_false_human_review_claim(self):
  self.assertEqual(w.audit_rows(self.rows)['unique'],7600)
  self.assertEqual(w.experiment.validate_inputs()['human_reviewed_turns'],0)
 def test_partial_results_are_rejected(self):
  with self.assertRaisesRegex(ValueError,'incomplete'):w.audit_rows(self.rows[:-1])
 def test_duplicate_results_are_rejected(self):
  with self.assertRaisesRegex(ValueError,'duplicates'):w.audit_rows(self.rows+[self.rows[0]])
 def test_wrong_sample_is_rejected(self):
  rows=[dict(self.rows[0],sample_idx=99)]+self.rows[1:]
  with self.assertRaisesRegex(ValueError,'unexpected'):w.audit_rows(rows)
 def test_output_already_includes_reasoning(self):
  self.assertEqual(w.token_total([dict(prompt_tokens=100,completion_tokens=20,reasoning_tokens=15,compress_llm_prompt_tokens=30,compress_llm_completion_tokens=10,compress_llm_reasoning_tokens=5)]),160)
 def test_changed_model_is_rejected(self):
  with patch.object(w,'audit_rows',return_value={}),self.assertRaisesRegex(ValueError,'unfrozen'):
   w.build([],dict(n_trials=0,config=dict(replay=dict(model='different'))))
 def test_published_results_cover_all_candidates_and_match_numeric_trials(self):
  r=json.loads((ROOT/'docs/analysis/wikivoyage-experiment/final_analysis.json').read_text())
  self.assertEqual(set(r['metrics']),set(w.experiment.CONDITIONS))
  for label,m in r['metrics'].items():
   group=[x for x in self.rows if x['compressor']==m['compressor']]
   self.assertEqual(len(group),760)
   self.assertAlmostEqual(m['accuracy'],sum(x['answer_accuracy'] for x in group)/760)
   self.assertEqual(m['overflow_rows'],sum(bool(x.get('overflow')) for x in group))
 def test_all_five_baselines_preserve_ten_conditions_and_gov_archive_audit(self):
  r=json.loads((ROOT/'docs/analysis/wikivoyage-experiment/domain_baselines.json').read_text())['domains']
  self.assertEqual(set(r),{'FastAPI','GOV.UK','DuckDB','Kafka','Spring Boot'})
  for domain in r.values():self.assertEqual(set(domain['metrics']),set(w.experiment.CONDITIONS))
  a=r['GOV.UK']['archive_audit'];self.assertEqual((a['unique'],a['missing'],a['unexpected']),(7640,0,0))
if __name__=='__main__':unittest.main()
