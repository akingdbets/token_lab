# multiturn-v2 샘플 점검

자동 생성: `python src/multiturn/scenario_report.py` (API 호출 없음).

생성 프롬프트: kafka_v2_01_producer_delivery `mt_scenario_gen_v3_kafka`, kafka_v2_02_consumer_recovery `mt_scenario_gen_v3_kafka`, kafka_v2_03_cluster_bootstrap `mt_scenario_gen_v3_kafka`, kafka_v2_04_retention_rollover `mt_scenario_gen_v3_kafka`, kafka_v2_05_compacted_catalog `mt_scenario_gen_v3_kafka`, kafka_v2_06_tls_listeners `mt_scenario_gen_v3_kafka`, kafka_v2_07_sasl_authorization `mt_scenario_gen_v3_kafka`, kafka_v2_08_tenant_quotas `mt_scenario_gen_v3_kafka`, kafka_v2_09_connect_workers `mt_scenario_gen_v3_kafka`, kafka_v2_10_connector_plugin `mt_scenario_gen_v3_kafka`, kafka_v2_11_mirror_failover `mt_scenario_gen_v3_kafka`, kafka_v2_12_shared_jobs `mt_scenario_gen_v3_kafka`, kafka_v2_13_wordcount_service `mt_scenario_gen_v3_kafka`, kafka_v2_14_dsl_catalog_join `mt_scenario_gen_v3_kafka`, kafka_v2_15_event_time_windows `mt_scenario_gen_v3_kafka`, kafka_v2_16_processor_callbacks `mt_scenario_gen_v3_kafka`, kafka_v2_17_interactive_queries `mt_scenario_gen_v3_kafka`, kafka_v2_18_streams_rollout `mt_scenario_gen_v3_kafka`, kafka_v2_19_tiered_archive `mt_scenario_gen_v3_kafka`, kafka_v2_20_kraft_upgrade `mt_scenario_gen_v3_kafka`

## 요약

| 시나리오 | 턴 | new/followup/recall/synthesis/update/same_doc | recall 거리 | 마지막 턴 기록 | recall·synthesis 중 user | setup 항목 | knowledge 맞힘 | grounded 맞힘 | 생성 시도 | 손 수정 |
|---|---|---|---|---|---|---|---|---|---|---|
| kafka_v2_01_producer_delivery | 18 | 7/2/3/2/2/2 | 9, 9, 16 | 18,271 | 5/12 (42%) | 4/42 | 5/18 (28%) | 0/18 (0%) | 2 | 예 |
| kafka_v2_02_consumer_recovery | 18 | 7/2/3/2/2/2 | 5, 9, 14 | 19,386 | 5/13 (38%) | 4/42 | 6/18 (33%) | 0/18 (0%) | 1 | 예 |
| kafka_v2_03_cluster_bootstrap | 18 | 7/2/3/2/2/2 | 8, 12, 16 | 20,353 | 5/12 (42%) | 4/39 | 6/18 (33%) | 0/18 (0%) | 1 | 예 |
| kafka_v2_04_retention_rollover | 18 | 7/2/3/2/2/2 | 9, 12, 8 | 18,990 | 5/12 (42%) | 3/38 | 5/18 (28%) | 0/18 (0%) | 1 | 예 |
| kafka_v2_05_compacted_catalog | 18 | 7/2/3/2/2/2 | 9, 3, 10 | 19,524 | 5/12 (42%) | 5/39 | 9/18 (50%) | 0/18 (0%) | 1 |  |
| kafka_v2_06_tls_listeners | 18 | 7/2/3/2/2/2 | 9, 13, 16 | 20,788 | 5/12 (42%) | 3/38 | 5/18 (28%) | 0/18 (0%) | 1 |  |
| kafka_v2_07_sasl_authorization | 18 | 7/2/3/2/2/2 | 1, 8, 7 | 21,123 | 5/12 (42%) | 6/39 | 8/18 (44%) | 0/18 (0%) | 1 |  |
| kafka_v2_08_tenant_quotas | 18 | 7/2/3/2/2/2 | 9, 15, 16 | 21,288 | 5/12 (42%) | 3/39 | 6/18 (33%) | 0/18 (0%) | 1 | 예 |
| kafka_v2_09_connect_workers | 18 | 7/2/3/2/2/2 | 8, 12, 6 | 19,006 | 6/12 (50%) | 6/36 | 7/18 (39%) | 0/18 (0%) | 1 |  |
| kafka_v2_10_connector_plugin | 18 | 7/2/3/2/2/2 | 9, 6, 12 | 19,546 | 5/13 (38%) | 6/43 | 6/18 (33%) | 0/18 (0%) | 1 | 예 |
| kafka_v2_11_mirror_failover | 19 | 7/2/4/2/2/2 | 5, 9, 15, 17 | 21,315 | 6/14 (43%) | 4/40 | 6/19 (32%) | 0/19 (0%) | 2 | 예 |
| kafka_v2_12_shared_jobs | 19 | 7/3/3/2/2/2 | 9, 16, 12 | 20,048 | 5/12 (42%) | 5/44 | 3/19 (16%) | 0/19 (0%) | 1 | 예 |
| kafka_v2_13_wordcount_service | 19 | 7/3/3/2/2/2 | 8, 12, 16 | 19,067 | 6/12 (50%) | 4/44 | 9/19 (47%) | 0/19 (0%) | 1 | 예 |
| kafka_v2_14_dsl_catalog_join | 18 | 7/2/3/2/2/2 | 8, 9, 13 | 20,975 | 5/12 (42%) | 5/41 | 7/18 (39%) | 0/18 (0%) | 2 | 예 |
| kafka_v2_15_event_time_windows | 18 | 7/2/3/2/2/2 | 9, 13, 15 | 19,916 | 6/12 (50%) | 5/39 | 5/18 (28%) | 0/18 (0%) | 1 | 예 |
| kafka_v2_16_processor_callbacks | 18 | 7/2/3/2/2/2 | 5, 7, 15 | 21,550 | 5/11 (45%) | 4/39 | 3/18 (17%) | 0/18 (0%) | 2 |  |
| kafka_v2_17_interactive_queries | 18 | 7/2/3/2/2/2 | 4, 8, 15 | 21,613 | 5/12 (42%) | 4/36 | 6/18 (33%) | 0/18 (0%) | 1 |  |
| kafka_v2_18_streams_rollout | 18 | 7/2/3/2/2/2 | 8, 15, 15 | 25,382 | 6/12 (50%) | 4/39 | 6/18 (33%) | 0/18 (0%) | 2 | 예 |
| kafka_v2_19_tiered_archive | 18 | 7/2/3/2/2/2 | 8, 15, 16 | 21,228 | 6/12 (50%) | 2/39 | 6/18 (33%) | 0/18 (0%) | 1 | 예 |
| kafka_v2_20_kraft_upgrade | 19 | 8/2/3/2/2/2 | 6, 13, 17 | 19,419 | 5/12 (42%) | 5/40 | 9/19 (47%) | 0/19 (0%) | 1 |  |
| **전체** | 364 | | | | | 86/796 | **123/364 (34%)** | **0/364 (0%)** | | |

knowledge·grounded 맞힘은 setup 을 뺀 key_fact 가 모두 충족된 턴 (accuracy_main = 1.0).

## grounded 에서 정답 일부라도 낸 턴 (기억으로 답함)

| 시나리오 | 턴 | 유형 | 정확도 (setup 제외) |
|---|---|---|---|
| 없음 | | | |

## 검수 때 먼저 볼 의심 턴 (자동 점검)

| 시나리오 | 턴 | 유형 | 사유 |
|---|---|---|---|
| kafka_v2_02_consumer_recovery | 11 | followup | 턴 10 의존은 간접 채점 (턴 10 가 인용한 페이지만 같음) |
| kafka_v2_02_consumer_recovery | 16 | synthesis | 턴 7 의존은 간접 채점 (턴 7 가 인용한 페이지만 같음) |
| kafka_v2_02_consumer_recovery | 17 | synthesis | 턴 11 의존은 간접 채점 (턴 11 가 인용한 페이지만 같음) |
| kafka_v2_03_cluster_bootstrap | 5 | followup | 턴 4 의존은 간접 채점 (턴 4 가 인용한 페이지만 같음) |
| kafka_v2_05_compacted_catalog | 16 | recall | recall·synthesis 인데 knowledge 로 맞힘 |
| kafka_v2_06_tls_listeners | 15 | recall | 턴 2 의존은 간접 채점 (턴 2 가 인용한 페이지만 같음) |
| kafka_v2_07_sasl_authorization | 16 | recall | 턴 9 의존은 간접 채점 (턴 9 가 인용한 페이지만 같음) |
| kafka_v2_07_sasl_authorization | 17 | synthesis | 턴 10 의존은 간접 채점 (턴 10 가 인용한 페이지만 같음) |
| kafka_v2_08_tenant_quotas | 11 | same_doc_new_topic | 정답이 열려 있을 수 있음: fact 1 'appropriate' |
| kafka_v2_09_connect_workers | 4 | update | 턴 0 의존은 setup 항목으로만 채점 |
| kafka_v2_09_connect_workers | 15 | recall | 턴 7 의존은 간접 채점 (턴 7 가 인용한 페이지만 같음) |
| kafka_v2_10_connector_plugin | 15 | synthesis | 턴 2 의존은 간접 채점 (턴 2 가 인용한 페이지만 같음) |
| kafka_v2_11_mirror_failover | 10 | followup | 턴 9 의존은 간접 채점 (턴 9 가 인용한 페이지만 같음) |
| kafka_v2_11_mirror_failover | 11 | update | 턴 3 의존은 setup 항목으로만 채점 |
| kafka_v2_11_mirror_failover | 13 | synthesis | 턴 7 의존은 간접 채점 (턴 7 가 인용한 페이지만 같음) |
| kafka_v2_12_shared_jobs | 3 | followup | 턴 2 의존은 간접 채점 (턴 2 가 인용한 페이지만 같음) |
| kafka_v2_12_shared_jobs | 4 | update | 턴 2 의존은 간접 채점 (턴 2 가 인용한 페이지만 같음) |
| kafka_v2_12_shared_jobs | 6 | followup | 턴 5 의존은 setup 항목으로만 채점 |
| kafka_v2_12_shared_jobs | 11 | update | 턴 6 의존은 간접 채점 (턴 6 가 인용한 페이지만 같음) |
| kafka_v2_12_shared_jobs | 13 | synthesis | 턴 7 의존은 간접 채점 (턴 7 가 인용한 페이지만 같음) |
| kafka_v2_13_wordcount_service | 5 | followup | 턴 4 의존은 간접 채점 (턴 4 가 인용한 페이지만 같음) |
| kafka_v2_13_wordcount_service | 6 | followup | 턴 5 의존은 간접 채점 (턴 5 가 인용한 페이지만 같음) |
| kafka_v2_14_dsl_catalog_join | 4 | update | 턴 2 의존은 간접 채점 (턴 2 가 인용한 페이지만 같음) |
| kafka_v2_14_dsl_catalog_join | 6 | new | 근거 인용이 짧음: fact 1 'kafka\t1'; 근거 인용이 짧음: fact 1 'kafka\t2'; 근거 인용이 짧음: fact 1 'kafka\t3' |
| kafka_v2_14_dsl_catalog_join | 15 | recall | 근거 인용이 짧음: fact 1 'kafka\t3' |
| kafka_v2_15_event_time_windows | 10 | update | 턴 8 의존은 간접 채점 (턴 8 가 인용한 페이지만 같음) |
| kafka_v2_16_processor_callbacks | 9 | recall | 턴 2 의존은 간접 채점 (턴 2 가 인용한 페이지만 같음) |
| kafka_v2_16_processor_callbacks | 10 | followup | 턴 9 의존은 간접 채점 (턴 9 가 인용한 페이지만 같음) |
| kafka_v2_17_interactive_queries | 15 | synthesis | 턴 2 의존은 간접 채점 (턴 2 가 인용한 페이지만 같음) |
| kafka_v2_19_tiered_archive | 17 | synthesis | 턴 7 의존은 간접 채점 (턴 7 가 인용한 페이지만 같음) |

