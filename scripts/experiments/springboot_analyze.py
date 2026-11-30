"""Audit and publish only a complete frozen Spring Boot run."""
import collections
import hashlib
import itertools
import json
from pathlib import Path
import runpy
import statistics
import sys
runpy.run_path(str(Path(__file__).with_name('springboot_frozen.py')))
from springboot_frozen import ARGS
from multiturn.replay import build_parser, config_from_args
from multiturn.mt_stats import bootstrap_diff, pair_rows
from multiturn.scenario import load_scenarios
rid=sys.argv[1]
run=Path('results/runs')/f'mt_{rid}'
cfg=config_from_args(build_parser().parse_args(ARGS))
ss=load_scenarios('data/evalsets/springboot-multiturn-v2-api')
scenarios={s['scenario_id']:s for s in ss}
def read(p):
 return [json.loads(l) for l in p.read_text().splitlines() if l.strip()] if p.exists() else []
rows=read(run/'turn_trials.jsonl')
keys=[(r['scenario_id'],r['turn'],r['compressor'],r['sample_idx']) for r in rows]
expected={(s['scenario_id'],t['turn'],c,i) for s in ss for t in s['turns'] for c in cfg.compressors for i in range(2)}
audit={'rows':len(rows),'unique':len(set(keys)),'duplicates':len(keys)-len(set(keys)),'missing':len(expected-set(keys)),'unexpected':len(set(keys)-expected),'by_compressor':dict(collections.Counter(r['compressor'] for r in rows)),'errors':read(run/'errors.jsonl'),'summary_failed':sum(bool(r.get('summary_failed')) for r in rows),'judge_failed_rows':sum(bool(r.get('judge_failed')) for r in rows),'missing_fact_grades':sum(not r.get('summary_failed') and len(r.get('fact_satisfied',[])) != len(scenarios[r['scenario_id']]['turns'][r['turn']]['key_facts']) for r in rows)}
(run/'completion_audit.json').write_text(json.dumps(audit,ensure_ascii=False,indent=2))
assert len(rows)==7640 and set(keys)==expected and audit['duplicates']==0, audit
assert audit['judge_failed_rows']==0 and audit['missing_fact_grades']==0, audit
summary=json.loads((run/'summary.json').read_text())
def avg(v):
 v=[x for x in v if x is not None]; return statistics.mean(v) if v else None
def rate(rs,field):return avg([bool(r.get(field)) for r in rs])
def acc(rs):return avg([r.get('answer_accuracy') for r in rs])
def frac(rs,a,b):
 n=sum(r.get(b,0) or 0 for r in rs);return sum(r.get(a,0) or 0 for r in rs)/n if n else None
def fmt(x,percent=False):return '미측정' if x is None else f'{x*100 if percent else x:.2f}'
trajectories=read(run/'trajectory.jsonl')
metrics={}
for comp in cfg.compressors:
 rs=[r for r in rows if r['compressor']==comp]
 b=(summary['compressors'].get(comp) or {}).get('all',{})
 sources={}
 for src in ['doc','user']:
  flags=[]
  for r in rs:
   t=scenarios[r['scenario_id']]['turns'][r['turn']]
   for i,m in enumerate(t['fact_meta']):
    if m['source']==src and 'setup' not in m.get('tags',[]):
     flags.append((r.get('fact_satisfied') or [False]*len(t['key_facts']))[i])
  sources[src]={'satisfied':sum(f is True for f in flags),'total':len(flags),'accuracy':avg([f is True for f in flags])}
 steps=[r for r in trajectories if r.get('compressor')==comp]
 metrics[comp]={'trials':len(rs),'accuracy':acc(rs),'fact_micro_accuracy':frac(rs,'satisfied_facts','total_facts'),'setup_accuracy':frac(rs,'setup_satisfied','setup_total'),'retention_pct':b.get('retention_pct',100 if comp=='none' else None),'input_reduction_pct':b.get('input_reduction_pct',0 if comp=='none' else None),'total_token_reduction_pct':b.get('total_token_reduction_pct',0 if comp=='none' else None),'input_tokens':sum(r.get('prompt_tokens',0) or 0 for r in rs),'compress_input_tokens':sum(r.get('compress_llm_prompt_tokens',0) or 0 for r in rs),'compress_output_tokens':sum(r.get('compress_llm_completion_tokens',0) or 0 for r in rs),'judge_input_tokens':sum(r.get('judge_prompt_tokens',0) or 0 for r in rs),'judge_output_tokens':sum(r.get('judge_completion_tokens',0) or 0 for r in rs),'answer_cache_hits':sum(bool(r.get('cache_hit')) for r in rs),'summary_calls':sum(r.get('summary_calls',0) or 0 for r in rs),'output_tokens':sum(r.get('completion_tokens',0) or 0 for r in rs),'reasoning_tokens':sum(r.get('reasoning_tokens',0) or 0 for r in rs),'answer_usd_usage':sum((r.get('cost') or {}).get('usd',0) or 0 for r in rs),'judge_usd_usage':sum((r.get('judge_cost') or {}).get('usd',0) or 0 for r in rs),'summary_usd_usage':sum((r.get('compress_cost') or {}).get('usd',0) or 0 for r in rs),'mean_answer_latency_s':avg([r.get('latency') for r in steps]),'mean_answer_plus_compression_latency_s':avg([(r.get('latency') or 0)+(r.get('compression_info') or {}).get('compress_sec',0) for r in steps]),'overflow_rate':rate(rs,'overflow'),'overflow_accuracy':acc([r for r in rs if r.get('overflow')]),'not_found_rate':rate(rs,'not_found'),'summary_failed_rate':rate(rs,'summary_failed'),'sources':sources,'non_inferiority':b.get('non_inferiority'),'turn_bootstrap':b.get('paired_bootstrap_turn'),'scenario_bootstrap':b.get('cluster_bootstrap_scenario')}
