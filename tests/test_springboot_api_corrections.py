"""Minimum offline edits; known failures remain visible, historical data frozen."""
import importlib.util,json,sys,unittest,tempfile,subprocess
from unittest.mock import patch
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tests'))
spec=importlib.util.spec_from_file_location('corrections',ROOT/'scripts/springboot_api_corrections.py')
fix=importlib.util.module_from_spec(spec);spec.loader.exec_module(fix)
from test_springboot_crosscheck import grade
from historical_grounding import load as load_historical_grounding

class ApiCorrectionsTest(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.old=fix.original();cls.data,cls.changes=fix.plan(cls.old);cls.docs=fix.review.audit.load_docs()
  cls.historical_grounding=staticmethod(load_historical_grounding())
 def test_exact_patch_frozen_730_and_no_question_answer_protocol_or_model_edits(self):
  self.assertEqual(len(self.changes),19)
  for sid,s in self.data.items():
   # This test verifies the previous correction round, not later revisions.
   frozen=subprocess.check_output(['git','show',f'730682ac4cf72922a4b19da74965c7058df75404:{(fix.DATA/f"{sid}.json").relative_to(ROOT)}'],cwd=ROOT)
   self.assertEqual(s,json.loads(frozen))
   self.assertEqual({k:v for k,v in s.items()if k!='turns'},{k:v for k,v in self.old[sid].items()if k!='turns'})
   self.assertEqual(s['status'],'draft')
   for t,b in zip(s['turns'],self.old[sid]['turns']):
    for k in ['question','standalone_question','answer','asks','key_entities','depends_on','evidence_pages','turn_type','changes','affects','source_turn','recall_distance']:
     self.assertEqual(t[k],b[k],(sid,t['turn'],k))
 def test_original_validators_and_known_remaining_errors_are_not_relaxed(self):
  old=[e for s in self.old.values()for e in self.historical_grounding(s,self.docs)]
  new=[e for s in self.data.values()for e in self.historical_grounding(s,self.docs)]
  self.assertEqual((len(old),len(new)),(9,8))
  self.assertEqual(new,[e for e in old if not e.startswith('sb_api_v3_12 턴 6: 인용문이')])
  self.assertFalse([e for s in self.data.values()for e in fix.validate_scenario_v2(s)])
 def test_all_modified_evidence_is_verbatim_and_fact_count_respects_cap(self):
  for c in self.changes:
   t=c['after'];self.assertLessEqual(len(t['key_facts']),3)
   for e in t['evidence']:
    if 'page'in e:self.assertIsNotNone(self.docs.locate(e['page'],e['quote']))
  t=self.data['sb_api_v3_12']['turns'][6]
  self.assertTrue(any('Application`\\-annotated'in e['quote']for e in t['evidence']))
 def test_six_masked_setup_values_are_separated_from_document_properties(self):
  cases=[(4,10,'static-path-pattern'),(8,1,'static-path-pattern'),(8,4,'static-path-pattern'),(11,10,'profiles.active'),(15,1,'server.port'),(15,4,'apiversion.use.header')]
  for n,k,prop in cases:
   t=self.data[f'sb_api_v3_{n:02}']['turns'][k]
   self.assertIn('setup',t['fact_meta'][0]['tags']);self.assertNotIn(prop,t['key_facts'][0])
   indices=[i for i,(f,m)in enumerate(zip(t['key_facts'],t['fact_meta']))if prop in f and m['source']=='doc'and'setup'not in m['tags']]
   self.assertEqual(len(indices),1)
   flags=[True]*len(t['key_facts']);flags[indices[0]]=False
   scored,_=grade(t,flags);self.assertLess(scored['answer_accuracy'],1)
 def test_counts_and_per_fact_setup_grading_for_all_382_turns(self):
  turns=[t for s in self.data.values()for t in s['turns']]
  self.assertEqual(len(turns),382);self.assertEqual(sum(len(t['key_facts'])for t in turns),841)
  self.assertEqual(sum('setup'in m['tags']for t in turns for m in t['fact_meta']),105)
  for t in turns:
   for correct in [True,False]:
    result,_=grade(t,[correct]*len(t['key_facts']));self.assertEqual(result['answer_accuracy'],float(correct))
 def test_each_bundle_page_attached_once_and_no_human_verdicts(self):
  for s in self.data.values():
   pages=[p for t in s['turns']for p in t['evidence_pages']]
   self.assertEqual(len(pages),len(set(pages)));self.assertEqual(set(pages),set(s['bundle']))
   self.assertTrue(all(len(t['evidence_pages'])<=2 for t in s['turns']))
  for name in ['grounding_cases.json','human_review.json']:
   for row in json.loads((fix.OUT/name).read_text()):self.assertIsNone(row['human_verdict'])

 def test_only_explicitly_documented_alternative_added_no_user_only_support(self):
  alternatives=[(s['scenario_id'],t,e) for s in self.data.values()for t in s['turns']for m in t['fact_meta']for e in m['accept_alternatives']]
  self.assertEqual(len(alternatives),1)
  sid,t,alt=alternatives[0];self.assertEqual((sid,t['turn']),('sb_api_v3_03',0))
  self.assertIn('Formatter beans',alt)
  self.assertTrue(all('page'in e and self.docs.locate(e['page'],e['quote'])for e in t['alt_evidence']))
  self.assertNotIn('addFormatters',t['question'])

 def test_report_refresh_refuses_human_verdict_overwrite(self):
  with tempfile.TemporaryDirectory() as tmp,patch.object(fix,'OUT',Path(tmp)):
   (Path(tmp)/'human_review.json').write_text(json.dumps([{'human_verdict':'OK'}]))
   with self.assertRaisesRegex(ValueError,'human review work'):fix.guard_reports()

if __name__=='__main__':unittest.main()
