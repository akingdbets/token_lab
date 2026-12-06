"""Offline regressions for cross-review fixes; no judge/model calls."""
import importlib.util,json,sys,unittest,subprocess
from unittest.mock import patch
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tests'))
spec=importlib.util.spec_from_file_location('crossfix',ROOT/'scripts/springboot_api_crosscheck_fixes.py')
fix=importlib.util.module_from_spec(spec);spec.loader.exec_module(fix)
spec=importlib.util.spec_from_file_location('crossanalysis',ROOT/'scripts/analyze_springboot_api_crosscheck.py')
analysis=importlib.util.module_from_spec(spec);spec.loader.exec_module(analysis)
from test_springboot_crosscheck import grade
from historical_grounding import load as load_historical_grounding

class ApiCrosscheckFixesTest(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.old=fix.original();cls.docs=fix.review.audit.load_docs();cls.data,cls.changes=fix.plan(cls.old,cls.docs)
 def turn(self,n,k):return self.data[f'sb_api_v3_{n:02}']['turns'][k]
 def test_reproducible_frozen_393_patch_and_preserved_protocol(self):
  for sid,s in self.data.items():
   frozen=subprocess.check_output(['git','show',f'393cc3fc21d56f4430a406056713ab7a90867779:{(fix.DATA/f"{sid}.json").relative_to(ROOT)}'],cwd=ROOT)
   self.assertEqual(s,json.loads(frozen))
  self.assertEqual(len(self.changes),19)
  # Reproduce the original 8 errors with that round's exact validator.
  historical=load_historical_grounding()
  with patch.object(fix,'check_grounding_v2',historical):
   errors=fix.check_plan(self.old,self.data,self.changes,self.docs)
  self.assertEqual(len(errors),8)
  self.assertEqual(errors,[e for s in self.old.values()for e in historical(s,self.docs)])
 def test_every_turn_counts_and_unchanged_grader_contract(self):
  turns=[t for s in self.data.values()for t in s['turns']]
  self.assertEqual((len(self.data),len(turns)),(20,382))
  self.assertEqual(sum(len(t['key_facts'])for t in turns),854)
  self.assertEqual(sum('setup'in m['tags']for t in turns for m in t['fact_meta']),102)
  for t in turns:
   for correct in [True,False]:
    result,_=grade(t,[correct]*len(t['key_facts']));self.assertEqual(result['answer_accuracy'],float(correct))
 def test_distinct_property_facts_cannot_hide_behind_setup(self):
  t=self.turn(15,0)
  self.assertEqual([m['source']for m in t['fact_meta']],['doc']*3)
  self.assertTrue(all('setup'not in m['tags']for m in t['fact_meta']))
  self.assertIn('spring.mvc.apiversion.use.header',t['key_facts'][1])
  self.assertIn('spring.mvc.apiversion.default',t['key_facts'][2])
  for flags in [[True,False,True],[True,True,False]]:
   result,_=grade(t,flags);self.assertAlmostEqual(result['answer_accuracy'],2/3)
  t=self.turn(8,11)
  self.assertIn('spring.mvc.apiversion.use.header',t['key_facts'][0])
  self.assertIn('spring.mvc.apiversion.default=6.4.2',t['key_facts'][1])
  self.assertEqual(t['fact_meta'][0]['source'],'doc')
  self.assertEqual(t['fact_meta'][1]['source'],'user')
  self.assertTrue(all('setup'not in m['tags']for m in t['fact_meta']))
  for idx in [0,1]:
   flags=[True]*3;flags[idx]=False
   result,_=grade(t,flags);self.assertAlmostEqual(result['answer_accuracy'],2/3)
  t=self.turn(5,3)
  self.assertIn('@ConfigurationProperties',t['key_facts'][0])
  self.assertEqual(t['fact_meta'][0]['source'],'doc')
  self.assertNotIn('setup',t['fact_meta'][0]['tags'])
  t=self.turn(20,2)
  self.assertIn('spring.jdbc.template.max-rows',t['key_facts'][2])
  result,_=grade(t,[True,True,False]);self.assertEqual(result['answer_accuracy'],.5)
 def test_compound_facts_have_independent_partial_scores(self):
  for n,k in [(1,3),(2,14),(9,11),(10,0),(10,5),(13,11),(18,1),(18,7),(19,4)]:
   t=self.turn(n,k);main=[i for i,m in enumerate(t['fact_meta'])if'setup'not in m['tags']]
   self.assertEqual(len(main),2,(n,k))
   for idx in main:
    flags=[True]*len(t['key_facts']);flags[idx]=False
    result,_=grade(t,flags);self.assertEqual(result['answer_accuracy'],.5)
 def test_applied_user_state_and_actual_update_origin(self):
  t=self.turn(6,13)
  self.assertIn('--spring.config.additional-location=optional:file:/srv/harbor-overrides/',t['key_facts'][2])
  self.assertEqual(t['fact_meta'][2]['source'],'user');self.assertNotIn('setup',t['fact_meta'][2]['tags'])
  t=self.turn(12,11);self.assertEqual(t['depends_on'],[1,10]);self.assertEqual(t['recall_distance'],10)
  self.assertTrue(any(e.get('user_turn')==1 and'CEDAR-FAIL-83'in e['quote']for e in t['evidence']))
 def test_semantic_clue_removed_without_deleting_core_entities(self):
  t=self.turn(17,14);self.assertNotIn('SameSite',t['standalone_question'])
  self.assertEqual(t['key_entities'],self.old['sb_api_v3_17']['turns'][14]['key_entities'])
  for sid,s in self.data.items():
   for t,b in zip(s['turns'],self.old[sid]['turns']):
    if(sid,t['turn'])!=('sb_api_v3_17',14):self.assertEqual(t['standalone_question'],b['standalone_question'])
 def test_all_quotes_exact_and_alternatives_answer_requested_question(self):
  alternatives=[]
  for s in self.data.values():
   for t in s['turns']:
    for e in t['evidence']+t['alt_evidence']:
     if'page'in e:self.assertIsNotNone(analysis.exact_location(self.docs,e['page'],e['quote']))
    for i,m in enumerate(t['fact_meta']):
     if m['accept_alternatives']:
      alternatives.append((s['scenario_id'],t['turn'],i))
      self.assertTrue(any(e['fact_idx']==i and'page'in e for e in t['alt_evidence']))
  self.assertEqual(alternatives,[('sb_api_v3_03',0,2),('sb_api_v3_08',0,0)])
  self.assertFalse(any(m['accept_alternatives']for m in self.turn(8,13)['fact_meta']))
 def test_exact_location_does_not_use_import_line_for_xml_groupid(self):
  loc=analysis.exact_location(self.docs,'data/r2dbc.md','<groupId>io.r2dbc</groupId>')
  self.assertGreater(loc['line'],100)
  self.assertIn('<groupId>io.r2dbc</groupId>',self.docs.get('data/r2dbc.md').text.splitlines()[loc['line']-1])
 def test_issue_coverage_preservation_and_blank_human_verdicts(self):
  rows=json.loads((fix.OUT/'issue_resolutions.json').read_text())
  self.assertEqual(len(rows),74);self.assertEqual(len({r['issue_id']for r in rows}),74)
  self.assertEqual(sum(r['status']=='미해결'for r in rows),8)
  self.assertTrue(all(r['reason']and r['human_verdict']is None for r in rows))
  self.assertEqual(sum(len(r['legacy_grounding_ids'])for r in rows),8)
  for name in ['human_review.json','standalone_recheck.json','strict_h2_cases.json']:
   self.assertTrue(all(r['human_verdict']is None for r in json.loads((fix.OUT/name).read_text())))
  protected=json.loads((fix.OUT/'preservation.json').read_text())
  self.assertEqual(protected['raw_artifacts_checked'],264)
  self.assertFalse(protected['raw_artifact_mismatches']);self.assertFalse(protected['protected_file_mismatches'])

if __name__=='__main__':unittest.main()
