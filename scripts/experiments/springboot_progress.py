"""Read-only status for a frozen run."""
import collections
import json
from pathlib import Path
import sqlite3
import sys
run=Path('results/runs')/f'mt_{sys.argv[1]}'
p=run/'turn_trials.jsonl'
rows=[json.loads(l) for l in p.read_text().splitlines() if l.strip()] if p.exists() else []
errors=run/'errors.jsonl'
print(json.dumps({'trials':len(rows),'by_compressor':dict(collections.Counter(r['compressor'] for r in rows)),'summary_failed':sum(bool(r.get('summary_failed')) for r in rows),'judge_failed':sum(bool(r.get('judge_failed')) for r in rows),'error_lines':len(errors.read_text().splitlines()) if errors.exists() else 0,'cached_api_responses':sqlite3.connect('results/cache/responses.sqlite').execute('select model,count(*) from responses group by model').fetchall()},ensure_ascii=False))
