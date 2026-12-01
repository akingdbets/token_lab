# hybrid_recent 오프라인 표 (자동 생성: scripts/mt_evidence_retention_report.py)

## 입력

| 도메인 | 시나리오 | 턴 | assistant 답변 출처 (턴 기준) |
|---|---|---|---|
| fastapi | 20 | 381 | 기준 궤적 381 / 시나리오 answer 0 |
| duckdb | 20 | 367 | 기준 궤적 367 / 시나리오 answer 0 |
| kafka | 20 | 364 | 기준 궤적 20 / 시나리오 answer 344 |
| springboot | 20 | 382 | 기준 궤적 20 / 시나리오 answer 362 |

원문 기록 + 현재 턴에서도 인용문을 못 찾은 fact (집계에서 뺌): 0 / 3291

## 1. 조건 × 비율 × 도메인 (setup 제외 근거 보존율)

| 도메인 | 비율 | 조건 | 보존율 | 그대로 남음 | 빠짐 | 입력 절감 (기록) | 입력 절감 (기록+현재 턴) | overflow | 최근 턴 줄임 | 압축 시간/턴 |
|---|---|---|---|---|---|---|---|---|---|---|
| fastapi | 0.25 | hybrid | **93.0%** | 91.0% | 7.0% | 73.3% | 67.4% | 17.6% | – | 1.87s |
| fastapi | 0.25 | recent | **95.0%** | 93.0% | 5.0% | 75.2% | 69.1% | 0.0% | 37.3% | 0.84s |
| fastapi | 0.25 | rule>hybrid | **94.7%** | 89.9% | 5.3% | 74.0% | 68.1% | 13.6% | – | 0.27s |
| fastapi | 0.25 | rule>recent | **95.2%** | 90.5% | 4.8% | 75.2% | 69.1% | 0.0% | 28.3% | 0.31s |
| fastapi | 0.5 | hybrid | **99.3%** | 98.5% | 0.7% | 49.4% | 45.4% | 7.3% | – | 0.64s |
| fastapi | 0.5 | recent | **98.9%** | 98.2% | 1.1% | 50.3% | 46.3% | 0.0% | 17.6% | 0.32s |
| fastapi | 0.5 | rule>hybrid | **99.6%** | 95.2% | 0.4% | 49.6% | 45.7% | 5.2% | – | 0.36s |
| fastapi | 0.5 | rule>recent | **99.3%** | 95.0% | 0.7% | 50.3% | 46.3% | 0.0% | 13.6% | 0.23s |
| duckdb | 0.25 | hybrid | **92.1%** | 90.4% | 7.9% | 73.1% | 67.1% | 20.2% | – | 0.24s |
| duckdb | 0.25 | recent | **97.3%** | 96.0% | 2.7% | 75.1% | 69.0% | 0.0% | 35.1% | 0.37s |
| duckdb | 0.25 | rule>hybrid | **93.3%** | 87.0% | 6.7% | 73.6% | 67.6% | 17.4% | – | 0.22s |
| duckdb | 0.25 | rule>recent | **97.1%** | 90.6% | 2.9% | 75.1% | 69.0% | 0.0% | 31.9% | 0.19s |
| duckdb | 0.5 | hybrid | **98.9%** | 98.6% | 1.1% | 49.3% | 45.3% | 9.8% | – | 0.46s |
| duckdb | 0.5 | recent | **99.3%** | 99.0% | 0.7% | 50.3% | 46.2% | 0.0% | 20.2% | 0.35s |
| duckdb | 0.5 | rule>hybrid | **99.1%** | 92.6% | 0.9% | 49.5% | 45.5% | 6.5% | – | 0.39s |
| duckdb | 0.5 | rule>recent | **99.3%** | 92.7% | 0.7% | 50.3% | 46.2% | 0.0% | 17.4% | 0.30s |
| kafka | 0.25 | hybrid | **92.0%** | 90.1% | 8.0% | 73.0% | 66.9% | 18.1% | – | 1.94s |
| kafka | 0.25 | recent | **96.3%** | 94.6% | 3.7% | 75.2% | 68.9% | 0.0% | 35.2% | 1.41s |
| kafka | 0.25 | rule>hybrid | **93.5%** | 88.5% | 6.5% | 73.5% | 67.3% | 15.4% | – | 0.30s |
| kafka | 0.25 | rule>recent | **96.3%** | 90.7% | 3.7% | 75.2% | 68.9% | 0.0% | 33.2% | 0.56s |
| kafka | 0.5 | hybrid | **99.0%** | 98.2% | 1.0% | 49.2% | 45.1% | 5.8% | – | 0.76s |
| kafka | 0.5 | recent | **99.2%** | 98.5% | 0.8% | 50.4% | 46.1% | 0.0% | 18.1% | 0.39s |
| kafka | 0.5 | rule>hybrid | **98.9%** | 93.9% | 1.1% | 49.4% | 45.2% | 5.8% | – | 0.45s |
| kafka | 0.5 | rule>recent | **98.7%** | 93.9% | 1.3% | 50.4% | 46.1% | 0.0% | 15.4% | 0.34s |
| springboot | 0.25 | hybrid | **94.3%** | 94.1% | 5.7% | 73.1% | 67.6% | 16.2% | – | 1.95s |
| springboot | 0.25 | recent | **97.5%** | 96.8% | 2.5% | 75.2% | 69.4% | 0.0% | 29.8% | 0.65s |
| springboot | 0.25 | rule>hybrid | **95.2%** | 94.7% | 4.8% | 74.0% | 68.4% | 12.3% | – | 0.27s |
| springboot | 0.25 | rule>recent | **96.8%** | 96.2% | 3.2% | 75.2% | 69.4% | 0.0% | 24.1% | 0.30s |
| springboot | 0.5 | hybrid | **99.2%** | 99.1% | 0.8% | 49.3% | 45.5% | 6.3% | – | 0.65s |
| springboot | 0.5 | recent | **99.3%** | 98.9% | 0.7% | 50.3% | 46.5% | 0.0% | 16.2% | 0.32s |
| springboot | 0.5 | rule>hybrid | **98.7%** | 98.7% | 1.3% | 49.7% | 45.9% | 5.8% | – | 0.35s |
| springboot | 0.5 | rule>recent | **98.5%** | 98.4% | 1.5% | 50.3% | 46.5% | 0.0% | 12.3% | 0.25s |
| 전체 | 0.25 | hybrid | **92.9%** | 91.4% | 7.1% | 73.1% | 67.2% | 18.0% | – | 1.51s |
| 전체 | 0.25 | recent | **96.5%** | 95.1% | 3.5% | 75.2% | 69.1% | 0.0% | 34.3% | 0.81s |
| 전체 | 0.25 | rule>hybrid | **94.2%** | 90.1% | 5.8% | 73.8% | 67.8% | 14.7% | – | 0.26s |
| 전체 | 0.25 | rule>recent | **96.4%** | 92.0% | 3.6% | 75.2% | 69.1% | 0.0% | 29.3% | 0.34s |
| 전체 | 0.5 | hybrid | **99.1%** | 98.6% | 0.9% | 49.3% | 45.3% | 7.3% | – | 0.63s |
| 전체 | 0.5 | recent | **99.2%** | 98.7% | 0.8% | 50.3% | 46.3% | 0.0% | 18.0% | 0.34s |
| 전체 | 0.5 | rule>hybrid | **99.1%** | 95.2% | 0.9% | 49.6% | 45.6% | 5.8% | – | 0.39s |
| 전체 | 0.5 | rule>recent | **99.0%** | 95.1% | 1.0% | 50.3% | 46.3% | 0.0% | 14.7% | 0.28s |

