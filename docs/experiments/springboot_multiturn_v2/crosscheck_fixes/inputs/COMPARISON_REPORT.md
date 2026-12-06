# Spring Boot 멀티턴 v2 — Claude·ChatGPT 독립 검수 비교 및 통합 문제 목록

- 비교 일자: 2026-11-29 (KST)
- 원본 데이터셋(`sb_v2_01~20.json`), `status: draft`, 사람 `verdict` 칸은 **수정하지 않았다**. 이 문서는 사람 검수 완료 기록이 아니다.
- 판정 기준: 고정 OpenWiki(`data/openwiki/springboot-en/`) 원문과 원본 JSON. ChatGPT의 지적을 정답으로 가정하지 않고 46건을 하나씩 다시 대조했다.

---

## 0. Claude 1차 결과 확정

비교 전에 Claude의 381턴 결과를 수정 없이 동결했다. 아래 해시는 1차 산출물과 같다. 비교 과정에서 확인된 정정 사항은 1차 파일을 고치지 않고 **통합 목록에만** 반영했다(5절).

| 파일 | SHA-256 |
|---|---|
| CLAUDE_REVIEW_REPORT.md | `8b7acd4cc0cb…` |
| claude_review_all_381.csv | `958a5103fe54…` |
| claude_fact_review_all_770.csv | `6ad446cb8606…` |
| claude_issue_register.csv | `9ac09e74938b…` |
| claude_proposed_fixes.md | `501a4b888dd4…` |
| claude_entity_grounding.csv | `447ee76dcc64…` |

(전체 해시는 `frozen/claude_v1/SHA256SUMS`에 있다.)

---

## 1. 두 검수의 범위와 수치

| 항목 | Claude | ChatGPT | 비고 |
|---|---:|---:|---|
| 검수 턴 / fact | 381 / 770 | 381 / 770 | 양측 동일 |
| 문서 인용 / 사용자 인용 | 725 / 206 | 725 / 206 | 원본 재계산과 일치 |
| 인용 문자열 불일치 | 0 | 0 | 일치 |
| 문제 지적 단위 | 턴 97 (+전역 4) | 상세 46건, 턴 44 | |
| 가장 높은 등급 | P1 34턴 | P0 19건(18턴) | 등급 체계가 다름(Claude P1 ≈ ChatGPT P0) |
| 결함 미검출 턴 표기 | PASS 284 + PASS·P2 25 | "특정 결함 미검출" 337 | ChatGPT는 미검출 턴에 판단 근거를 남기지 않음 |

ChatGPT의 질문 유형 분포(multi 290, fact 48, code 42, procedure 1)는 원본 재계산과 일치한다. FastAPI v2 비교 수치(98,098토큰, multi 281 등)는 첨부 ZIP에 FastAPI 자료가 없어 **확인 불가**다.

---

## 2. 4개 구분 결과

### 2.1 턴 단위
| 구분 | 턴 수 |
|---|---:|
| 두 AI 모두 지적 | 33 |
| Claude만 지적 | 64 |
| ChatGPT만 지적 | 11 (타당 3, 기각 8) |

### 2.2 ChatGPT 46건 재검증 결과
| 재검증 | 건수 | 비교 구분 |
|---|---:|---|
| 타당 | 33 | 공통 26, 공통(심각도 차이) 5, ChatGPT만 2 |
| 부분 타당 | 4 | 공통 1, 공통(심각도 차이) 2, 충돌 1 |
| 진단 기각, 문제 자체는 존재 | 1 | 충돌 1 (16/T2) |
| 기각 | 8 | ChatGPT만-기각 8 |

---

### 2.3 두 AI 모두 문제라고 판단한 항목 (34건, 턴 33)

**(가) 문서 지식이 setup/user fact에 섞여 채점되지 않음 — 14턴, 양측 모두 최고 등급**
08/T1, 08/T8, 09/T0, 09/T10, 11/T11, 15/T0, 15/T15, 16/T3, 16/T4, 18/T1, 20/T1, 20/T3, 20/T4, 20/T11(F0)
- 원본 재확인: 각 턴의 F0 또는 F1이 `[user/setup]`이면서 `server.port`, `spring.datasource.url`, `--spring.profiles.active`, `spring.mvc.static-path-pattern` 등을 담고 있거나, 질문이 요구한 식별자가 어떤 fact에도 없다. 15/T0, 18/T1, 08/T8, 09/T10은 ChatGPT가 "채점 사실 누락", Claude가 "setup masking"으로 이름만 다르게 부른 같은 결함이다.