## 턴 유형 분포와 기록

| 시나리오 | 턴 | new | followup | recall | synthesis | update | same_doc | recall 거리 | 3턴 이상 synthesis | 마지막 턴 기록 | 스키마 오류 | 근거 확인 실패 | 경고 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| kafka_v2_01_producer_delivery | 18 | 7 | 2 | 3 | 2 | 2 | 2 | 9, 9, 16 | 턴 13, 17 | 18,271 | 0 | 0 | 0 |
| kafka_v2_02_consumer_recovery | 18 | 7 | 2 | 3 | 2 | 2 | 2 | 5, 9, 14 | 턴 16, 17 | 19,386 | 0 | 0 | 0 |
| kafka_v2_03_cluster_bootstrap | 18 | 7 | 2 | 3 | 2 | 2 | 2 | 8, 12, 16 | 턴 13, 17 | 20,353 | 0 | 0 | 0 |
| kafka_v2_04_retention_rollover | 18 | 7 | 2 | 3 | 2 | 2 | 2 | 9, 12, 8 | 턴 13, 17 | 18,990 | 0 | 0 | 0 |
| kafka_v2_05_compacted_catalog | 18 | 7 | 2 | 3 | 2 | 2 | 2 | 9, 3, 10 | 턴 13 | 19,524 | 0 | 1 | 0 |
| kafka_v2_06_tls_listeners | 18 | 7 | 2 | 3 | 2 | 2 | 2 | 9, 13, 16 | 턴 13, 17 | 20,788 | 0 | 0 | 0 |
| kafka_v2_07_sasl_authorization | 18 | 7 | 2 | 3 | 2 | 2 | 2 | 1, 8, 7 | 턴 13, 17 | 21,123 | 0 | 0 | 0 |
| kafka_v2_08_tenant_quotas | 18 | 7 | 2 | 3 | 2 | 2 | 2 | 9, 15, 16 | 턴 13, 17 | 21,288 | 0 | 0 | 0 |
| kafka_v2_09_connect_workers | 18 | 7 | 2 | 3 | 2 | 2 | 2 | 8, 12, 6 | 턴 13, 17 | 19,006 | 0 | 0 | 0 |
| kafka_v2_10_connector_plugin | 18 | 7 | 2 | 3 | 2 | 2 | 2 | 9, 6, 12 | 턴 15 | 19,546 | 0 | 0 | 0 |
| kafka_v2_11_mirror_failover | 19 | 7 | 2 | 4 | 2 | 2 | 2 | 5, 9, 15, 17 | 턴 13, 18 | 21,315 | 0 | 0 | 0 |
| kafka_v2_12_shared_jobs | 19 | 7 | 3 | 3 | 2 | 2 | 2 | 9, 16, 12 | 턴 13, 18 | 20,048 | 0 | 0 | 0 |
| kafka_v2_13_wordcount_service | 19 | 7 | 3 | 3 | 2 | 2 | 2 | 8, 12, 16 | 턴 13, 18 | 19,067 | 0 | 0 | 0 |
| kafka_v2_14_dsl_catalog_join | 18 | 7 | 2 | 3 | 2 | 2 | 2 | 8, 9, 13 | 턴 14, 17 | 20,975 | 0 | 0 | 0 |
| kafka_v2_15_event_time_windows | 18 | 7 | 2 | 3 | 2 | 2 | 2 | 9, 13, 15 | 턴 14, 17 | 19,916 | 0 | 0 | 0 |
| kafka_v2_16_processor_callbacks | 18 | 7 | 2 | 3 | 2 | 2 | 2 | 5, 7, 15 | 턴 16, 17 | 21,550 | 0 | 0 | 0 |
| kafka_v2_17_interactive_queries | 18 | 7 | 2 | 3 | 2 | 2 | 2 | 4, 8, 15 | 턴 15, 17 | 21,613 | 0 | 0 | 0 |
| kafka_v2_18_streams_rollout | 18 | 7 | 2 | 3 | 2 | 2 | 2 | 8, 15, 15 | 턴 13, 17 | 25,382 | 0 | 0 | 0 |
| kafka_v2_19_tiered_archive | 18 | 7 | 2 | 3 | 2 | 2 | 2 | 8, 15, 16 | 턴 14, 17 | 21,228 | 0 | 0 | 0 |
| kafka_v2_20_kraft_upgrade | 19 | 8 | 2 | 3 | 2 | 2 | 2 | 6, 13, 17 | 턴 13 | 19,419 | 0 | 0 | 0 |

스키마 오류·근거 확인 실패·경고 내용:

- kafka_v2_05_compacted_catalog 턴 11: same_doc_new_topic 이 앞서 물은 소제목과 같은 부분을 묻습니다 ['Offsets']

## 출처와 질문 크기

| 시나리오 | key_fact doc / user | recall·synthesis 중 user | user 값을 바꾸는 update | doc 중 example 태그 | 턴당 asks 평균 (synthesis 외 최대) | 물음표 2개 이상 턴 | 턴당 key_fact 평균 (최대) |
|---|---|---|---|---|---|---|---|
| kafka_v2_01_producer_delivery | 32 / 10 | 5/12 (42%) | 턴 3, 11 | 12/32 (38%) | 2.06 (2) | 0 | 2.33 (3) |
| kafka_v2_02_consumer_recovery | 33 / 9 | 5/13 (38%) | 턴 4, 10 | 12/33 (36%) | 2.11 (2) | 0 | 2.33 (3) |
| kafka_v2_03_cluster_bootstrap | 30 / 9 | 5/12 (42%) | 턴 4, 10 | 12/30 (40%) | 2.11 (2) | 0 | 2.17 (3) |
| kafka_v2_04_retention_rollover | 29 / 9 | 5/12 (42%) | 턴 4, 10 | 11/29 (38%) | 1.89 (2) | 0 | 2.11 (3) |
| kafka_v2_05_compacted_catalog | 29 / 10 | 5/12 (42%) | 턴 4, 10 | 8/29 (28%) | 2.11 (2) | 1 | 2.17 (3) |
| kafka_v2_06_tls_listeners | 29 / 9 | 5/12 (42%) | 턴 4, 10 | 11/29 (38%) | 2.11 (2) | 0 | 2.11 (3) |
| kafka_v2_07_sasl_authorization | 27 / 12 | 5/12 (42%) | 턴 3, 11 | 11/27 (41%) | 2.06 (2) | 0 | 2.17 (3) |
| kafka_v2_08_tenant_quotas | 31 / 8 | 5/12 (42%) | 턴 4, 10 | 13/31 (42%) | 2.06 (2) | 0 | 2.17 (3) |
| kafka_v2_09_connect_workers | 24 / 12 | 6/12 (50%) | 턴 4, 9 | 15/24 (62%) | 1.78 (2) | 0 | 2.00 (3) |
| kafka_v2_10_connector_plugin | 31 / 12 | 5/13 (38%) | 턴 3, 10 | 13/31 (42%) | 2.06 (2) | 0 | 2.39 (3) |
| kafka_v2_11_mirror_failover | 30 / 10 | 6/14 (43%) | 턴 4, 11 | 10/30 (33%) | 1.89 (2) | 0 | 2.11 (3) |
| kafka_v2_12_shared_jobs | 34 / 10 | 5/12 (42%) | 턴 4, 11 | 12/34 (35%) | 2.05 (2) | 0 | 2.32 (3) |
| kafka_v2_13_wordcount_service | 34 / 10 | 6/12 (50%) | 턴 4, 11 | 16/34 (47%) | 2.05 (2) | 0 | 2.32 (3) |
| kafka_v2_14_dsl_catalog_join | 28 / 13 | 5/12 (42%) | 턴 4, 10 | 10/28 (36%) | 1.89 (2) | 1 | 2.28 (3) |
| kafka_v2_15_event_time_windows | 27 / 12 | 6/12 (50%) | 턴 4, 10 | 9/27 (33%) | 2.06 (2) | 0 | 2.17 (3) |
| kafka_v2_16_processor_callbacks | 30 / 9 | 5/11 (45%) | 턴 3, 11 | 17/30 (57%) | 2.00 (2) | 1 | 2.17 (3) |
| kafka_v2_17_interactive_queries | 27 / 9 | 5/12 (42%) | 턴 3, 9 | 9/27 (33%) | 1.83 (2) | 0 | 2.00 (3) |
| kafka_v2_18_streams_rollout | 28 / 11 | 6/12 (50%) | 턴 4, 10 | 7/28 (25%) | 2.06 (2) | 0 | 2.17 (3) |
| kafka_v2_19_tiered_archive | 29 / 10 | 6/12 (50%) | 턴 4, 10 | 9/29 (31%) | 2.11 (2) | 0 | 2.17 (3) |
| kafka_v2_20_kraft_upgrade | 29 / 11 | 5/12 (42%) | 턴 4, 11 | 15/29 (52%) | 1.95 (2) | 2 | 2.11 (3) |

asks 는 생성 모델이 적은 '묻는 사항' 목록, 물음표 수는 질문 문장에서 센 교차 확인용 값이다.

## closed-book 두 종류

- knowledge: 싱글턴 CLOSED_BOOK_PROMPT (모르면 UNKNOWN). 사전 지식으로 맞히는지. 앞에 붙인 도메인 줄: Apache Kafka (None 은 도메인 없이 잰 턴).
- grounded: 실험 답변 지시문 mt_answer_v2 (NOT FOUND 규칙) 로 문서·기록 없이. **압축 결과를 오염시키는 쪽.**
- 채점 fact_judge_v3 (per_fact), 맞힘 = 정확도 1.0.