## 2. 짝 비교: hybrid → hybrid_recent (같은 fact, 차이 = recent − hybrid)

턴 단위 부트스트랩 2,000회 (seed 42) 95% 구간. 얻음 = hybrid 에선 빠지고 recent 에선 남음, 잃음 = 반대.

| 도메인 | 비율 | 짝 | hybrid | recent | 차이 (95% 구간) | 얻음 | 잃음 |
|---|---|---|---|---|---|---|---|
| fastapi | 0.25 | hybrid → recent | 93.0% | 95.0% | +1.91%p [+0.14, +3.78] | 24 | 10 |
| fastapi | 0.25 | rule>hybrid → rule>recent | 94.7% | 95.2% | +0.55%p [-0.95, +2.06] | 14 | 10 |
| fastapi | 0.5 | hybrid → recent | 99.3% | 98.9% | -0.41%p [-1.08, +0.14] | 1 | 4 |
| fastapi | 0.5 | rule>hybrid → rule>recent | 99.6% | 99.3% | -0.27%p [-0.69, +0.00] | 0 | 2 |
| duckdb | 0.25 | hybrid → recent | 92.1% | 97.3% | +5.15%p [+3.17, +7.41] | 38 | 2 |
| duckdb | 0.25 | rule>hybrid → rule>recent | 93.3% | 97.1% | +3.86%p [+2.07, +5.81] | 29 | 2 |
| duckdb | 0.5 | hybrid → recent | 98.9% | 99.3% | +0.43%p [+0.00, +1.00] | 3 | 0 |
| duckdb | 0.5 | rule>hybrid → rule>recent | 99.1% | 99.3% | +0.14%p [+0.00, +0.44] | 1 | 0 |
| kafka | 0.25 | hybrid → recent | 92.0% | 96.3% | +4.37%p [+2.09, +6.70] | 37 | 6 |
| kafka | 0.25 | rule>hybrid → rule>recent | 93.5% | 96.3% | +2.82%p [+0.97, +4.74] | 26 | 6 |
| kafka | 0.5 | hybrid → recent | 99.0% | 99.2% | +0.14%p [-0.28, +0.69] | 2 | 1 |
| kafka | 0.5 | rule>hybrid → rule>recent | 98.9% | 98.7% | -0.14%p [-0.69, +0.29] | 1 | 2 |
| springboot | 0.25 | hybrid → recent | 94.3% | 97.5% | +3.17%p [+1.43, +4.99] | 28 | 4 |
| springboot | 0.25 | rule>hybrid → rule>recent | 95.2% | 96.8% | +1.59%p [+0.27, +3.01] | 15 | 3 |
| springboot | 0.5 | hybrid → recent | 99.2% | 99.3% | +0.13%p [-0.39, +0.79] | 2 | 1 |
| springboot | 0.5 | rule>hybrid → rule>recent | 98.7% | 98.5% | -0.13%p [-0.40, +0.00] | 0 | 1 |
| 전체 | 0.25 | hybrid → recent | 92.9% | 96.5% | +3.62%p [+2.65, +4.67] | 127 | 22 |
| 전체 | 0.25 | rule>hybrid → rule>recent | 94.2% | 96.4% | +2.17%p [+1.40, +3.04] | 84 | 21 |
| 전체 | 0.5 | hybrid → recent | 99.1% | 99.2% | +0.07%p [-0.17, +0.35] | 8 | 6 |
| 전체 | 0.5 | rule>hybrid → rule>recent | 99.1% | 99.0% | -0.10%p [-0.28, +0.07] | 2 | 5 |

