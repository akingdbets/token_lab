"""Exact FROZEN_SET formal run, immutable-input guards and offline budget estimates."""
from __future__ import annotations
import argparse
from pathlib import Path
import json,sqlite3,shutil
from wikivoyage import read_json,write_json,digest

ROOT=Path(__file__).resolve().parents[1]
PUBLIC=ROOT/'docs/analysis/wikivoyage-experiment'
DATA=ROOT/'data/evalsets/wikivoyage-multiturn-v2'
CONDITIONS={
'N':'none','W50':'window_budget(r=0.5)',
'H25':'query_select_hybrid(r=0.25)','H50':'query_select_hybrid(r=0.5)',
'R25':'per_message(rule)>query_select_hybrid(r=0.25)','R50':'per_message(rule)>query_select_hybrid(r=0.5)',
'K25':'per_message(rule)>query_select_hybrid_keep_user(r=0.25)','K50':'per_message(rule)>query_select_hybrid_keep_user(r=0.5)',
'S25':'per_message(rule)>summary_keep_user(r=0.25)','S50':'per_message(rule)>summary_keep_user(r=0.5)'}
RUN_ID='wikivoyage_20261203_formal'


def incremental_usage(results):
    """Count new successful cache entries only; reused PR4 calls cost nothing again."""
    from cost import compute_cost, cost_from_fields
    from multiturn.response_cache import _result_from_json
    from datetime import datetime, timezone
    results=Path(results)
    initial=set(read_json(results/'initial_cache_keys.json')['keys'])
    groups={}
    with sqlite3.connect('file:'+str(results/'cache/responses.sqlite')+'?mode=ro',uri=True) as db:
        for key,model,payload in db.execute('SELECT key,model,result FROM responses'):
            if key in initial:continue
            result=_result_from_json(payload)
            group=groups.setdefault(model,dict(calls=0,input_tokens=0,output_tokens=0,reasoning_tokens=0,usd=0.0))
            group['calls']+=1;group['input_tokens']+=result.prompt_tokens;group['output_tokens']+=result.completion_tokens
            group['reasoning_tokens']+=result.reasoning_tokens or 0
            group['usd']+=compute_cost(result).usd or 0
    technical=[]
    path=results/'runs'/('mt_'+RUN_ID)/'preflight.jsonl'
    if path.exists():
        for line in path.read_text().splitlines():
            for check in __import__('json').loads(line)['checks']:
                if check.get('ok') and 'prompt_tokens' in check:
                    technical.append(dict(model=check['model'],input_tokens=check['prompt_tokens'],
                        output_tokens=check['completion_tokens'],usd=cost_from_fields(check['model'],
                        check['prompt_tokens'],check['completion_tokens']).usd))
    status_path=PUBLIC/'execution_status.json'
    status=read_json(status_path).get('status') if status_path.exists() else 'unknown'
    report=dict(models=groups,technical_preflight=technical,initial_cache_rows=len(initial),
        captured_at_utc=datetime.now(timezone.utc).isoformat(),execution_status_at_snapshot=status,
        total_usd=sum(g['usd'] for g in groups.values())+sum(c['usd'] or 0 for c in technical),
        pricing_sha256=digest((ROOT/'data/pricing.json').read_bytes()),
        basis='New successful cache keys since PR4 snapshot plus uncached successful technical preflight. API-reported output includes reasoning; reasoning is not added again. Existing rates, not invoice. Unsuccessful calls with no usage are not quantified.')
    write_json(PUBLIC/'api_usage.json',report)
    return report


def frozen_config(prompt='v2_wikivoyage'):
    from multiturn.replay import ReplayConfig
    return ReplayConfig(model='gpt-6-luna',reasoning_effort='server_default',max_completion_tokens=4096,
        compressors=list(CONDITIONS.values()),samples=2,reference_sample=0,temperature='server_default',
        prompt_version=prompt,keep_recent=1,summary_model='gpt-6-luna',summary_reasoning_effort='server_default',
        summary_max_tokens=16384,summary_max_target=None,hybrid_bm25_weight=.5,cost_mode='none',
        judge_mode='per_fact',concurrency=10,margin=.10,boot=10000,seed=42)


