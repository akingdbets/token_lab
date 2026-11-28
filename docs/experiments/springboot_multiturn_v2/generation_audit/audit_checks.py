"""Read-only generation audit; writes evidence.json in this audit folder only.
Requires local native logs and cached o200k_base. Never runs generation or Replay.
"""
from pathlib import Path
import json,collections,hashlib,subprocess,sys,re,statistics,copy,socket,ast
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[4];sys.path.insert(0,str(ROOT/'src'))
from config import CFG
from corpus import load_corpus
from multiturn.scenario_gen import load_gen_prompt,build_messages,parse_json
from multiturn.scenario_v2 import fill_derived,validate_scenario_v2,check_grounding_v2,recall_distance,topic_warnings
from multiturn.prompt import load_mt_prompt
import tiktoken
ENC=tiktoken.get_encoding('o200k_base')
OUT=ROOT/'docs/experiments/springboot_multiturn_v2/generation_audit'
BASE='d92aa4048011a61eebbcba2cbeb66ad261c5e905'
# Audit must never make network/model calls, even if a cache is missing.
network_block=patch.object(socket.socket,'connect',side_effect=RuntimeError('Network disabled during generation audit'));network_block.start()
def sha(b):return hashlib.sha256(b).hexdigest()
def git(ref,path):return subprocess.check_output(['git','show',f'{ref}:{path}'],cwd=ROOT)
def js(ref,path):return json.loads(git(ref,path))
def datasets(domain,ref=None):
 ps=sorted((ROOT/'data/evalsets'/domain).glob('*.json'))
 return [js(ref,str(p.relative_to(ROOT))) if ref else json.loads(p.read_text()) for p in ps]
def load(domain):
 with patch.object(CFG,'openwiki_dir',ROOT/'data/openwiki'/domain),patch('corpus.count_tokens',lambda _:0):return load_corpus()
corpora={'fa':load('en'),'sb':load('springboot-en')}
fast=datasets('multiturn-v2');early=datasets('multiturn-v2','ead6f6d')
for i in range(2):early[i]=js('6afa558',f'data/evalsets/multiturn-v2/{fast[i]["scenario_id"]}.json')
sb0=datasets('springboot-multiturn-v2','351041b');sb=datasets('springboot-multiturn-v2')
bundles={d:json.loads((ROOT/'docs/experiments'/p/'bundles.json').read_text()) for d,p in [('fa','multiturn_v2'),('sb','springboot_multiturn_v2')]}
pf,ps=load_gen_prompt('v3'),load_gen_prompt('springboot_v3')
codepaths=['src/multiturn/scenario_gen.py','src/multiturn/scenario_v2.py','src/multiturn/scenario.py','src/prompts/mt_scenario_gen_v3.md','src/prompts/mt_scenario_gen_v2.md','src/prompts/mt_scenario_gen_springboot_v3.md','scripts/springboot_codex_generate.py','docs/experiments/multiturn_v2/bundles.json','docs/experiments/springboot_multiturn_v2/bundles.json','src/multiturn/prompt.py','src/llm.py','src/multiturn/replay.py']
proof={'baseline':BASE,'files':{},'prompt':{'fastapi':pf['sha256_full'],'springboot':ps['sha256_full'],'repair_identical':pf['repair']==ps['repair'],'runtime_fastapi_mentions':{k:ps[k].count('FastAPI') for k in ['system','user','repair']}}}
for path in codepaths:
 b=(ROOT/path).read_bytes();snapshot={}
 for ref in ['1519396','ead6f6d','fdadcd4','351041b',BASE]:
  p=subprocess.run(['git','show',f'{ref}:{path}'],capture_output=True,cwd=ROOT)
  if p.returncode==0:snapshot[ref]=sha(p.stdout)
 proof['files'][path]={'sha256':sha(b),'snapshot_sha256':snapshot}
# Artifact inventory: existing logs are read only; do not run a model/CLI session.
artifact_map=json.loads((ROOT/'docs/experiments/springboot_multiturn_v2/codex/local_run_artifacts.json').read_text())
missing=[];mismatch=[]
for path,h in artifact_map.items():
 p=ROOT/path
 if not p.exists():missing.append(path)
 elif sha(p.read_bytes())!=h:mismatch.append(path)