## 3. 최근 턴 크기 구간별 (R = 최근 1턴 토큰, B = 예산)

R≤0.5B 는 두 압축기가 같아야 한다 (차이 0). 0.5B<R≤B 는 recent 가 최근 문서를 자르는 손해 위험 구간, R>B 는 기존 overflow.

| 비율 | 짝 | R 구간 | 턴 | fact | hybrid | recent | 차이 (95% 구간) | 얻음 | 잃음 |
|---|---|---|---|---|---|---|---|---|---|
| 0.25 | hybrid → recent | R≤0.5B | 981 | 1964 | 97.8% | 97.8% | +0.00%p [+0.00, +0.00] | 0 | 0 |
| 0.25 | hybrid → recent | 0.5B<R≤B | 244 | 493 | 89.7% | 95.3% | +5.68%p [+3.50, +8.03] | 29 | 1 |
| 0.25 | hybrid → recent | R>B | 269 | 442 | 74.7% | 92.1% | +17.42%p [+11.75, +22.66] | 98 | 21 |
| 0.25 | rule>hybrid → rule>recent | R≤0.5B | 1056 | 2122 | 97.4% | 97.4% | +0.00%p [+0.00, +0.00] | 0 | 0 |
| 0.25 | rule>hybrid → rule>recent | 0.5B<R≤B | 219 | 421 | 91.2% | 95.5% | +4.28%p [+2.11, +6.75] | 19 | 1 |
| 0.25 | rule>hybrid → rule>recent | R>B | 219 | 356 | 78.7% | 91.3% | +12.64%p [+6.61, +18.66] | 65 | 20 |
| 0.5 | hybrid → recent | R≤0.5B | 1225 | 2457 | 99.5% | 99.5% | +0.00%p [+0.00, +0.00] | 0 | 0 |
| 0.5 | hybrid → recent | 0.5B<R≤B | 160 | 257 | 96.5% | 96.9% | +0.39%p [-1.57, +2.36] | 4 | 3 |
| 0.5 | hybrid → recent | R>B | 109 | 185 | 97.3% | 97.8% | +0.54%p [-2.63, +3.87] | 4 | 3 |
| 0.5 | rule>hybrid → rule>recent | R≤0.5B | 1275 | 2543 | 99.3% | 99.3% | +0.00%p [+0.00, +0.00] | 0 | 0 |
| 0.5 | rule>hybrid → rule>recent | 0.5B<R≤B | 132 | 208 | 96.6% | 94.7% | -1.92%p [-4.12, +0.00] | 1 | 5 |
| 0.5 | rule>hybrid → rule>recent | R>B | 87 | 148 | 99.3% | 100.0% | +0.68%p [+0.00, +2.10] | 1 | 0 |

