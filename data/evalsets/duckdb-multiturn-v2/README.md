# DuckDB 멀티턴 v2 데이터셋

DuckDB 2.0 영어 OpenWiki(`data/openwiki/duckdb-en`, PR #64)에 근거한 멀티턴 평가 데이터셋이다.
시나리오 20개, 18~19턴, 총 367턴이며 모두 `draft` 다. closed-book 검사와 1차 검수(Claude)까지 마쳤고 사람 확인은 아직이다.

## 생성 방법 (2026-11-29 재생성)

FastAPI multiturn-v2 와 같은 파이프라인이다. 시나리오마다 생성 모델을 따로 한 번씩 호출하므로, 한 시나리오는 다른 시나리오를 볼 수 없다.

```powershell
$env:OPENWIKI_DIR = "data/openwiki/duckdb-en"; python src/multiturn/scenario_gen.py --prompt-version v3_duckdb --bundles docs/experiments/duckdb_multiturn_v2/bundles.json --out-dir data/evalsets/duckdb-multiturn-v2 --bundle duckdb_v2_01_python_service --scenario-id duckdb_v2_01_python_service
```

- 생성 모델: gpt-6.1-sol, 추론 서버 기본값, 출력 한도 40,000. 형식 오류가 있으면 1회 다시 요청한다 (9개가 재요청 뒤 통과).
- 프롬프트: `src/prompts/mt_scenario_gen_v3_duckdb.md`. FastAPI 의 `mt_scenario_gen_v3` 와 글자 그대로 같고 도메인을 가리키는 두 줄만 바꿨다.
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
  knowledge 118/367 (32%), grounded 2/367 (1%). FastAPI v2 는 45%, 5%. 맞힌 턴은 제외하지 않고 분석에서 따로 집계한다.
  grounded 정답 2턴 중 18 턴 12 는 기억으로 답함, 17 턴 7 은 채점기 관대함으로 보인다 (아래 채점 한계).
- grounded 검사와 이후 replay 의 답변 지시문은 `mt_answer_v2_duckdb` 다 (`mt_answer_v2` 에서 system 첫 줄의 도메인만 DuckDB 로).
  `closed_book_v2.py --answer-prompt v2_duckdb`, `replay.py --prompt v2_duckdb`.
- 점검 보고: `docs/experiments/duckdb_multiturn_v2/scenarios_report.md`

## 검수 기록 (2026-11-29, 1차)

- 검수 대상 72턴 (`review_targets.py`): 대안 판정 2, 남은 의심 31 (간접 의존, 기억 답, 짧은 인용, 근거 확인 실패), 시나리오별 무작위 10% 40 (시드 20261128).
- 1차 판정은 Claude 가 원문과 대조해 채웠다 (`review.reviewer` = "Claude 1차 (사람 확인 전)", 메모는 `[1차]` 로 시작). 사람 확인이 남았다.
- 결과: OK 66, 수정 필요 6 (모두 반영, 시나리오 `edits` 에 기록). 문서 사실 오류는 없었다.

| 턴 | 수정 |
|---|---|
| 05 턴 3 | setup 혼합 분리: 이번 턴 값만 setup, 턴 0 의 원본 alias 는 source=user 일반 항목. key_fact 3개를 지키려고 두 문서 사실을 합침 |
| 08 턴 6 | key_fact·정답에서 묻지 않은 사실(새 인스턴스마다 재설정)을 뺌 |
| 16 턴 7 | standalone_question 이 답을 암시해 원래 질문과 같게 |
| 07 턴 5, 11 턴 12, 17 턴 0 | key_entities 표기를 원문과 같게 (근거 확인 실패 해소, 질문·정답·key_fact 그대로) |

- 바뀐 턴만 자동 검사를 다시 했고, key_fact·질문이 바뀐 3턴(05 턴 3, 08 턴 6, 16 턴 7)은 closed-book 을 다시 돌렸다.
  08 턴 6 은 범위를 줄이면서 knowledge 로 맞히게 됐다 (0 → 1.0).
- 대안 판정 2턴 (07 턴 5, 10 턴 1): 대안이 원문에 명시돼 정당, 채점기 판정도 맞음.

## 채점 한계

- 17 턴 7: grounded 응답이 "세 열이어야 한다" 한 문장인데 예시 매핑 key_fact 까지 충족으로 판정됐다 (fact_judge_v3 관대함). 실험 해석 때 주의.

## 사용

폴더 최상위 JSON 20개는 `load_scenarios` 로 읽는다. 코퍼스 경로는 `OPENWIKI_DIR=data/openwiki/duckdb-en` 으로 지정한다.