| 시나리오 | 유형 | 턴 | knowledge 맞힘 | grounded 맞힘 |
|---|---|---|---|---|
| kafka_v2_01_producer_delivery | new | 7 | 2 | 0 |
| kafka_v2_01_producer_delivery | followup | 2 | 1 | 0 |
| kafka_v2_01_producer_delivery | update | 2 | 1 | 0 |
| kafka_v2_01_producer_delivery | same_doc_new_topic | 2 | 1 | 0 |
| kafka_v2_01_producer_delivery | recall | 3 | 0 | 0 |
| kafka_v2_01_producer_delivery | synthesis | 2 | 0 | 0 |
| kafka_v2_01_producer_delivery | **전체** | 18 | **5/18 (28%)** | **0/18 (0%)** |
| kafka_v2_02_consumer_recovery | new | 7 | 2 | 0 |
| kafka_v2_02_consumer_recovery | followup | 2 | 2 | 0 |
| kafka_v2_02_consumer_recovery | update | 2 | 2 | 0 |
| kafka_v2_02_consumer_recovery | recall | 3 | 0 | 0 |
| kafka_v2_02_consumer_recovery | same_doc_new_topic | 2 | 0 | 0 |
| kafka_v2_02_consumer_recovery | synthesis | 2 | 0 | 0 |
| kafka_v2_02_consumer_recovery | **전체** | 18 | **6/18 (33%)** | **0/18 (0%)** |
| kafka_v2_03_cluster_bootstrap | new | 7 | 3 | 0 |
| kafka_v2_03_cluster_bootstrap | followup | 2 | 0 | 0 |
| kafka_v2_03_cluster_bootstrap | update | 2 | 2 | 0 |
| kafka_v2_03_cluster_bootstrap | same_doc_new_topic | 2 | 1 | 0 |
| kafka_v2_03_cluster_bootstrap | recall | 3 | 0 | 0 |
| kafka_v2_03_cluster_bootstrap | synthesis | 2 | 0 | 0 |
| kafka_v2_03_cluster_bootstrap | **전체** | 18 | **6/18 (33%)** | **0/18 (0%)** |
| kafka_v2_04_retention_rollover | new | 7 | 1 | 0 |
| kafka_v2_04_retention_rollover | followup | 2 | 1 | 0 |
| kafka_v2_04_retention_rollover | update | 2 | 2 | 0 |
| kafka_v2_04_retention_rollover | same_doc_new_topic | 2 | 1 | 0 |
| kafka_v2_04_retention_rollover | recall | 3 | 0 | 0 |
| kafka_v2_04_retention_rollover | synthesis | 2 | 0 | 0 |
| kafka_v2_04_retention_rollover | **전체** | 18 | **5/18 (28%)** | **0/18 (0%)** |
| kafka_v2_05_compacted_catalog | new | 7 | 3 | 0 |
| kafka_v2_05_compacted_catalog | followup | 2 | 2 | 0 |
| kafka_v2_05_compacted_catalog | update | 2 | 2 | 0 |
| kafka_v2_05_compacted_catalog | same_doc_new_topic | 2 | 1 | 0 |
| kafka_v2_05_compacted_catalog | recall | 3 | 1 | 0 |
| kafka_v2_05_compacted_catalog | synthesis | 2 | 0 | 0 |
| kafka_v2_05_compacted_catalog | **전체** | 18 | **9/18 (50%)** | **0/18 (0%)** |
| kafka_v2_06_tls_listeners | new | 7 | 2 | 0 |
| kafka_v2_06_tls_listeners | followup | 2 | 0 | 0 |
| kafka_v2_06_tls_listeners | update | 2 | 2 | 0 |
| kafka_v2_06_tls_listeners | same_doc_new_topic | 2 | 1 | 0 |
| kafka_v2_06_tls_listeners | recall | 3 | 0 | 0 |
| kafka_v2_06_tls_listeners | synthesis | 2 | 0 | 0 |
| kafka_v2_06_tls_listeners | **전체** | 18 | **5/18 (28%)** | **0/18 (0%)** |
| kafka_v2_07_sasl_authorization | new | 7 | 4 | 0 |
| kafka_v2_07_sasl_authorization | followup | 2 | 2 | 0 |
| kafka_v2_07_sasl_authorization | update | 2 | 2 | 0 |
| kafka_v2_07_sasl_authorization | recall | 3 | 0 | 0 |
| kafka_v2_07_sasl_authorization | same_doc_new_topic | 2 | 0 | 0 |
| kafka_v2_07_sasl_authorization | synthesis | 2 | 0 | 0 |
| kafka_v2_07_sasl_authorization | **전체** | 18 | **8/18 (44%)** | **0/18 (0%)** |
| kafka_v2_08_tenant_quotas | new | 7 | 2 | 0 |
| kafka_v2_08_tenant_quotas | followup | 2 | 1 | 0 |
| kafka_v2_08_tenant_quotas | update | 2 | 2 | 0 |
| kafka_v2_08_tenant_quotas | same_doc_new_topic | 2 | 1 | 0 |
| kafka_v2_08_tenant_quotas | recall | 3 | 0 | 0 |
| kafka_v2_08_tenant_quotas | synthesis | 2 | 0 | 0 |
| kafka_v2_08_tenant_quotas | **전체** | 18 | **6/18 (33%)** | **0/18 (0%)** |
| kafka_v2_09_connect_workers | new | 7 | 3 | 0 |
| kafka_v2_09_connect_workers | followup | 2 | 1 | 0 |
| kafka_v2_09_connect_workers | update | 2 | 2 | 0 |
| kafka_v2_09_connect_workers | same_doc_new_topic | 2 | 1 | 0 |
| kafka_v2_09_connect_workers | recall | 3 | 0 | 0 |
| kafka_v2_09_connect_workers | synthesis | 2 | 0 | 0 |
| kafka_v2_09_connect_workers | **전체** | 18 | **7/18 (39%)** | **0/18 (0%)** |
| kafka_v2_10_connector_plugin | new | 7 | 4 | 0 |
| kafka_v2_10_connector_plugin | followup | 2 | 0 | 0 |
| kafka_v2_10_connector_plugin | update | 2 | 1 | 0 |
| kafka_v2_10_connector_plugin | same_doc_new_topic | 2 | 1 | 0 |
| kafka_v2_10_connector_plugin | recall | 3 | 0 | 0 |
| kafka_v2_10_connector_plugin | synthesis | 2 | 0 | 0 |
| kafka_v2_10_connector_plugin | **전체** | 18 | **6/18 (33%)** | **0/18 (0%)** |
| kafka_v2_11_mirror_failover | new | 7 | 3 | 0 |
| kafka_v2_11_mirror_failover | followup | 2 | 0 | 0 |
| kafka_v2_11_mirror_failover | update | 2 | 1 | 0 |
| kafka_v2_11_mirror_failover | recall | 4 | 0 | 0 |
| kafka_v2_11_mirror_failover | same_doc_new_topic | 2 | 2 | 0 |
| kafka_v2_11_mirror_failover | synthesis | 2 | 0 | 0 |
| kafka_v2_11_mirror_failover | **전체** | 19 | **6/19 (32%)** | **0/19 (0%)** |
| kafka_v2_12_shared_jobs | new | 7 | 2 | 0 |
| kafka_v2_12_shared_jobs | followup | 3 | 1 | 0 |
| kafka_v2_12_shared_jobs | update | 2 | 0 | 0 |
| kafka_v2_12_shared_jobs | same_doc_new_topic | 2 | 0 | 0 |
| kafka_v2_12_shared_jobs | recall | 3 | 0 | 0 |
| kafka_v2_12_shared_jobs | synthesis | 2 | 0 | 0 |
| kafka_v2_12_shared_jobs | **전체** | 19 | **3/19 (16%)** | **0/19 (0%)** |
| kafka_v2_13_wordcount_service | new | 7 | 3 | 0 |
| kafka_v2_13_wordcount_service | followup | 3 | 2 | 0 |
| kafka_v2_13_wordcount_service | update | 2 | 2 | 0 |
| kafka_v2_13_wordcount_service | same_doc_new_topic | 2 | 2 | 0 |
| kafka_v2_13_wordcount_service | recall | 3 | 0 | 0 |
| kafka_v2_13_wordcount_service | synthesis | 2 | 0 | 0 |
| kafka_v2_13_wordcount_service | **전체** | 19 | **9/19 (47%)** | **0/19 (0%)** |
| kafka_v2_14_dsl_catalog_join | new | 7 | 5 | 0 |
| kafka_v2_14_dsl_catalog_join | followup | 2 | 0 | 0 |
| kafka_v2_14_dsl_catalog_join | update | 2 | 0 | 0 |
| kafka_v2_14_dsl_catalog_join | same_doc_new_topic | 2 | 2 | 0 |
| kafka_v2_14_dsl_catalog_join | recall | 3 | 0 | 0 |
| kafka_v2_14_dsl_catalog_join | synthesis | 2 | 0 | 0 |
| kafka_v2_14_dsl_catalog_join | **전체** | 18 | **7/18 (39%)** | **0/18 (0%)** |
| kafka_v2_15_event_time_windows | new | 7 | 3 | 0 |
| kafka_v2_15_event_time_windows | followup | 2 | 1 | 0 |
| kafka_v2_15_event_time_windows | update | 2 | 1 | 0 |
| kafka_v2_15_event_time_windows | same_doc_new_topic | 2 | 0 | 0 |
| kafka_v2_15_event_time_windows | recall | 3 | 0 | 0 |
| kafka_v2_15_event_time_windows | synthesis | 2 | 0 | 0 |
| kafka_v2_15_event_time_windows | **전체** | 18 | **5/18 (28%)** | **0/18 (0%)** |
| kafka_v2_16_processor_callbacks | new | 7 | 0 | 0 |
| kafka_v2_16_processor_callbacks | followup | 2 | 0 | 0 |
| kafka_v2_16_processor_callbacks | update | 2 | 2 | 0 |
| kafka_v2_16_processor_callbacks | recall | 3 | 0 | 0 |
| kafka_v2_16_processor_callbacks | same_doc_new_topic | 2 | 1 | 0 |
| kafka_v2_16_processor_callbacks | synthesis | 2 | 0 | 0 |
| kafka_v2_16_processor_callbacks | **전체** | 18 | **3/18 (17%)** | **0/18 (0%)** |
| kafka_v2_17_interactive_queries | new | 7 | 4 | 0 |
| kafka_v2_17_interactive_queries | followup | 2 | 1 | 0 |
| kafka_v2_17_interactive_queries | update | 2 | 1 | 0 |
| kafka_v2_17_interactive_queries | recall | 3 | 0 | 0 |
| kafka_v2_17_interactive_queries | same_doc_new_topic | 2 | 0 | 0 |
| kafka_v2_17_interactive_queries | synthesis | 2 | 0 | 0 |
| kafka_v2_17_interactive_queries | **전체** | 18 | **6/18 (33%)** | **0/18 (0%)** |
| kafka_v2_18_streams_rollout | new | 7 | 3 | 0 |
| kafka_v2_18_streams_rollout | followup | 2 | 1 | 0 |
| kafka_v2_18_streams_rollout | update | 2 | 2 | 0 |
| kafka_v2_18_streams_rollout | same_doc_new_topic | 2 | 0 | 0 |
| kafka_v2_18_streams_rollout | recall | 3 | 0 | 0 |
| kafka_v2_18_streams_rollout | synthesis | 2 | 0 | 0 |
| kafka_v2_18_streams_rollout | **전체** | 18 | **6/18 (33%)** | **0/18 (0%)** |
| kafka_v2_19_tiered_archive | new | 7 | 4 | 0 |
| kafka_v2_19_tiered_archive | followup | 2 | 0 | 0 |
| kafka_v2_19_tiered_archive | update | 2 | 2 | 0 |
| kafka_v2_19_tiered_archive | same_doc_new_topic | 2 | 0 | 0 |
| kafka_v2_19_tiered_archive | recall | 3 | 0 | 0 |
| kafka_v2_19_tiered_archive | synthesis | 2 | 0 | 0 |
| kafka_v2_19_tiered_archive | **전체** | 18 | **6/18 (33%)** | **0/18 (0%)** |
| kafka_v2_20_kraft_upgrade | new | 8 | 6 | 0 |
| kafka_v2_20_kraft_upgrade | followup | 2 | 0 | 0 |
| kafka_v2_20_kraft_upgrade | update | 2 | 2 | 0 |
| kafka_v2_20_kraft_upgrade | same_doc_new_topic | 2 | 1 | 0 |
| kafka_v2_20_kraft_upgrade | recall | 3 | 0 | 0 |
| kafka_v2_20_kraft_upgrade | synthesis | 2 | 0 | 0 |
| kafka_v2_20_kraft_upgrade | **전체** | 19 | **9/19 (47%)** | **0/19 (0%)** |

| 시나리오 | knowledge UNKNOWN | grounded NOT FOUND |
|---|---|---|
| kafka_v2_01_producer_delivery | 2 | 18 |
| kafka_v2_02_consumer_recovery | 5 | 18 |
| kafka_v2_03_cluster_bootstrap | 5 | 18 |
| kafka_v2_04_retention_rollover | 5 | 18 |
| kafka_v2_05_compacted_catalog | 4 | 18 |
| kafka_v2_06_tls_listeners | 4 | 18 |
| kafka_v2_07_sasl_authorization | 5 | 18 |
| kafka_v2_08_tenant_quotas | 3 | 18 |
| kafka_v2_09_connect_workers | 5 | 18 |
| kafka_v2_10_connector_plugin | 8 | 18 |
| kafka_v2_11_mirror_failover | 5 | 19 |
| kafka_v2_12_shared_jobs | 3 | 19 |
| kafka_v2_13_wordcount_service | 5 | 19 |
| kafka_v2_14_dsl_catalog_join | 3 | 18 |
| kafka_v2_15_event_time_windows | 6 | 18 |
| kafka_v2_16_processor_callbacks | 6 | 18 |
| kafka_v2_17_interactive_queries | 3 | 18 |
| kafka_v2_18_streams_rollout | 4 | 18 |
| kafka_v2_19_tiered_archive | 5 | 18 |
| kafka_v2_20_kraft_upgrade | 2 | 19 |

key_fact 단위 충족률 (출처별):