**(나) 근거 인용이 fact를 뒷받침하지 않음**
16/T12, 06/T18, 14/T0, 14/T4, 14/T13, 08/T13, 16/T7, 20/T11(F1), 03/T5, 06/T12, 08/T5, 09/T13, 11/T3
- 모두 원문 재확인 결과 직접 근거 문장이 같은 문서에 있다. 예: buildpacks.md L23(layers.idx), logging-levels.md L31 마지막 문장(SPRING_APPLICATION_JSON), profiles.md L40 첫 문장(@Profile 위치), mvc-auto-configuration.md L36 첫 문장(WebMvcRegistrations), content-negotiation.md L21(`?format=json`).
- 09/T13, 11/T3은 Claude가 1차에서 fact NOTE(간접 인용)로만 남긴 것을 ChatGPT가 이슈로 올렸다. 통합 시 근거 보강 대상으로 올렸다.

**(다) 거짓 전제**: 20/T16 — 질문의 "we discussed configuring" SameSite 논의가 T0~T15 어디에도 없다.

**(라) 회상 fact의 user+doc 결합**: 18/T13, 20/T13 — 결함이라는 점은 공통, 등급은 다르다(3절).

**(마) 의미 변경 턴**: 18/T14, 19/T4(양측 조건부 수용), 04/T15(양측 메모, 수정 불요), 09/T0(결론 충돌, 3절).

**(바) 출처 합성**: 04/T14 `422.html` — 결함이라는 점은 공통, 등급은 다르다(3절).

---

### 2.4 Claude만 발견한 문제 (64턴)

ChatGPT는 이 턴들을 "특정 결함 미검출"로 두었고 판단 근거를 남기지 않았다. 따라서 명시적으로 반대한 것이 아니라 **놓친 것**으로 분류했다. Claude가 1차에서 P1으로 판정한 15턴은 비교 과정에서 원본 JSON을 다시 열어 모두 재확인했다.

| 유형 | 턴 | 원본 재확인 근거 |
|---|---|---|
| `parameter-name` 비채점 | 04/T5, 04/T11, 15/T3, 15/T4, 18/T8, 18/T11 | 6턴 모두 doc fact는 `favor-parameter` 하나뿐이고, 질문은 "configuration / two settings"를 요구 |
| 기타 식별자 비채점 | 05/T5, 06/T3(스위치), 08/T11, 15/T11 | `--spring.profiles.active`, `spring.mvc.apiversion.use.header`가 setup 값 fact에만 있음 |
| update/synthesis 의존 누락 | 09/T4, 12/T11, 13/T11, 04/T13 | `changes.from` 값이 처음 등장한 턴(T1/T1/T2)과 T6이 depends_on 폐포에 없음(자동 검사로도 재현) |
| 반대 사례 인용 | 06/T5 | placeholders.md L31의 "`${demo.itemPrice}`를 쓰면 `demo.item-price`는 고려되지 않는다" 문장을 정반대 fact의 근거로 인용 |
| 같은 단락 다른 문장 | 01/T7 | web-security.md L61·L48 둘째 문장 인용, 직접 근거는 L48 첫 문장 |
| 그 밖의 P2·참고 | 49턴 | 독립 사실 결합 15, 문서-회상형 recall 11, 부분·약한 근거 8, 근거 문장 오선택(부분) 3, update 속성 키 비채점 4, same_doc 약한 연결 3, 대체 정답·과잉 fact·스위치 간접 채점·의존·엔티티 각 1 |

ChatGPT가 setup 혼합을 11건만 찾은 이유는, 그 11건이 모두 **setup fact 문자열 안에 식별자가 직접 들어간** 경우이기 때문으로 보인다. 반면 "질문이 식별자를 요구하는데 어떤 fact에도 식별자가 없는" 경우(`parameter-name` 6턴 등)는 문자열 검사로 잡히지 않는다. 이 유형은 질문과 fact를 대조해야 드러나며, 채점 왜곡 효과는 같다.

