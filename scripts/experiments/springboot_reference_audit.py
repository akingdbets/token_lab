"""Check reference trajectory and grading before compression and hash originals."""
import hashlib
import json
from pathlib import Path
import runpy
import sys
runpy.run_path(str(Path(__file__).with_name('springboot_frozen.py')))
from multiturn.scenario import load_scenarios
run=Path('results/runs')/f'mt_{sys.argv[1]}'
ss=load_scenarios('data/evalsets/springboot-multiturn-v2-api')
grades=json.loads((run/'reference_grades.json').read_text())
files=list(Path('results/multiturn/references').rglob('*.jsonl'))
steps=[json.loads(l) for p in files for l in p.read_text().splitlines()]
assert len(files)==20 and len(steps)==382
assert len(grades)==20 and sum(len(v) for v in grades.values())==382
for s in ss:
 for t in s['turns']:
  g=grades[s['scenario_id']][str(t['turn'])]
  assert g.get('response') and g.get('judge_version')=='fact_judge_v3'
  assert len(g['fact_satisfied'])==len(t['key_facts']) and all(isinstance(v,bool) for v in g['fact_satisfied'])
assert not any(not s['response_content'] or s.get('finish_reason')=='length' for s in steps)
out={'scenarios':20,'turns':382,'grades':382,'empty_answers':0,'length_limit_answers':0,'grade_sha256':hashlib.sha256((run/'reference_grades.json').read_bytes()).hexdigest(),'reference_hashes':{str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in files}}
p=run/'reference_audit.json'
if p.exists():
 prev=json.loads(p.read_text());assert prev==out,'References changed'
else:p.write_text(json.dumps(out,indent=2))
print(json.dumps(out,indent=2))