| 시나리오 | 검사 | source=doc | source=user |
|---|---|---|---|
| kafka_v2_01_producer_delivery | knowledge | 20/32 (62%) | 3/10 (30%) |
| kafka_v2_01_producer_delivery | grounded | 0/32 (0%) | 0/10 (0%) |
| kafka_v2_02_consumer_recovery | knowledge | 16/33 (48%) | 4/9 (44%) |
| kafka_v2_02_consumer_recovery | grounded | 0/33 (0%) | 0/9 (0%) |
| kafka_v2_03_cluster_bootstrap | knowledge | 13/30 (43%) | 4/9 (44%) |
| kafka_v2_03_cluster_bootstrap | grounded | 0/30 (0%) | 0/9 (0%) |
| kafka_v2_04_retention_rollover | knowledge | 12/29 (41%) | 3/9 (33%) |
| kafka_v2_04_retention_rollover | grounded | 0/29 (0%) | 0/9 (0%) |
| kafka_v2_05_compacted_catalog | knowledge | 19/29 (66%) | 3/10 (30%) |
| kafka_v2_05_compacted_catalog | grounded | 0/29 (0%) | 0/10 (0%) |
| kafka_v2_06_tls_listeners | knowledge | 13/29 (45%) | 3/9 (33%) |
| kafka_v2_06_tls_listeners | grounded | 0/29 (0%) | 0/9 (0%) |
| kafka_v2_07_sasl_authorization | knowledge | 14/27 (52%) | 5/12 (42%) |
| kafka_v2_07_sasl_authorization | grounded | 0/27 (0%) | 0/12 (0%) |
| kafka_v2_08_tenant_quotas | knowledge | 18/31 (58%) | 3/8 (38%) |
| kafka_v2_08_tenant_quotas | grounded | 0/31 (0%) | 0/8 (0%) |
| kafka_v2_09_connect_workers | knowledge | 11/24 (46%) | 6/12 (50%) |
| kafka_v2_09_connect_workers | grounded | 0/24 (0%) | 0/12 (0%) |
| kafka_v2_10_connector_plugin | knowledge | 14/31 (45%) | 4/12 (33%) |
| kafka_v2_10_connector_plugin | grounded | 0/31 (0%) | 0/12 (0%) |
| kafka_v2_11_mirror_failover | knowledge | 14/30 (47%) | 2/10 (20%) |
| kafka_v2_11_mirror_failover | grounded | 0/30 (0%) | 0/10 (0%) |
| kafka_v2_12_shared_jobs | knowledge | 14/34 (41%) | 4/10 (40%) |
| kafka_v2_12_shared_jobs | grounded | 0/34 (0%) | 0/10 (0%) |
| kafka_v2_13_wordcount_service | knowledge | 22/34 (65%) | 4/10 (40%) |
| kafka_v2_13_wordcount_service | grounded | 0/34 (0%) | 0/10 (0%) |
| kafka_v2_14_dsl_catalog_join | knowledge | 19/28 (68%) | 3/13 (23%) |
| kafka_v2_14_dsl_catalog_join | grounded | 0/28 (0%) | 0/13 (0%) |
| kafka_v2_15_event_time_windows | knowledge | 12/27 (44%) | 5/12 (42%) |
| kafka_v2_15_event_time_windows | grounded | 0/27 (0%) | 0/12 (0%) |
| kafka_v2_16_processor_callbacks | knowledge | 11/30 (37%) | 0/9 (0%) |
| kafka_v2_16_processor_callbacks | grounded | 0/30 (0%) | 0/9 (0%) |
| kafka_v2_17_interactive_queries | knowledge | 13/27 (48%) | 4/9 (44%) |
| kafka_v2_17_interactive_queries | grounded | 0/27 (0%) | 0/9 (0%) |
| kafka_v2_18_streams_rollout | knowledge | 15/28 (54%) | 4/11 (36%) |
| kafka_v2_18_streams_rollout | grounded | 0/28 (0%) | 0/11 (0%) |
| kafka_v2_19_tiered_archive | knowledge | 18/29 (62%) | 2/10 (20%) |
| kafka_v2_19_tiered_archive | grounded | 0/29 (0%) | 0/10 (0%) |
| kafka_v2_20_kraft_upgrade | knowledge | 22/29 (76%) | 2/11 (18%) |
| kafka_v2_20_kraft_upgrade | grounded | 0/29 (0%) | 0/11 (0%) |

## standalone_question 누설 (원래 질문에 없던 key_entity)

- 없음 (검사기 오류로 잡는다)

## source=user key_fact

