"""Frozen baseline failures and corrected real data; no model or network calls."""
import json,sys,subprocess,unittest
from pathlib import Path
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from config import CFG
from corpus import load_corpus
from multiturn.scenario_v2 import validate_scenario_v2,check_grounding_v2,section_of,leak_entities
DATA=ROOT/'data/evalsets/springboot-multiturn-v2'
class GroundingFixesTest(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  with patch.object(CFG,'openwiki_dir',ROOT/'data/openwiki/springboot-en'),patch('corpus.count_tokens',lambda _:0):cls.corpus=load_corpus()
  cls.scenarios=[json.loads(p.read_text()) for p in sorted(DATA.glob('*.json'))]
  # Scope the original five-edit audit to its frozen correction commit; current data is checked above.
  cls.frozen=[json.loads(subprocess.check_output(['git','show',f'4b7ffbf:data/evalsets/springboot-multiturn-v2/{p.name}'],cwd=ROOT,text=True)) for p in sorted(DATA.glob('*.json'))]
 def test_all_twenty_pass_unchanged_validators(self):
  self.assertEqual(len(self.scenarios),20);self.assertEqual(sum(len(s['turns']) for s in self.scenarios),381)
  for s in self.scenarios:
   with self.subTest(s=s['scenario_id']):
    self.assertEqual(validate_scenario_v2(s),[]);self.assertEqual(check_grounding_v2(s,self.corpus),[]);self.assertEqual(s['status'],'draft')
 def test_baseline_five_failures_are_reproducible(self):
  for sid in ['04','07','09','18','19']:
   blob=subprocess.check_output(['git','show',f'351041b:data/evalsets/springboot-multiturn-v2/sb_v2_{sid}.json'],cwd=ROOT,text=True)
   self.assertEqual(len(check_grounding_v2(json.loads(blob),self.corpus)),1)
 def test_only_audited_turns_changed_and_project_updates_preserved(self):
  allowed={'04':15,'07':8,'09':0,'18':14,'19':4}
  for s in self.frozen:
   old=json.loads(subprocess.check_output(['git','show',f'351041b:data/evalsets/springboot-multiturn-v2/{s["scenario_id"]}.json'],cwd=ROOT,text=True))
   for key in set(s)-{'turns'}:self.assertEqual(s[key],old[key])
   for t,o in zip(s['turns'],old['turns']):
    if t==o:continue
    self.assertEqual(t['turn'],allowed[s['scenario_id'][-2:]])
    for key in ['evidence_pages','turn_type','fact_meta','changes','affects']:self.assertEqual(t[key],o[key])
    self.assertEqual(len(t['key_facts']),len(o['key_facts']))
    for e in o['evidence']:
     if 'user_turn' in e:self.assertIn(e,t['evidence'])
 def test_fixed_dependency_is_real_prior_json_attachment(self):
  s=next(s for s in self.scenarios if s['scenario_id']=='sb_v2_18');t=s['turns'][14]
  self.assertEqual(t['source_turn'],0);self.assertEqual(t['depends_on'],[0]);self.assertIn('configuration/json.md',s['turns'][0]['evidence_pages'])
  text=self.corpus.get('configuration/json.md').text
  self.assertEqual({section_of(text,e['quote']) for e in t['evidence']},{'Jackson 2'})
  self.assertFalse(any(14 in u['depends_on'] for u in s['turns'][15:]))
 def test_no_new_standalone_answer_leaks(self):
  for s in self.scenarios:
   for t in s['turns']:self.assertEqual(leak_entities(t),[])
 def test_existing_target_questions_and_following_synthesis_unchanged(self):
  for sid,turns in [('09',[7,18]),('19',[7,16,18])]:
   s=next(s for s in self.scenarios if s['scenario_id']=='sb_v2_'+sid)
   old=json.loads(subprocess.check_output(['git','show',f'351041b:data/evalsets/springboot-multiturn-v2/sb_v2_{sid}.json'],cwd=ROOT,text=True))
   for k in turns:self.assertEqual(s['turns'][k],old['turns'][k])
if __name__=='__main__':unittest.main()