proof['artifact_hash_inventory']={'count':len(artifact_map),'missing':missing,'mismatch':mismatch}
runs=[];allmethod=collections.Counter();allitems=collections.Counter();native_usage=collections.Counter()
for s in sb0:
 run=ROOT/'results/springboot_codex'/s['generation']['run_id'];bid=s['scenario_id'];b=bundles['sb'][bid]
 expected=build_messages(ps,bid,b['topic'],b['pages'],corpora['sb'])
 saved=json.loads((run/'prompt.json').read_text());check=json.loads((run/'checks.json').read_text());sess=json.loads((run/'session.json').read_text())
 requests=[json.loads(p.read_text()) for p in sorted(run.glob('request_*.json'))];responses=[json.loads(p.read_text()) for p in sorted(run.glob('response_*.json'))]
 loc={};users=[];agents=[];user_times=[];agent_times=[];turns=[];events=[];rpcstart=None;usage_events=[];server_requests=[]
 for line_no,line in enumerate((run/'events.jsonl').read_text().splitlines(),1):
  e=json.loads(line);method=e.get('method','rpc_result');allmethod[method]+=1
  if isinstance(e.get('result'),dict) and 'instructionSources' in e['result']:rpcstart=e['result'];loc['thread_start_result']=line_no
  if method=='item/completed':
   it=e['params']['item'];allitems[it['type']]+=1
   if it['type']=='userMessage':user_times.append(it.get('startedAtMs'));users.append(''.join(c.get('text','') for c in it.get('content',[])))
   if it['type']=='agentMessage':agent_times.append(it.get('completedAtMs'));agents.append(it.get('text',''))
  if method=='turn/completed':turns.append(e['params']['turn']['status']);loc.setdefault('turn_completed',[]).append(line_no)
  if method=='thread/tokenUsage/updated':usage_events.append(e['params']['tokenUsage'])
  if 'method' in e and 'id' in e:server_requests.append({'method':e['method'],'line':line_no})
  if method=='rpc_result' and isinstance(e.get('result'),dict) and 'userAgent' in e['result']:loc['cli_user_agent']=e['result']['userAgent'].split(' (')[0]
 reqmatches=[];repair_matches=[]
 for n,r in enumerate(requests):
  reqmatches.append(r['messages']==expected if n==0 else r['messages'][:-2]==requests[n-1]['messages'] and r['messages'][-2]['content']==responses[n-1]['text'])
  if n>0:repair_matches.append(r['messages'][-1]['content']==ps['repair'].format(errors='\n'.join(check['attempts'][n-1]['schema_errors'])))
  u=responses[n].get('codex_usage',{}).get('last',{})
  native_usage.update({k:v for k,v in u.items() if isinstance(v,int)})
 last=fill_derived(parse_json(responses[-1]['text']));last['generation']=s['generation'];last['status']='draft'
 errors=validate_scenario_v2(last);ground=check_grounding_v2(last,corpora['sb'])
 runs.append({'scenario_id':bid,'run':str(run.relative_to(ROOT)),'attempts':len(requests),'schema_errors_initial':check['attempts'][0]['schema_errors'],'final_schema_errors':errors,'grounding_errors':ground,'prompt_hash_matches':saved['sha256']==ps['sha256_full'],'prompt_messages_exact':saved['messages']==expected,'request_history_matches':reqmatches,'repair_matches':repair_matches,'events_user_text_matches':[u==r['messages'][-1]['content'] for u,r in zip(users,requests)],'events_agent_text_matches':[u==r['text'] for u,r in zip(agents,responses)],'first_user_started_ms':user_times[0],'last_agent_completed_ms':agent_times[-1],'event_user_count':len(users),'event_agent_count':len(agents),'completed_turn_statuses':turns,'recomputed_schema_errors_match_checks':[validate_scenario_v2(fill_derived(parse_json(r['text'])))==a['schema_errors'] for r,a in zip(responses,check['attempts'])],'parsed_last_response_matches_351041b':last==s,'session':sess,'event_model_context_windows':sorted({u.get('modelContextWindow') for u in usage_events if u.get('modelContextWindow')}),'server_tool_requests':server_requests,'log_locations':loc,'output_bundle_matches_input':s['bundle']==b['pages'],'bundle_pages':len(b['pages']),'document_blocks_exact':len(b['pages']) if saved['messages']==expected else 0})
