# 수정 제안 — 수정 전/후와 최소 수정안

원본 JSON 은 수정하지 않았다. 아래는 제안일 뿐이며, 적용 후 `python review_tools/validate_offline.py`(검증기 불변)와 표시된 재검증 항목을 다시 확인해야 한다. 이슈 ID 는 `claude_api_issue_register.csv` 와 같다.

---

## 1. P1 — 반드시 수정 (10턴)

### 1-1. dotted 표기 key_entities (문자열 grounding) — 03 T3, 08 T2, 08 T5, 08 T11

원문은 YAML 계층이라 전체 dotted 문자열이 존재하지 않는다. 의미는 정확하므로 **정답·fact 문장은 그대로 두고 key_entities 만 원문 리터럴로 교체**한다.

| 턴 | 현재 key_entities | 제안 |
|---|---|---|
| 03 T3 | `wirefmt, spring.mvc.contentnegotiation.favor-parameter, spring.mvc.contentnegotiation.parameter-name, .json` | `wirefmt, contentnegotiation, favor-parameter, parameter-name, .json` |
| 08 T2 | `r37, spring.web.resources.chain.strategy.fixed.version, org.webjars:webjars-locator-lite` | `r37, fixed, org.webjars:webjars-locator-lite` |
| 08 T5 | `X-Release-Lane, 6.4.2, spring.mvc.apiversion.use.header, spring.mvc.apiversion.default, /api/**, addCorsMappings` | `X-Release-Lane, 6.4.2, apiversion, /api/**, addCorsMappings` |
| 08 T11 | `X-Client-Epoch, 6.4.2, spring.mvc.apiversion.use.header, spring.mvc.apiversion.default, ApiVersionResolver` | `X-Client-Epoch, 6.4.2, apiversion, ApiVersionResolver` |

- 대안(비권장): 검증기에 YAML 경로 재구성을 추가 → 검증기 변경 금지 조건에 어긋나므로 제안하지 않음.
- 영향: 채점 fact 불변. 엔티티 보존 지표의 대상 문자열만 바뀜(오히려 원문과 같은 형태가 되어 압축문 매칭이 정확해짐).
- 재검증: `check_grounding_v2`, `leak_entities`.

### 1-2. 미래 턴 문서 의존 — 06 T0, 06 T4

`server.port` 는 web/embedded-server-customization.md 에만 있고 그 문서는 T15 에 처음 첨부된다.

| 안 | 내용 | 장점 | 단점 |
|---|---|---|---|
| **A (최소, 권장)** | T0: 질문에서 '…and our HTTP port is 9473 … arguments select those values' 를 프로필 값만 남기고, key_entities 에서 `server.port` 삭제, F0 을 'harbor-live' 확인으로 축소. 포트 값 9473 은 사용자 값으로 질문에 남겨도 됨(정답에서 '--server.port' 언급 제거). T4: 질문을 'which source wins if the environment still supplies the old port?' 중심으로, 정답은 '명령줄 인자가 OS 환경변수보다 우선' 만 남기고 key_entities 에서 `server.port` 삭제 | 유형·첨부 규칙 불변 | 포트 관련 사용자 값 활용이 약해짐(T13 의 포트 회상 F1 은 그대로 유효) |
| B | embedded-server-customization.md 를 T0 에 함께 첨부, T15 를 same_doc_new_topic(source_turn 0, §Programmatic Customization)으로 전환 | 정답의 `--server.port` 가 근거를 얻음 | **현 구조로는 불가**: 06 의 뒤 1/3 구간(T12~T18) 첨부 턴이 T12·T15 두 개뿐이라 T15 가 첨부를 잃으면 1개가 되어 '각 1/3 구간 첨부 턴 ≥2' 규칙 위반. new 는 8→7 로 최소치는 유지. T0 이 세 문서·두 폴더가 되어 TOPIC_WARN 도 생김. 채택하려면 뒤 구간에 다른 첨부 턴을 만들어야 해 사실상 재생성 → **안 A 권장** |

### 1-3. same_doc 소제목 위반 — 11 T7, 18 T15

**11 T7** (현재: `findByNameAndStateAllIgnoringCase` — T2 가 쓴 '## Spring Data JPA Repositories')

