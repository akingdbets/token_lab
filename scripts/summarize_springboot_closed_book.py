"""Aggregate original FastAPI Closed-book rows, never change input evalsets."""
from __future__ import annotations
import argparse,collections,datetime,hashlib,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];DOC=ROOT/'docs/experiments/springboot_multiturn_v2/closed_book_api';DATA=ROOT/'data/evalsets/springboot-multiturn-v2-api'
sys.path.insert(0,str(ROOT/'src'))
from multiturn.closed_book_v2 import main_accuracy
from springboot_api_review_status import load_review_status,review_metadata

def mean(values):
 values=[v for v in values if v is not None];return sum(values)/len(values)if values else None

def metrics(rows,data):
 valid=[r for r in rows if r['accuracy']is not None];facts=[]
 for r in valid:
  t=data[r['scenario_id']]['turns'][r['turn']]
  assert len(r['fact_results'])==len(t['key_facts'])
  facts.extend({'ok':v,'source':m['source'],'setup':'setup'in m['tags']}for v,m in zip(r['fact_results'],t['fact_meta']))
  assert all(isinstance(f['ok'],bool)for f in facts)
 main=[f for f in facts if not f['setup']];doc=[f for f in main if f['source']=='doc'];user=[f for f in main if f['source']=='user'];setup=[f for f in facts if f['setup']]
 def fraction(fs):return {'correct':sum(f['ok']for f in fs),'total':len(fs),'accuracy':mean([int(f['ok'])for f in fs])}
 return {'turns':len(rows),'valid_accuracy_turns':len(valid),'null_accuracy_turns':len(rows)-len(valid),'accuracy_all_turn_macro':mean([r['accuracy']for r in rows]),'accuracy_main_turn_macro':mean([main_accuracy(data[r['scenario_id']]['turns'][r['turn']],r)for r in rows]),'fully_correct_main_turns':sum(main_accuracy(data[r['scenario_id']]['turns'][r['turn']],r)==1 for r in rows),'unknown':sum(bool(r.get('unknown'))for r in rows),'not_found':sum(bool(r.get('not_found'))for r in rows),'empty':sum(bool(r.get('empty'))for r in rows),'truncated':sum(r.get('finish_reason')=='length'for r in rows),'facts_all':fraction(facts),'facts_main':fraction(main),'doc_main':fraction(doc),'user_main':fraction(user),'setup_aux':fraction(setup),'user_including_setup':fraction([f for f in facts if f['source']=='user'])}

