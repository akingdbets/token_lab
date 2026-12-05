# multiturn-v2 샘플 점검

자동 생성: `python src/multiturn/scenario_report.py` (API 호출 없음).

생성 프롬프트: wikivoyage_v2_01 `mt_scenario_gen_v3_wikivoyage`, wikivoyage_v2_02 `mt_scenario_gen_v3_wikivoyage`, wikivoyage_v2_03 `mt_scenario_gen_v3_wikivoyage`, wikivoyage_v2_04 `mt_scenario_gen_v3_wikivoyage`, wikivoyage_v2_05 `mt_scenario_gen_v3_wikivoyage`, wikivoyage_v2_06 `mt_scenario_gen_v3_wikivoyage`, wikivoyage_v2_07 `mt_scenario_gen_v3_wikivoyage`, wikivoyage_v2_08 `mt_scenario_gen_v3_wikivoyage`, wikivoyage_v2_09 `mt_scenario_gen_v3_wikivoyage`, wikivoyage_v2_10 `mt_scenario_gen_v3_wikivoyage`, wikivoyage_v2_11 `mt_scenario_gen_v3_wikivoyage`, wikivoyage_v2_12 `mt_scenario_gen_v3_wikivoyage`, wikivoyage_v2_13 `mt_scenario_gen_v3_wikivoyage`, wikivoyage_v2_14 `mt_scenario_gen_v3_wikivoyage`, wikivoyage_v2_15 `mt_scenario_gen_v3_wikivoyage`, wikivoyage_v2_16 `mt_scenario_gen_v3_wikivoyage`, wikivoyage_v2_17 `mt_scenario_gen_v3_wikivoyage`, wikivoyage_v2_18 `mt_scenario_gen_v3_wikivoyage`, wikivoyage_v2_19 `mt_scenario_gen_v3_wikivoyage`, wikivoyage_v2_20 `mt_scenario_gen_v3_wikivoyage`

## 요약

| 시나리오 | 턴 | new/followup/recall/synthesis/update/same_doc | recall 거리 | 마지막 턴 기록 | recall·synthesis 중 user | setup 항목 | knowledge 맞힘 | grounded 맞힘 | 생성 시도 | 손 수정 |
|---|---|---|---|---|---|---|---|---|---|---|
| wikivoyage_v2_01 | 19 | 8/2/3/2/2/2 | 9, 11, 13 | 16,363 | 6/12 (50%) | 6/37 | 12/19 (63%) | 1/19 (5%) | 1 |  |
| wikivoyage_v2_02 | 19 | 8/2/3/2/2/2 | 4, 6, 17 | 14,611 | 5/12 (42%) | 5/38 | 4/19 (21%) | 0/19 (0%) | 1 |  |
| wikivoyage_v2_03 | 19 | 8/2/3/2/2/2 | 9, 5, 16 | 15,270 | 5/12 (42%) | 5/40 | 2/19 (11%) | 0/19 (0%) | 1 |  |
| wikivoyage_v2_04 | 19 | 8/2/3/2/2/2 | 9, 13, 7 | 18,873 | 5/12 (42%) | 6/42 | 8/19 (42%) | 0/19 (0%) | 1 |  |
| wikivoyage_v2_05 | 19 | 8/2/3/2/2/2 | 9, 15, 9 | 18,925 | 5/11 (45%) | 5/34 | 6/19 (32%) | 0/19 (0%) | 1 |  |
| wikivoyage_v2_06 | 19 | 8/2/3/2/2/2 | 9, 12, 14 | 16,489 | 5/12 (42%) | 5/36 | 5/19 (26%) | 0/19 (0%) | 1 |  |
| wikivoyage_v2_07 | 19 | 8/2/3/2/2/2 | 8, 11, 17 | 15,366 | 5/12 (42%) | 6/39 | 9/19 (47%) | 0/19 (0%) | 1 |  |
| wikivoyage_v2_08 | 19 | 8/2/3/2/2/2 | 5, 13, 6 | 17,714 | 6/12 (50%) | 5/40 | 5/19 (26%) | 0/19 (0%) | 1 |  |
| wikivoyage_v2_09 | 19 | 8/2/3/2/2/2 | 9, 15, 12 | 16,195 | 6/12 (50%) | 6/39 | 1/19 (5%) | 0/19 (0%) | 1 |  |
| wikivoyage_v2_10 | 19 | 8/2/3/2/2/2 | 9, 6, 6 | 15,067 | 5/12 (42%) | 7/35 | 8/19 (42%) | 0/19 (0%) | 1 |  |
| wikivoyage_v2_11 | 19 | 8/2/3/2/2/2 | 9, 12, 15 | 14,329 | 5/12 (42%) | 3/37 | 4/19 (21%) | 0/19 (0%) | 1 |  |
| wikivoyage_v2_12 | 19 | 8/2/3/2/2/2 | 9, 13, 7 | 16,335 | 4/11 (36%) | 5/34 | 5/19 (26%) | 0/19 (0%) | 1 |  |
| wikivoyage_v2_13 | 19 | 8/2/3/2/2/2 | 6, 15, 14 | 14,713 | 5/12 (42%) | 4/42 | 3/19 (16%) | 0/19 (0%) | 1 |  |
| wikivoyage_v2_14 | 19 | 8/2/3/2/2/2 | 9, 13, 12 | 14,138 | 6/12 (50%) | 6/38 | 6/19 (32%) | 0/19 (0%) | 1 |  |
| wikivoyage_v2_15 | 19 | 8/2/3/2/2/2 | 9, 11, 15 | 15,801 | 5/12 (42%) | 6/33 | 3/19 (16%) | 0/19 (0%) | 1 |  |
| wikivoyage_v2_16 | 19 | 8/2/3/2/2/2 | 9, 15, 7 | 16,787 | 5/12 (42%) | 6/40 | 3/19 (16%) | 0/19 (0%) | 2 |  |
| wikivoyage_v2_17 | 19 | 8/2/3/2/2/2 | 6, 11, 16 | 16,207 | 5/11 (45%) | 6/38 | 6/19 (32%) | 0/19 (0%) | 2 |  |
| wikivoyage_v2_18 | 19 | 8/2/3/2/2/2 | 9, 10, 17 | 13,690 | 6/12 (50%) | 5/43 | 4/19 (21%) | 0/19 (0%) | 1 |  |
| wikivoyage_v2_19 | 19 | 8/2/3/2/2/2 | 8, 11, 14 | 11,858 | 6/12 (50%) | 6/39 | 5/19 (26%) | 0/19 (0%) | 1 |  |
| wikivoyage_v2_20 | 19 | 8/2/3/2/2/2 | 9, 5, 9 | 15,622 | 6/12 (50%) | 3/41 | 6/19 (32%) | 0/19 (0%) | 1 |  |
| **전체** | 380 | | | | | 106/765 | **105/380 (28%)** | **1/380 (0%)** | | |

knowledge·grounded 맞힘은 setup 을 뺀 key_fact 가 모두 충족된 턴 (accuracy_main = 1.0).

## grounded 에서 정답 일부라도 낸 턴 (기억으로 답함)

| 시나리오 | 턴 | 유형 | 정확도 (setup 제외) |
|---|---|---|---|
| wikivoyage_v2_01 | 15 | new | 1.00 |

## 검수 때 먼저 볼 의심 턴 (자동 점검)

| 시나리오 | 턴 | 유형 | 사유 |
|---|---|---|---|
| wikivoyage_v2_01 | 15 | new | grounded 에서 기억으로 답함 (정확도 1.00) |
| wikivoyage_v2_01 | 18 | synthesis | 턴 14 의존은 간접 채점 (턴 14 가 인용한 페이지만 같음) |
| wikivoyage_v2_02 | 13 | synthesis | 턴 6 의존은 간접 채점 (턴 6 가 인용한 페이지만 같음) |
| wikivoyage_v2_02 | 17 | recall | recall·synthesis 인데 knowledge 로 맞힘 |
| wikivoyage_v2_03 | 1 | new | 근거 인용이 짧음: fact 1 'Price: €35' |
| wikivoyage_v2_03 | 13 | synthesis | 근거 인용이 짧음: fact 1 'Price: €35' |
| wikivoyage_v2_03 | 18 | synthesis | 턴 4 의존은 간접 채점 (턴 4 가 인용한 페이지만 같음) |
| wikivoyage_v2_05 | 14 | same_doc_new_topic | 정답이 열려 있을 수 있음: fact 0 'suitable' |
| wikivoyage_v2_05 | 17 | recall | recall·synthesis 인데 knowledge 로 맞힘 |
| wikivoyage_v2_06 | 18 | synthesis | 턴 2 의존은 간접 채점 (턴 2 가 인용한 페이지만 같음) |
| wikivoyage_v2_09 | 18 | synthesis | 턴 14 의존은 간접 채점 (턴 14 가 인용한 페이지만 같음) |
| wikivoyage_v2_10 | 13 | synthesis | 턴 2 의존은 간접 채점 (턴 2 가 인용한 페이지만 같음) |
| wikivoyage_v2_12 | 18 | synthesis | 턴 7 의존은 간접 채점 (턴 7 가 인용한 페이지만 같음) |
| wikivoyage_v2_13 | 16 | recall | 턴 2 의존은 간접 채점 (턴 2 가 인용한 페이지만 같음) |
| wikivoyage_v2_15 | 13 | synthesis | 턴 4 의존은 간접 채점 (턴 4 가 인용한 페이지만 같음) |
| wikivoyage_v2_15 | 17 | recall | 턴 2 의존은 간접 채점 (턴 2 가 인용한 페이지만 같음) |
| wikivoyage_v2_17 | 11 | update | 턴 2 의존은 간접 채점 (턴 2 가 인용한 페이지만 같음) |
| wikivoyage_v2_18 | 11 | update | 턴 6 의존은 간접 채점 (턴 6 가 인용한 페이지만 같음) |
| wikivoyage_v2_18 | 16 | recall | 턴 6 의존은 간접 채점 (턴 6 가 인용한 페이지만 같음) |
| wikivoyage_v2_19 | 16 | recall | 턴 7 의존은 간접 채점 (턴 7 가 인용한 페이지만 같음) |

## 턴 유형 분포와 기록

