# multiturn-v2 샘플 점검

자동 생성: `python src/multiturn/scenario_report.py` (API 호출 없음).

생성 프롬프트: duckdb_v2_01_python_service `mt_scenario_gen_v3_duckdb`, duckdb_v2_02_csv_ingestion `mt_scenario_gen_v3_duckdb`, duckdb_v2_03_parquet_lake `mt_scenario_gen_v3_duckdb`, duckdb_v2_04_json_events `mt_scenario_gen_v3_duckdb`, duckdb_v2_05_multi_database `mt_scenario_gen_v3_duckdb`, duckdb_v2_06_secret_scopes `mt_scenario_gen_v3_duckdb`, duckdb_v2_07_cli_reports `mt_scenario_gen_v3_duckdb`, duckdb_v2_08_sandbox_runner `mt_scenario_gen_v3_duckdb`, duckdb_v2_09_memory_budget `mt_scenario_gen_v3_duckdb`, duckdb_v2_10_lookup_schema `mt_scenario_gen_v3_duckdb`, duckdb_v2_11_frame_pipeline `mt_scenario_gen_v3_duckdb`, duckdb_v2_12_lazy_queries `mt_scenario_gen_v3_duckdb`, duckdb_v2_13_nested_events `mt_scenario_gen_v3_duckdb`, duckdb_v2_14_list_features `mt_scenario_gen_v3_duckdb`, duckdb_v2_15_window_metrics `mt_scenario_gen_v3_duckdb`, duckdb_v2_16_relational_merge `mt_scenario_gen_v3_duckdb`, duckdb_v2_17_pivot_dashboard `mt_scenario_gen_v3_duckdb`, duckdb_v2_18_reusable_sql `mt_scenario_gen_v3_duckdb`, duckdb_v2_19_maintenance `mt_scenario_gen_v3_duckdb`, duckdb_v2_20_extension_rollout `mt_scenario_gen_v3_duckdb`

## 요약

| 시나리오 | 턴 | new/followup/recall/synthesis/update/same_doc | recall 거리 | 마지막 턴 기록 | recall·synthesis 중 user | setup 항목 | knowledge 맞힘 | grounded 맞힘 | 생성 시도 | 손 수정 |
|---|---|---|---|---|---|---|---|---|---|---|
| duckdb_v2_01_python_service | 18 | 7/2/3/2/2/2 | 8, 9, 12 | 20,353 | 6/13 (46%) | 6/41 | 6/18 (33%) | 0/18 (0%) | 1 |  |
| duckdb_v2_02_csv_ingestion | 18 | 7/2/3/2/2/2 | 9, 14, 10 | 20,455 | 5/12 (42%) | 6/41 | 3/18 (17%) | 0/18 (0%) | 1 |  |
| duckdb_v2_03_parquet_lake | 18 | 7/2/3/2/2/2 | 9, 15, 15 | 18,759 | 5/13 (38%) | 4/39 | 6/18 (33%) | 0/18 (0%) | 1 |  |
| duckdb_v2_04_json_events | 18 | 7/2/3/2/2/2 | 7, 12, 15 | 20,079 | 5/12 (42%) | 5/38 | 8/18 (44%) | 0/18 (0%) | 2 |  |
| duckdb_v2_05_multi_database | 19 | 8/2/3/2/2/2 | 9, 16, 16 | 20,606 | 4/12 (33%) | 4/41 | 4/19 (21%) | 0/19 (0%) | 1 |  |
| duckdb_v2_06_secret_scopes | 19 | 8/2/3/2/2/2 | 9, 9, 12 | 19,185 | 5/12 (42%) | 4/42 | 5/19 (26%) | 0/19 (0%) | 2 |  |
| duckdb_v2_07_cli_reports | 18 | 7/2/3/2/2/2 | 9, 11, 6 | 19,955 | 6/12 (50%) | 5/36 | 3/18 (17%) | 0/18 (0%) | 2 |  |
| duckdb_v2_08_sandbox_runner | 19 | 8/2/3/2/2/2 | 9, 11, 11 | 19,784 | 6/12 (50%) | 6/41 | 2/19 (11%) | 0/19 (0%) | 2 |  |
| duckdb_v2_09_memory_budget | 19 | 8/2/3/2/2/2 | 9, 15, 17 | 19,957 | 5/12 (42%) | 5/40 | 7/19 (37%) | 0/19 (0%) | 1 |  |
| duckdb_v2_10_lookup_schema | 18 | 7/2/3/2/2/2 | 5, 14, 13 | 20,019 | 5/12 (42%) | 5/41 | 4/18 (22%) | 0/18 (0%) | 1 |  |
| duckdb_v2_11_frame_pipeline | 18 | 7/2/3/2/2/2 | 4, 10, 16 | 21,866 | 6/12 (50%) | 6/39 | 8/18 (44%) | 0/18 (0%) | 2 |  |
| duckdb_v2_12_lazy_queries | 18 | 7/2/3/2/2/2 | 8, 12, 16 | 21,034 | 5/12 (42%) | 4/39 | 7/18 (39%) | 0/18 (0%) | 1 |  |
| duckdb_v2_13_nested_events | 18 | 7/2/3/2/2/2 | 9, 15, 10 | 20,962 | 6/12 (50%) | 5/39 | 6/18 (33%) | 0/18 (0%) | 1 |  |
| duckdb_v2_14_list_features | 18 | 7/2/3/2/2/2 | 9, 15, 10 | 21,080 | 5/12 (42%) | 6/40 | 8/18 (44%) | 0/18 (0%) | 1 |  |
| duckdb_v2_15_window_metrics | 18 | 7/2/3/2/2/2 | 8, 14, 9 | 19,256 | 5/12 (42%) | 6/34 | 9/18 (50%) | 0/18 (0%) | 2 |  |
| duckdb_v2_16_relational_merge | 18 | 7/2/3/2/2/2 | 4, 11, 6 | 20,947 | 6/12 (50%) | 5/38 | 8/18 (44%) | 0/18 (0%) | 2 |  |
| duckdb_v2_17_pivot_dashboard | 19 | 8/2/3/2/2/2 | 9, 11, 7 | 21,731 | 5/12 (42%) | 6/43 | 7/19 (37%) | 1/19 (5%) | 1 |  |
| duckdb_v2_18_reusable_sql | 18 | 7/2/3/2/2/2 | 9, 8, 15 | 21,116 | 4/12 (33%) | 4/37 | 10/18 (56%) | 1/18 (6%) | 1 |  |
| duckdb_v2_19_maintenance | 19 | 7/3/3/2/2/2 | 9, 16, 11 | 20,254 | 5/12 (42%) | 5/41 | 1/19 (5%) | 0/19 (0%) | 2 |  |
| duckdb_v2_20_extension_rollout | 19 | 8/2/3/2/2/2 | 8, 16, 14 | 19,576 | 6/12 (50%) | 5/41 | 5/19 (26%) | 0/19 (0%) | 1 |  |
| **전체** | 367 | | | | | 102/791 | **117/367 (32%)** | **2/367 (1%)** | | |

knowledge·grounded 맞힘은 setup 을 뺀 key_fact 가 모두 충족된 턴 (accuracy_main = 1.0).

## grounded 에서 정답 일부라도 낸 턴 (기억으로 답함)

| 시나리오 | 턴 | 유형 | 정확도 (setup 제외) |
|---|---|---|---|
| duckdb_v2_17_pivot_dashboard | 7 | same_doc_new_topic | 1.00 |
| duckdb_v2_18_reusable_sql | 12 | new | 1.00 |

## 검수 때 먼저 볼 의심 턴 (자동 점검)

| 시나리오 | 턴 | 유형 | 사유 |
|---|---|---|---|
| duckdb_v2_01_python_service | 14 | synthesis | 턴 5 의존은 간접 채점 (턴 5 가 인용한 페이지만 같음) |
| duckdb_v2_02_csv_ingestion | 5 | followup | 턴 4 의존은 간접 채점 (턴 4 가 인용한 페이지만 같음) |
| duckdb_v2_02_csv_ingestion | 10 | update | 턴 2 의존은 간접 채점 (턴 2 가 인용한 페이지만 같음) |
| duckdb_v2_02_csv_ingestion | 17 | synthesis | 턴 11 의존은 간접 채점 (턴 11 가 인용한 페이지만 같음) |
| duckdb_v2_04_json_events | 9 | followup | 턴 8 의존은 간접 채점 (턴 8 가 인용한 페이지만 같음) |
| duckdb_v2_05_multi_database | 3 | new | 턴 0 의존은 setup 항목으로만 채점 |
| duckdb_v2_05_multi_database | 16 | recall | 턴 7 의존은 간접 채점 (턴 7 가 인용한 페이지만 같음) |
| duckdb_v2_05_multi_database | 18 | synthesis | 턴 2 의존은 간접 채점 (턴 2 가 인용한 페이지만 같음); 턴 7 의존은 간접 채점 (턴 7 가 인용한 페이지만 같음) |
| duckdb_v2_06_secret_scopes | 16 | recall | 턴 7 의존은 간접 채점 (턴 7 가 인용한 페이지만 같음) |
| duckdb_v2_06_secret_scopes | 18 | synthesis | 턴 14 의존은 간접 채점 (턴 14 가 인용한 페이지만 같음) |
| duckdb_v2_07_cli_reports | 5 | same_doc_new_topic | 대안 판정 확인 (alt_judge_label) |
| duckdb_v2_08_sandbox_runner | 11 | update | 턴 2 의존은 간접 채점 (턴 2 가 인용한 페이지만 같음) |
| duckdb_v2_08_sandbox_runner | 12 | new | 근거 인용이 짧음: fact 0 'CONNECT qk;' |
| duckdb_v2_09_memory_budget | 9 | recall | 턴 2 의존은 간접 채점 (턴 2 가 인용한 페이지만 같음) |
| duckdb_v2_09_memory_budget | 11 | update | 턴 0 의존은 setup 항목으로만 채점 |
| duckdb_v2_09_memory_budget | 18 | synthesis | 턴 2 의존은 간접 채점 (턴 2 가 인용한 페이지만 같음) |
| duckdb_v2_10_lookup_schema | 1 | new | 대안 판정 확인 (alt_judge_label) |
| duckdb_v2_11_frame_pipeline | 4 | update | 턴 2 의존은 간접 채점 (턴 2 가 인용한 페이지만 같음) |
| duckdb_v2_11_frame_pipeline | 10 | update | 턴 7 의존은 간접 채점 (턴 7 가 인용한 페이지만 같음) |
| duckdb_v2_12_lazy_queries | 17 | synthesis | 턴 5 의존은 간접 채점 (턴 5 가 인용한 페이지만 같음) |
| duckdb_v2_13_nested_events | 5 | followup | 턴 4 의존은 간접 채점 (턴 4 가 인용한 페이지만 같음) |
| duckdb_v2_15_window_metrics | 5 | followup | 턴 4 의존은 간접 채점 (턴 4 가 인용한 페이지만 같음) |
| duckdb_v2_17_pivot_dashboard | 7 | same_doc_new_topic | grounded 에서 기억으로 답함 (정확도 1.00) |
| duckdb_v2_18_reusable_sql | 8 | new | 근거 인용이 짧음: fact 0 'ELSE col' |
| duckdb_v2_18_reusable_sql | 11 | recall | recall·synthesis 인데 knowledge 로 맞힘 |
| duckdb_v2_18_reusable_sql | 12 | new | grounded 에서 기억으로 답함 (정확도 1.00) |
| duckdb_v2_19_maintenance | 4 | update | 턴 3 의존은 setup 항목으로만 채점 |
| duckdb_v2_19_maintenance | 18 | synthesis | 턴 14 의존은 간접 채점 (턴 14 가 인용한 페이지만 같음) |
| duckdb_v2_20_extension_rollout | 11 | update | 턴 7 의존은 간접 채점 (턴 7 가 인용한 페이지만 같음) |
| duckdb_v2_20_extension_rollout | 18 | synthesis | 턴 7 의존은 간접 채점 (턴 7 가 인용한 페이지만 같음) |

## 턴 유형 분포와 기록

