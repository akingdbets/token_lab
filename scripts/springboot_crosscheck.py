"""Check/replay the fixed crosscheck patch. No generation, APIs or human verdicts.

Default: validate current drafts and compare the exact patch. --refresh-audit
updates only this round's machine audit. --apply refuses unknown input states.
"""
from __future__ import annotations
import argparse
import collections
import copy
import csv
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
from config import CFG
from corpus import load_corpus
from multiturn.scenario_v2 import (validate_scenario_v2, check_grounding_v2,
    rule_report, chain_turns, section_of)

OUT = ROOT / 'docs/experiments/springboot_multiturn_v2/crosscheck_fixes'
BASE = '86d3bcc2a4e7dc5a9bb44479b9cf2c8f7710a100'
DATA = ROOT / 'data/evalsets/springboot-multiturn-v2'


def read_data():
    return {p.stem: json.loads(p.read_text()) for p in sorted(DATA.glob('*.json'))}


def load_baseline():
    return {p.stem: json.loads(subprocess.check_output(
        ['git', 'show', f'{BASE}:{p.relative_to(ROOT)}'], cwd=ROOT))
        for p in sorted(DATA.glob('*.json'))}


def load_docs():
    with patch.object(CFG, 'openwiki_dir', ROOT / 'data/openwiki/springboot-en'), patch('corpus.count_tokens', lambda _: 0):
        return load_corpus()


def check(data, corpus):
    rows, deps = [], []
    for sid, s in sorted(data.items()):
        rows.append({'scenario_id': sid, 'schema': validate_scenario_v2(s),
            'grounding': check_grounding_v2(s, corpus), 'rules': rule_report(s, corpus)})
        for t in s['turns']:
            deps.append({'scenario_id': sid, 'turn': t['turn'], 'type': t['turn_type'],
                'depends_on': t['depends_on'], 'chain': chain_turns(s, t['turn']),
                'user_evidence_turns': [e['user_turn'] for e in t['evidence'] if 'user_turn' in e],
                'changes': t['changes'], 'affects': t['affects']})
    old = load_baseline()
    masked = []
    pattern = re.compile(r'(?:spring\.[a-z][\w.-]+|server\.port|--spring\.[\w.-]+)')
    for sid, s in sorted(data.items()):
        for t in s['turns']:
            for i, (fact, meta) in enumerate(zip(t['key_facts'], t['fact_meta'])):
                if 'setup' in meta['tags'] and pattern.search(fact):
                    masked.append({'scenario_id': sid, 'turn': t['turn'], 'fact_idx': i, 'fact': fact})
    def count(ds, setup=False):
        return sum(sum('setup' in m['tags'] for m in t['fact_meta']) if setup else len(t['key_facts']) for s in ds.values() for t in s['turns'])
    return {'scenarios': len(data), 'turns': sum(len(s['turns']) for s in data.values()),
        'facts_before': count(old), 'facts_after': count(data),
        'setup_before': count(old, True), 'setup_after': count(data, True),
        'schema_errors': sum(len(r['schema']) for r in rows),
        'grounding_errors': sum(len(r['grounding']) for r in rows),
        'all_draft': all(s['status'] == 'draft' for s in data.values()),
        'known_masked_setup': masked, 'rows': rows, 'dependencies': deps,
        'semantic_errors_not_certified_by_structural_validation': True}