## 4. 턴 유형별 근거 보존율 (네 도메인 합)


### r = 0.25

| 턴 유형 | hybrid | recent | rule>hybrid | rule>recent | recent−hybrid | rule>recent−rule>hybrid |
|---|---|---|---|---|---|---|
| new | 100.0% (n=1137) | 100.0% (n=1137) | 100.0% (n=1137) | 100.0% (n=1137) | +0.00%p | +0.00%p |
| followup | 92.6% (n=284) | 91.5% (n=284) | 92.6% (n=284) | 91.9% (n=284) | -1.06%p | -0.70%p |
| recall | 89.4% (n=492) | 96.7% (n=492) | 93.9% (n=492) | 96.7% (n=492) | +7.32%p | +2.85%p |
| update | 67.8% (n=208) | 90.4% (n=208) | 72.1% (n=208) | 89.9% (n=208) | +22.60%p | +17.79%p |
| same_doc_new_topic | 90.6% (n=299) | 95.7% (n=299) | 92.0% (n=299) | 95.0% (n=299) | +5.02%p | +3.01%p |
| synthesis | 92.1% (n=479) | 94.2% (n=479) | 92.7% (n=479) | 93.7% (n=479) | +2.09%p | +1.04%p |

followup 도메인별 (recent − hybrid / rule>recent − rule>hybrid):

- fastapi: hybrid→recent -11.27%p [-20.27, -2.94] (얻음 1, 잃음 9); rule>hybrid→rule>recent -9.86%p [-19.18, -1.37] (얻음 2, 잃음 9)
- duckdb: hybrid→recent +5.41%p [-3.95, +14.47] (얻음 6, 잃음 2); rule>hybrid→rule>recent +4.05%p [-4.23, +12.86] (얻음 5, 잃음 2)
- kafka: hybrid→recent +1.41%p [-10.29, +12.12] (얻음 7, 잃음 6); rule>hybrid→rule>recent +2.82%p [-9.33, +13.70] (얻음 8, 잃음 6)
- springboot: hybrid→recent +0.00%p [-6.25, +7.58] (얻음 2, 잃음 2); rule>hybrid→rule>recent +0.00%p [-6.25, +7.58] (얻음 2, 잃음 2)

### r = 0.5

| 턴 유형 | hybrid | recent | rule>hybrid | rule>recent | recent−hybrid | rule>recent−rule>hybrid |
|---|---|---|---|---|---|---|
| new | 100.0% (n=1137) | 100.0% (n=1137) | 100.0% (n=1137) | 100.0% (n=1137) | +0.00%p | +0.00%p |
| followup | 97.2% (n=284) | 97.9% (n=284) | 98.9% (n=284) | 98.2% (n=284) | +0.70%p | -0.70%p |
| recall | 99.4% (n=492) | 99.4% (n=492) | 99.2% (n=492) | 99.2% (n=492) | +0.00%p | +0.00%p |
| update | 97.1% (n=208) | 97.1% (n=208) | 97.1% (n=208) | 96.6% (n=208) | +0.00%p | -0.48%p |
| same_doc_new_topic | 99.0% (n=299) | 99.0% (n=299) | 98.0% (n=299) | 98.0% (n=299) | +0.00%p | +0.00%p |
| synthesis | 98.7% (n=479) | 98.7% (n=479) | 98.3% (n=479) | 98.3% (n=479) | +0.00%p | +0.00%p |

followup 도메인별 (recent − hybrid / rule>recent − rule>hybrid):

- fastapi: hybrid→recent -5.63%p [-11.11, -1.39] (얻음 0, 잃음 4); rule>hybrid→rule>recent -2.82%p [-7.14, +0.00] (얻음 0, 잃음 2)
- duckdb: hybrid→recent +4.05%p [+0.00, +9.21] (얻음 3, 잃음 0); rule>hybrid→rule>recent +1.35%p [+0.00, +4.23] (얻음 1, 잃음 0)
- kafka: hybrid→recent +1.41%p [-2.99, +5.97] (얻음 2, 잃음 1); rule>hybrid→rule>recent -1.41%p [-6.15, +2.94] (얻음 1, 잃음 2)
- springboot: hybrid→recent +2.94%p [+0.00, +9.23] (얻음 2, 잃음 0); rule>hybrid→rule>recent +0.00%p [+0.00, +0.00] (얻음 0, 잃음 0)

