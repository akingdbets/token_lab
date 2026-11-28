"""Run the existing v2 pipeline against the frozen Spring Boot corpus.

Stages are explicit: prepare/preflight/samples/remaining/closed-book/review.
No compressor experiment and no model substitution are implemented here.
"""
from __future__ import annotations
import argparse
from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import sys
import threading

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / 'docs/experiments/springboot_multiturn_v2'
BUNDLES = DOCS / 'bundles.json'
DATA = ROOT / 'data/evalsets/springboot-multiturn-v2'
RUNS = ROOT / 'results/springboot_multiturn_v2'
GEN_MODEL, ANSWER_MODEL, JUDGE_MODEL = 'gpt-6.1-sol', 'gpt-6-luna', 'deepseek-flash'
LOCK = threading.Lock()

def save(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n')

def load_env(env_file=None):
    if env_file:
        from dotenv import load_dotenv
        load_dotenv(env_file, override=False)
    os.environ.update(OPENWIKI_DIR=str(ROOT/'data/openwiki/springboot-en'),
                      TOKENIZER='tiktoken:o200k_base', ANSWER_MODEL=ANSWER_MODEL,
                      JUDGE_MODEL=JUDGE_MODEL, JUDGE_MODE='per_fact')
    sys.path.insert(0, str(ROOT/'src'))

def preflight():
    import requests
    from config import CFG
    rows=[]
    for role, models in [('answer',[GEN_MODEL,ANSWER_MODEL]),('judge',[JUDGE_MODEL])]:
        ep=CFG.endpoint(role);base=ep['base_url'].rstrip('/')
        url=base+('/models' if base.endswith('/v1') else '/v1/models')
        r=requests.get(url,headers={'Authorization':'Bearer '+ep['api_key']},timeout=30)
        data=r.json();ids={x['id'] for x in data.get('data',[])}
        row={'role':role,'status':r.status_code,'requested_models':models,
             'available':{m:(m in ids if r.ok else None) for m in models}}
        if not r.ok: row['error']=str(data.get('error',{}).get('message',''))[:220]
        rows.append(row)
    result={'at':datetime.now(timezone.utc).isoformat(),'checks':rows,
            'ready':all(r['status']==200 and all(r['available'].values()) for r in rows)}
    save(RUNS/'api_preflight.json',result)
    print(json.dumps(result,ensure_ascii=False,indent=2))
    return result

class AuditedLLM:
    """Record the exact messages, actual served model/usage and raw API response."""
    def __init__(self,llm,path,role):
        self.llm,self.path,self.role=llm,path,role
    def __getattr__(self,key): return getattr(self.llm,key)
    def ask(self,prompt,system=None,stream_ttft=False):
        messages=([{'role':'system','content':system}] if system else [])+[{'role':'user','content':prompt}]
        return self.chat(messages,stream_ttft=stream_ttft)
    def chat(self,messages,stream_ttft=False):
        from cost import compute_cost
        at=datetime.now(timezone.utc).isoformat();requested=self.llm.sampling_info()
        self.path.parent.mkdir(parents=True,exist_ok=True)
        request={'event':'request','at':at,'role':self.role,'messages':messages,'settings':requested}
        with LOCK,self.path.open('a') as f:f.write(json.dumps(request,ensure_ascii=False)+'\n')
        try:
            result=self.llm.chat(messages,stream_ttft=stream_ttft)
        except Exception as error:
            failure={'event':'failure','at':at,'role':self.role,'error_type':type(error).__name__,
                     'http_status':getattr(getattr(error,'response',None),'status_code',None)}
            with LOCK,self.path.open('a') as f:f.write(json.dumps(failure)+'\n')
            raise
        row={'event':'response','at':at,'role':self.role,'messages':messages,'requested_settings':requested,
             'actual_settings':self.llm.sampling_info(),'served_model':result.model,
             'prompt_tokens':result.prompt_tokens,'completion_tokens':result.completion_tokens,
             'reasoning_tokens':result.reasoning_tokens,'raw_usage':result.raw_usage,
             'raw_response':result.raw,'finish_reason':result.finish_reason,
             'usage_source':result.usage_source,'cost':compute_cost(result).to_dict()}
        self.path.parent.mkdir(parents=True,exist_ok=True)
        with LOCK,self.path.open('a') as f: f.write(json.dumps(row,ensure_ascii=False)+'\n')
        return result

def comparison():
    from config import CFG
    from corpus import load_corpus
    from llm import count_tokens
    from multiturn.prompt import load_mt_prompt
    from multiturn.scenario_report import analyse
    import importlib.util
    spec=importlib.util.spec_from_file_location('springboot_corpus_validator',ROOT/'scripts/springboot_openwiki/validate.py')
    metrics=importlib.util.module_from_spec(spec);spec.loader.exec_module(metrics)
    out={}
    old=CFG.openwiki_dir
    try:
        for label,folder in [('fastapi','en'),('springboot','springboot-en')]:
            CFG.openwiki_dir=ROOT/'data/openwiki'/folder;corpus=load_corpus()
            docs=[d for d in corpus if d.kind!='index'];code=body=blocks=0
            for d in docs:
                text=d.text.split('\n---\n',1)[-1] if d.text.startswith('---\n') else d.text
                body+=count_tokens(text)
                values=metrics.fences(d.text);blocks+=len(values)
                code+=sum(count_tokens(x) for _,x in values)
            out[label]={'non_index_pages':len(docs),'document_tokens':sum(d.tokens for d in docs),
                        'body_tokens_without_frontmatter':body,'fenced_code_tokens':code,'fenced_code_blocks':blocks,
                        'code_share_body':code/body,'code_share_document':code/sum(d.tokens for d in docs)}
            if label=='fastapi':
                scenarios=[json.loads(p.read_text()) for p in sorted((ROOT/'data/evalsets/multiturn-v2').glob('*.json'))]
                final=[analyse(x,corpus,load_mt_prompt('v2'),count_tokens)['ratio']['final_history'] for x in scenarios]
                out[label].update(scenarios=len(scenarios),turns=sum(len(s['turns']) for s in scenarios),
                                  turn_types=dict(Counter(t['turn_type'] for s in scenarios for t in s['turns'])),
                                  final_history_reference_tokens_min=min(final),final_history_reference_tokens_max=max(final))
    finally:CFG.openwiki_dir=old
    save(DOCS/'corpus_comparison.json',out)
    return out

def prepare():
    from corpus import load_corpus
    from llm import count_tokens,count_message_tokens
    from multiturn.scenario_gen import build_messages,load_gen_prompt,make_llm
    corpus=load_corpus();bundles=json.loads(BUNDLES.read_text());prompt=load_gen_prompt('springboot_v3')
    rows=[]
    for bid,b in bundles.items():
        pages=b['pages'];assert len(pages)==len(set(pages))
        tokens=sum(corpus.get(p).tokens for p in pages)
        messages=build_messages(prompt,bid,b['topic'],pages,corpus)
        if bid in list(bundles)[:2]: save(RUNS/'dry_run'/f'{bid}.json',{'messages':messages,'api_called':False})
        rows.append({'bundle':bid,'topic':b['topic'],'pages':len(pages),'document_tokens':tokens,
                     'estimated_final_history_19_turns':tokens+19*110+150,
                     'generation_input_tokens_approx':count_message_tokens(messages)})
    result={'bundles':rows,'corpus_dir':str(ROOT/'data/openwiki/springboot-en'),
            'models':{'generator':GEN_MODEL,'answer':ANSWER_MODEL,'judge':JUDGE_MODEL},
            'generator_prompt':[prompt['version'],prompt['sha256']],
            'generator_settings':make_llm(40000,'server_default').sampling_info(),
            'max_schema_repairs':1,'api_called':False}
    save(DOCS/'preparation.json',result);comparison();print(json.dumps(result,ensure_ascii=False,indent=2))

def validate(paths):
    from corpus import load_corpus
    from multiturn.scenario_v2 import validate_scenario_v2,check_grounding_v2
    corpus=load_corpus();out=[]
    bundles=json.loads(BUNDLES.read_text())
    for path in paths:
        s=json.loads(path.read_text());errors=validate_scenario_v2(s)+check_grounding_v2(s,corpus)
        if len(s['turns']) not in (19,20):errors.append('Spring Boot task requires 19 or 20 turns')
        if s['status']!='draft':errors.append('Human review pending: expected draft')
        if set(s['bundle'])!=set(bundles[s['scenario_id']]['pages']):errors.append('Bundle identity changed')
        if s['generation']['model']!=GEN_MODEL or not s['generation']['served_model'].startswith(GEN_MODEL):errors.append('Unexpected generator model')
        out.append({'scenario_id':s['scenario_id'],'turns':len(s['turns']),'errors':errors})
    return out

def generate_stage(remaining):
    from corpus import load_corpus
    from multiturn.scenario_gen import generate,make_llm
    bundles=json.loads(BUNDLES.read_text());keys=list(bundles)
    sample_paths=[DATA/f'{bid}.json' for bid in keys[:2]]
    if remaining:
        if not all(p.exists() for p in sample_paths):raise RuntimeError('Generate and verify the first two samples before the remaining 18')
        if any(x['errors'] for x in validate(sample_paths)):raise RuntimeError('Sample validation is not clean; do not generate remaining 18')
    if not preflight()['ready']:raise RuntimeError('API authentication/model preflight failed; no generation calls made and no substitute model used')
    corpus=load_corpus()
    for bid in keys[2:] if remaining else keys[:2]:
        target=DATA/f'{bid}.json'
        if target.exists():
            if any(x['errors'] for x in validate([target])):raise RuntimeError(f'Existing invalid draft requires review: {target}')
            continue
        run=RUNS/'generation'/bid
        if (run/'request_0.json').exists():raise RuntimeError(f'Previous attempt exists for {bid}; inspect raw responses instead of silently regenerating')
        llm=AuditedLLM(make_llm(40000,'server_default'),RUNS/'calls.jsonl','generator')
        result=generate(bid,bid,corpus=corpus,llm=llm,run_dir=run,prompt_version='springboot_v3',
                        bundles_path=BUNDLES,out_dir=DATA,model=GEN_MODEL,max_repairs=1)
        save(RUNS/'latest_checks'/f'{bid}.json',result)
        if result['validate_errors'] or result['grounding_errors']:raise RuntimeError(f'{bid} requires source/schema review; no additional regeneration or rule relaxation')
    paths=sample_paths if not remaining else [DATA/f'{bid}.json' for bid in keys]
    report=validate(paths);save(DOCS/'automatic_validation.json',report)
    if any(r['errors'] for r in report):raise RuntimeError('Scenario validation failed')

def closed_book():
    from multiturn.closed_book_v2 import check_scenario,make_llms
    from multiturn.prompt import load_mt_prompt
    paths=sorted(DATA.glob('*.json'))
    first_two=set(list(json.loads(BUNDLES.read_text()))[:2])
    if len(paths) not in (2,20) or len(paths)==2 and {p.stem for p in paths}!=first_two or any(x['errors'] for x in validate(paths)):
        raise RuntimeError('Need the two real samples or all 20 valid drafts before closed-book checks')
    if not preflight()['ready']:raise RuntimeError('API preflight failed')
    prompt=load_mt_prompt('v2',domain='Spring Boot');run_id=datetime.now().strftime('%Y%m%d-%H%M%S')
    for path in paths:
        answer,judge=make_llms();answer=AuditedLLM(answer,RUNS/'calls.jsonl','answer');judge=AuditedLLM(judge,RUNS/'calls.jsonl','judge')
        s=json.loads(path.read_text());rows=[]
        summaries=[]
        for turn in s['turns']:
            if all('closed_book_'+kind in turn for kind in ('knowledge','grounded')):continue
            # Existing v2 checker, same independent two questions; checkpoint each
            # turn so an endpoint outage cannot discard an entire paid scenario.
            try:
                summary=check_scenario({**s,'turns':[turn]},answer,judge,run_id,rows,prompt,missing_only=True)
                summaries.append(summary)
            finally:
                save(path,s)
                save(RUNS/'closed_book'/f'{s['scenario_id']}.json',{'summaries':summaries,'rows':rows})

def review():
    from multiturn.review_targets import mark
    from multiturn.review_sheet import main as sheet
    from multiturn.scenario_report import analyse,to_md
    from multiturn.prompt import load_mt_prompt
    from corpus import load_corpus
    from llm import count_tokens
    paths=sorted(DATA.glob('*.json'))
    if len(paths)!=20:raise RuntimeError('No review sheet is fabricated: need 20 actual generated scenarios')
    scenarios=[json.loads(p.read_text()) for p in paths]
    if not all(all('closed_book_'+k in t for k in ('knowledge','grounded')) for s in scenarios for t in s['turns']):raise RuntimeError('Closed-book results missing')
    counts=mark(scenarios)
    for path,s in zip(paths,scenarios):save(path,s)
    sheet([*[str(p) for p in paths],'--name','springboot_multiturn_v2_review'])
    corpus=load_corpus();prompt=load_mt_prompt('v2',domain='Spring Boot')
    (DOCS/'scenarios_report.md').write_text(to_md([analyse(s,corpus,prompt,count_tokens) for s in scenarios]))
    save(DOCS/'review_counts.json',counts)

def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('stage',choices=['prepare','preflight','samples','remaining','closed-book','review']);ap.add_argument('--env-file',type=Path);a=ap.parse_args()
    load_env(a.env_file)
    before={p:hashlib.sha256(p.read_bytes()).hexdigest() for p in [ROOT/'data/corpus_manifest.jsonl']}
    if a.stage=='prepare':prepare()
    elif a.stage=='preflight':
        if not preflight()['ready']:return 2
    elif a.stage in ('samples','remaining'):generate_stage(a.stage=='remaining')
    elif a.stage=='closed-book':closed_book()
    elif a.stage=='review':review()
    assert all(hashlib.sha256(p.read_bytes()).hexdigest()==h for p,h in before.items())
    return 0
if __name__=='__main__':sys.exit(main())