- 수정 후 질문 예: "For the location persistence layer in a web application, which property disables Open EntityManager in View?"
- answer: `spring.jpa.open-in-view=false`
- key_facts: ["spring.jpa.open-in-view=false disables Open EntityManager in View."] (source=doc, 근거 `data/jpa-and-repositories.md` '## Open EntityManager in View' 의 "If you do not want this behavior, you should set `spring.jpa.open-in-view` to `false` …")
- 대안: '## Creating and Dropping JPA Databases' 의 `spring.jpa.hibernate.ddl-auto=create-drop`
- 영향: T7 을 참조하는 뒤 턴 없음. type 을 `fact` 로 바꿀지 결정 필요.

**18 T15** (ask2 '장기 사용 여부' 근거가 T0 이 쓴 머리말에만 있음)

- ask2 를 '## Jackson 2' 안에서 답할 수 있는 질문으로 교체: "which property namespace and customizer bean type customize it?"
- F1 = "Jackson 2 is customized with spring.jackson2.* properties and Jackson2ObjectMapperBuilderCustomizer beans." (근거 L151)
- 대안: "which value marks Jackson 2 as preferred?" → `jackson2` (L164)
- F0(spring-boot-jackson2 → ObjectMapper)은 그대로.

### 1-4. update 값 미채점 — 06 T13

- 현재 F2 [doc]: "Use spring.config.additional-location for the revised optional directory to preserve the default search."
- 제안 F2 [user]: "The location argument is --spring.config.additional-location=optional:file:/srv/harbor-overrides/, which adds to rather than replaces the default search."
  - evidence: user_turn 11 인용 + config-files 인용 유지
- 대안: F2 를 doc 그대로 두고 F1(포트) 과 합쳐… → 결합 fact 를 늘리므로 비권장.
- 재검증: 06 의 recall·synthesis user 비율(현재 5/12=42% → 6/12=50%, 상한 이내).

### 1-5. ask 미채점 — 20 T2

- 현재: F0 [user|setup] 643, F1 [doc] NamedParameterJdbcTemplate
- 제안: F2 [doc] "The row cap is set with spring.jdbc.template.max-rows." (근거 `data/jdbc-template.md` "You can customize some properties of the template by using the `spring.jdbc.template.*` properties" + "max-rows: 500")
- F0 의 config-files 인용(T1 의존용)은 setup fact 에 붙어 있어 주 정확도에 반영되지 않는다. T1 의존을 주 채점에 넣으려면 F2 에 "placed in the external configuration directory" 의미를 넣고 config-files 인용을 F2 로 옮기는 안이 있으나, fact 결합이 생기므로 **depends_on 에서 1 을 빼는 안**과 비교해 사람이 결정.

---

## 2. HUMAN_DECISION (5건)

| # | 쟁점 | 선택지 | 영향 |
|---|---|---|---|
| H1 | same_doc 소제목 기준 | (a) 프롬프트대로 `##` 기준 → 03 T14·15 T14 를 다른 `##`(Jackson 2, Gson 등)로 교체 / (b) 검증기대로 `##/###` 기준 유지 → 두 턴 PASS | (a) 4턴 수정, (b) 2턴 수정 |
| H2 | dotted 표기 key_entity | (a) 리터럴 단위 표기 규칙 명문화(권장) / (b) dotted 유지 + 검증 예외 목록 | (b) 는 검증기 완화에 해당 |
| H3 | synthesis 의 사용자 값 2개 결합(13 T13, 18 T19; 같은 패턴 13 T9, 14 T9 는 단일 ask) | (a) ask 하나를 줄여 1:1 유지 / (b) 허용 | 3 fact 제한 때문에 분리하면 doc fact 하나가 빠짐 |
| H4 | 범용 key_entities(160개) | (a) true/false/spring/mvc 등 금지 목록으로 일괄 제거 / (b) 유지 | 엔티티 보존율 수치 변화 |
| H5 | 'Record it' 형 사용자 값(12) | (a) 유지(recall 측정용) / (b) 문서 지식과 결합하는 값으로 교체 | 12 의 user 값 4개 |

---

## 3. P2 — 권장 수정 (요약)

### 3-1. fact 분리 (14건)
분리 원칙: asks 하나당 fact 하나, 3개 제한 유지.