| 시나리오 | 턴 | new | followup | recall | synthesis | update | same_doc | recall 거리 | 3턴 이상 synthesis | 마지막 턴 기록 | 스키마 오류 | 근거 확인 실패 | 경고 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| duckdb_v2_01_python_service | 18 | 7 | 2 | 3 | 2 | 2 | 2 | 8, 9, 12 | 턴 14 | 20,353 | 0 | 0 | 0 |
| duckdb_v2_02_csv_ingestion | 18 | 7 | 2 | 3 | 2 | 2 | 2 | 9, 14, 10 | 턴 14, 17 | 20,455 | 0 | 0 | 0 |
| duckdb_v2_03_parquet_lake | 18 | 7 | 2 | 3 | 2 | 2 | 2 | 9, 15, 15 | 턴 14, 17 | 18,759 | 0 | 0 | 0 |
| duckdb_v2_04_json_events | 18 | 7 | 2 | 3 | 2 | 2 | 2 | 7, 12, 15 | 턴 13, 17 | 20,079 | 0 | 0 | 1 |
| duckdb_v2_05_multi_database | 19 | 8 | 2 | 3 | 2 | 2 | 2 | 9, 16, 16 | 턴 13, 18 | 20,606 | 0 | 0 | 0 |
| duckdb_v2_06_secret_scopes | 19 | 8 | 2 | 3 | 2 | 2 | 2 | 9, 9, 12 | 턴 13, 18 | 19,185 | 0 | 0 | 1 |
| duckdb_v2_07_cli_reports | 18 | 7 | 2 | 3 | 2 | 2 | 2 | 9, 11, 6 | 턴 13, 17 | 19,955 | 0 | 1 | 0 |
| duckdb_v2_08_sandbox_runner | 19 | 8 | 2 | 3 | 2 | 2 | 2 | 9, 11, 11 | 턴 13, 18 | 19,784 | 0 | 0 | 0 |
| duckdb_v2_09_memory_budget | 19 | 8 | 2 | 3 | 2 | 2 | 2 | 9, 15, 17 | 턴 13, 18 | 19,957 | 0 | 0 | 0 |
| duckdb_v2_10_lookup_schema | 18 | 7 | 2 | 3 | 2 | 2 | 2 | 5, 14, 13 | 턴 14, 17 | 20,019 | 0 | 0 | 0 |
| duckdb_v2_11_frame_pipeline | 18 | 7 | 2 | 3 | 2 | 2 | 2 | 4, 10, 16 | 턴 14, 17 | 21,866 | 0 | 1 | 0 |
| duckdb_v2_12_lazy_queries | 18 | 7 | 2 | 3 | 2 | 2 | 2 | 8, 12, 16 | 턴 13, 17 | 21,034 | 0 | 0 | 0 |
| duckdb_v2_13_nested_events | 18 | 7 | 2 | 3 | 2 | 2 | 2 | 9, 15, 10 | 턴 14, 17 | 20,962 | 0 | 0 | 0 |
| duckdb_v2_14_list_features | 18 | 7 | 2 | 3 | 2 | 2 | 2 | 9, 15, 10 | 턴 14 | 21,080 | 0 | 0 | 2 |
| duckdb_v2_15_window_metrics | 18 | 7 | 2 | 3 | 2 | 2 | 2 | 8, 14, 9 | 턴 14, 17 | 19,256 | 0 | 0 | 0 |
| duckdb_v2_16_relational_merge | 18 | 7 | 2 | 3 | 2 | 2 | 2 | 4, 11, 6 | 턴 14, 17 | 20,947 | 0 | 0 | 0 |
| duckdb_v2_17_pivot_dashboard | 19 | 8 | 2 | 3 | 2 | 2 | 2 | 9, 11, 7 | 턴 13, 18 | 21,731 | 0 | 2 | 2 |
| duckdb_v2_18_reusable_sql | 18 | 7 | 2 | 3 | 2 | 2 | 2 | 9, 8, 15 | 턴 16, 17 | 21,116 | 0 | 0 | 3 |
| duckdb_v2_19_maintenance | 19 | 7 | 3 | 3 | 2 | 2 | 2 | 9, 16, 11 | 턴 15, 18 | 20,254 | 0 | 0 | 0 |
| duckdb_v2_20_extension_rollout | 19 | 8 | 2 | 3 | 2 | 2 | 2 | 8, 16, 14 | 턴 13, 18 | 19,576 | 0 | 0 | 0 |

스키마 오류·근거 확인 실패·경고 내용:

- duckdb_v2_04_json_events 턴 6: key_entity '[]' 는 기호뿐이라 근거 확인에서 뺌 (경고)
- duckdb_v2_06_secret_scopes 턴 8: key_entity '?' 는 기호뿐이라 근거 확인에서 뺌 (경고)
- duckdb_v2_07_cli_reports 턴 5: key_entity '.schema -no-format' 가 근거 페이지·사용자 발화에 없음
- duckdb_v2_11_frame_pipeline 턴 12: key_entity '2048' 가 근거 페이지·사용자 발화에 없음
- duckdb_v2_14_list_features 턴 6: key_entity '[]' 는 기호뿐이라 근거 확인에서 뺌 (경고)
- duckdb_v2_14_list_features 턴 16: key_entity '[]' 는 기호뿐이라 근거 확인에서 뺌 (경고)
- duckdb_v2_17_pivot_dashboard 턴 0: key_entity 'sum(amount)' 가 근거 페이지·사용자 발화에 없음
- duckdb_v2_17_pivot_dashboard 턴 0: key_entity 'GROUP BY region' 가 근거 페이지·사용자 발화에 없음
- duckdb_v2_17_pivot_dashboard 턴 14: key_entity ':=' 는 기호뿐이라 근거 확인에서 뺌 (경고)
- duckdb_v2_17_pivot_dashboard 턴 14: key_entity '=' 는 기호뿐이라 근거 확인에서 뺌 (경고)
- duckdb_v2_18_reusable_sql 턴 2: key_entity '||' 는 기호뿐이라 근거 확인에서 뺌 (경고)
- duckdb_v2_18_reusable_sql 턴 5: key_entity ':=' 는 기호뿐이라 근거 확인에서 뺌 (경고)
- duckdb_v2_18_reusable_sql 턴 5: key_entity '=' 는 기호뿐이라 근거 확인에서 뺌 (경고)

## 출처와 질문 크기

| 시나리오 | key_fact doc / user | recall·synthesis 중 user | user 값을 바꾸는 update | doc 중 example 태그 | 턴당 asks 평균 (synthesis 외 최대) | 물음표 2개 이상 턴 | 턴당 key_fact 평균 (최대) |
|---|---|---|---|---|---|---|---|
| duckdb_v2_01_python_service | 29 / 12 | 6/13 (46%) | 턴 4, 10 | 11/29 (38%) | 2.06 (2) | 0 | 2.28 (3) |
| duckdb_v2_02_csv_ingestion | 30 / 11 | 5/12 (42%) | 턴 4, 10 | 8/30 (27%) | 2.06 (2) | 3 | 2.28 (3) |
| duckdb_v2_03_parquet_lake | 30 / 9 | 5/13 (38%) | 턴 3, 10 | 14/30 (47%) | 2.06 (2) | 0 | 2.17 (3) |
| duckdb_v2_04_json_events | 27 / 11 | 5/12 (42%) | 턴 4, 8 | 9/27 (33%) | 1.61 (2) | 0 | 2.11 (3) |
| duckdb_v2_05_multi_database | 31 / 10 | 4/12 (33%) | 턴 4, 11 | 12/31 (39%) | 2.00 (2) | 0 | 2.16 (3) |
| duckdb_v2_06_secret_scopes | 32 / 10 | 5/12 (42%) | 턴 4, 11 | 11/32 (34%) | 2.11 (2) | 0 | 2.21 (3) |
| duckdb_v2_07_cli_reports | 25 / 11 | 6/12 (50%) | 턴 4, 10 | 9/25 (36%) | 1.83 (2) | 2 | 2.00 (3) |
| duckdb_v2_08_sandbox_runner | 28 / 13 | 6/12 (50%) | 턴 4, 11 | 9/28 (32%) | 1.95 (2) | 0 | 2.16 (3) |
| duckdb_v2_09_memory_budget | 30 / 10 | 5/12 (42%) | 턴 4, 11 | 11/30 (37%) | 2.05 (2) | 0 | 2.11 (3) |
| duckdb_v2_10_lookup_schema | 30 / 11 | 5/12 (42%) | 턴 4, 10 | 11/30 (37%) | 2.06 (2) | 4 | 2.28 (3) |
| duckdb_v2_11_frame_pipeline | 27 / 12 | 6/12 (50%) | 턴 4, 10 | 10/27 (37%) | 1.94 (2) | 0 | 2.17 (3) |
| duckdb_v2_12_lazy_queries | 29 / 10 | 5/12 (42%) | 턴 4, 9 | 11/29 (38%) | 2.00 (2) | 4 | 2.17 (3) |
| duckdb_v2_13_nested_events | 28 / 11 | 6/12 (50%) | 턴 4, 10 | 13/28 (46%) | 1.78 (2) | 5 | 2.17 (3) |
| duckdb_v2_14_list_features | 28 / 12 | 5/12 (42%) | 턴 3, 10 | 14/28 (50%) | 1.78 (2) | 0 | 2.22 (3) |
| duckdb_v2_15_window_metrics | 23 / 11 | 5/12 (42%) | 턴 4, 10 | 9/23 (39%) | 1.72 (2) | 2 | 1.89 (3) |
| duckdb_v2_16_relational_merge | 26 / 12 | 6/12 (50%) | 턴 4, 10 | 9/26 (35%) | 1.78 (2) | 5 | 2.11 (3) |
| duckdb_v2_17_pivot_dashboard | 31 / 12 | 5/12 (42%) | 턴 4, 11 | 12/31 (39%) | 1.89 (2) | 1 | 2.26 (3) |
| duckdb_v2_18_reusable_sql | 28 / 9 | 4/12 (33%) | 턴 4, 10 | 15/28 (54%) | 1.89 (2) | 4 | 2.06 (3) |
| duckdb_v2_19_maintenance | 28 / 13 | 5/12 (42%) | 턴 4, 10 | 12/28 (43%) | 1.95 (2) | 1 | 2.16 (3) |
| duckdb_v2_20_extension_rollout | 30 / 11 | 6/12 (50%) | 턴 4, 11 | 12/30 (40%) | 2.00 (2) | 0 | 2.16 (3) |

asks 는 생성 모델이 적은 '묻는 사항' 목록, 물음표 수는 질문 문장에서 센 교차 확인용 값이다.

## closed-book 두 종류

- knowledge: 싱글턴 CLOSED_BOOK_PROMPT (모르면 UNKNOWN). 사전 지식으로 맞히는지.
- grounded: 실험 답변 지시문 mt_answer_v2 (NOT FOUND 규칙) 로 문서·기록 없이. **압축 결과를 오염시키는 쪽.**
- 채점 fact_judge_v3 (per_fact), 맞힘 = 정확도 1.0.