## 5. overflow 턴 / 아닌 턴 (hybrid 기준 overflow), 출처별

| 비율 | 짝 | 구분 | fact | hybrid | recent | 차이 | 얻음 | 잃음 |
|---|---|---|---|---|---|---|---|---|
| 0.25 | hybrid → recent | overflow 턴 | 442 | 74.7% | 92.1% | +17.42%p | 98 | 21 |
| 0.25 | hybrid → recent | 아닌 턴 | 2457 | 96.2% | 97.3% | +1.14%p | 29 | 1 |
| 0.25 | hybrid → recent | 출처 doc | 2441 | 93.1% | 96.1% | +3.07%p | 97 | 22 |
| 0.25 | hybrid → recent | 출처 user | 458 | 91.9% | 98.5% | +6.55%p | 30 | 0 |
| 0.25 | rule>hybrid → rule>recent | overflow 턴 | 356 | 78.7% | 91.3% | +12.64%p | 65 | 20 |
| 0.25 | rule>hybrid → rule>recent | 아닌 턴 | 2543 | 96.4% | 97.1% | +0.71%p | 19 | 1 |
| 0.25 | rule>hybrid → rule>recent | 출처 doc | 2441 | 94.2% | 96.0% | +1.84%p | 66 | 21 |
| 0.25 | rule>hybrid → rule>recent | 출처 user | 458 | 94.3% | 98.3% | +3.93%p | 18 | 0 |
| 0.5 | hybrid → recent | overflow 턴 | 185 | 97.3% | 97.8% | +0.54%p | 4 | 3 |
| 0.5 | hybrid → recent | 아닌 턴 | 2714 | 99.2% | 99.3% | +0.04%p | 4 | 3 |
| 0.5 | hybrid → recent | 출처 doc | 2441 | 99.0% | 99.0% | +0.04%p | 7 | 6 |
| 0.5 | hybrid → recent | 출처 user | 458 | 99.8% | 100.0% | +0.22%p | 1 | 0 |
| 0.5 | rule>hybrid → rule>recent | overflow 턴 | 148 | 99.3% | 100.0% | +0.68%p | 1 | 0 |
| 0.5 | rule>hybrid → rule>recent | 아닌 턴 | 2751 | 99.1% | 98.9% | -0.15%p | 1 | 5 |
| 0.5 | rule>hybrid → rule>recent | 출처 doc | 2441 | 99.0% | 98.8% | -0.16%p | 1 | 5 |
| 0.5 | rule>hybrid → rule>recent | 출처 user | 458 | 99.6% | 99.8% | +0.22%p | 1 | 0 |

## 6. setup fact (따로 집계)

| 비율 | hybrid | recent | rule>hybrid | rule>recent |
|---|---|---|---|---|
| 0.25 | 99.2% (n=392) | 100.0% (n=392) | 99.5% (n=392) | 100.0% (n=392) |
| 0.5 | 100.0% (n=392) | 100.0% (n=392) | 100.0% (n=392) | 100.0% (n=392) |

## 7. 0.5B<R≤B 구간에서 recent 가 잃은 fact 예시 (hybrid 는 남김)

- fastapi v2_12_database 턴 2 (followup), fact 1 (doc, 근거 page), r=0.5, rule>hybrid → rule>recent
- fastapi v2_13_error_consistency 턴 2 (followup), fact 1 (doc, 근거 page), r=0.5, rule>hybrid → rule>recent
- fastapi v2_14_files_forms_static 턴 2 (followup), fact 1 (doc, 근거 page), r=0.5, hybrid → recent
- kafka kafka_v2_14_dsl_catalog_join 턴 2 (followup), fact 2 (doc, 근거 page), r=0.5, rule>hybrid → rule>recent
- kafka kafka_v2_20_kraft_upgrade 턴 2 (followup), fact 1 (doc, 근거 page), r=0.5, rule>hybrid → rule>recent
- kafka kafka_v2_20_kraft_upgrade 턴 2 (followup), fact 1 (doc, 근거 page), r=0.5, hybrid → recent
- springboot sb_api_v3_05 턴 4 (update), fact 2 (doc, 근거 page), r=0.5, rule>hybrid → rule>recent
- springboot sb_api_v3_05 턴 4 (update), fact 2 (doc, 근거 page), r=0.5, hybrid → recent
- springboot sb_api_v3_06 턴 7 (followup), fact 1 (doc, 근거 page), r=0.25, rule>hybrid → rule>recent
- springboot sb_api_v3_06 턴 7 (followup), fact 1 (doc, 근거 page), r=0.25, hybrid → recent
