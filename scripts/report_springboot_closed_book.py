"""Write final candidate/PR reports from completed measurements, not guesses."""
import json,subprocess,hashlib
from springboot_api_review_status import load_review_status,review_text
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];BASE=ROOT/'docs/experiments/springboot_multiturn_v2';CB=BASE/'closed_book_api';FIN=BASE/'finalization'

def main():
 human=load_review_status(ROOT);review_summary=review_text(human)
 m=json.loads((CB/'metrics.json').read_text());u=json.loads((CB/'usage_cost.json').read_text());c=json.loads((CB/'completion.json').read_text());tests=json.loads((FIN/'tests_summary.json').read_text());v=json.loads((FIN/'automatic_validation.json').read_text());pres=json.loads((FIN/'preservation.json').read_text())
 assert c['completed']and tests['successful']and not v['schema_error_count']and not v['grounding_error_count']
 pct=lambda n:'N/A'if n is None else f'{n*100:.2f}%'
 K=m['knowledge']['all'];G=m['grounded']['all']
 parts=['# Spring Boot API 멀티턴 v2 최종 후보본 보고서','',
'**Closed-book 두 모드 20개·382턴(총 764개 검사)을 완료했다. 문항 수정·삭제·재생성 없이 자동 검증을 통과했다.** '+review_summary+' 모든 시나리오는 별도 final 승인이 없는 draft 최종 후보본이다.','',
'## 1. 데이터셋과 생성 이력','',
'- 후보 경로: `data/evalsets/springboot-multiturn-v2-api/sb_api_v3_01.json` ~ `sb_api_v3_20.json`. **20개 / 382턴 / 859 facts / setup 102 / main 757 / doc 651 / user 208**. user의 main(non-setup)은 106개다.',
'- 원본 생성은 기존 `src/multiturn/scenario_gen.py`와 v3 도메인 치환 프롬프트를 실제 API로 실행했다. 요청/성공 응답 모델 필드는 gpt-6.1-sol이며 내부 immutable snapshot ID는 확인 불가다. 최초 826 facts에서 국소 교정을 거쳤다.',
'- Spring Boot v4.2.0 공식 문서 SHA `3a36e91f4d92d2e5986092baf8fa1e4848098f01`, OpenWiki 0.7.0, `data/openwiki/springboot-en/SOURCE.md` 기준이다.',
'- 교정 이력: 생성 `cbd9caf7` → 근거/채점 교정 `730682ac` → Claude/GPT 교차 반영 `393cc3fc` → YAML 4건·접근 2건·소제목 2건 및 엄격한 ## 2건 해결 `cf862963`. 세부 전후는 api_corrections/, api_crosscheck_fixes/, grounding_resolution/에 보존한다.',
'- **이번 검사 동안 원본 후보 JSON과 생성 로그는 바뀌지 않았다.** 이전 Codex CLI 20개·381턴 후보 `data/evalsets/springboot-multiturn-v2/`는 별도 보존하며 대상에 섞지 않았다.','',
'## 2. 승인·실행 조건','',
'- 사용자가 DeepSeek JUDGE_API_KEY 사용을 명시 승인하고 이전 보류를 철회했다. 루트 .env의 명시적인 ANSWER_*/JUDGE_*만 사용했고 generic/Codex 인증 fallback은 비활성화했다. 키/인증 헤더는 기록하지 않았다.',
'- 두 공급자의 /v1/models 조회가 HTTP 200이며 정확한 gpt-6-luna / deepseek-flash ID 지원을 확인했다. 실제 성공 응답의 모델 필드는 아래 usage 기록과 같다. 별도 서버 내부 snapshot은 확인 불가다.',
f'- 기준 실행: `{c["run_dir"]}`. 실행 시 데이터 커밋 `cf862963c4f617868b795d46ca40f0f50fb5962d`. code/prompt 스냅샷과 SHA는 `closed_book_api/source_manifest.json`, `run_artifacts_manifest.json`에 보존한다.',
'- **기존 FastAPI 코드 그대로 재사용:** closed_book_v2.check_scenario → check_knowledge/check_grounded → 기존 _grade(fact_judge_v3/per_fact) → main_accuracy. 새 래퍼는 인증·원본 복사·HTTP 기록·체크포인트·실행 병렬화만 담당한다. 해당 기존 파일과 채점 프롬프트는 변경하지 않았다.',
'- knowledge는 원래 CLOSED_BOOK_PROMPT(UNKNOWN), grounded는 mt_answer_v2의 user_no_docs(NOT FOUND)이다. 기존 지원 옵션으로 system의 도메인 표현만 Spring Boot로 치환했다.',
'- Answer는 gpt-6-luna / reasoning server_default / temperature 미전송 / max completion 4096. Judge는 deepseek-flash / 기존 설정과 per_fact·대안 기준을 사용했다. 파라미터 자동 재시도도 원래 LLM 코드다.',
'- **Answer의 실제 전송 messages를 원래 no-doc/no-history 메시지와 요청마다 정확히 대조했다.** OpenWiki 원문, 이전 대화, 기준 정답 또는 key_facts를 Answer에 첨부하지 않았다. Judge에는 원래 채점 절차대로 기준 정답/fact/대안을 제공했다.',
'- 기존 CLI가 JSON에 결과를 쓰는 특성이 있어 원본 대신 복사본을 검사했다. 결과 포함 복사본은 `closed_book_api/scored_scenarios/`의 20개 JSON이다. 기존 입력과 같은 문항이며 closed_book_knowledge/grounded 필드만 추가돼 있다. **두 디렉터리를 합쳐 40개로 집계하면 안 된다.**','',
'## 3. Closed-book 결과','',
'주 정확도는 기존 main_accuracy를 턴별로 계산한 후 유효 턴에 대해 평균한 **setup 제외 턴 macro**다. 별도의 fact micro 및 setup 보조값도 남겼다. UNKNOWN/NOT FOUND는 원래 코드대로 0, 빈 응답이나 채점 불능으로 accuracy=null인 턴은 평균/해당 fact 집계에서 제외하고 수를 공개한다. 두 모드는 목적이 달라 합쳐 단일 정확도로 만들지 않는다.','',
'| 지표 | knowledge | grounded(무문서 mt_answer_v2) |','|---|---:|---:|',
f'| 전체 fact 포함 턴 macro | {pct(K["accuracy_all_turn_macro"])} | {pct(G["accuracy_all_turn_macro"])} |',
f'| **setup 제외 턴 macro** | **{pct(K["accuracy_main_turn_macro"])}** | **{pct(G["accuracy_main_turn_macro"])}** |',
f'| 전체 fact micro | {pct(K["facts_all"]["accuracy"])} | {pct(G["facts_all"]["accuracy"])} |',
f'| setup 제외 fact micro | {pct(K["facts_main"]["accuracy"])} | {pct(G["facts_main"]["accuracy"])} |',
f'| doc fact(main) micro | {pct(K["doc_main"]["accuracy"])} ({K["doc_main"]["correct"]}/{K["doc_main"]["total"]}) | {pct(G["doc_main"]["accuracy"])} ({G["doc_main"]["correct"]}/{G["doc_main"]["total"]}) |',
f'| user fact(main) micro | {pct(K["user_main"]["accuracy"])} ({K["user_main"]["correct"]}/{K["user_main"]["total"]}) | {pct(G["user_main"]["accuracy"])} ({G["user_main"]["correct"]}/{G["user_main"]["total"]}) |',
f'| user fact(setup 포함) micro | {pct(K["user_including_setup"]["accuracy"])} | {pct(G["user_including_setup"]["accuracy"])} |',
f'| setup 보조 정확도 | {pct(K["setup_aux"]["accuracy"])} | {pct(G["setup_aux"]["accuracy"])} |',
f'| main 완전 정답 턴 / 전체 382 | {K["fully_correct_main_turns"]}/382 | {G["fully_correct_main_turns"]}/382 |',
f'| 유효 정확도 턴 / null 턴 | {K["valid_accuracy_turns"]} / {K["null_accuracy_turns"]} | {G["valid_accuracy_turns"]} / {G["null_accuracy_turns"]} |',
f'| UNKNOWN / NOT FOUND | {K["unknown"]} / {K["not_found"]} | {G["unknown"]} / {G["not_found"]} |',
f'| 빈 응답 / 출력 한도 도달 | {K["empty"]} / {K["truncated"]} | {G["empty"]} / {G["truncated"]} |','',
'`closed_book_api/metrics.json`에는 모든 집계의 분모·정답 수를 보존했다. source는 기존 fact_meta 라벨이며 applied-setting의 혼합 출처 등 기존 의미적 한계는 남는다.','',
'### 시나리오별 setup 제외 턴 macro','',
'| 시나리오 | 턴 | knowledge | grounded |','|---|---:|---:|---:|']
 for sid,k in m['knowledge']['by_scenario'].items():
  g=m['grounded']['by_scenario'][sid];parts.append(f'| {sid} | {k["turns"]} | {pct(k["accuracy_main_turn_macro"])} | {pct(g["accuracy_main_turn_macro"])} |')
 parts+=['','### 질문 유형별 setup 제외 턴 macro','','| 유형 | 턴 | knowledge | grounded |','|---|---:|---:|---:|']
 for qt,k in m['knowledge']['by_question_type'].items():
  g=m['grounded']['by_question_type'][qt];parts.append(f'| {qt} | {k["turns"]} | {pct(k["accuracy_main_turn_macro"])} | {pct(g["accuracy_main_turn_macro"])} |')
 parts+=['',
'- 완전 정답 문항 전체: `closed_book_api/correct_items.json`(mode/sid/turn/SQ/기준 정답/실제 응답 포함).',
'- 부분 정답·오답·UNKNOWN/NOT FOUND·사용 불가 응답: `closed_book_api/difficult_items.json`. 이것은 이번 실행 결과 분류이며 객관적 난이도/영구 제외 판정이 아니다.',
'- turn_type별 상세 지표 및 원본 per_fact 결과/usage는 metrics.json과 closed_book.jsonl에 있다. **맞힌/못 맞힌 결과를 근거로 문항을 삭제·수정·재생성하지 않았다.**','',
'## 4. API 사용량·오류·비용','',
'| 역할 | 실제 model 필드 / 횟수 | 입력 | 출력 | cached input | cache write |','|---|---|---:|---:|---:|---:|']
 for role in ['answer','judge']:
  z=u['reported_usage_totals'][role];models=', '.join(f'{k.split(":",1)[1]} ({n})'for k,n in u['served_model_counts'].items()if k.startswith(role+':'))
  parts.append(f'| {role} | {models} | {z.get("prompt_tokens",0):,} | {z.get("completion_tokens",0):,} | {z.get("cached_tokens",0):,} | {z.get("cache_write_tokens",0):,} |')
 parts+=['',
f'- HTTP 상태별 횟수: `{u["http_status_counts"]}`. transport 실패 {len(u["transport_failures"])}건. 성공 응답 중 비용 정보 불완전 {len(u["successful_calls_without_full_cost_information"])}건.',
f'- **실제 API usage × 확인된 공시 단가 환산액: USD {u["list_cost_usd_30m"]:.8f}** (Answer {u["cost_by_role"]["answer"]:.8f}, Judge {u["cost_by_role"]["judge"]:.8f}). 12h cache-write 대안 상한 {u["list_cost_usd_12h_upper"]:.8f}. 미확인 usage가 있다면 이 금액은 알려진 부분의 합일 뿐이며 미확인액은 추정하지 않는다.',
'- **실제 invoice 청구액은 확인 불가(null)**다. 계정 크레딧·세금·계약 할인 등은 추측하지 않는다. reasoning은 completion에 이미 포함되어 재과금 계산하지 않았다. 400 오류 응답에 없는 usage를 만들어 넣지 않았다.',
'- [OpenAI Standard 가격](https://developers.openai.com/api/docs/pricing.md): gpt-6-luna short-context input 0.10/output 0.50/cached 0.01/cache write 30m 0.125 (USD/1M). [DeepSeek 가격](https://api-docs.deepseek.com/quick_start/pricing/): 이 실행의 주말 UTC는 off-peak이며 miss 0.15/hit 0.003/output 0.60이다. 프로젝트 공용 data/pricing.json의 peak 단가는 변경하지 않았다.',
'- 실패 요청·파라미터 재시도·실제 request/response/usage/request ID/시간/원본 model 필드는 raw run에 전부 보존했다. max_tokens 거부 시 max_completion_tokens로 전환한 것은 기존 코드의 처리이며 오류를 숨기거나 별도 모델로 바꾸지 않았다.',
'- `usage_cost.json`의 호출별 내역과 pricing_basis.json을 참조한다. **이는 API 사용량이며 ChatGPT/Codex 구독 사용량이 아니다.** 과거 생성 비용은 api_regeneration/의 별도 기록이고 이번 Closed-book 금액과 혼동하지 않는다.','',
'## 5. 최종 자동 검증과 보존','',
f'- Closed-book 완료 후 최종 검증: schema {v["schema_error_count"]}, grounding {v["grounding_error_count"]}, 입력 무결성 {v["input_integrity_error_count"]} 오류. **20/20 통과**, bundle 중복/누락/범위 밖 0. 전체 859 facts의 source/setup/인용·2개 대안 근거 및 382턴 독립 질문 entity/기술토큰 누출 검사 통과.',
f'- 전체 회귀 **{tests["tests_run"]}개 실행, 실패 {tests["failures"]}, 오류 {tests["errors"]}, skip {tests["skipped"]}**. 기존 독립 실험 artifact 미생성 조건의 skip이며 모델/API 호출 없는 단위 테스트를 포함한다. socket 연결과 HF/Transformers 네트워크를 차단해 한 번 실행했다.',
f'- 기준 tracked 파일 {pres["tracked_files_checked"]}개 및 원본 API artifact {pres["original_api_artifacts_checked"]}개를 비교했다. 허용된 최신 검수 메타데이터 변경은 preservation.json에 구분하며 데이터/생성 로그 등 보호 대상의 예상 외 변경은 0이다. 후보 JSON의 Q/A/key_facts/status/generation 및 Closed-book 결과는 그대로다.',
'- 최종 검증 근거는 finalization/automatic_validation.json, fact_source_setup.json, standalone.json, tests.log, tests_summary.json, preservation.json이다. 첫 인증 보류 기록은 finalization_before_judge_authorization/에 이력으로 남겼으며 현재 실행 상태와 구별한다.','',
'## 6. 사람 검수와 연구 방법론 제한','',
'- **Claude·ChatGPT 독립 검수 및 교차 검증 수행 / Codex 오류 수정·자동 검증 수행.** '+review_summary,
'- 사용자 확인 기준 전체 OK는 finalization/human_review_verdicts.json에 전사했다. 기존 검수표 공란은 역사적 기록으로 보존하며 최신 상태의 근거는 finalization/human_review_confirmation.json이다. 사람 검수 완료와 데이터셋 final 승인은 별개이며 모든 시나리오는 draft다.',
'- Closed-book 결과는 사전 지식·질문 자체 정보로 답할 수 있는 정도를 보여 주며 실제 압축기 일반화 성능이나 인용의 의미적 충분성을 보증하지 않는다. Judge 역시 AI이며 오류 가능성과 per_fact 라벨/대안의 의미 한계가 있다.',
'- 단일 실행/seed best effort/서버 alias로 인한 재현 한계, v2 파일럿과 v3 비교군 차이, 생성 후 국소 교정·06 대화 재배치·4개 주제 변경, 혼합 출처 fact와 부분점수/반복 회상/standalone 의미 검토 한계는 그대로 공개한다.',
'- 이번 정정은 사용자 직접 검수 확인의 전사다. Codex의 추가 의미 검수, Replay, API 호출, 문항 선택·재생성·데이터 변경은 하지 않았다. 이전 미실시 상태는 finalization/human_review_history/에 원래 바이트로 보존했다.','',
'## 7. 재현·Git·PR 준비','',
'```sh',
'cd /Users/jeonkangmu/Desktop/token_lab/.worktrees/springboot-multiturn',
'# 아래 실행은 새 유료 API run을 만든다. 원본 입력은 바꾸지 않는다.',
'/Users/jeonkangmu/Desktop/token_lab/.venv/bin/python scripts/run_springboot_closed_book_api.py --workers 4',
'# 완료된 최신 run의 오프라인 집계',
'/Users/jeonkangmu/Desktop/token_lab/.venv/bin/python scripts/summarize_springboot_closed_book.py',
'# API 호출 없는 최종 검증 및 전체 회귀',
'/Users/jeonkangmu/Desktop/token_lab/.venv/bin/python docs/experiments/springboot_multiturn_v2/finalization/validate_final.py','```','',
'재현 명령은 기록일 뿐 이번 실행을 추가 반복하지 않았다. raw HTTP run은 기존 .gitignore에 따라 로컬 results에 보존하며 Git에는 집계·per-turn 응답/채점·scored 복사본·전체 원문 hash manifest 및 재현 코드를 포함한다. Key/Authorization/.env는 포함하지 않는다.','',
'- 데이터 기준 커밋: `cf862963c4f617868b795d46ca40f0f50fb5962d`; 브랜치 `feature/springboot-multiturn`.',
'- 최종 결과물 커밋 SHA: `git log -1 --format=%H -- docs/experiments/springboot_multiturn_v2/FINAL_DATASET_REPORT.md`로 확인한다. 실행 당시 커밋/모델 정보를 소급 변경하지 않는다.',
'- 기존 PR #76: https://github.com/akingdbets/token_lab/pull/76. 검수 상태 정정을 같은 브랜치에 커밋/push하여 반영한다. PR Draft 및 dataset draft 상태를 유지하며 main 병합은 하지 않는다.','']
 (BASE/'FINAL_DATASET_REPORT.md').write_text('\n'.join(parts))
 (CB/'REPORT.md').write_text('# Spring Boot API Closed-book 완료\n\n최종 보고서: [FINAL_DATASET_REPORT.md](../FINAL_DATASET_REPORT.md).\n\n'+f'knowledge setup 제외 턴 macro: {pct(K["accuracy_main_turn_macro"])}. grounded: {pct(G["accuracy_main_turn_macro"])}. 20개·382턴·764 checks, {review_summary} 모든 후보 draft.\n')
 (BASE/'PR_DRAFT.md').write_text('''# feat: Add Spring Boot API multiturn v2 evaluation candidate

Spring Boot OpenWiki 기반 API 생성 평가 후보 20개·382턴·859 facts(setup 102)를 추가하고 기존 FastAPI Closed-book 두 모드를 적용했다. 기존 Codex CLI 후보는 별도 보존하며 새 API 후보와 섞지 않는다.

- 생성: 기존 scenario_gen.py, gpt-6.1-sol API, v3 도메인 치환. 기존 FastAPI 기본 실행/프롬프트와 평가셋은 보존.
- Closed-book: gpt-6-luna + deepseek-flash, knowledge/grounded 각각 382턴, 문서/이력 미제공, setup 제외 main 정확도.
'''+f'- 결과: knowledge main macro {pct(K["accuracy_main_turn_macro"])}, grounded {pct(G["accuracy_main_turn_macro"])}. 상세 분모/응답/usage/비용은 FINAL_DATASET_REPORT.md 및 closed_book_api/.\n'+f'- 검증: schema/grounding 20/20, 전체 회귀 {tests["tests_run"]}개 실패 0/skip {tests["skipped"]}.\n'+f'''- **{review_summary}** 모든 status는 draft이며 별도 데이터셋 final 승인은 부여하지 않았다.
- 원본 API 요청·응답·기존 후보·검수/감사 기록 보존. 결과에 따른 문항 삭제·재생성 없음. Replay 미실행.
- 독립 OpenWiki PR #72의 코퍼스를 사용한다. 최종 자동 검증·Closed-book 결과와 원문 hash 목록 포함.

기존 PR #76(https://github.com/akingdbets/token_lab/pull/76)의 검수 상태 정정 자료다. 같은 브랜치에 커밋/push하며 새 PR이나 main 병합은 하지 않는다.
''')
 print('Final report and local PR draft written.')

if __name__=='__main__':main()