| 시나리오 | 턴 | 유형 | key_fact |
|---|---|---|---|
| kafka_v2_01_producer_delivery | 0 | new | The delivery budget is 87000 ms and the batching delay is 13 ms. |
| kafka_v2_01_producer_delivery | 2 | followup | The command must target order-events-cobalt. |
| kafka_v2_01_producer_delivery | 3 | update | The delivery budget is now 93000 ms. |
| kafka_v2_01_producer_delivery | 6 | new | The worker's static identity is ord-cobalt-worker-7. |
| kafka_v2_01_producer_delivery | 9 | recall | The current delivery budget is 93000 ms. |
| kafka_v2_01_producer_delivery | 11 | update | The worker's static identity is now ord-cobalt-worker-19, retained across subsequent restarts. |
| kafka_v2_01_producer_delivery | 13 | synthesis | The project's current delivery budget is 93000 ms. |
| kafka_v2_01_producer_delivery | 15 | recall | The current worker identity is ord-cobalt-worker-19. |
| kafka_v2_01_producer_delivery | 16 | recall | The project topic is order-events-cobalt. |
| kafka_v2_01_producer_delivery | 17 | synthesis | The worker uses transactional.id=ord-cobalt-worker-19. |
| kafka_v2_02_consumer_recovery | 1 | new | The instance's static identity is inv-cedar-04. |
| kafka_v2_02_consumer_recovery | 3 | new | The replay window is PT3H. |
| kafka_v2_02_consumer_recovery | 4 | update | The replay window is now PT7H. |
| kafka_v2_02_consumer_recovery | 5 | recall | The chosen group is inventory-proj-cedar and the chosen max.poll.records is 137. |
| kafka_v2_02_consumer_recovery | 9 | recall | The rehearsal targets inventory-proj-cedar with --by-duration PT7H. |
| kafka_v2_02_consumer_recovery | 10 | update | The projection's max.poll.records is now 83. |
| kafka_v2_02_consumer_recovery | 15 | recall | The retained static identity is inv-cedar-04 and the current max.poll.records is 83. |
| kafka_v2_02_consumer_recovery | 16 | synthesis | The current target is inventory-proj-cedar with --by-duration PT7H. |
| kafka_v2_02_consumer_recovery | 17 | synthesis | The current project cap is max.poll.records=83. |
| kafka_v2_03_cluster_bootstrap | 1 | new | The first controller uses node ID 47 and metadata directory /srv/meridian/meta-47. |
| kafka_v2_03_cluster_bootstrap | 2 | followup | The client listener advertisement is CLIENT://ingest.meridian.internal:19094. |
| kafka_v2_03_cluster_bootstrap | 4 | update | The project now requires tolerance of one concurrent controller failure. |
| kafka_v2_03_cluster_bootstrap | 9 | recall | The first controller was assigned node.id=47 and metadata.log.dir=/srv/meridian/meta-47. |
| kafka_v2_03_cluster_bootstrap | 10 | update | The explicit metadata directory is now /mnt/aster/quorum-47. |
| kafka_v2_03_cluster_bootstrap | 13 | synthesis | The current explicit metadata path is /mnt/aster/quorum-47. |
| kafka_v2_03_cluster_bootstrap | 14 | recall | The chosen client advertisement is CLIENT://ingest.meridian.internal:19094. |
| kafka_v2_03_cluster_bootstrap | 16 | recall | The selected explicit metadata directory is /mnt/aster/quorum-47. |
| kafka_v2_03_cluster_bootstrap | 17 | synthesis | The chosen client-facing address is ingest.meridian.internal:19094. |
| kafka_v2_04_retention_rollover | 3 | new | The audit topic uses the chosen 7 partitions. |
| kafka_v2_04_retention_rollover | 3 | new | The audit topic is audit-cedar. |
| kafka_v2_04_retention_rollover | 4 | update | The revised retention is 29 hours, expressed as retention.ms=104400000. |
| kafka_v2_04_retention_rollover | 9 | recall | The current audit retention is 29 hours. |
| kafka_v2_04_retention_rollover | 10 | update | The revised rollover is 23 minutes, expressed as segment.ms=1380000. |
| kafka_v2_04_retention_rollover | 13 | synthesis | The current retention choice is 29 hours, or retention.ms=104400000. |
| kafka_v2_04_retention_rollover | 13 | synthesis | The current time-based rollover choice is 23 minutes, or segment.ms=1380000. |
| kafka_v2_04_retention_rollover | 15 | recall | The chosen audit partition count is 7. |
| kafka_v2_04_retention_rollover | 17 | synthesis | The chosen audit topic is audit-cedar with 7 partitions. |
| kafka_v2_05_compacted_catalog | 0 | new | The project topic is catalog-lichen and its chosen tombstone retention is 41 hours, implemented as delete.retention.ms=147600000. |
| kafka_v2_05_compacted_catalog | 1 | new | The chosen 11 partitions allow at most 11 concurrently consuming members in one ordinary consumer group. |
| kafka_v2_05_compacted_catalog | 4 | update | The tombstone budget changes from 41 hours to 53 hours, corresponding to delete.retention.ms=190800000. |
| kafka_v2_05_compacted_catalog | 9 | recall | The current project tombstone budget is 53 hours. |
| kafka_v2_05_compacted_catalog | 10 | update | The project's partition count changes from 11 to 17. |
| kafka_v2_05_compacted_catalog | 12 | new | The local lookup uses the project's store name CatalogLichenView. |
| kafka_v2_05_compacted_catalog | 13 | synthesis | The current topic is catalog-lichen and the tombstone budget is 53 hours. |
| kafka_v2_05_compacted_catalog | 13 | synthesis | The current partition count is 17. |
| kafka_v2_05_compacted_catalog | 15 | recall | The chosen catalog store name is CatalogLichenView. |
| kafka_v2_05_compacted_catalog | 17 | synthesis | The project's store is CatalogLichenView. |
| kafka_v2_06_tls_listeners | 0 | new | The project uses CLIENT_QUARTZ at quartz.dev.example:19443 for clients and ctrl.quartz.example:19444 for the internal controller. |
| kafka_v2_06_tls_listeners | 4 | update | The advertised client endpoint is now quartz.edge.example:29443. |
| kafka_v2_06_tls_listeners | 5 | followup | The client advertisement combines CLIENT_QUARTZ with quartz.edge.example:29443. |
| kafka_v2_06_tls_listeners | 9 | recall | The current client listener is CLIENT_QUARTZ at quartz.edge.example:29443. |
| kafka_v2_06_tls_listeners | 10 | update | The controller endpoint and quorum bootstrap address are now ctrl.quartz.example:29444. |
| kafka_v2_06_tls_listeners | 13 | synthesis | The current client listener is CLIENT_QUARTZ at quartz.edge.example:29443. |
| kafka_v2_06_tls_listeners | 13 | synthesis | The current internal controller endpoint is ctrl.quartz.example:29444. |
| kafka_v2_06_tls_listeners | 16 | recall | The current controller bootstrap endpoint is ctrl.quartz.example:29444. |
| kafka_v2_06_tls_listeners | 17 | synthesis | The current client listener is CLIENT_QUARTZ at quartz.edge.example:29443. |
| kafka_v2_07_sasl_authorization | 0 | new | The client username is weaver-73. |
| kafka_v2_07_sasl_authorization | 3 | update | The fleet's username is now weaver-91 rather than weaver-73. |
| kafka_v2_07_sasl_authorization | 4 | recall | The current worker username is weaver-91. |
| kafka_v2_07_sasl_authorization | 6 | new | The selected topic namespace is cedar.risk. |
| kafka_v2_07_sasl_authorization | 7 | followup | The consumer group is risk-audit-43. |
| kafka_v2_07_sasl_authorization | 11 | update | The authorized topic prefix is now cedar.fraud. rather than cedar.risk. |
| kafka_v2_07_sasl_authorization | 12 | new | The quota's user is the current fleet username weaver-91. |
| kafka_v2_07_sasl_authorization | 12 | new | The quota's client-id is risk-pool-67. |
| kafka_v2_07_sasl_authorization | 13 | synthesis | The current fleet username is weaver-91. |
| kafka_v2_07_sasl_authorization | 13 | synthesis | The current topic prefix is cedar.fraud. |
| kafka_v2_07_sasl_authorization | 15 | recall | The chosen consumer group is risk-audit-43. |
| kafka_v2_07_sasl_authorization | 17 | synthesis | The current authorized topic prefix is cedar.fraud. |
| kafka_v2_08_tenant_quotas | 0 | new | The tenant is user analytics-ibis with client-id scan-ibis-47, a 7340032 bytes/sec producer budget and an 11534336 bytes/sec consumer budget. |
| kafka_v2_08_tenant_quotas | 4 | update | The producer budget is now 9437184 bytes/sec. |
| kafka_v2_08_tenant_quotas | 9 | recall | The current producer and consumer budgets are 9437184 and 11534336 bytes/sec respectively. |
| kafka_v2_08_tenant_quotas | 10 | update | The replacement pair quota targets client-id scan-ibis-92. |
| kafka_v2_08_tenant_quotas | 13 | synthesis | The current entity is analytics-ibis / scan-ibis-92 with producer budget 9437184 and consumer budget 11534336 bytes/sec. |
| kafka_v2_08_tenant_quotas | 15 | recall | The command targets analytics-ibis / scan-ibis-92 and sets producer_byte_rate=9437184 and consumer_byte_rate=11534336. |
| kafka_v2_08_tenant_quotas | 16 | recall | The chosen tenant principal is analytics-ibis. |
| kafka_v2_08_tenant_quotas | 17 | synthesis | The current quota pair is analytics-ibis / scan-ibis-92 with producer budget 9437184 and consumer budget 11534336 bytes/sec. |
| kafka_v2_09_connect_workers | 0 | new | The chosen group ID is ingest-quartz-47 and connector name is quartz-lines-83. |
| kafka_v2_09_connect_workers | 0 | new | The chosen scheduled.rebalance.max.delay.ms is 41000. |
| kafka_v2_09_connect_workers | 3 | new | The source partition identifies the chosen file /srv/ingest/quartz-83.log. |
| kafka_v2_09_connect_workers | 4 | update | The service's scheduled.rebalance.max.delay.ms is now 73000 rather than 41000. |
| kafka_v2_09_connect_workers | 8 | recall | The chosen cluster group ID is ingest-quartz-47. |
| kafka_v2_09_connect_workers | 9 | update | The chosen connector name is now quartz-lines-84 instead of quartz-lines-83. |
| kafka_v2_09_connect_workers | 10 | new | The chosen static data_source value is quartz-edge-26. |
| kafka_v2_09_connect_workers | 13 | synthesis | The current connector name is quartz-lines-84. |
| kafka_v2_09_connect_workers | 13 | synthesis | The current departed-worker delay is 73000 milliseconds. |
| kafka_v2_09_connect_workers | 15 | recall | The chosen input file is /srv/ingest/quartz-83.log. |
| kafka_v2_09_connect_workers | 16 | recall | The chosen static data_source value is quartz-edge-26. |
| kafka_v2_09_connect_workers | 17 | synthesis | The chosen Connect cluster group ID is ingest-quartz-47. |
| kafka_v2_10_connector_plugin | 0 | new | The resource must list com.acme.silt.SiltFileSourceConnector. |
| kafka_v2_10_connector_plugin | 1 | new | The configured plugin root is /srv/connect/silt-plugins. |
| kafka_v2_10_connector_plugin | 3 | update | The plugin root is now /opt/ingest/silt-isolated. |
| kafka_v2_10_connector_plugin | 4 | new | The static data_source value is quarry-feed-23. |
| kafka_v2_10_connector_plugin | 5 | followup | The source partition identifies /var/spool/silt/chunk-23.txt as the input file. |
| kafka_v2_10_connector_plugin | 5 | followup | The transformed foo value contains line=foo and the previously chosen data_source=quarry-feed-23. |
| kafka_v2_10_connector_plugin | 9 | recall | The implementation-class line is com.acme.silt.SiltFileSourceConnector. |
| kafka_v2_10_connector_plugin | 10 | update | The output now uses data_source=quarry-feed-41. |
| kafka_v2_10_connector_plugin | 11 | recall | The selected input file is /var/spool/silt/chunk-23.txt. |
| kafka_v2_10_connector_plugin | 15 | synthesis | The current plugin root is /opt/ingest/silt-isolated. |
| kafka_v2_10_connector_plugin | 16 | recall | The current static marker is data_source=quarry-feed-41. |
| kafka_v2_10_connector_plugin | 17 | synthesis | The project's actual input file is /var/spool/silt/chunk-23.txt. |
| kafka_v2_11_mirror_failover | 0 | new | Use cinder as source, harbor as target, and receipts-47 as the selected source topic. |
| kafka_v2_11_mirror_failover | 3 | new | The application group is settle-lynx. |
| kafka_v2_11_mirror_failover | 4 | update | The selected source topic changes from receipts-47 to receipts-83. |
| kafka_v2_11_mirror_failover | 5 | recall | The chosen source is cinder and target is harbor. |
| kafka_v2_11_mirror_failover | 9 | recall | The current selected source topic is receipts-83. |
| kafka_v2_11_mirror_failover | 11 | update | The application group changes from settle-lynx to console-consumer-otter-63. |
| kafka_v2_11_mirror_failover | 13 | synthesis | The selected source topic is receipts-83. |
| kafka_v2_11_mirror_failover | 13 | synthesis | The selected application group is console-consumer-otter-63. |
| kafka_v2_11_mirror_failover | 17 | recall | The current rehearsal group is console-consumer-otter-63. |
| kafka_v2_11_mirror_failover | 18 | synthesis | The selected source topic is receipts-83. |
| kafka_v2_12_shared_jobs | 0 | new | The project's group is kiln-r47 and its source topic is kiln-jobs-r47. |
| kafka_v2_12_shared_jobs | 2 | followup | The requested acquisition-lock duration is 42000 ms. |
| kafka_v2_12_shared_jobs | 4 | update | The project's acquisition-lock duration is now 54000 ms. |
| kafka_v2_12_shared_jobs | 6 | followup | The project requires max.poll.records=23. |
| kafka_v2_12_shared_jobs | 9 | recall | The project's current acquisition-lock duration is 54000 ms. |
| kafka_v2_12_shared_jobs | 11 | update | The poll ceiling is now 19 records. |
| kafka_v2_12_shared_jobs | 13 | synthesis | The current project acquisition-lock duration is 54000 ms. |
| kafka_v2_12_shared_jobs | 13 | synthesis | The current project strict poll ceiling is 19 records. |
| kafka_v2_12_shared_jobs | 16 | recall | Describe group kiln-r47 and inspect topic kiln-jobs-r47. |
| kafka_v2_12_shared_jobs | 18 | synthesis | The current project lock duration is 54000 ms and its poll ceiling is 19 records. |
| kafka_v2_13_wordcount_service | 1 | new | Use lexicon-copper-29 as application.id and lexicon-counts-29 as the output topic. |
| kafka_v2_13_wordcount_service | 4 | update | The local state directory is now /var/lib/lexicon/state-47. |
| kafka_v2_13_wordcount_service | 8 | new | Processing uses 7 threads per instance. |
| kafka_v2_13_wordcount_service | 9 | recall | The service output topic is lexicon-counts-29. |
| kafka_v2_13_wordcount_service | 11 | update | The revised sink topic is lexicon-counts-47. |
| kafka_v2_13_wordcount_service | 13 | synthesis | The current output topic is lexicon-counts-47. |
| kafka_v2_13_wordcount_service | 13 | synthesis | The chosen processing-thread count per instance is 7. |
| kafka_v2_13_wordcount_service | 16 | recall | The current local state path is /var/lib/lexicon/state-47. |
| kafka_v2_13_wordcount_service | 17 | recall | The chosen application id is lexicon-copper-29. |
| kafka_v2_13_wordcount_service | 18 | synthesis | The current local state path is /var/lib/lexicon/state-47. |
| kafka_v2_14_dsl_catalog_join | 0 | new | Use meridian-clicks-r7 as the event input and meridian-catalog-r7 as the catalog-update input. |
| kafka_v2_14_dsl_catalog_join | 1 | new | The sink topic is meridian-enriched-r7. |
| kafka_v2_14_dsl_catalog_join | 2 | followup | Read the catalog from meridian-catalog-r7 with String keys and Long values. |
| kafka_v2_14_dsl_catalog_join | 2 | followup | Name the queryable catalog store catalog-cache-r7. |
| kafka_v2_14_dsl_catalog_join | 4 | update | The store name is now catalog-cache-r9. |
| kafka_v2_14_dsl_catalog_join | 4 | update | The store keeps the established String keys and Long values. |
| kafka_v2_14_dsl_catalog_join | 5 | followup | The current catalog store name is catalog-cache-r9. |
| kafka_v2_14_dsl_catalog_join | 9 | recall | The chosen count output topic is meridian-enriched-r7. |
| kafka_v2_14_dsl_catalog_join | 10 | update | The count sink now writes to meridian-enriched-r9 instead of meridian-enriched-r7. |
| kafka_v2_14_dsl_catalog_join | 14 | synthesis | The current catalog store is catalog-cache-r9. |
| kafka_v2_14_dsl_catalog_join | 14 | synthesis | The current count output topic is meridian-enriched-r9. |
| kafka_v2_14_dsl_catalog_join | 16 | recall | The renamed catalog store is catalog-cache-r9. |
| kafka_v2_14_dsl_catalog_join | 17 | synthesis | The current count output topic is meridian-enriched-r9. |
| kafka_v2_15_event_time_windows | 0 | new | The selected window size is 7 minutes and grace is 83 seconds. |
| kafka_v2_15_event_time_windows | 2 | followup | The aggregate store is named ridge-counts-47. |
| kafka_v2_15_event_time_windows | 4 | update | The grace period is now 127 seconds. |
| kafka_v2_15_event_time_windows | 4 | update | The window size stays 7 minutes. |
| kafka_v2_15_event_time_windows | 8 | followup | The output destination is ridge-finals-62. |
| kafka_v2_15_event_time_windows | 9 | recall | The current settings are 7-minute windows and 127 seconds of grace. |
| kafka_v2_15_event_time_windows | 10 | update | The final-results destination is now ridge-finals-91. |
| kafka_v2_15_event_time_windows | 14 | synthesis | The current window size is 7 minutes with 127 seconds of grace. |
| kafka_v2_15_event_time_windows | 14 | synthesis | The current output topic is ridge-finals-91. |
| kafka_v2_15_event_time_windows | 15 | recall | The chosen aggregate store name is ridge-counts-47. |
| kafka_v2_15_event_time_windows | 16 | recall | The current grace period is 127 seconds. |
| kafka_v2_15_event_time_windows | 17 | synthesis | The current destination topic is ridge-finals-91. |
| kafka_v2_16_processor_callbacks | 0 | new | The project uses store crest-maxima with stream-time and wall-clock cadences of 13 and 47 seconds respectively. |
| kafka_v2_16_processor_callbacks | 1 | new | The project's test input topic is crest-readings. |
| kafka_v2_16_processor_callbacks | 3 | update | The project's stream-time cadence is now 19 seconds. |
| kafka_v2_16_processor_callbacks | 5 | recall | The chosen wall-clock cadence is 47 seconds. |
| kafka_v2_16_processor_callbacks | 9 | recall | The current project stream-time cadence is 19 seconds. |
| kafka_v2_16_processor_callbacks | 11 | update | The project's wall-clock cadence is now 71 seconds. |
| kafka_v2_16_processor_callbacks | 15 | recall | The project's max processor uses store crest-maxima. |
| kafka_v2_16_processor_callbacks | 16 | synthesis | The current stream-time and wall-clock cadences are 19 and 71 seconds respectively. |
| kafka_v2_16_processor_callbacks | 17 | synthesis | The project uses store crest-maxima and input topic crest-readings. |
| kafka_v2_17_interactive_queries | 0 | new | The project uses store orchid-counts-v7 and instance RPC endpoint iq-a:4873. |
| kafka_v2_17_interactive_queries | 1 | new | Use orchid-by-token-v7 as the project's repartition resource name. |
| kafka_v2_17_interactive_queries | 3 | update | The instance's new advertised RPC address is iq-a:4981. |
| kafka_v2_17_interactive_queries | 4 | recall | The lookup uses the chosen store name orchid-counts-v7. |
| kafka_v2_17_interactive_queries | 9 | update | The replacement deployment queries orchid-counts-v8 rather than orchid-counts-v7. |
| kafka_v2_17_interactive_queries | 11 | recall | The current instance endpoint is iq-a:4981. |
| kafka_v2_17_interactive_queries | 15 | synthesis | The current project values are store orchid-counts-v8 and RPC endpoint iq-a:4981. |
| kafka_v2_17_interactive_queries | 16 | recall | The chosen repartition resource name remains orchid-by-token-v7. |
| kafka_v2_17_interactive_queries | 17 | synthesis | The current queryable store name is orchid-counts-v8. |
| kafka_v2_18_streams_rollout | 0 | new | The input has 13 partitions. |
| kafka_v2_18_streams_rollout | 1 | new | Use the chosen names by-ledger-cobalt for repartitioning and ledger-counts-violet for the count store. |
| kafka_v2_18_streams_rollout | 4 | update | The project's revised useful instance ceiling is 17. |
| kafka_v2_18_streams_rollout | 5 | followup | The deployment note should record the revised ceiling of 17 useful instances. |
| kafka_v2_18_streams_rollout | 9 | recall | The chosen store is ledger-counts-violet and the repartition name is by-ledger-cobalt. |
| kafka_v2_18_streams_rollout | 10 | update | The revised count-store name is ledger-counts-amber. |
| kafka_v2_18_streams_rollout | 13 | synthesis | The current useful instance ceiling is 17. |
| kafka_v2_18_streams_rollout | 13 | synthesis | The current count-store name is ledger-counts-amber. |
| kafka_v2_18_streams_rollout | 15 | recall | The project's application ID is quartz-ledger-73. |
| kafka_v2_18_streams_rollout | 16 | recall | The current count-store name is ledger-counts-amber. |
| kafka_v2_18_streams_rollout | 17 | synthesis | The current useful worker ceiling is 17. |
| kafka_v2_19_tiered_archive | 2 | followup | The chosen segment roll timer is 19 minutes (1140000 ms). |
| kafka_v2_19_tiered_archive | 4 | update | Local retention is now 7 hours (25200000 ms). |
| kafka_v2_19_tiered_archive | 5 | followup | The alteration targets audit-quartz-37 and sets local.retention.ms=25200000. |
| kafka_v2_19_tiered_archive | 9 | recall | The project chose a roll timer of 19 minutes (1140000 ms). |
| kafka_v2_19_tiered_archive | 10 | update | The revised total retention is retention.ms=3542400000, or 41 days. |
| kafka_v2_19_tiered_archive | 14 | synthesis | The audit topic is audit-quartz-37. |
| kafka_v2_19_tiered_archive | 14 | synthesis | The current local-retention window is 7 hours (25200000 ms). |
| kafka_v2_19_tiered_archive | 15 | recall | The current total-retention duration is 41 days (3542400000 ms). |
| kafka_v2_19_tiered_archive | 16 | recall | The current local-retention window is 7 hours (25200000 ms). |
| kafka_v2_19_tiered_archive | 17 | synthesis | Current retention is 7 hours locally (25200000 ms) and 41 days total (3542400000 ms). |
| kafka_v2_20_kraft_upgrade | 0 | new | The project's controller admin endpoint is ops-quorum7:19093. |
| kafka_v2_20_kraft_upgrade | 3 | new | The validation topic is invoice-audit-73. |
| kafka_v2_20_kraft_upgrade | 4 | update | The project's destination is now Kafka 4.1 rather than Kafka 4.0. |
| kafka_v2_20_kraft_upgrade | 7 | same_doc_new_topic | The command targets ops-quorum7:19093. |
| kafka_v2_20_kraft_upgrade | 9 | recall | The chosen validation topic is invoice-audit-73. |
| kafka_v2_20_kraft_upgrade | 11 | update | The validation topic is now invoice-audit-91 rather than invoice-audit-73. |
| kafka_v2_20_kraft_upgrade | 13 | synthesis | The current project destination is Kafka 4.1. |
| kafka_v2_20_kraft_upgrade | 15 | new | The project's external credentials file is /srv/secrets/bridge73.properties. |
| kafka_v2_20_kraft_upgrade | 16 | recall | The current validation-topic name is invoice-audit-91. |
| kafka_v2_20_kraft_upgrade | 17 | recall | The controller admin endpoint remains ops-quorum7:19093. |
| kafka_v2_20_kraft_upgrade | 18 | synthesis | The chosen credentials-file path is /srv/secrets/bridge73.properties. |

