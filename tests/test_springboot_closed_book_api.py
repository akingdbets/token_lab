"""Offline safety and aggregation fixtures; never model/API calls."""
import importlib.util,json,sys,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
def module(name,path):
 spec=importlib.util.spec_from_file_location(name,ROOT/path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
run=module('cb_api_run','scripts/run_springboot_closed_book_api.py')
summary=module('cb_summary','scripts/summarize_springboot_closed_book.py')

class ClosedBookApiTest(unittest.TestCase):
 def test_explicit_credentials_and_exact_models_no_generic_fallback(self):
  env={'ANSWER_BACKEND':'openai','ANSWER_BASE_URL':'https://a.example','ANSWER_API_KEY':'answer-secret','JUDGE_BACKEND':'openai','JUDGE_BASE_URL':'https://j.example','JUDGE_API_KEY':'judge-secret'}
  with patch.object(run,'dotenv_values',return_value=env),patch.dict(run.os.environ,{'LLM_API_KEY':'generic-secret'},clear=True):
   run.credentials();self.assertEqual(run.os.environ['JUDGE_MODEL'],'deepseek-flash');self.assertEqual(run.os.environ['ANSWER_MODEL'],'gpt-6-luna');self.assertEqual(run.os.environ['LLM_API_KEY'],'')
  env.pop('JUDGE_API_KEY')
  with patch.object(run,'dotenv_values',return_value=env),patch.dict(run.os.environ,{'LLM_API_KEY':'generic-secret'},clear=True):
   with self.assertRaisesRegex(ValueError,'JUDGE_API_KEY'):run.credentials()
 def test_unauthorized_message_shape_and_model_never_reaches_network(self):
  with tempfile.TemporaryDirectory()as d:
   audit=run.Audit(Path(d),['secret']);audit.local.context={'expected_messages':[{'role':'user','content':'Only question'}]}
   def network(*a,**kw):raise AssertionError('Network must not be reached')
   with self.assertRaisesRegex(ValueError,'no-doc/no-history'):
    audit.post(network,'https://a',json={'model':'gpt-6-luna','messages':[{'role':'user','content':'document and previous answer'}]})
   with self.assertRaisesRegex(ValueError,'Unexpected model'):
    audit.post(network,'https://a',json={'model':'other-model','messages':[]})
 def test_key_redaction_and_durable_checkpoints(self):
  with tempfile.TemporaryDirectory()as d:
   audit=run.Audit(Path(d),['answer-secret','judge-secret'])
   obj=audit.clean({'Authorization':'Bearer answer-secret','payload':{'s':'answer-secret and judge-secret'}})
   self.assertNotIn('Authorization',obj);self.assertNotIn('secret',json.dumps(obj))
   path=Path(d)/'rows.jsonl';rows=run.Rows(path,audit);rows.append({'response':'value','accuracy':1.})
   self.assertEqual(json.loads(path.read_text()),rows[0])
 def test_macro_micro_setup_and_doc_user_are_distinct(self):
  data={'s':{'turns':[{'key_facts':['given','doc','memory'],'fact_meta':[{'source':'user','tags':['setup']},{'source':'doc','tags':[]},{'source':'user','tags':[]}]},{'key_facts':['doc'],'fact_meta':[{'source':'doc','tags':[]}]}]}}
  rows=[{'scenario_id':'s','turn':0,'accuracy':2/3,'fact_results':[True,False,True]},{'scenario_id':'s','turn':1,'accuracy':1.,'fact_results':[True]}]
  m=summary.metrics(rows,data)
  self.assertEqual(m['accuracy_main_turn_macro'],.75);self.assertAlmostEqual(m['facts_main']['accuracy'],2/3)
  self.assertEqual(m['facts_all']['accuracy'],.75);self.assertEqual(m['doc_main']['accuracy'],.5);self.assertEqual(m['user_main']['accuracy'],1.)
  self.assertEqual(m['setup_aux']['total'],1)
 def test_empty_not_treated_as_incorrect_fact_and_unknown_is_zero(self):
  data={'s':{'turns':[{'key_facts':['doc'],'fact_meta':[{'source':'doc','tags':[]}]}]}}
  rows=[{'scenario_id':'s','turn':0,'accuracy':None,'fact_results':[],'empty':True},{'scenario_id':'s','turn':0,'accuracy':0.,'fact_results':[False],'unknown':True}]
  m=summary.metrics(rows,data);self.assertEqual(m['accuracy_main_turn_macro'],0.);self.assertEqual(m['facts_main']['total'],1);self.assertEqual(m['null_accuracy_turns'],1)
 def test_known_usage_retained_when_cache_cost_cannot_be_verified(self):
  with tempfile.TemporaryDirectory(dir=ROOT)as d:
   p=Path(d)
   r={'role':'answer','status':200,'body':{'model':'gpt-6-luna','usage':{'prompt_tokens':100,'completion_tokens':30}}}
   (p/'http_00000_response.json').write_text(json.dumps(r))
   result=summary.usage_cost(p)
   self.assertEqual(result['reported_usage_totals']['answer']['prompt_tokens'],100)
   self.assertEqual(result['reported_usage_totals']['answer']['completion_tokens'],30)
   self.assertEqual(len(result['successful_calls_without_full_cost_information']),1)
   self.assertFalse(result['calls'])
 def test_usage_cost_actual_cache_reasoning_and_weekend_prices(self):
  with tempfile.TemporaryDirectory(dir=ROOT)as d:
   p=Path(d)
   a={'number':0,'role':'answer','status':200,'body':{'model':'gpt-6-luna','service_tier':'default','usage':{'prompt_tokens':100,'completion_tokens':50,'prompt_tokens_details':{'cached_tokens':10,'cache_write_tokens':20},'completion_tokens_details':{'reasoning_tokens':40}}}}
   j={'number':1,'role':'judge','status':200,'body':{'model':'deepseek-flash','usage':{'prompt_tokens':120,'completion_tokens':5,'prompt_cache_hit_tokens':20,'prompt_tokens_details':{'cached_tokens':20}}}}
   (p/'http_00000_response.json').write_text(json.dumps(a));(p/'http_00001_response.json').write_text(json.dumps(j));(p/'http_00001_request.json').write_text(json.dumps({'started_at':'2026-11-29T14:00:00+00:00'}))
   result=summary.usage_cost(p)
   self.assertAlmostEqual(result['cost_by_role']['answer'],.0000346);self.assertAlmostEqual(result['cost_by_role']['judge'],.00001806)
   self.assertEqual(result['reported_usage_totals']['answer']['completion_tokens'],50);self.assertIsNone(result['invoice_charge_usd'])

if __name__=='__main__':unittest.main()