| 턴 | 현재 → 제안 |
|---|---|
| 01 T3 F1 | "server.port … and command-line arguments override …" → F1 `server.port` / F2 command-line > config data |
| 01 T15 F0 | 속성·미디어 타입·title 결합 → 속성 / 예제(미디어 타입+title) 두 fact |
| 02 T14 F0 | 구성원+활성 프로필 → 두 fact |
| 06 T1 F2 | java -jar + optional: → optional: 만 |
| 09 T11 F1 / 13 T11 F1 | 활성화 스위치 + 배치 제약 → 두 fact |
| 10 T0 F1 | 메커니즘 + 예제 포트 5432 → 두 fact |
| 10 T1 F1 | @EnableConfigurationProperties + @ConstructorBinding 불필요 → 두 fact |
| 10 T5 F1 | 속성명 + 예제 값 500 → 두 fact |
| 18 T1 F1 | isEqualToJson 비교 + 같은 패키지 위치 → 두 fact |
| 18 T7 F0 | spring.gson.* + GsonBuilderCustomizer → 두 fact |
| 19 T4 F1 | @RequestMapping + @RestController → 두 fact |
| 13 T13 F0 / 18 T19 F0 | H3 결정에 따름 |

### 3-2. key_entities
- 옛 값 제거: 01 T4 `9187`, 04 T9 `wire`, 16 T11 `37s`, 18 T18 `wireMode`.
- 범용 토큰: 04 T3 `spring, mvc, true`, 04 T5 `spring, mvc, default, use, header` 등(H4).

### 3-3. 질문 문구
| 턴 | 현재 | 제안 |
|---|---|---|
| 01 T17 | "the service validation example we discussed … method name" | "in that service validation example, what was the method name …" |
| 04 T17 | "remind me of … the builder call" | "from that converter example, which builder call …" |
| 11 T0 | "what transaction isolation between test methods" | "what transaction and rollback behavior does it provide for each test by default?" |
| 15 T18 | "what … pattern was suggested" | "which more-specific pattern does that negotiation material give as an example" |
| 16 T13 | "command did we choose for the container builder" | "command does the container example use" |
| 20 T19 | "ENTRYPOINT did we select from the example" | "ENTRYPOINT does the uncached layered example use" |
| 19 T4 | "remind me whether …" | "tell me whether …" |

### 3-4. standalone_question 의미 누출
- 17 T14: "…does the SameSite example show…" → "…does the cookie-attribute example show…"
- 19 T2: "…why should the default package be avoided" → "…why should a Spring Boot application class not simply omit its package declaration?"

### 3-5. 근거 범위
- 03 T11 F1, 09 T16 F1, 15 T3 F2, 19 T5 F1: fact 문장을 원문이 말하는 범위로 축소(구체 문안은 등록부 suggested_fix 열).

### 3-6. 기타
- 03 T0 F0·T1 F0: 질문 외 setup → 삭제 또는 질문에 해당 요구 추가.
- 08 T0 F0·T13 F2: 'Converter/Formatter 빈 자동 등록' 대안 추가 여부(03 T0 과 일관성).
- 08 T16 F0: jar(사용자 값)와 war-only(문서) 분리 또는 source=user 재분류.
- 12 T11: depends_on 에 1 추가 검토.
- 02 T16: T9 와 같은 사실 중복 회상 → 다른 사용자 값으로 교체 검토.
- 한 턴 한 주제 13턴: 정답이 정확하므로 유지 가능. 분리하려면 문서 1회 첨부 규칙 때문에 시나리오 재구성이 필요해 재생성에 가까워짐 → 현 단계에서는 기록만 권장.

---

## 4. 수정 후 재검증 체크리스트
1. `validate_offline.py`: schema 0, grounding 0
2. 유형 최소 개수·1/3 구간 첨부·마지막 3턴 규칙(06 안 B 채택 시 필수)
3. recall·synthesis user 비율 30~50% (06 T13, 08 T16 변경 시)
4. synthesis asks–facts 1:1 (13 T13, 18 T19 변경 시)
5. `leak_entities` 및 의미 누출 재확인(standalone 수정 턴)
6. same_doc 40턴을 확정 기준(H1)으로 재계산
7. setup 규칙: 바뀐 턴마다 setup 외 fact ≥1