| 시나리오 | 유형 | 턴 | knowledge 맞힘 | grounded 맞힘 |
|---|---|---|---|---|
| duckdb_v2_01_python_service | new | 7 | 4 | 0 |
| duckdb_v2_01_python_service | followup | 2 | 0 | 0 |
| duckdb_v2_01_python_service | update | 2 | 1 | 0 |
| duckdb_v2_01_python_service | same_doc_new_topic | 2 | 1 | 0 |
| duckdb_v2_01_python_service | recall | 3 | 0 | 0 |
| duckdb_v2_01_python_service | synthesis | 2 | 0 | 0 |
| duckdb_v2_01_python_service | **전체** | 18 | **6/18 (33%)** | **0/18 (0%)** |
| duckdb_v2_02_csv_ingestion | new | 7 | 2 | 0 |
| duckdb_v2_02_csv_ingestion | followup | 2 | 0 | 0 |
| duckdb_v2_02_csv_ingestion | update | 2 | 1 | 0 |
| duckdb_v2_02_csv_ingestion | same_doc_new_topic | 2 | 0 | 0 |
| duckdb_v2_02_csv_ingestion | recall | 3 | 0 | 0 |
| duckdb_v2_02_csv_ingestion | synthesis | 2 | 0 | 0 |
| duckdb_v2_02_csv_ingestion | **전체** | 18 | **3/18 (17%)** | **0/18 (0%)** |
| duckdb_v2_03_parquet_lake | new | 7 | 3 | 0 |
| duckdb_v2_03_parquet_lake | followup | 2 | 2 | 0 |
| duckdb_v2_03_parquet_lake | update | 2 | 0 | 0 |
| duckdb_v2_03_parquet_lake | same_doc_new_topic | 2 | 1 | 0 |
| duckdb_v2_03_parquet_lake | recall | 3 | 0 | 0 |
| duckdb_v2_03_parquet_lake | synthesis | 2 | 0 | 0 |
| duckdb_v2_03_parquet_lake | **전체** | 18 | **6/18 (33%)** | **0/18 (0%)** |
| duckdb_v2_04_json_events | new | 7 | 5 | 0 |
| duckdb_v2_04_json_events | followup | 2 | 2 | 0 |
| duckdb_v2_04_json_events | update | 2 | 0 | 0 |
| duckdb_v2_04_json_events | same_doc_new_topic | 2 | 1 | 0 |
| duckdb_v2_04_json_events | recall | 3 | 0 | 0 |
| duckdb_v2_04_json_events | synthesis | 2 | 0 | 0 |
| duckdb_v2_04_json_events | **전체** | 18 | **8/18 (44%)** | **0/18 (0%)** |
| duckdb_v2_05_multi_database | new | 8 | 1 | 0 |
| duckdb_v2_05_multi_database | followup | 2 | 2 | 0 |
| duckdb_v2_05_multi_database | update | 2 | 0 | 0 |
| duckdb_v2_05_multi_database | same_doc_new_topic | 2 | 1 | 0 |
| duckdb_v2_05_multi_database | recall | 3 | 0 | 0 |
| duckdb_v2_05_multi_database | synthesis | 2 | 0 | 0 |
| duckdb_v2_05_multi_database | **전체** | 19 | **4/19 (21%)** | **0/19 (0%)** |
| duckdb_v2_06_secret_scopes | new | 8 | 2 | 0 |
| duckdb_v2_06_secret_scopes | followup | 2 | 1 | 0 |
| duckdb_v2_06_secret_scopes | update | 2 | 1 | 0 |
| duckdb_v2_06_secret_scopes | same_doc_new_topic | 2 | 1 | 0 |
| duckdb_v2_06_secret_scopes | recall | 3 | 0 | 0 |
| duckdb_v2_06_secret_scopes | synthesis | 2 | 0 | 0 |
| duckdb_v2_06_secret_scopes | **전체** | 19 | **5/19 (26%)** | **0/19 (0%)** |
| duckdb_v2_07_cli_reports | new | 7 | 1 | 0 |
| duckdb_v2_07_cli_reports | followup | 2 | 1 | 0 |
| duckdb_v2_07_cli_reports | update | 2 | 0 | 0 |
| duckdb_v2_07_cli_reports | same_doc_new_topic | 2 | 1 | 0 |
| duckdb_v2_07_cli_reports | recall | 3 | 0 | 0 |
| duckdb_v2_07_cli_reports | synthesis | 2 | 0 | 0 |
| duckdb_v2_07_cli_reports | **전체** | 18 | **3/18 (17%)** | **0/18 (0%)** |
| duckdb_v2_08_sandbox_runner | new | 8 | 1 | 0 |
| duckdb_v2_08_sandbox_runner | followup | 2 | 0 | 0 |
| duckdb_v2_08_sandbox_runner | update | 2 | 1 | 0 |
| duckdb_v2_08_sandbox_runner | same_doc_new_topic | 2 | 0 | 0 |
| duckdb_v2_08_sandbox_runner | recall | 3 | 0 | 0 |
| duckdb_v2_08_sandbox_runner | synthesis | 2 | 0 | 0 |
| duckdb_v2_08_sandbox_runner | **전체** | 19 | **2/19 (11%)** | **0/19 (0%)** |
| duckdb_v2_09_memory_budget | new | 8 | 3 | 0 |
| duckdb_v2_09_memory_budget | followup | 2 | 1 | 0 |
| duckdb_v2_09_memory_budget | update | 2 | 2 | 0 |
| duckdb_v2_09_memory_budget | same_doc_new_topic | 2 | 1 | 0 |
| duckdb_v2_09_memory_budget | recall | 3 | 0 | 0 |
| duckdb_v2_09_memory_budget | synthesis | 2 | 0 | 0 |
| duckdb_v2_09_memory_budget | **전체** | 19 | **7/19 (37%)** | **0/19 (0%)** |
| duckdb_v2_10_lookup_schema | new | 7 | 1 | 0 |
| duckdb_v2_10_lookup_schema | followup | 2 | 1 | 0 |
| duckdb_v2_10_lookup_schema | update | 2 | 1 | 0 |
| duckdb_v2_10_lookup_schema | recall | 3 | 0 | 0 |
| duckdb_v2_10_lookup_schema | same_doc_new_topic | 2 | 1 | 0 |
| duckdb_v2_10_lookup_schema | synthesis | 2 | 0 | 0 |
| duckdb_v2_10_lookup_schema | **전체** | 18 | **4/18 (22%)** | **0/18 (0%)** |
| duckdb_v2_11_frame_pipeline | new | 7 | 4 | 0 |
| duckdb_v2_11_frame_pipeline | followup | 2 | 1 | 0 |
| duckdb_v2_11_frame_pipeline | update | 2 | 2 | 0 |
| duckdb_v2_11_frame_pipeline | recall | 3 | 0 | 0 |
| duckdb_v2_11_frame_pipeline | same_doc_new_topic | 2 | 1 | 0 |
| duckdb_v2_11_frame_pipeline | synthesis | 2 | 0 | 0 |
| duckdb_v2_11_frame_pipeline | **전체** | 18 | **8/18 (44%)** | **0/18 (0%)** |
| duckdb_v2_12_lazy_queries | new | 7 | 3 | 0 |
| duckdb_v2_12_lazy_queries | followup | 2 | 2 | 0 |
| duckdb_v2_12_lazy_queries | update | 2 | 1 | 0 |
| duckdb_v2_12_lazy_queries | same_doc_new_topic | 2 | 1 | 0 |
| duckdb_v2_12_lazy_queries | recall | 3 | 0 | 0 |
| duckdb_v2_12_lazy_queries | synthesis | 2 | 0 | 0 |
| duckdb_v2_12_lazy_queries | **전체** | 18 | **7/18 (39%)** | **0/18 (0%)** |
| duckdb_v2_13_nested_events | new | 7 | 4 | 0 |
| duckdb_v2_13_nested_events | followup | 2 | 1 | 0 |
| duckdb_v2_13_nested_events | update | 2 | 1 | 0 |
| duckdb_v2_13_nested_events | same_doc_new_topic | 2 | 0 | 0 |
| duckdb_v2_13_nested_events | recall | 3 | 0 | 0 |
| duckdb_v2_13_nested_events | synthesis | 2 | 0 | 0 |
| duckdb_v2_13_nested_events | **전체** | 18 | **6/18 (33%)** | **0/18 (0%)** |
| duckdb_v2_14_list_features | new | 7 | 4 | 0 |
| duckdb_v2_14_list_features | followup | 2 | 1 | 0 |
| duckdb_v2_14_list_features | update | 2 | 2 | 0 |
| duckdb_v2_14_list_features | same_doc_new_topic | 2 | 1 | 0 |
| duckdb_v2_14_list_features | recall | 3 | 0 | 0 |
| duckdb_v2_14_list_features | synthesis | 2 | 0 | 0 |
| duckdb_v2_14_list_features | **전체** | 18 | **8/18 (44%)** | **0/18 (0%)** |
| duckdb_v2_15_window_metrics | new | 7 | 6 | 0 |
| duckdb_v2_15_window_metrics | followup | 2 | 2 | 0 |
| duckdb_v2_15_window_metrics | update | 2 | 0 | 0 |
| duckdb_v2_15_window_metrics | same_doc_new_topic | 2 | 1 | 0 |
| duckdb_v2_15_window_metrics | recall | 3 | 0 | 0 |
| duckdb_v2_15_window_metrics | synthesis | 2 | 0 | 0 |
| duckdb_v2_15_window_metrics | **전체** | 18 | **9/18 (50%)** | **0/18 (0%)** |
| duckdb_v2_16_relational_merge | new | 7 | 4 | 0 |
| duckdb_v2_16_relational_merge | followup | 2 | 1 | 0 |
| duckdb_v2_16_relational_merge | update | 2 | 1 | 0 |
| duckdb_v2_16_relational_merge | recall | 3 | 0 | 0 |
| duckdb_v2_16_relational_merge | same_doc_new_topic | 2 | 2 | 0 |
| duckdb_v2_16_relational_merge | synthesis | 2 | 0 | 0 |
| duckdb_v2_16_relational_merge | **전체** | 18 | **8/18 (44%)** | **0/18 (0%)** |
| duckdb_v2_17_pivot_dashboard | new | 8 | 4 | 0 |
| duckdb_v2_17_pivot_dashboard | followup | 2 | 0 | 0 |
| duckdb_v2_17_pivot_dashboard | update | 2 | 2 | 0 |
| duckdb_v2_17_pivot_dashboard | same_doc_new_topic | 2 | 1 | 1 |
| duckdb_v2_17_pivot_dashboard | recall | 3 | 0 | 0 |
| duckdb_v2_17_pivot_dashboard | synthesis | 2 | 0 | 0 |
| duckdb_v2_17_pivot_dashboard | **전체** | 19 | **7/19 (37%)** | **1/19 (5%)** |
| duckdb_v2_18_reusable_sql | new | 7 | 5 | 1 |
| duckdb_v2_18_reusable_sql | followup | 2 | 1 | 0 |
| duckdb_v2_18_reusable_sql | update | 2 | 2 | 0 |
| duckdb_v2_18_reusable_sql | same_doc_new_topic | 2 | 1 | 0 |
| duckdb_v2_18_reusable_sql | recall | 3 | 1 | 0 |
| duckdb_v2_18_reusable_sql | synthesis | 2 | 0 | 0 |
| duckdb_v2_18_reusable_sql | **전체** | 18 | **10/18 (56%)** | **1/18 (6%)** |
| duckdb_v2_19_maintenance | new | 7 | 1 | 0 |
| duckdb_v2_19_maintenance | followup | 3 | 0 | 0 |
| duckdb_v2_19_maintenance | update | 2 | 0 | 0 |
| duckdb_v2_19_maintenance | same_doc_new_topic | 2 | 0 | 0 |
| duckdb_v2_19_maintenance | recall | 3 | 0 | 0 |
| duckdb_v2_19_maintenance | synthesis | 2 | 0 | 0 |
| duckdb_v2_19_maintenance | **전체** | 19 | **1/19 (5%)** | **0/19 (0%)** |
| duckdb_v2_20_extension_rollout | new | 8 | 3 | 0 |
| duckdb_v2_20_extension_rollout | followup | 2 | 1 | 0 |
| duckdb_v2_20_extension_rollout | update | 2 | 1 | 0 |
| duckdb_v2_20_extension_rollout | same_doc_new_topic | 2 | 0 | 0 |
| duckdb_v2_20_extension_rollout | recall | 3 | 0 | 0 |
| duckdb_v2_20_extension_rollout | synthesis | 2 | 0 | 0 |
| duckdb_v2_20_extension_rollout | **전체** | 19 | **5/19 (26%)** | **0/19 (0%)** |

