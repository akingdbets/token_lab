# Spring Boot 멀티턴 v2 — 근거 오류 5건 수정 및 재검증

기준 커밋: `351041b5a02f865c3302c635ad7108995f1a304e`. 브랜치: `feature/springboot-multiturn`. 검증 일자: 2026-11-28 (KST). 아래 턴 번호는 JSON의 **0부터 시작하는 `turn` 값**이다.

20개 시나리오·381턴을 유지하면서 JSON 5개에서 각각 1개 턴만 수정했다. 기존 `validate_scenario_v2`와 `check_grounding_v2`에서 모두 통과한다. 모두 `draft`이며 이 기록은 사람의 최종 검수 판정이 아니다. 새 시나리오 생성, 모델 호출, closed-book, Replay, 별도 유료 API 호출은 실행하지 않았다.

## 변경 요약

| 오류 위치 | 실제 편집 위치 | 수정 전 → 수정 후 | 의미 변경 |
|---|---|---|---|
| sb_v2_04 / 15 | 15 | application/json → 원문 Java 상수 MediaType.APPLICATION_JSON | 답의 표현 명확화 |
| sb_v2_07 / 8 | 8 | 범위 밖 static-content 인용 → 이미 첨부된 content-negotiation의 동일 조건 | 없음 |
| sb_v2_09 / 7 | 0 | URL 생략 동작 → 지원되는 내장 DB 종류 | 앞 보조 질문 변경; 오류 턴 7 보존 |
| sb_v2_18 / 14 | 14 | custom validator → JSON 문서의 Jackson 2 구성 | 문항 주제 변경; 실제 첨부 턴 0에 의존 |
| sb_v2_19 / 7 | 4 | custom DataSource 후퇴 → 특정 자동 구성 제외 속성 | 앞 보조 질문 변경; 오류 턴 7 보존 |

다섯 건 모두 현행 규칙상 **실제 데이터셋 오류**다. 04는 의미상 JSON이 틀렸다기보다 고정 근거에 없는 식별자 표현 문제이고, 09·18·19는 원래 사실 자체가 틀렸다기보다 `same_doc_new_topic` 설계 조건의 위반이다. 규칙이나 코퍼스 소제목을 완화·변경하지 않았다. 의미가 바뀐 편집을 단순 인용 교체라고 보고하지 않는다.

정확한 필드별 전체 이전/이후 값, 변경 필드, 오류 문자열, 모든 인용의 페이지·행·소제목·해시는 [changes.json](changes.json)에 보존했다. 공식 원본의 로컬 보존본도 다시 읽어 pinned Git blob과 일치함을 확인했다: [source_proofs.json](source_proofs.json). 원본은 Spring Boot `v4.2.0`, 커밋 `3a36e91f4d92d2e5986092baf8fa1e4848098f01`이다.

## sb_v2_04 — 오류 턴 15, 편집 턴 15

오류: `sb_v2_04 턴 15: key_entity 'application/json' 가 근거 페이지·사용자 발화에 없음`

판정: 검증기 오탐 아님. 인용 코드에는 accept(MediaType.APPLICATION_JSON)이 있지만 application/json이라는 문자열은 해당 근거 범위에 없다. Java 상수의 외부 라이브러리 의미를 추론한 답이라 고정 코퍼스의 식별자 근거 조건을 충족하지 못했다. 상수가 JSON을 가리킨다는 일반적 의미가 틀렸다는 판정은 아니다.

### 오류 당시 질문·정답·근거

질문: We'll carry API versions in X-Release-Lane and default to 7.4.3. Which properties configure those choices, and what Accept media type does the functional routing example require?

정답: Set spring.mvc.apiversion.use.header=X-Release-Lane and spring.mvc.apiversion.default=7.4.3. The functional routing example uses application/json.

근거:

- fact 0: 사용자 턴 15


```text
We'll carry API versions in X-Release-Lane and default to 7.4.3.
```

- fact 1: [web/api-versioning.md](../../../../data/openwiki/springboot-en/web/api-versioning.md) L30, `(머리말)`


