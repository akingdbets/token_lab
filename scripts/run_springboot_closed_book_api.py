"""Audited reuse of FastAPI closed_book_v2; no changes to original evalsets.

Explicit root ANSWER/JUDGE credentials, exact requested models, no generic key
fallback. HTTP bodies are preserved without authentication headers or secrets.
"""
from __future__ import annotations
import argparse,concurrent.futures,contextlib,datetime,hashlib,json,os,subprocess,sys,threading,time
from pathlib import Path
from unittest.mock import patch
from urllib.parse import urlsplit
import requests
from dotenv import dotenv_values
ROOT=Path(__file__).resolve().parents[1]
PROJECT=ROOT.parent.parent
DATA=ROOT/'data/evalsets/springboot-multiturn-v2-api'
DOC=ROOT/'docs/experiments/springboot_multiturn_v2/closed_book_api'
MODELS={'answer':'gpt-6-luna','judge':'deepseek-flash'}

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def credentials():
 env=dotenv_values(PROJECT/'.env')
 for role in MODELS:
  for suffix in ['BACKEND','BASE_URL','API_KEY']:
   key=f'{role.upper()}_{suffix}'
   if not env.get(key):raise ValueError(f'Missing explicit {key}')
   os.environ[key]=env[key]
  if env[f'{role.upper()}_BACKEND']!='openai':raise ValueError(f'{role} requires explicit openai-compatible backend')
  u=urlsplit(env[f'{role.upper()}_BASE_URL'])
  if u.username or u.password or u.query or u.fragment:raise ValueError('Credential-bearing URL forbidden')
  os.environ[f'{role.upper()}_MODEL']=MODELS[role]
 for key in ['LLM_API_KEY','GEN_API_KEY']:os.environ[key]=''
 os.environ['TOKENIZER']='tiktoken:o200k_base';os.environ['TIKTOKEN_CACHE_DIR']='/private/tmp/tokenlab-tiktoken'
 os.environ['LLM_SEED']=env.get('LLM_SEED')or'42'
 return env

class Audit:
 def __init__(self,run,keys):self.run=run;self.keys=keys;self.lock=threading.Lock();self.counter=0;self.local=threading.local();self.events=[]
 def clean(self,v):
  if isinstance(v,str):
   for key in self.keys:v=v.replace(key,'[REDACTED]')
   return v
  if isinstance(v,dict):return{k:self.clean(x)for k,x in v.items()if k.lower()not in ['authorization','api_key','access_token']}
  if isinstance(v,list):return[self.clean(x)for x in v]
  return v
 def write(self,path,obj):
  with path.open('x')as f:json.dump(self.clean(obj),f,ensure_ascii=False,indent=2);f.write('\n')
 def post(self,real,url,*args,**kw):
  payload=kw.get('json')or{};role=next((r for r,m in MODELS.items()if m==payload.get('model')),None)
  if role is None:raise ValueError('Unexpected model request; no fallback allowed')
  ctx=getattr(self.local,'context',{})
  if role=='answer':
   if payload.get('messages')!=ctx.get('expected_messages'):raise ValueError('Answer payload differs from original no-doc/no-history prompt')
  with self.lock:n=self.counter;self.counter+=1
  prefix=f'http_{n:05}';started=time.monotonic()
  self.write(self.run/(prefix+'_request.json'),{'number':n,'role':role,'url':url,'context':{k:v for k,v in ctx.items()if k!='expected_messages'},'payload':payload,'started_at':datetime.datetime.now(datetime.timezone.utc).isoformat()})
  try:
   r=real(url,*args,**kw)
   try:body=r.json()
   except ValueError:body=r.text
   record={'number':n,'role':role,'status':r.status_code,'request_id':r.headers.get('x-request-id'),'elapsed_seconds':round(time.monotonic()-started,4),'body':body}
   self.write(self.run/(prefix+'_response.json'),record)
   with self.lock:self.events.append({'number':n,'role':role,'status':r.status_code})
   return r
  except Exception as e:
   self.write(self.run/(prefix+'_failure.json'),{'number':n,'role':role,'error_type':type(e).__name__,'error':str(e),'billing_status':'unknown if transport failed after sending','elapsed_seconds':time.monotonic()-started})
   raise

class Rows(list):
 def __init__(self,path,audit):super().__init__();self.path=path;self.audit=audit
 def append(self,row):
  super().append(row)
  with self.path.open('a')as f:f.write(json.dumps(self.audit.clean(row),ensure_ascii=False)+'\n');f.flush()

def setup():
 env=credentials();DOC.mkdir(exist_ok=True)
 run=ROOT/'results/closed_book_springboot_api'/datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%S%fZ');run.mkdir(parents=True)
 audit=Audit(run,[env['ANSWER_API_KEY'],env['JUDGE_API_KEY']])
 return env,run,audit