---

### 2.5 ChatGPT만 지적한 문제 (11턴 · 10건)

| ChatGPT # | 턴 | 재검증 | 근거 |
|---|---|---|---|
| 35 | 03/T10 | **타당 — Claude 누락** | F1 "MVC uses a different ConversionService…"의 인용은 conversion-service.md L17 둘째 문장뿐이고, 첫 문장 "Spring MVC uses a different `ConversionService`…"가 없다. 같은 인용 패턴을 전수 탐색해 **15/T5 F1에서도 같은 결함을 새로 발견**했다 |
| 36 | 06/T3 | **타당 — Claude 누락** | 원본 재확인 결과 F0의 문서 인용은 profiles.md L40의 "In the case where `@ConfigurationProperties` are scanned…" 한 문장뿐이다. fact(명시 등록)와 **반대 분기**다. Claude는 같은 턴에서 setup 문제만 지적했다. 같은 질문 구조의 05/T5는 두 문장을 모두 인용해 정상이다 |
| 23 | 01/T8 | 기각 | `@Validated` 코드 줄과 함께 L21 서술 문장을 인용하고 있다 |
| 24 | 01/T14 | 기각 | YAML `ko: "UTF-8"`이 예제 fact를 직접 입증하고, 속성명은 L88 문장으로 따로 인용됨 |
| 25 | 14/T5 | 기각 | L21·L59 서술 문장과 함께 인용됨 |
| 26 | 17/T10 | 기각 | YAML 줄로 예제 값을 직접 입증 |
| 27 | 18/T15 | 기각 | L101·L103 트리 줄로 경로가 구성됨. 서술문 보강은 선택 사항 |
| 44 | 02/T0 | 기각 | ChatGPT 서술("최하위 YAML만")과 달리 jdbc-template.md L47 `spring.jdbc.template.*` 문장이 함께 인용됨. 같은 패턴에서 L47이 빠진 곳은 20/T0뿐이며 Claude가 지적함 |
| 45 | 02/T11 | 기각 | 02/T0과 같음 |
| 46 | 20/T15 | 기각(오기재) | 이 턴은 actuator Gradle 의존성 질문이다. 프로필·환경 설정이나 사용자 값이 전혀 없어, "프로필/환경 설정 조합" 지적이 턴과 맞지 않는다 |