comparisons={}
for a,b in itertools.combinations(cfg.compressors,2):
 pairs=pair_rows(rows,b,base=a)
 turn=bootstrap_diff(pairs,unit='turn',boot=10000,seed=42)
 cluster=bootstrap_diff(pairs,unit='scenario',boot=10000,seed=42)
 ci=turn.get('diff_ci',[0,0]); diff=avg([c['answer_accuracy']-a['answer_accuracy'] for a,c in pairs]) or 0
 comparisons[f'{b} minus {a}']={'turn':turn,'scenario':cluster,'meaningful_difference':abs(diff)>0.013 and (ci[0]>0 or ci[1]<0)}
annotations=json.loads(Path('results/springboot_preflight/closed_book_annotations.json').read_text())
grounded_correct={(a['scenario_id'],a['turn']) for a in annotations if a['grounded_correct']}
filtered=[r for r in rows if (r['scenario_id'],r['turn']) not in grounded_correct]
supplement={c:{'turn':bootstrap_diff(pair_rows(filtered,c),unit='turn',boot=10000,seed=42),'scenario':bootstrap_diff(pair_rows(filtered,c),unit='scenario',boot=10000,seed=42)} for c in cfg.compressors if c!='none'}
print('Pairwise and supplementary analysis complete',flush=True)
losses=[]
bykey={(r['scenario_id'],r['turn'],r['sample_idx']):r for r in rows if r['compressor']=='none'}
for r in rows:
 base=bykey[(r['scenario_id'],r['turn'],r['sample_idx'])]
 if r['compressor']!='none' and base.get('answer_accuracy') is not None and r.get('answer_accuracy') is not None and base['answer_accuracy']>r['answer_accuracy']:
  t=scenarios[r['scenario_id']]['turns'][r['turn']]
  losses.append({'scenario':r['scenario_id'],'turn':r['turn'],'sample':r['sample_idx'],'compressor':r['compressor'],'turn_type':t['turn_type'],'question':t['question'],'facts':t['key_facts'],'none_response':base.get('response'),'compressed_response':r.get('response'),'none_flags':base.get('fact_satisfied'),'compressed_flags':r.get('fact_satisfied'),'overflow':r.get('overflow')})
validation=json.loads(Path('results/springboot_preflight/validated.json').read_text())
out={'run_id':rid,'audit':audit,'metrics':metrics,'pairwise':comparisons,'accuracy_by_turn_type':summary['accuracy_by_turn_type'],'accuracy_by_recall_distance':summary['accuracy_by_recall_distance'],'setup_accuracy':summary.get('setup_accuracy'),'excluding_reference_dependency_errors':{c:b.get('depends_on_reference_ok') for c,b in summary['compressors'].items()},'budget':summary.get('budget'),'config':summary['config'],'validation':validation,'closed_book_provenance':annotations,'excluding_existing_grounded_correct':{'excluded_turns':len(grounded_correct),'note':'Original evaluation JSON has no review.flags grounded_memory markers. This separately labelled sensitivity analysis excludes existing grounded correct=true turns, without modifying the dataset or rerunning Closed-book.','comparisons':supplement},'loss_counts':dict(collections.Counter((r['compressor']+' / '+r['turn_type']) for r in losses)),'loss_examples':[r for c in cfg.compressors for r in sorted([x for x in losses if x['compressor']==c],key=lambda x:x['turn_type'] not in ['recall','update'])[:5]],'cost_note':'API usage × repository frozen prices; usage totals can count response-cache reuse. See budget for actual paid requests; not a provider invoice.'}
dest=Path('docs/results');dest.mkdir(parents=True,exist_ok=True)
aggregate_path=dest/'springboot_multiturn_v2_frozen.json'
if aggregate_path.exists():
 previous=json.loads(aggregate_path.read_text())
 if previous.get('run_id')==rid:
  for field in ['case_evidence','actual_api_cost','execution_time','summary_cap_audit','conclusion']:
   if field in previous:out[field]=previous[field]