def usage_cost(run):
 totals={r:collections.Counter()for r in ['answer','judge']};calls=collections.Counter();models=collections.Counter();costs=[];errors=[];unknown=[]
 for f in sorted(run.glob('http_*_response.json')):
  r=json.loads(f.read_text());role=r['role'];body=r['body'];calls[f'{role}_{r["status"]}']+=1
  if r['status']!=200:
   errors.append({'path':str(f.relative_to(ROOT)),'role':role,'status':r['status'],'body':body});continue
  u=body.get('usage')if isinstance(body,dict)else None
  model=body.get('model')if isinstance(body,dict)else None
  models[f'{role}:{model}']+=1
  if not u:unknown.append(str(f.relative_to(ROOT)));continue
  pt=u.get('prompt_tokens');ct=u.get('completion_tokens');details=u.get('prompt_tokens_details')or{}
  cached=u.get('prompt_cache_hit_tokens',details.get('cached_tokens'))
  written=details.get('cache_write_tokens',0 if role=='judge'else None)
  if pt is None or ct is None:
   unknown.append(str(f.relative_to(ROOT)));continue
  # Preserve known API token counts even when cache billing detail is missing.
  totals[role].update(prompt_tokens=pt,completion_tokens=ct,total_tokens=u.get('total_tokens',pt+ct),reasoning_tokens=(u.get('completion_tokens_details')or{}).get('reasoning_tokens',0))
  if cached is not None:totals[role].update(cached_tokens=cached)
  if written is not None:totals[role].update(cache_write_tokens=written)
  if cached is None or written is None:
   unknown.append(str(f.relative_to(ROOT)));continue
  assert pt>=cached+written>=0
  if role=='answer':
   usd=((pt-cached-written)*.10+cached*.01+written*.125+ct*.50)/1e6
   usd_upper=((pt-cached-written)*.10+cached*.01+written*.25+ct*.50)/1e6
   pricing='OpenAI Standard short-context; 30m cache write (12h upper bound recorded)'
   if body.get('service_tier')not in(None,'default'):unknown.append(str(f.relative_to(ROOT)))
  else:
   req=json.loads((run/f.name.replace('_response','_request')).read_text());dt=datetime.datetime.fromisoformat(req['started_at']);peak=dt.weekday()<5 and(1<=dt.hour<4 or 6<=dt.hour<10)
   # Chinese public holidays could also make weekday peak windows off-peak.
   # This run is on a weekend: off-peak is unambiguous under published rules.
   if peak:unknown.append(str(f.relative_to(ROOT)))
   multiplier=2 if peak else 1
   usd=((pt-cached)*.15+cached*.003+ct*.60)*multiplier/1e6;usd_upper=usd
   pricing='DeepSeek off-peak weekend rates; reasoning already in completion_tokens'
  costs.append({'path':str(f.relative_to(ROOT)),'role':role,'requested_model':{'answer':'gpt-6-luna','judge':'deepseek-flash'}[role],'served_model':model,'usage':u,'list_cost_usd_30m':usd,'list_cost_usd_12h_upper':usd_upper,'basis':pricing})
 failures=[str(f.relative_to(ROOT))for f in run.glob('http_*_failure.json')]
 result={'http_status_counts':dict(calls),'served_model_counts':dict(models),'reported_usage_totals':{k:dict(v)for k,v in totals.items()},'list_cost_usd_30m':sum(c['list_cost_usd_30m']for c in costs),'list_cost_usd_12h_upper':sum(c['list_cost_usd_12h_upper']for c in costs),'invoice_charge_usd':None,'successful_calls_without_full_cost_information':unknown,'transport_failures':failures,'http_errors':errors,'calls':costs,'note':'List-price conversion from actual API usage, not an invoice. Failed responses without usage are not assigned invented token counts.'}
 result['cost_by_role']={role:sum(c['list_cost_usd_30m']for c in costs if c['role']==role)for role in totals}
 return result

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--run');a=ap.parse_args()
 run=ROOT/(a.run or json.loads((DOC/'run_latest.json').read_text())['run_dir']);outcome=json.loads((run/'outcome.json').read_text());assert outcome['complete'],outcome
 data={p.stem:json.loads(p.read_text())for p in sorted(DATA.glob('*.json'))};rows=[]
 for f in sorted(run.glob('*_rows.jsonl')):
  rows.extend(json.loads(line)for line in f.read_text().splitlines())
 assert len(rows)==764 and len({(r['scenario_id'],r['turn'],r['kind'])for r in rows})==764
 for s in data.values():
  for t in s['turns']:
   for kind in ['knowledge','grounded']:assert any(r['scenario_id']==s['scenario_id']and r['turn']==t['turn']and r['kind']==kind for r in rows)
 summaries={};correct=[];difficult=[]
 for kind in ['knowledge','grounded']:
  rs=[r for r in rows if r['kind']==kind]
  summaries[kind]={'all':metrics(rs,data),'by_scenario':{sid:metrics([r for r in rs if r['scenario_id']==sid],data)for sid in data},'by_question_type':{qt:metrics([r for r in rs if data[r['scenario_id']]['turns'][r['turn']]['type']==qt],data)for qt in sorted({t['type']for s in data.values()for t in s['turns']})},'by_turn_type':{tt:metrics([r for r in rs if r['turn_type']==tt],data)for tt in sorted({t['turn_type']for s in data.values()for t in s['turns']})}}
  for r in rs:
   t=data[r['scenario_id']]['turns'][r['turn']];acc=main_accuracy(t,r);item={'scenario_id':r['scenario_id'],'turn':r['turn'],'kind':kind,'accuracy_main':acc,'accuracy_all':r['accuracy'],'question':t['question'],'standalone_question':t['standalone_question'],'reference_answer':t['answer'],'response':r['response'],'empty':r['empty'],'finish_reason':r['finish_reason']}
   if acc==1:correct.append(item)
   else:
    item['classification']='unusable_empty_or_judge_failure'if acc is None else'unknown_or_not_found'if r.get('unknown')or r.get('not_found')else'all_main_facts_wrong'if acc==0 else'partially_correct'
    difficult.append(item)
 save=lambda n,v:(DOC/n).write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n')
 save('metrics.json',summaries);save('correct_items.json',correct);save('difficult_items.json',difficult);save('usage_cost.json',usage_cost(run))
 with(DOC/'closed_book.jsonl').open('w')as f:
  for row in rows:f.write(json.dumps(row,ensure_ascii=False)+'\n')
 copies=DOC/'scored_scenarios';copies.mkdir(exist_ok=True)
 for p in sorted((run/'scenarios').glob('*.json')):
  scored=json.loads(p.read_text());bare=json.loads(p.read_text())
  for t in bare['turns']:
   t.pop('closed_book_knowledge',None);t.pop('closed_book_grounded',None)
  assert bare==data[p.stem],f'Unexpected candidate content change: {p.name}'
  assert scored['status']=='draft'
  (copies/p.name).write_bytes(p.read_bytes())
 files=[p for p in run.rglob('*')if p.is_file()]
 save('run_artifacts_manifest.json',[{'path':str(p.relative_to(ROOT)),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}for p in sorted(files)])
 save('completion.json',{'completed':True,'run_dir':str(run.relative_to(ROOT)),'scenarios':20,'turns':382,'checks':len(rows),'modes':['knowledge','grounded'],'candidate_status':'draft','human_review_performed_at_closed_book_execution':False,**review_metadata(load_review_status(ROOT)),'raw_logs_ignored_by_git_but_preserved_locally':True,'original_data_modified':False})
 print(json.dumps({k:v['all']for k,v in summaries.items()},ensure_ascii=False))

if __name__=='__main__':main()