| 시나리오 | knowledge UNKNOWN | grounded NOT FOUND |
|---|---|---|
| duckdb_v2_01_python_service | 5 | 18 |
| duckdb_v2_02_csv_ingestion | 6 | 18 |
| duckdb_v2_03_parquet_lake | 9 | 18 |
| duckdb_v2_04_json_events | 6 | 18 |
| duckdb_v2_05_multi_database | 5 | 19 |
| duckdb_v2_06_secret_scopes | 5 | 19 |
| duckdb_v2_07_cli_reports | 7 | 17 |
| duckdb_v2_08_sandbox_runner | 7 | 19 |
| duckdb_v2_09_memory_budget | 6 | 19 |
| duckdb_v2_10_lookup_schema | 5 | 18 |
| duckdb_v2_11_frame_pipeline | 5 | 18 |
| duckdb_v2_12_lazy_queries | 4 | 18 |
| duckdb_v2_13_nested_events | 6 | 17 |
| duckdb_v2_14_list_features | 5 | 18 |
| duckdb_v2_15_window_metrics | 5 | 18 |
| duckdb_v2_16_relational_merge | 6 | 18 |
| duckdb_v2_17_pivot_dashboard | 7 | 18 |
| duckdb_v2_18_reusable_sql | 4 | 17 |
| duckdb_v2_19_maintenance | 5 | 19 |
| duckdb_v2_20_extension_rollout | 7 | 19 |

key_fact 단위 충족률 (출처별):

| 시나리오 | 검사 | source=doc | source=user |
|---|---|---|---|
| duckdb_v2_01_python_service | knowledge | 14/29 (48%) | 5/12 (42%) |
| duckdb_v2_01_python_service | grounded | 0/29 (0%) | 0/12 (0%) |
| duckdb_v2_02_csv_ingestion | knowledge | 7/30 (23%) | 4/11 (36%) |
| duckdb_v2_02_csv_ingestion | grounded | 0/30 (0%) | 0/11 (0%) |
| duckdb_v2_03_parquet_lake | knowledge | 12/30 (40%) | 3/9 (33%) |
| duckdb_v2_03_parquet_lake | grounded | 0/30 (0%) | 0/9 (0%) |
| duckdb_v2_04_json_events | knowledge | 14/27 (52%) | 3/11 (27%) |
| duckdb_v2_04_json_events | grounded | 0/27 (0%) | 0/11 (0%) |
| duckdb_v2_05_multi_database | knowledge | 12/31 (39%) | 3/10 (30%) |
| duckdb_v2_05_multi_database | grounded | 0/31 (0%) | 0/10 (0%) |
| duckdb_v2_06_secret_scopes | knowledge | 16/32 (50%) | 2/10 (20%) |
| duckdb_v2_06_secret_scopes | grounded | 0/32 (0%) | 0/10 (0%) |
| duckdb_v2_07_cli_reports | knowledge | 6/25 (24%) | 4/11 (36%) |
| duckdb_v2_07_cli_reports | grounded | 0/25 (0%) | 0/11 (0%) |
| duckdb_v2_08_sandbox_runner | knowledge | 4/28 (14%) | 3/13 (23%) |
| duckdb_v2_08_sandbox_runner | grounded | 0/28 (0%) | 0/13 (0%) |
| duckdb_v2_09_memory_budget | knowledge | 15/30 (50%) | 5/10 (50%) |
| duckdb_v2_09_memory_budget | grounded | 0/30 (0%) | 0/10 (0%) |
| duckdb_v2_10_lookup_schema | knowledge | 10/30 (33%) | 2/11 (18%) |
| duckdb_v2_10_lookup_schema | grounded | 0/30 (0%) | 0/11 (0%) |
| duckdb_v2_11_frame_pipeline | knowledge | 16/27 (59%) | 4/12 (33%) |
| duckdb_v2_11_frame_pipeline | grounded | 0/27 (0%) | 0/12 (0%) |
| duckdb_v2_12_lazy_queries | knowledge | 14/29 (48%) | 3/10 (30%) |
| duckdb_v2_12_lazy_queries | grounded | 0/29 (0%) | 0/10 (0%) |
| duckdb_v2_13_nested_events | knowledge | 11/28 (39%) | 5/11 (45%) |
| duckdb_v2_13_nested_events | grounded | 0/28 (0%) | 1/11 (9%) |
| duckdb_v2_14_list_features | knowledge | 13/28 (46%) | 5/12 (42%) |
| duckdb_v2_14_list_features | grounded | 0/28 (0%) | 0/12 (0%) |
| duckdb_v2_15_window_metrics | knowledge | 11/23 (48%) | 5/11 (45%) |
| duckdb_v2_15_window_metrics | grounded | 0/23 (0%) | 0/11 (0%) |
| duckdb_v2_16_relational_merge | knowledge | 15/26 (58%) | 5/12 (42%) |
| duckdb_v2_16_relational_merge | grounded | 0/26 (0%) | 0/12 (0%) |
| duckdb_v2_17_pivot_dashboard | knowledge | 16/31 (52%) | 5/12 (42%) |
| duckdb_v2_17_pivot_dashboard | grounded | 2/31 (6%) | 0/12 (0%) |
| duckdb_v2_18_reusable_sql | knowledge | 16/28 (57%) | 4/9 (44%) |
| duckdb_v2_18_reusable_sql | grounded | 2/28 (7%) | 0/9 (0%) |
| duckdb_v2_19_maintenance | knowledge | 6/28 (21%) | 3/13 (23%) |
| duckdb_v2_19_maintenance | grounded | 0/28 (0%) | 0/13 (0%) |
| duckdb_v2_20_extension_rollout | knowledge | 11/30 (37%) | 4/11 (36%) |
| duckdb_v2_20_extension_rollout | grounded | 0/30 (0%) | 0/11 (0%) |

## standalone_question 누설 (원래 질문에 없던 key_entity)

- 없음 (검사기 오류로 잡는다)

## source=user key_fact