aggregate_path.write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
lines=['# Spring Boot 멀티턴 문맥 압축 정식 실험','',f'Run: `{rid}`. 완료: {len(rows):,}/7,640 trial.','', '## 1. 실험 개요','', '동일 기준 궤적을 replay하여 동결 압축기 10개, sample 2회로 평가했다. 주 정확도는 setup을 제외한 턴별 key_fact 충족률의 평균이며, fact 전체를 합친 micro 정확도와 setup 정확도는 JSON에 별도로 남겼다.','', '## 2. 데이터셋과 코퍼스','', 'PR #76 API 평가셋 20개, 382턴, 859 facts (setup 102, 주 평가 757). CLI 후보는 포함하지 않았다. main 코퍼스 `data/openwiki/springboot-en/`를 수정 없이 사용했다. main grounding 검사 4건은 동일 근거 페이지 YAML의 정확한 중첩 경로로 보완 확인했다. 파일별 SHA-256은 집계 JSON에 기록했다.','', '## 3. 모델 및 압축 조건','', '답변·요약 gpt-6-luna, 채점 deepseek-flash / fact_judge_v3 / per_fact, Ollama bge-m3 (num_ctx 8192), tiktoken:o200k_base. sample 2, reference sample 0, keep_recent 1, 서버 기본 추론·temperature, 답변 한도 4096, 요약 한도 16384, BM25 가중치 0.5, concurrency 10, cost_mode none. summary_keep_user 목표 상한 미적용을 유지했다. 답변 프롬프트는 도메인명만 Spring Boot로 변경했다.','', '## 4. 전체 성능표','', '| 압축기 | trial | 정확도 % | 유지율 % | 입력 절감 % | 총 토큰 절감 % | 비열등 |','|---|---:|---:|---:|---:|---:|---|']
for c,m in metrics.items():lines.append(f"| {c} | {m['trials']} | {fmt(m['accuracy'],True)} | {fmt(m['retention_pct'])} | {fmt(m['input_reduction_pct'])} | {fmt(m['total_token_reduction_pct'])} | {(m['non_inferiority'] or {}).get('non_inferior','기준')} |")
lines+=['','## 5. 정확도와 토큰 절감률','','총 토큰 절감은 답변 입력·출력 및 압축 LLM 입력·출력을 포함하며, 채점 토큰은 평가 비용으로 분리한다. 출력·추론 토큰 합계, micro 정확도, setup 정확도는 집계 JSON의 metrics에 있다.','','## 6. 질문 유형별 정확도','','| 압축기 | new | followup | recall | update | same_doc_new_topic | synthesis |','|---|---:|---:|---:|---:|---:|---:|']
for c in cfg.compressors:lines.append('| '+c+' | '+' | '.join(fmt(summary['accuracy_by_turn_type'][c].get(tt),True) for tt in ['new','followup','recall','update','same_doc_new_topic','synthesis'])+' |')
lines+=['','## 7. 정보 손실 및 실패 사례','','| 압축기 | overflow % | overflow 정확도 % | NOT FOUND % | 요약 실패 % | doc 충족 % | user 충족 % |','|---|---:|---:|---:|---:|---:|---:|']
for c,m in metrics.items():lines.append('| '+c+' | '+' | '.join(fmt(v,True) for v in [m['overflow_rate'],m['overflow_accuracy'],m['not_found_rate'],m['summary_failed_rate'],m['sources']['doc']['accuracy'],m['sources']['user']['accuracy']])+' |')
lines+=['','recall 거리별 결과와 실제 none 대비 실패 사례(질문·정답 facts·응답·판정)를 JSON에 기록했다. 응답 차이만으로 특정 근거의 압축 누락을 단정하지 않으며, 근거 누락 판단은 trajectory의 messages_sent와 연결해 확인한다.','','## 8. 통계적 검증','','동일 시나리오·턴·sample 쌍을 사용했다. 주 판정은 턴별 sample을 묶은 10,000회 부트스트랩, 보조는 시나리오 군집, seed 42, 95% CI. 비열등 기준은 차이 CI 하한 > −0.10 × none 정확도. 압축기 간 유의미한 차이는 절대 차이 > 1.3%p 및 CI가 0을 제외할 때만 인정하며 다중 비교 보정은 없다. 전체 45개 쌍과 CI는 JSON pairwise에 있다.','','## 9. 실제 실행 비용 및 시간','','API usage와 저장소 동결 단가로 계산한 비용이다. 응답 캐시를 재사용한 실험상 사용량과 실제 요청 지출은 구분한다. 제공사 청구서 금액은 확인하지 않았다. 실제 요청 예산·실행 구간은 JSON budget 및 run_segments.jsonl에 보존한다.','','## 10. Spring Boot 최종 결론','','수치와 통계적 비열등을 함께 검토하여 최종 선택과 계단별 비교를 아래에 작성한다.']
(run/'report_tables_draft.md').write_text('\n'.join(lines)+'\n')
report_path=dest/'springboot_multiturn_v2_frozen.md'
if not report_path.exists():report_path.write_text('\n'.join(lines)+'\n')
print(json.dumps({'run_id':rid,'audit':audit,'metrics':metrics},ensure_ascii=False,indent=2))
