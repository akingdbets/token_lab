# DuckDB 멀티턴 v2 데이터셋

DuckDB 2.0 영어 OpenWiki(`data/openwiki/duckdb-en`, PR #64)에 근거한 멀티턴 평가 데이터셋이다.
시나리오 20개, 18~19턴, 총 367턴이며 모두 `draft` 다. closed-book 검사까지 마쳤고 사람 검수는 아직이다.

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

- 스키마 검사 오류 0. 근거 확인 실패 4건 (07 턴 5, 11 턴 12, 17 턴 0 의 key_entity 가 원문에 그대로 없음), 검수에서 본다.
- closed-book (setup 제외 기준, 채점 deepseek-flash · fact_judge_v3):
  knowledge 117/367 (32%), grounded 2/367 (1%). FastAPI v2 는 45%, 5%.
  grounded 정답 2턴 중 18 턴 12 는 기억으로 답함, 17 턴 7 은 채점기 관대함으로 보인다.
- grounded 검사와 이후 replay 의 답변 지시문은 `mt_answer_v2_duckdb` 다 (`mt_answer_v2` 에서 system 첫 줄의 도메인만 DuckDB 로).
  `closed_book_v2.py --answer-prompt v2_duckdb`, `replay.py --prompt v2_duckdb`.
- 점검 보고: `docs/experiments/duckdb_multiturn_v2/scenarios_report.md`

## 사용

폴더 최상위 JSON 20개는 `load_scenarios` 로 읽는다. 코퍼스 경로는 `OPENWIKI_DIR=data/openwiki/duckdb-en` 으로 지정한다.