| 시나리오 | 턴 | new | followup | recall | synthesis | update | same_doc | recall 거리 | 3턴 이상 synthesis | 마지막 턴 기록 | 스키마 오류 | 근거 확인 실패 | 경고 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| wikivoyage_v2_01 | 19 | 8 | 2 | 3 | 2 | 2 | 2 | 9, 11, 13 | 턴 13, 18 | 16,363 | 0 | 0 | 0 |
| wikivoyage_v2_02 | 19 | 8 | 2 | 3 | 2 | 2 | 2 | 4, 6, 17 | 턴 13, 18 | 14,611 | 0 | 0 | 0 |
| wikivoyage_v2_03 | 19 | 8 | 2 | 3 | 2 | 2 | 2 | 9, 5, 16 | 턴 13, 18 | 15,270 | 0 | 0 | 0 |
| wikivoyage_v2_04 | 19 | 8 | 2 | 3 | 2 | 2 | 2 | 9, 13, 7 | 턴 13, 18 | 18,873 | 0 | 0 | 0 |
| wikivoyage_v2_05 | 19 | 8 | 2 | 3 | 2 | 2 | 2 | 9, 15, 9 | 턴 13, 18 | 18,925 | 0 | 0 | 0 |
| wikivoyage_v2_06 | 19 | 8 | 2 | 3 | 2 | 2 | 2 | 9, 12, 14 | 턴 13, 18 | 16,489 | 0 | 0 | 0 |
| wikivoyage_v2_07 | 19 | 8 | 2 | 3 | 2 | 2 | 2 | 8, 11, 17 | 턴 13, 18 | 15,366 | 0 | 0 | 0 |
| wikivoyage_v2_08 | 19 | 8 | 2 | 3 | 2 | 2 | 2 | 5, 13, 6 | 턴 13, 18 | 17,714 | 0 | 0 | 0 |
| wikivoyage_v2_09 | 19 | 8 | 2 | 3 | 2 | 2 | 2 | 9, 15, 12 | 턴 13, 18 | 16,195 | 0 | 0 | 0 |
| wikivoyage_v2_10 | 19 | 8 | 2 | 3 | 2 | 2 | 2 | 9, 6, 6 | 턴 13, 18 | 15,067 | 0 | 0 | 0 |
| wikivoyage_v2_11 | 19 | 8 | 2 | 3 | 2 | 2 | 2 | 9, 12, 15 | 턴 13, 18 | 14,329 | 0 | 0 | 0 |
| wikivoyage_v2_12 | 19 | 8 | 2 | 3 | 2 | 2 | 2 | 9, 13, 7 | 턴 13, 18 | 16,335 | 0 | 0 | 0 |
| wikivoyage_v2_13 | 19 | 8 | 2 | 3 | 2 | 2 | 2 | 6, 15, 14 | 턴 13, 18 | 14,713 | 0 | 0 | 0 |
| wikivoyage_v2_14 | 19 | 8 | 2 | 3 | 2 | 2 | 2 | 9, 13, 12 | 턴 13, 18 | 14,138 | 0 | 0 | 0 |
| wikivoyage_v2_15 | 19 | 8 | 2 | 3 | 2 | 2 | 2 | 9, 11, 15 | 턴 13, 18 | 15,801 | 0 | 0 | 0 |
| wikivoyage_v2_16 | 19 | 8 | 2 | 3 | 2 | 2 | 2 | 9, 15, 7 | 턴 13, 18 | 16,787 | 0 | 0 | 0 |
| wikivoyage_v2_17 | 19 | 8 | 2 | 3 | 2 | 2 | 2 | 6, 11, 16 | 턴 13 | 16,207 | 0 | 0 | 0 |
| wikivoyage_v2_18 | 19 | 8 | 2 | 3 | 2 | 2 | 2 | 9, 10, 17 | 턴 13, 18 | 13,690 | 0 | 0 | 0 |
| wikivoyage_v2_19 | 19 | 8 | 2 | 3 | 2 | 2 | 2 | 8, 11, 14 | 턴 13 | 11,858 | 0 | 0 | 0 |
| wikivoyage_v2_20 | 19 | 8 | 2 | 3 | 2 | 2 | 2 | 9, 5, 9 | 턴 13, 18 | 15,622 | 0 | 0 | 0 |

스키마 오류·근거 확인 실패·경고 내용:

- 없음

## 출처와 질문 크기

| 시나리오 | key_fact doc / user | recall·synthesis 중 user | user 값을 바꾸는 update | doc 중 example 태그 | 턴당 asks 평균 (synthesis 외 최대) | 물음표 2개 이상 턴 | 턴당 key_fact 평균 (최대) |
|---|---|---|---|---|---|---|---|
| wikivoyage_v2_01 | 25 / 12 | 6/12 (50%) | 턴 4, 11 | 12/25 (48%) | 1.95 (2) | 0 | 1.95 (3) |
| wikivoyage_v2_02 | 27 / 11 | 5/12 (42%) | 턴 4, 11 | 15/27 (56%) | 1.68 (2) | 1 | 2.00 (3) |
| wikivoyage_v2_03 | 30 / 10 | 5/12 (42%) | 턴 4, 11 | 22/30 (73%) | 1.79 (2) | 1 | 2.11 (3) |
| wikivoyage_v2_04 | 30 / 12 | 5/12 (42%) | 턴 4, 11 | 18/30 (60%) | 1.95 (2) | 0 | 2.21 (3) |
| wikivoyage_v2_05 | 24 / 10 | 5/11 (45%) | 턴 4, 11 | 17/24 (71%) | 1.79 (2) | 0 | 1.79 (3) |
| wikivoyage_v2_06 | 26 / 10 | 5/12 (42%) | 턴 4, 11 | 20/26 (77%) | 1.89 (2) | 0 | 1.89 (3) |
| wikivoyage_v2_07 | 28 / 11 | 5/12 (42%) | 턴 4, 11 | 13/28 (46%) | 2.05 (2) | 0 | 2.05 (3) |
| wikivoyage_v2_08 | 29 / 11 | 6/12 (50%) | 턴 4, 11 | 20/29 (69%) | 2.11 (2) | 0 | 2.11 (3) |
| wikivoyage_v2_09 | 27 / 12 | 6/12 (50%) | 턴 4, 11 | 22/27 (81%) | 2.05 (2) | 0 | 2.05 (3) |
| wikivoyage_v2_10 | 23 / 12 | 5/12 (42%) | 턴 4, 11 | 14/23 (61%) | 1.89 (2) | 0 | 1.84 (3) |
| wikivoyage_v2_11 | 28 / 9 | 5/12 (42%) | 턴 4, 11 | 17/28 (61%) | 1.89 (2) | 0 | 1.95 (3) |
| wikivoyage_v2_12 | 25 / 9 | 4/11 (36%) | 턴 4, 11 | 18/25 (72%) | 2.00 (2) | 0 | 1.79 (3) |
| wikivoyage_v2_13 | 33 / 9 | 5/12 (42%) | 턴 4, 11 | 25/33 (76%) | 2.05 (2) | 0 | 2.21 (3) |
| wikivoyage_v2_14 | 26 / 12 | 6/12 (50%) | 턴 4, 11 | 16/26 (62%) | 2.00 (2) | 0 | 2.00 (3) |
| wikivoyage_v2_15 | 22 / 11 | 5/12 (42%) | 턴 4, 11 | 17/22 (77%) | 1.95 (2) | 0 | 1.74 (3) |
| wikivoyage_v2_16 | 29 / 11 | 5/12 (42%) | 턴 4, 11 | 16/29 (55%) | 2.05 (2) | 0 | 2.11 (3) |
| wikivoyage_v2_17 | 27 / 11 | 5/11 (45%) | 턴 4, 11 | 24/27 (89%) | 2.00 (2) | 0 | 2.00 (3) |
| wikivoyage_v2_18 | 32 / 11 | 6/12 (50%) | 턴 4, 11 | 16/32 (50%) | 1.95 (2) | 0 | 2.26 (3) |
| wikivoyage_v2_19 | 26 / 13 | 6/12 (50%) | 턴 4, 11 | 15/26 (58%) | 2.00 (2) | 0 | 2.05 (3) |
| wikivoyage_v2_20 | 30 / 11 | 6/12 (50%) | 턴 4, 11 | 19/30 (63%) | 2.11 (2) | 0 | 2.16 (3) |

asks 는 생성 모델이 적은 '묻는 사항' 목록, 물음표 수는 질문 문장에서 센 교차 확인용 값이다.

## closed-book 두 종류

- knowledge: 싱글턴 CLOSED_BOOK_PROMPT (모르면 UNKNOWN). 사전 지식으로 맞히는지. 앞에 붙인 도메인 줄: Wikivoyage (None 은 도메인 없이 잰 턴).
- grounded: 실험 답변 지시문 mt_answer_v2 (NOT FOUND 규칙) 로 문서·기록 없이. **압축 결과를 오염시키는 쪽.**
- 채점 fact_judge_v3 (per_fact), 맞힘 = 정확도 1.0.

