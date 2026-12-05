"""Personal-plan adapter guardrails without network/model calls."""
import importlib.util,json,os,tempfile,unittest
from pathlib import Path
from unittest import mock
ROOT=Path(__file__).resolve().parents[1]
with mock.patch.dict(os.environ):
 spec=importlib.util.spec_from_file_location('sb_codex',ROOT/'scripts/springboot_codex_generate.py')
 module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
class AdapterTest(unittest.TestCase):
 def test_environment_is_allowlisted_without_keys_or_endpoints(self):
  with mock.patch.dict(os.environ,{'OPENAI_API_KEY':'forbidden','CODEX_API_KEY':'forbidden','ANSWER_API_KEY':'forbidden','JUDGE_API_KEY':'forbidden','OPENAI_BASE_URL':'forbidden','HTTP_PROXY':'forbidden'}):
   clean=module.clean_env()
  self.assertFalse(any(k in clean for k in ('OPENAI_API_KEY','CODEX_API_KEY','ANSWER_API_KEY','JUDGE_API_KEY','OPENAI_BASE_URL','HTTP_PROXY')))
  self.assertIn('HOME',clean)
 def test_exact_model_mismatch_stops(self):
  session=object.__new__(module.Session)
  session.run=Path('/private/tmp')
  session.rpc=mock.Mock(return_value={'model':'other','modelProvider':'openai'})
  with self.assertRaisesRegex(RuntimeError,'mismatch'):session.start('original rules')
 def test_original_system_rules_passed_as_base_instructions(self):
  session=object.__new__(module.Session)
  with tempfile.TemporaryDirectory() as tmp:
   session.run=Path(tmp);session.rpc=mock.Mock(return_value={'model':module.MODEL,'modelProvider':'openai','reasoningEffort':'low'})
   session.start('original generation system')
   params=session.rpc.call_args.args[1]
   self.assertEqual(params['baseInstructions'],'original generation system')
   self.assertEqual(params['developerInstructions'],'')
   self.assertEqual(params['sandbox'],'read-only')
 def test_failed_turn_cannot_be_returned_as_a_scenario(self):
  session=object.__new__(module.Session);session.thread={'thread':{'id':'x'}};session.rpc=mock.Mock()
  session.get=mock.Mock(return_value={'method':'turn/completed','params':{'turn':{'status':'failed','error':{'message':'quota'}}}})
  with self.assertRaisesRegex(RuntimeError,'failed'):session.turn('prompt',0)
 def test_usage_and_billing_are_not_invented(self):
  session=object.__new__(module.Session);session.thread={'thread':{'id':'x'}};session.rpc=mock.Mock()
  session.get=mock.Mock(side_effect=[{'method':'item/completed','params':{'item':{'type':'agentMessage','text':'{}'}}},{'method':'turn/completed','params':{'turn':{'status':'completed'}}}])
  with tempfile.TemporaryDirectory() as tmp:
   session.run=Path(tmp);self.assertEqual(session.turn('prompt',0),'{}')
   result=json.loads((session.run/'response_0.json').read_text())
   self.assertIsNone(result['codex_usage']);self.assertIsNone(result['api_usage']);self.assertIsNone(result['api_cost_usd']);self.assertIsNone(result['provider_served_snapshot'])
if __name__=='__main__':unittest.main()
