# 멀티턴 압축기 최종 집합 (동결, 2026-11-29)

FastAPI 실험(멀티턴 v2)을 마치고, 다른 도메인에 **설정을 바꾸지 않고** 그대로 적용할 압축기 집합과 고정값을 여기에 동결한다.
**이 문서의 값은 다른 도메인에서 바꾸지 않는다.** 바꿔야 하면 새 동결 문서(FROZEN_SET_v2.md)를 만들고 FastAPI 를 같은 값으로 다시 돌려 비교 기준을 맞춘다.

- 동결 기준 코드: 브랜치 `feature/multiturn-v2-combos`, 커밋 `6355dfa` (압축기·채점·실행 코드). 이 문서를 넣은 커밋은 그 다음 커밋이다.
- 근거 결과: [1단계](../results/multiturn_v2_stage1.md), [2단계](../results/multiturn_v2_stage2.md), [조합](../results/multiturn_v2_combos.md),
  run `results/runs/mt_20261128-173341` (FastAPI 20개 시나리오, 381턴).
  - 이 run 은 knowledge 재측정 **전** 시나리오 파일(main 의 2026-11-28 확정본, 커밋 `11280c1` 이전)로 돌렸다.
    2026-11-29 에 `closed_book_knowledge` 를 도메인 줄로 다시 재서 FastAPI JSON 20개의 `scenario_hash` 가 바뀌었다
    (run `summary.json` config.scenarios 의 해시와 지금 파일 0/20 일치, 재측정 전 파일과 20/20 일치). 바뀐 것은 `closed_book_knowledge` 필드뿐이고
    질문·정답·key_fact 는 그대로다. 지금 파일로 다시 돌리면 replay 의 `reference_key` 가 달라 기준 궤적을 새로 만든다
    (응답 캐시가 있으면 같은 답을 캐시에서 받고, 없으면 API 를 다시 부른다). 같은 run 을 재현하려면 `git show 11280c1~1:data/evalsets/multiturn-v2/<파일>` 의 파일을 쓴다.

## 1. 최종 압축기 집합

| 역할 | 압축기 (replay 이름) | 비율 r |
|---|---|---|
| 상한 | `none` | – |
| 하한 | `window_budget` | 0.5 |
| 선택형 기준 | `query_select_hybrid` | 0.25, 0.5 |
| + rule | `per_message(rule)>query_select_hybrid` | 0.25, 0.5 |
| + 사용자 발화 보존 | `per_message(rule)>query_select_hybrid_keep_user` | 0.25, 0.5 |
| 요약형 대표 | `per_message(rule)>summary_keep_user` | 0.25, 0.5 |

조건 10개 (none 1 + window_budget 1 + 4종 × 비율 2).

### 비교의 의미 (계단 구조)

| 비교 | 보는 것 | FastAPI 결과 (r=0.25 / r=0.5, 짝 비교 차이) |
|---|---|---|
| none 대 각 압축기 | 정확도 유지 확인, 입력·총 토큰 절감 | 표는 조합 결과 문서 |
| window_budget 대 나머지 | 단순 자르기(하한) 대비 효과 | window_budget(0.5) 유지율 60.1% |
| hybrid → rule>hybrid | rule 의 효과 | +1.29%p (기준 미달, 경향) / +0.20%p |
| rule>hybrid → rule>keep_user | 사용자 발화 보존 효과 (+ 답변 조각 분리) | hybrid 대비 rule>keep_user +1.68%p (기준 충족, 재확인 후보) / −0.77%p |
| rule>keep_user 대 rule>summary_keep_user | 선택 대 요약 | 요약이 −9.60%p / −8.84%p (확실히 낮음) |

### 선정 근거 (요약)

- **query_select_hybrid**: 개별 기법 중 정확도와 절감의 균형이 가장 좋다. r=0.25 에서도 정확도 유지 확인을 통과 (유지율 95.1%, 입력 67% 절감), r=0.5 유지율 100.9%. 근거: 2단계.
- **rule**: 비용 0, 손실 없음 (per_message(rule) 유지율 100.3%), hybrid 앞에 붙이면 overflow 17.6% → 13.6%. 근거: 1단계, 조합.
- **keep_user**: rule 과 함께 쓸 때 r=0.25 에서 hybrid 대비 유일하게 기준을 넘었다 (+1.68%p [+0.33, +3.22]). 단 비교 8회에 다중 비교 보정이 없고, 구간 하한이 0 에 가깝고,
  버그 수정 후 판정이 바뀌었다. **다른 도메인에서 재확인할 후보**로 넣는다. 근거: 조합 4·5절.