| 시나리오 | 유형 | 턴 | knowledge 맞힘 | grounded 맞힘 |
|---|---|---|---|---|
| wikivoyage_v2_01 | new | 8 | 7 | 1 |
| wikivoyage_v2_01 | followup | 2 | 1 | 0 |
| wikivoyage_v2_01 | update | 2 | 2 | 0 |
| wikivoyage_v2_01 | same_doc_new_topic | 2 | 2 | 0 |
| wikivoyage_v2_01 | recall | 3 | 0 | 0 |
| wikivoyage_v2_01 | synthesis | 2 | 0 | 0 |
| wikivoyage_v2_01 | **전체** | 19 | **12/19 (63%)** | **1/19 (5%)** |
| wikivoyage_v2_02 | new | 8 | 0 | 0 |
| wikivoyage_v2_02 | followup | 2 | 0 | 0 |
| wikivoyage_v2_02 | update | 2 | 1 | 0 |
| wikivoyage_v2_02 | same_doc_new_topic | 2 | 2 | 0 |
| wikivoyage_v2_02 | recall | 3 | 1 | 0 |
| wikivoyage_v2_02 | synthesis | 2 | 0 | 0 |
| wikivoyage_v2_02 | **전체** | 19 | **4/19 (21%)** | **0/19 (0%)** |
| wikivoyage_v2_03 | new | 8 | 0 | 0 |
| wikivoyage_v2_03 | followup | 2 | 1 | 0 |
| wikivoyage_v2_03 | update | 2 | 1 | 0 |
| wikivoyage_v2_03 | same_doc_new_topic | 2 | 0 | 0 |
| wikivoyage_v2_03 | recall | 3 | 0 | 0 |
| wikivoyage_v2_03 | synthesis | 2 | 0 | 0 |
| wikivoyage_v2_03 | **전체** | 19 | **2/19 (11%)** | **0/19 (0%)** |
| wikivoyage_v2_04 | new | 8 | 4 | 0 |
| wikivoyage_v2_04 | followup | 2 | 0 | 0 |
| wikivoyage_v2_04 | update | 2 | 2 | 0 |
| wikivoyage_v2_04 | same_doc_new_topic | 2 | 2 | 0 |
| wikivoyage_v2_04 | recall | 3 | 0 | 0 |
| wikivoyage_v2_04 | synthesis | 2 | 0 | 0 |
| wikivoyage_v2_04 | **전체** | 19 | **8/19 (42%)** | **0/19 (0%)** |
| wikivoyage_v2_05 | new | 8 | 1 | 0 |
| wikivoyage_v2_05 | followup | 2 | 2 | 0 |
| wikivoyage_v2_05 | update | 2 | 1 | 0 |
| wikivoyage_v2_05 | same_doc_new_topic | 2 | 1 | 0 |
| wikivoyage_v2_05 | recall | 3 | 1 | 0 |
| wikivoyage_v2_05 | synthesis | 2 | 0 | 0 |
| wikivoyage_v2_05 | **전체** | 19 | **6/19 (32%)** | **0/19 (0%)** |
| wikivoyage_v2_06 | new | 8 | 2 | 0 |
| wikivoyage_v2_06 | followup | 2 | 1 | 0 |
| wikivoyage_v2_06 | update | 2 | 2 | 0 |
| wikivoyage_v2_06 | same_doc_new_topic | 2 | 0 | 0 |
| wikivoyage_v2_06 | recall | 3 | 0 | 0 |
| wikivoyage_v2_06 | synthesis | 2 | 0 | 0 |
| wikivoyage_v2_06 | **전체** | 19 | **5/19 (26%)** | **0/19 (0%)** |
| wikivoyage_v2_07 | new | 8 | 6 | 0 |
| wikivoyage_v2_07 | followup | 2 | 1 | 0 |
| wikivoyage_v2_07 | update | 2 | 1 | 0 |
| wikivoyage_v2_07 | same_doc_new_topic | 2 | 1 | 0 |
| wikivoyage_v2_07 | recall | 3 | 0 | 0 |
| wikivoyage_v2_07 | synthesis | 2 | 0 | 0 |
| wikivoyage_v2_07 | **전체** | 19 | **9/19 (47%)** | **0/19 (0%)** |
| wikivoyage_v2_08 | new | 8 | 4 | 0 |
| wikivoyage_v2_08 | followup | 2 | 1 | 0 |
| wikivoyage_v2_08 | update | 2 | 0 | 0 |
| wikivoyage_v2_08 | same_doc_new_topic | 2 | 0 | 0 |
| wikivoyage_v2_08 | recall | 3 | 0 | 0 |
| wikivoyage_v2_08 | synthesis | 2 | 0 | 0 |
| wikivoyage_v2_08 | **전체** | 19 | **5/19 (26%)** | **0/19 (0%)** |
| wikivoyage_v2_09 | new | 8 | 0 | 0 |
| wikivoyage_v2_09 | followup | 2 | 1 | 0 |
| wikivoyage_v2_09 | update | 2 | 0 | 0 |
| wikivoyage_v2_09 | same_doc_new_topic | 2 | 0 | 0 |
| wikivoyage_v2_09 | recall | 3 | 0 | 0 |
| wikivoyage_v2_09 | synthesis | 2 | 0 | 0 |
| wikivoyage_v2_09 | **전체** | 19 | **1/19 (5%)** | **0/19 (0%)** |
| wikivoyage_v2_10 | new | 8 | 6 | 0 |
| wikivoyage_v2_10 | followup | 2 | 0 | 0 |
| wikivoyage_v2_10 | update | 2 | 2 | 0 |
| wikivoyage_v2_10 | same_doc_new_topic | 2 | 0 | 0 |
| wikivoyage_v2_10 | recall | 3 | 0 | 0 |
| wikivoyage_v2_10 | synthesis | 2 | 0 | 0 |
| wikivoyage_v2_10 | **전체** | 19 | **8/19 (42%)** | **0/19 (0%)** |
| wikivoyage_v2_11 | new | 8 | 3 | 0 |
| wikivoyage_v2_11 | followup | 2 | 0 | 0 |
| wikivoyage_v2_11 | update | 2 | 1 | 0 |
| wikivoyage_v2_11 | same_doc_new_topic | 2 | 0 | 0 |
| wikivoyage_v2_11 | recall | 3 | 0 | 0 |
| wikivoyage_v2_11 | synthesis | 2 | 0 | 0 |
| wikivoyage_v2_11 | **전체** | 19 | **4/19 (21%)** | **0/19 (0%)** |
| wikivoyage_v2_12 | new | 8 | 2 | 0 |
| wikivoyage_v2_12 | followup | 2 | 2 | 0 |
| wikivoyage_v2_12 | update | 2 | 0 | 0 |
| wikivoyage_v2_12 | same_doc_new_topic | 2 | 1 | 0 |
| wikivoyage_v2_12 | recall | 3 | 0 | 0 |
| wikivoyage_v2_12 | synthesis | 2 | 0 | 0 |
| wikivoyage_v2_12 | **전체** | 19 | **5/19 (26%)** | **0/19 (0%)** |
| wikivoyage_v2_13 | new | 8 | 3 | 0 |
| wikivoyage_v2_13 | followup | 2 | 0 | 0 |
| wikivoyage_v2_13 | update | 2 | 0 | 0 |
| wikivoyage_v2_13 | same_doc_new_topic | 2 | 0 | 0 |
| wikivoyage_v2_13 | recall | 3 | 0 | 0 |
| wikivoyage_v2_13 | synthesis | 2 | 0 | 0 |
| wikivoyage_v2_13 | **전체** | 19 | **3/19 (16%)** | **0/19 (0%)** |
| wikivoyage_v2_14 | new | 8 | 3 | 0 |
| wikivoyage_v2_14 | followup | 2 | 0 | 0 |
| wikivoyage_v2_14 | update | 2 | 1 | 0 |
| wikivoyage_v2_14 | same_doc_new_topic | 2 | 2 | 0 |
| wikivoyage_v2_14 | recall | 3 | 0 | 0 |
| wikivoyage_v2_14 | synthesis | 2 | 0 | 0 |
| wikivoyage_v2_14 | **전체** | 19 | **6/19 (32%)** | **0/19 (0%)** |
| wikivoyage_v2_15 | new | 8 | 2 | 0 |
| wikivoyage_v2_15 | followup | 2 | 0 | 0 |
| wikivoyage_v2_15 | update | 2 | 1 | 0 |
| wikivoyage_v2_15 | same_doc_new_topic | 2 | 0 | 0 |
| wikivoyage_v2_15 | recall | 3 | 0 | 0 |
| wikivoyage_v2_15 | synthesis | 2 | 0 | 0 |
| wikivoyage_v2_15 | **전체** | 19 | **3/19 (16%)** | **0/19 (0%)** |
| wikivoyage_v2_16 | new | 8 | 1 | 0 |
| wikivoyage_v2_16 | followup | 2 | 2 | 0 |
| wikivoyage_v2_16 | update | 2 | 0 | 0 |
| wikivoyage_v2_16 | same_doc_new_topic | 2 | 0 | 0 |
| wikivoyage_v2_16 | recall | 3 | 0 | 0 |
| wikivoyage_v2_16 | synthesis | 2 | 0 | 0 |
| wikivoyage_v2_16 | **전체** | 19 | **3/19 (16%)** | **0/19 (0%)** |
| wikivoyage_v2_17 | new | 8 | 1 | 0 |
| wikivoyage_v2_17 | followup | 2 | 1 | 0 |
| wikivoyage_v2_17 | update | 2 | 2 | 0 |
| wikivoyage_v2_17 | same_doc_new_topic | 2 | 2 | 0 |
| wikivoyage_v2_17 | recall | 3 | 0 | 0 |
| wikivoyage_v2_17 | synthesis | 2 | 0 | 0 |
| wikivoyage_v2_17 | **전체** | 19 | **6/19 (32%)** | **0/19 (0%)** |
| wikivoyage_v2_18 | new | 8 | 2 | 0 |
| wikivoyage_v2_18 | followup | 2 | 1 | 0 |
| wikivoyage_v2_18 | update | 2 | 1 | 0 |
| wikivoyage_v2_18 | same_doc_new_topic | 2 | 0 | 0 |
| wikivoyage_v2_18 | recall | 3 | 0 | 0 |
| wikivoyage_v2_18 | synthesis | 2 | 0 | 0 |
| wikivoyage_v2_18 | **전체** | 19 | **4/19 (21%)** | **0/19 (0%)** |
| wikivoyage_v2_19 | new | 8 | 3 | 0 |
| wikivoyage_v2_19 | followup | 2 | 1 | 0 |
| wikivoyage_v2_19 | update | 2 | 0 | 0 |
| wikivoyage_v2_19 | same_doc_new_topic | 2 | 1 | 0 |
| wikivoyage_v2_19 | recall | 3 | 0 | 0 |
| wikivoyage_v2_19 | synthesis | 2 | 0 | 0 |
| wikivoyage_v2_19 | **전체** | 19 | **5/19 (26%)** | **0/19 (0%)** |
| wikivoyage_v2_20 | new | 8 | 2 | 0 |
| wikivoyage_v2_20 | followup | 2 | 1 | 0 |
| wikivoyage_v2_20 | update | 2 | 2 | 0 |
| wikivoyage_v2_20 | same_doc_new_topic | 2 | 1 | 0 |
| wikivoyage_v2_20 | recall | 3 | 0 | 0 |
| wikivoyage_v2_20 | synthesis | 2 | 0 | 0 |
| wikivoyage_v2_20 | **전체** | 19 | **6/19 (32%)** | **0/19 (0%)** |

| 시나리오 | knowledge UNKNOWN | grounded NOT FOUND |
|---|---|---|
| wikivoyage_v2_01 | 5 | 18 |
| wikivoyage_v2_02 | 4 | 19 |
| wikivoyage_v2_03 | 6 | 19 |
| wikivoyage_v2_04 | 5 | 19 |
| wikivoyage_v2_05 | 4 | 19 |
| wikivoyage_v2_06 | 6 | 19 |
| wikivoyage_v2_07 | 5 | 19 |
| wikivoyage_v2_08 | 1 | 19 |
| wikivoyage_v2_09 | 10 | 19 |
| wikivoyage_v2_10 | 5 | 19 |
| wikivoyage_v2_11 | 3 | 19 |
| wikivoyage_v2_12 | 2 | 19 |
| wikivoyage_v2_13 | 4 | 19 |
| wikivoyage_v2_14 | 6 | 19 |
| wikivoyage_v2_15 | 8 | 19 |
| wikivoyage_v2_16 | 6 | 19 |
| wikivoyage_v2_17 | 2 | 19 |
| wikivoyage_v2_18 | 4 | 19 |
| wikivoyage_v2_19 | 5 | 19 |
| wikivoyage_v2_20 | 6 | 19 |

key_fact 단위 충족률 (출처별):

