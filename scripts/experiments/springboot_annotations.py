"""Read immutable existing Closed-book annotations; never call an API."""
import hashlib
import json
from pathlib import Path
import runpy
import subprocess
runpy.run_path(str(Path(__file__).with_name('springboot_frozen.py')))
SOURCE_COMMIT = '1321973daf29f20eca34b14cb65eb8cafbe5fa32'
SOURCE_DIR = 'docs/experiments/springboot_multiturn_v2/closed_book_api/scored_scenarios/'
annotations = []
for p in sorted(Path('data/evalsets/springboot-multiturn-v2-api').glob('*.json')):
    raw = subprocess.check_output(['git', 'show', SOURCE_COMMIT + ':' + SOURCE_DIR + p.name])
    scored = json.loads(raw)
    stripped = json.loads(raw)
    for t in stripped['turns']:
        t.pop('closed_book_knowledge', None)
        t.pop('closed_book_grounded', None)
    assert stripped == json.loads(p.read_text()), p.name
    for t in scored['turns']:
        annotations.append({'scenario_id': scored['scenario_id'], 'turn': t['turn'],
            'grounded_correct': t['closed_book_grounded']['correct'],
            'grounded_accuracy_main': t['closed_book_grounded']['accuracy_main'],
            'source': SOURCE_DIR + p.name, 'source_commit': SOURCE_COMMIT,
            'source_sha256': hashlib.sha256(raw).hexdigest()})
assert len(annotations) == 382
path = Path('results/springboot_preflight/closed_book_annotations.json')
path.parent.mkdir(parents=True, exist_ok=True)
path.write_text(json.dumps(annotations, indent=2))
print('Verified unchanged source questions/facts in 20 scored copies; extracted 382 existing annotations.')
