"""One offline finalization pass. Never invokes Closed-book or modifies data."""
import collections,hashlib,importlib.util,json,os,re,socket,sys,time,unittest
from pathlib import Path
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[4]
OUT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'src'))
os.environ['HF_HUB_OFFLINE']='1';os.environ['TRANSFORMERS_OFFLINE']='1';os.environ['TOKENIZERS_PARALLELISM']='false'
def blocked(*a,**kw):raise OSError('Network disabled for finalization checks')
socket.socket.connect=blocked;socket.socket.connect_ex=blocked;socket.create_connection=blocked

def mod(name,path):
 spec=importlib.util.spec_from_file_location(name,ROOT/path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m

def save(name,value):
 (OUT/name).write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n')

def main():
 review=mod('api_review','scripts/review_springboot_api.py')
 exact=mod('exact','scripts/analyze_springboot_api_crosscheck.py')
 with patch.object(review,'OUT',OUT):report,rows=review.build()
 save('automatic_validation.json',report)
 data={p.stem:json.loads(p.read_text())for p in sorted((ROOT/'data/evalsets/springboot-multiturn-v2-api').glob('*.json'))}
 assert list(data)==[f'sb_api_v3_{i:02}'for i in range(1,21)]
 docs=review.audit.load_docs();source=collections.Counter();setup=collections.Counter();bad=[];alts=[];leaks=[]
 for sid,s in data.items():
  for t in s['turns']:
   rx=r'@[A-Z]\w*|\b(?:[A-Za-z_]\w*\.)+[\w-]+|\b[a-z]+[A-Z]\w*|\b[A-Z][a-z]+(?:[A-Z]\w*)+'
   added=sorted({v.rstrip('.')for v in re.findall(rx,t['standalone_question'])if v.rstrip('.')not in t['question']and v.rstrip('.')in t['answer']})
   leaks.append({'scenario_id':sid,'turn':t['turn'],'entity_leaks':review.leak_entities(t),'additional_answer_symbols':added,'semantic_leakage_human_review':'not performed'})
   for i,(f,m)in enumerate(zip(t['key_facts'],t['fact_meta'])):
    source[m['source']]+=1;ev=[e for e in t['evidence']if e['fact_idx']==i]
    if 'setup'in m['tags']:
     setup[m['source']]+=1
     if m['source']!='user'or not any(e.get('user_turn')==t['turn']for e in ev):bad.append([sid,t['turn'],i,'setup source/current-user evidence'])
    if not any(('page'in e if m['source']=='doc'else'user_turn'in e)for e in ev):bad.append([sid,t['turn'],i,'missing source evidence'])
    for e in ev:
     if'page'in e and not exact.exact_location(docs,e['page'],e['quote']):bad.append([sid,t['turn'],i,'nonverbatim quote'])
    for j,a in enumerate(m['accept_alternatives']):
     refs=[e for e in t['alt_evidence']if e['fact_idx']==i and e['alt_idx']==j]
     ok=bool(refs)and all('page'in e and exact.exact_location(docs,e['page'],e['quote'])for e in refs)
     alts.append({'scenario_id':sid,'turn':t['turn'],'fact_idx':i,'alt_idx':j,'alternative':a,'all_references_document_supported':bool(ok),'human_approved':False})
     if not ok:bad.append([sid,t['turn'],i,'unsupported alternative'])
 assert report['schema_error_count']==report['grounding_error_count']==report['input_integrity_error_count']==0
 assert not bad and all(not x['entity_leaks']and not x['additional_answer_symbols']for x in leaks)
 assert all(not any(s['attachments'][k]for k in ['duplicates','missing','outside','over_two'])for s in report['scenarios'])
 assert all(s['status']=='draft'for s in data.values())
 save('fact_source_setup.json',{'sources':dict(source),'setup_sources':dict(setup),'classification_errors':bad,'alternatives':alts,'semantic_classification':'AI review history retained; human review intentionally not performed'})
 save('standalone.json',leaks)
 # No request/response is fabricated when authentication is blocked.
 from multiturn.prompt import load_mt_prompt
 from dataset_builder import CLOSED_BOOK_PROMPT
 from grader import FACT_JUDGE_V3_PROMPT_HASH
 prompt=load_mt_prompt('v2',domain='Spring Boot')
 save('closed_book_plan.json',{'implementation':'src/multiturn/closed_book_v2.py','implementation_sha256':hashlib.sha256((ROOT/'src/multiturn/closed_book_v2.py').read_bytes()).hexdigest(),'answer_model_requested':'gpt-6-luna','actual_answer_model':None,'judge_model_requested':'deepseek-flash','actual_judge_model':None,'kinds':['knowledge','grounded'],'reasoning_effort':'server_default','temperature':'server_default (not sent)','max_completion_tokens':4096,'knowledge_prompt_sha256':hashlib.sha256(CLOSED_BOOK_PROMPT.encode()).hexdigest(),'grounded_prompt_version':'mt_answer_v2','grounded_domain':'Spring Boot','grounded_prompt_hash':prompt.sha256,'grounded_base_hash':prompt.base_sha256,'judge_version':'fact_judge_v3','judge_prompt_hash':FACT_JUDGE_V3_PROMPT_HASH,'grading':'per_fact; setup excluded from main; doc/user reported separately','documents_provided':False,'history_provided':False,'executed':False})
 status={'status':'blocked_authorization','completed':False,'reason':'JUDGE_API_KEY usage authorization unconfirmed; prior explicit prohibition not superseded by a key-specific confirmation. No Judge or Answer request sent.','scenarios_targeted':20,'turns_targeted':382,'kinds':['knowledge','grounded'],'checked_turns':0,'api_calls':0,'prompt_tokens':0,'completion_tokens':0,'additional_cost_usd':0,'knowledge_accuracy':None,'grounded_accuracy':None,'setup_excluded_accuracy':None,'doc_fact_accuracy':None,'user_fact_accuracy':None,'correct_items':None,'difficult_items':None,'not_zero_accuracy':True}
 save('closed_book_status.json',status)
 metrics={'status':'not_run','reason':status['reason'],'per_scenario':[{'scenario_id':sid,'turns':len(s['turns']),'accuracy':None,'accuracy_main':None,'doc_fact_accuracy':None,'user_fact_accuracy':None,'checked_turns':0}for sid,s in data.items()],'per_question_type':[{'type':k,'turns':n,'accuracy':None,'accuracy_main':None,'checked_turns':0}for k,n in collections.Counter(t['type']for s in data.values()for t in s['turns']).items()],'correct_items':None,'difficult_items':None}
 save('closed_book_metrics.json',metrics)
 (OUT/'preflight_events.jsonl').write_text(json.dumps({'stage':'authorization','status':'blocked_before_network','api_attempted':False,'reason':status['reason']},ensure_ascii=False)+'\n')
 save('human_review_status.json',{'claude_independent_review':True,'chatgpt_independent_crosscheck':True,'codex_corrections_and_automatic_checks':True,'human_review_performed':False,'human_review_complete':False,'human_verdicts_filled_by_agent':0,'team_human_review_requirement_met':False,'decision':'User elected to skip human review; AI review is not human approval.','dataset_status':'draft','candidate_designation':'API final candidate; not human-approved; Closed-book blocked'})
 start=time.monotonic()
 with (OUT/'tests.log').open('w')as f:result=unittest.TextTestRunner(stream=f,verbosity=2).run(unittest.defaultTestLoader.discover(str(ROOT/'tests')))
 tests={'tests_run':result.testsRun,'failures':len(result.failures),'errors':len(result.errors),'skipped':len(result.skipped),'skip_reasons':[reason for test,reason in result.skipped],'successful':result.wasSuccessful(),'elapsed_seconds':round(time.monotonic()-start,3),'network':'socket.connect/connect_ex/create_connection blocked','passes_this_task':1}
 save('tests_summary.json',tests)
 before=json.loads((OUT/'preserved_files_before.json').read_text());changed=[p for p,h in before.items()if not(ROOT/p).exists()or hashlib.sha256((ROOT/p).read_bytes()).hexdigest()!=h]
 artifact_manifest=ROOT/'docs/experiments/springboot_multiturn_v2/api_regeneration/run_artifacts_manifest.json'
 artifacts=json.loads(artifact_manifest.read_text());raw_bad=[r['path']for r in artifacts if hashlib.sha256((ROOT/r['path']).read_bytes()).hexdigest()!=r['sha256']]
 save('preservation.json',{'tracked_files_checked':len(before),'changed_existing_files':changed,'original_api_artifacts_checked':len(artifacts),'original_api_hash_mismatches':raw_bad,'dataset_hashes':{str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest()for p in sorted((ROOT/'data/evalsets/springboot-multiturn-v2-api').glob('*.json'))},'dataset_modified':False,'generation_logs_modified':False})
 assert not changed and not raw_bad and tests['successful']
 print(json.dumps({'validation':'20/20 schema and grounding passed','scenarios':20,'turns':report['turns'],'facts':report['facts'],'setup':report['setup'],'tests':tests,'closed_book':status['status'],'existing_files_changed':changed},ensure_ascii=False))

if __name__=='__main__':main()