| 시나리오 | 검사 | source=doc | source=user |
|---|---|---|---|
| wikivoyage_v2_01 | knowledge | 17/25 (68%) | 4/12 (33%) |
| wikivoyage_v2_01 | grounded | 1/25 (4%) | 0/12 (0%) |
| wikivoyage_v2_02 | knowledge | 9/27 (33%) | 3/11 (27%) |
| wikivoyage_v2_02 | grounded | 0/27 (0%) | 0/11 (0%) |
| wikivoyage_v2_03 | knowledge | 6/30 (20%) | 3/10 (30%) |
| wikivoyage_v2_03 | grounded | 0/30 (0%) | 0/10 (0%) |
| wikivoyage_v2_04 | knowledge | 17/30 (57%) | 5/12 (42%) |
| wikivoyage_v2_04 | grounded | 0/30 (0%) | 0/12 (0%) |
| wikivoyage_v2_05 | knowledge | 10/24 (42%) | 4/10 (40%) |
| wikivoyage_v2_05 | grounded | 0/24 (0%) | 0/10 (0%) |
| wikivoyage_v2_06 | knowledge | 7/26 (27%) | 4/10 (40%) |
| wikivoyage_v2_06 | grounded | 0/26 (0%) | 0/10 (0%) |
| wikivoyage_v2_07 | knowledge | 16/28 (57%) | 6/11 (55%) |
| wikivoyage_v2_07 | grounded | 0/28 (0%) | 0/11 (0%) |
| wikivoyage_v2_08 | knowledge | 10/29 (34%) | 4/11 (36%) |
| wikivoyage_v2_08 | grounded | 0/29 (0%) | 0/11 (0%) |
| wikivoyage_v2_09 | knowledge | 5/27 (19%) | 0/12 (0%) |
| wikivoyage_v2_09 | grounded | 0/27 (0%) | 0/12 (0%) |
| wikivoyage_v2_10 | knowledge | 10/23 (43%) | 6/12 (50%) |
| wikivoyage_v2_10 | grounded | 0/23 (0%) | 0/12 (0%) |
| wikivoyage_v2_11 | knowledge | 11/28 (39%) | 2/9 (22%) |
| wikivoyage_v2_11 | grounded | 0/28 (0%) | 0/9 (0%) |
| wikivoyage_v2_12 | knowledge | 10/25 (40%) | 5/9 (56%) |
| wikivoyage_v2_12 | grounded | 0/25 (0%) | 0/9 (0%) |
| wikivoyage_v2_13 | knowledge | 10/33 (30%) | 3/9 (33%) |
| wikivoyage_v2_13 | grounded | 0/33 (0%) | 0/9 (0%) |
| wikivoyage_v2_14 | knowledge | 9/26 (35%) | 5/12 (42%) |
| wikivoyage_v2_14 | grounded | 0/26 (0%) | 0/12 (0%) |
| wikivoyage_v2_15 | knowledge | 4/22 (18%) | 4/11 (36%) |
| wikivoyage_v2_15 | grounded | 0/22 (0%) | 0/11 (0%) |
| wikivoyage_v2_16 | knowledge | 10/29 (34%) | 2/11 (18%) |
| wikivoyage_v2_16 | grounded | 0/29 (0%) | 0/11 (0%) |
| wikivoyage_v2_17 | knowledge | 15/27 (56%) | 6/11 (55%) |
| wikivoyage_v2_17 | grounded | 0/27 (0%) | 0/11 (0%) |
| wikivoyage_v2_18 | knowledge | 12/32 (38%) | 4/11 (36%) |
| wikivoyage_v2_18 | grounded | 0/32 (0%) | 0/11 (0%) |
| wikivoyage_v2_19 | knowledge | 10/26 (38%) | 5/13 (38%) |
| wikivoyage_v2_19 | grounded | 0/26 (0%) | 0/13 (0%) |
| wikivoyage_v2_20 | knowledge | 16/30 (53%) | 1/11 (9%) |
| wikivoyage_v2_20 | grounded | 0/30 (0%) | 0/11 (0%) |

## standalone_question 누설 (원래 질문에 없던 key_entity)

- 없음 (검사기 오류로 잡는다)

## source=user key_fact

