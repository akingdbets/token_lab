"""User-attestation provenance, stale-evidence rejection, durable reruns."""
import copy,hashlib,importlib.util,json,sys,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
import springboot_api_review_status as status

def write(path,value):
 path.parent.mkdir(parents=True,exist_ok=True);path.write_text(json.dumps(value))

def fixture(root):
 dataset=root/status.DATA/'sb_api_v3_01.json'
 write(dataset,{'scenario_id':'sb_api_v3_01','status':'draft','turns':[{'turn':0,'key_facts':['fact'],'fact_meta':[{'tags':[]}]}]})
 confirmation={'reviewer_type':'human_user','evidence_type':'user_direct_confirmation','result':'all_OK','user_confirmation_quote':'User confirms direct full review, all OK.','review_date':'2026-11-30','review_timezone':'Asia/Seoul','coverage':{'scenarios':1,'turns':1,'facts':1,'setup':0},'dataset_sha256':{dataset.name:hashlib.sha256(dataset.read_bytes()).hexdigest()}}
 write(root/status.CONFIRMATION,confirmation)
 rows=[{'scenario_id':'sb_api_v3_01','turn':0,'verdict':'OK','verdict_source':'user_direct_confirmation','reviewer_type':'human_user','review_date':'2026-11-30','evidence':str(status.CONFIRMATION)}]
 write(root/status.VERDICTS,rows)
 return dataset,confirmation,rows

class ApiHumanReviewStatusTest(unittest.TestCase):
 def test_only_explicit_user_evidence_completes_review_not_final_approval(self):
  with tempfile.TemporaryDirectory()as d:
   root=Path(d);dataset,_,_=fixture(root);before=dataset.read_bytes();s=status.load_review_status(root)
   self.assertTrue(all(s[k]for k in status.FLAGS));self.assertEqual(s['reviewer_type'],'human_user')
   self.assertEqual(s['review_date_label'],'2026-11-30 (KST)');self.assertEqual(s['ai_originated_verdict_count'],0)
   self.assertEqual(s['dataset_status'],'draft');self.assertFalse(s['dataset_final_approval_granted']);self.assertEqual(dataset.read_bytes(),before)
 def test_missing_evidence_does_not_manufacture_or_silently_downgrade_review(self):
  with tempfile.TemporaryDirectory()as d:
   root=Path(d);self.assertFalse(status.load_review_status(root)['human_review_complete'])
   write(root/status.FINAL/'human_review_status.json',{'human_review_complete':True})
   with self.assertRaisesRegex(ValueError,'requires its user confirmation'):status.load_review_status(root)
 def test_ai_or_unattributed_evidence_is_rejected(self):
  with tempfile.TemporaryDirectory()as d:
   root=Path(d);_,e,_=fixture(root);e['reviewer_type']='AI';write(root/status.CONFIRMATION,e)
   with self.assertRaisesRegex(ValueError,'user-originated'):status.load_review_status(root)
 def test_modified_data_or_missing_verdict_does_not_inherit_old_ok(self):
  with tempfile.TemporaryDirectory()as d:
   root=Path(d);dataset,_,rows=fixture(root);dataset.write_text(dataset.read_text()+' ')
   with self.assertRaisesRegex(ValueError,'dataset bytes'):status.load_review_status(root)
  with tempfile.TemporaryDirectory()as d:
   root=Path(d);fixture(root);write(root/status.VERDICTS,[])
   with self.assertRaisesRegex(ValueError,'coverage incomplete'):status.load_review_status(root)
 def test_duplicate_or_ai_origin_verdict_rejected(self):
  for mutation in ['duplicate','AI']:
   with tempfile.TemporaryDirectory()as d:
    root=Path(d);_,_,rows=fixture(root)
    if mutation=='duplicate':rows.append(copy.deepcopy(rows[0]))
    else:rows[0]['verdict_source']='AI_inferred'
    write(root/status.VERDICTS,rows)
    with self.assertRaises(ValueError):status.load_review_status(root)
 def test_validator_repeated_refresh_preserves_confirmation_and_closure(self):
  spec=importlib.util.spec_from_file_location('final_review_validator',ROOT/status.FINAL/'validate_final.py');module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
  with tempfile.TemporaryDirectory()as d:
   root=Path(d);fixture(root);out=root/status.FINAL
   write(out/'closure_status.json',{'candidate_status':'draft','human_review_performed':False,'closed_book_completed':True})
   with patch.object(module,'ROOT',root),patch.object(module,'OUT',out):
    a=module.refresh_review_state();b=module.refresh_review_state()
   self.assertEqual(a,b);self.assertTrue(json.loads((out/'human_review_status.json').read_text())['human_review_complete'])
   closure=json.loads((out/'closure_status.json').read_text());self.assertTrue(closure['team_human_review_requirement_met']);self.assertEqual(closure['candidate_status'],'draft')
   previous=(out/'human_review_status.json').read_bytes();write(root/status.VERDICTS,[])
   with patch.object(module,'ROOT',root),patch.object(module,'OUT',out):
    with self.assertRaises(ValueError):module.refresh_review_state()
   self.assertEqual((out/'human_review_status.json').read_bytes(),previous)
 def test_actual_382_user_verdicts_are_bound_to_current_candidate(self):
  s=status.load_review_status(ROOT)
  self.assertEqual(s['user_confirmed_OK_turn_count'],382);self.assertTrue(s['human_review_complete'])
  evidence=json.loads((ROOT/status.CONFIRMATION).read_text());self.assertEqual(evidence['coverage'],{'scenarios':20,'turns':382,'facts':859,'setup':102})

if __name__=='__main__':unittest.main()
