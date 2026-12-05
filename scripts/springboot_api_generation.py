"""Invoke the existing scenario_gen CLI with isolated paths and HTTP audit only.

No Codex backend, scenario editing, new generation control flow or model fallback.
Root .env ANSWER_* is read explicitly because this worktree has no .env.
"""
from __future__ import annotations
import argparse, contextlib, datetime, hashlib, json, os, subprocess, sys, time
from pathlib import Path
from unittest.mock import patch
from dotenv import dotenv_values
import requests

ROOT=Path(__file__).resolve().parents[1]
PROJECT=ROOT.parent.parent
DOC=ROOT/'docs/experiments/springboot_multiturn_v2/api_regeneration'
OUTPUT=ROOT/'data/evalsets/springboot-multiturn-v2-api'
PROMPT=DOC/'mt_scenario_gen_springboot_api_v3.md'
BUNDLES=ROOT/'docs/experiments/springboot_multiturn_v2/bundles.json'


def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    ap=argparse.ArgumentParser();ap.add_argument('mode',choices=['probe','dry-run','generate']);ap.add_argument('--number',type=int)
    a=ap.parse_args()
    envpath=PROJECT/'.env';env=dotenv_values(envpath)
    for k in ['ANSWER_BACKEND','ANSWER_BASE_URL','ANSWER_API_KEY']:
        if not env.get(k):raise SystemExit(f'Required root .env setting missing: {k}')
        os.environ[k]=env[k]
    if env['ANSWER_BACKEND']!='openai':raise SystemExit('Expected explicit openai backend')
    # Never inherit an old generic key or the unconfirmed judge credential.
    os.environ['JUDGE_API_KEY']='';os.environ['LLM_API_KEY']='';os.environ['GEN_API_KEY']=''
    os.environ['LLM_SEED']=env.get('LLM_SEED') or '42'
    os.environ['TOKENIZER']='tiktoken:o200k_base'
    os.environ['TIKTOKEN_CACHE_DIR']='/private/tmp/tokenlab-tiktoken'
    os.environ['OPENWIKI_DIR']=str(ROOT/'data/openwiki/springboot-en')
    sys.path.insert(0,str(ROOT/'src'))
    from multiturn import scenario_gen as gen
    from config import CFG
    key=env['ANSWER_API_KEY']
    def clean(v):
        if isinstance(v,str):return v.replace(key,'[REDACTED]')
        if isinstance(v,dict):return {k:clean(x) for k,x in v.items() if k.lower() not in ['authorization','api_key']}
        if isinstance(v,list):return [clean(x) for x in v]
        return v
    def write(path,obj):
        with path.open('x') as f:json.dump(clean(obj),f,ensure_ascii=False,indent=2);f.write('\n')
    stamp=datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
    run=ROOT/'results/springboot_api_generation'/f'{stamp}_{a.mode}_{a.number or 0:02}'
    run.mkdir(parents=True)
    protected={str(p.relative_to(ROOT)):sha(p) for folder in ['data/evalsets/springboot-multiturn-v2','data/evalsets/multiturn-v2','data/openwiki/springboot-en'] for p in (ROOT/folder).rglob('*') if p.is_file()}
    provenance={'mode':a.mode,'number':a.number,'git_commit':subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
        'generator_path':str(Path(gen.__file__).resolve()),'generator_sha256':sha(Path(gen.__file__)),
        'generator_last_commit':subprocess.check_output(['git','log','-1','--format=%H','--','src/multiturn/scenario_gen.py'],cwd=ROOT,text=True).strip(),
        'prompt_sha256':sha(PROMPT),'bundle_sha256':sha(BUNDLES),'credential_source':'root .env ANSWER_*; no CLI auth',
        'output_dir':str(OUTPUT),'sampling':gen.make_llm(40000,'server_default').sampling_info(),
        'http_basic_max_attempts':CFG.max_retries,'http_network_retry_waits':list(CFG.network_retry_waits),
        'schema_max_repairs':1,'protected_hashes':protected}
    write(run/'provenance.json',provenance)
    real_post=requests.post;http=[]
    def observed(url,*args,**kwargs):
        n=len(http);rec={'number':n,'url':url,'started_at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'payload':kwargs.get('json')}
        http.append(rec);write(run/f'http_{n:03}_request.json',rec)
        t=time.monotonic()
        try:
            r=real_post(url,*args,**kwargs)
            try:body=r.json()
            except ValueError:body=r.text
            write(run/f'http_{n:03}_response.json',{'http_status':r.status_code,'elapsed_seconds':time.monotonic()-t,
                'request_id':r.headers.get('x-request-id'),'body':body})
            return r
        except requests.RequestException as e:
            write(run/f'http_{n:03}_failure.json',{'error_type':type(e).__name__,'message':str(e),'elapsed_seconds':time.monotonic()-t,'billing_status':'unknown if request reached server'})
            raise
    try:
        with patch.object(requests,'post',observed):
            if a.mode=='probe':
                llm=gen.make_llm(40000,'server_default')
                result=llm.chat([{'role':'user','content':'Reply with exactly: OK'}])
                write(run/'probe.json',{'text':result.text,'model':result.model,'sampling_after':llm.sampling_info(),
                    'usage_source':result.usage_source,'raw_usage':result.raw_usage})
            else:
                if not a.number or not 1<=a.number<=20:raise ValueError('--number must be 1..20')
                bid=f'sb_v2_{a.number:02}';sid=f'sb_api_v3_{a.number:02}'
                if (OUTPUT/f'{sid}.json').exists():raise FileExistsError('Refusing to overwrite existing API draft')
                args=['--bundle',bid,'--scenario-id',sid,'--prompt-file',str(PROMPT),'--bundles',str(BUNDLES),
                    '--out-dir',str(OUTPUT),'--model','gpt-6.1-sol','--reasoning-effort','server_default','--max-completion-tokens','40000','--max-repairs','1']
                if a.mode=='dry-run':args+=['--dry-run']
                write(run/'cli.json',{'entrypoint':str(Path(gen.__file__).resolve()),'args':args})
                gen.main(args)
        write(run/'outcome.json',{'completed':True,'http_requests':len(http),'protected_unchanged':all(sha(ROOT/p)==h for p,h in protected.items())})
    except Exception as e:
        write(run/'outcome.json',{'completed':False,'error_type':type(e).__name__,'error':str(e),'http_requests':len(http),'protected_unchanged':all(sha(ROOT/p)==h for p,h in protected.items())})
        print(f'Run failed: {type(e).__name__}; preserved logs: {run}')
        return 1
    print(f'HTTP audit: {run}')
    return 0

if __name__=='__main__':raise SystemExit(main())
