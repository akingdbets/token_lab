"""Read-only offline review of existing Spring Boot drafts; writes reports only.

Does not generate, grade with a model, edit datasets, or record human verdicts.
Run from this worktree with PYTHONPATH=src and the project's Python environment.
"""
from __future__ import annotations
import collections
import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT/'docs/experiments/springboot_multiturn_v2/final_review'
BASE = '5d7d0b76b279514168efad2dc20e2e9067133f70'
spec = importlib.util.spec_from_file_location('crosscheck', ROOT/'scripts/springboot_crosscheck.py')
audit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(audit)
from multiturn.scenario_v2 import chain_turns, covers, section_of, fill_derived


def git_json(rev, path):
    return json.loads(subprocess.check_output(['git','show',f'{rev}:{path}'],cwd=ROOT))


def digest(value):
    return hashlib.sha256(json.dumps(value,ensure_ascii=False,sort_keys=True).encode()).hexdigest()


def attachments(s):
    counts = collections.Counter(p for t in s['turns'] for p in t['evidence_pages'])
    return {'duplicates': {p:n for p,n in counts.items() if n>1},
        'missing': sorted(set(s['bundle'])-set(counts)),
        'outside_bundle': sorted(set(counts)-set(s['bundle'])),
        'over_two': [t['turn'] for t in s['turns'] if len(t['evidence_pages'])>2]}


def stats(data):
    ms=[m for s in data.values() for t in s['turns'] for m in t['fact_meta']]
    return {'scenarios':len(data),'turns':sum(len(s['turns']) for s in data.values()),
        'facts':len(ms),'setup':sum('setup' in m['tags'] for m in ms),
        'main_facts':sum('setup' not in m['tags'] for m in ms),
        'sources':dict(collections.Counter(m['source'] for m in ms)),
        'turn_types':dict(collections.Counter(t['turn_type'] for s in data.values() for t in s['turns']))}


def evidence_refs(s,t,docs):
    refs=[]
    for e in t['evidence']+t.get('alt_evidence',[]):
        ref=copy.deepcopy(e)
        if 'page' in e:
            doc=docs.get(e['page']); loc=docs.locate(e['page'],e['quote'])
            ref.update(location=loc,section=section_of(doc.text,e['quote']),sha256=doc.sha256)
            if loc:
                lines=doc.text.splitlines(); i=loc['line']-1
                ref['context']='\n'.join(lines[max(0,i-2):min(len(lines),i+len(e['quote'].splitlines())+3)])
        else:
            ref['referenced_question']=s['turns'][e['user_turn']]['question']
            ref['within_dependency_chain']=e['user_turn'] in chain_turns(s,t['turn'])
        refs.append(ref)
    return refs


