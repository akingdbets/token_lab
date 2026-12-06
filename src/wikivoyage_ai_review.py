"""Offline, source-linked AI first-pass overlay. Never edits the frozen study."""
from __future__ import annotations
import argparse,csv,gzip,hashlib,json,re,subprocess
from collections import Counter
from functools import lru_cache
from pathlib import Path
from statistics import mean

ROOT=Path(__file__).resolve().parents[1]
BASE='9aa08e1347d12969ae53639e6a0c07eb3114242d'
DEST=Path('docs/review/wikivoyage_ai_first_pass.json')
DATA=Path('data/evalsets/wikivoyage-multiturn-v2')
CORPUS=Path('data/openwiki/wikivoyage-en')
AUDIT=Path('data/wikivoyage/markdown-v1')
METRICS=Path('docs/analysis/wikivoyage-experiment/trial_metrics.jsonl.gz')
CANDIDATES={(f'wikivoyage_v2_{s:02}',t) for s,t in [(2,17),(5,17),(12,17),(13,17),(17,16)]}
CURRENCY_ID='wikivoyage_v2_19'

def read(path):return json.loads(path.read_text())
def sha(data):return hashlib.sha256(data).hexdigest()
def require(condition,message):
    if not condition:raise ValueError(message)

def frozen_snapshot(root=ROOT):
    """Check every pre-existing tracked blob against PR85, including sheets/results/code."""
    tree=subprocess.check_output(['git','ls-tree','-rz',BASE],cwd=root)
    hashes=[]
    for item in tree.split(b'\0'):
        if not item:continue
        meta,name=item.split(b'\t',1);mode,kind,oid=meta.decode().split();path=name.decode()
        require(kind=='blob','unexpected non-blob in frozen tree: '+path)
        file=root/path
        data=str(file.readlink()).encode() if mode=='120000' else file.read_bytes()
        actual=hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()
        require(actual==oid,'pre-existing frozen file changed: '+path)
        hashes.append(dict(path=path,sha256=sha(data)))
    critical=[h for h in hashes if h['path'].startswith(str(DATA)+'/') or h['path'] in {
        str(METRICS),'docs/experiments/FROZEN_SET.md',
        'docs/review/wikivoyage_multiturn_v2_review.csv','docs/review/wikivoyage_multiturn_v2_review.html',
        'docs/analysis/wikivoyage-experiment/final_analysis.json',
        'docs/analysis/wikivoyage-experiment/result_summary.json',
        'docs/results/wikivoyage_multiturn_v2_frozen.md'}]
    return dict(base_commit=BASE,verified_original_files=len(hashes),changed_original_files=0,
        tree_sha256=sha(json.dumps(hashes,sort_keys=True,separators=(',',':')).encode()),critical_sha256=critical)