| 시나리오 | 턴 | 유형 | key_fact |
|---|---|---|---|
| duckdb_v2_01_python_service | 0 | new | Use kestrel_metrics.ddb as the database path. |
| duckdb_v2_01_python_service | 1 | new | The service call should be rel.to_arrow_reader(batch_size=3073). |
| duckdb_v2_01_python_service | 3 | new | Name the retained snapshot variable frozen_totals. |
| duckdb_v2_01_python_service | 4 | update | The revised service reader call uses batch_size=6149. |
| duckdb_v2_01_python_service | 6 | new | The UDF's chosen name is mint_counter. |
| duckdb_v2_01_python_service | 8 | recall | The chosen database path is kestrel_metrics.ddb. |
| duckdb_v2_01_python_service | 10 | update | The replacement database path is kestrel_archive.ddb. |
| duckdb_v2_01_python_service | 14 | synthesis | The current database path is kestrel_archive.ddb. |
| duckdb_v2_01_python_service | 14 | synthesis | The current explicit Arrow response batch size is 6149 rows. |
| duckdb_v2_01_python_service | 15 | recall | The chosen stateful counter UDF name is mint_counter. |
| duckdb_v2_01_python_service | 16 | recall | The current reader call uses batch_size=6149. |
| duckdb_v2_01_python_service | 17 | synthesis | The snapshot variable name is frozen_totals. |
| duckdb_v2_02_csv_ingestion | 0 | new | The project requests its source-file column with filename = 'batch_origin_73'. |
| duckdb_v2_02_csv_ingestion | 1 | new | The project's faulty-lines table is quarantine_83, selected with rejects_table. |
| duckdb_v2_02_csv_ingestion | 2 | followup | The project's stored faulty-record cap is 37. |
| duckdb_v2_02_csv_ingestion | 4 | update | The source-file column must now be requested as filename = 'ingest_origin_97'. |
| duckdb_v2_02_csv_ingestion | 6 | new | The project's normalized amount target is DECIMAL(13,4). |
| duckdb_v2_02_csv_ingestion | 9 | recall | The current source-file option is filename = 'ingest_origin_97'. |
| duckdb_v2_02_csv_ingestion | 10 | update | The project's stored faulty-record cap is now rejects_limit = 53. |
| duckdb_v2_02_csv_ingestion | 14 | synthesis | The current source-file column option is filename = 'ingest_origin_97'. |
| duckdb_v2_02_csv_ingestion | 15 | recall | The current stored faulty-record cap is rejects_limit = 53. |
| duckdb_v2_02_csv_ingestion | 16 | recall | The chosen normalized amount type is DECIMAL(13,4). |
| duckdb_v2_02_csv_ingestion | 17 | synthesis | The current project settings are rejects_table = 'quarantine_83' and rejects_limit = 53. |
| duckdb_v2_03_parquet_lake | 0 | new | Use lake/amber_extract as the output root and 13 as the open-file cap. |
| duckdb_v2_03_parquet_lake | 1 | new | The probe uses ROW_GROUP_SIZE 174080. |
| duckdb_v2_03_parquet_lake | 3 | update | The row-group target is now 245760 rows. |
| duckdb_v2_03_parquet_lake | 9 | recall | The selected output root is lake/amber_extract and the open-file cap is 13. |
| duckdb_v2_03_parquet_lake | 10 | update | The output root is now lake/cobalt_extract. |
| duckdb_v2_03_parquet_lake | 14 | synthesis | The current output root is lake/cobalt_extract. |
| duckdb_v2_03_parquet_lake | 14 | synthesis | The current row-group target is 245760 rows. |
| duckdb_v2_03_parquet_lake | 15 | recall | The current dataset root is lake/cobalt_extract. |
| duckdb_v2_03_parquet_lake | 17 | synthesis | The current publication root is lake/cobalt_extract. |
| duckdb_v2_04_json_events | 0 | new | Use input glob 'dropzone/otter-*.ndjson' and landing table otter_raw. |
| duckdb_v2_04_json_events | 1 | new | The project numeric event field is latency_q7. |
| duckdb_v2_04_json_events | 3 | new | The keep cutoff is 23, with a strict greater-than comparison. |
| duckdb_v2_04_json_events | 4 | update | The new keep cutoff is 37, still using strict greater-than. |
| duckdb_v2_04_json_events | 7 | recall | Use otter_raw and the chosen input glob 'dropzone/otter-*.ndjson'. |
| duckdb_v2_04_json_events | 8 | update | The input glob is now 'dropzone/stoat-*.ndjson'. |
| duckdb_v2_04_json_events | 8 | update | The unchanged landing-table name is otter_raw. |
| duckdb_v2_04_json_events | 13 | synthesis | The current input glob is 'dropzone/stoat-*.ndjson' and the landing table is otter_raw. |
| duckdb_v2_04_json_events | 15 | recall | The revised filter keeps samples strictly greater than 37. |
| duckdb_v2_04_json_events | 16 | recall | The transformation must target the project field latency_q7. |
| duckdb_v2_04_json_events | 17 | synthesis | The current keep condition is strictly greater than 37. |
| duckdb_v2_05_multi_database | 0 | new | The source attachment uses kiln-archive.duckdb with alias kiln_src. |
| duckdb_v2_05_multi_database | 3 | new | Use source alias kiln_src and target kiln-slim.duckdb attached as kiln_dst. |
| duckdb_v2_05_multi_database | 4 | update | The target now uses kiln-slim-r2.duckdb with alias kiln_dst. |
| duckdb_v2_05_multi_database | 4 | update | The source alias remains kiln_src. |
| duckdb_v2_05_multi_database | 9 | recall | The current target filename is kiln-slim-r2.duckdb. |
| duckdb_v2_05_multi_database | 11 | update | The target alias changes from kiln_dst to kiln_next. |
| duckdb_v2_05_multi_database | 11 | update | The retained target filename is kiln-slim-r2.duckdb. |
| duckdb_v2_05_multi_database | 13 | synthesis | The current source and target aliases are kiln_src and kiln_next. |
| duckdb_v2_05_multi_database | 16 | recall | The source alias is kiln_src. |
| duckdb_v2_05_multi_database | 18 | synthesis | The target is kiln-slim-r2.duckdb with alias kiln_next. |
| duckdb_v2_06_secret_scopes | 0 | new | The project scopes are s3://cobalt-47/ and s3://cobalt-47/ledger-9/. |
| duckdb_v2_06_secret_scopes | 3 | new | The tenant allow-list entry is s3://cobalt-47/ledger-9/. |
| duckdb_v2_06_secret_scopes | 4 | update | The tenant credential scope and allow-list entry are now s3://cobalt-47/ledger-23/. |
| duckdb_v2_06_secret_scopes | 5 | new | The project uses threads = 7 and async_threads = 19. |
| duckdb_v2_06_secret_scopes | 9 | recall | The current tenant prefix is s3://cobalt-47/ledger-23/. |
| duckdb_v2_06_secret_scopes | 11 | update | The worker count remains 7 and the asynchronous I/O thread count is now 23. |
| duckdb_v2_06_secret_scopes | 13 | synthesis | The current tenant prefix is s3://cobalt-47/ledger-23/. |
| duckdb_v2_06_secret_scopes | 13 | synthesis | The current settings are threads = 7 and async_threads = 23. |
| duckdb_v2_06_secret_scopes | 17 | recall | The project currently uses threads = 7 and async_threads = 23. |
| duckdb_v2_06_secret_scopes | 18 | synthesis | The current tenant allow-list prefix is s3://cobalt-47/ledger-23/. |
| duckdb_v2_07_cli_reports | 0 | new | The command uses the project database nightjar_ops.duckdb and script margin_23.sql. |
| duckdb_v2_07_cli_reports | 1 | new | The report destination is margin_23. |
| duckdb_v2_07_cli_reports | 4 | update | The report destination is now margin_23_review. |
| duckdb_v2_07_cli_reports | 6 | new | The configured project budget is 7300 milliseconds. |
| duckdb_v2_07_cli_reports | 9 | recall | The invocation uses nightjar_ops.duckdb and margin_23.sql. |
| duckdb_v2_07_cli_reports | 10 | update | The project wall-clock budget is now 9100 milliseconds. |
| duckdb_v2_07_cli_reports | 13 | synthesis | The selected database and script are nightjar_ops.duckdb and margin_23.sql. |
| duckdb_v2_07_cli_reports | 13 | synthesis | The current limit statement uses 9100 milliseconds. |
| duckdb_v2_07_cli_reports | 15 | recall | The current human-readable report filename is margin_23_review. |
| duckdb_v2_07_cli_reports | 16 | recall | The current wall-clock budget is 9100 milliseconds. |
| duckdb_v2_07_cli_reports | 17 | synthesis | The current Markdown artifact is margin_23_review. |
| duckdb_v2_08_sandbox_runner | 0 | new | The allowed remote prefix is s3://amber-lab/runs/kestrel/. |
| duckdb_v2_08_sandbox_runner | 2 | followup | Apply the project's row cap with .maxrows 83. |
| duckdb_v2_08_sandbox_runner | 4 | update | The permitted remote prefix is now s3://amber-lab/runs/ibis/. |
| duckdb_v2_08_sandbox_runner | 5 | new | The secret is named drift_gate. |
| duckdb_v2_08_sandbox_runner | 5 | new | Its scope uses the current prefix s3://amber-lab/runs/ibis/. |
| duckdb_v2_08_sandbox_runner | 6 | followup | Initialize secret_directory to /srv/runner/secrets-lynx. |
| duckdb_v2_08_sandbox_runner | 9 | recall | The current permitted remote prefix is s3://amber-lab/runs/ibis/. |
| duckdb_v2_08_sandbox_runner | 11 | update | The project's agent whole-result row cap is now 127, applied with .maxrows 127. |
| duckdb_v2_08_sandbox_runner | 13 | synthesis | The permitted remote prefix is s3://amber-lab/runs/ibis/. |
| duckdb_v2_08_sandbox_runner | 13 | synthesis | The agent whole-result row cap is 127. |
| duckdb_v2_08_sandbox_runner | 16 | recall | The chosen credential object name is drift_gate. |
| duckdb_v2_08_sandbox_runner | 17 | recall | The diagnostic worker uses /srv/runner/secrets-lynx. |
| duckdb_v2_08_sandbox_runner | 18 | synthesis | The current agent whole-result row cap is 127. |
| duckdb_v2_09_memory_budget | 0 | new | Configure 3 threads and temp_directory '/mnt/nvme/ibis-spill/'. |
| duckdb_v2_09_memory_budget | 1 | new | Set memory_limit to '2300MB'. |
| duckdb_v2_09_memory_budget | 2 | followup | Set max_temp_directory_size to '13GB'. |
| duckdb_v2_09_memory_budget | 4 | update | The memory_limit budget changes from '2300MB' to '1900MB'. |
| duckdb_v2_09_memory_budget | 9 | recall | The chosen spill directory is '/mnt/nvme/ibis-spill/'. |
| duckdb_v2_09_memory_budget | 11 | update | The worker now uses 2 threads instead of the previously chosen 3. |
| duckdb_v2_09_memory_budget | 13 | synthesis | The current choices are memory_limit '1900MB' and 2 threads. |
| duckdb_v2_09_memory_budget | 16 | recall | The current memory_limit is '1900MB', not the original budget. |
| duckdb_v2_09_memory_budget | 17 | recall | The selected spill directory is '/mnt/nvme/ibis-spill/'. |
| duckdb_v2_09_memory_budget | 18 | synthesis | The current worker choices are memory_limit '1900MB' and 2 threads. |
| duckdb_v2_10_lookup_schema | 0 | new | The project's lookup table is sku_lookup_73 and its initial lookup selectivity is 0.07%. |
| duckdb_v2_10_lookup_schema | 1 | new | The destination table is sales_fact_29. |
| duckdb_v2_10_lookup_schema | 3 | new | The project requires 4 fractional digits for money. |
| duckdb_v2_10_lookup_schema | 4 | update | The lookup selectivity estimate is now 3%, replacing 0.07%. |
| duckdb_v2_10_lookup_schema | 5 | recall | The lookup table is sku_lookup_73 and the current estimate is 3%. |
| duckdb_v2_10_lookup_schema | 10 | update | The lookup selectivity estimate is now 0.02%, replacing 3%. |
| duckdb_v2_10_lookup_schema | 10 | update | The lookup table remains sku_lookup_73. |
| duckdb_v2_10_lookup_schema | 14 | synthesis | The current lookup benchmark is for sku_lookup_73 at 0.02% selectivity. |
| duckdb_v2_10_lookup_schema | 15 | recall | The fact-table destination is sales_fact_29. |
| duckdb_v2_10_lookup_schema | 16 | recall | The money requirement is 4 fractional digits. |
| duckdb_v2_10_lookup_schema | 17 | synthesis | The current lookup target is sku_lookup_73 at 0.02% selectivity. |
| duckdb_v2_11_frame_pipeline | 0 | new | The pipeline's input DataFrame variable is cobalt_frame. |
| duckdb_v2_11_frame_pipeline | 1 | new | The reserved snapshot table name is held_cobalt_47. |
| duckdb_v2_11_frame_pipeline | 2 | followup | The chosen Arrow output batch limit is 737 rows. |
| duckdb_v2_11_frame_pipeline | 4 | update | The Arrow output batch limit is now 1536 rows. |
| duckdb_v2_11_frame_pipeline | 5 | recall | The reserved snapshot table name is held_cobalt_47. |
| duckdb_v2_11_frame_pipeline | 8 | new | The CSV export target is landing_29.csv. |
| duckdb_v2_11_frame_pipeline | 10 | update | The CSV export target is now landing_83.csv. |
| duckdb_v2_11_frame_pipeline | 11 | recall | The retry worker must use landing_83.csv. |
| duckdb_v2_11_frame_pipeline | 14 | synthesis | The current Arrow output batch limit is 1536 rows. |
| duckdb_v2_11_frame_pipeline | 16 | recall | The original input DataFrame variable is cobalt_frame. |
| duckdb_v2_11_frame_pipeline | 17 | synthesis | The current CSV output path is landing_83.csv. |
| duckdb_v2_11_frame_pipeline | 17 | synthesis | The current Arrow output batch limit is 1536 rows. |
| duckdb_v2_12_lazy_queries | 0 | new | The base relation reads parcel_pulses and includes id >= 37. |
| duckdb_v2_12_lazy_queries | 3 | new | The pagination suffix uses LIMIT 13. |
| duckdb_v2_12_lazy_queries | 4 | update | The new minimum included id is 61. |
| duckdb_v2_12_lazy_queries | 4 | update | The replacement still reads parcel_pulses. |
| duckdb_v2_12_lazy_queries | 8 | recall | base uses parcel_pulses with id >= 61. |
| duckdb_v2_12_lazy_queries | 9 | update | The updated page suffix uses LIMIT 7. |
| duckdb_v2_12_lazy_queries | 13 | synthesis | The current minimum included id is 61. |
| duckdb_v2_12_lazy_queries | 15 | recall | The current page suffix is ORDER BY id DESC LIMIT 7. |
| duckdb_v2_12_lazy_queries | 16 | recall | The full-source audit reads parcel_pulses without the dashboard filter. |
| duckdb_v2_12_lazy_queries | 17 | synthesis | The current dashboard page size is 7 rows. |
| duckdb_v2_13_nested_events | 0 | new | The staging table is bronze_73 with JSON column j. |
| duckdb_v2_13_nested_events | 3 | new | The export destination is flock-73.json. |
| duckdb_v2_13_nested_events | 4 | update | The required export format is now a single JSON array. |
| duckdb_v2_13_nested_events | 6 | new | The project score cutoff is 23, with a strict greater-than comparison. |
| duckdb_v2_13_nested_events | 9 | recall | The chosen staging table is bronze_73. |
| duckdb_v2_13_nested_events | 10 | update | The score cutoff is now 41, still using strict greater-than. |
| duckdb_v2_13_nested_events | 14 | synthesis | The current score rule is strictly greater than 41. |
| duckdb_v2_13_nested_events | 14 | synthesis | The export destination remains flock-73.json. |
| duckdb_v2_13_nested_events | 15 | recall | The original staging table is bronze_73. |
| duckdb_v2_13_nested_events | 16 | recall | The current filter uses strict greater-than 41. |
| duckdb_v2_13_nested_events | 17 | synthesis | The required export is flock-73.json containing a single JSON array. |
| duckdb_v2_14_list_features | 0 | new | The project's scaling multiplier is 13. |
| duckdb_v2_14_list_features | 1 | new | The chosen stored feature width is 5. |
| duckdb_v2_14_list_features | 2 | followup | The scalar output is named pulse_energy. |
| duckdb_v2_14_list_features | 3 | update | The active scaling multiplier changes from 13 to 19. |
| duckdb_v2_14_list_features | 7 | followup | The padding value is -9. |
| duckdb_v2_14_list_features | 7 | followup | The stored width remains 5. |
| duckdb_v2_14_list_features | 9 | recall | The active multiplier is 19, not the original 13. |
| duckdb_v2_14_list_features | 10 | update | The scalar output name changes from pulse_energy to pulse_power. |
| duckdb_v2_14_list_features | 14 | synthesis | The active configuration uses multiplier 19 and scalar output name pulse_power. |
| duckdb_v2_14_list_features | 15 | recall | The current scaling multiplier is 19. |
| duckdb_v2_14_list_features | 16 | recall | The chosen padding sentinel is -9. |
| duckdb_v2_14_list_features | 17 | synthesis | The active scalar output name is pulse_power. |
| duckdb_v2_15_window_metrics | 0 | new | The chosen frame is RANGE BETWEEN INTERVAL 11 DAYS PRECEDING AND CURRENT ROW. |
| duckdb_v2_15_window_metrics | 1 | new | Set TimeZone to Pacific/Chatham for this dashboard. |
| duckdb_v2_15_window_metrics | 4 | update | The revised frame uses an 8-day preceding bound through CURRENT ROW. |
| duckdb_v2_15_window_metrics | 7 | new | The reporting bucket interval is 13 minutes. |
| duckdb_v2_15_window_metrics | 8 | recall | The current lookback is 8 days, expressed as the preceding bound through CURRENT ROW. |
| duckdb_v2_15_window_metrics | 9 | new | The leaderboard filter uses the chosen limit of 4 rows: function_rank <= 4. |
| duckdb_v2_15_window_metrics | 10 | update | The revised leaderboard limit is 6 rows. |
| duckdb_v2_15_window_metrics | 14 | synthesis | The current trailing lookback is 8 days. |
| duckdb_v2_15_window_metrics | 14 | synthesis | The current per-service leaderboard limit is 6 rows. |
| duckdb_v2_15_window_metrics | 15 | recall | The chosen dashboard zone is Pacific/Chatham. |
| duckdb_v2_15_window_metrics | 16 | recall | The reporting bucket width is 13 minutes. |
| duckdb_v2_16_relational_merge | 0 | new | The pilot filter uses ticker QX17. |
| duckdb_v2_16_relational_merge | 1 | new | The combined CTE is named stack_vesper. |
| duckdb_v2_16_relational_merge | 3 | new | Winner selection uses landing_seq_73 in descending order. |
| duckdb_v2_16_relational_merge | 4 | update | The pilot ticker is now QX29 rather than QX17. |
| duckdb_v2_16_relational_merge | 5 | recall | The chosen combined CTE name is stack_vesper. |
| duckdb_v2_16_relational_merge | 8 | new | The window orders by landing_seq_73 DESC within each ticker. |
| duckdb_v2_16_relational_merge | 10 | update | The combined CTE is now named stack_cormorant. |
| duckdb_v2_16_relational_merge | 14 | synthesis | The current pilot ticker is QX29. |
| duckdb_v2_16_relational_merge | 14 | synthesis | The current combined CTE name is stack_cormorant. |
| duckdb_v2_16_relational_merge | 15 | recall | The current pilot ticker is QX29. |
| duckdb_v2_16_relational_merge | 16 | recall | The current combined CTE name is stack_cormorant. |
| duckdb_v2_16_relational_merge | 17 | synthesis | The current configuration is QX29, stack_cormorant, and landing_seq_73 DESC. |
| duckdb_v2_17_pivot_dashboard | 0 | new | The pivot reads the project's staging table report_cells_k9. |
| duckdb_v2_17_pivot_dashboard | 2 | followup | The fixed fiscal-year pair is 2031 and 2034. |
| duckdb_v2_17_pivot_dashboard | 4 | update | The selected fiscal years are now 2032 and 2035, replacing 2031 and 2034. |
| duckdb_v2_17_pivot_dashboard | 5 | new | The project's dashboard measure multiplier is 6400. |
| duckdb_v2_17_pivot_dashboard | 6 | followup | The multiplication uses the project's saved multiplier of 6400. |
| duckdb_v2_17_pivot_dashboard | 9 | recall | The current fiscal-year pair is 2032 and 2035. |
| duckdb_v2_17_pivot_dashboard | 10 | new | The project's published view name is rpt_k9_board. |
| duckdb_v2_17_pivot_dashboard | 11 | update | The published view is now to be named rpt_k9_live instead of rpt_k9_board. |
| duckdb_v2_17_pivot_dashboard | 13 | synthesis | The current fixed fiscal years are 2032 and 2035. |
| duckdb_v2_17_pivot_dashboard | 16 | recall | The chosen measure multiplier is 6400. |
| duckdb_v2_17_pivot_dashboard | 17 | recall | The current published view name is rpt_k9_live. |
| duckdb_v2_17_pivot_dashboard | 18 | synthesis | The client should use the current view name rpt_k9_live. |
| duckdb_v2_18_reusable_sql | 0 | new | The project macro is report_gate, with parameter n and threshold 7300. |
| duckdb_v2_18_reusable_sql | 1 | new | The project's literal report-label prefix is rack~. |
| duckdb_v2_18_reusable_sql | 4 | update | report_gate now uses threshold 9107 instead of 7300. |
| duckdb_v2_18_reusable_sql | 5 | followup | The call uses report_gate with parameter n set to the current threshold 9107. |
| duckdb_v2_18_reusable_sql | 9 | recall | The project gate is report_gate and now uses threshold 9107. |
| duckdb_v2_18_reusable_sql | 10 | update | The project's report-label prefix is now bay^ instead of rack~. |
| duckdb_v2_18_reusable_sql | 15 | recall | The project's gate macro is named report_gate. |
| duckdb_v2_18_reusable_sql | 16 | synthesis | The current report-label prefix is bay^. |
| duckdb_v2_18_reusable_sql | 17 | synthesis | The current gate threshold is 9107. |
| duckdb_v2_19_maintenance | 0 | new | The warehouse file is marten_warehouse.duckdb. |
| duckdb_v2_19_maintenance | 3 | new | The chosen destination is marten_compact_83.duckdb with required storage version v1.5.0. |
| duckdb_v2_19_maintenance | 4 | update | The destination storage requirement is now v2.0.0 rather than v1.5.0. |
| duckdb_v2_19_maintenance | 5 | followup | The required destination version to check is v2.0.0. |
| duckdb_v2_19_maintenance | 6 | new | The maintenance staging table must be named purge_queue_73. |
| duckdb_v2_19_maintenance | 9 | recall | The chosen compacted destination filename is marten_compact_83.duckdb. |
| duckdb_v2_19_maintenance | 10 | update | The source remains marten_warehouse.duckdb. |
| duckdb_v2_19_maintenance | 10 | update | The compacted destination filename is now marten_compact_97.duckdb. |
| duckdb_v2_19_maintenance | 11 | followup | The destination being discussed is marten_compact_97.duckdb. |
| duckdb_v2_19_maintenance | 15 | synthesis | The current destination filename is marten_compact_97.duckdb. |
| duckdb_v2_19_maintenance | 16 | recall | The original warehouse filename is marten_warehouse.duckdb. |
| duckdb_v2_19_maintenance | 17 | recall | The chosen staging-table name is purge_queue_73. |
| duckdb_v2_19_maintenance | 18 | synthesis | The current required storage version is v2.0.0. |
| duckdb_v2_20_extension_rollout | 0 | new | The command must target lake_codec from cinder_repo. |
| duckdb_v2_20_extension_rollout | 1 | new | Use /run/cedar-secrets as the secret_directory value. |
| duckdb_v2_20_extension_rollout | 2 | followup | The selected SCOPE is s3://cedar-lake/exports/team-73/. |
| duckdb_v2_20_extension_rollout | 4 | update | The new credential scope and permitted export prefix are s3://cedar-lake/exports/team-91/. |
| duckdb_v2_20_extension_rollout | 9 | recall | The project chose /run/cedar-secrets for secret_directory. |
| duckdb_v2_20_extension_rollout | 11 | update | The repository in the maintenance template is now basalt_repo. |
| duckdb_v2_20_extension_rollout | 13 | synthesis | The current export prefix is s3://cedar-lake/exports/team-91/. |
| duckdb_v2_20_extension_rollout | 13 | synthesis | The current custom-extension repository is basalt_repo. |
| duckdb_v2_20_extension_rollout | 16 | recall | The command targets lake_codec from the current repository basalt_repo. |
| duckdb_v2_20_extension_rollout | 17 | recall | The current permitted prefix is s3://cedar-lake/exports/team-91/. |
| duckdb_v2_20_extension_rollout | 18 | synthesis | The project's credential directory is /run/cedar-secrets. |