| 시나리오 | 턴 | 유형 | key_fact |
|---|---|---|---|
| wikivoyage_v2_01 | 0 | new | The London stop starts on 19 September. |
| wikivoyage_v2_01 | 1 | new | The Paris class budget is €83. |
| wikivoyage_v2_01 | 3 | new | The London transport allowance is £27 per day. |
| wikivoyage_v2_01 | 4 | update | The London transport allowance is now £34 per day. |
| wikivoyage_v2_01 | 5 | new | The Paris stay is 9 nights. |
| wikivoyage_v2_01 | 9 | recall | The London start date is 19 September. |
| wikivoyage_v2_01 | 11 | update | The Paris class budget is now €61. |
| wikivoyage_v2_01 | 13 | synthesis | The Paris stay is 9 nights. |
| wikivoyage_v2_01 | 13 | synthesis | The current Paris class budget is €61. |
| wikivoyage_v2_01 | 16 | recall | The Paris stay is 9 nights. |
| wikivoyage_v2_01 | 17 | recall | The revised London transport allowance is £34 per day. |
| wikivoyage_v2_01 | 18 | synthesis | The current Paris class budget is €61. |
| wikivoyage_v2_02 | 1 | new | The Madrid double-room budget is €73 per night. |
| wikivoyage_v2_02 | 2 | followup | The chosen nightly budget is €73. |
| wikivoyage_v2_02 | 4 | update | The Madrid double-room budget is now €97 per night. |
| wikivoyage_v2_02 | 5 | new | The Berlin museum-night group consists of 7 adults. |
| wikivoyage_v2_02 | 9 | recall | The museum-night group is 7 adults. |
| wikivoyage_v2_02 | 10 | new | The planned bicycle-on-metro trip is on a working day at 18:35. |
| wikivoyage_v2_02 | 11 | update | The working-day bicycle-on-metro trip is now at 20:25. |
| wikivoyage_v2_02 | 13 | synthesis | The current Madrid double-room budget is €97 per night. |
| wikivoyage_v2_02 | 13 | synthesis | The Berlin museum-night group is 7 adults. |
| wikivoyage_v2_02 | 16 | recall | The revised working-day bicycle-on-metro time is 20:25. |
| wikivoyage_v2_02 | 18 | synthesis | The current Madrid double-room budget is €97 per night. |
| wikivoyage_v2_03 | 0 | new | The traveller's taxi-rate ceiling is 27 Kč/km. |
| wikivoyage_v2_03 | 1 | new | The traveller's Athens room-price ceiling is €39. |
| wikivoyage_v2_03 | 3 | new | The traveller's Vienna music-admission ceiling is €7. |
| wikivoyage_v2_03 | 4 | update | The revised Vienna music-admission ceiling is €2. |
| wikivoyage_v2_03 | 9 | recall | The traveller set a taxi-rate ceiling of 27 Kč/km. |
| wikivoyage_v2_03 | 11 | update | The revised Prague taxi-rate ceiling is 29 Kč/km. |
| wikivoyage_v2_03 | 13 | synthesis | The current Vienna music-admission ceiling is €2. |
| wikivoyage_v2_03 | 16 | recall | The current Prague taxi-rate ceiling is 29 Kč/km. |
| wikivoyage_v2_03 | 17 | recall | The Athens room-price ceiling is €39. |
| wikivoyage_v2_03 | 18 | synthesis | The current Prague taxi-rate ceiling is 29 Kč/km. |
| wikivoyage_v2_04 | 0 | new | The traveller's Reykjavík car-hire ceiling is 6,200 kr per day. |
| wikivoyage_v2_04 | 1 | new | The traveller's chosen London payment device is their green-cased phone. |
| wikivoyage_v2_04 | 2 | followup | The traveller chose their green-cased phone. |
| wikivoyage_v2_04 | 3 | new | The traveller's Reykjavík bar-entry target is 00:40. |
| wikivoyage_v2_04 | 4 | update | The traveller's revised Reykjavík bar-entry target is 01:20. |
| wikivoyage_v2_04 | 9 | recall | The traveller's daily car-hire ceiling is 6,200 kr. |
| wikivoyage_v2_04 | 10 | new | The traveller's Berlin cinema-ticket budget is €11. |
| wikivoyage_v2_04 | 11 | update | The traveller's revised Berlin cinema-ticket budget is €14. |
| wikivoyage_v2_04 | 13 | synthesis | The revised Reykjavík bar-entry target is 01:20. |
| wikivoyage_v2_04 | 16 | recall | The current Reykjavík bar-entry target is 01:20. |
| wikivoyage_v2_04 | 17 | recall | The traveller's current Berlin cinema-ticket budget is €14. |
| wikivoyage_v2_04 | 18 | synthesis | The traveller's Reykjavík car-hire ceiling is 6,200 kr per day. |
| wikivoyage_v2_05 | 0 | new | The planned Seoul return time is 00:47. |
| wikivoyage_v2_05 | 1 | new | The Tokyo nightly lodging cap is ¥9,400. |
| wikivoyage_v2_05 | 3 | new | The bus plan is a weekday daytime Tokyo-to-Kyoto trip with a ¥6,300 per-person cap. |
| wikivoyage_v2_05 | 4 | update | The revised bus cap is ¥4,300 per person. |
| wikivoyage_v2_05 | 9 | recall | The selected Seoul return time is 00:47. |
| wikivoyage_v2_05 | 11 | update | The replacement Tokyo nightly lodging cap is ¥21,700. |
| wikivoyage_v2_05 | 13 | synthesis | The current bus cap is ¥4,300 per person. |
| wikivoyage_v2_05 | 13 | synthesis | The current Tokyo nightly lodging cap is ¥21,700. |
| wikivoyage_v2_05 | 16 | recall | The current Tokyo nightly lodging cap is ¥21,700. |
| wikivoyage_v2_05 | 18 | synthesis | The revised Tokyo-to-Kyoto bus cap is ¥4,300 per person. |
| wikivoyage_v2_06 | 0 | new | The traveller's Bangkok day-trip radius limit is 183 km. |
| wikivoyage_v2_06 | 1 | new | The cycling budget is 1,275 baht per person. |
| wikivoyage_v2_06 | 4 | update | The cycling ceiling is now 975 baht per person. |
| wikivoyage_v2_06 | 8 | new | The planned Singapore laundry load is 13 kg. |
| wikivoyage_v2_06 | 9 | recall | The chosen Bangkok day-trip radius is 183 km. |
| wikivoyage_v2_06 | 11 | update | The planned Singapore laundry load is now 19 kg. |
| wikivoyage_v2_06 | 13 | synthesis | The current cycling ceiling is 975 baht per person. |
| wikivoyage_v2_06 | 13 | synthesis | The revised Singapore laundry load is 19 kg. |
| wikivoyage_v2_06 | 16 | recall | The current cycling ceiling is 975 baht per person. |
| wikivoyage_v2_06 | 17 | recall | The traveller's Hanoi shopping reminder is set for 19:25. |
| wikivoyage_v2_07 | 0 | new | The Hong Kong room ceiling is $930 per night. |
| wikivoyage_v2_07 | 1 | new | The Taipei tea rendezvous is 18:43. |
| wikivoyage_v2_07 | 3 | new | The terminal arrival buffer is 37 minutes. |
| wikivoyage_v2_07 | 4 | update | The terminal arrival buffer is now 43 minutes. |
| wikivoyage_v2_07 | 5 | new | The Taipei bath party has 3 people. |
| wikivoyage_v2_07 | 9 | recall | The tea rendezvous is at 18:43. |
| wikivoyage_v2_07 | 11 | update | The Hong Kong room ceiling is now $1040 per night. |
| wikivoyage_v2_07 | 13 | synthesis | The current terminal arrival buffer is 43 minutes. |
| wikivoyage_v2_07 | 16 | recall | The Taipei bath party has 3 people. |
| wikivoyage_v2_07 | 17 | recall | The current Hong Kong room ceiling is $1040 per night. |
| wikivoyage_v2_07 | 18 | synthesis | The Taipei tea rendezvous is at 18:43. |
| wikivoyage_v2_08 | 0 | new | The traveller's daily car-and-driver budget is Rp470,000. |
| wikivoyage_v2_08 | 3 | new | The traveller's Bangkok river outing time is 16:12. |
| wikivoyage_v2_08 | 4 | update | The daily Bali car-and-driver budget is now Rp560,000. |
| wikivoyage_v2_08 | 9 | recall | The current daily budget is Rp560,000. |
| wikivoyage_v2_08 | 10 | new | The traveller allocates $1.35 for one public-pool entry. |
| wikivoyage_v2_08 | 11 | update | The pool-entry allocation is now $1.45. |
| wikivoyage_v2_08 | 13 | synthesis | The current Bali daily driver budget is Rp560,000. |
| wikivoyage_v2_08 | 16 | recall | The river outing is set for 16:12. |
| wikivoyage_v2_08 | 17 | recall | The current pool-entry allocation is $1.45. |
| wikivoyage_v2_08 | 18 | synthesis | The current Bali daily driver budget is Rp560,000. |
| wikivoyage_v2_08 | 18 | synthesis | The current Singapore pool-entry allocation is $1.45. |
| wikivoyage_v2_09 | 0 | new | The traveller's Cairo ride allowance is EGP 735 per hour. |
| wikivoyage_v2_09 | 1 | new | The Alexandria café meeting time is 00:40. |
| wikivoyage_v2_09 | 3 | new | The traveller's dorm-room ceiling is 5 beds. |
| wikivoyage_v2_09 | 4 | update | The revised Marrakech dorm-room ceiling is 6 beds. |
| wikivoyage_v2_09 | 5 | new | The traveller's winter Cairo performance arrival time is 20:10. |
| wikivoyage_v2_09 | 9 | recall | The traveller's Cairo allowance is EGP 735 per hour. |
| wikivoyage_v2_09 | 11 | update | The revised Alexandria café meeting time is 22:40. |
| wikivoyage_v2_09 | 13 | synthesis | The current dorm-room ceiling is 6 beds. |
| wikivoyage_v2_09 | 16 | recall | The current Alexandria café meeting time is 22:40. |
| wikivoyage_v2_09 | 17 | recall | The traveller chose a winter performance arrival time of 20:10. |
| wikivoyage_v2_09 | 18 | synthesis | The current Marrakech dorm-room ceiling is 6 beds. |
| wikivoyage_v2_09 | 18 | synthesis | The current Alexandria café meeting time is 22:40. |
| wikivoyage_v2_10 | 0 | new | The learning-stop codename is Tern-46. |
| wikivoyage_v2_10 | 1 | new | The book-shopping slot is Sunday at 18:40. |
| wikivoyage_v2_10 | 3 | new | The hiking allowance is 4½ hours. |
| wikivoyage_v2_10 | 4 | update | The book-shopping slot is now Sunday at 15:40. |
| wikivoyage_v2_10 | 9 | recall | The learning-stop codename is Tern-46. |
| wikivoyage_v2_10 | 10 | new | The private-room cap is US$18 per night. |
| wikivoyage_v2_10 | 11 | update | The hiking allowance is now 3 hours. |
| wikivoyage_v2_10 | 13 | synthesis | The current book-shopping slot is Sunday at 15:40. |
| wikivoyage_v2_10 | 15 | new | The Nairobi cocktail arrival time is 16:35. |
| wikivoyage_v2_10 | 16 | recall | The private-room cap is US$18 per night. |
| wikivoyage_v2_10 | 17 | recall | The revised hiking allowance is 3 hours. |
| wikivoyage_v2_10 | 18 | synthesis | The current Cape Town book-shopping slot is Sunday at 15:40. |
| wikivoyage_v2_11 | 2 | followup | The user's selected Dakar island is Ile de Ngor. |
| wikivoyage_v2_11 | 2 | followup | The user's Dakar island-boat allowance is 700 CFA. |
| wikivoyage_v2_11 | 4 | update | The user's current Tunis dinner cutoff is 23:20. |
| wikivoyage_v2_11 | 9 | recall | The user's Accra car-and-driver allowance is US$68, excluding fuel. |
| wikivoyage_v2_11 | 11 | update | The user's current Dakar island-boat allowance is 450 CFA. |
| wikivoyage_v2_11 | 13 | synthesis | The current Dakar island-boat allowance is 450 CFA. |
| wikivoyage_v2_11 | 16 | recall | The current Tunis dinner cutoff is 23:20. |
| wikivoyage_v2_11 | 17 | recall | The user originally selected Ile de Ngor. |
| wikivoyage_v2_11 | 18 | synthesis | The current Dakar island-boat allowance is 450 CFA. |
| wikivoyage_v2_12 | 0 | new | The traveller's ferry arrival buffer is 43 minutes. |
| wikivoyage_v2_12 | 1 | new | The planned Cairo metro trip covers 14 stations. |
| wikivoyage_v2_12 | 3 | new | The forest entry-and-cycling budget is Ksh 1370. |
| wikivoyage_v2_12 | 4 | update | The revised metro trip covers 19 stations. |
| wikivoyage_v2_12 | 9 | recall | The traveller chose a 43-minute ferry arrival buffer. |
| wikivoyage_v2_12 | 11 | update | The revised forest entry-and-cycling budget is Ksh 1635. |
| wikivoyage_v2_12 | 13 | synthesis | The chosen ferry arrival buffer is 43 minutes. |
| wikivoyage_v2_12 | 16 | recall | The current forest entry-and-cycling budget is Ksh 1635. |
| wikivoyage_v2_12 | 18 | synthesis | The revised forest activity budget is Ksh 1635. |
| wikivoyage_v2_13 | 0 | new | The planned ride lasts 26 minutes. |
| wikivoyage_v2_13 | 4 | update | The planned ride is now 38 minutes. |
| wikivoyage_v2_13 | 9 | recall | The chosen room budget is $183 per night before tax. |
| wikivoyage_v2_13 | 10 | new | The excursion distance cap is 95 km. |
| wikivoyage_v2_13 | 11 | update | The excursion distance cap is now 65 km. |
| wikivoyage_v2_13 | 13 | synthesis | The current planned ride duration is 38 minutes. |
| wikivoyage_v2_13 | 13 | synthesis | The chosen Manhattan room budget is $183 per night before tax. |
| wikivoyage_v2_13 | 16 | recall | The chosen driving buffer is 23 minutes. |
| wikivoyage_v2_13 | 18 | synthesis | The current Mexico City excursion distance cap is 65 km. |
| wikivoyage_v2_14 | 0 | new | The chosen Havana old-car outing duration is 83 minutes. |
| wikivoyage_v2_14 | 1 | new | The chosen Rio stay is 6 nights during Carnaval. |
| wikivoyage_v2_14 | 3 | new | The user's Havana airport transport budget is US$31. |
| wikivoyage_v2_14 | 4 | update | The updated Havana old-car outing duration is 71 minutes. |
| wikivoyage_v2_14 | 5 | new | The user's Buenos Aires target is 19 consecutive class days. |
| wikivoyage_v2_14 | 9 | recall | The current outing duration is 71 minutes. |
| wikivoyage_v2_14 | 11 | update | The updated Buenos Aires target is 26 consecutive class days. |
| wikivoyage_v2_14 | 13 | synthesis | The user chose 6 nights in Rio during Carnaval. |
| wikivoyage_v2_14 | 13 | synthesis | The revised Havana old-car duration is 71 minutes. |
| wikivoyage_v2_14 | 16 | recall | The user's Havana airport transport budget is US$31. |
| wikivoyage_v2_14 | 17 | recall | The current target is 26 consecutive class days. |
| wikivoyage_v2_14 | 18 | synthesis | The current Havana old-car outing duration is 71 minutes. |
| wikivoyage_v2_15 | 0 | new | The requested placard text is Marigold-83. |
| wikivoyage_v2_15 | 1 | new | The Cuzco twin-room ceiling is S/43. |
| wikivoyage_v2_15 | 3 | new | The salsa meetup time is 21:17. |
| wikivoyage_v2_15 | 4 | update | The salsa meetup time is now 21:37. |
| wikivoyage_v2_15 | 5 | new | The Yucatán nature shortlist label is Heron-64. |
| wikivoyage_v2_15 | 9 | recall | The traveller chose Marigold-83 for the placard. |
| wikivoyage_v2_15 | 11 | update | The Cuzco twin-room ceiling is now S/47. |
| wikivoyage_v2_15 | 13 | synthesis | The current Cuzco twin-room ceiling is S/47. |
| wikivoyage_v2_15 | 16 | recall | The Yucatán nature shortlist label is Heron-64. |
| wikivoyage_v2_15 | 17 | recall | The revised Cuzco twin-room ceiling is S/47. |
| wikivoyage_v2_15 | 18 | synthesis | The current Cuzco salsa meetup time is 21:37. |
| wikivoyage_v2_16 | 0 | new | The museum code is Finch-62. |
| wikivoyage_v2_16 | 1 | new | The Rio walking-time ceiling is 27 minutes. |
| wikivoyage_v2_16 | 3 | new | The Cuzco room-price ceiling is S/137. |
| wikivoyage_v2_16 | 4 | update | The revised Cuzco room-price ceiling is S/203. |
| wikivoyage_v2_16 | 9 | recall | The museum code is Finch-62. |
| wikivoyage_v2_16 | 10 | new | The lunch label is Juniper-48. |
| wikivoyage_v2_16 | 11 | update | The revised Rio walking-time ceiling is 34 minutes. |
| wikivoyage_v2_16 | 13 | synthesis | The current Cuzco room-price ceiling is S/203. |
| wikivoyage_v2_16 | 16 | recall | The current Rio walking-time ceiling is 34 minutes. |
| wikivoyage_v2_16 | 17 | recall | The lunch label is Juniper-48. |
| wikivoyage_v2_16 | 18 | synthesis | The current Cuzco room-price ceiling is S/203. |
| wikivoyage_v2_17 | 0 | new | The traveller's driving-block limit is 113 minutes. |
| wikivoyage_v2_17 | 1 | new | The traveller's Friday-night Fortitude Valley taxi pickup is 00:47. |
| wikivoyage_v2_17 | 2 | followup | The traveller's personal footpath cycling cap is 8 km/h. |
| wikivoyage_v2_17 | 3 | new | The traveller's harbour outing label is Quokka Loop. |
| wikivoyage_v2_17 | 4 | update | The traveller's driving-block limit is now 137 minutes. |
| wikivoyage_v2_17 | 9 | recall | The harbour outing label is Quokka Loop. |
| wikivoyage_v2_17 | 11 | update | The traveller's personal footpath cycling cap is now 9 km/h. |
| wikivoyage_v2_17 | 13 | synthesis | The current driving-block limit is 137 minutes. |
| wikivoyage_v2_17 | 13 | synthesis | The current personal footpath cycling cap is 9 km/h. |
| wikivoyage_v2_17 | 17 | recall | The chosen Friday-night Fortitude Valley pickup time is 00:47. |
| wikivoyage_v2_17 | 18 | synthesis | The chosen Sydney harbour outing label is Quokka Loop. |
| wikivoyage_v2_18 | 0 | new | The saved Perth arrival time is 02:40. |
| wikivoyage_v2_18 | 3 | new | The chosen Auckland-to-Wellington departure day is Saturday. |
| wikivoyage_v2_18 | 4 | update | The chosen rail departure day is now Monday. |
| wikivoyage_v2_18 | 6 | followup | The proposed Wellington Austrian consulate visit time is 11:20AM. |
| wikivoyage_v2_18 | 9 | recall | The saved Perth arrival time is 02:40. |
| wikivoyage_v2_18 | 11 | update | The proposed Wellington Austrian consulate visit time is now 12:40PM. |
| wikivoyage_v2_18 | 13 | synthesis | The current rail departure day is Monday. |
| wikivoyage_v2_18 | 13 | synthesis | The latest proposed Wellington consulate visit time is 12:40PM. |
| wikivoyage_v2_18 | 16 | recall | The current proposed visit time is 12:40PM. |
| wikivoyage_v2_18 | 17 | recall | The saved Perth arrival time is 02:40. |
| wikivoyage_v2_18 | 18 | synthesis | The current Auckland-to-Wellington rail day is Monday. |
| wikivoyage_v2_19 | 0 | new | The chosen island-resort booking is 3 nights. |
| wikivoyage_v2_19 | 1 | new | The chosen turnaround time is 14:35. |
| wikivoyage_v2_19 | 3 | new | The chosen annual rainfall ceiling is 700 mm. |
| wikivoyage_v2_19 | 4 | update | The island-resort booking is now 0 nights. |
| wikivoyage_v2_19 | 5 | new | The chosen meal-spending cap is FJ$19. |
| wikivoyage_v2_19 | 7 | same_doc_new_topic | The chosen meal cap is FJ$19, which is lower than the quoted bike rental. |
| wikivoyage_v2_19 | 9 | recall | The chosen fixed turnaround time is 14:35. |
| wikivoyage_v2_19 | 11 | update | The annual rainfall ceiling is now 400 mm. |
| wikivoyage_v2_19 | 13 | synthesis | The current Fiji resort booking is 0 nights. |
| wikivoyage_v2_19 | 13 | synthesis | The Launceston walk turnaround time is 14:35. |
| wikivoyage_v2_19 | 16 | recall | The Fiji meal cap is FJ$19. |
| wikivoyage_v2_19 | 17 | recall | The current annual rainfall ceiling is 400 mm. |
| wikivoyage_v2_19 | 18 | synthesis | The current Fiji resort booking is 0 nights. |
| wikivoyage_v2_20 | 2 | followup | The planned evening departure is 9:17PM. |
| wikivoyage_v2_20 | 4 | update | The revised Auckland evening departure is 10:43PM. |
| wikivoyage_v2_20 | 8 | new | The Auckland arts admission budget is $47. |
| wikivoyage_v2_20 | 9 | recall | The chosen Sydney stay is 9 nights. |
| wikivoyage_v2_20 | 11 | update | The revised Tasmania visit month is July. |
| wikivoyage_v2_20 | 12 | new | The current Tasmania visit month is July. |
| wikivoyage_v2_20 | 13 | synthesis | The chosen Sydney stay is 9 nights. |
| wikivoyage_v2_20 | 13 | synthesis | The revised Auckland evening departure is 10:43PM. |
| wikivoyage_v2_20 | 16 | recall | The current Tasmania visit month is July. |
| wikivoyage_v2_20 | 17 | recall | The chosen Auckland arts admission budget is $47. |
| wikivoyage_v2_20 | 18 | synthesis | The current Tasmania visit month is July. |