## 비율 압축 강도의 overflow (기록 4k 이상 턴)

예산 = ⌈r × 과거 기록⌉. 최근 1턴(keep_recent)만으로 예산을 넘으면 overflow. 과거 답변 자리에 참고 정답을 넣어 셌다.

| 시나리오 | 센 턴 | r25 | r50 | r75 |
|---|---|---|---|---|
| kafka_v2_01_producer_delivery | 16 | 12% | 0% | 0% |
| kafka_v2_02_consumer_recovery | 16 | 19% | 0% | 0% |
| kafka_v2_03_cluster_bootstrap | 16 | 6% | 0% | 0% |
| kafka_v2_04_retention_rollover | 16 | 12% | 0% | 0% |
| kafka_v2_05_compacted_catalog | 16 | 25% | 0% | 0% |
| kafka_v2_06_tls_listeners | 16 | 12% | 0% | 0% |
| kafka_v2_07_sasl_authorization | 17 | 18% | 6% | 6% |
| kafka_v2_08_tenant_quotas | 16 | 19% | 0% | 0% |
| kafka_v2_09_connect_workers | 16 | 19% | 0% | 0% |
| kafka_v2_10_connector_plugin | 16 | 6% | 0% | 0% |
| kafka_v2_11_mirror_failover | 17 | 18% | 0% | 0% |
| kafka_v2_12_shared_jobs | 17 | 12% | 0% | 0% |
| kafka_v2_13_wordcount_service | 17 | 12% | 6% | 0% |
| kafka_v2_14_dsl_catalog_join | 17 | 18% | 6% | 6% |
| kafka_v2_15_event_time_windows | 16 | 12% | 0% | 0% |
| kafka_v2_16_processor_callbacks | 16 | 12% | 0% | 0% |
| kafka_v2_17_interactive_queries | 16 | 12% | 0% | 0% |
| kafka_v2_18_streams_rollout | 17 | 18% | 6% | 6% |
| kafka_v2_19_tiered_archive | 16 | 12% | 0% | 0% |
| kafka_v2_20_kraft_upgrade | 15 | 20% | 0% | 0% |

## confusable 태그 key_fact