- **summary_keep_user**: 실무 compaction(OpenAI: 사용자 메시지 원문 보존, Claude Code: 구조화 요약)을 본뜬 요약형 대표. 선택 대 요약 비교의 짝. 근거: 조합 8절.
- **window_budget(0.5)**: 하한 기준선. 오래된 턴을 통째로 버리면 recall·update 가 무너지는 것을 보여 준다.

## 2. 고정값 (다른 도메인에서 바꾸지 않는다)

### 실행

| 항목 | 값 |
|---|---|
| 비율 예산 | r = 그 턴 원본 과거 기록 토큰 × 비율. 0.25, 0.5 (window_budget 은 0.5) |
| keep_recent | 1 (최근 1턴은 항상 원문. 그것만으로 예산을 넘으면 overflow 로 표시) |
| sample | 2 (기준 궤적 sample 0) |
| 기준 궤적 | none 으로 만든 자유 진행 궤적. 과거 기록의 assistant 답변은 이 궤적의 답 (replay) |
| 토크나이저 | `tiktoken:o200k_base` (gpt-6-luna 와 같은 단위) |
| cost-mode | none (캐시 없는 LLM 가정, 토큰·정확도 기준) |
| 응답 캐시 | `results/cache/responses.sqlite` (같은 요청 한 번만, 키별 잠금, 기존 행 덮어쓰지 않음) |

### 답변·요약·채점 모델

| 항목 | 값 |
|---|---|
| 답변 | gpt-6-luna, reasoning_effort = 서버 기본값, temperature = 서버 기본값, 출력 한도 4096 |
| 답변 지시문 | `src/prompts/mt_answer_v2.md` (sha256 앞 12자리 `79e1fbab96c5`). 다른 도메인은 도메인 이름만 바꾼 판을 쓴다 (아래 "도메인 판 지시문") |
| 요약 (summary_keep_user) | gpt-6-luna, reasoning_effort = 서버 기본값, 출력 한도 16384, 출력 한도 도달 시 3번까지 재시도 |
| 요약 지시문 | `src/prompts/compact_summary_v1.md` (`e4f153d1be4f`) |
| 채점 | deepseek-flash, `fact_judge_v3` (`src/prompts/fact_judge_v3.md`, `cab5ba9a1c7b`), per_fact, key_fact 별 accept_alternatives |
| 주 정확도 | key_fact 충족률, **setup 태그 항목 제외** (setup 은 setup_accuracy 로 따로) |
| 임베딩 | bge-m3 (Ollama 로컬, num_ctx 8192), 단위 벡터, `results/cache/embeddings.sqlite` 캐시 |

### 선택형 (query_select_hybrid 계열)