```text
    apiversion:
      default: 1.0.0
      use:
        header: X-Version
```

- fact 2: [web/controllers-and-routing.md](../../../../data/openwiki/springboot-en/web/controllers-and-routing.md) L95, `(머리말)`


```text
	private static final RequestPredicate ACCEPT_JSON = accept(MediaType.APPLICATION_JSON);
```

### 실제 편집 턴 — 변경 후

질문: We'll carry API versions in X-Release-Lane and default to 7.4.3. Which properties configure those choices, and which media-type constant does the functional routing example pass to accept?

정답: Set spring.mvc.apiversion.use.header=X-Release-Lane and spring.mvc.apiversion.default=7.4.3. The functional routing example uses accept(MediaType.APPLICATION_JSON).

근거:

- fact 0: 사용자 턴 15


```text
We'll carry API versions in X-Release-Lane and default to 7.4.3.
```

- fact 1: [web/api-versioning.md](../../../../data/openwiki/springboot-en/web/api-versioning.md) L30, `(머리말)`


```text
    apiversion:
      default: 1.0.0
      use:
        header: X-Version
```

- fact 2: [web/controllers-and-routing.md](../../../../data/openwiki/springboot-en/web/controllers-and-routing.md) L95, `(머리말)`


```text
	private static final RequestPredicate ACCEPT_JSON = accept(MediaType.APPLICATION_JSON);
```

수정 선택의 근거: 기존 Java 인용과 설정 근거, 사용자 setup을 그대로 보존했다. 근거에서 식별자를 지우는 대신 실제 원문의 Java 상수를 답하도록 질문·정답·key_fact·key_entity를 일치시켰다.

의미 변화: JSON을 선택한다는 기능 의미는 유지하되, 답의 표현을 MIME 문자열에서 원문에 실제 등장하는 Java 상수로 명시적으로 변경했다.

변경 필드: `question`, `asks`, `standalone_question`, `answer`, `key_facts`, `key_entities`, `review`.