proof['code_function_lines']={}
for path in ['src/multiturn/scenario_gen.py','src/multiturn/scenario_v2.py','scripts/springboot_codex_generate.py']:
 proof['code_function_lines'][path]={n.name:[n.lineno,n.end_lineno] for n in ast.walk(ast.parse((ROOT/path).read_text())) if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))}
proof['sample_gate_timing']={'samples_last_completed_ms':max(r['last_agent_completed_ms'] for r in runs[:2]),'remaining_first_started_ms':min(r['first_user_started_ms'] for r in runs[2:]),'two_samples_finished_before_remaining':max(r['last_agent_completed_ms'] for r in runs[:2])<min(r['first_user_started_ms'] for r in runs[2:])}
proof['springboot_runs']=runs;proof['native_event_methods']=dict(allmethod);proof['completed_item_types']=dict(allitems);proof['native_codex_usage_not_API_billing']=dict(native_usage)
proof['fastapi_raw_run_search']={'checked':['results/scenario_gen/ (worktree)','../../results/scenario_gen/ (project root)'],'found':False,'run_ids':[s['generation']['run_id'] for s in fast]}
# Table computations use local tokenization, no model calls. Same history definition as scenario_report/ratio_overflow.
def distribution(vals):return {'min':min(vals),'median':statistics.median(vals),'max':max(vals),'mean':round(statistics.mean(vals),2)}
def metrics(ds,domain):
 c=corpora[domain];prompt=load_mt_prompt('v2',domain='Spring Boot' if domain=='sb' else None)
 rows=[];faults={'bundle_not_exact_once':[],'outside_bundle':[],'more_than_two_pages':[],'followup_not_previous':[],'followup_attaches':[],'new_followup_user_fact_count_proxy_not_value_count':[],'example_doc_share_under_third':[]};allquote=0;longquote=0
 for s in ds:
  turns=s['turns'];attached=[p for t in turns for p in t['evidence_pages']];counts=collections.Counter(attached)
  bad={p:counts[p] for p in s['bundle'] if counts[p]!=1}
  if bad:faults['bundle_not_exact_once'].append({'scenario_id':s['scenario_id'],'pages':bad})
  outside=sorted(set(attached)-set(s['bundle']))
  if outside:faults['outside_bundle'].append({'scenario_id':s['scenario_id'],'pages':outside})
  for t in turns:
   if len(t['evidence_pages'])>2:faults['more_than_two_pages'].append([s['scenario_id'],t['turn']])
   if t['turn_type']=='followup' and t['turn']-1 not in t['depends_on']:faults['followup_not_previous'].append([s['scenario_id'],t['turn']])
   if t['turn_type']=='followup' and t['evidence_pages']:faults['followup_attaches'].append([s['scenario_id'],t['turn']])
  metas=[m for t in turns for m in t.get('fact_meta',[])];src=collections.Counter(m['source'] for m in metas);tag=collections.Counter(x for m in metas for x in m['tags'])
  recall=[recall_distance(t) for t in turns if t['turn_type']=='recall'];synth=[len(set(t['depends_on'])) for t in turns if t['turn_type']=='synthesis']
  rs=collections.Counter(m['source'] for t in turns if t['turn_type'] in ['recall','synthesis'] for m in t['fact_meta'])
  ex=sum(m['source']=='doc' and 'example' in m['tags'] for m in metas)
  intro=sum(m['source']=='user' for t in turns if t['turn_type'] in ['new','followup'] for m in t['fact_meta'])
  if not 3<=intro<=5:faults['new_followup_user_fact_count_proxy_not_value_count'].append([s['scenario_id'],intro])
  if src['doc'] and ex/src['doc']<1/3:faults['example_doc_share_under_third'].append([s['scenario_id'],ex,src['doc']])
  usermessages=[prompt.user_message(t,c) for t in turns]
  last_hist=sum(len(ENC.encode(msg))+len(ENC.encode(t['answer'])) for msg,t in zip(usermessages[:-1],turns[:-1]))
  for t in turns:
   for e in t['evidence']+t.get('alt_evidence',[]):allquote+=1;longquote+=len(e['quote'])>=200
  rows.append({'scenario_id':s['scenario_id'],'turns':len(turns),'bundle_pages':len(s['bundle']),'bundle_doc_tokens':sum(len(ENC.encode(c.get(p).text)) for p in s['bundle']),'attached_pages':len(attached),'attachment_turns':[t['turn'] for t in turns if t['evidence_pages']],'attachment_order':[{'turn':t['turn'],'pages':t['evidence_pages']} for t in turns if t['evidence_pages']],'final_reference_history_tokens':last_hist,'facts':len(metas),'sources':dict(src),'setup':tag['setup'],'example_doc':ex,'tags':dict(tag),'recall_distances':recall,'synthesis_dependency_counts':synth,'recall_synthesis_sources':dict(rs),'new_followup_user_fact_count_not_value_count':intro,'schema_errors_under_current_v3':validate_scenario_v2(s),'grounding_errors_under_current_validator':check_grounding_v2(s,c)})
 total=lambda k:sum(r[k] for r in rows)
 return {'scenarios':len(ds),'turns':total('turns'),'turn_types':dict(collections.Counter(t['turn_type'] for s in ds for t in s['turns'])),'question_types':dict(collections.Counter(t['type'] for s in ds for t in s['turns'])),'facts':total('facts'),'setup':total('setup'),'setup_ratio':round(total('setup')/total('facts'),6),'sources':dict(sum((collections.Counter(r['sources']) for r in rows),collections.Counter())),'recall_synthesis_sources':dict(sum((collections.Counter(r['recall_synthesis_sources']) for r in rows),collections.Counter())),'bundle_size':distribution([r['bundle_pages'] for r in rows]),'bundle_doc_tokens':distribution([r['bundle_doc_tokens'] for r in rows]),'history':distribution([r['final_reference_history_tokens'] for r in rows]),'quote_count':allquote,'quotes_at_least_200_chars':longquote,'additional_prompt_rule_observations':faults,'per_scenario':rows}