def refresh(data, corpus):
    resolutions = json.loads((OUT / 'issue_resolutions.json').read_text())
    if any(r.get('human_verdict') is not None for r in resolutions):
        raise ValueError('Human review work exists; do not overwrite it')
    old = load_baseline()
    for r in resolutions:
        sid, k = r['issue']['scenario_id'], r['issue']['turn']
        if sid == 'ALL':
            if r['issue']['uid'] == 'U-041':
                r['before_document'] = subprocess.check_output(['git','show',f'{BASE}:data/evalsets/springboot-multiturn-v2/README.md'], cwd=ROOT, text=True)
                r['after_document'] = (DATA / 'README.md').read_text()
                r['before'], r['after'] = r['before_document'], r['after_document']
            continue
        before, after = old[sid]['turns'][int(k)], data[sid]['turns'][int(k)]
        r['before'], r['after'] = before, after
        r['changed_fields'] = [k for k in after if after[k] != before.get(k)]
        refs = []
        for e in after['evidence'] + after['alt_evidence']:
            if 'page' not in e:
                continue
            loc = corpus.locate(e['page'], e['quote'])
            assert loc, e
            refs.append({'page': e['page'], 'fact_idx': e['fact_idx'], 'location': loc,
                'section': section_of(corpus.get(e['page']).text,e['quote']),
                'quote': e['quote'], 'sha256': corpus.get(e['page']).sha256})
        r['evidence_locations'] = refs
    (OUT / 'issue_resolutions.json').write_text(json.dumps(resolutions, ensure_ascii=False, indent=2)+'\n')
    cols = ['uid','priority','scenario_id','turn','status','reason','changed_fields','before','after','evidence_locations']
    with (OUT / 'issue_resolutions.csv').open('w',encoding='utf-8-sig',newline='') as f:
        writer = csv.DictWriter(f,fieldnames=cols,lineterminator='\n');writer.writeheader()
        for r in resolutions:
            writer.writerow({**{k:r['issue'][k] for k in cols[:4]},'status':r['status'],'reason':r['reason'],**{k:json.dumps(r.get(k),ensure_ascii=False) for k in cols[6:]}})
    changes = [{'scenario_id':sid,'turn':t['turn'],'before':o,'after':t}
        for sid,s in data.items() for o,t in zip(old[sid]['turns'],s['turns']) if o != t]
    (OUT / 'patch.json').write_text(json.dumps({'baseline':BASE,'changes':changes},ensure_ascii=False,indent=2)+'\n')
    validation = check(data, corpus)
    (OUT / 'validation.json').write_text(json.dumps(validation,ensure_ascii=False,indent=2)+'\n')
    manifest = json.loads((OUT / 'manifest.json').read_text())
    manifest.update({'changed_turns':len(changes),'changed_scenarios':len({c['scenario_id'] for c in changes}),
        'current_dataset_hashes':{str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(DATA.glob('*.json'))}})
    (OUT / 'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')


def apply_fixed_patch():
    spec = json.loads((OUT / 'patch.json').read_text())
    data = read_data()
    # Preflight every turn, including untouched turns, before any mutation.
    old, expected = load_baseline(), load_baseline()
    for c in spec['changes']:
        assert old[c['scenario_id']]['turns'][c['turn']] == c['before']
        expected[c['scenario_id']]['turns'][c['turn']] = c['after']
    if data not in (old, expected):
        raise ValueError('Unknown dataset changes; existing work preserved')
    if data == expected:
        return
    v = check(expected, load_docs())
    assert not v['schema_errors'] and not v['grounding_errors']
    for sid in {c['scenario_id'] for c in spec['changes']}:
        (DATA / f'{sid}.json').write_text(json.dumps(expected[sid],ensure_ascii=False,indent=2)+'\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--apply', action='store_true')
    parser.add_argument('--refresh-audit', action='store_true')
    args = parser.parse_args()
    if args.apply:
        apply_fixed_patch()
    data, docs = read_data(), load_docs()
    if args.refresh_audit:
        refresh(data, docs)
    result = check(data, docs)
    expected = load_baseline()
    for c in json.loads((OUT / 'patch.json').read_text())['changes']:
        expected[c['scenario_id']]['turns'][c['turn']] = c['after']
    assert data == expected, 'Current drafts differ from audited patch'
    print(json.dumps({k:v for k,v in result.items() if k not in ['rows','dependencies']},ensure_ascii=False,indent=2))
    raise SystemExit(bool(result['schema_errors'] or result['grounding_errors'] or result['turns'] != 381))
