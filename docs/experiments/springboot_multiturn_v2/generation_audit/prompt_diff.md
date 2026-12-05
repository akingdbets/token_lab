# 생성 프롬프트 전체 diff 및 영향

기준: d92aa404의 파일. 두 프롬프트는 Spring Boot 생성 시점 351041b와 byte 단위로 동일하다([evidence.json](evidence.json) files). FastAPI v3는 1519396부터 보존된 버전이다. **FastAPI 최초 샘플 2개는 v2였으므로 이 diff만으로 FastAPI 전체20개의 실제 생성 지시문을 대표하지 않는다.**

- FastAPI 전체 파일 SHA-256: `7e637f26a4621fb229ea58aa03e5459f10a6212d7a2bf5a2d29bf6ffbe2d104d`
- Spring Boot 전체 파일 SHA-256: `8211376b6d893af41ff412ad16864e3fbac62c74235204c092196231a46e69d9`
- 런타임 system/user/repair 세 섹션의 Spring Boot `FastAPI` 잔존 횟수: **0/0/0**.
- 문서 머리말의 FastAPI 참조는 계보 설명이며 load_gen_prompt가 모델에 보내는 섹션에 포함되지 않는다.
- repair 섹션은 동일하다. 20개 prompt.json/26개 request와 이벤트 user 텍스트를 재구성 입력에 대조했고 일치했다.

## 변경별 분류

| 위치(FA→SB) | 분류 | 변경 | 영향 |
|---|---|---|---|
| 파일 제목·소개 L1–6→L1–7 | A(메타데이터) | Spring 이름·계보 및19~20 목표 설명 | ## system 이전이므로 모델에는 전달되지 않음. SHA는 바뀜 |
| system L24→L25 | A | FastAPI→Spring Boot | 같은 실험 역할의 도메인 치환 |
| user L92→L93 | B | timedelta 예시→선택한 server port의 정확한 property 값 | Python 예시를 설정 도메인 표현으로 변경. user 값 사용 규칙 유지 |
| user L125–128→L126–132 | B + **C** | 짧은 페이지를 관련 주제끼리 묶고8~9개를 넘는 bundle 허용 설명 추가 | 최대2페이지/턴·exactly once 문구는 유지. 입력 단위 수/문서 경계는 바뀌므로 순수 기술명 치환으로 볼 수 없음 |
| user L132–133→L136–137 | B | cookie/token/middleware 예시→profile/port/grace period 예시 | 명시적 닫힌 synthesis·asks↔facts1:1 유지 |
| user L142→L146 | **C** | 16~20→19~20 목표 | validator는16~20 그대로지만 생성의 선택 범위가 좁아짐 |
| user L161→L165 | A/B | FastAPI/Depends 일반지식→Spring Boot/@Bean 일반지식 | 문서 특이 사실을 선호하는 원칙 유지 |

A=도메인 치환, B=Java·설정·문서 구조에 맞춘 기술적 변경, C=생성 규칙/난이도에 영향을 줄 실질 변경, D=의도치 않은 의미 오류. **전체 diff에서 D에 해당하는 누락/잔존 FastAPI 지시는 발견하지 못했다.** C가 의도된 조정이라는 점과 방법론 차이가 없다는 주장은 다르다. 본 감사는 C를 기록한다.

16~20 범위, 필수 type·거리·synthesis·update/affects·same_doc·source·setup·example·asks/facts·최대3·누설·조건/혼동·근거·repair 정책 중 누락된 원문 섹션은 없다. 다만 범위가19~20으로 변경됐고 bundle 정책 설명이 늘었다. quote<200, exact-once, example 비중 목표 등 **프롬프트에 있다고 해서 모두 validator가 검사하는 것은 아니다.**

## 전체 unified diff

```diff
--- src/prompts/mt_scenario_gen_v3.md
+++ src/prompts/mt_scenario_gen_springboot_v3.md
@@ -1,6 +1,7 @@
-# mt_scenario_gen_v3
+# mt_scenario_gen_springboot_v3
 
-multiturn-v2 시나리오 후보 생성 프롬프트 (생성 모델 gpt-6.1-sol). `src/multiturn/scenario_gen.py` 가 읽는다.
+Spring Boot multiturn-v2 시나리오 후보 생성 프롬프트 (생성 모델 gpt-6.1-sol).
+FastAPI mt_scenario_gen_v3의 규칙을 유지하고 기술 표현과 요청된 19~20턴 목표만 도메인에 맞춘다. `src/multiturn/scenario_gen.py` 가 읽는다.
 `{pages}` 는 묶음 페이지 원문, `{bundle}` 은 페이지 경로 목록, `{scenario_id}`·`{topic}` 은 bundles.json 의 값이다.
 `## repair` 는 검사 오류가 있을 때 1회만 보내는 재요청이다.
 
@@ -21,7 +22,7 @@
 ## system
 
 You design evaluation scenarios for a study of conversation-history compression in multi-turn LLM assistants.
