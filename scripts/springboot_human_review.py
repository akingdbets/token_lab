"""Reproduce the frozen 86d3bcc offline human review package; never writes datasets."""
from __future__ import annotations

import argparse
import collections
import copy
import csv
import hashlib
import json
from pathlib import Path
import random
import re
import sys
import subprocess
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
from config import CFG
from corpus import load_corpus
from multiturn.review_targets import mark, SEED, SAMPLE_RATE
from multiturn.review_sheet import COLUMNS, rows_for, errors_by_turn
from multiturn.scenario_v2 import chain_turns, validate_scenario_v2, check_grounding_v2

NAME = 'springboot_multiturn_v2_human'
MANDATORY = {('sb_v2_09', 0), ('sb_v2_18', 14), ('sb_v2_19', 4)}
CHECKLIST = [
    '근거 충분성: 인용문과 원문 맥락이 모든 key_fact를 실제로 뒷받침하는가?',
    '질문·정답 일치: asks에 답하며 standalone_question도 같은 사실을 묻는가?',
    '답변 범위: 조건·예외·버전·예제값과 일반 규칙의 구분이 정확한가?',
    '출처: source=doc/user, 사용자 인용, setup 분리가 올바른가?',
    '의존 관계: 각 depends_on이 실제 필요한 정보이며 update 최신값을 따르는가?',
    'key_facts: 정답을 정확히 분해했고 중복·누락·과도한 일반화가 없는가?',
    '누설: 질문이 채점할 문서 정답을 제공하지 않는가? 사용자 setup은 구분했는가?',
    'same_doc_new_topic: 실제로 앞서 묻지 않은 다른 소제목의 사실인가?',
]


def digest(blob):
    return hashlib.sha256(blob).hexdigest()


def select_targets(scenarios, changes):
    """Same a/b/c priorities and scenario-stratified 10% remainder as FastAPI.

    Add a conservative census of state/history/section-sensitive turns, without
    treating these potential risks as confirmed semantic errors.
    """
    work = copy.deepcopy(scenarios)
    mark(work)
    changed = {(c['scenario_id'], c['edited_turn']) for c in changes}
    original_errors = {(c['scenario_id'], c['error_turn']) for c in changes}
    rng = random.Random(SEED)
    per_scenario = {}
    for s in sorted(work, key=lambda s: s['scenario_id']):
        rest = []
        for t in s['turns']:
            key = s['scenario_id'], t['turn']
            reasons = [r for r in t['review']['target'] if not r.startswith('d:')]
            if key in changed or key in original_errors:
                reasons.append('risk: 과거 근거 오류 또는 실제 편집 턴 — 수정 전후 확인')
            if key in MANDATORY:
                reasons.append('mandatory: 의미 변경 — 사람 수용 판단 필수')
            if t['turn_type'] in ('same_doc_new_topic', 'update', 'recall', 'synthesis'):
                reasons.append('risk: ' + t['turn_type'] + ' 전수 확인 (소제목·상태 갱신·기억·결합 의존)')
            t['review']['target'] = reasons
            if not reasons:
                rest.append(t)
        n = max(1, round(len(rest) * SAMPLE_RATE)) if rest else 0
        for t in rng.sample(rest, n):
            t['review']['target'] = [f'd: 시나리오별 잔여 10% 무작위 (시드 {SEED})']
        per_scenario[s['scenario_id']] = {
            'turns': len(s['turns']), 'risk': len(s['turns']) - len(rest),
            'sample': n, 'targets': len(s['turns']) - len(rest) + n,
            'remaining_pool': [t['turn'] for t in rest],
            'sample_turns': [t['turn'] for t in rest if t['review']['target']],
        }
    return work, per_scenario