def validate_inputs():
    manifest=read_json(ROOT/'docs/analysis/wikivoyage-eval/dataset_manifest.json')
    for row in manifest['files']:
        if digest((ROOT/row['path']).read_bytes())!=row['sha256']:raise ValueError('frozen dataset changed: '+row['path'])
    corpus=read_json(ROOT/'data/wikivoyage/markdown-v1/manifest.json')
    if digest((ROOT/'data/wikivoyage/markdown-v1/manifest.json').read_bytes())!=manifest['corpus_manifest_sha256']:
        raise ValueError('frozen corpus manifest changed')
    bundles=read_json(ROOT/'docs/experiments/wikivoyage_multiturn_v2/bundles.json')
    if digest((ROOT/'docs/experiments/wikivoyage_multiturn_v2/bundles.json').read_bytes())!=manifest['bundles_sha256']:
        raise ValueError('frozen bundles changed')
    hashes={p['doc_id']:p['sha256'] for p in corpus['pages'] if p['eligible']}
    for doc in {p for b in bundles.values() for p in b['pages']}:
        if digest((ROOT/'data/openwiki/wikivoyage-en'/doc).read_bytes())!=hashes[doc]:raise ValueError('frozen document changed: '+doc)
    validation=read_json(ROOT/'docs/analysis/wikivoyage-eval/validation.json')
    if validation['scenarios']!=20 or validation['turns']!=380 or validation['schema_errors'] or validation['grounding_errors']:
        raise ValueError('formal dataset automatic validation incomplete')
    return dict(dataset_sha256=digest((ROOT/'docs/analysis/wikivoyage-eval/dataset_manifest.json').read_bytes()),
        scenarios=20,turns=380,expected_trials=7600,conditions=10,samples=2,verified_documents=len({p for b in bundles.values() for p in b['pages']}),
        human_reviewed_turns=0,dataset_status='draft; automatically validated, not human-reviewed')


def estimate_both():
    # Budget/keep floors give a fast conservative projection; no selection ranking or paid calls.
    from multiturn.scenario import load_scenarios
    from multiturn.prompt import load_mt_prompt
    from llm import count_tokens
    from wikivoyage_markdown_validate import corpus_at
    models=read_json(ROOT/'data/pricing.json')['models'];price=models['gpt-6-luna'];judge=models['deepseek-flash']
    results={}
    for name,folder,scenarios,version in [
        ('wikivoyage',ROOT/'data/openwiki/wikivoyage-en',DATA,'v2_wikivoyage'),
        ('fastapi_same_assumptions',ROOT/'data/openwiki/en',ROOT/'data/evalsets/multiturn-v2','v2')]:
        totals={label:0 for label in CONDITIONS};facts=0;turns=0;summary_input=0;max_fold_calls=0
        with corpus_at(folder) as corpus:
            prompt=load_mt_prompt(version);system=count_tokens(prompt.system)
            for scenario in load_scenarios(scenarios):
                lengths=[];questions=[]
                for turn in scenario['turns']:
                    n=len(lengths);raw=sum(lengths);recent=lengths[-1] if lengths else 0
                    protected_questions=sum(questions[:-1])+32*max(0,n-1)+20 if n>1 else 0
                    current=count_tokens(prompt.user_message(turn,corpus));frame=5*(2*n+3)
                    for label in CONDITIONS:
                        if label=='N':past=raw
                        else:
                            ratio=.25 if label.endswith('25') else .5
                            floor=recent+(protected_questions if label.startswith(('K','S')) else 0)
                            past=max(max(1,round(ratio*raw)),floor) if n else 0
                        totals[label]+=2*(system+current+past+frame)
                    if n>=2:
                        max_fold_calls+=2
                        summary_input+=2*(raw+1300)
                    facts+=len(turn['key_facts']);turns+=1
                    lengths.append(current+300);questions.append(count_tokens(turn['question']))
        per={label:dict(input_tokens=total,answer_usd=(total*price['input']+2*turns*1300*price['output'])/1e6) for label,total in totals.items()}
        answer=sum(x['answer_usd'] for x in per.values())
        summary=(summary_input*price['input']+max_fold_calls*1300*price['output'])/1e6
        judgement=facts*20*(261*judge['input']+101*judge['output'])/1e6
        results[name]=dict(turns=turns,facts=facts,per_condition=per,answer_usd=answer,summary_usd=summary,judge_usd=judgement,
            total_no_cache=answer+summary+judgement,max_shared_summary_calls=max_fold_calls)
    comparison=dict(wikivoyage=results['wikivoyage'],fastapi_same_assumptions=results['fastapi_same_assumptions'],
        wikivoyage_vs_fastapi_ratio=results['wikivoyage']['total_no_cache']/results['fastapi_same_assumptions']['total_no_cache'],
        method='No-cache budget-target projection, actual document/question tokens, keep_recent/user floors, conservative chat framing; rule savings ignored. Summary over-target output may exceed targets; not a strict spending cap.',
        assumptions=dict(answer_visible=300,answer_reasoning=1000,summary_visible=300,summary_reasoning=1000,judge_input=261,judge_output=101),
        interpretation='Compare domains with identical assumptions. Historical $7.5 used measured usage, so conservative output/reasoning placeholders explain differences. This is not a performance experiment or accuracy estimate.')
    write_json(PUBLIC/'cost_preflight.json',comparison)
    return comparison