-A scenario is a realistic multi-turn conversation in which a developer builds something with FastAPI and asks an assistant
+A scenario is a realistic multi-turn conversation in which a developer builds something with Spring Boot and asks an assistant
 questions. The assistant only knows what the documentation pages attached in the conversation say, plus what the user
 said earlier in the conversation.
 You write the user turns, the reference answers, the key facts a correct answer must convey, and verbatim evidence quotes.
@@ -89,7 +90,7 @@
 - Introduce 3 to 5 such values in the "question" text of new or followup turns (state the value plainly in the user's words).
   Pick values that are unusual enough that nobody could guess them (17 minutes, not 30 minutes; X-Tenant-Key, not X-Token),
   and invent your own: do not reuse the example values in this paragraph.
-- Reference answers of later turns must use these values where they apply (for example the code uses timedelta(minutes=17)).
+- Reference answers of later turns must use these values where they apply (for example a property uses the exact server port the developer chose).
 - A key fact whose essential value comes from what the user said has "source": "user", and its evidence quotes the user's
   message: {{"quote": <exact words from that turn's "question">, "user_turn": <that turn>, "fact_idx": ...}}.
   The quoted user turn must be this turn or a turn reachable through depends_on (directly or through the chain).
@@ -126,20 +127,23 @@
 
 - A turn asks about one topic. Do not combine unrelated documents or unrelated questions in one user message.
   Attach two pages in one turn only when they continue the same topic; otherwise use separate turns.
+  This Spring Boot corpus has short focused pages: the bundle may contain more than 8 or 9 pages. Group related short pages
+  in the same new turn when needed, still at most two pages per turn, and attach every page exactly once. Do not repeat text
+  or add unrelated documents to increase history length.
 
 # Question size
 
 - Every turn except synthesis asks about 1 or 2 things only. "asks" lists them (1 or 2 entries).
   Do not chain several questions into one message.
-- Synthesis questions name each thing they ask, one by one, with a closed answer ("which cookie name and token lifetime are we
-  using now, and which status does the middleware return for a rejected preflight?"). Never ask open-ended requests such as
+- Synthesis questions name each thing they ask, one by one, with a closed answer ("which profile name and server port are we
+  using now, and which property changes the shutdown grace period?"). Never ask open-ended requests such as
   "give me a plan", "a checklist", "summarize", "an overview", "walk me through". In synthesis turns "asks" and "key_facts"
   correspond 1:1 in order (key fact i answers ask i), so they have the same length (2 or 3).
 - At most 3 key facts per turn.
 
 # Required structure (the validator checks all of these)
 
-- 16 to 20 turns. Turns 0 and 1 are "new".
+- 19 to 20 turns for this Spring Boot dataset (within the unchanged v2 validator range of 16 to 20). Turns 0 and 1 are "new".
 - Every bundle page is attached exactly once across the scenario (so the conversation history grows past 15k tokens).
   Split the turns into thirds by index; each third must contain at least 2 turns that attach pages.
 - Minimum counts: new 7, followup 2, recall 3, synthesis 2, update 2, same_doc_new_topic 2.
@@ -158,7 +162,7 @@
   "going back to", "in the docs". Point back only through the conversation itself.
 - Prefer facts a model would NOT know without the pages: the specific example values these pages use
   (example tokens, secrets, usernames, item names, numbers, header values in the examples) and the exact behavior they describe.
-  Avoid general FastAPI/HTTP knowledge (what 404 means, that Depends injects dependencies).
+  Avoid general Spring Boot/HTTP knowledge (what 404 means, that @Bean registers a bean).
   Tag key facts that ask for such a page-specific example value "example" (aim for at least a third of the "doc" facts).
 - Use values and names that look alike across the bundle pages (different status codes, defaults, ports, header names or
   parameter names in several pages) only where mixing them up actually gives a wrong answer. Tag only those key facts
```

## 실제 실행의 차이(파일 diff 밖)

API는 system+user를 chat/completions에 보내고 repair 때 assistant JSON과 user repair를 다시 보낸다(src/multiturn/scenario_gen.py:60–64,129–130). Codex는 system 문자열을 baseInstructions로 주고 첫 user 및 이후 repair만 같은 native thread에 보낸다(scripts/springboot_codex_generate.py:50–60,102–110). 명시적 repair 지시는 동일하나 API의 오류 목록에는 dash bullet, Codex에는 줄바꿈만 붙는다. 이는 의미 규칙 누락은 아니다.

Spring Boot는 전달된 사용자 입력을 native item/completed 이벤트로 확인했지만 thread/start의 baseInstructions 송신 파라미터 전체는 events에 echo되지 않는다. 따라서 저장된 system 문자열과 코드 경로를 검증한 것이며 숨은 플랫폼 지시문까지 동일하다고 단정하지 않는다. 프롬프트 전체 SHA가 동일하지 않은 것은 의도한 변경을 반영한 결과이고, 모델에 전달되지 않는 머리말도 SHA에 포함된다.