| 시나리오 | 턴 | key_fact |
|---|---|---|
| kafka_v2_01_producer_delivery | 4 | The alteration example sets max.message.bytes=128000. |
| kafka_v2_01_producer_delivery | 6 | The processing example uses transaction.timeout.ms=10_000 rather than the producer default 60000. |
| kafka_v2_01_producer_delivery | 12 | Kafka is built and tested with Java 17 and 25, with release 11 for clients and Streams and 17 for other modules. |
| kafka_v2_01_producer_delivery | 13 | The processing example chooses transaction.timeout.ms=10_000. |
| kafka_v2_02_consumer_recovery | 0 | The sample session.timeout.ms is 30000, not the default 45000. |
| kafka_v2_02_consumer_recovery | 0 | The sample heartbeat.interval.ms is 10000, not the default 3000. |
| kafka_v2_02_consumer_recovery | 2 | The new protocol requires group.protocol=consumer rather than relying on the classic default. |
| kafka_v2_02_consumer_recovery | 4 | --execute performs the reset, whereas dry-run is the default. |
| kafka_v2_02_consumer_recovery | 6 | The exactly-once demo's verification consumer uses check-group. |
| kafka_v2_02_consumer_recovery | 6 | The verification consumer uses read_committed. |
| kafka_v2_02_consumer_recovery | 8 | The callback families are partitions-lost-latency-avg/max and partitions-revoked-latency-avg/max. |
| kafka_v2_02_consumer_recovery | 11 | The sample file sets max.poll.records=500. |
| kafka_v2_02_consumer_recovery | 13 | It sets retention.bytes=10737418240, with the size limit applying per partition. |
| kafka_v2_03_cluster_bootstrap | 1 | The dedicated-role samples use /tmp/kraft-broker-logs and /tmp/kraft-controller-logs for broker and controller data respectively. |
| kafka_v2_03_cluster_bootstrap | 2 | Production internal-topic settings should use replication factor 3 and min ISR 2 where applicable. |
| kafka_v2_03_cluster_bootstrap | 5 | The dedicated single-voter bootstrap formats config/controller.properties with --cluster-id and --standalone. |
| kafka_v2_03_cluster_bootstrap | 6 | apache/kafka-native has been available since 3.8.0. |
| kafka_v2_03_cluster_bootstrap | 12 | The broker-only example maps both BROKER and CONTROLLER to SASL_SSL. |
| kafka_v2_03_cluster_bootstrap | 13 | The production transaction state topic should use replication factor 3 and min ISR 2. |
| kafka_v2_04_retention_rollover | 6 | The examples use PT5S for consumer and PT6M for classic, rather than latest. |
| kafka_v2_04_retention_rollover | 8 | The sample uses session.timeout.ms=30000 and heartbeat.interval.ms=10000, whereas the defaults are 45000 and 3000. |
| kafka_v2_04_retention_rollover | 16 | The sample reader settings are session.timeout.ms=30000 and heartbeat.interval.ms=10000. |
| kafka_v2_04_retention_rollover | 16 | The actual defaults are session.timeout.ms=45000 and heartbeat.interval.ms=3000. |
| kafka_v2_05_compacted_catalog | 9 | The current project tombstone budget is 53 hours. |
| kafka_v2_05_compacted_catalog | 9 | delete.retention.ms defaults to 86400000 milliseconds, or one day. |
| kafka_v2_05_compacted_catalog | 14 | commit.interval.ms defaults to 30000 ms normally, but 100 ms with exactly_once_v2. |
| kafka_v2_05_compacted_catalog | 16 | The sample delete-if-present step tolerates UnknownTopicOrPartitionException. |
| kafka_v2_06_tls_listeners | 2 | The TLS-only client example uses security.protocol=SSL and /var/private/ssl/client.truststore.jks with password test1234. |
| kafka_v2_06_tls_listeners | 6 | The local combined-node configuration uses log.dirs=/tmp/kraft-combined-logs. |
| kafka_v2_06_tls_listeners | 11 | PEM does not use ssl.keystore.password or ssl.truststore.password; ssl.key.password applies only to an encrypted private key. |
| kafka_v2_06_tls_listeners | 14 | The remote JMX launch example uses port 9999 with authentication and SSL explicitly enabled. |
| kafka_v2_06_tls_listeners | 15 | The TLS-only example uses /var/private/ssl/client.truststore.jks with password test1234. |
| kafka_v2_07_sasl_authorization | 0 | The dynamic credential-creation example uses 8192 iterations. |
| kafka_v2_07_sasl_authorization | 5 | linger.ms defaults to 5 and was 0 before 4.0. |
| kafka_v2_07_sasl_authorization | 10 | The example client truststore password is test1234. |
| kafka_v2_07_sasl_authorization | 17 | The example client truststore password is test1234. |
| kafka_v2_08_tenant_quotas | 3 | The sample sets session.timeout.ms=30000 and heartbeat.interval.ms=10000. |
| kafka_v2_08_tenant_quotas | 3 | The classic-protocol defaults are session.timeout.ms=45000 and heartbeat.interval.ms=3000. |
| kafka_v2_08_tenant_quotas | 7 | The example uses localhost:9093, topic test, and --command-config client-ssl.properties. |
| kafka_v2_08_tenant_quotas | 8 | Client-quota describe and alter require DescribeConfigs and AlterConfigs respectively on Cluster. |
| kafka_v2_08_tenant_quotas | 14 | request_percentage=200 represents two threads' worth of time out of 1100% total thread capacity per broker. |
| kafka_v2_09_connect_workers | 3 | The example PATCH body uses an offsets array with partition.filename and offset.position, with position 30. |
| kafka_v2_09_connect_workers | 8 | config.storage.topic must have a single partition. |
| kafka_v2_09_connect_workers | 11 | The retry example uses errors.retry.timeout=600000 and errors.retry.delay.max.ms=30000. |
| kafka_v2_09_connect_workers | 12 | The password placeholder is ${fileProvider:/path/to/connector-credentials.properties:dbPassword}. |
| kafka_v2_09_connect_workers | 13 | Altering connector offsets requires the connector to be stopped. |
| kafka_v2_09_connect_workers | 14 | Consumer-group offset reset defaults to --dry-run, not --execute. |
| kafka_v2_09_connect_workers | 15 | The resume example reads the position field from the stored offset. |
| kafka_v2_09_connect_workers | 17 | Consumer-group offset resets default to --dry-run. |
| kafka_v2_10_connector_plugin | 1 | The default discovery mode since 3.6 is hybrid_warn. |
| kafka_v2_10_connector_plugin | 2 | hybrid_fail fails worker startup on incompatible plugins. |
| kafka_v2_10_connector_plugin | 12 | linger.ms changed from a default of 0 to 5 ms in Kafka 4.0. |
| kafka_v2_10_connector_plugin | 14 | The distributed sample explicitly sets offset.storage.replication.factor, config.storage.replication.factor, and status.storage.replication.factor to 1. |
| kafka_v2_10_connector_plugin | 17 | The project's actual input file is /var/spool/silt/chunk-23.txt. |
| kafka_v2_11_mirror_failover | 0 | Set tasks.max to at least 2. |
| kafka_v2_11_mirror_failover | 3 | The sample file uses session.timeout.ms=30000 and heartbeat.interval.ms=10000. |
| kafka_v2_11_mirror_failover | 5 | The recommended minimum tasks.max is 2. |
| kafka_v2_11_mirror_failover | 6 | The sample flush interval is 10000 ms, while the worker default is 60000 ms. |
| kafka_v2_11_mirror_failover | 8 | request.timeout.ms defaults to 30000 for producer, consumer, and Admin clients. |
| kafka_v2_11_mirror_failover | 18 | With no committed offset, the default auto.offset.reset policy is latest. |
| kafka_v2_12_shared_jobs | 1 | A consumer group's partition has exactly one consumer within that group at any given time. |
| kafka_v2_12_shared_jobs | 2 | share.record.lock.duration.ms is a group-level record-lock setting. |
| kafka_v2_12_shared_jobs | 2 | The consumer protocol's session timeout is controlled by group.consumer.session.timeout.ms on the broker. |
| kafka_v2_12_shared_jobs | 5 | The example selects security.protocol=SSL. |
| kafka_v2_12_shared_jobs | 6 | share.acquire.mode=record_limit never exceeds max.poll.records, unlike the default BATCH_OPTIMIZED mode. |
| kafka_v2_12_shared_jobs | 11 | share.acquire.mode must be record_limit to enforce the ceiling strictly. |
| kafka_v2_12_shared_jobs | 15 | Share-consumer metrics use the kafka.consumer:type=consumer-share-metrics MBean family, scoped by client-id. |
| kafka_v2_12_shared_jobs | 16 | START-OFFSET is the earliest in-flight offset still being evaluated, and some later records may already be fully delivered. |
| kafka_v2_12_shared_jobs | 17 | The sample selects security.protocol=SSL. |
| kafka_v2_13_wordcount_service | 1 | The output uses String keys and Long values with Produced.with(Serdes.String(), Serdes.Long()). |
| kafka_v2_13_wordcount_service | 3 | The record-cache default is 10485760 bytes and the ordinary commit interval is 30000 ms. |
| kafka_v2_13_wordcount_service | 5 | Exactly-once lowers the default commit.interval.ms from 30000 to 100. |
| kafka_v2_13_wordcount_service | 9 | Count-output values use Serdes.Long(). |
| kafka_v2_13_wordcount_service | 10 | The migration uses org.apache.kafka.streams.StreamsBuilder rather than the Scala wrapper. |
| kafka_v2_13_wordcount_service | 11 | The Java sink must retain String key and Long value Serdes. |
| kafka_v2_13_wordcount_service | 14 | The default deserialization handler is LogAndFailExceptionHandler. |
| kafka_v2_13_wordcount_service | 14 | LogAndContinueExceptionHandler skips bad records. |
| kafka_v2_13_wordcount_service | 15 | TopologyTestDriver tests a complete topology without a Kafka cluster and supports piped input, output capture, and store inspection. |
| kafka_v2_13_wordcount_service | 18 | Count-output values use Serdes.Long(). |
| kafka_v2_13_wordcount_service | 18 | TopologyTestDriver is the broker-free whole-topology tool, rather than MockProcessorContext for one processor. |
| kafka_v2_14_dsl_catalog_join | 0 | The alice example sums to 4 as a KStream and 3 as a KTable. |
| kafka_v2_14_dsl_catalog_join | 3 | Stream records with null keys or values are ignored; table null values are tombstones. |
| kafka_v2_14_dsl_catalog_join | 7 | Default table semantics select latest by offset, not by timestamp. |
| kafka_v2_14_dsl_catalog_join | 12 | Joined names KStream-KTable join repartition topics, whereas StreamJoined names KStream-KStream join repartition topics. |
| kafka_v2_14_dsl_catalog_join | 13 | read_uncommitted is the default and exposes aborted messages; read_committed hides aborted transactional messages while including non-transactional ones. |
| kafka_v2_14_dsl_catalog_join | 15 | The demo output topic was streams-wordcount-output, configured with cleanup.policy=compact. |
| kafka_v2_14_dsl_catalog_join | 16 | A table null value is a tombstone; a stream null value causes the stream record to be ignored. |
| kafka_v2_14_dsl_catalog_join | 17 | Joined controls the KStream-KTable join repartition topic name. |
| kafka_v2_15_event_time_windows | 6 | The max-aggregator example uses 60-second wall-clock and 10-second stream-time punctuation intervals. |
| kafka_v2_15_event_time_windows | 7 | For alice values 1 then 3, the KStream sum is 4 and the KTable sum is 3. |
| kafka_v2_15_event_time_windows | 9 | The current settings are 7-minute windows and 127 seconds of grace. |
| kafka_v2_15_event_time_windows | 12 | The default read_uncommitted includes aborted messages, whereas read_committed returns only committed transactional messages plus non-transactional messages. |
| kafka_v2_15_event_time_windows | 13 | The word-count processor schedules a 1-second STREAM_TIME punctuation. |
| kafka_v2_15_event_time_windows | 14 | The current window size is 7 minutes with 127 seconds of grace. |
| kafka_v2_15_event_time_windows | 14 | The current output topic is ridge-finals-91. |
| kafka_v2_15_event_time_windows | 16 | The current grace period is 127 seconds. |
| kafka_v2_15_event_time_windows | 17 | The current destination topic is ridge-finals-91. |
| kafka_v2_15_event_time_windows | 17 | isolation.level=read_committed excludes aborted transactional output. |
| kafka_v2_16_processor_callbacks | 1 | The example processor schedules wall-clock callbacks every 60 seconds and stream-time callbacks every 10 seconds. |
| kafka_v2_16_processor_callbacks | 2 | The wall-clock example advances the driver's clock by 60 seconds to trigger output. |
| kafka_v2_16_processor_callbacks | 12 | Processor API caching compacts state-store writes but does not cache or compact forwarded records. |
| kafka_v2_16_processor_callbacks | 13 | Exactly-once changes the default commit.interval.ms from 30000 to 100. |
| kafka_v2_16_processor_callbacks | 14 | MockProcessorContext captures scheduled punctuators but does not execute them automatically. |
| kafka_v2_17_interactive_queries | 12 | The sample sets max.block.ms to 60000, which bounds blocking in send(). |
| kafka_v2_17_interactive_queries | 12 | The sample sets delivery.timeout.ms to 120000, which bounds success/failure reporting after send(). |
| kafka_v2_17_interactive_queries | 13 | Streams overrides the embedded producer's linger.ms default to 100. |
| kafka_v2_17_interactive_queries | 17 | The standalone producer linger.ms default is 5 ms, versus 100 ms for the Streams embedded producer. |
| kafka_v2_18_streams_rollout | 2 | The example store suffix changes from 0000000001 to 0000000002. |
| kafka_v2_18_streams_rollout | 6 | The minimal producer example uses transactional.id=my-app-instance-1. |
| kafka_v2_18_streams_rollout | 12 | The first controller example listens at CONTROLLER://controller1.example.com:9093. |
| kafka_v2_18_streams_rollout | 14 | The remote-query example advertises host1:4460. |
| kafka_v2_18_streams_rollout | 15 | The project's application ID is quartz-ledger-73. |
| kafka_v2_18_streams_rollout | 16 | The current count-store name is ledger-counts-amber. |
| kafka_v2_18_streams_rollout | 17 | Under group.protocol=streams, use group-level streams.num.standby.replicas rather than ignored client num.standby.replicas. |
| kafka_v2_19_tiered_archive | 7 | The default metadata-topic replication factor is 3 and minimum ISR is 2. |
| kafka_v2_19_tiered_archive | 10 | retention.ms covers local plus remote retention. |
| kafka_v2_19_tiered_archive | 12 | The combined-node sample sets both broker socket buffers to 102400 bytes. |
| kafka_v2_20_kraft_upgrade | 1 | With 4.0 brokers, 2.0 clients are incompatible, 2.1–2.8 clients are partially compatible, and 3.x clients are fully compatible. |
| kafka_v2_20_kraft_upgrade | 4 | Kafka 4.1+ supports static-to-dynamic quorum upgrades via kraft.version=1. |
| kafka_v2_20_kraft_upgrade | 7 | Controller logger changes use --bootstrap-controller with --entity-type broker-loggers and the requested TRACE logger setting. |
| kafka_v2_20_kraft_upgrade | 8 | The sample dynamic quorum has kraft.version FinalizedVersionLevel: 1; values of 1 or higher identify dynamic quorums. |
| kafka_v2_20_kraft_upgrade | 10 | The combined-node example uses /tmp/kraft-combined-logs for log.dirs. |
| kafka_v2_20_kraft_upgrade | 12 | The combined-node sample uses num.network.threads=3 and num.io.threads=8. |
| kafka_v2_20_kraft_upgrade | 12 | The sample sets socket.request.max.bytes=104857600. |
| kafka_v2_20_kraft_upgrade | 14 | Handshake v0 uses raw SASL tokens without Kafka headers, whereas v1 wraps tokens in SaslAuthenticate requests and responses. |
| kafka_v2_20_kraft_upgrade | 17 | Use --bootstrap-controller with broker-loggers for node 1 and set org.apache.kafka.raft.KafkaNetworkChannel=TRACE. |
| kafka_v2_20_kraft_upgrade | 18 | The sample identifies a dynamic quorum with kraft.version FinalizedVersionLevel: 1, and levels of 1 or higher are dynamic. |

## same_doc_new_topic 소제목