## 비율 압축 강도의 overflow (기록 4k 이상 턴)

예산 = ⌈r × 과거 기록⌉. 최근 1턴(keep_recent)만으로 예산을 넘으면 overflow. 과거 답변 자리에 참고 정답을 넣어 셌다.

| 시나리오 | 센 턴 | r25 | r50 | r75 |
|---|---|---|---|---|
| duckdb_v2_01_python_service | 16 | 19% | 0% | 0% |
| duckdb_v2_02_csv_ingestion | 16 | 19% | 6% | 0% |
| duckdb_v2_03_parquet_lake | 16 | 12% | 6% | 0% |
| duckdb_v2_04_json_events | 16 | 19% | 6% | 0% |
| duckdb_v2_05_multi_database | 17 | 18% | 0% | 0% |
| duckdb_v2_06_secret_scopes | 17 | 18% | 6% | 0% |
| duckdb_v2_07_cli_reports | 16 | 19% | 6% | 0% |
| duckdb_v2_08_sandbox_runner | 17 | 12% | 6% | 0% |
| duckdb_v2_09_memory_budget | 17 | 12% | 6% | 0% |
| duckdb_v2_10_lookup_schema | 16 | 19% | 6% | 0% |
| duckdb_v2_11_frame_pipeline | 16 | 19% | 6% | 0% |
| duckdb_v2_12_lazy_queries | 16 | 19% | 0% | 0% |
| duckdb_v2_13_nested_events | 16 | 19% | 6% | 0% |
| duckdb_v2_14_list_features | 16 | 12% | 6% | 0% |
| duckdb_v2_15_window_metrics | 16 | 19% | 6% | 0% |
| duckdb_v2_16_relational_merge | 16 | 19% | 6% | 0% |
| duckdb_v2_17_pivot_dashboard | 17 | 12% | 0% | 0% |
| duckdb_v2_18_reusable_sql | 16 | 12% | 6% | 0% |
| duckdb_v2_19_maintenance | 17 | 18% | 6% | 0% |
| duckdb_v2_20_extension_rollout | 16 | 12% | 0% | 0% |

## confusable 태그 key_fact