class Review:
    def __init__(self,root=ROOT):
        self.root=Path(root);self.citations={};self.findings=[]
        self.scenarios={s['scenario_id']:s for p in sorted((self.root/DATA).glob('*.json')) for s in [read(p)]}
        self.turns={}
        for sid,s in self.scenarios.items():
            for i,t in enumerate(s['turns']):
                require(t['turn']==i,'turn number/index mismatch')
                require((sid,i) not in self.turns,'duplicate turn ID')
                self.turns[sid,i]=t
        require(len(self.scenarios)==20 and len(self.turns)==380,'wrong frozen dataset size')

    @lru_cache(maxsize=None)
    def source(self,source_id):
        return json.loads(gzip.decompress((self.root/AUDIT/(source_id+'.json.gz')).read_bytes()))

    def citation(self,sid,turn,e):
        quote=e['quote'];require(bool(quote),'empty citation')
        if 'page' not in e:
            user_turn=e['user_turn'];question=self.turns[sid,user_turn]['question'];start=question.find(quote)
            require(start>=0,'user quotation not found')
            cite=dict(kind='user',scenario_id=sid,user_turn=user_turn,quote=quote,start=start,end=start+len(quote),
                question_sha256=sha(question.encode()),path=str(DATA/(sid+'.json')),pointer=f'/turns/{user_turn}/question')
        else:
            doc=e['page'];source=self.source(doc.split('/')[0]);record=source['source_record']
            page=next(p for p in source['pages'] if p['doc_id']==doc)
            text=(self.root/CORPUS/doc).read_text();require(sha(text.encode())==page['sha256'],'Markdown SHA mismatch')
            match=re.search(re.escape(quote).replace(r'\ ',r'\s+'),text)
            require(match is not None,'document quotation not found: '+doc+' '+quote)
            start,end=match.span();mappings=[m for m in page['mappings'] if start<m['markdown_end'] and m['markdown_start']<end]
            require(bool(mappings),'citation has no raw source mapping')
            raw_path=Path('data/wikivoyage/en')/record['raw_path'];raw=(self.root/raw_path).read_text()
            require(sha(raw.encode())==record['sha256'],'original source SHA mismatch')
            spans=[]
            for m in mappings:
                a,b=m['source_start'],m['source_end'];excerpt=raw[a:b]
                require(sha(excerpt.encode())==m['source_sha256'],'raw source span SHA mismatch')
                spans.append(dict(start=a,end=b,line_start=raw.count('\n',0,a)+1,
                    line_end=raw.count('\n',0,max(a,b-1))+1,sha256=m['source_sha256'],text=excerpt))
            unsafe=[u for u in source['templates'] if u['disposition']=='unexpanded_preserved'
                and any(u['start']<m['source_end'] and m['source_start']<u['end'] for m in mappings)]
            require(not unsafe,'citation intersects unresolved template')
            cite=dict(kind='document',quote=quote,matched_markdown=text[start:end],path=str(CORPUS/doc),
                doc_id=doc,start=start,end=end,line_start=text.count('\n',0,start)+1,line_end=text.count('\n',0,end-1)+1,
                markdown_sha256=page['sha256'],source_pageid=record['pageid'],revision=record['revid'],
                revision_url=record['revision_url'],source_sha256=record['sha256'],raw_path=str(raw_path),
                license=record['license'],raw_spans=spans,unresolved_template_overlap=False)
        cid='e_'+sha(json.dumps(cite,sort_keys=True,ensure_ascii=False).encode())[:16]
        self.citations[cid]=cite;return cid

    def add(self,sid,turn,category,reason,judgment,manual=False,details=None,extra_evidence=()):
        t=self.turns[sid,turn]
        evidence=[]
        for e in t['evidence']+t.get('alt_evidence',[])+list(extra_evidence):
            require('fact_idx' not in e or 0<=e['fact_idx']<len(t['key_facts']),'bad fact index')
            cid=self.citation(sid,turn,e)
            evidence.append(dict(citation_id=cid,**({'fact_idx':e['fact_idx']} if 'fact_idx' in e else {})))
        self.findings.append(dict(finding_id=f'{sid}#{turn:02}:{category}',item_id=f'{sid}#{turn:02}',
            scenario_id=sid,turn=turn,turn_numbering='zero_based',category=category,
            path=str(DATA/(sid+'.json')),pointer=f'/turns/{turn}',question=t['question'],
            key_facts=t['key_facts'],fact_meta=t['fact_meta'],reason=reason,judgment=judgment,
            needs_manual_confirmation=manual,human_review='not_performed',evidence=evidence,details=details or {}))

    def inspect(self):
        for (sid,k),t in sorted(self.turns.items()):
            if t['closed_book_knowledge']['accuracy_main']==1.0:
                self.add(sid,k,'closed_book_knowledge_correct',
                    '저장된 문서 없는 지식 응답이 기존 채점에서 주 fact 완전 정답이었다. 일반 지식·기억·추측의 기여를 구별할 수 없는 단일 관측이다.',
                    'observed_closed_book_correct',details=dict(accuracy_main=1.0,
                        response=t['closed_book_knowledge']['response'],fact_results=t['closed_book_knowledge']['fact_results'],
                        model=t['closed_book_knowledge']['model'],primary_exclusion=False))
            if t['closed_book_grounded']['accuracy_main']==1.0:
                self.add(sid,k,'closed_book_grounded_correct','문서 없는 grounded 응답도 기존 채점에서 주 fact 완전 정답이었다.',
                    'observed_grounded_memory',details=dict(accuracy_main=1.0,response=t['closed_book_grounded']['response'],primary_exclusion=False))
            if t['turn_type']=='update':
                changes=t['changes'];require(bool(changes),'update missing changes')
                checks=[]
                for c in changes:
                    indices=[i for i,(f,m) in enumerate(zip(t['key_facts'],t['fact_meta'])) if m['source']=='user' and c['to'] in f]
                    require(bool(indices),'no user fact containing new value')
                    check=dict(change=c,new_value_in_current_question=c['to'] in t['question'],user_fact_indices=indices,
                        all_new_value_user_facts_setup=all('setup' in t['fact_meta'][i]['tags'] for i in indices),
                        same_turn_user_evidence=all(any(e.get('user_turn')==k and e.get('fact_idx')==i
                            and c['to'] in e['quote'] for e in t['evidence']) for i in indices))
                    require(all(check[x] for x in ['new_value_in_current_question','all_new_value_user_facts_setup','same_turn_user_evidence']),
                        'update assumption requires manual inspection')
                    checks.append(check)
                self.add(sid,k,'update_current_value_setup',
                    '새 설정값이 현재 질문에 직접 제시되며 해당 사용자 fact는 setup이다. 주 정확도는 이 설정 복사를 제외한다.',
                    'confirmed_interpretation_limit',details=dict(changes=checks,
                        setup_fact_indices=[i for i,m in enumerate(t['fact_meta']) if 'setup' in m['tags']],
                        not_a_past_setting_memory_success_metric=True))
            if t['turn_type']=='recall':
                main=[i for i,m in enumerate(t['fact_meta']) if 'setup' not in m['tags']]
                sources={t['fact_meta'][i]['source'] for i in main}
                classification='document_information_recall' if sources=={'doc'} else 'user_setting_and_document_recall' if sources=={'user','doc'} else 'needs_manual_confirmation'
                require(all(any(e.get('fact_idx')==i and ('page' in e if t['fact_meta'][i]['source']=='doc' else e.get('user_turn',k)<k)
                    for e in t['evidence']) for i in main),'recall fact lacks matching original-source witness')
                self.add(sid,k,'recall_fact_source',
                    '실제 질문·key_fact·source 메타데이터와 인용 원문을 대조해 사용자 개인 설정과 문서 사실 요구를 구분했다.',
                    classification,classification=='needs_manual_confirmation',dict(scored_fact_sources=sorted(sources),
                        document_only=sources=={'doc'},first_pass_candidate=(sid,k) in CANDIDATES,
                        does_not_establish_personal_memory_success=sources=={'doc'}))
        money=(self.root/CORPUS/'48/part-012.md').read_text()
        currency_quote=next(l for l in money.splitlines() if l.startswith('In Fiji the currency is'))
        transport=(self.root/CORPUS/'48/part-008.md').read_text()
        transport_quote=next(l for l in transport.splitlines() if l.startswith('Fiji has a variety of public transport options'))
        for k in (7,16):
            self.add(CURRENCY_ID,k,'currency_comparison',
                '원문은 $를 Fijian dollar(FJD)로 정의하고 있어 동일 통화 해석을 지지한다. 다만 FJ$ 표기의 명시적 확장 및 통화 정의 문단은 실제 번들/인용에 없다. '
                'turn7은 비교 key_fact, turn16은 exceeded it이라는 질문 전제의 입력 근거 충분성을 추가 확인해야 한다.',
                'needs_manual_confirmation',True,dict(source_dollar_convention='Fijian dollar / FJD',
                    source_context_supports_same_currency=True,confirmed_wrong_answer=False,
                    currency_definition_doc='48/part-012.md',currency_definition_in_bundle='48/part-012.md' in self.scenarios[CURRENCY_ID]['bundle'],
                    fj_dollar_symbol_expansion_explicit_in_cited_bike_sentence=False,
                    affected_fact_indices=[1] if k==7 else [],affected_question_premise=k==16,
                    original_answer_unchanged=True),extra_evidence=[dict(page='48/part-012.md',quote=currency_quote),dict(page='48/part-008.md',quote=transport_quote)])

    def supplementary(self):
        rows=[json.loads(l) for l in gzip.decompress((self.root/METRICS).read_bytes()).splitlines()]
        # Reuse PR85's exact-grid audit; no model, grader or bootstrap call.
        from wikivoyage_results import audit_rows
        audit_rows(rows)
        excluded={key for key,t in self.turns.items() if t['closed_book_knowledge']['accuracy_main']==1.0}
        updates={key:t for key,t in self.turns.items() if t['turn_type']=='update'};checked=0
        for r in rows:
            key=(r['scenario_id'],r['turn'])
            if key not in updates:continue
            t=updates[key];idx=[i for i,m in enumerate(t['fact_meta']) if 'setup' in m['tags']]
            require(r['setup_fact_indices']==idx,'actual setup indices differ')
            flags=[f for i,f in enumerate(r['fact_satisfied']) if i not in idx]
            require(flags and all(isinstance(f,bool) for f in flags),'missing main fact judgments')
            require(r['total_facts']==len(flags) and r['setup_total']==len(idx),'actual setup denominator differs')
            require(abs(r['answer_accuracy']-sum(flags)/len(flags))<1e-12,'actual primary accuracy includes setup')
            checked+=1
        names={'N':'none','R25':'per_message(rule)>query_select_hybrid(r=0.25)','H50':'query_select_hybrid(r=0.5)'}
        out={}
        for label,comp in names.items():
            group=[r for r in rows if r['compressor']==comp];kept=[r for r in group if (r['scenario_id'],r['turn']) not in excluded]
            require(len(group)==760 and len(kept)==550,'wrong supplementary denominator')
            out[label]=dict(all_trial_rows=len(group),original_accuracy=mean(r['answer_accuracy'] for r in group),
                retained_trial_rows=len(kept),retained_accuracy=mean(r['answer_accuracy'] for r in kept),
                retained_accuracy_sum=sum(r['answer_accuracy'] for r in kept))
        for m in out.values():
            m['original_retention_pct']=100*m['original_accuracy']/out['N']['original_accuracy']
            m['retained_retention_pct']=100*m['retained_accuracy']/out['N']['retained_accuracy']
        return dict(post_hoc=True,primary_results_overwritten=False,new_paid_api_calls=0,
            selection='Exclude exactly stored closed_book_knowledge.accuracy_main == 1.0; identical turn keys for N/R25/H50 and both samples.',
            excluded_turns=len(excluded),retained_turns=len(self.turns)-len(excluded),samples=2,metrics=out,
            estimator='Arithmetic mean of setup-excluded answer_accuracy over paired turn/sample rows, matching primary estimator. No new NI test.',
            interpretation='Exploratory sensitivity analysis on outcome-defined subset; not a replacement evaluation set or confirmatory non-inferiority claim.',
            update_trial_rows_setup_split_verified=checked)

    def build(self):
        before=frozen_snapshot(self.root);self.inspect();supp=self.supplementary()
        categories=dict(sorted(Counter(f['category'] for f in self.findings).items()))
        recalls=[f for f in self.findings if f['category']=='recall_fact_source']
        actual={(f['scenario_id'],f['turn']) for f in recalls if f['details']['document_only']}
        require(actual==CANDIDATES,'document-only recall candidates differ; inspect before publishing')
        require(categories==dict(closed_book_knowledge_correct=105,closed_book_grounded_correct=1,
            update_current_value_setup=40,recall_fact_source=60,currency_comparison=2),'review category counts changed')
        with (self.root/'docs/review/wikivoyage_multiturn_v2_review.csv').open(encoding='utf-8-sig',newline='') as f:
            human=list(csv.DictReader(f))
        require(len(human)==380 and all(not r['verdict'].strip() and not r['reviewer'].strip() for r in human),'unexpected human review state')
        require(before==frozen_snapshot(self.root),'frozen files changed during review')
        return dict(schema_version=1,review_kind='AI_first_pass',review_date='2026-12-04',reviewer='Codex assistant; offline source-linked inspection',
            method='Deterministic extraction plus assistant inspection of flagged questions and original versioned text. No new LLM API evaluation.',
            human_review='not_performed',human_reviewed_turns=0,paid_llm_api_calls=0,existing_primary_results_unchanged=True,
            turn_numbering='zero_based; matches dataset turn and /turns array index',
            scope=dict(closed_book_screened_turns=380,update_inspected_turns=40,recall_inspected_turns=60,currency_inspected_turns=2),
            counts=dict(finding_records=len(self.findings),unique_flagged_or_classified_turns=len({f['item_id'] for f in self.findings}),
                by_category=categories,by_judgment=dict(sorted(Counter(f['judgment'] for f in self.findings).items())),
                needs_manual_confirmation=sum(f['needs_manual_confirmation'] for f in self.findings),
                recall_document_only=len(actual),recall_user_setting_and_document=60-len(actual),citations=len(self.citations)),
            frozen_integrity=before,findings=self.findings,citations=self.citations,supplementary=supp,
            limitations=['AI first-pass annotations are not human review or full semantic certification.',
                'Closed-book correctness is one stored model/judge observation; it does not prove that every reader could answer from general knowledge.',
                'Currency suspicion is not a confirmed error: full-source prose supports FJD, but input-scope/notation adequacy awaits human confirmation.',
                'Update accuracy measures non-setup answers under a current-question value change; not retention of old user settings.',
                'Document-only recall tests earlier document information, not personal-setting memory.'])

