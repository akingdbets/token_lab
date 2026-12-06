# Spring Boot API 멀티턴 v2 최종 후보본 종료 기록

기준/현재 데이터셋 커밋: `cf862963c4f617868b795d46ca40f0f50fb5962d`  
브랜치: `feature/springboot-multiturn`

**데이터셋은 자동 검증을 통과한 최종 후보본(draft)이다. Closed-book은 Judge 키 사용 권한 미확인으로 실행하지 못했다. 사람 검수는 사용자 결정으로 미실시이며 팀의 사람 검수 요구사항은 미충족이다.** 최종 평가셋 승인이나 모든 종료 조건 충족을 주장하지 않는다.

## 1. 생성 방식과 모델

- 기존 `src/multiturn/scenario_gen.py`를 실제 API로 실행했다. `scripts/springboot_api_generation.py`가 공통 main/generate 흐름을 사용했다. 프롬프트는 `mt_scenario_gen_v3`에서 FastAPI→Spring Boot 도메인/언어 표현을 치환했으며 원본과 실제 프롬프트는 `api_regeneration/`에 보존한다.
- 요청 모델은 **gpt-6.1-sol**, 성공 응답 model 필드도 **gpt-6.1-sol**이다. 서버 내부 immutable snapshot ID는 확인 불가다. 개인 Codex CLI 생성본을 이번 평가셋에 혼합하지 않았다.
- API 원본 생성 당시 20개·382턴·826 facts였으며, 이후 인용·채점·source/setup·의존 관계와 소제목 오류를 오프라인 국소 수정했다. 최종 파일이 원본 응답과 완전히 같다고 주장하지 않는다. 원본 요청/응답, 실패/재시도 및 변경 전후 기록을 유지한다.
- 기존 FastAPI 비교군은 v2 파일럿 2개와 v3 생성 18개를 구분해야 한다. 최종 Spring Boot 후보는 API 생성 후 수동 국소 교정, 정확한 YAML 구조 검증 추가, 대화 재배치/주제 변경을 거쳤다.

## 2. 최종 규모와 저장 위치

| 항목 | 최종 값 |
|---|---:|
| 시나리오 | 20 |
| 턴 | 382 |
| key_facts | 859 |
| setup | 102 |
| setup 제외 main facts | 757 |
| source=doc | 651 |
| source=user | 208 |
| user 중 non-setup | 106 |

- **평가 후보 JSON:** `data/evalsets/springboot-multiturn-v2-api/sb_api_v3_01.json` ~ `sb_api_v3_20.json`.
- **OpenWiki:** `data/openwiki/springboot-en/`; 원본 Spring Boot v4.2.0, SHA `3a36e91f4d92d2e5986092baf8fa1e4848098f01`, OpenWiki 0.7.0. 출처는 해당 `SOURCE.md`를 따른다.
- **Codex CLI 이전 후보:** `data/evalsets/springboot-multiturn-v2/`는 별도 보존. 이번 Closed-book 대상에 포함하지 않았다.
- 기준 후보 백업은 `grounding_resolution/baseline_data/`, 이번 최종 해시는 `finalization/preservation.json`에 있다.
- 모든 JSON status는 **draft**다. final 상태로 변경하지 않았다.

## 3. 최종 자동 검증 — 이번 단계 1회

| 검사 | 결과 |
|---|---|
| validate_scenario_v2 | 20/20 통과, 오류 0 |
| check_grounding_v2 | 20/20 통과, 오류 0 |
| bundle 첨부 | 중복/누락/범위 밖/2페이지 초과 0 |
| 독립 질문 누출 | 기존 entity 검사 및 추가 정답 기술토큰 의심 0; 의미적 완전성은 인간 승인으로 보장되지 않음 |
| setup/source/fact_meta | 현재 user 근거·doc/user 인용·정확한 인용문 검사 통과 |
| 대안 답변 | 2개, 모두 실제 문서 근거 확인. 사람 승인을 뜻하지 않음 |
| 의존 관계 | 기존 covers/chain/source_turn/affects/recall·synthesis 검사 통과 |
| 전체 회귀 | **492개 실행, 실패 0, 오류 0, skip 1** |

skip 이유는 기존 `Independent dataset not yet created` 조건이다. socket.connect/connect_ex/create_connection을 차단하고 HF/Transformers offline으로 테스트했다. 로그의 Closed-book/Replay/provider 문구는 mock 기반 단위 테스트이며 실제 실험 호출이 아니다.

