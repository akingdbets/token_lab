"""One offline finalization pass. Never invokes Closed-book or modifies data."""
import collections,hashlib,importlib.util,json,os,re,socket,sys,time,unittest
from pathlib import Path
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[4]
OUT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'src'))
sys.path.insert(0,str(ROOT/'scripts'))
from springboot_api_review_status import load_review_status,review_metadata
os.environ['HF_HUB_OFFLINE']='1';os.environ['TRANSFORMERS_OFFLINE']='1';os.environ['TOKENIZERS_PARALLELISM']='false'
def blocked(*a,**kw):raise OSError('Network disabled for finalization checks')
socket.socket.connect=blocked;socket.socket.connect_ex=blocked;socket.create_connection=blocked

def mod(name,path):
 spec=importlib.util.spec_from_file_location(name,ROOT/path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m

def save(name,value):
 (OUT/name).write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n')

def refresh_review_state():
 """Validate explicit user evidence before writing any completed status."""
 human=load_review_status(ROOT)
 save('human_review_status.json',human)
 closure=OUT/'closure_status.json'
 if closure.exists():
  value=json.loads(closure.read_text());value.update(review_metadata(human))
  value['dataset_final_approval_granted']=False
  save('closure_status.json',value)
 return human

def main():
 human=refresh_review_state()
 review=mod('api_review','scripts/review_springboot_api.py')
 exact=mod('exact','scripts/analyze_springboot_api_crosscheck.py')
 with patch.object(review,'OUT',OUT):report,rows=review.build()
 report.update(review_metadata(human))
 report['semantic_entailment']='User-attested full human review complete; quote matching alone is not a semantic proof.'if human['human_review_complete']else report['semantic_entailment']
 save('automatic_validation.json',report)
 data={p.stem:json.loads(p.read_text())for p in sorted((ROOT/'data/evalsets/springboot-multiturn-v2-api').glob('*.json'))}
 assert list(data)==[f'sb_api_v3_{i:02}'for i in range(1,21)]
 docs=review.audit.load_docs();source=collections.Counter();setup=collections.Counter();bad=[];alts=[];leaks=[]
 for sid,s in data.items():
  for t in s['turns']:
   rx=r'@[A-Z]\w*|\b(?:[A-Za-z_]\w*\.)+[\w-]+|\b[a-z]+[A-Z]\w*|\b[A-Z][a-z]+(?:[A-Z]\w*)+'
   added=sorted({v.rstrip('.')for v in re.findall(rx,t['standalone_question'])if v.rstrip('.')not in t['question']and v.rstrip('.')in t['answer']})
   leaks.append({'scenario_id':sid,'turn':t['turn'],'entity_leaks':review.leak_entities(t),'additional_answer_symbols':added,'semantic_leakage_human_review':'completed_by_user_confirmation'if human['human_review_complete']else'not confirmed','review_evidence':human.get('review_evidence')})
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
     alts.append({'scenario_id':sid,'turn':t['turn'],'fact_idx':i,'alt_idx':j,'alternative':a,'all_references_document_supported':bool(ok),'human_approved':human['human_review_complete'],'human_approval_source':human.get('review_evidence_type'),'review_evidence':human.get('review_evidence')})
     if not ok:bad.append([sid,t['turn'],i,'unsupported alternative'])
 assert report['schema_error_count']==report['grounding_error_count']==report['input_integrity_error_count']==0
 assert not bad and all(not x['entity_leaks']and not x['additional_answer_symbols']for x in leaks)
 assert all(not any(s['attachments'][k]for k in ['duplicates','missing','outside','over_two'])for s in report['scenarios'])
 assert all(s['status']=='draft'for s in data.values())
 save('fact_source_setup.json',{'sources':dict(source),'setup_sources':dict(setup),'classification_errors':bad,'alternatives':alts,'semantic_classification':'Human review completed by user direct confirmation; AI only transcribed the statement.'if human['human_review_complete']else'Human review unconfirmed','review_evidence':human.get('review_evidence')})
 save('standalone.json',leaks)
 # Closed-book is already finished; this script never calls either API.
 cbdir=ROOT/'docs/experiments/springboot_multiturn_v2/closed_book_api'
 completion=json.loads((cbdir/'completion.json').read_text());assert completion['completed']
 assert completion['scenarios']==20 and completion['turns']==382 and completion['checks']==764
 save('closed_book_status.json',{'status':'completed','completion':completion,'metrics_file':str((cbdir/'metrics.json').relative_to(ROOT)),'usage_cost_file':str((cbdir/'usage_cost.json').relative_to(ROOT)),'answer_model':'gpt-6-luna','judge_model':'deepseek-flash','judge_authorization':'Explicitly approved by user; earlier hold revoked','datasets_modified':False})
 # human_review_status is derived from the dataset-bound user evidence above.
 start=time.monotonic()
 with (OUT/'tests.log').open('w')as f:result=unittest.TextTestRunner(stream=f,verbosity=2).run(unittest.defaultTestLoader.discover(str(ROOT/'tests')))
 tests={'tests_run':result.testsRun,'failures':len(result.failures),'errors':len(result.errors),'skipped':len(result.skipped),'skip_reasons':[reason for test,reason in result.skipped],'successful':result.wasSuccessful(),'elapsed_seconds':round(time.monotonic()-start,3),'network':'socket.connect/connect_ex/create_connection blocked','passes_this_task':1}
 save('tests_summary.json',tests)
 before=json.loads((OUT/'preserved_files_before.json').read_text());changed=[p for p,h in before.items()if not(ROOT/p).exists()or hashlib.sha256((ROOT/p).read_bytes()).hexdigest()!=h]
 artifact_manifest=ROOT/'docs/experiments/springboot_multiturn_v2/api_regeneration/run_artifacts_manifest.json'
 artifacts=json.loads(artifact_manifest.read_text());raw_bad=[r['path']for r in artifacts if hashlib.sha256((ROOT/r['path']).read_bytes()).hexdigest()!=r['sha256']]
 allowed={'data/evalsets/springboot-multiturn-v2-api/README.md','docs/experiments/springboot_multiturn_v2/README.md'}
 unexpected=[p for p in changed if p not in allowed]
 save('preservation.json',{'tracked_files_checked':len(before),'changed_existing_files':changed,'allowed_review_metadata_updates':[p for p in changed if p in allowed],'unexpected_protected_changes':unexpected,'original_api_artifacts_checked':len(artifacts),'original_api_hash_mismatches':raw_bad,'dataset_hashes':{str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest()for p in sorted((ROOT/'data/evalsets/springboot-multiturn-v2-api').glob('*.json'))},'dataset_modified':False,'generation_logs_modified':False})
 assert not unexpected and not raw_bad and tests['successful']
 print(json.dumps({'validation':'20/20 schema and grounding passed','scenarios':20,'turns':report['turns'],'facts':report['facts'],'setup':report['setup'],'tests':tests,'closed_book':'completed','existing_files_changed':changed},ensure_ascii=False))

if __name__=='__main__':main()