def build():
    data=audit.read_data();docs=audit.load_docs();report=audit.check(data,docs)
    old={sid:git_json(BASE,f'data/evalsets/springboot-multiturn-v2/{sid}.json') for sid in data}
    original={sid:git_json('351041b',f'data/evalsets/springboot-multiturn-v2/{sid}.json') for sid in data}
    changes=[{'scenario_id':sid,'turn':t['turn'],'changed_fields':[k for k in t if t[k]!=o.get(k)],
        'before':o,'after':t} for sid,s in data.items() for t,o in zip(s['turns'],old[sid]['turns']) if t!=o]
    preserved=all({k:v for k,v in s.items() if k!='turns'}=={k:v for k,v in old[sid].items() if k!='turns'} for sid,s in data.items())
    fact_rows=[];dependency_checks=[]
    for sid,s in data.items():
        for t in s['turns']:
            refs=evidence_refs(s,t,docs)
            dependency_checks.append({'scenario_id':sid,'turn':t['turn'],'chain':chain_turns(s,t['turn']),
                'depends_on':t['depends_on'],'direct_dependency_evidence':{str(d):[e for e in t['evidence'] if covers(e,s['turns'][d])] for d in t['depends_on']},
                'changes':t['changes'],'affects':t['affects'],'source_turn':t.get('source_turn')})
            for i,(fact,meta) in enumerate(zip(t['key_facts'],t['fact_meta'])):
                fact_rows.append({'scenario_id':sid,'turn':t['turn'],'fact_idx':i,'question':t['question'],
                    'answer':t['answer'],'asks':t['asks'],'fact':fact,'meta':meta,
                    'evidence':[r for r in refs if r['fact_idx']==i],
                    'depends_on':t['depends_on'],'human_verdict':None,
                    'semantic_entailment_certified':False})
    resolutions=json.loads((audit.OUT/'issue_resolutions.json').read_text());issues=[]
    for r in resolutions:
        i=r['issue'];sid=i['scenario_id'];k=i['turn']; refs=[]
        if sid!='ALL':
            current=data[sid]['turns'][int(k)];matches=current==r['after'];refs=evidence_refs(data[sid],current,docs)
        elif i['uid']=='U-041':
            matches=(audit.DATA/'README.md').read_text()==r['after_document']
        else:matches=None
        note='원문 인용 위치·내용 및 현재 턴과 기존 수정 기록의 일치 확인. 이는 사람의 의미 적합성 승인과 다르다.'
        if i['uid']=='U-008':note='URL 설정 지식의 setup 혼입이 실제로 남음. 직접 근거 추가 시 T7 소제목 충돌 재현. 미해결 유지.'
        elif i['uid'] in ['U-088','U-090','U-093']:
            note='대화에서 말했다는 전제를 뒷받침하는 이전 Q/A가 없으며 첨부 문서에만 존재한다. 표현/회상 측정 정의에 관한 사람 결정 전까지 미승인.'
        elif i['uid']=='U-098':note='source_turn의 첨부는 존재하나 해당 문서 인용/논의는 없다. 자동 소제목 검사 통과가 측정 의미를 보장하지 않음.'
        elif i['uid']=='U-107':note='새 Jackson 2 사실은 직접 원문 근거 있음. validator→Jackson 주제 변경은 동일 측정 목표가 아니며 불가피한 유일 해법이라고 단정하지 않음. 사람 승인 필요.'
        elif i['uid'] in ['U-096','U-108']:note='직접 근거 검토와 별개로 측정 목표 변경에 대한 사람 승인 없음. meaning_change_review.md 참조.'
        elif i['priority'].startswith('4'):note='문서 근거/분류의 기술 점검과 연구 설계 수용은 별개. 기존 사람 판단 필요 유지; 승인 공란.'
        issues.append({'uid':i['uid'],'priority':i['priority'],'scenario_id':sid,'turn':k,
            'status':r['status'],'problem':i['problem'],'previous_reason':r['reason'],
            'current_matches_recorded_after':matches,'recheck_note':note,
            'current_evidence':refs,'before_after_record':f'../crosscheck_fixes/issue_resolutions.json (issue.uid={i["uid"]})',
            'human_verdict':None})
    unresolved=json.loads((audit.OUT/'unresolved.json').read_text())['U-008']
    candidate=copy.deepcopy(data['sb_v2_09']);candidate['turns'][0]=unresolved['rejected_candidate_turn_0']
    candidate_errors=audit.validate_scenario_v2(candidate)+audit.check_grounding_v2(candidate,docs)
    report.update(baseline_commit=BASE,counts=stats(data),generated_counts=stats(original),
        attachments={sid:attachments(s) for sid,s in data.items()},
        all_generation_and_scenario_metadata_preserved=preserved,
        changes_from_baseline=[{k:v for k,v in c.items() if k not in ('before','after')} for c in changes],
        derived_fields_consistent=all(fill_derived(copy.deepcopy(s))==s for s in data.values()),
        issue_status_counts=dict(collections.Counter(r['status'] for r in issues)),
        historical_after_mismatches=[i['uid'] for i in issues if i['current_matches_recorded_after'] is False],
        u008_candidate_errors=candidate_errors,
        current_dataset_hashes={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(audit.DATA.glob('*.json'))},
        human_review_completed=False,external_model_calls=0)
    return report,issues,fact_rows,dependency_checks,changes


def main():
    OUT.mkdir(exist_ok=True)
    report,issues,facts,deps,changes=build()
    outputs={'validation.json':report,'issue_recheck.json':issues,'fact_review.json':facts,'dependencies.json':deps,
        'verified_changes.json':changes}
    for name,value in outputs.items():
        (OUT/name).write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({k:report[k] for k in ['counts','schema_errors','grounding_errors','issue_status_counts','historical_after_mismatches']},ensure_ascii=False,indent=2))
    errors=report['schema_errors']+report['grounding_errors']
    errors+=sum(bool(v) for row in report['attachments'].values() for v in row.values())
    if errors or not report['all_draft'] or not report['all_generation_and_scenario_metadata_preserved']:
        raise SystemExit('Structural failure; see validation.json. Semantic U-008 remains a separate blocker.')

if __name__=='__main__':main()
