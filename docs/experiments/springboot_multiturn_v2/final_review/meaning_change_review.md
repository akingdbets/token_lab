# 의미 변경 3건: 사람 승인 전 검토표

모든 판정은 미입력이다. AI 기술 권고는 승인 완료가 아니다. 이전 문항은 `grounding_fixes/changes.json`의 `before_edited`, 현재 문항은 실제 JSON에서 가져왔다. 턴 번호는 0부터 센다.

## sb_v2_09 T0

| 항목 | 변경 전 | 현재 |
|---|---|---|
| 질문 | Our ledger database URL is jdbc:mysql://localhost/ledger73. Show its datasource property, and say what happens if we omit the URL. | Our ledger database URL is jdbc:mysql://localhost/ledger73. Show its datasource property, and which embedded database engines can Boot auto-configure without connection URLs? |
| 정답 | spring.datasource.url=jdbc:mysql://localhost/ledger73<br>Without the URL, Spring Boot tries to auto-configure an embedded database. | spring.datasource.url=jdbc:mysql://localhost/ledger73<br>Spring Boot can auto-configure embedded H2, HSQL, and Derby (deprecated); connection URLs need not be provided. |
| 측정 목표 | URL 미지정 시 자동 구성의 조건부 동작 | 지원 내장 DB 엔진·deprecated 구분 식별 |
| 의존 턴 | [] | [] |

- 변경 이유: 기존 인용이 URL 생략 동작을 직접 지지하지 않아 보조 질문을 변경했다. 원문 L65에는 본래 동작의 직접 근거도 있으므로 이 변경만이 유일한 해결책은 아니었다. 현재 U-008 출처/채점 문제는 별도로 남는다.
- 원문 근거: `data/openwiki/springboot-en/data/datasources.md:27 (Embedded Database Support), :65 (DataSource Configuration), :84 (T7 Tomcat 풀 설명)`. 정확한 quote·section·행·파일 SHA는 `fact_review.json`의 해당 턴 참조.
- 후속 영향: T7과 T16·T18의 측정 내용은 그대로. T16은 T0의 사용자 URL을 회상하므로 URL 값 유지가 중요하다. T7에 동일 소제목 충돌을 만들지 않고 URL 문서 fact를 채점하는 방안은 아직 미해결.
- 기술 권고: 현 상태 최종 승인 비권고. 의미 변경 수용과 U-008 처리안을 별도 결정.
- 사람 승인 여부: **미입력 / 승인 대기**

## sb_v2_18 T14

| 항목 | 변경 전 | 현재 |
|---|---|---|
| 질문 | For a custom configuration-properties validator, what exact bean name is required, and why should its factory method be static? | While migrating a servlet application with both JSON-library generations present, which module supplies the deprecated integration, and which property selects it for imperative HTTP conversion? |
| 정답 | Name it configurationPropertiesValidator. Make its @Bean method static so this early-created validator does not require instantiating the @Configuration class. | Use the spring-boot-jackson2 module. Set spring.http.converters.preferred-json-mapper=jackson2 for Spring MVC and imperative HTTP clients. |
| 측정 목표 | 커스텀 properties validator의 bean 이름과 static factory 이유 | Jackson 2 모듈 및 imperative HTTP mapper 선택 속성 식별 |
| 의존 턴 | [10] | [0] |

- 변경 이유: 원래 T10·T14가 properties-validation.md 머리말을 함께 인용해 same_doc 규칙 위반. 변경된 JSON 주제에는 직접 근거가 있지만 주제·측정 목표가 교체됐다. 유일하게 불가피한 해법이라는 과거 서술은 수용하지 않는다.
- 원문 근거: `data/openwiki/springboot-en/configuration/json.md:151,153,159,166 (Jackson 2)`. 정확한 quote·section·행·파일 SHA는 `fact_review.json`의 해당 턴 참조.
- 후속 영향: depends_on/source_turn 10→0, recall_distance 4→14. T0에 JSON 문서가 실제 첨부됨. 현재 T14를 depends_on으로 지목한 후속 턴은 없음. 조건부 mapper 선택은 Jackson 두 세대가 함께 존재할 때로 한정된다.
- 기술 권고: 새 문항 자체는 기술적으로 근거 적합. validator 측정 목표의 소실을 연구자가 수용하기 전에는 승인하지 않는다.
- 사람 승인 여부: **미입력 / 승인 대기**

## sb_v2_19 T4

| 항목 | 변경 전 | 현재 |
|---|---|---|
| 질문 | Change the health route from /cairn-check to /cairn-ready. What route should we keep now, and does defining our own DataSource require disabling every auto-configuration? | Change the health route from /cairn-check to /cairn-ready. What route should we keep now, and which property excludes specific unwanted auto-configuration classes? |
| 정답 | Keep /cairn-ready. No: auto-configuration is non-invasive; defining your own DataSource makes the default embedded database support back away. | Keep /cairn-ready. Use spring.autoconfigure.exclude to control the list of auto-configuration classes to exclude. |
| 측정 목표 | 사용자 DataSource 빈 정의 시 자동 구성 후퇴의 조건부 이해 | 특정 자동 구성 제외 속성 식별 |
| 의존 턴 | [3] | [3] |

- 변경 이유: 기존 Gradually Replacing 구절이 T7과 겹쳐 보조 질문을 Disabling Specific Auto-configuration Classes로 변경했다. 조건부 동작에서 속성 이름 질문으로 바뀌었다.
- 원문 근거: `data/openwiki/springboot-en/using/auto-configuration.md:51 (Disabling Specific Auto-configuration Classes)`. 정확한 quote·section·행·파일 SHA는 `fact_review.json`의 해당 턴 참조.
- 후속 영향: route /cairn-check→/cairn-ready update 및 affects=[16], depends_on=[3] 유지. T7·T16·T18의 질문·정답은 보존됐다.
- 기술 권고: 기술적 근거 적합. 보조 질문의 측정 목표/난이도 변경 수용은 사람 판단 필요.
- 사람 승인 여부: **미입력 / 승인 대기**