| 항목 | 값 |
|---|---|
| 조각 (청크) 규칙 | 최근 1턴을 뺀 과거 턴마다: 문서 블록을 `compressors/question_preserve.units` 로 나눔 — 코드 펜스(``` / ~~~)는 통째로 한 조각, 나머지는 줄 단위로 나누고 문장 경계 `(?<=[.!?])\s+(?=[A-Z`])` 로 다시 나눔, `## Document:` 머리줄은 조각에서 뺌. 그리고 턴마다 Q/A 조각 하나 (`[turn i · Q] 질문` + `[turn i · A] 답변`) |
| keep_user 의 조각 | 질문 줄 `[turn i · Q] …` 은 항상 남김(예산 포함, 최근 턴만으로 넘쳐도 남김). 답변은 따로 한 조각 `[turn i · A] …` |
| 점수 | 0.5 × minmax(BM25) + 0.5 × minmax(bge-m3 코사인) (BM25 k1=1.2, b=0.75, `question_preserve.bm25`). 모든 조각이 후보 |
| 질의 | 현재 질문만 (`Question:` 줄) |
| 채우기 | 점수 높은 순으로, 렌더링한 `<selected_history>` 토큰이 (예산 − 최근 턴) 이하일 때만 추가 (탐욕). 출력은 원래 턴·조각 순서, 조각 묶음마다 `[turn i · document <page>]` 머리줄 |
| 받지 않는 것 | 정답, key_facts, evidence, turn_type, depends_on |

### rule (per_message(rule))

`compressors/rule.py` RuleCompressor, 과거 user 메시지의 `<documentation>` 블록에만 (질문·답변·현재 턴은 그대로). 코드 블록과 인라인 코드는 고치지 않는다.

| 규칙 | 내용 |
|---|---|
| frontmatter | YAML 머리말에서 title, description, tags 만 남김 |
| anchors | 제목 뒤 `{ #id }` 제거 |
| html | HTML 태그 제거 (글자는 남김), style·script 블록 제거 |
| links | `[글자](주소)` → 글자, 이미지 제거 |
| emphasis | `**굵게**`, `*기울임*` 표시 제거 |
| admonitions | `/// tip` 같은 상자 표시 줄 제거 |
| dedup_code | 한 문서 블록 안에서 앞과 같은 코드 블록은 한 줄 안내로 (턴 사이 중복은 지우지 않음) |
| whitespace | 줄 끝 공백 제거, 3줄 이상 빈 줄을 1줄로 |

### 요약형 (summary_keep_user)

| 항목 | 값 |
|---|---|
| 보내는 기록 | [요약 블록 + 과거 사용자 질문 줄 전부(원래 순서)] + 최근 1턴 원문 |
| 요약 목표 | 비율 예산 − 질문 줄 − 최근 턴 − 20 (머리줄 몫). **상한 없음** (rolling_summary 의 3000 상한은 쓰지 않음) |
| 목표 < 200 | 요약을 만들지도 보내지도 않고 overflow 로 표시. 밀려난 내용은 상태에 남아 다음 요약에 들어감 |
| 누적 | 매 턴 "직전 요약 + 새로 밀려난 턴(사용자 메시지·문서·답변)" 을 다시 요약 |
| sample | 요약 호출은 sample 0 으로 고정해 sample 끼리 같은 요약을 씀 |
| 요약 입력에서 빼는 것 | 현재 질문, 정답, key_facts |
| 요약 목표를 넘긴 요약 | 자르지 않고 그대로 (overflow 로 기록) |

### 판단 기준

| 항목 | 값 |
|---|---|
| 정확도 유지 확인 | 쌍체 부트스트랩(턴 단위 주 판정, 시나리오 군집 보조, 10,000회, seed 42) 의 차이 하한 > −0.10 × none 정확도 (필드 `non_inferiority`) |
| 두 압축기 짝 비교 "확실히 높음/낮음" | 차이 > ±1.3%p **그리고** 같은 턴·sample 짝 부트스트랩 95% 구간이 0 을 넘음 (반대쪽도 같음). 1.3%p 는 FastAPI none 대 none (sample 0 대 1) 변동폭 |
| 다중 비교 | 보정하지 않는다. 재확인은 다른 도메인에서 같은 기준으로 한다 |
| 집계 | setup 제외 주 정확도, 턴 유형별 (new, followup, recall, update, same_doc_new_topic, synthesis), recall 거리별, 출처별 (doc / user), overflow 비율, 기준 궤적 의존 앞 턴이 틀린 턴 제외(보조), grounded_memory 표시 턴 제외(보조) |

## 3. 다른 도메인 시나리오 요건

FastAPI 와 같은 방법으로 만들고 같은 검사를 통과해야 결과를 비교할 수 있다.

| 항목 | 요건 |
|---|---|
| 생성 | `src/multiturn/scenario_gen.py`, 생성 모델 gpt-6.1-sol, 지시문 `src/prompts/mt_scenario_gen_v3.md` (`7e637f26a462`) 또는 그 도메인 판 (아래 "도메인 판 지시문"). 형식 오류일 때만 1회 재요청, 정답률을 보고 다시 생성하지 않음 |
| 구조 | 스키마 v2 (`scenario_v2.validate_scenario_v2`): 시나리오당 19턴 안팎, 턴 유형 6종 (FastAPI: new 8 / followup 2 / recall 3 / update 2 / same_doc_new_topic 2 / synthesis 2), key_fact 출처 doc·user (recall·synthesis 의 user 30~50%), update 턴의 changes·affects |
| 누출 검사 | standalone_question 에 원래 질문에 없던 key_entity 가 있으면 오류 (검사기 + 생성 지시문) |
| 근거 검사 | `scenario_v2.check_grounding_v2`: 인용문·key_entity 가 원문(문서 또는 사용자 발화)에 있음, 대안 답(accept_alternatives)의 근거(alt_evidence) 인용 확인 |
| closed-book | `closed_book_v2.py`: knowledge (문서 없이 사전 지식으로 맞히는지) 와 grounded (실험 답변 지시문으로 문서·기록 없이 정답을 내는지). 제외하지 않고 표시만 (grounded 에서 기억으로 답한 턴은 `review.flags = grounded_memory`). **knowledge 는 지시문 앞에 `The question is about <도메인>.` 한 줄을 붙여 잰다** (`--domain <도메인>`, 2026-11-29 추가). standalone_question 대부분에 도메인 이름이 없어, 이 줄이 없으면 다른 시스템 기준으로 답해 낮게 잰다. 쓴 지시문은 턴 필드 `closed_book_knowledge.knowledge_prompt` 에 남는다. FastAPI 45% → 53%, DuckDB 32% → 38% (재측정) |
| setup 분리 | 같은 턴 사용자 발화에 답이 그대로 있는 설정 확인 항목은 `fact_meta.tags = setup` 으로 분리 (주 정확도에서 뺌) |
| 사람 검토 | 검수 시트 (`src/multiturn/review_sheet.py`, `docs/review/`) 로 전 턴 검토, 제외 사유는 세 가지뿐 (근거 확인 실패, 사람 검수 제외, closed-book 은 표시만) |
| 묶음 겹침 | FastAPI 수준: 시나리오 사이 같은 질문 **0%** (381턴 중 0), 같은 페이지 재사용 최대 7회·평균 3.5회 (50페이지), 시나리오 쌍의 페이지 Jaccard 평균 0.09·최대 0.46 (190쌍 중 127쌍이 1페이지 이상 공유) |
| 규모 | 20개 시나리오 × 약 19턴 (비용·시간 추정의 전제) |

### 도메인 판 지시문 (2026-11-29 허용)

생성 지시문과 답변 지시문은 FastAPI 를 이름으로 적고 있다. 다른 도메인은 **도메인을 가리키는 줄만** 바꾼 판을 쓴다.
규칙·스키마·구조·NOT FOUND 규칙 등 나머지는 글자 그대로 같아야 한다 (파일 머리말 주석은 prompt.py 가 읽지 않는다).
판 이름은 `<원래 버전>_<도메인>` 으로 하고, 바꾼 줄을 파일 머리말에 적는다.

| 도메인 | 지시문 | 파일 (sha256 앞 12자리) | 바꾼 줄 |
|---|---|---|---|
| DuckDB | 생성 | `mt_scenario_gen_v3_duckdb.md` (`206a6de01dcb`) | "builds something with FastAPI" → DuckDB, 일반 지식 예시 "FastAPI/HTTP knowledge (404, Depends)" → "SQL/DuckDB knowledge (primary key, SELECT)" |
| DuckDB | 답변 | `mt_answer_v2_duckdb.md` (`4f17cc943a74`) | system 첫 줄 "questions about FastAPI" → DuckDB |

replay 는 `--prompt v2_duckdb`, closed-book grounded 는 `--answer-prompt v2_duckdb` 로 같은 판을 쓴다.

## 4. 도메인 실행 1회 예상 비용·시간 (FastAPI 실측 기반)

실측 run 의 trial 행에서 조건별 실험상 비용(답변 + 채점 + 요약 호출, 응답 캐시 적중도 원래 usage 로 셈)을 더했다. 20개 시나리오 381턴 × sample 2 기준.

| 조건 | 답변 | 채점 | 요약 호출 | 합 |
|---|---|---|---|---|
| none (기준 궤적 포함) | $0.22 | $0.40 | – | $0.62 |
| window_budget(0.5) | $0.20 | $0.27 | – | $0.47 |
| hybrid 0.25 / 0.5 | $0.27 / $0.39 | $0.36 / $0.37 | – | $0.62 / $0.76 |
| rule>hybrid 0.25 / 0.5 | $0.27 / $0.41 | $0.36 / $0.38 | – | $0.62 / $0.80 |
| rule>keep_user 0.25 / 0.5 | $0.27 / $0.41 | $0.37 / $0.40 | – | $0.64 / $0.81 |
| rule>summary_keep_user 0.25 / 0.5 | $0.26 / $0.31 | $0.33 / $0.36 | $0.37 / $0.57 | $0.96 / $1.24 |
| **압축기 실행 합계** | | | | **약 $7.5** (실제 청구는 응답 캐시로 조금 적음) |

| 단계 | 비용 | 시간 |
|---|---|---|
| 시나리오 생성 20개 (gpt-6.1-sol) + closed-book 검사 | 약 $4.5~5 (설계 추정, DESIGN.md) | 생성 수십 분 + 사람 검토 별도 |
| 기준 궤적 20개 + 채점 | 위 none 에 포함 (FastAPI 실측 $0.29) | 약 5분 |
| 선택형 8조건 (none·window·hybrid 계열 6) | 위 표 | 약 1시간 (concurrency 10, FastAPI 7조건 5,334 trial 53분) |
| bge-m3 임베딩 (처음 한 번) | 0원 (로컬) | 약 10분 (FastAPI 조각 약 3,800개) |
| summary_keep_user 2조건 | 위 표 | 약 35~40분 (체인 80개) |
| **도메인 1회 합계** | **약 $12~13** (생성 $5 + 실행 $7.5) | **약 2시간 + 생성·사람 검토** |

전제: 문서 길이·턴 수가 FastAPI 와 비슷함 (기록 평균 약 1.2만 토큰). 문서가 길면 답변 입력 비용이 거의 비례해 는다.
네트워크: 학교망(eduroam)에서는 DeepSeek 이 막힌다. 실행 전 확인(preflight)이 연결·잔액을 보고 실패하면 시작하지 않는다.

## 5. FastAPI 에서 시험했으나 뺀 것과 이유

| 압축기 | 뺀 이유 | 근거 |
|---|---|---|
| query_select (BM25 만) | hybrid 가 같은 비율에서 더 정확하다 (r=0.5 유지율 99.5% 대 100.9%, same_doc_new_topic 0.881 대 0.956). BM25 > 0 조각만 골라 큰 비율에서 예산을 다 쓰지 않는다 (r=0.75 예산 사용 0.64) | 1·2단계 |
| presummary | 도메인마다 페이지 요약을 미리 만들어야 한다 (설정 없이 옮길 수 없음). same_doc_new_topic 0.787 로 하락 | 1단계 |
| fact_notes | same_doc_new_topic 0.656 으로 하락, 메모 LLM 호출 때문에 총 토큰 절감 38% (입력 절감 50% 대비) | 1단계 |
| rolling_summary | r=0.25 유지율 86.8% (정확도 유지 확인 실패), same_doc_new_topic 0.39~0.74, 총 토큰 절감 35% 이하. 요약형 대표는 사용자 발화를 보존하는 summary_keep_user 로 둔다 (rolling 도 선택형에 졌다) | 2단계, 조합 8절 |
| per_message(llmlingua2) | 입력 절감 29.5% 에 유지율 96.8%: hybrid 보다 덜 줄이고 덜 정확하다. 로컬 CPU 모델이 필요 (도메인 이식 부담) | 1단계 |
| hybrid_lingua (1.4배 선택 → llmlingua2) | hybrid 대비 −1.36%p, recall·same_doc_new_topic 하락, 턴당 약 35초 CPU, r=0.5 는 시간 때문에 정지 | 조합 6절 |
| qexp1 (직전 질문 붙인 검색) | hybrid 대비 −1.29%p (시나리오 군집 구간 0 아래), followup·update 개선은 우연 수준 | 조합 |
| keep_user 단독 (rule 없이) | hybrid 와 차이 없음 (−0.50%p). rule 과 함께 쓸 때만 효과가 보여 rule>keep_user 로 넣었다 | 조합 |
| window(n) | 턴 수 고정 창은 예산이 없어 비율 비교에 맞지 않는다. 예산형 window_budget 으로 대체 (v2 세트에서 제외) | v2 설계 |
| on_arrival(rule), frozen_summary, on_arrival(llmlingua2) | v2 세트에서 제외 (on_arrival 은 현재 턴 문서까지 바꿔 다른 압축기와 조건이 다르고, frozen 은 rolling 과 같은 요약형) | v2 설계 |
