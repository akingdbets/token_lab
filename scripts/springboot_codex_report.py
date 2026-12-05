"""Read-only dataset validation and truthful personal Codex provenance summary."""
import os,sys,json,collections
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
os.environ['OPENWIKI_DIR']=str(ROOT/'data/openwiki/springboot-en');os.environ['TOKENIZER']='tiktoken:o200k_base';sys.path.insert(0,str(ROOT/'src'))
from corpus import load_corpus
from multiturn.scenario_v2 import validate_scenario_v2,check_grounding_v2
from multiturn.scenario_report import analyse
from multiturn.prompt import load_mt_prompt
from llm import count_tokens
corpus=load_corpus();prompt=load_mt_prompt('v2',domain='Spring Boot');rows=[];counts=collections.Counter()
for p in sorted((ROOT/'data/evalsets/springboot-multiturn-v2').glob('*.json')):
 s=json.loads(p.read_text());errs=validate_scenario_v2(s)+check_grounding_v2(s,corpus)
 counts.update(t['turn_type'] for t in s['turns'])
 metrics=analyse(s,corpus,prompt,count_tokens)
 rows.append({'scenario_id':s['scenario_id'],'status':s['status'],'turns':len(s['turns']),'errors':errs,'final_history_reference_tokens':metrics['ratio']['final_history'],'generation':s['generation']})
report={'generated_scenarios':len(rows),'total_turns':sum(r['turns'] for r in rows),'turn_types':dict(counts),'automatic_errors':sum(len(r['errors']) for r in rows),'scenarios':rows,'closed_book':'not_run_user_prohibited_paid_API','replay':'not_run_user_prohibited_paid_API','remaining_stage_allowed':len(rows)>=2 and all(not r['errors'] for r in rows[:2]),'billing':'personal_ChatGPT_plan','separate_API_key_used':False,'api_usage':None,'api_cost_usd':None,'provider_served_snapshot':None}
report['clean_scenarios']=sum(not r['errors'] for r in rows)
report['all_auto_checks_passed']=bool(rows) and not report['automatic_errors']
native=collections.Counter();observed=0;missing=0
for response in (ROOT/'results/springboot_codex').glob('*/response_*.json'):
 d=json.loads(response.read_text());usage=(d.get('codex_usage') or {}).get('last')
 if usage is None:missing+=1;continue
 observed+=1
 for key,value in usage.items():
  if isinstance(value,int):native[key]+=value
report['codex_cli_reported_usage']={'source':'native thread/tokenUsage/updated last per turn, not API billing','observed_turns':observed,'turns_without_usage':missing,'sum':dict(native)}
path=ROOT/'docs/experiments/springboot_multiturn_v2/codex_resume_report.json';path.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({k:v for k,v in report.items() if k!='scenarios'},ensure_ascii=False,indent=2))