ChatGPT가 P2 "짧은 근거 인용 점검"으로 올린 5건(#23~27)은 ChatGPT 스스로도 "결함이 아닐 수 있음"이라고 적었고, 재검증 결과 모두 결함이 아니었다.

---

## 3. 판단이 충돌한 항목과 더 타당한 판단

### 3.1 sb_v2_09 T0 의미 변경 — ChatGPT "수용 보류" vs Claude "유지 + 최소 수정"
- **원문 근거**: 새 보조 질문(URL 없이 자동 구성되는 내장 DB)은 datasources.md L27 "Spring Boot can auto-configure embedded H2, HSQL, and Derby (deprecated) databases. You need not provide any connection URLs."로 직접 뒷받침된다.
- **영향 범위**: 이 턴의 역의존 폐포는 T7·T16·T18이다. T16은 URL 값, T7·T18은 Tomcat 예제만 쓰므로 바뀐 보조 질문의 영향을 받지 않는다.
- **원 질문으로 되돌릴 경우**: T0과 T7이 다시 같은 DataSource Configuration 소제목을 써서 same_doc 규칙 위반이 되살아난다. ChatGPT는 보류 이후의 대안을 제시하지 않았다.
- **판단: Claude 쪽이 더 타당하다.** 변경은 유지하되, 양측이 공통으로 지적한 F0 setup 혼합(`spring.datasource.url`)은 반드시 고친다. 다만 측정 목표가 "조건부 동작"에서 "목록 회상"으로 바뀐 점은 ChatGPT 지적대로 변경 이력에 남기고 사람이 서명해야 한다.

### 3.2 sb_v2_16 T2 — ChatGPT "과잉 일반화 가능성(P2)" vs Claude "근거 문장 오선택(P1)"
- application-annotation.md L79: "…`MyApplication` is just like any other Spring Boot application except that `@Component`-annotated classes and `@ConfigurationProperties`-annotated classes are not detected automatically…" — fact는 원문을 문자 그대로 옮긴 것이라 과잉 일반화가 아니다.
- 실제 결함은 이 L79가 인용되지 않고, 코드 주석과 `@Import` 줄만 인용된 것이다. ChatGPT가 참고 문서로 든 project-structure.md는 이 fact와 무관하다.
- **판단: Claude 쪽이 더 타당하다.** evidence를 L79로 교체한다(통합 2순위).

### 3.3 등급만 다른 항목
| 턴 | ChatGPT | Claude 1차 | 통합 | 더 타당한 쪽과 이유 |
|---|---|---|---|---|
| 04/T14 | P0 | P2 | **3순위** | Claude. F0 `422.html`은 non-setup이라 주 정확도에서 이미 채점된다. 출처 라벨이 섞인 것은 출처별 분석에만 영향을 준다 |
| 06/T18 | P0 | P2 | **2순위** | 중간. 인용이 SPRING_APPLICATION_JSON을 전혀 언급하지 않으므로, Claude가 16/T12에 적용한 기준과 같게 반드시 수정해야 한다. 다만 judge 점수에는 영향이 없어 P0은 과하다 |
| 08/T13 | P1 | P2 | **2순위** | ChatGPT. 인용에 WebMvcRegistrations가 없다. Claude의 1차 등급이 자기 기준과 맞지 않았다 |
| 14/T4, 14/T13 | P1 | P2 | **2순위** | ChatGPT. T0과 같은 무관 문장이므로 "반복"이라는 이유로 등급을 낮출 근거가 없다 |
| 18/T13, 20/T13 | P1 | PASS·P2 | **4순위(규칙 명시)** | Claude. 질문이 "comparison expression / assignment"를 요구하고, 회상 fact는 non-setup으로 채점된다. 슬롯 3개가 모두 차 있어 분리하면 종합 항목 하나를 잃는다. 수정보다 "회상 fact는 사용자 값과 함께 쓰인 식별자를 포함할 수 있다"는 규칙을 명시하는 편이 적절하다. setup으로 바꾸면 안 된다는 점은 양측이 같다 |
| 16/T12, 20/T16, setup 15턴 | P0 | P1 | 1~2순위 | 같음. 양측 모두 반드시 수정 |

---

## 4. 통합 문제 목록 요약 (`integrated_issue_list.csv`, 111건)

| 우선순위 | 건수 | 수정 |
|---|---:|---|
| **1순위** 반드시 수정 — 채점·출처 직접 영향 | 25 | 필수 |
| **2순위** 반드시 수정 — 근거·의존 결함(점수 불변) | 15 | 필수 |
| 3순위 수정 권고 | 41 | 권고 |
| 4순위 사람 판단 / 분석 시 주의 | 30 | 선택·결정 |

**반드시 수정할 턴: 38턴**(1~2순위 40건). Claude 1차의 34턴에서, 등급을 조정한 06/T18, 08/T13, 14/T4, 14/T13이 추가됐다. 06/T3은 이미 1차에 포함돼 있었고, 비교에서 결함 하나가 더 붙었다.

**1순위 (25)**
04/T5, 04/T11, 05/T5, 06/T3, 08/T1, 08/T8, 08/T11, 09/T0, 09/T10, 11/T11, 15/T0, 15/T3, 15/T4, 15/T11, 15/T15, 16/T3, 16/T4, 18/T1, 18/T8, 18/T11, 20/T1, 20/T3, 20/T4, 20/T11(F0), 20/T16
→ setup fact는 사용자 값만 남기고, 속성·스위치·메서드는 `source=doc` fact와 문서 인용으로 분리한다. 20/T16은 질문의 전제 문구를 삭제한다.

**2순위 (15)**
01/T7, 04/T13, 06/T3(F0 근거), 06/T5, 06/T18, 08/T13, 09/T4, 12/T11, 13/T11, 14/T0, 14/T4, 14/T13, 16/T2, 16/T12, 20/T11(F1 근거·문서 첨부)
→ evidence를 직접 근거 문장으로 교체한다. depends_on을 보완한다(09/T4 +1, 12/T11 +1, 13/T11 +2, 04/T13 +6).

**3순위 (41)**: 부분 근거 보강(03/T10, 15/T5, @TestConfiguration 4턴 포함), 빈 슬롯이 있는 결합 fact 분리, 대체 정답 허용(03/T0), 과잉 fact(16/T16), update 턴의 속성 키 채점 검토, 19/T9 의존, README 현행화.

**4순위 (30)**: 의미 변경 3건 서명(09/T0, 18/T14, 19/T4), 04/T15 메모, 문서-회상형 recall 표현(04/T9, 04/T16, 06/T17 등), same_doc 약한 연결(12/T7 등), 회상 fact 규칙 명시(18/T13, 20/T13), 분석 단계 주의(반복 사실, 엔티티 지표 기준, 유형·토큰 층화 — 층화는 ChatGPT 제안).

---

## 5. 비교로 확인된 Claude 1차 결과의 정정 사항

1. **누락 2건(ChatGPT가 맞음)**: 06/T3 F0의 반대 분기 인용, 03/T10 F1의 부분 근거.
2. **신규 1건**: 15/T5 F1. 03/T10과 같은 인용 패턴을 전수 탐색해 찾았고, 양측 모두 놓쳤던 항목이다.
3. **상향 4건**: 09/T13, 11/T3(ChatGPT 지적), 11/T16, 13/T3(같은 인용 패턴). Claude는 fact NOTE에만 남겼던 것을 근거 보강 대상으로 올렸다.
4. **등급 일관성 조정 4건**: 06/T18, 08/T13, 14/T4, 14/T13을 P2에서 반드시 수정(2순위)으로 올렸다. 기준은 "인용이 fact의 핵심 대상을 전혀 언급하지 않으면 반드시 수정"이며, Claude가 16/T12·14/T0에 적용한 것과 같다.
5. 그 밖에 Claude 1차 판정 중 재검증으로 뒤집힌 것은 없다.

---

## 6. 결론

- **공통 결론**: 기준 정답 자체가 틀린 문항은 양측 모두 찾지 못했다. 최대 위험은 "**질문이 요구한 Spring Boot 식별자가 setup/user fact에 숨어 주 정확도에서 채점되지 않는 구조**"라는 데 양측 판단이 같다.
- **차이의 성격**:
  - ChatGPT는 식별자가 setup 문자열에 직접 들어간 11건과 근거 문장 문제를 정확히 잡았다. 그러나 질문-fact 대조가 필요한 같은 유형(`parameter-name` 6턴 등), 의존 누락 4턴, 반대 사례 인용(06/T5)을 놓쳤다.
  - ChatGPT의 46건 중 9건은 결함이 아니거나 진단이 맞지 않았다(짧은 인용 5, 원본과 다른 서술 2, 턴과 맞지 않는 오기재 1, 16/T2 진단).
  - Claude는 1차에서 2건을 놓쳤고, 근거 결함 4건의 등급이 자기 기준과 맞지 않았다.
- **최종 권고**: 통합 1~2순위 **38턴**을 고친다. 고치는 범위는 20/T16 질문 문구 한 곳을 빼면 `key_facts`, `fact_meta`, `evidence`, `evidence_pages`, `depends_on`에 한정된다. 그 다음 검증기에 두 가지 검사(setup 식별자 검사, update 출처 의존 검사)를 추가하고 재검증한 뒤, 의미 변경 3건을 사람이 서명해야 확정 논의가 가능하다. 모든 항목은 사람 검토 전 AI 의견이다.

### 산출물
| 파일 | 내용 |
|---|---|
| `COMPARISON_REPORT.md` | 본 보고서 |
| `gpt_46_reverification.csv` | ChatGPT 46건별 Claude 1차 판정, 재검증 결과(타당/부분 타당/기각), 비교 구분, 원문 근거 |
| `integrated_issue_list.csv` | 중복을 제거한 통합 문제 111건(우선순위, 필수 여부, 비교 구분, 양측 판정, 수정안, 근거) |
