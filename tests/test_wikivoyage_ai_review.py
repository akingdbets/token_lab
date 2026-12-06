import copy,csv,gzip,io,json,socket,subprocess,sys,tarfile,tempfile,unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
import wikivoyage_ai_review as w

class FirstPassReviewTest(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  # The review certifies its historical PR85 tree, not unrelated later main changes.
  # Export that immutable tree; retain the strict guard (including mutation rejection).
  cls.frozen_tmp=tempfile.TemporaryDirectory()
  cls.addClassCleanup(cls.frozen_tmp.cleanup)
  cls.frozen_root=Path(cls.frozen_tmp.name)
  archive=subprocess.check_output(['git','archive',w.BASE],cwd=ROOT)
  with tarfile.open(fileobj=io.BytesIO(archive)) as tree:
   tree.extractall(cls.frozen_root,filter='data')
  gitdir=subprocess.check_output(['git','rev-parse','--absolute-git-dir'],cwd=ROOT).decode().strip()
  (cls.frozen_root/'.git').write_text('gitdir: '+gitdir+'\n')
  cls.report=w.read(ROOT/w.DEST)
  cls.review=w.Review()
  cls.rows=[json.loads(l) for l in gzip.decompress((ROOT/w.METRICS).read_bytes()).splitlines()]
 def test_rebuild_is_exact_offline_and_preserves_all_base_files(self):
  with patch.object(socket.socket,'connect',side_effect=AssertionError('network forbidden')):
   self.assertEqual(self.report,w.Review(self.frozen_root).build())
  self.assertEqual((ROOT/w.DEST.with_suffix('.md')).read_text(),w.markdown(self.report))
 def test_every_finding_links_to_exact_question_and_existing_evidence(self):
  ids=set();used=set()
  for f in self.report['findings']:
   t=self.review.turns[f['scenario_id'],f['turn']]
   self.assertEqual(f['question'],t['question']);self.assertEqual(f['key_facts'],t['key_facts'])
   self.assertEqual(f['pointer'],f"/turns/{t['turn']}")
   self.assertNotIn(f['finding_id'],ids);ids.add(f['finding_id'])
   for e in f['evidence']:self.assertIn(e['citation_id'],self.report['citations']);used.add(e['citation_id'])
  self.assertEqual(used,set(self.report['citations']))
  self.assertEqual(len(ids),208)
 def test_closed_book_membership_is_exact_not_a_score_filter_of_primary_data(self):
  actual={(f['scenario_id'],f['turn']) for f in self.report['findings'] if f['category']=='closed_book_knowledge_correct'}
  expected={k for k,t in self.review.turns.items() if t['closed_book_knowledge']['accuracy_main']==1.0}
  self.assertEqual(actual,expected);self.assertEqual(len(actual),105)
  grounded=[f for f in self.report['findings'] if f['category']=='closed_book_grounded_correct']
  self.assertEqual([(f['scenario_id'],f['turn']) for f in grounded],[('wikivoyage_v2_01',15)])
  self.assertEqual(len(self.rows),7600)
 def test_currency_prose_is_supported_but_not_silently_added_to_input(self):
  findings=[f for f in self.report['findings'] if f['category']=='currency_comparison']
  self.assertEqual({f['turn'] for f in findings},{7,16})
  for f in findings:
   self.assertEqual(f['judgment'],'needs_manual_confirmation')
   self.assertFalse(f['details']['confirmed_wrong_answer'])
   self.assertFalse(f['details']['currency_definition_in_bundle'])
   cites=[self.report['citations'][e['citation_id']] for e in f['evidence']]
   currency=next(c for c in cites if c.get('doc_id')=='48/part-012.md')
   self.assertIn('Fijian dollar',currency['quote']);self.assertEqual(currency['revision'],5446922)
   self.assertFalse(currency['unresolved_template_overlap'])
   self.assertTrue(any('Fiji dollars' in c['quote'] and c.get('doc_id')=='48/part-008.md' for c in cites))
 def test_update_scoring_really_excludes_current_setup_value(self):
  from multiturn.fact_tags import split_grade
  updates=[f for f in self.report['findings'] if f['category']=='update_current_value_setup']
  self.assertEqual(len(updates),40)
  for f in updates:
   t=self.review.turns[f['scenario_id'],f['turn']]
   for c in t['changes']:self.assertIn(c['to'],t['question'])
  t=self.review.turns['wikivoyage_v2_01',4]
  result=split_grade(t,SimpleNamespace(answer_accuracy=.5,satisfied_count=1,total_count=2,
      fact_results=[SimpleNamespace(satisfied=True),SimpleNamespace(satisfied=False)]))
  self.assertEqual((result['answer_accuracy'],result['setup_accuracy']),(0,1))
  self.assertEqual(self.report['supplementary']['update_trial_rows_setup_split_verified'],800)
 def test_recall_five_candidates_are_doc_only_and_other_55_are_mixed(self):
  fs=[f for f in self.report['findings'] if f['category']=='recall_fact_source']
  only={(f['scenario_id'],f['turn']) for f in fs if f['details']['document_only']}
  self.assertEqual(only,w.CANDIDATES)
  self.assertEqual(sum(f['judgment']=='user_setting_and_document_recall' for f in fs),55)
 def test_supplementary_subset_is_paired_and_uses_same_accuracy_estimator(self):
  excluded={k for k,t in self.review.turns.items() if t['closed_book_knowledge']['accuracy_main']==1.0}
  subsets=[]
  for label,comp in [('N','none'),('R25','per_message(rule)>query_select_hybrid(r=0.25)'),('H50','query_select_hybrid(r=0.5)')]:
   rows=[r for r in self.rows if r['compressor']==comp and (r['scenario_id'],r['turn']) not in excluded]
   subsets.append({(r['scenario_id'],r['turn'],r['sample_idx']) for r in rows})
   m=self.report['supplementary']['metrics'][label]
   self.assertEqual(len(rows),550);self.assertAlmostEqual(m['retained_accuracy'],sum(r['answer_accuracy'] for r in rows)/550)
  self.assertEqual(subsets[0],subsets[1]);self.assertEqual(subsets[1],subsets[2])
  self.assertTrue(self.report['supplementary']['post_hoc'])
  self.assertFalse(self.report['supplementary']['primary_results_overwritten'])
  self.assertAlmostEqual(self.report['supplementary']['metrics']['R25']['retained_retention_pct'],98.08346213292117)
 def test_wrong_quote_and_wrong_original_source_hash_are_rejected(self):
  r=w.Review()
  with self.assertRaisesRegex(ValueError,'quotation not found'):
   r.citation('wikivoyage_v2_19',7,dict(page='48/part-008.md',quote='NONEXISTENT VERIFIED QUOTE'))
  source=copy.deepcopy(r.source('48'));source['source_record']['sha256']='0'*64
  with patch.object(r,'source',return_value=source),self.assertRaisesRegex(ValueError,'original source SHA mismatch'):
   r.citation('wikivoyage_v2_19',7,self.review.turns['wikivoyage_v2_19',7]['evidence'][0])
 def test_changed_original_result_is_rejected_without_touching_actual_files(self):
  original=Path.read_bytes
  def tamper(path):return original(path)+(b' ' if path==self.frozen_root/w.METRICS else b'')
  with patch.object(Path,'read_bytes',new=tamper),self.assertRaisesRegex(ValueError,'frozen file changed'):
   w.frozen_snapshot(self.frozen_root)
 def test_no_ai_annotation_claims_human_review(self):
  self.assertEqual(self.report['human_reviewed_turns'],0)
  self.assertTrue(all(f['human_review']=='not_performed' for f in self.report['findings']))
  with (ROOT/'docs/review/wikivoyage_multiturn_v2_review.csv').open(encoding='utf-8-sig',newline='') as f:rows=list(csv.DictReader(f))
  self.assertEqual(len(rows),380);self.assertTrue(all(not r['verdict'] and not r['reviewer'] for r in rows))
if __name__=='__main__':unittest.main()