def preflight(env,run,audit):
 checks=[]
 for role,model in MODELS.items():
  url=env[f'{role.upper()}_BASE_URL'].rstrip('/')+'/v1/models'
  rec={'role':role,'requested_model':model,'endpoint':url,'authorized':True,'authorization':'user explicitly approved Judge; Answer authorization retained'}
  try:
   r=requests.get(url,headers={'Authorization':'Bearer '+env[f'{role.upper()}_API_KEY']},timeout=60)
   try:body=r.json()
   except ValueError:body=r.text
   ids=[x.get('id')for x in body.get('data',[])if isinstance(x,dict)]if isinstance(body,dict)else[]
   rec.update(status=r.status_code,model_supported=model in ids,body=body)
  except Exception as e:rec.update(status=None,model_supported=False,error_type=type(e).__name__,error=str(e))
  audit.write(run/f'preflight_{role}.json',rec);checks.append(rec)
 ready=all(c.get('status')==200 and c['model_supported']for c in checks)
 result={'ready':ready,'run_dir':str(run.relative_to(ROOT)),'checks':[{k:v for k,v in c.items()if k!='body'}for c in checks]}
 audit.write(run/'preflight.json',result)
 with(DOC/'preflight_latest.json').open('w')as f:json.dump(audit.clean(result),f,ensure_ascii=False,indent=2);f.write('\n')
 print(json.dumps(audit.clean(result),ensure_ascii=False),flush=True)
 return ready

def execute(run,audit,workers):
 sys.path.insert(0,str(ROOT/'src'))
 from multiturn import closed_book_v2 as cb
 from multiturn.prompt import load_mt_prompt
 from config import CFG
 from dataset_builder import CLOSED_BOOK_PROMPT
 prompt=load_mt_prompt(cb.ANSWER_PROMPT_VERSION,domain='Spring Boot')
 files=sorted(DATA.glob('*.json'));assert len(files)==20
 original={p.name:sha(p)for p in files}
 copies=run/'scenarios';copies.mkdir()
 for p in files:(copies/p.name).write_bytes(p.read_bytes())
 context=threading.local()
 old_knowledge,old_grounded=cb.check_knowledge,cb.check_grounded
 def knowledge(t,sid,answer,judge):
  audit.local.context={'scenario_id':sid,'turn':t['turn'],'kind':'knowledge','expected_messages':[{'role':'user','content':CLOSED_BOOK_PROMPT.format(q=t['standalone_question'])}]}
  return old_knowledge(t,sid,answer,judge)
 def grounded(t,answer,judge,prompt):
  audit.local.context={'scenario_id':context.sid,'turn':t['turn'],'kind':'grounded','expected_messages':cb.grounded_messages(t,prompt)}
  return old_grounded(t,answer,judge,prompt)
 audit.write(run/'provenance.json',{'git_commit':subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),'entrypoint':'src/multiturn/closed_book_v2.py::check_scenario','reference_sha256':sha(ROOT/'src/multiturn/closed_book_v2.py'),'input_hashes':original,'models':MODELS,'answer_prompt_version':prompt.version,'answer_prompt_hash':prompt.sha256,'answer_prompt_base_hash':prompt.base_sha256,'domain':'Spring Boot','judge_version':cb.JUDGE_VERSION,'workers':workers,'basic_max_attempts':CFG.max_retries,'network_retry_waits':list(CFG.network_retry_waits),'credential_source':'explicit root .env ANSWER_*/JUDGE_*; user Judge authorization confirmed; generic keys disabled','original_data_mutated':False})
 def one(path):
  s=json.loads(path.read_text());sid=s['scenario_id'];context.sid=sid
  answer,judge=cb.make_llms();assert answer.model==MODELS['answer']and judge.model==MODELS['judge']
  rows=Rows(run/f'{sid}_rows.jsonl',audit)
  try:
   summary=cb.check_scenario(s,answer,judge,run.name,rows,prompt)
   audit.write(run/f'{sid}_outcome.json',{'completed':True,'summary':summary,'answer_settings':answer.sampling_info(),'judge_settings':judge.sampling_info()})
   print(f'{sid}: completed {len(rows)} checks',flush=True);return True
  except Exception as e:
   audit.write(run/f'{sid}_outcome.json',{'completed':False,'error_type':type(e).__name__,'error':str(e),'completed_checks':len(rows),'answer_settings':answer.sampling_info(),'judge_settings':judge.sampling_info()})
   print(f'{sid}: failed {type(e).__name__}; logs preserved',flush=True);return False
  finally:path.write_text(json.dumps(audit.clean(s),ensure_ascii=False,indent=1))
 real=requests.post
 with patch.object(requests,'post',lambda url,*a,**kw:audit.post(real,url,*a,**kw)),patch.object(cb,'check_knowledge',knowledge),patch.object(cb,'check_grounded',grounded):
  # One actual scenario verifies both model calls before starting parallel work.
  first=one(copies/files[0].name)
  if first:
   with concurrent.futures.ThreadPoolExecutor(max_workers=workers)as ex:results=[first]+list(ex.map(one,[copies/p.name for p in files[1:]]))
  else:results=[False]
 assert all(sha(p)==original[p.name]for p in files)
 summary={'run_dir':str(run.relative_to(ROOT)),'completed_scenarios':sum(results),'attempted_scenarios':len(results),'complete':len(results)==20 and all(results),'http_requests':audit.counter,'original_data_unchanged':True}
 audit.write(run/'outcome.json',summary)
 with(DOC/'run_latest.json').open('w')as f:json.dump(summary,f,ensure_ascii=False,indent=2);f.write('\n')
 print(json.dumps(summary),flush=True)
 return summary['complete']

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--preflight-only',action='store_true');ap.add_argument('--workers',type=int,default=4);a=ap.parse_args()
 env,run,audit=setup()
 if not preflight(env,run,audit):return 2
 if a.preflight_only:return 0
 return 0 if execute(run,audit,a.workers)else 1

if __name__=='__main__':raise SystemExit(main())