| 시나리오 | 턴 | source_turn | 페이지 | 첨부 때 물은 소제목 | 이번에 묻는 소제목 | 다른가 |
|---|---|---|---|---|---|---|
| kafka_v2_01_producer_delivery | 7 | 0 | clients/producer.md | Retries, timeouts and idempotence | Sample configuration file | 예 |
| kafka_v2_01_producer_delivery | 10 | 6 | concepts/idempotence-and-transactions.md | The transactional loop | Transaction protocol v2 (KIP-890) | 예 |
| kafka_v2_02_consumer_recovery | 7 | 0 | clients/consumer.md | Key consumer configs and defaults; Sample configuration file | Offsets and the group coordinator | 예 |
| kafka_v2_02_consumer_recovery | 14 | 1 | clients/consumer-groups-and-rebalance.md | Consumer (client) configs; Static membership | Server-side assignors | 예 |
| kafka_v2_03_cluster_bootstrap | 7 | 0 | operations/kraft-cluster-setup.md | Controllers and the quorum; Process roles | kafka-metadata-quorum.sh | 예 |
| kafka_v2_03_cluster_bootstrap | 11 | 1 | configuration/broker-configuration.md | Key broker defaults; Sample properties files | Precedence; Updating broker configs dynamically | 예 |
| kafka_v2_04_retention_rollover | 5 | 0 | concepts/storage-and-retention.md | Deletes (retention); Setting retention | Why Kafka relies on the filesystem | 예 |
| kafka_v2_04_retention_rollover | 11 | 1 | concepts/log-compaction.md | (머리말); Enabling compaction | How the log cleaner works | 예 |
| kafka_v2_05_compacted_catalog | 5 | 0 | concepts/log-compaction.md | Enabling compaction; Topic configs (server default property in parentheses) | How the log cleaner works | 예 |
| kafka_v2_05_compacted_catalog | 11 | 1 | concepts/topics-partitions-offsets.md | Partitions | Offsets | 예 |
| kafka_v2_06_tls_listeners | 7 | 0 | security/listeners-and-security-overview.md | Inter-broker and controller listeners (KRaft) | Adding security to a running cluster | 예 |
| kafka_v2_06_tls_listeners | 11 | 1 | security/ssl-encryption-and-authentication.md | 2. Hostname verification; Common pitfalls in production | PEM keys and certificates in configuration (2.7.0+) | 예 |
| kafka_v2_07_sasl_authorization | 9 | 0 | security/sasl-authentication.md | Brokers; Managing credentials; SASL/PLAIN | Authenticating with a token; Delegation tokens | 예 |
| kafka_v2_07_sasl_authorization | 10 | 5 | configuration/client-configuration.md | Producer-specific configs | Common configs (all three clients) | 예 |
| kafka_v2_08_tenant_quotas | 5 | 0 | operations/quotas-and-multi-tenancy.md | Bandwidth quotas; Client groups; Setting quotas | User spaces (namespaces) via topic naming | 예 |
| kafka_v2_08_tenant_quotas | 11 | 1 | clients/admin-api.md | Creating a client and managing topics | Security notes | 예 |
| kafka_v2_09_connect_workers | 5 | 0 | connect/overview-and-running.md | Distributed mode | Plugin discovery | 예 |
| kafka_v2_09_connect_workers | 11 | 3 | connect/rest-api-and-operations.md | Offsets (KIP-875) | Error reporting and dead letter queues | 예 |
| kafka_v2_10_connector_plugin | 7 | 0 | connect/connector-development.md | Make the plugin discoverable | Configuration validation | 예 |
| kafka_v2_10_connector_plugin | 14 | 1 | connect/overview-and-running.md | Plugin discovery; plugin.path | Distributed mode | 예 |
| kafka_v2_11_mirror_failover | 7 | 0 | operations/geo-replication-mirrormaker.md | Configuration file syntax (`connect-mirror-maker.properties`); Creating and configuring flows | Monitoring | 예 |
| kafka_v2_11_mirror_failover | 14 | 6 | connect/overview-and-running.md | Distributed mode; Key worker config defaults | plugin.path | 예 |
| kafka_v2_12_shared_jobs | 7 | 0 | clients/share-groups.md | Why share groups | Dead-letter queues (DLQ) | 예 |
| kafka_v2_12_shared_jobs | 14 | 0 | clients/share-groups.md | Why share groups | Managing share groups | 예 |
| kafka_v2_13_wordcount_service | 7 | 0 | streams/introduction-and-quickstart.md | Quickstart: run the WordCountDemo; Step 4: start the application | What it is | 예 |
| kafka_v2_13_wordcount_service | 14 | 3 | streams/configuration.md | State and caching | Error handling | 예 |
| kafka_v2_14_dsl_catalog_join | 7 | 0 | streams/dsl-api.md | KStream — record stream; KTable — changelog stream | Timestamp-based semantics with versioned tables | 예 |
| kafka_v2_14_dsl_catalog_join | 11 | 1 | streams/serdes-and-datatypes.md | Overriding defaults; Scala: migrating off kafka-streams-scala | Custom Serdes | 예 |
| kafka_v2_15_event_time_windows | 5 | 0 | streams/dsl-joins-and-windowing.md | Hopping; Tumbling | Co-partitioning | 예 |
| kafka_v2_15_event_time_windows | 11 | 1 | streams/core-concepts-and-architecture.md | Time | Fault tolerance | 예 |
| kafka_v2_16_processor_callbacks | 7 | 0 | streams/processor-api.md | Punctuation | Fault tolerance (changelogs) | 예 |
| kafka_v2_16_processor_callbacks | 14 | 1 | streams/testing.md | Full example: max value per key | Unit testing processors with MockProcessorContext | 예 |
| kafka_v2_17_interactive_queries | 5 | 0 | streams/state-stores-and-interactive-queries.md | Interactive Queries overview; Querying the entire application (remote state) | Record caches in the DSL | 예 |
| kafka_v2_17_interactive_queries | 10 | 1 | streams/topology-naming-and-description.md | Upgrade safety; What to name, and with what | Configuration; Topology description plugin (KIP-1331, Kafka 4.4+) | 예 |
| kafka_v2_18_streams_rollout | 7 | 0 | streams/running-and-rebalancing.md | Elastic scaling; How many instances? | Resetting an application | 예 |
| kafka_v2_18_streams_rollout | 11 | 1 | streams/topology-naming-and-description.md | What to name, and with what | Configuration | 예 |
| kafka_v2_19_tiered_archive | 7 | 0 | operations/tiered-storage.md | Broker configuration; Overview | RLMM configuration | 예 |
| kafka_v2_19_tiered_archive | 11 | 1 | concepts/storage-and-retention.md | Setting retention; Writes | Crash recovery | 예 |
| kafka_v2_20_kraft_upgrade | 7 | 0 | operations/zookeeper-to-kraft-migration.md | How to migrate | Dynamic log levels | 예 |
| kafka_v2_20_kraft_upgrade | 14 | 5 | reference/protocol-and-internals.md | Discovering supported versions (KIP-35, since 0.10.0.0) | SASL authentication sequence | 예 |

## update 턴

| 시나리오 | 턴 | 변경 | 영향 턴 | user 값 |
|---|---|---|---|---|
| kafka_v2_01_producer_delivery | 3 | Producer delivery budget in milliseconds: 87000 → 93000 | [9, 13] | 예 |
| kafka_v2_01_producer_delivery | 11 | Worker transactional identity: ord-cobalt-worker-7 → ord-cobalt-worker-19 | [15, 17] | 예 |
| kafka_v2_02_consumer_recovery | 4 | Recovery replay window: PT3H → PT7H | [9, 16] | 예 |
| kafka_v2_02_consumer_recovery | 10 | Projection per-poll record cap: 137 → 83 | [15, 17] | 예 |
| kafka_v2_03_cluster_bootstrap | 4 | Concurrent controller failure tolerance: two → one | [17] | 예 |
| kafka_v2_03_cluster_bootstrap | 10 | First controller explicit metadata directory: /srv/meridian/meta-47 → /mnt/aster/quorum-47 | [13, 16] | 예 |
| kafka_v2_04_retention_rollover | 4 | audit retention: 19 hours → 29 hours | [9, 13] | 예 |
| kafka_v2_04_retention_rollover | 10 | time-based segment rollover: 11 minutes → 23 minutes | [13] | 예 |
| kafka_v2_05_compacted_catalog | 4 | Catalog tombstone retention budget: 41 hours → 53 hours | [9, 13] | 예 |
| kafka_v2_05_compacted_catalog | 10 | Planned catalog partition count: 11 → 17 | [13] | 예 |
| kafka_v2_06_tls_listeners | 4 | Advertised client endpoint: quartz.dev.example:19443 → quartz.edge.example:29443 | [5, 9, 13, 17] | 예 |
| kafka_v2_06_tls_listeners | 10 | Internal controller endpoint: ctrl.quartz.example:19444 → ctrl.quartz.example:29444 | [13, 16] | 예 |
| kafka_v2_07_sasl_authorization | 3 | Fleet SASL username: weaver-73 → weaver-91 | [4, 12, 13] | 예 |
| kafka_v2_07_sasl_authorization | 11 | Authorized topic prefix: cedar.risk. → cedar.fraud. | [13, 17] | 예 |
| kafka_v2_08_tenant_quotas | 4 | Tenant producer bandwidth budget in bytes/sec per broker: 7340032 → 9437184 | [9, 13, 15, 17] | 예 |
| kafka_v2_08_tenant_quotas | 10 | Tenant quota client.id: scan-ibis-47 → scan-ibis-92 | [13, 15, 17] | 예 |
| kafka_v2_09_connect_workers | 4 | scheduled.rebalance.max.delay.ms: 41000 → 73000 | [13] | 예 |
| kafka_v2_09_connect_workers | 9 | connector name: quartz-lines-83 → quartz-lines-84 | [13] | 예 |
| kafka_v2_10_connector_plugin | 3 | Plugin root: /srv/connect/silt-plugins → /opt/ingest/silt-isolated | [15] | 예 |
| kafka_v2_10_connector_plugin | 10 | Static data_source marker: quarry-feed-23 → quarry-feed-41 | [16] | 예 |
| kafka_v2_11_mirror_failover | 4 | Selected source topic: receipts-47 → receipts-83 | [9, 13, 18] | 예 |
| kafka_v2_11_mirror_failover | 11 | Rehearsal application group: settle-lynx → console-consumer-otter-63 | [13, 17] | 예 |
| kafka_v2_12_shared_jobs | 4 | Project acquisition-lock duration in milliseconds: 42000 → 54000 | [9, 13, 18] | 예 |
| kafka_v2_12_shared_jobs | 11 | Project maximum records per poll: 23 → 19 | [13, 18] | 예 |
| kafka_v2_13_wordcount_service | 4 | Local state directory: /srv/lexicon/state-29 → /var/lib/lexicon/state-47 | [16, 18] | 예 |
| kafka_v2_13_wordcount_service | 11 | Service output topic: lexicon-counts-29 → lexicon-counts-47 | [13] | 예 |
| kafka_v2_14_dsl_catalog_join | 4 | catalog store name: catalog-cache-r7 → catalog-cache-r9 | [5, 14, 16] | 예 |
| kafka_v2_14_dsl_catalog_join | 10 | count output topic: meridian-enriched-r7 → meridian-enriched-r9 | [14, 17] | 예 |
| kafka_v2_15_event_time_windows | 4 | Window grace period: 83 seconds → 127 seconds | [9, 14, 16] | 예 |
| kafka_v2_15_event_time_windows | 10 | Final-results topic: ridge-finals-62 → ridge-finals-91 | [14, 17] | 예 |
| kafka_v2_16_processor_callbacks | 3 | Project stream-time punctuation cadence: 13 seconds → 19 seconds | [9, 16] | 예 |
| kafka_v2_16_processor_callbacks | 11 | Project wall-clock punctuation cadence: 47 seconds → 71 seconds | [16] | 예 |
| kafka_v2_17_interactive_queries | 3 | Instance RPC endpoint: iq-a:4873 → iq-a:4981 | [11, 15] | 예 |
| kafka_v2_17_interactive_queries | 9 | Queryable store name: orchid-counts-v7 → orchid-counts-v8 | [15, 17] | 예 |
| kafka_v2_18_streams_rollout | 4 | Input partition count: 13 → 17 | [5, 13, 17] | 예 |
| kafka_v2_18_streams_rollout | 10 | Count-store name before first deployment: ledger-counts-violet → ledger-counts-amber | [13, 16] | 예 |
| kafka_v2_19_tiered_archive | 4 | Local retention time: 11 hours (39600000 ms) → 7 hours (25200000 ms) | [5, 14, 16, 17] | 예 |
| kafka_v2_19_tiered_archive | 10 | Total retention time: 23 days (1987200000 ms) → 41 days (3542400000 ms) | [15, 17] | 예 |
| kafka_v2_20_kraft_upgrade | 4 | Migration destination: Kafka 4.0 → Kafka 4.1 | [13] | 예 |
| kafka_v2_20_kraft_upgrade | 11 | Migration-validation topic name: invoice-audit-73 → invoice-audit-91 | [16] | 예 |