proof['transport_observations']={'all_sessions':len(runs),'completed_turns':sum(r['attempts'] for r in runs),'schema_repairs':sum(r['attempts']-1 for r in runs),'tool_server_requests':sum(len(r['server_tool_requests']) for r in runs),'compaction_events':sum(v for k,v in allmethod.items() if 'compact' in k.lower()),'outgoing_RPC_parameters_fully_logged':False,'system_instruction_wire_echo_available':False}
proof['datasets']={'fastapi_earliest_archived_composite':metrics(early,'fa'),'fastapi_final':metrics(fast,'fa'),'springboot_generated_351041b':metrics(sb0,'sb'),'springboot_current_d92aa404':metrics(sb,'sb')}
proof['fastapi_archive_definition']='Samples: 6afa558 (v2, pre-v3 manual edits); remaining18: ead6f6d (first tracked v3 drafts, already closed-book annotations). Not a raw-response archive.'
proof['protected_dataset_sha256']={str(p.relative_to(ROOT)):sha(p.read_bytes()) for domain in ['multiturn-v2','springboot-multiturn-v2'] for p in sorted((ROOT/'data/evalsets'/domain).glob('*.json'))}
assert not missing and not mismatch
assert all(r['prompt_messages_exact'] and r['prompt_hash_matches'] and r['output_bundle_matches_input'] and r['parsed_last_response_matches_351041b'] and all(r['recomputed_schema_errors_match_checks']) and all(r['events_user_text_matches']) and all(r['events_agent_text_matches']) for r in runs)
OUT.mkdir(exist_ok=True,parents=True);(OUT/'evidence.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2)+'\n')
print('Hash inventory',proof['artifact_hash_inventory']);print('26 run checks:',all(r['prompt_messages_exact'] and all(r['request_history_matches']) and all(r['repair_matches']) and all(r['events_user_text_matches']) and all(r['events_agent_text_matches']) and r['parsed_last_response_matches_351041b'] for r in runs))
for name,m in proof['datasets'].items():print(name,{k:v for k,v in m.items() if k not in ['per_scenario','additional_prompt_rule_observations']});print('EXTRA RULES',m['additional_prompt_rule_observations'])
