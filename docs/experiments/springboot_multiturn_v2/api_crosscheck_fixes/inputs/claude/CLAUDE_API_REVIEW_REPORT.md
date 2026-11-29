# TokenLab Spring Boot API 멀티턴 데이터셋 — 독립 전수 검수 보고서

- 검수자: Claude (다른 AI·이전 자동 검수 결과를 보지 않은 상태에서 독립 수행)
- 대상: `springboot_api_independent_review.zip` (기준 커밋 `730682ac4cf7…`), `data/evalsets/springboot-multiturn-v2-api/sb_api_v3_01~20.json`
- 근거: 고정 코퍼스 `data/openwiki/springboot-en/` (Spring Boot v4.2.0, OpenWiki 0.7.0)
- 동결 파일: `CLAUDE_INDEPENDENT_REVIEW_FROZEN.json` — SHA-256 `a6ca31b610b7fe8ee342a2f8c52766d1203909d4455875562d985741c7a183bd`
- 원본 JSON 수정·재생성·검증기 완화·유료 API/Judge/Closed-book/Replay 실행: **하지 않음**. status 는 모두 `draft` 그대로.

---

## 1. 결론 요약

| 질문 | 답 |
|---|---|
| 1. 연구 평가에 사용할 수 있는가? | **조건부 가능.** 참조 답변이 고정 코퍼스와 사실상 어긋나는 문항은 0개. 다만 P1 10턴(검증기 오류 8건 + 독립 발견 2건)은 수정 후 사용해야 하며, 현 상태 그대로면 update 반영·속성명 지식 일부가 주 정확도에서 측정되지 않음. |
| 2. 직접 오류 문항 수 | 참조 답변의 **사실 오류 0턴**. 주 정확도·근거를 직접 손상하는 결함 **4턴**(06 T0·T4 비근거 지식, 06 T13 update 값 미채점, 20 T2 ask 미채점). 그 밖의 규칙 위반 6턴(검증기 오류), fact 결합·모호성 등 P2 51턴. |
| 3. Grounding·문서 접근·소제목 문제 | 있음. 문자열 grounding 4턴(dotted 표기), 미래 턴 문서 의존 2턴, same_doc 소제목 위반 2턴(검증기) + 규칙 해석 충돌 2턴(## vs ###). |
| 4. Setup·doc/user 분류 왜곡 | setup 105개는 규칙상 모두 정확(이번 턴 사용자 발화 인용, source=user, 문서 지식 혼입 0). 남은 왜곡: setup 이 질문하지 않은 값을 채점 2건, 출처 혼합 fact 3건(06 T13, 08 T16, 20 T2), 의존 턴이 setup 으로만 채점 1건(20 T2). |
| 5. 독립 질문 누출 | 공식 key_entity 누출 0건. 확장 문자열 검사 후보 6건은 모두 오탐(마침표 차이·비정답 용어). 의미적 누출 2건(17 T14 'SameSite', 19 T2 'default package'), 경미. |
| 6. 반드시 수정 / 사람 판단 | §5·§6 참조. 필수 수정 P1 10턴, HUMAN_DECISION 5건(턴 2 + 데이터셋 3). |
| 7. 최소 수정 후 방법론·목적 유지 가능? | **가능.** 필요한 수정은 대부분 key_entities·fact 문장·질문 문구 단위이며, 재생성 없이 원래 생성 규칙(유형 개수, 1회 첨부, user 비율)을 유지할 수 있음. 06 T0/T4 는 '안 A'(포트 인자 요구 제거)로 처리 가능하며, 문서 첨부 위치를 옮기는 '안 B'는 뒤 1/3 구간 첨부 규칙을 깨므로 권장하지 않음. |

---

## 2. Phase 1 — 집계 확인

| 항목 | 보고값 | 실측 | 일치 |
|---|---|---|---|
| 시나리오 | 20 | 20 | ✓ |
| 턴 | 382 | 382 (19턴×18 + 20턴×2) | ✓ |
| key_facts | 841 | 841 | ✓ |
| setup | 105 | 105 | ✓ |
| 주 채점 fact | 736 | 736 | ✓ |
| accept_alternatives | 1 | 1 (sb_api_v3_03 T0 F2) | ✓ |
| source | — | doc 632 / user 209 | — |
| 턴 유형 | — | new 162, recall 60, followup 40, update 40, same_doc 40, synthesis 40 | — |
| 답변 형식 | — | multi 311, code 57, fact 13, procedure 1 | — |

- `SHA256SUMS.txt` 전 파일 일치. 생성 메타데이터: 20개 모두 `prompt_sha256` 이 `mt_scenario_gen_springboot_api_v3.md`(66bb3495…), `bundles_sha256` 이 `bundles.json`(9e442e34…)과 일치하고 bundle 페이지·topic 이 `sb_v2_XX` 입력과 같음. seed 42, temperature/reasoning_effort 서버 기본값. attempts=2 는 04·06·19.
- 공식 검증기(`review_tools/validate_offline.py`, 네트워크 차단): **schema 오류 0, grounding 오류 8**(03 T3, 06 T0, 06 T4, 08 T2, 08 T5, 08 T11, 11 T7, 18 T15). 문서 중복 첨부·누락 0. `scenario_gen.py` 는 grounding 오류를 재요청 대상으로 삼지 않으므로(코드 주석) 이 8건이 draft 에 남아 있는 것은 생성 규칙과 일치.
- 코퍼스 비색인 50페이지 전부가 최소 1회 첨부됨.

## 3. 오류 통계 (턴 기준, 382턴)

| 판정 | 턴 수 |
|---|---|
| PASS | 319 |
| FIX | 22 |
| REVIEW | 41 |
| EXCLUDE_RECOMMENDED | 0 |
| NOT_VERIFIED | 0 |

| 심각도(턴 최댓값) | 턴 수 |
|---|---|
| P0 | 0 |
| P1 | 10 |
| HUMAN_DECISION | 2 |
| P2 | 51 |

fact 기준(841개): PASS 805, FIX 15, REVIEW 21 (fact 에 직접 귀속된 이슈만; 턴 수준 이슈는 `turn_level_note` 열에 표시).

이슈 등록부: 69건(턴 64 + 데이터셋 5). 턴 이슈 범주: fact 결합 14, 한 턴 한 주제 13, 질문 전제 5, key_entities 옛 값 4, 문자열 grounding 4, 의미 범위 grounding 4, key_entities 범용 토큰 2, same_doc 소제목 2, same_doc 규칙 충돌 2, 문서 접근 2, 질문 외 setup 2, 의미 누출 2, 그 밖에 update 미채점·채점 누락·대안 누락·대안 일관성·출처 분류·의존성·중복 recall·모호한 질문 각 1. 데이터셋 이슈 5: 범용 key_entities, 반복 출제, same_doc 기준 충돌, dotted 표기 정책, 사용자 값 설계.

시나리오별 비-PASS 턴: 01·03·08 각 6, 06·18 각 5, 02·04 각 4, 10·13·15·16·19·20 각 3, 09·11 각 2, 05·07·12·14·17 각 1.

## 4. 중대 결함 (P1)

| ID | 위치 | 내용 | 최소 수정 |
|---|---|---|---|
| 검증기 | 03 T3 / 08 T2·T5·T11 | dotted 설정 경로 key_entity 가 원문(YAML 계층)에 문자열로 없음. **의미 검증 PASS, 문자열 검증 FAIL.** 같은 턴의 dotted 3건(03 T3 `…contentnegotiation.favor-parameter`, 08 T5·T11 `spring.mvc.apiversion.default`)은 YAML 키가 연속이라 정규화 매칭이 우연히 통과 | key_entities 를 원문 리터럴 단위로 교체(검증기 불변) |
| 검증기 | 06 T0·T4 | `--server.port=…` 의 `server.port` 가 T0/T4 의 의존 사슬 문서에 없음. 이 속성은 web/embedded-server-customization.md 에만 있고 그 문서는 **T15 에 처음 첨부** → 참조 답변이 외부 지식에 의존 | 안 A(권장): 포트 인자 요구 제거·key_entity 삭제 / 안 B(문서를 T0 으로 이동)는 뒤 1/3 구간 첨부 규칙 위반 |
| 검증기 | 11 T7 | same_doc 인데 중간 턴 T2 가 이미 쓴 '## Spring Data JPA Repositories' 를 다시 사용(메서드명만 다름) | 미사용 소제목(Open EntityManager in View 등)으로 질문 교체 |
| 검증기 | 18 T15 | same_doc 의 ask2(장기 사용 여부) 근거가 T0 이 이미 쓴 json.md 머리말에만 있음 | ask2 를 '## Jackson 2' 안의 내용(spring.jackson2.*, Jackson2ObjectMapperBuilderCustomizer)으로 교체 |
| 독립 | 06 T13 | T11 update(외부 디렉터리 변경)의 affects 인데 바뀐 값 `/srv/harbor-overrides/` 가 어떤 fact 에도 없음 → 옛 값을 쓴 답도 주 정확도 통과 가능 | F2 를 값 포함 문장으로, source=user |
| 독립 | 20 T2 | ask1(행 상한 속성명)이 채점되지 않음. F0 은 setup, F1 은 ask2 → 속성명을 틀려도 주 정확도 만점. T1 의존도 setup fact 로만 채점 | doc fact `spring.jdbc.template.max-rows` 추가(3개) |

## 5. 항목별 검수 결과

### A. 질문·정답 일치
- 참조 답변이 고정 코퍼스와 사실상 어긋나는 경우는 없었음. 의심 지점(예: 16 T3 '포함 프로필은 active 보다 먼저 추가', 09 T6 import 경로, 10 T0 customizer import, 07 T2 SmartLifecycle 단계, 15 T3 media-type alias)은 원문을 열어 확인.
- 고정 코퍼스 범위를 넘는 서술: 06 T0/T4(server.port, P1), 03 T11(spring.mvc.format.date 에 임의 패턴 값 허용 여부 미기재), 15 T3 F2(alias 가 컨버터를 제공하지 않음), 09 T16·19 T5(단일 생성자에 @Autowired 불필요 — 예제·대조 추론). 뒤의 4건은 외부 지식으로는 맞으므로 P2.
- 질문 전제 부정확 5건: 대화에서 다루지 않은 문서 내용을 '논의했다/제안했다/우리가 선택했다'고 표현(01 T17, 04 T17, 15 T18, 16 T13, 20 T19). recall 대상 자체는 첨부 문서에 있으므로 성립.
- 모호한 질문 1건: 11 T0 'transaction isolation' (기대 답은 롤백 동작).

### B. 841 key_facts
- 근거 인용 문자열은 841개 전부 원문(또는 사용자 발화)에 존재.
- **fact 결합(P2, 14건)**: 서로 다른 ask 두 개를 한 fact 로 합친 경우가 주된 결함 유형. 대표적으로 '속성명 + 예제 값'(10 T5: max-rows + 500), '활성화 스위치 + 배치 제약'(09 T11, 13 T11), '그룹 구성원 + 활성 프로필'(02 T14). 대부분 key_facts 가 1~2개라 3개 제한 안에서 분리 가능. synthesis 에서 서로 다른 update 의 사용자 값 2개를 한 fact 로 묶은 경우(13 T13, 18 T19)는 3개 제한 때문에 사람 판단 필요.
- 질문 외 채점 2건: 03 T0·T1 의 setup fact 가 질문이 묻지 않은 값.
- 반대로 질문이 요구했는데 채점이 빠진 경우: 20 T2(P1), 06 T13(update 값, P1).

### C. Grounding (문자열 vs 의미)
- **문자열 검증**: 인용문 존재 100%. key_entity 문자열 부재 8건(검증기). 이 중 dotted 표기 4건, 미래 문서 의존 2건(06), same_doc 2건.
- **의미 검증**: dotted 경로 7건 모두 YAML 계층으로 재구성해 정확함을 확인(스크립트로 YAML 경로 집합 생성 후 대조). 규칙 충돌: 검증기는 원문 리터럴 또는 정규화 매칭을 요구하므로, 의미상 정확해도 계층 표기는 FAIL — 검증기를 완화하지 않고 key_entities 표기를 바꾸는 쪽을 권고.
- 모든 인용 페이지가 해당 턴 또는 depends_on 사슬에서 이전에 첨부됨(06 의 server.port 는 인용이 아니라 key_entity/답변 문제).

### D. 독립 질문 누출
- 공식 `leak_entities`: 0건.
- 확장 문자열 검사(백틱·숫자·경로·CamelCase·dotted 토큰이 standalone 에만 있고 정답에 있는지): 후보 6건 → 5건은 원 질문의 '/run/ledger-keys/.' 처럼 마침표만 다른 오탐, 1건은 비정답 용어('JavaBean').
- 의미 검사: 17 T14('SameSite' 추가 → 정답 속성명 same-site 암시), 19 T2('default package' 개념 선제시). 다수 시나리오(03 등)에서 standalone 이 원 질문을 거의 그대로 복사했으나 원 질문에 이미 있는 값이므로 누출 아님.

### E. Setup
- 105개 모두: source=user, 같은 턴 사용자 발화 인용 보유, 문서 식별자 혼입 0(정규식 검사), 모든 턴에 non-setup fact 존재.
- 과거 턴 값 회상(user, non-setup) 104개는 update 이전/이후 값이 정확히 구분됨. update 턴 안에서 '바뀌지 않은 값'을 이전 턴 인용으로 채점하는 설계(08 T11, 12 T4, 18 T4)는 적절.
- 남은 왜곡: 질문 외 setup 2, 출처 혼합 3, setup 으로만 채점되는 의존 1(위 §1 참조).

### F. 대안 답변
- 실제 JSON 기준 1개(03 T0 F2). 문서 근거 2개(mvc-auto-configuration L17·L23)가 직접 뒷받침, 범위가 원 정답보다 넓지 않음 → **PASS**.
- 누락 가능 대안: 08 T0 F0·T13 F2('Converter/Formatter 빈 자동 등록' — 03 T0 에서는 같은 근거로 인정). 시나리오 간 일관성 문제로 사람 판단 권고. 03 T9 는 질문이 'hook' 으로 addFormatters 를 특정하므로 대안 불필요로 판단.

### G. 멀티턴 의존성
- depends_on 의 모든 턴이 key_fact 근거로 쓰임(검증기). update 40건의 affects 는 모두 뒤 턴이고, 각 affects 턴의 정답이 새 값을 사용. update 이후 턴이 옛 값을 '현재 값'으로 쓴 경우 0(교차 검사). 단 06 T13 은 새 값을 채점하지 않음(P1).
- recall_distance 382턴 모두 자동 계산값과 일치.
- 12 T11 update 는 원래 값을 정한 T1 을 depends_on 에 두지 않음(옛 값이 질문에 재기재되어 정답 영향 없음, P2).
- key_entities 에 update 이전 값이 남은 4턴(01 T4, 04 T9, 16 T11, 18 T18): 엔티티 보존 지표가 옛 값을 보상할 수 있음(P2).

### H. same_doc_new_topic (40턴)
| 기준 | 위반 |
|---|---|
| 검증기(## 또는 ### 단위) | 2 (11 T7, 18 T15) |
| 생성 프롬프트('different ## heading') | 4 (위 2 + 03 T14, 15 T14 — 둘 다 '## Jackson 3' 아래 '### Custom Serializers' → '### Mixins') |

source_turn 이 문서를 첨부만 하고 인용하지 않은 경우(05 T14, 10 T14, 20 T14)는 규칙상 허용. 03 T14·15 T14 는 내용상 다른 주제(직렬화기 등록 vs mixin)라 HUMAN_DECISION 으로 분류.

## 6. 연구 타당성

- **반복 출제 편향**: `spring.config.additional-location` 17턴/9시나리오, `@Valid` cascade 15턴/10시나리오, profile group(proddb/prodmq) 10턴/9시나리오, favor-parameter·max-rows 각 13턴/6시나리오. 같은 인용문 최대 16회 재사용. 문항 제거 사유는 아니지만, 시나리오 간 독립성을 가정한 분산 추정에서는 같은 지식이 여러 번 계산됨.
- **사용자 값 비율**: recall·synthesis user 비율 20개 모두 33~50%로 규칙 범위 안. 전체 user 209/841(24.9%).
- **문서 첨부·회상 배치**: 1/3 구간마다 첨부 턴 ≥2, 마지막 3턴에 거리 ≥6 recall·synthesis 존재(검증기).
- **한 턴 한 주제**: 무관한 두 질문을 한 턴에 묶은 13턴을 P2 로 기록. 이 중 5턴(01 T0, 02 T3, 02 T15, 07 T3, 13 T3)은 TOPIC_WARN 대상이고, 8턴(01 T8, 05 T0, 06 T8, 08 T1, 08 T5, 14 T5, 16 T5, 20 T3)은 같은 폴더 문서라 경고가 뜨지 않았지만 질문 내용이 무관함. 나머지 TOPIC_WARN 23건은 연관 주제로 판단.
- **key_entities 품질**: 1,400개 중 160개(110턴)가 true/spring/name/USER/null 등 범용 토큰이고, 28턴은 범용 토큰이 절반 이상. `core_matches` 가 긴 답에서 entities 절반 이상 발견 시 보존으로 보므로 엔티티 보존율이 과대평가될 수 있음.
- **multi 유형**: 311턴(81%)이 multi. 대부분 asks 2개 + facts 2~3개로 채점이 충분하나, 위 fact 결합 14건이 multi 에서 부분 정답을 구분하지 못함.
- **사용자 값 설계**: 12 처럼 'Record it' 형식으로만 도입된 값은 문서 지식과 결합되지 않는 순수 기억 토큰(HUMAN_DECISION).
- **일반 지식으로 맞힐 수 있는 문항**: spring-boot-starter-actuator, Jackson 3 기본, `--debug` 등은 closed-book 으로도 맞힐 가능성이 큼(01 T0 에 기록). Closed-book 미실행이므로 수치화하지 않음.

## 7. 최종 권고

1. P1 10턴을 `claude_api_proposed_fixes.md` 의 최소 수정안으로 고친 뒤 `validate_offline.py` 재실행(grounding 0 목표, 검증기 불변).
2. HUMAN_DECISION 5건 결정: (a) same_doc 소제목 기준 ## vs ##/###, (b) dotted 표기 key_entity 정책, (c) synthesis 에서 사용자 값 2개 결합 허용 여부, (d) 범용 key_entities 정리 규칙, (e) 'Record it' 형 사용자 값 유지 여부.
3. P2 는 일괄 처리 권장 순서: key_entities(옛 값·범용 토큰) → fact 결합 분리 → 질문 전제 문구 → 한 턴 한 주제(선택).
4. 수정 후에도 status 는 사람 검수 전까지 `draft` 유지.

## 8. 비교 단계에 관하여
README 는 '별도의 reference ZIP 을 비교'하라고 하지만 이번 ZIP 에는 포함되지 않았고 업로드되지도 않았음. 따라서 독립 결과만 동결했고 비교는 수행하지 않음. 비교 시 동결 파일은 수정하지 않고 별도 파일로 차이를 기록할 것.

## 산출물
- `claude_api_review_all_382.csv` — 382턴 전수표
- `claude_api_fact_review_all_841.csv` — 841 fact 전수표
- `claude_api_issue_register.csv` — 69건 상세(원문 경로·인용·영향·재검증 항목)
- `claude_api_proposed_fixes.md` — 수정 전후·대안 비교
- `CLAUDE_REVIEW_COVERAGE.md` — 검토 범위·한계
- `CLAUDE_INDEPENDENT_REVIEW_FROZEN.json` (+ `FREEZE_SHA256.txt`) — 동결된 독립 결과