def initialize_cache(results,initial_cache):
    results=Path(results);results.mkdir(parents=True,exist_ok=True)
    dest=results/'cache/responses.sqlite';dest.parent.mkdir(exist_ok=True)
    if not dest.exists():
        with sqlite3.connect('file:'+str(initial_cache)+'?mode=ro',uri=True) as source,sqlite3.connect(dest) as out:source.backup(out)
    snapshot=results/'initial_cache_keys.json'
    if not snapshot.exists():
        with sqlite3.connect(dest) as db:keys=[r[0] for r in db.execute('SELECT key FROM responses')]
        write_json(snapshot,dict(keys=keys))
    return dest


def completion(results):
    path=Path(results)/'runs'/('mt_'+RUN_ID)/'turn_trials.jsonl'
    rows={}
    if path.exists():
        for line in path.read_text().splitlines():
            if line.strip():
                row=json.loads(line);rows[(row['scenario_id'],row['turn'],row['compressor'],row['sample_idx'])]=row
    cfg=frozen_config()
    expected={(s['scenario_id'],t['turn'],c,n) for file in sorted(DATA.glob('*.json')) for s in [read_json(file)]
        for t in s['turns'] for c in cfg.compressors for n in range(2)}
    missing=expected-set(rows)
    report=dict(expected=len(expected),completed=len(set(rows)&expected),missing=len(missing),unexpected=len(set(rows)-expected),
        per_condition={c:sum(r['compressor']==c for r in rows.values()) for c in cfg.compressors},
        summary_failed_rows=sum(bool(r.get('summary_failed')) for r in rows.values()),
        judge_failed_rows=sum(bool(r.get('judge_failed')) for r in rows.values()),
        input_guard=validate_inputs())
    write_json(PUBLIC/'completion.json',report)
    if missing or set(rows)-expected:raise RuntimeError('formal matrix incomplete; resume same immutable command')
    return report


def export_results(results):
    """Publish compact numeric trials; retain original responses and cache privately."""
    import gzip
    import json
    results=Path(results)
    report=completion(results)
    run=results/'runs'/('mt_'+RUN_ID)
    rows=[json.loads(line) for line in (run/'turn_trials.jsonl').read_text().splitlines() if line.strip()]
    if report['judge_failed_rows'] or any(r.get('answer_accuracy') is None for r in rows):
        raise RuntimeError('grading incomplete; do not publish a completed experiment')
    metrics=[{k:v for k,v in r.items() if k!='response'} for r in rows]
    payload=''.join(json.dumps(r,ensure_ascii=False,separators=(',',':'))+'\n' for r in metrics).encode()
    target=PUBLIC/'trial_metrics.jsonl.gz'
    target.write_bytes(gzip.compress(payload,mtime=0))
    write_json(PUBLIC/'artifact_manifest.json',dict(run_id=RUN_ID,
        private_files=[dict(path=str(p.relative_to(results)),bytes=p.stat().st_size,sha256=digest(p.read_bytes()))
            for p in sorted(results.rglob('*')) if p.is_file() and p.suffix not in ('.lock',)],
        numeric_trials=dict(path=str(target.relative_to(ROOT)),bytes=target.stat().st_size,sha256=digest(target.read_bytes()),
            omitted_fields=['response'],rows=len(rows)),
        raw_storage='Git-ignored workspace results directory; original response text and cache preserved, no API keys'))
    return report


