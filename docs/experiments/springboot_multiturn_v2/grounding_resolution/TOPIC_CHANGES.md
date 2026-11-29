# 국소 주제 변경 전후 — 사람 검수 미완료

기준 `393cc3fc21d56f4430a406056713ab7a90867779`. 자동 검사 통과는 사람 OK가 아니다. 4문항 모두 draft.

다음 4개 턴을 직접/간접 depends_on으로 참조하는 후속 턴은 없다(`human_review_scope.json`). 모든 후속 턴도 전체 재검증했다.

## sb_api_v3_11 T7

- 변경 이유: 기존 ## 소제목 재사용을 제거하고 실제 사용하지 않은 절의 직접 근거로 교체.
- 측정 목표 전: 같은 repository 절의 대소문자 무시 파생 method 선언 회상
- 측정 목표 후: 사용하지 않은 Envers 절의 revision repository 선언/제네릭 타입 회상
- 사람 verdict: 미입력.

**변경 전 질문**

For the location repository, what is the sample method declaration that matches both name and state while ignoring case?

**변경 전 정답**

City findByNameAndStateAllIgnoringCase(String name, String state);

**변경 후 질문**

For revision-history support, what repository declaration does the sample use to combine revision access with the entity repository?

**변경 후 정답**

public interface CountryRepository extends RevisionRepository<Country, Long, Integer>, Repository<Country, Long> {

**새 채점 사실**

- `doc`: The sample declares CountryRepository extending RevisionRepository<Country, Long, Integer> and Repository<Country, Long>.

**실제 원문 근거**

- `data/openwiki/springboot-en/data/jpa-and-repositories.md:152` (본문 152), F0

> public interface CountryRepository extends RevisionRepository<Country, Long, Integer>, Repository<Country, Long> {


## sb_api_v3_18 T15

- 변경 이유: 기존 ## 소제목 재사용을 제거하고 실제 사용하지 않은 절의 직접 근거로 교체.
- 측정 목표 전: Jackson 2 module/mapper와 머리말의 지원 수명주기
- 측정 목표 후: Jackson 2 module/mapper 유지 + 동일 미사용 Jackson 2 절의 설정 namespace/customizer
- 사람 verdict: 미입력.

**변경 전 질문**

A migration branch still needs Jackson 2. Which module supplies its auto-configuration and which mapper bean does it create, and is that support intended for long-term use?

**변경 전 정답**

spring-boot-jackson2 supplies the deprecated auto-configuration and automatically configures an ObjectMapper bean when the module is on the classpath. This is migration-only support, not a long-term choice; it will be removed in a future Spring Boot 4.x release.

**변경 후 질문**

A migration branch still needs Jackson 2. Which module supplies its auto-configuration and which mapper bean does it create, and how can that mapper be customized?

**변경 후 정답**

spring-boot-jackson2 supplies the deprecated auto-configuration and automatically configures an ObjectMapper bean when the module is on the classpath. Customize it with spring.jackson2.* properties or Jackson2ObjectMapperBuilderCustomizer beans.

**새 채점 사실**

- `doc`: The spring-boot-jackson2 module automatically configures an ObjectMapper bean when present on the classpath.
- `doc`: spring.jackson2.* properties customize Jackson 2 configuration.
- `doc`: Jackson2ObjectMapperBuilderCustomizer beans provide more control.

**실제 원문 근거**

- `data/openwiki/springboot-en/configuration/json.md:151` (본문 151), F0

> Deprecated auto-configuration for Jackson 2 is provided by the `spring-boot-jackson2` module.

- `data/openwiki/springboot-en/configuration/json.md:151` (본문 151), F0

> When this module is on the classpath a `ObjectMapper` bean is automatically configured.

- `data/openwiki/springboot-en/configuration/json.md:151` (본문 151), F1

> Several `spring.jackson2.*` configuration properties are provided for customizing the configuration.

- `data/openwiki/springboot-en/configuration/json.md:151` (본문 151), F2

> To take more control, define one or more `Jackson2ObjectMapperBuilderCustomizer` beans.


## sb_api_v3_03 T14

- 변경 이유: 기존 ## 소제목 재사용을 제거하고 실제 사용하지 않은 절의 직접 근거로 교체.
- 측정 목표 전: Jackson 3 하위 Mixins의 annotation/module
- 측정 목표 후: 미사용 JSON-B 절의 자동 구성 bean/선호 구현
- 사람 verdict: 미입력.

**변경 전 질문**

Instead of changing the target JSON class, I want to mix extra annotations into it. Which annotation does Boot scan for, and which module performs that registration?

**변경 전 정답**

Boot scans application packages for @JacksonMixin classes and registers them with the auto-configured JsonMapper through JacksonMixinModule.

**변경 후 질문**

For a separate utility that uses the JSON-B API, which bean is auto-configured when an implementation is on the classpath, and which implementation is preferred?

**변경 후 정답**

A Jsonb bean is automatically configured. Eclipse Yasson is the preferred implementation, for which dependency management is provided.

**새 채점 사실**

- `doc`: A Jsonb bean is automatically configured when the JSON-B API and an implementation are on the classpath.
- `doc`: Eclipse Yasson is the preferred JSON-B implementation.

**실제 원문 근거**

- `data/openwiki/springboot-en/configuration/json.md:174` (본문 174), F0

> When the JSON-B API and an implementation are on the classpath a `Jsonb` bean will be automatically configured.

- `data/openwiki/springboot-en/configuration/json.md:174` (본문 174), F1

> The preferred JSON-B implementation is Eclipse Yasson for which dependency management is provided.


## sb_api_v3_15 T14

- 변경 이유: 기존 ## 소제목 재사용을 제거하고 실제 사용하지 않은 절의 직접 근거로 교체.
- 측정 목표 전: Jackson 3 하위 Mixins의 annotation/module
- 측정 목표 후: 미사용 Kotlin Serialization 절의 자동 구성 bean/property namespace
- 사람 verdict: 미입력.

**변경 전 질문**

For annotating a third-party DTO without modifying it, which annotation marks a Jackson mixin for automatic scanning, and which module performs registration?

**변경 전 정답**

Use `@JacksonMixin`. Boot scans application packages for those classes and registers them with the auto-configured `JsonMapper` through `JacksonMixinModule`.

**변경 후 질문**

When kotlinx-serialization-json is on the classpath, which bean is automatically configured and which property namespace customizes it?

**변경 후 정답**

A Json bean is automatically configured. Customize its configuration with spring.kotlinx.serialization.json.* properties.

**새 채점 사실**

- `doc`: A Json bean is automatically configured when kotlinx-serialization-json is on the classpath.
- `doc`: spring.kotlinx.serialization.json.* properties customize the Kotlin serialization configuration.

**실제 원문 근거**

- `data/openwiki/springboot-en/configuration/json.md:178` (본문 178), F0

> When `kotlinx-serialization-json` is on the classpath a [Json](https://kotlinlang.org/api/kotlinx.serialization/kotlinx-serialization-json/kotlinx.serialization.json/-json/) bean is automatically configured.

- `data/openwiki/springboot-en/configuration/json.md:178` (본문 178), F1

> Several `spring.kotlinx.serialization.json.*` configuration properties are provided for customizing the configuration.
