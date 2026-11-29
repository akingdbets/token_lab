# DuckDB 멀티턴 v2 데이터셋

DuckDB 2.0 영어 OpenWiki(`data/openwiki/duckdb-en`, PR #64)에 근거한 멀티턴 평가 데이터셋이다.
시나리오 20개, 18~19턴, 총 367턴이며 모두 `final` 이다 (2026-11-29 확정). closed-book 검사, 1차 검수(Claude, 367턴), 사람 확인(수정·판단 확인 25턴)까지 마쳤다.

## 생성 방법 (2026-11-29 재생성)

FastAPI multiturn-v2 와 같은 파이프라인이다. 시나리오마다 생성 모델을 따로 한 번씩 호출하므로, 한 시나리오는 다른 시나리오를 볼 수 없다.

```powershell
$env:OPENWIKI_DIR = "data/openwiki/duckdb-en"; python src/multiturn/scenario_gen.py --prompt-version v3_duckdb --bundles docs/experiments/duckdb_multiturn_v2/bundles.json --out-dir data/evalsets/duckdb-multiturn-v2 --bundle duckdb_v2_01_python_service --scenario-id duckdb_v2_01_python_service
```

- 생성 모델: gpt-6.1-sol, 추론 서버 기본값, 출력 한도 40,000. 형식 오류가 있으면 1회 다시 요청한다 (9개가 재요청 뒤 통과).
- 프롬프트: `src/prompts/mt_scenario_gen_v3_duckdb.md`. FastAPI 의 `mt_scenario_gen_v3` 와 글자 그대로 같고 도메인을 가리키는 두 줄만 바꿨다.
  도메인 줄만 바꾼 판은 `docs/experiments/FROZEN_SET.md` "도메인 판 지시문" 에서 허용한다 (2026-11-29 결정).
- 묶음: `docs/experiments/duckdb_multiturn_v2/bundles.json`. 시나리오당 7~8페이지, 문서 17.1k~20.0k 토큰. 본문 54페이지를 모두 쓰고 한 페이지는 최대 5개 묶음에 들어간다.
- 생성 비용 $4.24 (20개). 요청·응답 원문은 `results/scenario_gen/<run_id>/` (git 제외).

## 이전 초안 (PR #69) 과 다른 점

이전 초안은 세션에서 만든 문서 사실 카드를 고정 19턴 틀에 조립했고, 모든 묶음에 같은 두 페이지
(`connect/connecting-and-concurrency.md`, `sql/statements/inspection-and-metadata.md`)가 들어 있었다.
그래서 턴 4·5·6·7·14 가 20개 시나리오에서 글자까지 같았다. 이전 초안의 주제와 주제 페이지는 유지하고,
공통 페이지 두 개를 빼고 주제에 맞는 페이지 1~2개로 채운 뒤 처음부터 다시 생성했다.

| | 턴 | 다른 시나리오와 같은 질문 | 서로 다른 문서 사실 | 여러 시나리오에 나오는 사실 |
|---|---|---|---|---|
| FastAPI v2 | 381 | 0% | 608 | 10 |
| DuckDB 이전 초안 | 380 | 41% | 77 | 48 |
| DuckDB 재생성 | 367 | 0% | 556 | 7 |

## 자동 검사와 closed-book

- 스키마 검사 오류 0, 근거 확인 실패 0 (생성 직후 4건은 검수 수정으로 해소).
- closed-book (setup 제외 기준, 채점 deepseek-flash · fact_judge_v3):
  knowledge 139/367 (38%), grounded 1/367 (0.3%). 맞힌 턴은 제외하지 않고 분석에서 따로 집계한다.
  - knowledge 는 지시문 앞에 "The question is about DuckDB." 를 붙여 잰 값이다 (`--kinds knowledge --domain DuckDB`, 2026-11-29).
    도메인 줄 없이 쟀을 때는 118/367 (32%), UNKNOWN 113 이었다. standalone_question 250턴에 "DuckDB" 가 없어
    모델이 Spark·PostgreSQL 등 다른 시스템 기준으로 답한 행이 있었다. 도메인 줄을 붙인 뒤 UNKNOWN 79, 새로 맞힘 33, 못 맞히게 됨 11.
  - FastAPI v2 를 같은 방식(도메인 줄)으로 다시 잰 값은 knowledge 53%, grounded 5% 다 (도메인 없이 쟀을 때 45%).
  grounded 정답 1턴 (18 턴 12) 은 기억으로 답함. 17 턴 7 도 맞힘으로 나왔으나 key_fact 문제로 확인돼 고친 뒤 못 맞힘 (아래 채점 한계).
- grounded 검사와 이후 replay 의 답변 지시문은 `mt_answer_v2_duckdb` 다 (`mt_answer_v2` 에서 system 첫 줄의 도메인만 DuckDB 로).
  `closed_book_v2.py --answer-prompt v2_duckdb`, `replay.py --prompt v2_duckdb`.
- 점검 보고: `docs/experiments/duckdb_multiturn_v2/scenarios_report.md`

## 검수 기록 (2026-11-29, 1차 전수)

- 1차 판정은 Claude 가 367턴 전부를 원문과 대조해 채웠다 (`review.reviewer` = "Claude 1차 (사람 확인 전)"). 사람 확인 결과는 `review.human_check` (아래 "사람 확인").
- 결과: OK 345, 수정 필요 22 (모두 반영, 시나리오 `edits` 에 기록). 문서 사실 오류는 없었다.
  22 중 3 (02 턴 4, 09 턴 11, 17 턴 7) 은 사람 확인 중에 OK 에서 바꿨다 (아래 세 번째 표).
- 1단계, 검수 대상 72턴 (`review_targets.py`, 메모 `[1차]`): 대안 판정 2, 남은 의심 31 (간접 의존, 기억 답, 짧은 인용, 근거 확인 실패),
  시나리오별 무작위 10% 40 (시드 20261128). 수정 필요 6 (아래 첫 표).
  무작위 표본 40턴 중 2턴이 수정 필요였고 자동 검사로는 안 잡히는 종류라, 나머지도 검토했다.
- 2단계, 나머지 295턴 (메모 `[1차 전수]`): 수정 필요 11, 1단계에서 OK 였다가 같은 기준으로 바꾼 대상 턴 2 (아래 두 번째 표).
  대부분 setup 혼합: 질문이 묻는 옵션·설정·명령 이름이 setup 항목 안에만 있어 주 정확도에서 빠지던 경우다 (FastAPI v2 검수의 setup 혼합 분리와 같은 처리).

| 턴 | 수정 |
|---|---|
| 05 턴 3 | setup 혼합 분리: 이번 턴 값만 setup, 턴 0 의 원본 alias 는 source=user 일반 항목. key_fact 3개를 지키려고 두 문서 사실을 합침 |
| 08 턴 6 | key_fact·정답에서 묻지 않은 사실(새 인스턴스마다 재설정)을 뺌 |
| 16 턴 7 | standalone_question 이 답을 암시해 원래 질문과 같게 |
| 07 턴 5, 11 턴 12, 17 턴 0 | key_entities 표기를 원문과 같게 (근거 확인 실패 해소, 질문·정답·key_fact 그대로) |

| 턴 (2단계) | 수정 |
|---|---|
| 01 턴 1, 02 턴 1, 02 턴 10, 03 턴 1, 06 턴 5, 08 턴 2, 08 턴 6, 08 턴 11, 09 턴 0, 15 턴 1 | setup 혼합 분리: 사용자 값만 setup, 질문이 묻는 이름(to_arrow_reader, rejects_table, rejects_limit, ROW_GROUP_SIZE, threads·async_threads, .maxrows, secret_directory, temp_directory, TimeZone)은 source=doc 항목으로 |
| 06 턴 11 | setup 혼합 분리: 턴 5 에서 정한 worker 수 7 은 source=user 일반 항목 |
| 20 턴 2 | 문서 항목에 SCOPE 표현을 넣음 |
| 20 턴 3, 20 턴 7 | key_fact 가 묻지 않은 사실(순서의 이유, 재시작 필요)을 요구해 뺌 |

| 턴 (기준 통일) | 수정 |
|---|---|
| 02 턴 4 | update 턴. 질문이 묻는 filename 옵션이 setup 에만 있어 source=doc 항목으로 분리. 1차의 OK 이유("턴 0 에서 이미 채점")는 02 턴 10·08 턴 11 에도 똑같이 해당해 모순이었다 |
| 09 턴 11 | update 턴. 질문("Show the new setting")이 묻는 SET threads 를 채점하는 항목이 없어 source=doc 항목을 더함 |
| 17 턴 7 | F0 가 질문에 이미 있는 매핑을 다시 말하는 문장이라, grounded 한 문장 응답도 질문 맥락만으로 충족 판정됐다 (같은 응답 5회 재채점에서 F0 5/5 충족, 우연이 아님). F0 를 UNPIVOT 문법을 요구하도록 바꿈 |

- 기준: update 턴도 질문이 묻는 옵션·설정·명령 이름이 setup 항목 안에만 있으면 분리한다. 앞 턴에서 같은 이름을 채점했다는 것은 남겨 둘 이유가 아니다.
  15 턴 0·4 는 질문이 묻는 RANGE 프레임이 이미 doc 항목에서 채점돼 그대로 둔다.

- 바뀐 턴만 자동 검사를 다시 했고 (스키마 오류 0, 근거 확인 실패 0), key_fact·질문이 바뀐 20턴은 closed-book 을 다시 돌렸다.
  08 턴 6 은 1단계에서 범위를 줄이면서 knowledge 로 맞히게 됐다 (0 → 1.0).
- key_fact 총수는 791 → 801 (문서 항목 분리로 늘어남, setup 항목은 102 그대로).
- 턴 메모의 "closed-book knowledge 로 맞힘" 은 도메인 줄 재측정 결과로 다시 달았다 (139턴).
- 사람 확인용 시트: 전체 `docs/review/duckdb_multiturn_v2_review.html`, 수정·판단 확인 25턴만 `docs/review/duckdb_multiturn_v2_focus.html`
  (`review_sheet.py --only docs/review/duckdb_multiturn_v2_focus_turns.json`).
- 대안 판정 2턴 (07 턴 5, 10 턴 1): 대안이 원문에 명시돼 정당, 채점기 판정도 맞음.

## 사람 확인 (2026-11-29, ungdeong)

- 대상: 367턴 전부. 수정 필요 22턴은 대화로 묶음별 확인해 모두 수정 확정, 나머지 OK 턴은 검수 시트로 확인해 OK 유지 (`review.human_check`).
- 판단 확인:
  - 18 턴 11 (recall 인데 문서 사실만 묻고 사전 지식으로 풀림): 그대로 둔다. 모델 성능을 보고 문항을 바꾸지 않는 원칙대로 분석에서 따로 집계.
  - 15 턴 0·4 (프레임 문법이 setup 에만 있음): 그대로 둔다. 질문의 핵심인 RANGE 는 doc 항목이 채점하고, INTERVAL 프레임 문법은 그대로 인용할 원문 줄이 없다.
  - 17 턴 7: 재채점 결과로 수정 (위 표).
- 사이드 세션 검토에서 나온 지적 두 가지 (knowledge 도메인 줄, update 턴 setup 분리 기준) 를 반영했다.
- 나머지 OK 턴도 사람이 확인했다 (판정 바뀐 턴 없음).

## 채점 한계

- 17 턴 7 (고침): grounded 응답이 "세 열이어야 한다" 한 문장인데 예시 매핑 key_fact 까지 충족으로 판정됐다. 5회 재채점에서 F0 는 5/5 충족, F1 은 4/5 충족.
  채점기 잡음이 아니라 key_fact 가 질문을 다시 말한 탓이라 key_fact 를 고쳤다. 질문에 이미 있는 내용을 다시 말하는 key_fact 는 질문 맥락만으로 충족 판정될 수 있다.
- 17 턴 7 고친 뒤 knowledge 응답(VALUE month1, month2, month3)도 F0 충족으로 판정됐다. 값 열 이름 차이에 관대할 수 있다.

## 다른 데이터셋에도 적용할 점검 (2026-11-29)

이 데이터셋 사람 확인에서 나온 두 가지 (knowledge 지시문의 도메인 줄, update 턴의 setup 분리 기준) 는
FastAPI v2 와 앞으로 만들 데이터셋에서도 확인한다. `docs/experiments/multiturn_v2/DESIGN.md` 9절 2026-11-29.

## 사용

폴더 최상위 JSON 20개는 `load_scenarios` 로 읽는다. 코퍼스 경로는 `OPENWIKI_DIR=data/openwiki/duckdb-en` 으로 지정한다.