현재 데이터는 이전 커밋에서 엄격한 ## 기준의 41개 same_doc 턴까지 통과했다(`grounding_resolution/strict_h2.json`). 이번에는 데이터를 수정하지 않고 요청한 최종 검사를 한 번 실행했다. **Closed-book 완료 후 검증이 아니라, Closed-book 인증 차단 상태에서의 최종 자동 검증**이다.

원본 tracked 파일 **934개**의 해시 변화가 없고, 별도 원본 API artifact **264개**의 SHA-256도 일치한다. 이번 작업은 데이터·생성 로그·기존 검수/감사/사람 verdict를 변경하지 않았다.

근거: `finalization/automatic_validation.json`, `fact_source_setup.json`, `standalone.json`, `tests.log`, `tests_summary.json`, `preservation.json`.

## 4. Closed-book — 인증 차단, 미실행

기존 FastAPI 구현 `src/multiturn/closed_book_v2.py`를 읽고 동일한 두 모드를 확인했다.

- **knowledge:** 기존 CLOSED_BOOK_PROMPT, 문서·이전 이력 없이 standalone_question, 모르면 UNKNOWN.
- **grounded:** mt_answer_v2의 user_no_docs 형식, NOT FOUND 규칙, 문서·이전 이력 없이 질문. Spring Boot 도메인 표현만 기존 지원 옵션으로 치환한다.
- 계획한 답변 모델 **gpt-6-luna**, reasoning server_default, temperature 미전송, max completion tokens 4096.
- 계획한 Judge **deepseek-flash**, fact_judge_v3 / per_fact, 대안 포함, setup 제외 main_accuracy 분리.

**실제 모델 요청은 한 번도 보내지 않았다.** 실제 제공 모델 ID, 응답, usage, 정답/오답 문항 목록은 존재하지 않는다. 모의 응답으로 실측을 대신하거나 다른 모델/키로 대체하지 않았다.

### 차단 사유

루트 `.env`에 ANSWER_*와 JUDGE_* 설정이 존재함은 키 원문을 출력하지 않고 확인했다. **키가 존재하거나 이전에 유효했다는 사실은 사용 권한 확인이 아니다.** 이전 명시 지시 “JUDGE 키는 사용하지 말고 Closed-book 보류” 이후, 해당 Judge 키 사용 권한을 확인하는 지시는 없었다. 이번 요청도 권한 미확인 시 호출하지 말라고 조건을 두었다. 따라서 Judge 모델 목록 조회나 시험 호출도 하지 않았으며 답변 모델만 선행 호출하지 않았다. 다른 키를 찾거나 갱신하지 않았다.

| 요청 지표 | knowledge | grounded |
|---|---|---|
| 전체 정확도 | null / 미실행 | null / 미실행 |
| setup 제외 정확도 | null / 미실행 | null / 미실행 |
| doc fact 정답률 | null / 미실행 | null / 미실행 |
| user fact 정답률 | null / 미실행 | null / 미실행 |
| 시나리오별/질문 유형별 | null / 미실행 | null / 미실행 |
| 맞힌 문항/문서 없이 어려운 문항 | 판별 불가 | 판별 불가 |

**미실행은 0% 정확도가 아니다.** 시나리오 20개와 질문 유형별 대상/checked=0 및 null 결과를 `closed_book_metrics.json`에 기록했다. `authorization.json`, `closed_book_status.json`, `closed_book_plan.json`, `preflight_events.jsonl`은 인증 사유와 호출 전 차단을 보존한다. 실패한 API 요청 자체는 없다. 프롬프트·코드 hash는 보존하되 가짜 요청/응답 기록을 만들지 않았다.

## 5. 사용량과 재현

- **이번 Closed-book:** Answer 0회, Judge 0회, prompt/completion tokens 0, 추가 API 비용 USD 0. 새로운 API 응답이 없으므로 실제 서버 모델이나 과금 usage를 추측하지 않는다.
- 과거 생성 API의 실제 응답 usage는 `api_regeneration/execution_summary.json`의 input 474,848 / completion 244,851 / total 719,699다. 당시 표준 단가 환산 기록은 USD 3.497758이며 **청구 영수증 확인값은 아니다**(invoice_charge_usd=null). 이번에 재계산/현재 단가 확인을 하지 않았고 Closed-book 비용과 합치지 않는다.