def prepare(root=ROOT):
    paths = sorted((root / 'data/evalsets/springboot-multiturn-v2').glob('*.json'))
    # Historical package input is frozen; later dataset corrections must not rewrite it.
    blobs = {p: subprocess.check_output(['git', 'show', f'86d3bcc:{p.relative_to(root)}'], cwd=root) for p in paths}
    scenarios = [json.loads(blobs[p]) for p in paths]
    assert len(scenarios) == 20 and sum(len(s['turns']) for s in scenarios) == 381
    assert all(s['status'] == 'draft' for s in scenarios)
    changes = json.loads((root / 'docs/experiments/springboot_multiturn_v2/grounding_fixes/changes.json').read_text())
    # Token counts are irrelevant to review. No tokenizer downloads or inference.
    with patch.object(CFG, 'openwiki_dir', root / 'data/openwiki/springboot-en'), patch('corpus.count_tokens', lambda _: 0):
        corpus = load_corpus()
    work, strata = select_targets(scenarios, changes)
    rows, items, docs, dialogues = [], {}, {}, {}
    by_change = {(c['scenario_id'], c['edited_turn']): c for c in changes}
    for s in work:
        dialogues[s['scenario_id']] = s['turns']
        assert not validate_scenario_v2(s), s['scenario_id']
        assert not check_grounding_v2(s, corpus), s['scenario_id']
        by, whole = errors_by_turn(s, corpus)
        assert not whole, whole
        for r, t in zip(rows_for(s, by), s['turns']):
            # This is a new, unjudged review round; never copy AI checks as labels.
            for c in ('standalone_same_fact', 'alt_judge_label', 'verdict', 'memo', 'reviewer'):
                r[c] = ''
            rows.append(r)
            chain = chain_turns(s, t['turn'])
            pages = set(t['evidence_pages'])
            pages.update(e['page'] for e in t['evidence'] if 'page' in e)
            for i in chain:
                pages.update(s['turns'][i]['evidence_pages'])
                pages.update(e['page'] for e in s['turns'][i]['evidence'] if 'page' in e)
            for pg in pages:
                doc = corpus.get(pg)
                resources = re.findall(r'resource: repo://upstream/([^\n]+)', doc.text)
                docs[pg] = {'text': doc.text, 'sha256': doc.sha256,
                    'sources': [{'path': src, 'url': 'https://github.com/spring-projects/spring-boot/blob/3a36e91f4d92d2e5986092baf8fa1e4848098f01/' + src} for src in resources]}
            items[r['row_id']] = {'turn': t, 'chain': chain, 'pages': sorted(pages),
                'scenario_id': s['scenario_id'], 'change': by_change.get((s['scenario_id'], t['turn']))}
    hashes = {str(p.relative_to(root)): digest(blobs[p]) for p in paths}
    identity = digest(json.dumps({'datasets': hashes, 'docs': {k: v['sha256'] for k, v in sorted(docs.items())}}, sort_keys=True).encode())
    reasons = collections.Counter(reason.split(':', 1)[0] for r in rows for reason in r['review_target'].splitlines())
    manifest = {'dataset_baseline': '4b7ffbf52b3270bfabf9122884e49b70daf2c586',
        'fingerprint': identity, 'dataset_hashes': hashes,
        'corpus_hashes': {k: v['sha256'] for k, v in sorted(docs.items())},
        'scenarios': 20, 'turns': 381, 'targets': sum(bool(r['review_target']) for r in rows),
        'risk': sum(s['risk'] for s in strata.values()), 'sample': sum(s['sample'] for s in strata.values()),
        'seed': SEED, 'sample_rate': SAMPLE_RATE, 'strata': strata,
        'reason_counts_overlapping': dict(reasons), 'schema_errors': 0, 'grounding_errors': 0,
        'human_verdicts': 0, 'status': 'draft', 'live_api_calls': 0,
        'mandatory': [{'scenario_id': s, 'turn': t} for s, t in sorted(MANDATORY)]}
    return {'rows': rows, 'items': items, 'docs': docs, 'dialogues': dialogues, 'manifest': manifest, 'columns': COLUMNS, 'checklist': CHECKLIST}


def build(out, root=ROOT):
    if out.exists():
        raise FileExistsError('Existing review package preserved. Choose a new --out directory.')
    data = prepare(root)
    template = (root / 'scripts/springboot_human_review.html').read_text()
    html = template.replace('__PAYLOAD__', json.dumps(data, ensure_ascii=False).replace('<', '\\u003c'))
    out.mkdir(parents=True)
    (out / 'index.html').write_text(html)
    (out / 'manifest.json').write_text(json.dumps(data['manifest'], ensure_ascii=False, indent=2) + '\n')
    with (out / 'review.csv').open('w', encoding='utf-8-sig', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=COLUMNS, lineterminator='\n')
        writer.writeheader(); writer.writerows(data['rows'])
    return data['manifest']


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, default=ROOT / 'docs/review' / NAME)
    args = parser.parse_args()
    print(json.dumps(build(args.out), ensure_ascii=False, indent=2))