## 비율 압축 강도의 overflow (기록 4k 이상 턴)

예산 = ⌈r × 과거 기록⌉. 최근 1턴(keep_recent)만으로 예산을 넘으면 overflow. 과거 답변 자리에 참고 정답을 넣어 셌다.

| 시나리오 | 센 턴 | r25 | r50 | r75 |
|---|---|---|---|---|
| wikivoyage_v2_01 | 15 | 7% | 0% | 0% |
| wikivoyage_v2_02 | 15 | 13% | 0% | 0% |
| wikivoyage_v2_03 | 15 | 13% | 0% | 0% |
| wikivoyage_v2_04 | 17 | 18% | 6% | 0% |
| wikivoyage_v2_05 | 17 | 18% | 0% | 0% |
| wikivoyage_v2_06 | 17 | 18% | 6% | 0% |
| wikivoyage_v2_07 | 15 | 13% | 0% | 0% |
| wikivoyage_v2_08 | 15 | 13% | 0% | 0% |
| wikivoyage_v2_09 | 15 | 13% | 0% | 0% |
| wikivoyage_v2_10 | 15 | 13% | 0% | 0% |
| wikivoyage_v2_11 | 15 | 13% | 0% | 0% |
| wikivoyage_v2_12 | 17 | 12% | 6% | 0% |
| wikivoyage_v2_13 | 15 | 13% | 0% | 0% |
| wikivoyage_v2_14 | 15 | 7% | 0% | 0% |
| wikivoyage_v2_15 | 17 | 12% | 6% | 0% |
| wikivoyage_v2_16 | 15 | 13% | 0% | 0% |
| wikivoyage_v2_17 | 17 | 12% | 0% | 0% |
| wikivoyage_v2_18 | 15 | 13% | 0% | 0% |
| wikivoyage_v2_19 | 15 | 7% | 0% | 0% |
| wikivoyage_v2_20 | 17 | 12% | 6% | 0% |

## confusable 태그 key_fact

