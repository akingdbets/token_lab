# 멀티턴 v2 DuckDB 도메인 실행 결과 (2026-11-30)

[FROZEN_SET](../experiments/FROZEN_SET.md) 의 압축기 10조건을 **설정을 바꾸지 않고** DuckDB 데이터셋에 돌렸다. FastAPI 결과([조합](multiturn_v2_combos.md))를 다른 도메인에서 재확인하는 실행이다.

- run: `results/runs/mt_20261129-232442` (git 제외). 데이터셋 `data/evalsets/duckdb-multiturn-v2` (20개 시나리오, 367턴, PR #74 final). 코드 main `9105f13`.
- 조건 10개 × 367턴 × sample 2 = 7,340 trial (상태형 요약 체인 80개 포함), 실패 0, 출력 한도 도달 0, 빈 답 0, 요약 실패 0.
- 바꾼 것은 FROZEN_SET §3 "도메인 판 지시문" 이 허용한 것뿐: `OPENWIKI_DIR=data/openwiki/duckdb-en`, 답변 지시문 `--prompt v2_duckdb`.
- 비교표·계단 비교는 `scripts/multiturn_v2_domain_compare.py` 로 계산했다. 같은 스크립트를 FastAPI run (`mt_20261128-173341`) 에 돌리면 조합 문서의 값(+1.29, +1.68, −9.60, −8.84%p 등)이 그대로 나온다.

## 요약

- **r=0.5 는 FastAPI 와 같다**: 선택형 4조건(hybrid, rule>hybrid, rule>keep_user)이 모두 유지율 99.5~100.5% 로 정확도 유지 확인을 통과했다 (입력 절감 약 45%).
- **r=0.25 는 FastAPI 보다 어렵다**: hybrid 유지율 95.1% → **91.3%** 로 내려가 정확도 유지 확인(차이 하한 > −9.5%p)을 **통과하지 못했다**.
  rule>hybrid (93.1%) 만 통과했고, rule>keep_user (91.8%) 도 통과하지 못했다. 입력 절감은 FastAPI 와 같은 약 67%.
- **FastAPI 에서 재확인 후보로 둔 keep_user 효과는 재현되지 않았다**: hybrid 대비 rule>keep_user r=0.25 **+0.45%p** (턴 단위 95% 구간 [−0.70, +1.63], 차이 없음).
  FastAPI 는 +1.68%p (기준 충족) 였다. rule>hybrid → rule>keep_user 는 −1.18%p (구간 상한 +0.05, 차이 없음).
- **대신 rule 의 효과가 DuckDB 에서 기준을 넘었다**: hybrid → rule>hybrid r=0.25 **+1.63%p** (턴 [+0.14, +3.34], 군집 [+0.18, +3.03], 확실히 높음).
  FastAPI 는 +1.29%p (경향, 기준 미달) 였다. 두 도메인 모두 같은 방향이다. r=0.5 에서는 차이 없음 (−0.14%p).
- **요약형(summary_keep_user)은 두 도메인 모두 선택형보다 확실히 낮다**: rule>keep_user 대비 r=0.25 −15.62%p, r=0.5 −10.31%p (FastAPI −9.60 / −8.84).
  same_doc_new_topic 이 0.075 (r=0.25), 0.394 (r=0.5) 로 무너진다. 요약 호출 때문에 총 토큰 절감도 39% / 7% 에 그친다.
- **window_budget(0.5) 하한은 유지율 55.2%** (FastAPI 60.1%): recall 0.081, same_doc_new_topic 0.050, synthesis 0.208.
- **r=0.25 손실의 주원인은 FastAPI 와 같이 예산 규칙(overflow)** 이다: hybrid r=0.25 의 update 실패 30 trial 중 25, same_doc_new_topic 실패 18 중 16 이 overflow 턴이다.
  overflow 턴을 빼면 hybrid r=0.25 유지율은 97.8% 다.
- none 대 none (sample 0 대 1) 변동: +0.05%p, 95% 구간 [−1.36, +1.50] (FastAPI 의 ±1.3%p 와 같은 수준).
- 지출: 답변 실제 청구 약 $2.97 (기준 궤적 $0.12 포함), 요약 호출 실험상 $2.30, 채점 실험상 $3.40. 응답 캐시 적중을 원래 단가로 센 실험상 합계 $9.0, 실제 청구는 그보다 적다.
  실행 시간 1시간 54분 (23:27~01:21, concurrency 10).

## 1. 조건별 결과 (none 대비, none 정확도 0.949)

| 조건 | 정확도 | 유지율 | 입력 절감 | 총 토큰 절감 | overflow | 정확도 유지 확인 (턴 / 군집) | FastAPI 유지율 |
|---|---|---|---|---|---|---|---|
| none | 0.949 | 100.0% | – | – | – | – | 100.0% |
| window_budget 0.5 | 0.524 | 55.2% | 54.3% | 53.6% | 9.8% | ✗ / ✗ | 60.1% |
| hybrid 0.25 | 0.867 | 91.3% | 66.7% | 65.9% | 20.2% | **✗ / ✗** | 95.1% (✓) |
| hybrid 0.5 | 0.946 | 99.6% | 45.2% | 44.6% | 9.8% | ✓ / ✓ | 100.9% |
| rule>hybrid 0.25 | 0.884 | 93.1% | 67.1% | 66.4% | 17.4% | ✓ / ✓ | 96.5% |
| rule>hybrid 0.5 | 0.944 | 99.5% | 45.4% | 44.8% | 6.5% | ✓ / ✓ | 101.1% |
| rule>keep_user 0.25 | 0.872 | 91.8% | 67.0% | 66.2% | 19.6% | **✗ / ✗** | 96.9% (✓) |
| rule>keep_user 0.5 | 0.954 | 100.5% | 45.4% | 44.8% | 6.8% | ✓ / ✓ | 100.1% |
| rule>summary_keep_user 0.25 | 0.715 | 75.4% | 70.6% | 39.2% | 36.2% | ✗ / ✗ | 86.7% |
| rule>summary_keep_user 0.5 | 0.851 | 89.7% | 59.8% | 7.3% | 10.6% | ✗ / ✗ | 90.7% |

정확도는 setup 제외 주 정확도, 유지 확인은 FROZEN_SET §2 기준 (차이 하한 > −0.10 × none 정확도).

## 2. 계단 비교 (짝 비교, b − a)

| 비교 | 비율 | DuckDB 차이 | 턴 95% 구간 | 군집 95% 구간 | DuckDB 판정 | FastAPI 차이 · 판정 |
|---|---|---|---|---|---|---|
| hybrid → rule>hybrid (rule 효과) | 0.25 | +1.63%p | [+0.14, +3.34] | [+0.18, +3.03] | **확실히 높음** | +1.29%p · 차이 없음 |
| rule>hybrid → rule>keep_user (사용자 발화 보존) | 0.25 | −1.18%p | [−2.63, +0.05] | [−2.52, +0.00] | 차이 없음 | +0.39%p · 차이 없음 |
| hybrid → rule>keep_user | 0.25 | +0.45%p | [−0.70, +1.63] | [−0.87, +1.66] | 차이 없음 | +1.68%p · **확실히 높음** |
| rule>keep_user → rule>summary_keep_user (선택 대 요약) | 0.25 | −15.62%p | [−19.64, −11.76] | [−19.09, −12.32] | **확실히 낮음** | −9.60%p · 확실히 낮음 |
| hybrid → rule>hybrid | 0.5 | −0.14%p | [−1.16, +0.84] | [−1.27, +1.00] | 차이 없음 | +0.20%p · 차이 없음 |
| rule>hybrid → rule>keep_user | 0.5 | +1.02%p | [−0.05, +2.27] | [−0.09, +2.23] | 차이 없음 | −0.96%p · 차이 없음 |
| hybrid → rule>keep_user | 0.5 | +0.89%p | [−0.34, +2.20] | [−0.52, +2.50] | 차이 없음 | −0.77%p · 차이 없음 |
| rule>keep_user → rule>summary_keep_user | 0.5 | −10.31%p | [−13.58, −7.20] | [−14.00, −7.11] | **확실히 낮음** | −8.84%p · 확실히 낮음 |

"확실히 높음/낮음" = 차이 > ±1.3%p 그리고 턴 단위 95% 구간이 0 을 넘음. 다중 비교 보정 없음 (FROZEN_SET §2).

## 3. 턴 유형별 정확도

| 조건 | new | followup | recall | update | same_doc_new_topic | synthesis |
|---|---|---|---|---|---|---|
| none | 0.938 | 0.890 | 0.979 | 0.963 | 0.988 | 0.954 |
| window_budget 0.5 | 0.921 | 0.689 | 0.081 | 0.362 | 0.050 | 0.208 |
| hybrid 0.25 | 0.935 | 0.811 | 0.896 | 0.637 | 0.781 | 0.950 |
| hybrid 0.5 | 0.944 | 0.848 | 0.971 | 0.938 | 0.988 | 0.979 |
| rule>hybrid 0.25 | 0.947 | 0.793 | 0.950 | 0.669 | 0.781 | 0.963 |
| rule>hybrid 0.5 | 0.941 | 0.878 | 0.967 | 0.963 | 0.944 | 0.971 |
| rule>keep_user 0.25 | 0.945 | 0.799 | 0.883 | 0.669 | 0.769 | 0.967 |
| rule>keep_user 0.5 | 0.940 | 0.927 | 0.971 | 0.969 | 0.988 | 0.962 |
| rule>summary_keep_user 0.25 | 0.945 | 0.652 | 0.668 | 0.512 | 0.075 | 0.858 |
| rule>summary_keep_user 0.5 | 0.943 | 0.762 | 0.887 | 0.950 | 0.394 | 0.912 |

- r=0.25 의 약점은 update (0.64~0.67) 와 same_doc_new_topic (0.77~0.78) 이다. FastAPI 도 update 가 0.66~0.75 로 가장 낮았다.
- rule>hybrid 가 hybrid 보다 나은 곳은 recall (0.896 → 0.950) 이다. rule>keep_user 는 recall 이 0.883 으로 오히려 낮다.
- followup 은 r=0.25 의 세 선택형 모두 0.79~0.81 로 none (0.890) 보다 낮다 (FastAPI 는 0.906~0.919).

## 4. 해석과 다음 판단에 필요한 것 (연구자 결정 대상)

- FastAPI 에서 "다른 도메인에서 재확인할 후보" 로 둔 **keep_user 효과는 DuckDB 에서 재현되지 않았다.** 두 도메인에서 같은 방향으로 기준을 넘은 비교는 "선택 대 요약" 뿐이다.
  rule 의 효과는 FastAPI 경향 + DuckDB 기준 충족으로 두 도메인 모두 양(+)의 방향이다.
- r=0.25 는 도메인에 따라 정확도 유지 확인을 통과하지 못할 수 있다. 원인은 고르는 방법보다 "최근 1턴 원문 유지 + 작은 예산" 의 overflow 다 (overflow 턴 제외 유지율 97.8%).
- Kafka 실행은 이번에 하지 않았다. 세 번째 도메인에서 rule·keep_user 를 다시 볼지는 연구자가 정한다.

## 5. 재현

```powershell
$env:OPENWIKI_DIR = "data/openwiki/duckdb-en"; python src/multiturn/replay.py --scenarios data/evalsets/duckdb-multiturn-v2 --model gpt-6-luna --prompt v2_duckdb --compressors "none,window_budget(r=0.5),query_select_hybrid(r=0.25),query_select_hybrid(r=0.5),per_message(rule)>query_select_hybrid(r=0.25),per_message(rule)>query_select_hybrid(r=0.5),per_message(rule)>query_select_hybrid_keep_user(r=0.25),per_message(rule)>query_select_hybrid_keep_user(r=0.5),per_message(rule)>summary_keep_user(r=0.25),per_message(rule)>summary_keep_user(r=0.5)" --samples 2 --reference-sample 0 --keep-recent 1 --reasoning-effort server_default --max-completion-tokens 4096 --summary-model gpt-6-luna --summary-reasoning-effort server_default --summary-max-tokens 16384 --summary-max-target 3000 --hybrid-bm25-weight 0.5 --cost-mode none --concurrency 10
```

- 먼저 `--references-only` 로 기준 궤적(none 정확도 0.949, 경고 0)을 확인한 뒤 같은 명령에 `--resume 20261129-232442` 로 이어 돌렸다.
- `--summary-max-target 3000` 은 rolling_summary 용 값이고 summary_keep_user 는 쓰지 않는다 (상한 없음, `summary_target_capped` 0건).
- 비교표: `python scripts/multiturn_v2_domain_compare.py results/runs/mt_20261129-232442`