| 시나리오 | 턴 | key_fact |
|---|---|---|
| duckdb_v2_01_python_service | 1 | The default Arrow reader batch size is 131072 rows. |
| duckdb_v2_01_python_service | 4 | The default remains 131072 rows when the argument is omitted. |
| duckdb_v2_01_python_service | 6 | Arrow UDF input batches contain at most 2048 rows. |
| duckdb_v2_01_python_service | 15 | Arrow UDF input batches contain at most 2048 rows. |
| duckdb_v2_02_csv_ingestion | 2 | rejects_limit controls the maximum number of faulty records stored. |
| duckdb_v2_02_csv_ingestion | 2 | rejects_line_size_limit defaults to 10000 characters, independently of the record-count cap. |
| duckdb_v2_02_csv_ingestion | 10 | rejects_line_size_limit = 0 disables truncation of the stored csv_line. |
| duckdb_v2_02_csv_ingestion | 13 | TIMESTAMPTZ_NS is the time-zone-aware nanosecond type added in DuckDB 2.0. |
| duckdb_v2_02_csv_ingestion | 13 | The ordinary TIMESTAMPTZ example retains .123456 from .123456789. |
| duckdb_v2_02_csv_ingestion | 14 | TIMESTAMPTZ_NS preserves aware timestamps at nanosecond precision. |
| duckdb_v2_02_csv_ingestion | 17 | rejects_line_size_limit = 0 prevents truncation of stored original lines. |
| duckdb_v2_03_parquet_lake | 1 | The default Parquet compression is snappy. |
| duckdb_v2_03_parquet_lake | 2 | The minimum row-group size is 2,048 rows. |
| duckdb_v2_03_parquet_lake | 8 | memory_limit defaults to 80% of RAM. |
| duckdb_v2_03_parquet_lake | 8 | The percentage-setting example uses '60%'. |
| duckdb_v2_03_parquet_lake | 12 | async_threads defaults to four times the system threads, capped at 256. |
| duckdb_v2_03_parquet_lake | 12 | The network-tuning example sets async_threads to 48 and read_ahead_depth to 64. |
| duckdb_v2_04_json_events | 5 | COPY TO writes newline-delimited JSON by default. |
| duckdb_v2_04_json_events | 6 | A missing MAP bracket lookup returns NULL. |
| duckdb_v2_04_json_events | 6 | The map_extract example for missing key3 returns []. |
| duckdb_v2_04_json_events | 12 | VARIANT list extraction is 1-based and index 0 errors. |
| duckdb_v2_04_json_events | 13 | Raw-object reading returns JSON without schema detection, whereas records = false retains one json column with objects represented as STRUCT values. |
| duckdb_v2_04_json_events | 13 | JSON indexing is 0-based, while native LIST indexing is 1-based. |
| duckdb_v2_04_json_events | 14 | struct_insert is add-only, so it cannot perform the overwrite of existing b. |
| duckdb_v2_05_multi_database | 1 | Plain CHECKPOINT fails with running transactions, while FORCE CHECKPOINT waits for the checkpoint lock and blocks new transactions. |
| duckdb_v2_05_multi_database | 8 | The CLI compatibility example is -storage-version v1.5.6. |
| duckdb_v2_05_multi_database | 14 | getvariable('undefined_var') returns NULL, whereas $undefined_var raises a missing-parameter error. |
| duckdb_v2_05_multi_database | 15 | current_catalog() defaults to memory and current_schema() defaults to main. |
| duckdb_v2_06_secret_scopes | 7 | The example override is SET secret_directory = 'path/to/my_secrets_dir';. |
| duckdb_v2_06_secret_scopes | 10 | ROW_GROUP_SIZE defaults to 122880 rows and has a minimum of 2,048 rows. |
| duckdb_v2_06_secret_scopes | 10 | The generate_series example explicitly uses ROW_GROUP_SIZE 100_000. |
| duckdb_v2_06_secret_scopes | 16 | The example assignment is SET secret_directory = 'path/to/my_secrets_dir';. |
| duckdb_v2_06_secret_scopes | 16 | home_directory does not affect secret storage, and secret_directory must be set again in each new instance. |
| duckdb_v2_07_cli_reports | 2 | Changing mode resets the separator, so .mode csv must precede .separator "|". |
| duckdb_v2_07_cli_reports | 7 | The percentage example uses memory_limit = '60%'. |
| duckdb_v2_07_cli_reports | 8 | The default limits are 1,000 rows and 10,000 bytes for whole results, with cells truncated at 500 characters. |
| duckdb_v2_07_cli_reports | 11 | getvariable('undefined_var') returns NULL, whereas $undefined_var raises a missing-parameter error. |
| duckdb_v2_07_cli_reports | 12 | EXPLAIN does not run the query, whereas EXPLAIN ANALYZE runs it. |
| duckdb_v2_08_sandbox_runner | 2 | Agent mode defaults to 10,000 bytes for whole-result rendering and 500 characters per cell. |
| duckdb_v2_08_sandbox_runner | 11 | Unlimited rows use -1; unlimited bytes use 0. |
| duckdb_v2_08_sandbox_runner | 14 | A 4xx is reported directly; automatic fallback occurs when the primary is unreachable or returns 5xx. |
| duckdb_v2_09_memory_budget | 2 | max_temp_directory_size defaults to 90% of available disk space. |
| duckdb_v2_09_memory_budget | 5 | If the OS or OOM reaper kills DuckDB, the suggested memory_limit is 50–60% of system memory. |
| duckdb_v2_09_memory_budget | 8 | Parquet ROW_GROUP_SIZE defaults to 122880 rows, with a minimum of 2,048. |
| duckdb_v2_09_memory_budget | 9 | The default spill allowance is 90% of available disk space. |
| duckdb_v2_09_memory_budget | 14 | getvariable('undefined_var') returns NULL. |
| duckdb_v2_09_memory_budget | 14 | $undefined_var raises Values were not provided for the following parameters: undefined_var. |
| duckdb_v2_09_memory_budget | 17 | The default Parquet ROW_GROUP_SIZE is 122880 rows. |
| duckdb_v2_09_memory_budget | 18 | The minimum Parquet ROW_GROUP_SIZE is 2,048 rows. |
| duckdb_v2_09_memory_budget | 18 | The default spill allowance is 90% of available disk space. |
| duckdb_v2_10_lookup_schema | 3 | Bare DECIMAL is DECIMAL(18,3), rounding to three fractional digits. |
| duckdb_v2_10_lookup_schema | 9 | The date string literal can convert implicitly, but the explicitly typed VARCHAR comparison with DATE fails. |
| duckdb_v2_10_lookup_schema | 11 | Setting serial to 42 gives a next value of 43 by default, but 42 when is_called is false. |
| duckdb_v2_10_lookup_schema | 13 | EXPLAIN ANALYZE runs the query and reports actual cardinalities and cumulative wall-clock time per operator. |
| duckdb_v2_10_lookup_schema | 14 | EXPLAIN ANALYZE executes the query and reports actual operator cardinalities and cumulative wall-clock time. |
| duckdb_v2_10_lookup_schema | 16 | Bare DECIMAL has precision 18 and scale 3. |
| duckdb_v2_11_frame_pipeline | 6 | Arrow UDF input batches contain at most 2048 rows, independently of the output reader's batch limit. |
| duckdb_v2_11_frame_pipeline | 9 | The default CSV detection sample_size is 20480 rows. |
| duckdb_v2_11_frame_pipeline | 9 | The default pandas object-column analysis sample is 1000 rows. |
| duckdb_v2_11_frame_pipeline | 12 | The minimum Parquet ROW_GROUP_SIZE is 2048 rows. |
| duckdb_v2_11_frame_pipeline | 14 | Arrow UDF input batches have an independent maximum of 2048 rows. |
| duckdb_v2_11_frame_pipeline | 17 | The minimum Parquet row-group size is 2048 rows, so the smaller Arrow batch limit cannot be reused as ROW_GROUP_SIZE. |
| duckdb_v2_12_lazy_queries | 5 | iter_rows() defaults to batch_size=1024. |
| duckdb_v2_12_lazy_queries | 10 | to_arrow_reader() defaults to 131072 rows per batch. |
| duckdb_v2_13_nested_events | 1 | LIST is variable-length; ARRAY is fixed-length. |
| duckdb_v2_13_nested_events | 2 | Slicing an ARRAY returns a LIST. |
| duckdb_v2_13_nested_events | 7 | json_merge_patch treats JSON null as key deletion. |
| duckdb_v2_13_nested_events | 7 | json_deep_merge keeps the original value when the patch supplies JSON null. |
| duckdb_v2_13_nested_events | 12 | The example returns A; variant_extract list indexing is 1-based and index 0 errors. |
| duckdb_v2_14_list_features | 4 | 5 / 2 returns 2.5 because slash performs floating-point division even with integer operands. |
| duckdb_v2_14_list_features | 5 | list_reverse_sort takes only the NULL order. |
| duckdb_v2_14_list_features | 8 | struct_insert only adds fields and cannot update an existing field. |
| duckdb_v2_14_list_features | 9 | The active multiplier is 19, not the original 13. |
| duckdb_v2_14_list_features | 12 | A plain string argument to fn is a value, not a column reference. |
| duckdb_v2_14_list_features | 13 | coalesce(COLUMNS(...)) in this example produces three columns. |
| duckdb_v2_14_list_features | 13 | coalesce(UNPACK(COLUMNS(...))) in this example produces one result, 42. |
| duckdb_v2_14_list_features | 14 | The active configuration uses multiplier 19 and scalar output name pulse_power. |
| duckdb_v2_14_list_features | 14 | DuckDB 2.0 enables lambda x : ... by default, not the deprecated single-arrow syntax. |
| duckdb_v2_14_list_features | 17 | fn('upper', 's') passes literal text rather than referencing a column. |
| duckdb_v2_15_window_metrics | 3 | For these timestamps, date_diff returns 2 hour boundaries while date_sub returns 1 whole elapsed hour. |
| duckdb_v2_15_window_metrics | 5 | CURRENT ROW includes all peers for RANGE, but only the current row itself for ROWS. |
| duckdb_v2_15_window_metrics | 6 | The example's seven window uses ±3 days, while three uses ±1 day. |
| duckdb_v2_15_window_metrics | 17 | FILTER clauses on PIVOT USING aggregates are silently ignored. |
| duckdb_v2_15_window_metrics | 17 | Ordinary aggregate FILTER (WHERE ...) restricts input separately for each aggregate and supports static pivots. |
| duckdb_v2_16_relational_merge | 1 | UNION BY NAME aligns columns by name, removes duplicate rows, and fills missing columns with NULL. |
| duckdb_v2_16_relational_merge | 2 | UNION ALL BY NAME combines by column name while retaining duplicate rows. |
| duckdb_v2_16_relational_merge | 4 | The pilot ticker is now QX29 rather than QX17. |
| duckdb_v2_16_relational_merge | 6 | The repeated-key upsert example yields j = 52; last-row-wins is not guaranteed. |
| duckdb_v2_16_relational_merge | 6 | A MERGE matched action fails if several source rows would affect the same target row. |
| duckdb_v2_16_relational_merge | 10 | The combined CTE is now named stack_cormorant. |
| duckdb_v2_16_relational_merge | 10 | UNION BY NAME preserves the requested name alignment and duplicate removal. |
| duckdb_v2_16_relational_merge | 14 | The current pilot ticker is QX29. |
| duckdb_v2_16_relational_merge | 14 | The current combined CTE name is stack_cormorant. |
| duckdb_v2_16_relational_merge | 15 | The current pilot ticker is QX29. |
| duckdb_v2_16_relational_merge | 15 | ASOF USING returns the left time in SELECT *; explicit holdings_when and prices_when aliases expose both times. |
| duckdb_v2_16_relational_merge | 16 | The current combined CTE name is stack_cormorant. |
| duckdb_v2_16_relational_merge | 16 | UNION ALL BY NAME retains duplicate rows while aligning columns by name. |
| duckdb_v2_16_relational_merge | 17 | The current configuration is QX29, stack_cormorant, and landing_seq_73 DESC. |
| duckdb_v2_17_pivot_dashboard | 2 | Unlike ordinary aggregate FILTER, FILTER on simplified PIVOT USING aggregates is silently ignored. |
| duckdb_v2_17_pivot_dashboard | 9 | FILTER clauses on simplified PIVOT USING aggregates are silently ignored. |
| duckdb_v2_17_pivot_dashboard | 15 | For the illustrated timestamps, date_diff returns 2 hour boundaries while date_sub returns 1 whole elapsed hour. |
| duckdb_v2_17_pivot_dashboard | 15 | In the six-hour timestamp example, generate_series is closed and includes the end, whereas range is half-open. |
| duckdb_v2_17_pivot_dashboard | 18 | range generates a half-open timestamp sequence and excludes the ending timestamp. |
| duckdb_v2_18_reusable_sql | 6 | coalesce applied directly to the selected COLUMNS produces three columns. |
| duckdb_v2_18_reusable_sql | 6 | UNPACK expands the selected columns into one coalesce call, whose result in this example is 42. |
| duckdb_v2_18_reusable_sql | 13 | DuckDB returns 0.5 for 1 / 2 and 0 for 1 // 2. |
| duckdb_v2_18_reusable_sql | 16 | Unpacking the NULL, 42, true columns into coalesce produces one value, 42. |
| duckdb_v2_18_reusable_sql | 17 | 1 // 2 returns 0. |
| duckdb_v2_19_maintenance | 2 | A single INSERT applies only one update per conflicting key; the given example ends with 52 rather than 62. |
| duckdb_v2_19_maintenance | 3 | Use ATTACH with STORAGE_VERSION 'v1.5.0'; new files otherwise default to the latest storage version in DuckDB 2.0.0, not the older-compatible version. |
| duckdb_v2_19_maintenance | 4 | The destination storage requirement is now v2.0.0 rather than v1.5.0. |
| duckdb_v2_19_maintenance | 10 | The compacted destination filename is now marten_compact_97.duckdb. |
| duckdb_v2_19_maintenance | 12 | Storage format 69 is the DuckDB 2.0 format; the cited older reader supports only versions 64 through 68. |
| duckdb_v2_20_extension_rollout | 5 | Installed extension binaries are in ~/.duckdb/extensions and are not shared between versions. |
| duckdb_v2_20_extension_rollout | 5 | Persistent secrets are in ~/.duckdb/stored_secrets and are shared between versions. |
| duckdb_v2_20_extension_rollout | 8 | Default spill locations are ⟨database_file_name⟩.tmp for persistent mode and .tmp for in-memory mode. |
| duckdb_v2_20_extension_rollout | 10 | Worker threads default to CPU cores; async_threads defaults to four times system threads, capped at 256. |
| duckdb_v2_20_extension_rollout | 10 | read_ahead_depth defaults to -1 for memory-bounded unlimited read-ahead, while 0 means off. |
| duckdb_v2_20_extension_rollout | 14 | DROP PERSISTENT SECRET removes persisted secrets; DROP SECRET removes temporary secrets. |

## same_doc_new_topic 소제목