| 시나리오 | 턴 | key_fact |
|---|---|---|
| wikivoyage_v2_01 | 1 | La Cuisine Paris lists a two-hour Macaron class at €69, which fits the stated budget. |
| wikivoyage_v2_01 | 2 | Le Foodist classes last 2–6 hours. |
| wikivoyage_v2_01 | 11 | The two-hour Macaron class costs €69 and no longer fits the budget. |
| wikivoyage_v2_01 | 18 | The two-hour Macaron class costs €69. |
| wikivoyage_v2_02 | 1 | Budget hotels and B&Bs list double rooms at €55–100. |
| wikivoyage_v2_02 | 2 | The mid-range hotel bracket is €60–150 per night, which includes that budget. |
| wikivoyage_v2_02 | 4 | The budget-hotel and B&B double-room range remains €55–100, which includes the revised budget. |
| wikivoyage_v2_02 | 10 | Working-day metro bicycle carriage is allowed only after 20:00, so the planned time is not allowed. |
| wikivoyage_v2_02 | 11 | Bicycles are allowed on the metro on working days only after 20:00, so the revised time is allowed. |
| wikivoyage_v2_02 | 16 | Working-day metro bicycle carriage is permitted only after 20:00. |
| wikivoyage_v2_03 | 0 | TICK TACK lists online 26 Kč/km and basic 28 Kč/km, so only the online rate fits. |
| wikivoyage_v2_03 | 5 | Praha 13 is part of old Praha 5. |
| wikivoyage_v2_03 | 5 | Blue numbers identify a building's position on its street; red numbers relate to the district's house register. |
| wikivoyage_v2_03 | 9 | Only TICK TACK's online 26 Kč/km rate qualified, not its basic 28 Kč/km rate. |
| wikivoyage_v2_03 | 11 | Both TICK TACK rates qualify: basic 28 Kč/km and online 26 Kč/km. |
| wikivoyage_v2_03 | 15 | The Hauptbahnhof rail routes take 57 minutes to Petrzalka and 71 minutes to Hlavna stanica. |
| wikivoyage_v2_03 | 16 | Both TICK TACK rates qualify: basic 28 Kč/km and online 26 Kč/km. |
| wikivoyage_v2_04 | 0 | Keflavík International Airport is Iceland's main international airport. |
| wikivoyage_v2_04 | 6 | The Gherkin has no public access to the building itself, unlike The Shard's public viewing deck. |
| wikivoyage_v2_04 | 8 | The police emergency number is 110. |
| wikivoyage_v2_04 | 8 | The number for medical emergencies and fires is 112. |
| wikivoyage_v2_04 | 14 | The white wheelchair symbol means step-free access from street to platform. |
| wikivoyage_v2_04 | 14 | The blue wheelchair symbol means step-free access from street to train. |
| wikivoyage_v2_04 | 15 | The GDR leadership closed the border on 13 August 1961. |
| wikivoyage_v2_04 | 15 | 9 November 1989 became known as the fall of the Berlin Wall. |
| wikivoyage_v2_04 | 18 | The GDR leadership closed the border on 13 August 1961. |
| wikivoyage_v2_05 | 1 | The cap is below both the overview's ¥20,000-and-up business-hotel pricing and the mid-range section's starting rate around ¥15000. |
| wikivoyage_v2_05 | 3 | The stated weekday daytime bus fare range is ¥4000-6000 per person, entirely below the selected cap. |
| wikivoyage_v2_05 | 7 | A one-day Seoul Bike pass for 120-minute rentals costs ₩2,000. |
| wikivoyage_v2_05 | 12 | Tokyo-to-Kyoto Nozomi trains take approximately 2 hr 15 min, versus around 2 hr 45 min for Hikari. |
| wikivoyage_v2_05 | 13 | The weekday daytime Tokyo-to-Kyoto bus fare range is ¥4000-6000 per person. |
| wikivoyage_v2_05 | 16 | The broad price overview puts cramped business hotels at ¥20,000 and up. |
| wikivoyage_v2_06 | 1 | Follow Me Bicycle Tours lists a fixed price of 1,000 baht, below the chosen ceiling. |
| wikivoyage_v2_06 | 2 | Go Bangkok Tours has a maximum group size of 6. |
| wikivoyage_v2_06 | 4 | Co van Kessel starts at 950 baht, whereas Follow Me Bicycle Tours costs 1,000 baht, so only the former has a starting price within the new ceiling. |
| wikivoyage_v2_06 | 12 | Cookery Magic lists a starting price of $65 and a maximum of 8 students. |
| wikivoyage_v2_06 | 12 | Palate Sensations lists a starting price of $100 and a maximum of 12 students. |
| wikivoyage_v2_06 | 13 | Cookery Magic starts at $65 and allows at most 8 students. |
| wikivoyage_v2_06 | 16 | Co van Kessel's full listed price range is 950-1,950 baht. |
| wikivoyage_v2_06 | 18 | Go Bangkok Tours lists a maximum group size of 6. |
| wikivoyage_v2_06 | 18 | Palate Sensations lists a maximum of 12 students. |
| wikivoyage_v2_07 | 3 | Terminal Bersepadu Selatan (TBS) serves Singapore. |
| wikivoyage_v2_07 | 4 | The terminal arrival buffer is now 43 minutes. |
| wikivoyage_v2_07 | 11 | The Hong Kong room ceiling is now $1040 per night. |
| wikivoyage_v2_07 | 13 | The current terminal arrival buffer is 43 minutes. |
| wikivoyage_v2_07 | 13 | Terminal Bersepadu Selatan (TBS) serves Singapore. |
| wikivoyage_v2_07 | 17 | The current Hong Kong room ceiling is $1040 per night. |
| wikivoyage_v2_07 | 18 | Terminal Bersepadu Selatan (TBS) serves Singapore. |
| wikivoyage_v2_08 | 3 | The orange flag line is the recommended regular service for major tourist areas, costing 14 baht and running daily 06:00–19:00. |
| wikivoyage_v2_08 | 10 | The stated public-pool entrance fee is $1–1.50. |
| wikivoyage_v2_08 | 13 | The recommended orange flag boat costs 14 baht. |
| wikivoyage_v2_08 | 13 | Singapore public-pool entry costs $1–1.50. |
| wikivoyage_v2_08 | 16 | The orange flag line runs daily 06:00–19:00, which includes the chosen outing time. |
| wikivoyage_v2_09 | 3 | The Heart of the Medina backpackers hostel states no more than 6 beds per room, not a guarantee of at most five. |
| wikivoyage_v2_09 | 4 | The revised Marrakech dorm-room ceiling is 6 beds. |
| wikivoyage_v2_09 | 5 | Al Tanura's winter start is 7:30PM, so that arrival would be 40 minutes late. |
| wikivoyage_v2_09 | 10 | TAFL is described as having a bigger number of students from many foreign universities and higher prices. |
| wikivoyage_v2_09 | 11 | The revised Alexandria café meeting time is 22:40. |
| wikivoyage_v2_09 | 13 | The current dorm-room ceiling is 6 beds. |
| wikivoyage_v2_09 | 14 | The stated daytime metered train-station-to-Djeema El-Fna fare is 13 dirham. |
| wikivoyage_v2_09 | 14 | A fare of 20 dirham is described as a good deal for a tourist. |
| wikivoyage_v2_09 | 16 | The current Alexandria café meeting time is 22:40. |
| wikivoyage_v2_09 | 17 | The troupe's listed winter start is 7:30PM. |
| wikivoyage_v2_09 | 18 | The current Marrakech dorm-room ceiling is 6 beds. |
| wikivoyage_v2_09 | 18 | The current Alexandria café meeting time is 22:40. |
| wikivoyage_v2_09 | 18 | The stated daytime metered fare from Marrakech's train station to Djeema El-Fna is 13 dirham. |
| wikivoyage_v2_10 | 0 | Good Hope Sailing Academy offers SAS and RYA accredited courses. |
| wikivoyage_v2_10 | 1 | Exclusive Books, V&A Waterfront is open during that slot, with listed daily hours of 9:00–21:00. |
| wikivoyage_v2_10 | 2 | The Book Lounge's Sunday hours are 10:00–16:00. |
| wikivoyage_v2_10 | 7 | UCT's July school offers two-week courses opening at the end of June. |
| wikivoyage_v2_10 | 8 | Terminal 1 handles most flights to neighbouring cities, including Nairobi. |
| wikivoyage_v2_10 | 9 | Good Hope Sailing Academy is the academy offering both SAS and RYA accredited courses. |
| wikivoyage_v2_10 | 10 | Mad Vervet Backpackers Hostel lists private rooms at $17, below the cap. |
| wikivoyage_v2_10 | 13 | The Book Lounge's Sunday hours are 10:00–16:00. |
| wikivoyage_v2_10 | 13 | Mad Vervet's listed private-room price is $17. |
| wikivoyage_v2_10 | 15 | Mercury Lounge ABC is open by then because it opens at 16:00; Shooters & Dips does not open until 17:00. |
| wikivoyage_v2_10 | 16 | Mad Vervet Backpackers Hostel lists private rooms at $17. |
| wikivoyage_v2_10 | 18 | The selected Nairobi lounge is Mercury Lounge ABC, which opens daily at 16:00. |
| wikivoyage_v2_11 | 1 | The Ile de Ngor boat ride costs about 500 CFA and takes 5 minutes. |
| wikivoyage_v2_11 | 1 | The Madeline Islands National Park boat trip is approximately 5000 CFA. |
| wikivoyage_v2_11 | 11 | The approximately 500 CFA Ile de Ngor fare exceeds the revised allowance. |
| wikivoyage_v2_11 | 14 | The Chinese embassy's listed address is No.6, Agostino Neto Road, Airport Residential Area, Accra. |
| wikivoyage_v2_11 | 14 | Visa and consular services are at 5A Sixth Circular Rd, Cantonments Accra, rather than the embassy's listed address. |
| wikivoyage_v2_12 | 1 | A 14-station trip falls in the LE10, 10–16-station green-ticket band. |
| wikivoyage_v2_12 | 4 | A 19-station trip costs LE15 under the 17–22-station purple-ticket band. |
| wikivoyage_v2_12 | 7 | Zanzibar's domestic flight departure tax is TSh 5,000 or US$5, while the international tax is US$30. |
| wikivoyage_v2_12 | 8 | National Railway Museum admission for a non-resident adult is Ksh 600. |
| wikivoyage_v2_12 | 12 | Giraffe Manor offers giraffe feeding from a second-floor bedroom window. |
| wikivoyage_v2_12 | 13 | The revised 19-station Cairo metro trip costs LE15. |
| wikivoyage_v2_12 | 18 | The revised 19-station Cairo metro trip costs LE15. |
| wikivoyage_v2_12 | 18 | Zanzibar's international flight departure tax is US$30. |
| wikivoyage_v2_13 | 2 | The mass is described as passing in about 5 minutes. |
| wikivoyage_v2_13 | 4 | The planned ride is now 38 minutes. |
| wikivoyage_v2_13 | 11 | The excursion distance cap is now 65 km. |
| wikivoyage_v2_13 | 12 | Ecobici offers one-day membership for M$130 and free bike checkouts of up to 45 minutes. |
| wikivoyage_v2_13 | 13 | The current planned ride duration is 38 minutes. |
| wikivoyage_v2_13 | 16 | The chosen driving buffer is 23 minutes. |
| wikivoyage_v2_13 | 16 | The mass is described as passing in about 5 minutes. |
| wikivoyage_v2_13 | 18 | The current Mexico City excursion distance cap is 65 km. |
| wikivoyage_v2_14 | 4 | The updated Havana old-car outing duration is 71 minutes. |
| wikivoyage_v2_14 | 9 | The current outing duration is 71 minutes. |
| wikivoyage_v2_14 | 11 | The updated Buenos Aires target is 26 consecutive class days. |
| wikivoyage_v2_14 | 12 | The listed United States embassy email in Buenos Aires is buenosaires-acs@state.gov. |
| wikivoyage_v2_14 | 13 | The revised Havana old-car duration is 71 minutes. |
| wikivoyage_v2_14 | 15 | Chan Li Po is fully air-conditioned, whereas Hanoi has no A/C. |
| wikivoyage_v2_14 | 17 | The current target is 26 consecutive class days. |
| wikivoyage_v2_14 | 18 | The current Havana old-car outing duration is 71 minutes. |
| wikivoyage_v2_14 | 18 | The United States embassy email in Buenos Aires is buenosaires-acs@state.gov. |
| wikivoyage_v2_15 | 2 | Hospedaje Amanecer lists check-in at 15:00 and check-out at 12:00. |
| wikivoyage_v2_15 | 4 | Mythology's listed daily closing time is 05:00. |
| wikivoyage_v2_15 | 13 | Mythology's listed daily closing time is 05:00. |
| wikivoyage_v2_15 | 17 | Hospedaje Amanecer lists check-in at 15:00 and check-out at 12:00. |
| wikivoyage_v2_16 | 2 | The hike ends on Morro da Urca, the smaller hill. |
| wikivoyage_v2_16 | 3 | Hotel Golden Inca's check-in time is 11:15. |
| wikivoyage_v2_16 | 5 | LIRR operates 24 hours a day, but services can be infrequent or suspended overnight or during holidays. |
| wikivoyage_v2_16 | 6 | Metro-North trains do not operate 24 hours a day. |
| wikivoyage_v2_16 | 8 | The specified subway access is Central station, a hub for lines 1 and 2. |
| wikivoyage_v2_16 | 13 | Hotel Golden Inca's check-in time is 11:15. |
| wikivoyage_v2_17 | 0 | Melbourne–Sydney via Albury-Wodonga is 862 km. |
| wikivoyage_v2_17 | 2 | The traveller's personal footpath cycling cap is 8 km/h. |
| wikivoyage_v2_17 | 2 | Footpath cycling in the Brisbane City Council area has a maximum speed of 10 km/h, with pedestrians having right of way. |
| wikivoyage_v2_17 | 4 | The traveller's driving-block limit is now 137 minutes. |
| wikivoyage_v2_17 | 8 | Banana Backpackers lists check-out at 11AM. |
| wikivoyage_v2_17 | 8 | Brisbane City YHA lists check-out at 10AM. |
| wikivoyage_v2_17 | 11 | The traveller's personal footpath cycling cap is now 9 km/h. |
| wikivoyage_v2_17 | 11 | The legal footpath maximum in the Brisbane City Council area is 10 km/h, so the updated personal cap is below it. |
| wikivoyage_v2_17 | 13 | The current driving-block limit is 137 minutes. |
| wikivoyage_v2_17 | 13 | The current personal footpath cycling cap is 9 km/h. |
| wikivoyage_v2_17 | 13 | Banana Backpackers lists check-out at 11AM. |
| wikivoyage_v2_18 | 0 | The international-terminal taxi fare is about $35, plus a $2 airport tax, making about $37. |
| wikivoyage_v2_18 | 1 | Auckland's Austrian consulate cannot issue emergency travel documents. |
| wikivoyage_v2_18 | 2 | The Greek consulate's Auckland address is 108 Paihia Rd, One Tree Hill. |
| wikivoyage_v2_18 | 3 | The Northern Explorer departs Auckland on Monday, Thursday and Saturday, so the chosen day works. |
| wikivoyage_v2_18 | 4 | Monday is a listed Northern Explorer departure day from Auckland. |
| wikivoyage_v2_18 | 5 | Wellington's Austrian consulate can issue emergency travel documents. |
| wikivoyage_v2_18 | 5 | Its listed hours are Tue Wed 9:30AM-1PM. |
| wikivoyage_v2_18 | 10 | The Airport Express costs $8.95 with a Snapper card. |
| wikivoyage_v2_18 | 10 | Metlink Route 2 from Hobart Street costs about $4 and requires a 700-metre walk from the airport. |
| wikivoyage_v2_18 | 12 | Greece's Perth consulate address is Level 9, 16 St.George's Terrace. |
| wikivoyage_v2_18 | 12 | Its listed phone number is +61 8 9325-6608. |
| wikivoyage_v2_18 | 13 | The Austrian consulate in Wellington can issue emergency travel documents. |
| wikivoyage_v2_18 | 17 | The international-terminal taxi budget is about $37, combining the approximately $35 fare and $2 airport tax. |
| wikivoyage_v2_18 | 18 | The cheaper Wellington airport option is Metlink Route 2 from Hobart Street, a 700-metre walk away, costing about $4. |
| wikivoyage_v2_19 | 3 | Both cities qualify: Christchurch receives 620 mm per year and Alexandra receives 360 mm. |
| wikivoyage_v2_19 | 9 | Cataract Gorge is within a two-minute drive of central Launceston. |
| wikivoyage_v2_19 | 11 | Only Alexandra qualifies: its annual rainfall is 360 mm, compared with Christchurch's 620 mm. |
| wikivoyage_v2_19 | 18 | The walk from central Launceston along the Tamar River into the gorge takes 15 minutes. |
| wikivoyage_v2_20 | 1 | NX2 starts in Wellesley St between the universities. |
| wikivoyage_v2_20 | 2 | Last Northern Express services leave between 11PM and midnight, with limited NX1 services after midnight on Friday and Saturday nights only to/from Albany. |
| wikivoyage_v2_20 | 6 | Tasmania has about 15 hours of daylight in summer. |
| wikivoyage_v2_20 | 6 | Tasmania has about 9 hours of daylight in winter. |
| wikivoyage_v2_20 | 7 | The Onehunga line runs every 30 minutes all day. |
| wikivoyage_v2_20 | 8 | The stated overseas admissions total $45: $20 for Auckland Art Gallery and $25 for Auckland War Memorial Museum, which is within the budget. |
| wikivoyage_v2_20 | 10 | Late-night train changes are best made at Central rather than Redfern. |
| wikivoyage_v2_20 | 11 | Winter has about 9 hours of daylight a day. |
| wikivoyage_v2_20 | 13 | The two stated overseas arts admissions total $45, comprising $20 for the gallery and $25 for the museum. |
| wikivoyage_v2_20 | 17 | Auckland War Memorial Museum entry costs $25 for overseas visitors. |