공식 원본 확인: [MyRoutingConfiguration.java L20](https://github.com/spring-projects/spring-boot/blob/3a36e91f4d92d2e5986092baf8fa1e4848098f01/documentation/spring-boot-docs/src/main/java/org/springframework/boot/docs/web/servlet/springmvc/MyRoutingConfiguration.java#L20).

수정 후 이 시나리오의 스키마·근거 오류: **0건**.

## sb_v2_07 — 오류 턴 8, 편집 턴 8

오류: `sb_v2_07 턴 8: 인용 페이지 web/static-content.md 가 근거 페이지 ['web/content-negotiation.md', 'web/mvc-auto-configuration.md'] 밖`

판정: 검증기 오탐 아님. 턴 8은 new이고 depends_on=[]이다. 첨부 문서는 content-negotiation과 mvc-auto-configuration인데 static-content의 YAML을 인용했다. 전체 코퍼스에 인용이 있다는 것만으로 해당 대화 범위의 근거가 되지는 않는다.

### 오류 당시 질문·정답·근거

질문: For missing-route diagnostics, what narrower static-resource pattern does the example suggest so requests outside it can yield NoHandlerFoundException, and can I add MVC customizations without losing Boot's defaults?

정답: Set spring.mvc.static-path-pattern=/resources/**. Add a @Configuration class implementing WebMvcConfigurer without @EnableWebMvc.

근거:

- fact 0: [web/static-content.md](../../../../data/openwiki/springboot-en/web/static-content.md) L28, `(머리말)`


```text
    static-path-pattern: "/resources/**"
```

- fact 1: [web/mvc-auto-configuration.md](../../../../data/openwiki/springboot-en/web/mvc-auto-configuration.md) L34, `(머리말)`


```text
If you want to keep those Spring Boot MVC customizations and make more [MVC customizations](https://github.com/spring-projects/spring-boot/blob/3a36e91f4d92d2e5986092baf8fa1e4848098f01/documentation/spring-boot-docs/src/docs/antora/modules/reference/pages/web/servlet.adoc#L33) (interceptors, formatters, view controllers, and other features), you can add your own `@Configuration` class of type `WebMvcConfigurer` but **without** `@EnableWebMvc`.
```

### 실제 편집 턴 — 변경 후

질문: For missing-route diagnostics, what narrower static-resource pattern does the example suggest so requests outside it can yield NoHandlerFoundException, and can I add MVC customizations without losing Boot's defaults?

정답: Set spring.mvc.static-path-pattern=/resources/**. Add a @Configuration class implementing WebMvcConfigurer without @EnableWebMvc.

근거:

- fact 0: [web/content-negotiation.md](../../../../data/openwiki/springboot-en/web/content-negotiation.md) L52, `(머리말)`


```text
For a `NoHandlerFoundException` to be thrown, set `spring.mvc.static-path-pattern` to a more specific value such as `/resources/**`
```

- fact 1: [web/mvc-auto-configuration.md](../../../../data/openwiki/springboot-en/web/mvc-auto-configuration.md) L34, `(머리말)`


```text
If you want to keep those Spring Boot MVC customizations and make more [MVC customizations](https://github.com/spring-projects/spring-boot/blob/3a36e91f4d92d2e5986092baf8fa1e4848098f01/documentation/spring-boot-docs/src/docs/antora/modules/reference/pages/web/servlet.adoc#L33) (interceptors, formatters, view controllers, and other features), you can add your own `@Configuration` class of type `WebMvcConfigurer` but **without** `@EnableWebMvc`.
```

수정 선택의 근거: content-negotiation.md에 예외 발생 조건과 /resources/**가 함께 명시돼 있다. 첨부 페이지나 depends_on을 늘리지 않고 그 조건을 정확히 인용했다.

의미 변화: 질문·정답·key_facts·의존 관계 모두 동일하다. 동일 조건을 명시하는 이미 첨부된 문서의 정확한 인용으로 바꿨다.

변경 필드: `evidence`, `review`.

공식 원본 확인: [servlet.adoc L288](https://github.com/spring-projects/spring-boot/blob/3a36e91f4d92d2e5986092baf8fa1e4848098f01/documentation/spring-boot-docs/src/docs/antora/modules/reference/pages/web/servlet.adoc#L288).

수정 후 이 시나리오의 스키마·근거 오류: **0건**.

## sb_v2_09 — 오류 턴 7, 편집 턴 0

오류: `sb_v2_09 턴 7: same_doc_new_topic 이 앞서 물은 소제목과 같은 부분을 묻습니다 ['DataSource Configuration']`

판정: 검증기 오탐 아님. 턴 0의 URL 생략 동작과 턴 7의 Tomcat 튜닝이 둘 다 data/datasources.md의 DataSource Configuration 아래다. 사실 자체는 각각 옳지만 same_doc_new_topic의 다른 ##/### 소제목 조건 위반이다.

### 오류 당시 질문·정답·근거

질문: If we deliberately select the Tomcat pool, what maximum wait and active-connection limit does the tuning example use?

정답: spring.datasource.tomcat.max-wait=10000 (milliseconds), and spring.datasource.tomcat.max-active=50.

근거:

- fact 0: [data/datasources.md](../../../../data/openwiki/springboot-en/data/datasources.md) L84, `DataSource Configuration`


```text
This will set the pool to wait 10000ms before throwing an exception if no connection is available, limit the maximum number of connections to 50 and validate the connection before borrowing it from the pool.
```

### 실제 편집한 앞 턴 — 변경 전

질문: Our ledger database URL is jdbc:mysql://localhost/ledger73. Show its datasource property, and say what happens if we omit the URL.

정답: spring.datasource.url=jdbc:mysql://localhost/ledger73
Without the URL, Spring Boot tries to auto-configure an embedded database.

근거:

- fact 0: 사용자 턴 0


```text
Our ledger database URL is jdbc:mysql://localhost/ledger73.
```

- fact 1: [data/datasources.md](../../../../data/openwiki/springboot-en/data/datasources.md) L65, `DataSource Configuration`


```text
Otherwise, Spring Boot tries to auto-configure an embedded database.
```

### 실제 편집 턴 — 변경 후

질문: Our ledger database URL is jdbc:mysql://localhost/ledger73. Show its datasource property, and which embedded database engines can Boot auto-configure without connection URLs?

정답: spring.datasource.url=jdbc:mysql://localhost/ledger73
Spring Boot can auto-configure embedded H2, HSQL, and Derby (deprecated); connection URLs need not be provided.

근거:

- fact 0: 사용자 턴 0


```text
Our ledger database URL is jdbc:mysql://localhost/ledger73.
```

- fact 1: [data/datasources.md](../../../../data/openwiki/springboot-en/data/datasources.md) L27, `Embedded Database Support`


```text
Spring Boot can auto-configure embedded [H2](https://www.h2database.com), [HSQL](https://hsqldb.org/), and [Derby](https://db.apache.org/derby/) (deprecated) databases.
```

- fact 1: [data/datasources.md](../../../../data/openwiki/springboot-en/data/datasources.md) L27, `Embedded Database Support`


```text
You need not provide any connection URLs.
```

수정 선택의 근거: 턴 7의 Tomcat 수치와 뒤 synthesis를 보존하기 위해, 앞 턴의 독립적인 보조 질문 하나를 실제 다른 소제목 Embedded Database Support의 사실로 교체했다. URL setup과 의존 그래프는 그대로이며, 증거가 없는 과거 답을 붙여 넣거나 문서 소제목을 고치지 않았다.

의미 변화: 의미 변경 있음: 턴 0의 보조 질문을 URL 생략 시 동작에서 URL 없이 자동 구성 가능한 내장 DB 종류로 바꿨다. 사용자 URL 설정과 턴 7·16·18은 그대로다.

변경 필드: `question`, `asks`, `standalone_question`, `answer`, `key_facts`, `key_entities`, `evidence`, `review`.

공식 원본 확인: [sql.adoc L28](https://github.com/spring-projects/spring-boot/blob/3a36e91f4d92d2e5986092baf8fa1e4848098f01/documentation/spring-boot-docs/src/docs/antora/modules/reference/pages/data/sql.adoc#L28), [sql.adoc L113](https://github.com/spring-projects/spring-boot/blob/3a36e91f4d92d2e5986092baf8fa1e4848098f01/documentation/spring-boot-docs/src/docs/antora/modules/reference/pages/data/sql.adoc#L113).

수정 후 이 시나리오의 스키마·근거 오류: **0건**.

## sb_v2_18 — 오류 턴 14, 편집 턴 14

오류: `sb_v2_18 턴 14: same_doc_new_topic 이 앞서 물은 소제목과 같은 부분을 묻습니다 ['(머리말)']`

판정: 검증기 오탐 아님. 턴 10의 중첩 @Valid와 턴 14의 configurationPropertiesValidator는 properties-validation.md의 동일한 본문에 있다. 첫 ##/### 이전이어서 둘 다 (머리말)로 판정된다. 원래 validator 정답은 사실이지만 별도 소제목을 재방문한 문항은 아니다. Related topics는 내용 근거가 아니므로 사용하지 않았다.

### 오류 당시 질문·정답·근거

질문: For a custom configuration-properties validator, what exact bean name is required, and why should its factory method be static?

정답: Name it configurationPropertiesValidator. Make its @Bean method static so this early-created validator does not require instantiating the @Configuration class.

근거:

- fact 0: [configuration/properties-validation.md](../../../../data/openwiki/springboot-en/configuration/properties-validation.md) L121, `(머리말)`


```text
You can also add a custom Spring `Validator` by creating a bean definition called `configurationPropertiesValidator`.
```

- fact 1: [configuration/properties-validation.md](../../../../data/openwiki/springboot-en/configuration/properties-validation.md) L121, `(머리말)`


```text
The `@Bean` method should be declared `static`.
```

- fact 1: [configuration/properties-validation.md](../../../../data/openwiki/springboot-en/configuration/properties-validation.md) L121, `(머리말)`


```text
Doing so avoids any problems that may be caused by early instantiation.
```

### 실제 편집 턴 — 변경 후

질문: While migrating a servlet application with both JSON-library generations present, which module supplies the deprecated integration, and which property selects it for imperative HTTP conversion?

정답: Use the spring-boot-jackson2 module. Set spring.http.converters.preferred-json-mapper=jackson2 for Spring MVC and imperative HTTP clients.

근거:

- fact 0: [configuration/json.md](../../../../data/openwiki/springboot-en/configuration/json.md) L151, `Jackson 2`


```text
Deprecated auto-configuration for Jackson 2 is provided by the `spring-boot-jackson2` module.
```

- fact 1: [configuration/json.md](../../../../data/openwiki/springboot-en/configuration/json.md) L153, `Jackson 2`


```text
When both Jackson 3 and Jackson 2 are present, various configuration properties can be used to indicate that Jackson 2 is preferred:
```

- fact 1: [configuration/json.md](../../../../data/openwiki/springboot-en/configuration/json.md) L159, `Jackson 2`


```text
`spring.http.converters.preferred-json-mapper` (used by Spring MVC and imperative HTTP clients)
```

- fact 1: [configuration/json.md](../../../../data/openwiki/springboot-en/configuration/json.md) L166, `Jackson 2`


```text
In each case, set the relevant property to `jackson2` to indicate that Jackson 2 is preferred.
```

수정 선택의 근거: 기존 properties-validation 본문으로는 다른 소제목 조건을 충족할 수 없다. 턴 0에 실제 첨부된 configuration/json.md의 아직 묻지 않은 Jackson 2 소제목으로 단일 턴을 편집했다. 앞서 쓴 JSON 머리말·Custom Serializers and Deserializers·Mixins와 다르다. 새 근거가 턴 0 첨부 문서이므로 의존성을 그 실제 위치로 옮겼으며, 기존 validator 문항에 임의의 의존성을 붙인 것이 아니다. 두 문서 사실·condition 태그·턴 유형·새 문서 미첨부를 유지했다.

의미 변화: 의미 변경 있음: 턴 14의 사용자 정의 validator 질문을 Jackson 2 전환 질문으로 바꿨다. 유형은 유지하며 실제 첨부 문서에 맞춰 source_turn/depends_on을 10에서 0으로 변경했다. 이후 턴은 턴 14에 의존하지 않는다.

변경 필드: `question`, `asks`, `standalone_question`, `answer`, `key_facts`, `key_entities`, `depends_on`, `evidence`, `source_turn`, `recall_distance`, `review`.

공식 원본 확인: [external-config.adoc L1418](https://github.com/spring-projects/spring-boot/blob/3a36e91f4d92d2e5986092baf8fa1e4848098f01/documentation/spring-boot-docs/src/docs/antora/modules/reference/pages/features/external-config.adoc#L1418), [json.adoc L63](https://github.com/spring-projects/spring-boot/blob/3a36e91f4d92d2e5986092baf8fa1e4848098f01/documentation/spring-boot-docs/src/docs/antora/modules/reference/pages/features/json.adoc#L63), [json.adoc L72](https://github.com/spring-projects/spring-boot/blob/3a36e91f4d92d2e5986092baf8fa1e4848098f01/documentation/spring-boot-docs/src/docs/antora/modules/reference/pages/features/json.adoc#L72), [json.adoc L76](https://github.com/spring-projects/spring-boot/blob/3a36e91f4d92d2e5986092baf8fa1e4848098f01/documentation/spring-boot-docs/src/docs/antora/modules/reference/pages/features/json.adoc#L76).

수정 후 이 시나리오의 스키마·근거 오류: **0건**.

## sb_v2_19 — 오류 턴 7, 편집 턴 4

오류: `sb_v2_19 턴 7: same_doc_new_topic 이 앞서 물은 소제목과 같은 부분을 묻습니다 ['Gradually Replacing Auto-configuration']`

판정: 검증기 오탐 아님. source_turn=3 자체는 머리말만 물었지만, 중간 update 턴 4가 Gradually Replacing Auto-configuration의 DataSource 후퇴를 이미 인용했다. 턴 7의 --debug도 그 소제목에 있다. 검증기는 원본 첨부 턴뿐 아니라 사이에 같은 페이지를 사용한 턴도 검사하므로 올바른 탐지다.

### 오류 당시 질문·정답·근거

질문: When startup wiring surprises me, which switch prints the auto-configuration conditions report?

정답: Use --debug; it enables selected core debug logging and logs a conditions report to the console.

근거:

- fact 0: [using/auto-configuration.md](../../../../data/openwiki/springboot-en/using/auto-configuration.md) L29, `Gradually Replacing Auto-configuration`


```text
If you need to find out what auto-configuration is currently being applied, and why, start your application with the `--debug` switch.
```

- fact 0: [using/auto-configuration.md](../../../../data/openwiki/springboot-en/using/auto-configuration.md) L29, `Gradually Replacing Auto-configuration`


```text
Doing so enables debug logs for a selection of core loggers and logs a conditions report to the console.
```

### 실제 편집한 앞 턴 — 변경 전

질문: Change the health route from /cairn-check to /cairn-ready. What route should we keep now, and does defining our own DataSource require disabling every auto-configuration?

정답: Keep /cairn-ready. No: auto-configuration is non-invasive; defining your own DataSource makes the default embedded database support back away.

근거:

- fact 0: 사용자 턴 4


```text
Change the health route from /cairn-check to /cairn-ready.
```

- fact 1: [using/auto-configuration.md](../../../../data/openwiki/springboot-en/using/auto-configuration.md) L27, `Gradually Replacing Auto-configuration`


```text
For example, if you add your own `DataSource` bean, the default embedded database support backs away.
```

### 실제 편집 턴 — 변경 후

질문: Change the health route from /cairn-check to /cairn-ready. What route should we keep now, and which property excludes specific unwanted auto-configuration classes?

정답: Keep /cairn-ready. Use spring.autoconfigure.exclude to control the list of auto-configuration classes to exclude.

근거:

- fact 0: 사용자 턴 4


```text
Change the health route from /cairn-check to /cairn-ready.
```

- fact 1: [using/auto-configuration.md](../../../../data/openwiki/springboot-en/using/auto-configuration.md) L51, `Disabling Specific Auto-configuration Classes`


```text
Finally, you can also control the list of auto-configuration classes to exclude by using the `spring.autoconfigure.exclude` property.
```

수정 선택의 근거: 턴 7의 진단 질문을 보존하기 위해 중간 턴 4의 보조 질문만 Disabling Specific Auto-configuration Classes의 정확한 속성 질문으로 편집했다. 사용자 route 갱신과 그 이후 recall/synthesis 의미는 동일하다. source_turn=3 및 의존 그래프는 유지했다.

의미 변화: 의미 변경 있음: 턴 4의 보조 질문을 사용자 DataSource의 기본 구성 후퇴에서 특정 자동 구성 제외 속성으로 바꿨다. health route update, changes/affects, 턴 7·16·18은 그대로다.

변경 필드: `question`, `asks`, `standalone_question`, `answer`, `key_facts`, `key_entities`, `evidence`, `review`.

공식 원본 확인: [auto-configuration.adoc L21](https://github.com/spring-projects/spring-boot/blob/3a36e91f4d92d2e5986092baf8fa1e4848098f01/documentation/spring-boot-docs/src/docs/antora/modules/reference/pages/using/auto-configuration.adoc#L21), [auto-configuration.adoc L35](https://github.com/spring-projects/spring-boot/blob/3a36e91f4d92d2e5986092baf8fa1e4848098f01/documentation/spring-boot-docs/src/docs/antora/modules/reference/pages/using/auto-configuration.adoc#L35).

수정 후 이 시나리오의 스키마·근거 오류: **0건**.

## 전체 재검증

| 검사 | 결과 |
|---|---|
| 시나리오 / 턴 수 | 20 / 381, 변동 없음 |
| validate_scenario_v2 | 20/20 통과, 오류 0 |
| check_grounding_v2 | 20/20 통과, 오류 0 |
| 턴별 depends_on 및 실제 근거 사용, 인용 범위 | 전체 통과 |
| source=doc/user, 사용자 인용, setup | 전체 통과, 기존 fact_meta 보존 |
| update / recall | 40 / 60턴, 기존 규칙 통과 |
| affects 대상 정답의 변경된 사용자 값 | 모든 새 값이 대상 정답에 존재, 누락 0 |
| standalone_question 정답 누설 | 기존 leak_entities 기준 381턴 오류 0 |
| same_doc_new_topic | 40턴, 기존 다른 소제목/간격 규칙 통과 |
| 상태 | 20개 모두 draft |
| 전체 unittest | 429 tests, failures=0, errors=0, skipped=1 |

검증 상세는 [validation.json](validation.json), 테스트 원문은 [tests.log](tests.log)이다. 건너뛴 항목은 기존 `test_final_experiment_artifacts.FrozenArtifactTests`로, `Independent dataset not yet created` 조건 때문이다. 새 회귀 검사 6개는 기준 커밋의 오류 5건 재현, 수정 범위/사용자 값 보존, 실제 JSON 첨부와 소제목, 후속 질문 보존, 전체 검증 및 누설 검사를 포함한다. 테스트의 모델명/모의 응답 출력은 실제 API 호출이 아니다. 전체 실행은 offline 환경과 socket.connect 차단 아래 수행했다.

누설 검사는 기존 규칙 그대로 standalone에 원래 질문에 없던 정답 식별자가 추가되는지를 검사한다. 수정한 문항도 질문에 새 정답 상수·속성·DB명·모듈명·값을 노출하지 않음을 직접 확인했다. 예를 들어 04는 Java 상수를 질문에 미리 쓰지 않고, 18은 Jackson 2의 이름·속성·설정값을 질문에 미리 주지 않는다. 자동 통과를 전체 의미 품질에 대한 사람 검수 완료로 취급하지 않는다.

### 재실행

저장소 가상환경의 Python으로 실행한다. 다음 명령은 모델/네트워크 호출을 차단하고 전체 테스트를 수행한다. 토크나이저 캐시가 필요하다.

```sh
HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 OPENWIKI_DIR=data/openwiki/en TOKENIZER=tiktoken:o200k_base TIKTOKEN_CACHE_DIR=/private/tmp/tokenlab-tiktoken PYTHONPATH=src /Users/jeonkangmu/Desktop/token_lab/.venv/bin/python - <<'PY'
import socket
import unittest
from unittest.mock import patch
suite = unittest.defaultTestLoader.discover('tests')
with patch.object(socket.socket, 'connect', side_effect=RuntimeError('Network disabled during tests')):
    result = unittest.TextTestRunner(verbosity=2).run(suite)
raise SystemExit(not result.wasSuccessful())
PY
```

### 유지한 내용과 기록의 구분

코퍼스/OpenWiki 원문·.claims·생성 프롬프트·검증기·FastAPI 데이터·다른 15개 Spring Boot JSON은 수정하지 않았다. 시나리오 수/턴 수/턴 유형, generation 메타데이터, fact_meta, evidence_pages, changes/affects 및 사용자 인용도 보존했다. 유일한 의존 그래프 변경은 위에 설명한 sb_v2_18 턴 14의 실제 질문 주제 변경에 따른 10→0이다. generation 기록은 원래 개인 Codex 생성 기록이며 이번 손 편집을 모델 재생성으로 기록하지 않았다.

수정 전 집계는 [validation_before.json](validation_before.json)에 보존했다. 현재 `codex/validation_errors.json`은 빈 목록이며 `codex_resume_report.json`은 수정된 현재 JSON에서 다시 계산했다. 기존 `codex/generation_checks.json`, 원래 `codex/RESULTS.md` 본문, 원래 Codex review CSV/HTML 및 ignored 원본 prompt/response/event 로그는 생성 시점 이력이다. 원래 로그가 현재 편집된 JSON과 같다는 주장을 하지 않는다.

수정된 현재 데이터의 별도 검수 시트는 [CSV](../../../review/springboot_multiturn_v2_grounding_fixed_review.csv) / [HTML](../../../review/springboot_multiturn_v2_grounding_fixed_review.html)이며 381행이다. 기존 seed=20261128의 자동 표집을 그대로 사용했고, question_changed 기록으로 수정 질문을 검수 대상으로 표시한다. 표집 결과는 [review_counts.json](review_counts.json)에 있다. 모든 사람 검수 verdict/final은 비어 있고 closed-book은 `(검사 전)`으로 유지한다.

### 변경 파일

- `data/evalsets/springboot-multiturn-v2/sb_v2_04.json`
- `data/evalsets/springboot-multiturn-v2/sb_v2_07.json`
- `data/evalsets/springboot-multiturn-v2/sb_v2_09.json`
- `data/evalsets/springboot-multiturn-v2/sb_v2_18.json`
- `data/evalsets/springboot-multiturn-v2/sb_v2_19.json`
- `docs/experiments/springboot_multiturn_v2/codex/validation_errors.json`
- `docs/experiments/springboot_multiturn_v2/codex_resume_report.json`
- `docs/experiments/springboot_multiturn_v2/codex/RESULTS.md`
- `docs/experiments/springboot_multiturn_v2/grounding_fixes/REPORT.md`
- `docs/experiments/springboot_multiturn_v2/grounding_fixes/changes.json`
- `docs/experiments/springboot_multiturn_v2/grounding_fixes/source_proofs.json`
- `docs/experiments/springboot_multiturn_v2/grounding_fixes/validation_before.json`
- `docs/experiments/springboot_multiturn_v2/grounding_fixes/validation.json`
- `docs/experiments/springboot_multiturn_v2/grounding_fixes/review_counts.json`
- `docs/experiments/springboot_multiturn_v2/grounding_fixes/tests.log`
- `docs/review/springboot_multiturn_v2_grounding_fixed_review.csv`
- `docs/review/springboot_multiturn_v2_grounding_fixed_review.html`
- `tests/test_springboot_grounding_fixes.py`

이번 단계에서는 main 병합과 push를 하지 않는다.


## 재개 후 완료 확인

기존 수정 JSON은 다시 생성하거나 덮어쓰지 않았다. 5개 편집 턴이 `changes.json`의 after_edited와 정확히 일치함을 다시 확인했다. 20개·381턴은 기존 스키마/근거 검사 오류 0건이며 모두 draft다. 검수 시트에서 sb_v2_09 턴 0, sb_v2_18 턴 14, sb_v2_19 턴 4의 `review_target`에 `a: 질문 수정 (standalone_same_fact 확인)`이 있고 verdict는 비어 있음을 확인했다. sb_v2_04 턴 15도 질문 표현 변경 검수 대상이다.

남은 사람 검수: 위 세 의미 변경의 수용 여부, 변경된 question/standalone_question이 같은 사실을 묻는지, 새 정답·인용의 의미적 충분성, sb_v2_18의 새 주제와 source_turn=0의 대화 연결, 그리고 기존 시트의 의심/표본 대상이다. 자동 검증 완료와 최종 실험 승인 판정은 구분한다.

전체 테스트 재실행: 429개 실행, 실패 0, 오류 0, 건너뜀 1. 최신 원문: [tests_final.log](tests_final.log). 전체 테스트에 Spring Boot 코퍼스를 전역 지정한 첫 시도에서는 기존 FastAPI 전용 테스트 3건이 문서 부재로 실패했다. 설정을 기본 FastAPI 코퍼스로 되돌리고 Spring Boot 회귀 테스트가 자기 코퍼스를 별도로 지정하는 기존 방식으로 재실행해 통과했다. 데이터나 검증 규칙은 바꾸지 않았다. 위 재실행 명령도 이 올바른 코퍼스 설정을 사용한다.

추가 기록: `grounding_fixes/tests_final.log`, `grounding_fixes/completion_check.json`. API 호출, closed-book, Replay, main 병합 및 push는 실행하지 않았다.