def run(results):
    from config import CFG
    # Set operational storage before importing replay/cache modules with path defaults.
    CFG.results_dir=Path(results);CFG.openwiki_dir=ROOT/'data/openwiki/wikivoyage-en'
    from multiturn.replay import main as replay_main
    validate_inputs()
    import requests
    response=requests.get(CFG.judge_base_url.rstrip('/')+'/user/balance',headers={'Authorization':'Bearer '+CFG.judge_api_key},timeout=30)
    response.raise_for_status();balance=response.json()
    write_json(Path(results)/'balance_private.json',balance)
    projected=read_json(PUBLIC/'cost_preflight.json')['wikivoyage']['judge_usd']
    usd=next((float(b['total_balance']) for b in balance.get('balance_infos',[]) if b['currency']=='USD'),None)
    guard=dict(provider='DeepSeek',available=balance.get('is_available'),projected_judge_usd=projected,
        sufficient_for_projection=usd is not None and usd>=projected,amount='private',openai_quota='pending technical preflight; account amount not exposed')
    write_json(PUBLIC/'balance_guard.json',guard)
    if not guard['available'] or not guard['sufficient_for_projection']:raise RuntimeError('judge balance does not cover projection')
    args=['--scenarios',str(DATA),'--model','gpt-6-luna','--reasoning-effort','server_default',
        '--max-completion-tokens','4096','--temperature','server_default','--compressors',','.join(CONDITIONS.values()),
        '--samples','2','--reference-sample','0','--concurrency','10','--prompt','v2_wikivoyage','--keep-recent','1',
        '--summary-model','gpt-6-luna','--summary-reasoning-effort','server_default','--summary-max-tokens','16384',
        '--summary-max-target','0','--hybrid-bm25-weight','0.5','--judge-mode','per_fact','--cost-mode','none',
        '--margin','0.10','--boot','10000','--resume',RUN_ID]
    write_json(PUBLIC/'invocation.json',dict(args=args,input_guard=validate_inputs(),condition_labels=CONDITIONS))
    try:
        replay_main(args)
    except BaseException as error:
        message=str(error)
        quota='insufficient_quota' in message or '잔액 부족' in message
        trial_path=Path(results)/'runs'/('mt_'+RUN_ID)/'turn_trials.jsonl'
        saved=set()
        if trial_path.exists():
            for line in trial_path.read_text().splitlines():
                if line.strip():
                    row=__import__('json').loads(line)
                    saved.add((row['scenario_id'],row['turn'],row['compressor'],row['sample_idx']))
        status=dict(status='blocked_quota' if quota else 'stopped',provider='OpenAI' if 'OpenAI' in message else 'see private log',
            model='gpt-6-luna',error_code='insufficient_quota' if quota else type(error).__name__,
            expected_trials=7600,completed_trials=len(saved),results_available=bool(saved),conditions_changed=False)
        write_json(PUBLIC/'execution_status.json',status)
        Path(results,'execution_failure.txt').write_text(message)
        if quota:
            guard['openai_quota']='rejected: insufficient_quota'
            write_json(PUBLIC/'balance_guard.json',guard)
        raise
    validate_inputs()
    report=export_results(results)
    write_json(PUBLIC/'execution_status.json',dict(status='completed',completed=report['completed'],expected_trials=7600))
    incremental_usage(results)


def main():
    p=argparse.ArgumentParser(__doc__);p.add_argument('command',choices=['verify','estimate','run'])
    p.add_argument('--credentials',type=Path);p.add_argument('--results-dir',type=Path,default=ROOT/'results/wikivoyage-compression')
    p.add_argument('--initial-cache',type=Path)
    a=p.parse_args()
    if a.credentials:
        from dotenv import load_dotenv
        load_dotenv(a.credentials,override=False)
    import os
    os.environ['TOKENIZER']='tiktoken:o200k_base';os.environ['HF_HUB_OFFLINE']='1'
    PUBLIC.mkdir(parents=True,exist_ok=True)
    if a.command=='verify':write_json(PUBLIC/'input_guard.json',validate_inputs());print(validate_inputs())
    elif a.command=='estimate':print(estimate_both())
    else:
        import fcntl
        a.results_dir.mkdir(parents=True,exist_ok=True)
        with (a.results_dir/'.formal.lock').open('a+') as lock:
            fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
            if a.initial_cache:initialize_cache(a.results_dir,a.initial_cache)
            run(a.results_dir)

if __name__=='__main__':main()
