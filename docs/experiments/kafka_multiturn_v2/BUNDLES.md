# Kafka 멀티턴 v2 문서 묶음 (재조정)

`bundles.json` 은 시나리오 재생성용 묶음이다. 이전 Codex 세션 초안의 묶음(`data/evalsets/kafka-multiturn-v2/metadata/bundles.json`)을
PR #74 (DuckDB 재생성) 와 같은 방식으로 고쳤다: 주제와 주제 페이지는 유지하고, 여러 묶음에 공통으로 들어가던 페이지를 빼고, 주제에 맞는 페이지로 채운다.

## 방법

- 묶음마다 **필수 페이지**(주제 그 자체)를 고정하고, **후보 페이지**(원래 묶음 페이지 + 주제에 맞는 보충 페이지)에서 나머지를 골랐다.
- 조건: 묶음당 7~8페이지 (토큰상 불가능하면 6), 문서 16.5k~20.0k 토큰 (tiktoken `o200k_base`), 페이지당 최대 5개 묶음, 본문 페이지 전부 사용.
- 위 조건 안에서 페이지 재사용, 묶음 쌍 Jaccard, 원래 묶음과의 차이가 작은 조합을 탐색했다 (결정적, 시드 0).
- `index.md` 류, `INSTRUCTIONS.md`, `SOURCE.md` 는 뺐다. 본문 53페이지.

## 지표

| | 이전 초안 | 재조정 | FastAPI v2 | DuckDB 재생성 (#74) |
|---|---|---|---|---|
| 묶음당 페이지 | 8 | 6~8 (6은 1개) | 8~9 | 7~8 |
| 문서 토큰 | 17,404~27,081 | 16,500~19,891 | 14,718~19,015 | 17.1k~20.0k |
| 본문 페이지 사용 | 52/53 (`quickstart.md` 빠짐) | 53/53 | 66/66 | 54/54 |
| 페이지 재사용 최대 / 평균 | 10 / 3.08 | **4** / 2.64 | 7 / 3.5 | 5 / - |
| 묶음 쌍 Jaccard 평균 / 최대 | 0.115 / 0.60 | **0.064 / 0.40** | 0.09 / 0.46 | - |
| 1페이지 이상 공유하는 쌍 | 137/190 | 91/190 | 127/190 | - |

이전 초안에서 `concepts/topics-partitions-offsets.md`, `concepts/delivery-semantics.md` 가 각각 10개 묶음에 들어가 있었다.
재조정 후 두 페이지는 주제에 맞는 묶음에만 남는다 (각 3개, 4개).

## 묶음별 변경

| 묶음 | 페이지 | 문서 토큰 | 뺀 페이지 | 더한 페이지 |
|---|---|---|---|---|
| 01 producer_delivery | 7 | 16,500 | configuration/client-configuration, concepts/topics-partitions-offsets | quickstart |
| 02 consumer_recovery | 7 | 17,735 | configuration/topic-and-group-configuration, concepts/topics-partitions-offsets | clients/apis-overview |
| 03 cluster_bootstrap | 7 | 18,523 | concepts/replication | |
| 04 retention_rollover | 7 | 17,307 | configuration/broker-configuration | |
| 05 compacted_catalog | 7 | 17,817 | clients/producer, configuration/topic-and-group-configuration | clients/admin-api |
| 06 tls_listeners | 7 | 18,936 | configuration/client-configuration, concepts/topics-partitions-offsets | getting-started/local-quickstart |
| 07 sasl_authorization | 7 | 19,246 | concepts/delivery-semantics, security/listeners-and-security-overview | getting-started/docker |
| 08 tenant_quotas | 7 | 19,380 | concepts/topics-partitions-offsets, monitoring/broker-and-kraft-metrics, monitoring/client-metrics | clients/admin-api, clients/consumer |
| 09 connect_workers | 7 | 17,305 | configuration/client-configuration, concepts/topics-partitions-offsets | connect/connector-development |
| 10 connector_plugin | 7 | 17,531 | concepts/delivery-semantics | |
| 11 mirror_failover | 7 | 19,639 | concepts/delivery-semantics, monitoring/broker-and-kraft-metrics | concepts/replication |
| 12 shared_jobs | 7 | 18,236 | clients/producer | |
| 13 wordcount_service | 7 | 17,172 | concepts/delivery-semantics | |
| 14 dsl_catalog_join | 7 | 19,169 | streams/configuration, streams/state-stores-and-interactive-queries | streams/introduction-and-quickstart |
| 15 event_time_windows | 7 | 18,227 | streams/configuration, streams/serdes-and-datatypes | streams/dsl-api |
| 16 processor_callbacks | 7 | 19,554 | concepts/delivery-semantics | |
| 17 interactive_queries | 7 | 19,891 | concepts/delivery-semantics | |
| 18 streams_rollout | 6 | 18,968 | monitoring/broker-and-kraft-metrics, streams/configuration | |
| 19 tiered_archive | 7 | 19,489 | concepts/topics-partitions-offsets | |
| 20 kraft_upgrade | 8 | 17,404 | | |

## 결정 사항

- **토큰 상한(20.0k)은 예외 없이 지킨다.** 페이지 수나 주제 적합도보다 우선한다. 질문은 묶음에 들어간 페이지로 답할 수 있는 내용만 만든다
  (`scenario_gen.py` 는 묶음 원문만 받고, `check_grounding_v2` 가 인용문이 그 페이지에 있는지 확인한다).
- 그래서 18 streams_rollout 은 6페이지로 둔다. 필수 페이지 `streams/running-and-rebalancing.md` (4,699) 가 커서 7페이지면 20k 를 넘는다.
- 07 sasl_authorization 은 상한 때문에 `security/listeners-and-security-overview.md` 대신 `getting-started/docker.md` 가 들어간 채로 둔다.
- 본문 53페이지는 모두 1~4개 묶음에 들어간다 (1개 10, 2개 12, 3개 18, 4개 13페이지). 이전 초안은 `quickstart.md` 가 빠져 52페이지였다.

## 확인할 점

- 시나리오 사이 질문 중복은 묶음이 아니라 생성 결과로 정해진다. 재생성 뒤 다양성 검사에서 다시 확인한다.