이번 오프라인 검증 재현 명령(새 검증 파일만 작성, API 호출 없음):

```sh
cd /Users/jeonkangmu/Desktop/token_lab/.worktrees/springboot-multiturn
/Users/jeonkangmu/Desktop/token_lab/.venv/bin/python docs/experiments/springboot_multiturn_v2/finalization/validate_final.py
```

Closed-book 실측은 없으므로 재현할 실측 결과도 없다. 향후 권한이 명시적으로 확인된 실행 환경에서만 기존 `src/multiturn/closed_book_v2.py`를 사용해야 한다. 이 CLI는 입력 JSON에 결과를 쓰므로, 원본 후보를 보존하려면 별도 복사본 20개를 대상으로 실행해야 한다. 올바른 ANSWER_*/JUDGE_* 환경과 Judge 모델 deepseek-flash를 명시하고 모델 지원을 확인해야 한다. **현재 이 실행 단계는 수행하지 않았고 자동 재개하지 않는다.**

## 6. 검수·수정 이력

| 단계 | 보존 기록 |
|---|---|
| API 실제 생성 20/382/826 | `cbd9caf7`, `api_regeneration/` |
| 최초 API 오류/채점 교정 →841 facts | `730682ac`, `api_corrections/` |
| Claude 69건·GPT 추가 5건 교차 반영 →854 facts | `393cc3fc`, `api_crosscheck_fixes/` |
| YAML 4건/접근 2건/소제목 2건 해결 + 엄격한 ## 2건 →859 facts | `cf862963`, `grounding_resolution/` |
| 이번 종료 기록 | `finalization/`, 본 보고서; 데이터 수정 없음 |

Claude 독립 검수와 ChatGPT 독립·교차 검증, Codex 오류 수정 및 전체 자동 검증을 수행했다. 이는 **AI 검수 이력**이다. 사람 검수 완료 이력과 혼동하지 않는다.

## 7. 사람 검수 생략 및 연구 제한사항

- 사용자가 이번 단계에서 별도의 사람 검수를 진행하지 않기로 결정했다.
- **사람 검수 미실시 / 사람 검수 완료 아님 / 팀의 사람 검수 요구사항 미충족.** 기존 사람 verdict는 공란 그대로 보존했다. AI가 OK/수정/제외를 대신 입력하지 않았다.
- dataset status는 draft, 표시 명칭은 **“Spring Boot API 최종 후보본 — 사람 미검수, Closed-book 인증 차단”**이다. 연구용 최종 승인본이라고 표기하지 않는다.
- Closed-book 사전 지식 영향은 미측정이다. 일반화 성능에 문서/기억 의존성이 얼마나 기여하는지 아직 분리할 수 없다.
- literal/구조/의존 검사 통과는 질문·정답·인용의 의미적 완전성을 증명하지 않는다. 혼합 출처의 applied-setting fact, 복합 fact 부분 점수, 반복 회상·generic entities·대화 전제 등 이전 연구 설계 검토 항목은 자동 승인하지 않았다.
- 06의 재배치된 대화와 11 T7·18 T15·03 T14·15 T14의 주제 변경은 기존 의미 검수 대상으로 표시돼 있지만, 이번에는 사람 검수하지 않았다. 두 도메인이 완전히 동일한 생성/교정 조건이라고 주장하지 않는다.
- 생성 모델과 서버 alias는 알려져 있으나 고정 내부 snapshot은 불명이다. 기존 Codex 후보의 생성 환경 차이와 결과를 이번 API 후보와 섞지 않는다.

## 8. 종료 상태, Git 및 PR

- 현재 후보를 그대로 보존한 채 이번 작업을 종료한다. 추가 검수·재생성·반복 데이터 수정은 하지 않았다.
- **데이터셋 최종 커밋은 `cf862963c4f617868b795d46ca40f0f50fb5962d`**다.
- 사용자가 새 커밋/PR 준비를 Closed-book 정상 완료에 연계했으나 그 조건이 충족되지 않았다. 따라서 **이번 보고서/검증 기록은 로컬 미커밋 파일로 남기고 새 커밋 및 PR 제출 준비 완료 처리를 하지 않았다.** 실패를 완료로 표시하지 않는다.
- main 병합, push, 실제 PR 생성, final 상태 변경을 하지 않았다.
- 종료 기록 작성과 자동 검증은 완료했지만, 요청한 Closed-book 실측 및 팀의 사람 검수 요건은 미충족 상태다.
