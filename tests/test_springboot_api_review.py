"""Strict post-generation checks remain separate from unchanged generator rules."""
import hashlib,importlib.util,json,tempfile,unittest,sys
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tests'))
from test_mt_scenario_v2 import valid,CORPUS
spec=importlib.util.spec_from_file_location('api_review',ROOT/'scripts/review_springboot_api.py')
review=importlib.util.module_from_spec(spec);spec.loader.exec_module(review)
class Docs:
 def get(self,page):
  text=CORPUS.get(page).text
  return SimpleNamespace(text=text,sha256=hashlib.sha256(text.encode()).hexdigest())
 def locate(self,page,quote):
  text=self.get(page).text
  return {'doc_id':page,'line':text[:text.index(quote)].count('\n')+1} if quote in text else None

class ApiReviewTest(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
  self.path=Path(self.tmp.name);self.s=valid();self.file=self.path/'fixture.json'
  self.addCleanup(patch.stopall)
  patch.object(review,'DATA',self.path).start();patch.object(review.audit,'load_docs',return_value=Docs()).start()
 def save(self):self.file.write_text(json.dumps(self.s));return self.file.read_bytes()
 def test_user_only_alternative_is_not_accepted_by_stricter_review(self):
  t=self.s['turns'][15];t['fact_meta'][1]['accept_alternatives']=['17 minutes']
  t['alt_evidence']=[{'fact_idx':1,'alt_idx':0,'user_turn':2,'quote':'token expiry is 17 minutes'}]
  before=self.save();report,rows=review.build()
  self.assertFalse(report['alternatives'][0]['document_supported_quote_exists'])
  self.assertTrue(any(r['kind']=='alternative_without_document_evidence' for r in report['risk_flags']))
  self.assertTrue(all(r['human_verdict'] is None for r in rows))
  self.assertEqual(before,self.file.read_bytes())
 def test_additional_answer_value_leak_is_flagged_without_relabeling_draft(self):
  t=self.s['turns'][0];t['standalone_question']='Does it use 19473?';t['answer']='19473';t['key_entities']=[]
  self.save();report,rows=review.build()
  self.assertTrue(any(r['kind']=='standalone_answer_value_suspect' and '19473'in r['values'] for r in report['risk_flags']))
  self.assertFalse(report['human_review_complete']);self.assertEqual(report['scenarios'][0]['status'],'draft')
 def test_doc_alternative_has_verbatim_evidence_but_still_needs_semantic_review(self):
  t=self.s['turns'][0];t['fact_meta'][0]['accept_alternatives']=['10'];t['alt_evidence']=[{'fact_idx':0,'alt_idx':0,'page':'p0.md','quote':'The limit is 10 by default.'}]
  self.save();report,_=review.build()
  self.assertTrue(report['alternatives'][0]['document_supported_quote_exists'])
  self.assertIsNone(report['alternatives'][0]['semantic_support_human_verdict'])
 def test_mismatched_requested_bundle_is_detected_without_mutation(self):
  self.s['scenario_id']='sb_api_v3_01'
  before=self.save();report,_=review.build()
  self.assertTrue(report['scenarios'][0]['input_integrity_errors'])
  self.assertEqual(before,self.file.read_bytes())
 def test_nonverbatim_quote_shows_source_context_without_replacing_evidence(self):
  self.s['turns'][0]['evidence'][0]['quote']='The limit is 11 by default.'
  before=self.save();report,rows=review.build()
  self.assertTrue(report['grounding_error_count'])
  e=rows[0]['evidence'][0]
  self.assertIsNone(e['location'])
  self.assertEqual(e['quote'],'The limit is 11 by default.')
  self.assertIn('The limit is 10 by default.',e['context'])
  self.assertEqual(before,self.file.read_bytes())

if __name__=='__main__':unittest.main()