## same_doc_new_topic 소제목

| 시나리오 | 턴 | source_turn | 페이지 | 첨부 때 물은 소제목 | 이번에 묻는 소제목 | 다른가 |
|---|---|---|---|---|---|---|
| wikivoyage_v2_01 | 7 | 1 | 02/part-020.md | Culinary | Learn | 예 |
| wikivoyage_v2_01 | 14 | 10 | 01/part-021.md | (머리말) | By boat | 예 |
| wikivoyage_v2_02 | 7 | 0 | 04/part-016.md | (머리말) | Zoo | 예 |
| wikivoyage_v2_02 | 14 | 8 | 05/part-021.md | Pickpocketing | Football | 예 |
| wikivoyage_v2_03 | 7 | 0 | 07/part-011.md | (머리말) | By bicycle | 예 |
| wikivoyage_v2_03 | 14 | 8 | 09/part-023.md | Stay safe | Rough areas | 예 |
| wikivoyage_v2_04 | 7 | 0 | 10/part-003.md | By plane; Renting a car | By boat | 예 |
| wikivoyage_v2_04 | 14 | 1 | 01/part-016.md | Contactless payment cards | Accessibility | 예 |
| wikivoyage_v2_05 | 7 | 0 | 11/part-007.md | (머리말) | On bicycle | 예 |
| wikivoyage_v2_05 | 14 | 5 | 11/part-019.md | Medical | Credit Cards and ATMs | 예 |
| wikivoyage_v2_06 | 7 | 3 | 15/part-012.md | Money | Markets | 예 |
| wikivoyage_v2_06 | 14 | 10 | 16/part-023.md | Dietary restrictions | Fine dining | 예 |
| wikivoyage_v2_07 | 7 | 0 | 19/part-023.md | (머리말) | Costs | 예 |
| wikivoyage_v2_07 | 14 | 0 | 19/part-023.md | (머리말) | Tipping | 예 |
| wikivoyage_v2_08 | 7 | 1 | 16/part-032.md | By phone | By net | 예 |
| wikivoyage_v2_08 | 14 | 1 | 16/part-032.md | By phone | By mail | 예 |
| wikivoyage_v2_09 | 7 | 1 | 22/part-014.md | Cafes | Bars | 예 |
| wikivoyage_v2_09 | 14 | 8 | 23/part-021.md | Drinking water | Touts and scams | 예 |
| wikivoyage_v2_10 | 7 | 0 | 24/part-015.md | Learn to sail | Universities | 예 |
| wikivoyage_v2_10 | 14 | 8 | 26/part-003.md | By plane | By bus | 예 |
| wikivoyage_v2_11 | 7 | 0 | 27/part-004.md | By car | Ride hailing | 예 |
| wikivoyage_v2_11 | 14 | 5 | 27/part-016.md | Library | Embassies and High Commissions | 예 |
| wikivoyage_v2_12 | 7 | 0 | 30/part-004.md | By boat | By plane | 예 |
| wikivoyage_v2_12 | 14 | 1 | 21/part-006.md | By metro | By ride-hailing service | 예 |
| wikivoyage_v2_13 | 7 | 0 | 31/part-020.md | By bicycle | On foot | 예 |
| wikivoyage_v2_13 | 14 | 5 | 33/part-023.md | Internet | Radio | 예 |
| wikivoyage_v2_14 | 7 | 0 | 34/part-008.md | Outdoor activities | Live music | 예 |
| wikivoyage_v2_14 | 14 | 5 | 36/part-013.md | Schools | Tutors | 예 |
| wikivoyage_v2_15 | 7 | 0 | 37/part-008.md | Rideshare | By bike | 예 |
| wikivoyage_v2_15 | 14 | 5 | 40/part-003.md | Natural sites | Itineraries | 예 |
| wikivoyage_v2_16 | 7 | 0 | 31/part-022.md | Science and technology | Parks | 예 |
| wikivoyage_v2_16 | 14 | 1 | 35/part-012.md | (머리말) | Out of town trips | 예 |
| wikivoyage_v2_17 | 7 | 0 | 41/part-006.md | By car | By boat | 예 |
| wikivoyage_v2_17 | 14 | 10 | 43/part-023.md | Emergency numbers | Sun safety | 예 |
| wikivoyage_v2_18 | 7 | 0 | 44/part-007.md | (머리말) | By bicycle | 예 |
| wikivoyage_v2_18 | 14 | 3 | 45/part-004.md | By train | By plane | 예 |
| wikivoyage_v2_19 | 7 | 0 | 48/part-008.md | Inter-island | Bicycle | 예 |
| wikivoyage_v2_19 | 14 | 1 | 49/part-009.md | Landmarks | Wildlife | 예 |
| wikivoyage_v2_20 | 7 | 1 | 45/part-005.md | By bus | By train | 예 |
| wikivoyage_v2_20 | 14 | 5 | 49/part-005.md | Climate | Geography | 예 |

## update 턴

| 시나리오 | 턴 | 변경 | 영향 턴 | user 값 |
|---|---|---|---|---|
| wikivoyage_v2_01 | 4 | London daily transport allowance: £27 per day → £34 per day | [17] | 예 |
| wikivoyage_v2_01 | 11 | Paris class budget: €83 → €61 | [13, 18] | 예 |
| wikivoyage_v2_02 | 4 | Madrid double-room nightly budget: €73 → €97 | [13, 18] | 예 |
| wikivoyage_v2_02 | 11 | Lisbon working-day bicycle-on-metro departure time: 18:35 → 20:25 | [16] | 예 |
| wikivoyage_v2_03 | 4 | Vienna music-admission ceiling: €7 → €2 | [13, 18] | 예 |
| wikivoyage_v2_03 | 11 | Prague taxi-rate ceiling: 27 Kč/km → 29 Kč/km | [16, 18] | 예 |
| wikivoyage_v2_04 | 4 | Reykjavík bar-entry target: 00:40 → 01:20 | [13, 16] | 예 |
| wikivoyage_v2_04 | 11 | Berlin cinema-ticket budget: €11 → €14 | [17] | 예 |
| wikivoyage_v2_05 | 4 | Tokyo-to-Kyoto bus cap per person: ¥6,300 → ¥4,300 | [13, 18] | 예 |
| wikivoyage_v2_05 | 11 | Tokyo nightly lodging cap: ¥9,400 → ¥21,700 | [13, 16] | 예 |
| wikivoyage_v2_06 | 4 | Bangkok cycling budget per person: 1,275 baht → 975 baht | [13, 16] | 예 |
| wikivoyage_v2_06 | 11 | planned Singapore laundry load: 13 kg → 19 kg | [13] | 예 |
| wikivoyage_v2_07 | 4 | Terminal arrival buffer: 37 minutes → 43 minutes | [13] | 예 |
| wikivoyage_v2_07 | 11 | Hong Kong nightly room ceiling: $930 → $1040 | [17] | 예 |
| wikivoyage_v2_08 | 4 | Bali daily car-and-driver budget: Rp470,000 → Rp560,000 | [9, 13, 18] | 예 |
| wikivoyage_v2_08 | 11 | Singapore public-pool entry allocation: $1.35 → $1.45 | [17, 18] | 예 |
| wikivoyage_v2_09 | 4 | Marrakech dorm-room ceiling: 5 beds → 6 beds | [13, 18] | 예 |
| wikivoyage_v2_09 | 11 | Alexandria café meeting time: 00:40 → 22:40 | [16, 18] | 예 |
| wikivoyage_v2_10 | 4 | Cape Town book-shopping slot: Sunday at 18:40 → Sunday at 15:40 | [13, 18] | 예 |
| wikivoyage_v2_10 | 11 | Nairobi hiking allowance: 4½ hours → 3 hours | [17] | 예 |
| wikivoyage_v2_11 | 4 | Tunis dinner cutoff: 22:40 → 23:20 | [16] | 예 |
| wikivoyage_v2_11 | 11 | Dakar island-boat allowance: 700 CFA → 450 CFA | [13, 18] | 예 |
| wikivoyage_v2_12 | 4 | Cairo metro trip length: 14 stations → 19 stations | [13, 18] | 예 |
| wikivoyage_v2_12 | 11 | Karura Forest entry-and-cycling budget: Ksh 1370 → Ksh 1635 | [16, 18] | 예 |
| wikivoyage_v2_13 | 4 | Planned CitiBike ride duration: 26 minutes → 38 minutes | [13] | 예 |
| wikivoyage_v2_13 | 11 | Mexico City excursion distance cap: 95 km → 65 km | [18] | 예 |
| wikivoyage_v2_14 | 4 | Havana old-car outing duration: 83 minutes → 71 minutes | [9, 13, 18] | 예 |
| wikivoyage_v2_14 | 11 | Buenos Aires consecutive class-day target: 19 consecutive class days → 26 consecutive class days | [17] | 예 |
| wikivoyage_v2_15 | 4 | Cuzco salsa meetup time: 21:17 → 21:37 | [18] | 예 |
| wikivoyage_v2_15 | 11 | Cuzco twin-room ceiling: S/43 → S/47 | [13, 17] | 예 |
| wikivoyage_v2_16 | 4 | Cuzco room-price ceiling: S/137 → S/203 | [13, 18] | 예 |
| wikivoyage_v2_16 | 11 | Rio walking-time ceiling: 27 minutes → 34 minutes | [16] | 예 |
| wikivoyage_v2_17 | 4 | Personal driving-block limit: 113 minutes → 137 minutes | [13] | 예 |
| wikivoyage_v2_17 | 11 | Personal footpath cycling cap: 8 km/h → 9 km/h | [13] | 예 |
| wikivoyage_v2_18 | 4 | Auckland-to-Wellington rail departure day: Saturday → Monday | [13, 18] | 예 |
| wikivoyage_v2_18 | 11 | Proposed Wellington Austrian consulate visit time: 11:20AM → 12:40PM | [13, 16] | 예 |
| wikivoyage_v2_19 | 4 | Fiji island-resort booking length: 3 nights → 0 nights | [13, 18] | 예 |
| wikivoyage_v2_19 | 11 | Annual rainfall ceiling: 700 mm → 400 mm | [13, 17] | 예 |
| wikivoyage_v2_20 | 4 | Auckland evening departure: 9:17PM → 10:43PM | [13] | 예 |
| wikivoyage_v2_20 | 11 | Tasmania visit month: March → July | [12, 16, 18] | 예 |
