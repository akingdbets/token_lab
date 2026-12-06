"""Current data, structural witnesses, unchanged FastAPI, frozen provenance."""
import collections,copy,importlib.util,json,sys,unittest
from pathlib import Path
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tests'))
spec=importlib.util.spec_from_file_location('resolve',ROOT/'scripts/resolve_springboot_api_grounding.py')
fix=importlib.util.module_from_spec(spec);spec.loader.exec_module(fix)
from historical_grounding import load as historical_grounding
from multiturn.scenario_v2 import chain_turns,section_of
from multiturn.scenario import grounding_pages
from multiturn.yaml_grounding import yaml_has_dotted_property
from test_springboot_crosscheck import grade

class GroundingResolutionTest(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.old=fix.baseline();cls.data=fix.plan(cls.old);cls.docs=fix.prior.review.audit.load_docs()
 def test_all_current_scenarios_match_plan_and_pass(self):
  for sid,s in self.data.items():self.assertEqual(s,json.loads((fix.DATA/f'{sid}.json').read_text()))
  fix.check(self.data,self.docs)
  self.assertEqual(len(self.data),20)
  turns=[t for s in self.data.values()for t in s['turns']]
  self.assertEqual(len(turns),382);self.assertEqual(sum(len(t['key_facts'])for t in turns),859)
  self.assertEqual(sum('setup'in m['tags']for t in turns for m in t['fact_meta']),102)
 def test_exact_eight_baseline_errors_fixed_not_filtered(self):
  old_check=historical_grounding()
  self.assertEqual(sum(len(old_check(s,self.docs))for s in self.old.values()),8)
  self.assertEqual(sum(len(fix.check_grounding_v2(s,self.docs))for s in self.old.values()),4)
  self.assertEqual(sum(len(fix.check_grounding_v2(s,self.docs))for s in self.data.values()),0)
 def test_yaml_entities_kept_and_complete_paths_proven(self):
  for n,k,entity,page in [(3,3,'spring.mvc.contentnegotiation.parameter-name','web/content-negotiation.md'),(8,2,'spring.web.resources.chain.strategy.fixed.version','web/static-content.md'),(8,5,'spring.mvc.apiversion.use.header','web/api-versioning.md'),(8,11,'spring.mvc.apiversion.use.header','web/api-versioning.md')]:
   sid=f'sb_api_v3_{n:02}';t=self.data[sid]['turns'][k]
   self.assertEqual(t['key_entities'],self.old[sid]['turns'][k]['key_entities'])
   self.assertIn(entity,t['key_entities']);self.assertIn(page,grounding_pages(self.data[sid],k))
   self.assertTrue(yaml_has_dotted_property(self.docs.get(page).text,entity))
   self.assertFalse(yaml_has_dotted_property(self.docs.get(page).text,entity+'-wrong'))
 def test_yaml_fallback_rejects_near_names_and_future_page(self):
  s=copy.deepcopy(self.data['sb_api_v3_03']);entity='spring.mvc.contentnegotiation.parameter-name'
  s['turns'][3]['key_entities'].append(entity+'-wrong')
  self.assertTrue(any(entity+'-wrong' in e for e in fix.check_grounding_v2(s,self.docs)))
  s=copy.deepcopy(self.data['sb_api_v3_03'])
  s['turns'][3]['evidence_pages']=[]
  s['turns'][16]['evidence_pages'].append('web/content-negotiation.md')
  errors=fix.check_grounding_v2(s,self.docs)
  self.assertTrue(any('턴 3: key_entity' in e and entity in e for e in errors))
 def test_06_all_original_questions_answers_user_state_preserved(self):
  s=self.data['sb_api_v3_06'];old=self.old['sb_api_v3_06']
  self.assertEqual(sorted(fix.ORDER_06),list(range(19)))
  remap={old:new for new,old in enumerate(fix.ORDER_06)}
  for new,original in enumerate(fix.ORDER_06):
   t,b=s['turns'][new],old['turns'][original]
   for field in ['question','answer','standalone_question','asks','changes']:
    self.assertEqual(t[field],b[field],(new,field))
   for e in t['evidence']:
    if'user_turn'in e:
     self.assertLessEqual(e['user_turn'],new)
     self.assertIn(e['quote'],s['turns'][e['user_turn']]['question'])
  self.assertEqual(s['turns'][4]['affects'],[remap[13]])
  self.assertEqual(s['turns'][remap[11]]['affects'],[remap[k]for k in old['turns'][11]['affects']])
  self.assertEqual(s['turns'][0]['evidence_pages'],['configuration/profiles.md','web/embedded-server-customization.md'])
  for k in [0,4]:self.assertTrue(any('server.port'in f and m['source']=='doc'for f,m in zip(s['turns'][k]['key_facts'],s['turns'][k]['fact_meta'])))
 def test_bundle_once_no_future_and_thirds_and_late_recall(self):
  for sid,s in self.data.items():
   counts=collections.Counter(p for t in s['turns']for p in t['evidence_pages'])
   self.assertEqual(set(counts),set(s['bundle']));self.assertTrue(all(n==1 for n in counts.values()))
   introduced={p:t['turn']for t in s['turns']for p in t['evidence_pages']}
   for t in s['turns']:
    for e in t['evidence']+t['alt_evidence']:
     if'page'in e:self.assertLessEqual(introduced[e['page']],t['turn'])
   n=len(s['turns'])
   for a,b in [(0,n//3),(n//3,2*n//3),(2*n//3,n)]:
    self.assertGreaterEqual(sum(bool(t['evidence_pages'])for t in s['turns'][a:b]),2)
   self.assertTrue(any(t['turn_type']=='recall'and t['recall_distance']>=6 for t in s['turns'][-3:]))
 def test_revised_topics_do_not_reuse_even_h2_parent(self):
  for s in self.data.values():
   for t in s['turns']:
    if t['turn_type']!='same_doc_new_topic':continue
    for e in t['evidence']:
     if'page'not in e:continue
     text=self.docs.get(e['page']).text
     def h2(q):
      import re
      flat=' '.join(text.split());pos=flat.index(' '.join(q.split()))
      # Use the real parser's whitespace-position mapping, restrict ## only.
      headings=[m.group(1) for m in re.finditer(r'^##\s+(.+)$',text, re.M)if len(' '.join(text[:m.start()].split()))<=pos]
      return headings[-1]if headings else'(머리말)'
     previous={h2(p['quote'])for u in s['turns'][t['source_turn']:t['turn']]for p in u['evidence']if p.get('page')==e['page']}
     self.assertNotIn(h2(e['quote']),previous,(s['scenario_id'],t['turn']))
 def test_fastapi_all_twenty_have_identical_grounding_results(self):
  from config import CFG
  from corpus import load_corpus
  with patch.object(CFG,'openwiki_dir',ROOT/'data/openwiki/en'),patch('corpus.count_tokens',lambda _:0):docs=load_corpus()
  check_old=historical_grounding();files=list((ROOT/'data/evalsets/multiturn-v2').glob('*.json'))
  self.assertEqual(len(files),20)
  for p in files:
   s=json.loads(p.read_text());self.assertEqual(fix.check_grounding_v2(s,docs),check_old(s,docs),p.name)
 def test_generation_metadata_original_backups_and_unchanged_grader(self):
  for sid,s in self.data.items():
   self.assertEqual({k:v for k,v in s.items()if k!='turns'},{k:v for k,v in self.old[sid].items()if k!='turns'})
   self.assertEqual(json.loads((fix.OUT/'baseline_data'/f'{sid}.json').read_text()),self.old[sid])
   for t in s['turns']:
    self.assertLessEqual(len(t['key_facts']),3)
    self.assertEqual(grade(t,[True]*len(t['key_facts']))[0]['answer_accuracy'],1.)
    self.assertEqual(grade(t,[False]*len(t['key_facts']))[0]['answer_accuracy'],0.)

if __name__=='__main__':unittest.main()