def markdown(report):
    c=report['counts'];s=report['supplementary'];lines=[
        '# Wikivoyage 1차 AI 검수 — 별도 주석 기록','',
        '**사람 검수는 0/380이며 완료 처리하지 않았다.** 이 파일은 PR #85 기준 원본을 수정하지 않는 AI 1차 검수 기록이다. 새 유료 API 호출은0이며 기존 정답·fact·문서·7,600건 결과·주 정확도·NI를 덮어쓰지 않았다.','',
        f"기준 commit: `{BASE}`. 문항 번호는 JSON과 같은0-based다. 기록{c['finding_records']}건은 중복 범주를 포함하며 고유 문항은{c['unique_flagged_or_classified_turns']}개다.",'',
        '## 범주와 해석','',
        '| 범주 | 기록 수 |','|---|---:|']
    lines += [f'| {k} | {v} |' for k,v in c['by_category'].items()]
    lines += ['','A: Fiji 원문 revision5446922는 `$`를 Fijian dollar(FJD)라고 명시한다. 미해석 환율 template은 근거로 사용하지 않았다. 이 문장은48/part-012.md에 있으나 시나리오19의 실제 번들에는 없다. 실제 입력48/part-008.md의 교통 요금 문단에도 Fiji dollars라는 힌트가 있어 해당 인용도 함께 기록했다. 전역 정의 문단 부재만으로 통화 오류를 확정하지 않는다. 따라서 금액 자체가 틀렸다고 확정하지 않고, FJ$ 표기와 비교 전제의 입력 근거 충분성을 두 문항 모두 `needs_manual_confirmation`으로 기록했다. turn7은 비교 fact, turn16은 질문의 exceeded it 전제가 확인 대상이다. 답은 그대로다.','',
        'B: 저장된 closed_book_knowledge.accuracy_main==1.0은105/380건이다. 이는 기존 모델·채점기의 단일 관측이며 일반 지식으로 항상 답할 수 있음을 증명하지 않는다. wikivoyage_v2_01 turn15의 grounded 완전 정답도 별도 기록했다. 전부 기존 주요 정확도에 유지한다.','',
        f"C: update40개 모두 새 값이 현재 질문에 문자 그대로 포함되고 사용자 설정 fact가 setup이다. 실제 결과{s['update_trial_rows_setup_split_verified']}행에서 setup 인덱스와 주 점수 분리를 검증했다. `src/multiturn/fact_tags.py::split_grade`는 setup을 채점하되 answer_accuracy에서 제외하고 setup_accuracy에 별도 기록한다. `src/multiturn/replay.py`도 이 함수를 사용한다. 따라서 update 정확도는 과거 설정 기억 성공률이 아니다. 적용된 새 값으로 문서 규칙·조건을 답하는 능력도 포함한다.",'',
        'D: recall60개 중 문서 사실만 묻는 것은5개이며 기존 후보와 정확히 일치한다(02/17,05/17,12/17,13/17,17/16). 나머지55개는 사용자 설정과 문서 사실을 함께 묻는다. 문서 사실 회상도 대화 이력 의존일 수 있지만 개인 설정 기억과 동일한 개념으로 집계하면 안 된다. 이는 질문·fact·근거에 기반한 AI 1차 분류다.','',
        '## 사후 보조 분석','',
        '105개 closed-book 완전 정답 턴만 보조 집계에서 제외했다. 원본은 그대로275턴·각 조건550행·동일한 N/R25/H50 짝으로 계산했다. 기존의 setup 제외 턴별 정확도 평균을 썼다. NI를 새로 주장하지 않으며 사후 outcome 기준 부분집합의 탐색적 민감도 분석이다.','',
        '| 조건 | 기존 정확도% | 기존 유지율% | 보조 정확도% | 보조 유지율% | 보조 행 |','|---|---:|---:|---:|---:|---:|']
    for k,m in s['metrics'].items():lines.append(f"| {k} | {m['original_accuracy']*100:.4f} | {m['original_retention_pct']:.4f} | {m['retained_accuracy']*100:.4f} | {m['retained_retention_pct']:.4f} | {m['retained_trial_rows']} |")
    lines += ['','## 문항별 검수 기록','',
        '원문 근거의 정확한 인용·Markdown 줄/offset·원본 span·page ID·revision·SHA256은 동반 JSON citations에 연결했다. 아래 근거 ID는 JSON의 citations 키다. 사용자 인용은 원래 사용자 턴과 JSON pointer에 연결한다.','',
        '| 문항 ID | 범주 | 판정 | 추가 확인 | 의심 이유/원문 근거 |','|---|---|---|---|---|']
    for f in report['findings']:
        evidence=[]
        for e in f['evidence']:
            cite=report['citations'][e['citation_id']]
            label=(cite['doc_id']+':'+str(cite['line_start'])) if cite['kind']=='document' else ('user turn '+str(cite['user_turn']))
            link='../../'+cite['path']+('#L'+str(cite['line_start']) if cite['kind']=='document' else '')
            excerpt=cite['quote'][:110].replace('|','\\|').replace('\n',' ')
            evidence.append(f'[{label}]({link}) “{excerpt}{"…" if len(cite["quote"])>110 else ""}” ({e["citation_id"]})')
        evidence='; '.join(evidence)
        reason=f['reason'].replace('|','\\|').replace('\n',' ')
        lines.append(f"| {f['item_id']} | {f['category']} | {f['judgment']} | {'필요' if f['needs_manual_confirmation'] else '아니오'} | {reason} 근거: {evidence} |")
    lines += ['','## 무결성·재현','',
        f"PR #85의 기존 tracked 파일{report['frozen_integrity']['verified_original_files']}개를 Git blob과 대조했고 변경0개다. 데이터·결과·원래 사람 검수 CSV/HTML·FROZEN_SET 해시는 JSON에 보존했다. 사람 검수 verdict/reviewer380행은 빈칸 그대로다.",'',
        '```sh','PYTHONPATH=src python -m wikivoyage_ai_review','```','',
        '생성기는 기존 파일 변경·문항 번호 불일치·인용 누락·원문 SHA 불일치·미해석 template 근거·범주 수 불일치·setup 점수 혼입을 거부한다. AI 1차 검수의 의미 판단에는 오류가 있을 수 있으므로 이 기록을 사람 승인으로 사용하지 않는다.']
    return '\n'.join(lines)+'\n'

def main():
    parser=argparse.ArgumentParser(__doc__);parser.parse_args()
    report=Review().build();(ROOT/DEST).write_text(json.dumps(report,ensure_ascii=False,indent=1)+'\n')
    (ROOT/DEST.with_suffix('.md')).write_text(markdown(report))
    print(json.dumps(report['counts'],ensure_ascii=False));print(json.dumps(report['supplementary']['metrics']))
if __name__=='__main__':main()
