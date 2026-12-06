# Kafka 멀티턴 v2 데이터셋

Apache Kafka 영어 OpenWiki(`data/openwiki/kafka-en`)에 근거한 멀티턴 평가 데이터셋이다.
시나리오 20개, 18~19턴, 총 364턴이며 모두 `final` 이다 (2026-11-29 검수 후 확정). 검수 기록은 아래 "검수 기록".

## 생성 방법 (2026-11-29 재생성)

FastAPI multiturn-v2, DuckDB 재생성(PR #74)과 같은 파이프라인이다. 시나리오마다 생성 모델을 따로 한 번씩 호출하므로, 한 시나리오는 다른 시나리오를 볼 수 없다.

```bash
OPENWIKI_DIR=data/openwiki/kafka-en python src/multiturn/scenario_gen.py --prompt-version v3_kafka --bundles docs/experiments/kafka_multiturn_v2/bundles.json --out-dir data/evalsets/kafka-multiturn-v2 --bundle kafka_v2_01_producer_delivery --scenario-id kafka_v2_01_producer_delivery
```

- 생성 모델: gpt-6.1-sol, 추론 서버 기본값, 출력 한도 40,000. 형식 오류가 있으면 1회 다시 요청한다 (5개가 재요청 뒤 통과).
- 프롬프트: `src/prompts/mt_scenario_gen_v3_kafka.md`. FastAPI 의 `mt_scenario_gen_v3` 와 글자 그대로 같고 도메인을 가리키는 문구만 Apache Kafka 로 바꿨다.
- 묶음: `docs/experiments/kafka_multiturn_v2/bundles.json` (설명 `BUNDLES.md`). 시나리오당 6~8페이지, 문서 16.5k~19.9k 토큰 (o200k_base).
  본문 53페이지를 모두 쓰고 한 페이지는 최대 4개 묶음에 들어간다. 문서 20.0k 토큰 상한은 예외 없이 지켰다.
- 생성 비용 $3.86 (20개). 요청·응답 원문은 `results/scenario_gen/<run_id>/` (git 제외).

## 이전 초안 (PR #71) 과 다른 점

이전 초안은 Codex 세션이 직접 만들었고 (18개가 같은 초에 생성), 20개 시나리오가 모두 같은 턴 순서였으며,
`concepts/topics-partitions-offsets.md`, `concepts/delivery-semantics.md` 가 각각 10개 묶음에 들어 있었다.
이전 초안의 주제와 주제 페이지는 유지하고, 공통 페이지를 빼고 주제에 맞는 페이지로 채운 뒤 처음부터 다시 생성했다.

| | 턴 | 다른 시나리오와 같은 질문 | 턴 순서 종류 | 서로 다른 문서 사실 | 여러 시나리오에 나오는 사실 |
|---|---|---|---|---|---|
| FastAPI v2 | 381 | 0% | 2 | 607 | 11 |
| DuckDB 재생성 (#74) | 367 | 0% | 12 | 556 | 7 |
| Kafka 이전 초안 (#71) | 380 | 17.1% | 1 | 182 | 47 |
| Kafka 재생성 | 364 | 0% | 16 | 563 | 8 |

(같은 질문·같은 사실은 소문자로 바꾸고 기호를 뺀 문장이 같은 경우. 이전 초안과 같은 질문도 0개.)

## 자동 검사와 closed-book

- 스키마 검사·근거 확인 오류 1건: 05 턴 11 (아래 "가이드와 다른 점"). 나머지 19개는 오류 0.
- closed-book (setup 제외 기준, 채점 deepseek-flash · fact_judge_v3):
  knowledge 123/364 (34%), grounded 0/364. DuckDB 38% / 1/367, FastAPI 53% / 5% (PR #74 의 재측정값).
  knowledge 는 FROZEN_SET 3절대로 도메인 줄을 붙여 쟀다 (`--domain "Apache Kafka"`, 턴의 `closed_book_knowledge.knowledge_prompt`).
  도메인 줄 없이 쟀을 때는 114/364 (31%). 맞힌 턴은 제외하지 않고 분석에서 따로 본다.
- grounded 검사와 이후 replay 의 답변 지시문은 `mt_answer_v2_kafka` 다 (`mt_answer_v2` 에서 system 첫 줄의 도메인만 Apache Kafka 로).
  `closed_book_v2.py --answer-prompt v2_kafka`, `replay.py --prompt v2_kafka`.
- 점검 보고: `docs/experiments/kafka_multiturn_v2/scenarios_report.md`

## 검수 기록

| 항목 | 내용 |
|---|---|
| 검수자 / 날짜 | 장우진 / 2026-11-29 |
| 방식 | LLM 사전 판정 → 자동 검사 → 우선순위 턴 사람 확인 → 통과 턴 무작위 표본 확인 (아래) |
| LLM 사전 판정 | claude-sonnet-5-5 (생성 모델과 다른 계열), 364턴 전부, 판정만 (필드 수정안 없음). 통과 228, 확인 필요 53, 수정 필요 83 |
| 판정 기준선 | 같은 판정을 사람 검수가 끝난 FastAPI 3개(57턴)에 돌림: 통과 79%, 사람 OK 18턴 중 4턴을 LLM 이 지적 (asks 묶음 2, depends_on 오판 2) |
| 앞 턴 의존 검사 | `src/multiturn/no_history_check.py`. depends_on 이 있는 227턴을 앞 턴 없이(현재 턴 질문·첨부 문서만, 답변 지시문 `mt_answer_v2_kafka`) 답하게 함. 앞 턴 없이 풀림 2턴 (18 턴 3: 의존 제거, 04 턴 3: setup 태그 문제로 수정) |
| 사람 확인 | 우선순위 58턴 (setup 혼합, 근거·질문 범위, 자동 검사 경고) + setup 점검에서 추가로 찾은 15턴 |
| 통과 표본 | LLM 통과 턴 중 무작위 34턴(15%, 시드 20261129). 놓침 1턴 (01 턴 3, setup 점검으로 이미 수정) |
| 수정 | 26턴 (아래). 바뀐 턴과 그 턴에 의존하는 턴은 grounded 를 다시 돌림 (`--missing-only`), knowledge 는 364턴 전부 다시 잼 |
| 검수 시트 | `docs/review/kafka_multiturn_v2_review.html` (`.csv`). 수정한 26턴은 판정·메모가 함께 실린다 |
| 확정 | 20개 status = final |

### 판정 기준

압축 기법끼리의 비교(key_fact 채점, 출처별 집계)에 영향을 주는 것만 고쳤다.

- 고침: 질문이 묻는 속성·설정·명령 이름이나 환산·도출값, 앞 턴에서 와야 하는 값이 setup key_fact 안에만 있어 주 정확도에서 빠지는 경우
  (FastAPI·DuckDB 와 같은 기준), 원문과 다른 인용, 원문에 없는 key_entity, 쓰이지 않는 depends_on.
- 그대로 둠: asks 문구에 값 여러 개가 묶인 것 (asks 는 채점에 쓰지 않고 FastAPI 도 허용), 여러 턴 정보를 key_fact 하나로 묶은 것 (FastAPI 도 허용),
  참고 정답 문장에만 덧붙은 설명.

### 수정한 턴

| 시나리오 | 턴 | 내용 |
|---|---|---|
| 01 | 0, 6 | setup 에서 질문이 묻는 속성 이름(`delivery.timeout.ms`·`linger.ms`, `transactional.id`)을 doc key_fact 로 분리 |
| 01 | 3, 11 | setup 에서 이력의 속성 이름(`delivery.timeout.ms`, `transactional.id`)을 doc key_fact 로 분리 |
| 02 | 1, 3 | setup 에서 질문이 묻는 이름(`group.instance.id`, `--by-duration`) 분리 |
| 02 | 4 | setup 에서 이력의 플래그 이름(`--by-duration`) 분리 |
| 03 | 1 | setup 에서 속성 이름(`node.id`, `metadata.log.dir`) 분리 |
| 04 | 0 | key_fact 가 이미 3개라 setup 태그를 떼고 doc 으로 (`retention.ms`·`segment.ms` 이름과 환산값) |
| 04 | 3 | setup 에서 턴 0 토픽 이름(`audit-cedar`)을 user key_fact 로 분리 |
| 08 | 0 | setup 에서 쿼터 키(`producer_byte_rate`, `consumer_byte_rate`) 분리 |
| 08 | 4 | setup 에서 이력의 쿼터 키(`producer_byte_rate`) 분리 |
| 10 | 3 | setup 에서 이력의 설정 이름(`plugin.path`) 분리 |
| 11 | 3 | setup 에서 그룹 설정 이름(`group.id`) 분리 |
| 12 | 11 | setup 에서 이력의 속성 이름(`max.poll.records`) 분리 |
| 12 | 15 | 원문에 그대로 없는 key_entity `acknowledgements-error-total` 제거, 지표 목록 인용 추가 |
| 13 | 3 | key_fact 가 이미 3개라 setup 태그를 떼고 doc 으로 (`state.dir` 이름) |
| 13 | 4 | setup 에서 이력의 속성 이름(`state.dir`) 분리 |
| 13 | 8 | setup 에서 속성 이름(`num.stream.threads`) 분리 |
| 14 | 0 | 원문과 다른 인용("an **self-contained fact**")을 원문대로 수정 |
| 14 | 4 | setup 에서 턴 0 키·값 타입(String/Long)을 user key_fact 로 분리 |
| 15 | 0 | 근거 페이지에 없는 key_entity `Duration.ofSeconds` 제거 |
| 15 | 4 | setup 에서 턴 0 창 크기(7분)를 user key_fact 로 분리 |
| 18 | 0 | setup 에서 파티션 수로 도출한 인스턴스 상한(13)을 doc key_fact 로 분리 |
| 18 | 3 | 쓰이지 않는 depends_on [0] 제거 |
| 19 | 4 | setup 에서 이력의 설정 이름(`local.retention.ms`) 분리 |

질문·참고 정답 문장은 바꾸지 않았다. 턴마다 수정 기록은 시나리오의 `edits`, 판정은 턴의 `review` 필드.

### 가이드와 다른 점

- 검수 방식: 가이드는 사람이 모든 턴을 읽는다. 이 셋은 LLM 사전 판정·자동 검사로 볼 턴을 고르고, 나머지는 무작위 표본(15%)으로 놓친 비율을 확인했다.
- recall 거리 5 미만 3턴 (가이드 5~17): 07 턴 4 (거리 1), 05 턴 15 (3), 17 턴 4 (4).
  생성 규칙(거리 6 이상 recall 2개 이상)과 자동 검사는 통과한다. 07·17 은 턴 4 라 recall 로는 거리 5 이상이 불가능하고,
  세 시나리오 모두 recall 이 최소 개수(3)라 유형을 바꿀 수 없어 그대로 둔다. 분석은 recall 을 거리별로 나눠 본다.
- 05 턴 11 (same_doc_new_topic): 턴 2 가 이미 인용한 `concepts/topics-partitions-offsets.md` 의 `## Offsets` 소제목을 다시 묻는다
  (이 셋의 자동 검사 오류 유일 1건).
  - 인용 교체로는 풀 수 없다. 턴 2 는 턴 1 이 첨부한 이 페이지를 인용해야 하고, 턴 2·턴 11 이 묻는 사실이 모두 이 소제목에만 있다.
  - 고치려면 턴 11 의 질문·정답·key_fact 를 사람이 새로 써야 하는데, 그러면 그 턴만 생성 방법이 달라져 생성 결과를 그대로 쓰는 원칙에 어긋난다. 그래서 그대로 둔다.
  - 분석 영향: 턴 11 은 이미 다룬 소제목을 묻는 턴이다. same_doc_new_topic 유형으로 집계할 때 따로 표시하거나 빼고 본다.
- 05 setup 분리 3턴 미반영: 턴 0 `delete.retention.ms`, 턴 1 파티션 수에서 도출한 멤버 상한, 턴 4 이력의 `delete.retention.ms` 이름·환산값.
  - 검수 도구는 시나리오 전체가 자동 검사를 통과할 때만 반영한다. 위 오류를 남긴 채 검사를 건너뛰어 반영하지 않기로 했다.
  - 분석 영향: 턴 0·1 의 값은 그 턴 첨부 문서·질문에서 나오므로 (압축하지 않는 부분) 기법 비교에 영향이 없다.
    턴 4 의 `delete.retention.ms` 는 이력에서 와야 하는 값이 setup 에 숨은 key_fact 1개로, 압축으로 이 이름을 잃어도 감점되지 않는다.

## 사용

폴더 최상위 JSON 20개는 `load_scenarios` 로 읽는다. 코퍼스 경로는 `OPENWIKI_DIR=data/openwiki/kafka-en` 으로 지정한다.
`review/` 폴더(검수 도구 상태, LLM 판정 원문, 백업)는 로컬 기록이며 저장소에 올리지 않는다.
