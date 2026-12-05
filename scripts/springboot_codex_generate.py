"""Personal ChatGPT-authenticated Codex CLI app-server generation; no API keys.
Reuses frozen v3 prompt and validators. Never overwrites an existing draft/run.
"""
from __future__ import annotations
import argparse,hashlib,json,os,queue,shutil,subprocess,sys,threading,time
from datetime import datetime,timezone
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
os.environ['OPENWIKI_DIR']=str(ROOT/'data/openwiki/springboot-en')
os.environ['TOKENIZER']='tiktoken:o200k_base'
MODEL='gpt-6.1-sol'
DATA=ROOT/'data/evalsets/springboot-multiturn-v2'
BUNDLES=ROOT/'docs/experiments/springboot_multiturn_v2/bundles.json'
def save(p,x):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n')
def clean_env():
 return {k:os.environ[k] for k in ('HOME','PATH','USER','LOGNAME','TMPDIR','LANG','LC_ALL','TERM','CODEX_HOME') if k in os.environ}
class Session:
 def __init__(self,run):
  self.run=run;self.q=queue.Queue();self.ident=0
  self.stderr=(run/'stderr.log').open('x');self.events=(run/'events.jsonl').open('x')
  cmd=[shutil.which('codex'),'app-server','-c','forced_login_method="chatgpt"','-c','model_provider="openai"','-c','project_doc_max_bytes=0','-c','features.shell_tool=false','-c','features.unified_exec=false','-c','features.plugins=false','-c','features.multi_agent=false','-c','web_search="disabled"']
  save(run/'command.json',{'argv':cmd,'environment_keys':sorted(clean_env()),'api_keys_forwarded':False})
  self.p=subprocess.Popen(cmd,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=self.stderr,text=True,env=clean_env(),cwd=run,bufsize=1)
  def read():
   for line in self.p.stdout:
    try:self.q.put(json.loads(line))
    except ValueError:pass
   self.q.put({'process_exited':True})
  threading.Thread(target=read,daemon=True).start()
  self.rpc('initialize',{'clientInfo':{'name':'tokenlab_personal_generation','version':'1.0.0'}})
  self.send({'method':'initialized','params':{}})
  account=self.rpc('account/read',{'refreshToken':False},private=True).get('account') or {}
  if account.get('type')!='chatgpt':raise RuntimeError('ChatGPT authentication required; no API fallback')
  if account.get('planType') not in ('plus','pro','prolite','promax','free','go'):raise RuntimeError('Personal-plan verification failed')
  self.auth={'type':account['type'],'plan_type':account['planType'],'workspace_named':bool(account.get('workspaceName'))}
  save(run/'auth.json',self.auth)
 def send(self,d):self.p.stdin.write(json.dumps(d)+'\n');self.p.stdin.flush()
 def get(self,timeout=1800,private=False):
  d=self.q.get(timeout=timeout)
  if d.get('process_exited'):raise RuntimeError('Codex app-server exited; see stderr')
  if not private:self.events.write(json.dumps(d,ensure_ascii=False)+'\n');self.events.flush()
  if 'method' in d and 'id' in d:
   self.send({'id':d['id'],'error':{'code':-32601,'message':'Tools/approval requests are not permitted for dataset generation'}})
  return d
 def rpc(self,method,params,private=False):
  self.ident+=1;i=self.ident;self.send({'id':i,'method':method,'params':params})
  while True:
   d=self.get(private=private)
   if d.get('id')==i:
    if 'error' in d:raise RuntimeError(json.dumps(d['error']))
    return d['result']
 def start(self,system):
  self.thread=self.rpc('thread/start',{'model':MODEL,'modelProvider':'openai','cwd':str(self.run),'ephemeral':True,'sandbox':'read-only','approvalPolicy':'never','baseInstructions':system,'developerInstructions':'','config':{'project_doc_max_bytes':0,'features.shell_tool':False,'features.unified_exec':False,'features.plugins':False}})
  if self.thread['model']!=MODEL or self.thread['modelProvider']!='openai':raise RuntimeError('Resolved model mismatch; refusing fallback')
  save(self.run/'session.json',{k:self.thread.get(k) for k in ('model','modelProvider','reasoningEffort','sandbox','instructionSources')})
 def turn(self,text,n):
  self.rpc('turn/start',{'threadId':self.thread['thread']['id'],'model':MODEL,'input':[{'type':'text','text':text,'text_elements':[]}]})
  messages=[];usage=None
  while True:
   d=self.get();method=d.get('method');params=d.get('params',{})
   if method=='item/completed':
    item=params.get('item',{})
    if item.get('type')=='agentMessage':messages.append(item.get('text',''))
   if method=='thread/tokenUsage/updated':usage=params.get('tokenUsage')
   if method=='turn/completed':
    turn=params['turn']
    if turn['status']!='completed':raise RuntimeError('Codex turn failed: '+json.dumps(turn.get('error')))
    final='\n'.join(messages)
    if not final:raise RuntimeError('Completed without a final agent message')
    save(self.run/f'response_{n}.json',{'text':final,'selected_model':MODEL,'provider_served_snapshot':None,'codex_usage':usage,'api_usage':None,'api_cost_usd':None,'billing':'chatgpt_plan','status':'completed'})
    return final
 def close(self):
  self.p.terminate()
  try:self.p.wait(timeout=10)
  except subprocess.TimeoutExpired:self.p.kill();self.p.wait()
  self.events.close();self.stderr.close()
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--stage',choices=['samples','remaining'],default='samples');ap.add_argument('--workers',type=int,default=1);a=ap.parse_args()
 # Never load .env or instantiate the API LLM. Corpus tokenization is local.
 if (ROOT/'.env').exists():raise RuntimeError('Refusing implicit .env loading in this worktree')
 from corpus import load_corpus
 from multiturn.scenario_gen import load_gen_prompt,build_messages,parse_json
 from multiturn.scenario_v2 import fill_derived,validate_scenario_v2,check_grounding_v2
 corpus=load_corpus();prompt=load_gen_prompt('springboot_v3');bundles=json.loads(BUNDLES.read_text());ids=list(bundles)
 if a.stage=='remaining':
  for bid in ids[:2]:
   p=DATA/f'{bid}.json'
   if not p.exists():raise RuntimeError('Two actual samples are required first')
   s=json.loads(p.read_text())
   if validate_scenario_v2(s)+check_grounding_v2(s,corpus):raise RuntimeError('Samples have validation errors')
 def one(bid):
  output=DATA/f'{bid}.json'
  if output.exists():
   s=json.loads(output.read_text());errors=validate_scenario_v2(s)+check_grounding_v2(s,corpus)
   print(bid,'existing draft preserved; validation errors: '+str(len(errors)),flush=True);return
  run=ROOT/'results/springboot_codex'/f'{datetime.now().strftime("%Y%m%d-%H%M%S")}_{bid}';run.mkdir(parents=True,exist_ok=False)
  b=bundles[bid];messages=build_messages(prompt,bid,b['topic'],b['pages'],corpus)
  save(run/'prompt.json',{'messages':messages,'version':prompt['version'],'sha256':prompt['sha256_full']})
  session=Session(run)
  try:
   session.start(messages[0]['content']);attempts=[];s=None
   for n in range(2):
    text=messages[-1]['content'];save(run/f'request_{n}.json',{'messages':messages,'model':MODEL,'seed':None,'temperature':None,'max_tokens':None,'auth':session.auth})
    response=session.turn(text,n)
    try:s=parse_json(response);fill_derived(s);errors=validate_scenario_v2(s)
    except Exception as e:errors=[f'{type(e).__name__}: {e}']
    attempts.append({'attempt':n,'schema_errors':errors})
    if not errors or n==1:break
    messages.extend([{'role':'assistant','content':response},{'role':'user','content':prompt['repair'].format(errors='\n'.join(errors))}])
   ground=check_grounding_v2(s,corpus) if s else ['No parsed scenario']
   report={'scenario_id':bid,'attempts':attempts,'schema_errors':errors,'grounding_errors':ground,'run':str(run),'api_cost_usd':None,'billing':'chatgpt_plan'}
   save(run/'checks.json',report)
   if s:
    s['generation']={'model':MODEL,'served_model':None,'execution_model':session.thread['model'],'backend':'codex_cli_chatgpt','auth':session.auth,'prompt':[prompt['version'],prompt['sha256']],'prompt_sha256':prompt['sha256_full'],'settings':{'reasoning_effort':session.thread.get('reasoningEffort'),'seed':None,'temperature':None,'max_tokens':None},'api_usage':None,'api_cost_usd':None,'run_id':run.name,'attempts':len(attempts),'created_at':datetime.now(timezone.utc).isoformat()};s['status']='draft'
    save(output,s)
   print(json.dumps(report,ensure_ascii=False),flush=True)
   if errors or ground:print(bid,'flagged for source/schema review; no extra generation request',flush=True)
  finally:session.close()
 selected=ids[:2] if a.stage=='samples' else ids[2:]
 if a.workers==1:
  for bid in selected:one(bid)
 else:
  from concurrent.futures import ThreadPoolExecutor
  with ThreadPoolExecutor(max_workers=min(3,max(1,a.workers))) as pool:list(pool.map(one,selected))
if __name__=='__main__':main()
