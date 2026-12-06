"""Cost from unique cached successful API calls, separate from trial reuse."""
import collections
from dataclasses import asdict
import json
from pathlib import Path
import runpy
import sqlite3
import sys
runpy.run_path(str(Path(__file__).with_name('springboot_frozen.py')))
from cost import compute_cost, cost_from_fields
from multiturn.response_cache import _result_from_json
run=Path('results/runs')/f'mt_{sys.argv[1]}'
c=sqlite3.connect('results/cache/responses.sqlite')
by=collections.defaultdict(lambda:dict(calls=0,prompt_tokens=0,completion_tokens=0,reasoning_tokens=0,usd=0.0))
for model,sampling,result in c.execute('select model,sampling_sent,result from responses'):
 sampling=json.loads(sampling)
 role='judge' if model=='deepseek-flash' else 'summary' if sampling.get('max_tokens')==16384 else 'answer'
 r=_result_from_json(result); d=by[role]
 d['calls']+=1;d['prompt_tokens']+=r.prompt_tokens;d['completion_tokens']+=r.completion_tokens;d['reasoning_tokens']+=r.reasoning_tokens or 0;d['usd']+=compute_cost(r).to_dict().get('usd') or 0
pings=[]
for line in (run/'preflight.jsonl').read_text().splitlines():
 pings.extend(r for r in json.loads(line)['checks'] if r['role'] in ['answer','judge'])
initial=Path('results/springboot_preflight/api.json')
if initial.exists():pings.extend(r for r in json.loads(initial.read_text()) if r.get('ok'))
ping_usd=sum(cost_from_fields(r['model'],r['prompt_tokens'],r['completion_tokens'],cached_tokens=0,usage_source='api').usd or 0 for r in pings)
out={'preflight_calls':len(pings),'preflight_usd':ping_usd,'total_recorded_successful_api_usd':sum(d['usd'] for d in by.values())+ping_usd,'unique_successful_calls':dict(by),'unique_successful_calls_usd':sum(d['usd'] for d in by.values()),'note':'Successful unique API responses in isolated worktree cache. Preflight pings are included separately. Failed/nonstored attempts, if any, require separate reconciliation; not a provider invoice. Trial experimental costs can count response reuse.'}
(run/'actual_cost_audit.json').write_text(json.dumps(out,ensure_ascii=False,indent=2));print(json.dumps(out,ensure_ascii=False,indent=2))
