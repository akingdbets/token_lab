"""Summarize actual HTTP records, usage and local artifact integrity; no calls."""
import collections,datetime,hashlib,json,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'docs/experiments/springboot_multiturn_v2/api_regeneration'
RUNS=ROOT/'results/springboot_api_generation'

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def main():
 calls=[];files=[];preserved=[];provenances=[]
 for run in sorted(RUNS.glob('*Z_*')):
  prov=run/'provenance.json'
  if prov.exists():
   d=json.loads(prov.read_text());provenances.append({'run':str(run.relative_to(ROOT)),**{k:v for k,v in d.items() if k!='protected_hashes'}})
   preserved.append(all((ROOT/p).exists() and sha(ROOT/p)==h for p,h in d['protected_hashes'].items()))
  for p in sorted(run.glob('http_*_request.json')):
   req=json.loads(p.read_text());suffix=p.name.split('_')[1];rp=run/f'http_{suffix}_response.json';fp=run/f'http_{suffix}_failure.json'
   row={'run':str(run.relative_to(ROOT)),'request':str(p.relative_to(ROOT)),'requested_model':req['payload']['model'],'started_at':req['started_at'],'sent_parameters':{k:v for k,v in req['payload'].items() if k!='messages'}}
   if rp.exists():
    r=json.loads(rp.read_text());body=r['body'];usage=body.get('usage') if isinstance(body,dict) else None
    row.update(http_status=r['http_status'],request_id=r['request_id'],response_model=body.get('model') if isinstance(body,dict) else None,
     usage=usage,service_tier=body.get('service_tier') if isinstance(body,dict) else None,response=str(rp.relative_to(ROOT)))
    if usage and usage.get('prompt_tokens') is not None and usage.get('completion_tokens') is not None:
     pd=usage.get('prompt_tokens_details')or{};cache=pd.get('cached_tokens');write=pd.get('cache_write_tokens')
     row['standard_30m_list_cost_usd']=((usage['prompt_tokens']-cache-write)*2+cache*.1+write*2.5+usage['completion_tokens']*10)/1e6 if cache is not None and write is not None else None
    else:row['standard_30m_list_cost_usd']=None
   elif fp.exists():row.update(transport_failure=json.loads(fp.read_text()),http_status=None,standard_30m_list_cost_usd=None)
   else:row.update(pending=True,http_status=None,standard_30m_list_cost_usd=None)
   calls.append(row)
  for p in run.glob('*'):
   if p.is_file():files.append({'path':str(p.relative_to(ROOT)),'sha256':sha(p),'bytes':p.stat().st_size})
 for folder in [ROOT/'results/scenario_gen',RUNS/'batch_remaining']:
  for p in folder.rglob('*'):
   if not p.is_file() or (folder.name=='scenario_gen' and 'sb_api_v3_' not in str(p)):continue
   files.append({'path':str(p.relative_to(ROOT)),'sha256':sha(p),'bytes':p.stat().st_size})
 success=[r for r in calls if r.get('http_status')==200]
 sums={k:sum(r['usage'][k] for r in success if r.get('usage') and r['usage'].get(k)is not None) for k in ['prompt_tokens','completion_tokens','total_tokens']}
 for group,k in [('prompt_tokens_details','cached_tokens'),('prompt_tokens_details','cache_write_tokens'),('completion_tokens_details','reasoning_tokens')]:
  sums[k]=sum((r.get('usage')or{}).get(group,{}).get(k)or 0 for r in success)
 missing_usage=[r['response'] for r in success if not r.get('usage')]
 summary={'updated_at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'http_calls':len(calls),
  'http_status_counts':dict(collections.Counter(str(r['http_status']) for r in calls)),
  'successful_calls':len(success),'served_models':dict(collections.Counter(r.get('response_model') for r in success)),
  'actual_reported_usage_totals':sums,'successful_responses_missing_usage':missing_usage,
  'standard_30m_list_cost_usd':round(sum(r['standard_30m_list_cost_usd']or 0 for r in success),8),
  'calls_without_computable_cost':sum(r.get('standard_30m_list_cost_usd') is None for r in success),
  'pricing_source':'https://developers.openai.com/api/docs/pricing','pricing_checked_date':'2026-11-29',
  'pricing_assumptions':'Standard short-context gpt-6.1-sol; 30m cache write; USD/1M input 2, output 10, cached input .10, cache write 2.50. Not invoice confirmation.',
  'invoice_charge_usd':None,'all_protected_existing_files_preserved':all(preserved),
  'closed_book':{'status':'held_by_explicit_user_request','judge_key_used':False},'calls':calls,'provenances':provenances}
 (OUT/'execution_summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n')
 (OUT/'run_artifacts_manifest.json').write_text(json.dumps(files,ensure_ascii=False,indent=2)+'\n')
 print(json.dumps({k:v for k,v in summary.items() if k not in ['calls','provenances']},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