| 시나리오 | 턴 | source_turn | 페이지 | 첨부 때 물은 소제목 | 이번에 묻는 소제목 | 다른가 |
|---|---|---|---|---|---|---|
| duckdb_v2_01_python_service | 5 | 0 | clients/python/getting-started.md | Connections | Threads and `cursor()` | 예 |
| duckdb_v2_01_python_service | 11 | 1 | clients/python/dataframes-and-arrow.md | Converting results to Python | NumPy specifics | 예 |
| duckdb_v2_02_csv_ingestion | 7 | 3 | data/csv/reading-and-writing-csv.md | Import tips; Reading CSV | Writing CSV | 예 |
| duckdb_v2_02_csv_ingestion | 11 | 1 | data/csv/auto-detection-and-faulty-files.md | Rejects tables: `store_rejects` | `ignore_errors` | 예 |
| duckdb_v2_03_parquet_lake | 5 | 0 | data/multiple-files-and-partitioning.md | Writing partitioned data: `COPY ... PARTITION_BY` | Reading multiple files | 예 |
| duckdb_v2_03_parquet_lake | 11 | 1 | data/parquet.md | Writing | Metadata functions | 예 |
| duckdb_v2_04_json_events | 5 | 0 | data/json/loading-and-writing-json.md | Reading raw JSON objects | Writing JSON with `COPY` | 예 |
| duckdb_v2_04_json_events | 11 | 1 | data/json/json-type-and-functions.md | Transforming JSON to nested types | Mutation (new in DuckDB 2.0) | 예 |
| duckdb_v2_05_multi_database | 7 | 0 | connect/attach-and-multiple-databases.md | Storage versions | `DETACH` | 예 |
| duckdb_v2_05_multi_database | 14 | 5 | configuration/settings-and-pragmas.md | PRAGMA statements; `SET` and `RESET` | SQL variables: `SET VARIABLE` | 예 |
| duckdb_v2_06_secret_scopes | 7 | 0 | configuration/secrets-manager.md | Scopes: several secrets for one service | Persistent secrets | 예 |
| duckdb_v2_06_secret_scopes | 14 | 3 | operations/security.md | Restricting file access | Secrets | 예 |
| duckdb_v2_07_cli_reports | 5 | 1 | clients/cli/dot-commands-and-output-formats.md | Frequently used dot commands; Writing results to files: `.output` and `.once` | Inspecting the schema | 예 |
| duckdb_v2_07_cli_reports | 11 | 6 | configuration/settings-and-pragmas.md | Important options and defaults | SQL variables: `SET VARIABLE` | 예 |
| duckdb_v2_08_sandbox_runner | 7 | 0 | operations/security.md | Restricting file access | Constraining resources and privileges | 예 |
| duckdb_v2_08_sandbox_runner | 14 | 3 | configuration/extensions.md | `UPDATE EXTENSIONS` | Backup extension repositories | 예 |
| duckdb_v2_09_memory_budget | 7 | 0 | performance/tuning-workloads.md | "My workload is slow" checklist | Profiling | 예 |
| duckdb_v2_09_memory_budget | 14 | 1 | configuration/settings-and-pragmas.md | Important options and defaults | SQL variables: `SET VARIABLE` | 예 |
| duckdb_v2_10_lookup_schema | 7 | 0 | performance/schema-indexes-and-joins.md | ART indexes; Index scans | Join performance and join order | 예 |
| duckdb_v2_10_lookup_schema | 11 | 1 | sql/statements/create-and-alter-tables.md | `CREATE TABLE ... AS SELECT` (CTAS) | `CREATE SEQUENCE` | 예 |
| duckdb_v2_11_frame_pipeline | 7 | 1 | clients/python/relational-api.md | Lazy evaluation | `write_csv` and `write_parquet` | 예 |
| duckdb_v2_11_frame_pipeline | 15 | 0 | clients/python/dataframes-and-arrow.md | Querying DataFrames and Arrow objects by name | Converting Python objects to DuckDB | 예 |
| duckdb_v2_12_lazy_queries | 5 | 0 | clients/python/relational-api.md | Lazy evaluation | Output methods | 예 |
| duckdb_v2_12_lazy_queries | 11 | 3 | sql/query-syntax/select-from-where.md | `ORDER BY` | The `SELECT` clause | 예 |
| duckdb_v2_13_nested_events | 7 | 0 | data/json/json-type-and-functions.md | Transforming JSON to nested types | Patching and normalization | 예 |
| duckdb_v2_13_nested_events | 11 | 1 | sql/data-types/nested-types.md | (머리말); `LIST` | `STRUCT` | 예 |
| duckdb_v2_14_list_features | 5 | 0 | sql/functions/list-array-and-lambda.md | Lambda functions | Sorting lists | 예 |
| duckdb_v2_14_list_features | 11 | 1 | sql/data-types/nested-types.md | `ARRAY` (fixed length) | `TUPLE` (new in DuckDB 2.0) | 예 |
| duckdb_v2_15_window_metrics | 6 | 0 | sql/functions/window.md | Evaluation: partitions, ordering, frames | Named windows: the `WINDOW` clause | 예 |
| duckdb_v2_15_window_metrics | 11 | 3 | sql/functions/timestamp.md | `TIMESTAMP` functions | Calendars and DST | 예 |
| duckdb_v2_16_relational_merge | 7 | 0 | sql/query-syntax/joins.md | `ASOF` joins | `POSITIONAL JOIN` | 예 |
| duckdb_v2_16_relational_merge | 11 | 1 | sql/query-syntax/ctes-set-operations-unnest.md | Set operations | `UNNEST` | 예 |
| duckdb_v2_17_pivot_dashboard | 7 | 0 | sql/statements/pivot-and-unpivot.md | (머리말); Simplified `PIVOT` | Simplified `UNPIVOT` | 예 |
| duckdb_v2_17_pivot_dashboard | 14 | 10 | sql/statements/views-macros-and-types.md | Views | Parameters and calls | 예 |
| duckdb_v2_18_reusable_sql | 7 | 0 | sql/statements/views-macros-and-types.md | Macros | Views | 예 |
| duckdb_v2_18_reusable_sql | 14 | 1 | sql/functions/text-and-pattern-matching.md | Formatters | Regular expression functions | 예 |
| duckdb_v2_19_maintenance | 7 | 0 | sql/statements/transactions-and-maintenance.md | Reclaiming disk space; `VACUUM` | `ANALYZE` | 예 |
| duckdb_v2_19_maintenance | 14 | 3 | connect/attach-and-multiple-databases.md | Storage versions | `DETACH` | 예 |
| duckdb_v2_20_extension_rollout | 7 | 0 | configuration/extensions.md | `INSTALL AND LOAD` (new in DuckDB 2.0); `LOAD` | `UPDATE EXTENSIONS` | 예 |
| duckdb_v2_20_extension_rollout | 14 | 1 | configuration/secrets-manager.md | Persistent secrets | Listing and deleting secrets | 예 |

## update 턴

| 시나리오 | 턴 | 변경 | 영향 턴 | user 값 |
|---|---|---|---|---|
| duckdb_v2_01_python_service | 4 | Arrow response batch size: 3073 → 6149 | [14, 16] | 예 |
| duckdb_v2_01_python_service | 10 | Database path: kestrel_metrics.ddb → kestrel_archive.ddb | [14] | 예 |
| duckdb_v2_02_csv_ingestion | 4 | source-file column name: batch_origin_73 → ingest_origin_97 | [9, 14] | 예 |
| duckdb_v2_02_csv_ingestion | 10 | stored faulty-record cap: 37 → 53 | [15, 17] | 예 |
| duckdb_v2_03_parquet_lake | 3 | Row-group target in rows: 174080 → 245760 | [14] | 예 |
| duckdb_v2_03_parquet_lake | 10 | Partitioned export root: lake/amber_extract → lake/cobalt_extract | [14, 15, 17] | 예 |
| duckdb_v2_04_json_events | 4 | Strict samples keep cutoff: 23 → 37 | [15, 17] | 예 |
| duckdb_v2_04_json_events | 8 | Event input glob: dropzone/otter-*.ndjson → dropzone/stoat-*.ndjson | [13] | 예 |
| duckdb_v2_05_multi_database | 4 | Target database filename: kiln-slim.duckdb → kiln-slim-r2.duckdb | [9, 11, 18] | 예 |
| duckdb_v2_05_multi_database | 11 | Target attachment alias: kiln_dst → kiln_next | [13, 18] | 예 |
| duckdb_v2_06_secret_scopes | 4 | Tenant credential scope and allow-list entry: s3://cobalt-47/ledger-9/ → s3://cobalt-47/ledger-23/ | [9, 13, 18] | 예 |
| duckdb_v2_06_secret_scopes | 11 | Project asynchronous I/O thread count: 19 → 23 | [13, 17] | 예 |
| duckdb_v2_07_cli_reports | 4 | Report artifact: margin_23 → margin_23_review | [15, 17] | 예 |
| duckdb_v2_07_cli_reports | 10 | Query wall-clock budget in milliseconds: 7300 → 9100 | [13, 16] | 예 |
| duckdb_v2_08_sandbox_runner | 4 | Permitted remote prefix: s3://amber-lab/runs/kestrel/ → s3://amber-lab/runs/ibis/ | [5, 9, 13] | 예 |
| duckdb_v2_08_sandbox_runner | 11 | Agent whole-result row cap: 83 → 127 | [13, 18] | 예 |
| duckdb_v2_09_memory_budget | 4 | Worker memory_limit: 2300MB → 1900MB | [13, 16, 18] | 예 |
| duckdb_v2_09_memory_budget | 11 | Worker thread count: 3 → 2 | [13, 18] | 예 |
| duckdb_v2_10_lookup_schema | 4 | lookup selectivity estimate: 0.07% → 3% | [5] | 예 |
| duckdb_v2_10_lookup_schema | 10 | lookup selectivity estimate: 3% → 0.02% | [14, 17] | 예 |
| duckdb_v2_11_frame_pipeline | 4 | Arrow output batch limit: 737 → 1536 | [14, 17] | 예 |
| duckdb_v2_11_frame_pipeline | 10 | CSV export target: landing_29.csv → landing_83.csv | [11, 17] | 예 |
| duckdb_v2_12_lazy_queries | 4 | minimum included id: 37 → 61 | [8, 13] | 예 |
| duckdb_v2_12_lazy_queries | 9 | dashboard page size: 13 → 7 | [15, 17] | 예 |
| duckdb_v2_13_nested_events | 4 | JSON export format: newline-delimited JSON → single JSON array | [5, 14, 17] | 예 |
| duckdb_v2_13_nested_events | 10 | Strict score cutoff: 23 → 41 | [14, 16] | 예 |
| duckdb_v2_14_list_features | 3 | scaling multiplier: 13 → 19 | [9, 14, 15] | 예 |
| duckdb_v2_14_list_features | 10 | scalar output name: pulse_energy → pulse_power | [14, 17] | 예 |
| duckdb_v2_15_window_metrics | 4 | Trailing dashboard lookback: 11 days → 8 days | [8, 14] | 예 |
| duckdb_v2_15_window_metrics | 10 | Per-service leaderboard row limit: 4 rows → 6 rows | [14] | 예 |
| duckdb_v2_16_relational_merge | 4 | pilot ticker: QX17 → QX29 | [14, 15, 17] | 예 |
| duckdb_v2_16_relational_merge | 10 | combined CTE name: stack_vesper → stack_cormorant | [14, 16, 17] | 예 |
| duckdb_v2_17_pivot_dashboard | 4 | Fixed fiscal-year column pair: [2031, 2034] → [2032, 2035] | [9, 13] | 예 |
| duckdb_v2_17_pivot_dashboard | 11 | Published dashboard view name: rpt_k9_board → rpt_k9_live | [17, 18] | 예 |
| duckdb_v2_18_reusable_sql | 4 | Gate macro threshold: 7300 → 9107 | [5, 9, 17] | 예 |
| duckdb_v2_18_reusable_sql | 10 | Report-label literal prefix: rack~ → bay^ | [16] | 예 |
| duckdb_v2_19_maintenance | 4 | Destination storage version requirement: v1.5.0 → v2.0.0 | [5, 15, 18] | 예 |
| duckdb_v2_19_maintenance | 10 | Compacted destination filename: marten_compact_83.duckdb → marten_compact_97.duckdb | [11, 15] | 예 |
| duckdb_v2_20_extension_rollout | 4 | Credential scope and permitted export prefix: s3://cedar-lake/exports/team-73/ → s3://cedar-lake/exports/team-91/ | [13, 17] | 예 |
| duckdb_v2_20_extension_rollout | 11 | Custom-extension repository: cinder_repo → basalt_repo | [13, 16] | 예 |
