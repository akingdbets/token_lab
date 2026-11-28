# Spring Boot 멀티턴 v2 생성 방법론 감사

2026-11-29 KST. 작업 브랜치 `feature/springboot-multiturn`, 입력 기준 `d92aa4048011a61eebbcba2cbeb66ad261c5e905`.
**감사만 수행했다. 시나리오·정답·key_facts·검증기·기존 검수 판정은 수정하지 않았고, 생성·유료 API·closed-book·Replay를 실행하지 않았다.**

## 결론

Spring Boot는 FastAPI **v3의 핵심 평가 설계와 Python 메시지 조립/JSON 파서/파생 필드/검증 함수를 재사용**했다. 저장된 생성 기록 안에서는 문서 원문 전달, schema 오류 최대1회 보정, grounding 실패로 추가 생성하지 않는 정책을 충실히 따랐다. 그러나 **“FastAPI와 완전히 동일한 생성 방법/실행 조건으로 생성했다”는 무조건적 기술은 근거가 부족하거나 사실과 다르다.**

명시할 차이는 (1) FastAPI의 v2 2개+v3 18개 계보와 Spring의 v3파생20개, (2) 19~20턴으로 좁힌 목표와 더 많은 문서 경계, (3) API 대 Codex native 세션, (4) seed·출력 한도·reasoning 제어 차이, (5) 서버 snapshot 미확인, (6) 결과 type/길이/채점 fact 분포 및 검수 단계 차이다. **방법론 재사용과 분포 동등성은 별개이며, 후자는 성립하지 않는다.**

전체42개 비교 항목: 실질적인 방법론 차이 존재 14개, 동일 21개, 도메인 차이만 존재 2개, 증거 부족으로 확인 불가 5개. 자세한 판정은 [comparison.csv](comparison.csv). 동일 판정은 해당 규칙/구현 조각의 범위에 한정하며 전체 프로토콜 동일성을 뜻하지 않는다.

연구 보고서에는 다음처럼 제한해서 쓸 수 있다.

> Spring Boot 시나리오는 FastAPI 멀티턴 v2의 v3 평가 설계, 메시지 구성·파싱 및 공통 규칙 검증을 재사용했다. 도메인에 맞춰 기술 예시, 문서 bundle 구성 및19~20턴 목표를 조정했고, 개인 ChatGPT 인증의 Codex native 세션에서 gpt-6.1-sol 논리 모델로 생성했다. API 기반 FastAPI와 동일한 서버 snapshot·샘플링·전체 플랫폼 지시문은 확인하지 못했으므로 생성 조건이 완전히 통제된 동일 절차라고 주장하지 않는다.

## 1. 읽은 자료와 버전 경계

- `src/multiturn/scenario_gen.py` 전체: loader L41–57, build_messages L60–64, parse L67–75, API 설정 L82–85, 생성/검증/보정/저장 L88–146, CLI 옵션 L149 이후.
- `src/prompts/mt_scenario_gen_v3.md`와 `src/prompts/mt_scenario_gen_springboot_v3.md` 전체. full SHA/diff/각 변경 영향은 [prompt_diff.md](prompt_diff.md).
- `src/multiturn/scenario_v2.py` 전체와 기반 `src/multiturn/scenario.py`; bundle JSON 두 파일 전체, FastAPI generation 메타데이터20개 및 README/DESIGN/scenarios_report.
- `scripts/springboot_codex_generate.py` 전체 및 개인 Codex 생성 README/RESULTS/generation_checks/local_run_artifacts. 원시192파일의 해시,20세션의 모든 request/response 및 incoming events를 실제로 읽어 교차 확인했다.
- 최초 Spring 결과 `351041b`, 현재 `d92aa404`, 이전 grounding/통합검수 기록을 구분했다. 현재 코드만 보고 과거 실행을 단정하지 않았다.

| 시점 | 확인 내용 |
|---|---|
| e0767a4 / 0de6e8c | 초기 샘플 계보(v1 단계); 현재 최종20개와 같다고 쓰지 않음 |
| 6afa558 | 최종 계보에 남는 샘플2개의 v2 재생성본, 각각19턴 |
| 1519396 | v3 프롬프트/규칙 도입, 샘플은 손 수정; 두 번째 샘플은20턴으로 분할 |
| ead6f6d | 나머지18개 v3 최초 보존 draft+closed-book 주석 |
| 023689f / bb72e3e | 오탐 수정·검수·setup분리·FastAPI20개 final |
| fdadcd4 | Spring 전용 프롬프트·bundle 및 공용 함수 경로 인자 확장. API 인증 실패 준비 단계 |
| 351041b | 개인 Codex 어댑터와20개 실제 생성 결과 최초 커밋. 최초20개는770 facts |
| 4b7ffbf / 86d3bcc | grounding5건 수정 및 사람 검수 준비 |
| d92aa404 | 교차 검수 반영78턴 수정,807 facts; U008 미해결 및30건 사람 판단 필요 |

[evidence.json](evidence.json)의 files.snapshot_sha256로 확인한 결과 **현재 Spring 프롬프트·bundle·scenario_gen·Codex 어댑터·scenario_v2는351041b의 바이트와 동일**하다. 프롬프트·bundle은 fdadcd4에도 있다. 다만 Codex 어댑터는 생성 후351041b에 최초 커밋됐으며 각 요청에 “실행한 Python 소스 git SHA”를 직접 찍지 않았다. 따라서 **351041b를 보존 소스 스냅샷으로 사용하고 실행 경로를 로그와 대조한 것**이지 실행 당시 HEAD가351041b였다고 주장하는 것은 아니다.

FastAPI의 실제 API raw run 폴더 `results/scenario_gen/`는 현재 worktree와 프로젝트 루트 모두에서 찾지 못했다. metadata의 run_id만 존재한다. 6afa558·ead6f6d 보존 JSON과 소스 이력은 읽었지만 실제 HTTP payload·finish_reason·실제 schema 오류 목록을 재현한 것은 아니다. 이를 증거 부족으로 분리했다.

## 2. FastAPI API 실행 흐름

`load_gen_prompt`는 파일의 system/user/repair 섹션만 취하고 전체 파일 SHA를 계산한다. 현재 코드의 경로/모델/bundle 인자는 fdadcd4에서 확장됐으나 FastAPI 기본값은 그대로다. FastAPI18개의 메타데이터는 v3 단축 해시 `7e637f26a462`, 샘플2개는 v2 `14ed07361f1b`다.

`build_messages`는 bundle의 page 순서대로 `=== PAGE: path ===` 블록 안에 corpus text.strip()을 넣고 system+user를 만든다. 별도 요약·생성문서 변조 단계는 없다(L60–64). `make_llm`→`configure_llm`은 model gpt-6.1-sol, 기본 출력40000, reasoning server_default 및 temperature server_default를 설정한다. `src/llm.py:L334–351`의 payload는 model/messages/seed 등이며, 거부된 인자는400 응답 후 조정한다(L357–396). 이 HTTP 호환성 재시도는 schema 보정 횟수와 다른 계층이다.

`llm.chat` 후 request/response 설정·텍스트·usage/cost·finish 정보를 저장하는 설계다. parse_json은 fence 또는 첫/마지막 brace 사이를 JSON 파싱한다. fill_derived로 거리를 계산한 뒤 validate_scenario_v2(형식뿐 아니라 asks·누설·의존 등 규칙)를 실행한다. 오류 때만 assistant 전체 응답+repair 오류 목록을 붙여 기본1회 재요청한다. grounding은 이 루프 종료 **후** 실행하고, 실패로 루프를 다시 시작하지 않는다. scenario가 있으면 generation metadata/status=draft를 채우고 저장한다. 기존 파일 보호는 없어서 _save가 덮어쓸 수 있다.

현재 final generation metadata의 attempts는2회12개·1회8개(합32회)이나 원시 로그가 없어 어떤 오류로 보정했는지는 확인 불가다. “최종20개 모두 v3로 같은 시점·같은 검증기로 생성”은 실제 이력과 맞지 않는다.

## 3. Spring Boot 실제 실행과 로그 검증

사용하지 못한 API wrapper `scripts/springboot_multiturn_v2.py`/과거 README의0개·만료키 문구는 fdadcd4 준비 이력이다. **실제20개 생성 경로는 `scripts/springboot_codex_generate.py`**다. 과거 문서의 키 갱신 지시는 이번 감사에서 실행하지 않았다.

어댑터는 API LLM 객체를 만들지 않고, 환경 allowlist 및 forced_login_method=chatgpt로 CLI app-server를 시작한다(L17–35). 개인 ChatGPT 요약·요청 논리 모델/provider를 검증한다. system 문자열을 thread/start의 baseInstructions, 첫 user를 turn/start에 전달한다(L50–60). read-only·approval never·project instructionSources=[]가 기록된다. explicit developerInstructions는 빈 문자열이다. 요청/응답/settings, prompt, session, auth 요약, incoming native events 및 checks를 보존한다.

동일 load_gen_prompt/build_messages/parse_json과 fill_derived/validate/check_grounding을 import한다(L83–111). `range(2)`가 최초+보정1회 한도를 고정한다. repair는 동일 native thread에 추가 user 입력으로 보내며, native history와 API의 명시적 재전송 history는 완전 동일하다고 증명할 수 없다. 최종 JSON에 generation 및 draft만 채운다. 기존 output이 있으면 재생성하지 않는다(L93–96).

원시 기록 검증 결과:

- `codex/local_run_artifacts.json`의 **192파일 전부 존재, 해시 불일치0**.
- prompt hash20/20 일치, **20개 원본 system/user 요청이 현재 동결 문서·bundle로 재구성한 내용과 일치**. 총242개 문서 블록은 LF 정규화/strip 외 요약·잘림 없음.
- 모든26회의 request 사용자 텍스트가 native userMessage와 일치하고, agentMessage가 response text와 일치한다. saved request의 repair history 및 repair 오류 목록도 일치한다.
-26개 응답을 같은 parser/fill_derived/validator로 재검사해 저장된 schema 오류와 일치했다. 마지막20개를 metadata/status만 처리하면 **351041b의 JSON과 정확히 일치**한다.
- 최초 schema 실패6개: 누설5, source-cue1. 각각 한 번 보정 후 통과했다. grounding 최초5건은 실패한 채 저장됐고 그 이유의 추가 자동 생성은 없었다. 상세는 아래 trace 표.
- sample2 마지막 완료 `1795871194761` ms < remaining 최초 시작 `1795871209646` ms로 선후 관계가 확인된다. 코드도 sample2의 schema+grounding0을 검사하고 나머지로 진행한다(L86–91).
- completed native turns26, reasoning completed item25. tool 호출0, compaction 이벤트0. MCP startup status 알림80개가 있어 모든 플랫폼 도구 inventory가 완전히 제거됐다고는 주장하지 않는다. 보존 outgoing RPC 전체가 없으며 baseInstructions wire echo도 없다.
- initialize 응답의 userAgent로 CLI **0.169.0-alpha.11.1**을 확인했다. 단지 현재 설치된 binary 버전을 보고 과거 버전을 추정하지 않았다.

API가 실패 시 scenario=None으로 비우는 것과 달리 Codex는 예외에서 s를 비우지 않는 차이도 있다(L106–107). 두 번째 JSON 파싱 실패 시 앞 invalid 객체를 남길 수 있는 잠재 문제다. **실제26응답은 모두 파싱 가능했으므로 이 결함으로 현재20개가 오염된 증거는 없다.** 향후 파이프라인 보완 권고이지 이번 데이터 재생성 근거는 아니다.

## 4. 규칙 동등성과 검증기 한계

[comparison.csv](comparison.csv)의 M04–M27에 모든 요청 항목을 분리했다. 최소 type 수·recall 거리·synthesis 범위·update/affects·same_doc·source·setup·asks·최대3·누설·조건/혼동은 같은 최종 공용 규칙이다. 다만 **규칙 텍스트, 코드가 검사하는 조건, 실제 데이터 준수**는 다르게 보고해야 한다.

- `Every bundle page exactly once`는 두 프롬프트 F:L143/B:L147에 있지만 validator에는 첨부 Counter 검사가 없다. 원생성 Spring20개와 FastAPI 최종20개는 직접 전수 재계산상 준수한다. **현재 Spring sb_v2_20의 property-precedence.md가 T11/T12 중복**이며 기존 validate/grounding은0을 반환한다. 이는 d92aa404의 근거 보완이 만들었던 입력 노출 정책 회귀다. evidence.json의 attachment_order에 정확한 순서를 보존했다.
- 최대2페이지·followup의 직전 턴 의존/무첨부 역시 전수 재계산했다. 모든 비교 집합은 이를 지키지만 이 부분을 코드가 전부 강제한다고 쓰지 않는다. 모델은 bundle 목록 순서 그대로가 아니라 시나리오에 맞춰 첨부 순서를 정할 수 있다. thirds별 첨부 턴≥2는 코드가 검사한다(V:L285–290).
- quote<200은 강제되지 않는다. 생성 Spring28/929, 현재65/986, FastAPI최종4/1070 인용이200자 이상이다. 현재 긴 근거는 교차 검수 때 직접 지지를 보강한 산문이 주원인이며 experiment history는 evidence 문자열이 아니라 첨부 페이지/Q/A로 계산되므로 긴 인용 수 자체가 입력 토큰 증가를 뜻하지 않는다.
- example 비중1/3은 aim이지 경성 조건이 아니다. 생성 Spring3개, 현재6개, FastAPI최종4개 시나리오가 그 목표보다 낮다. 3~5 사용자 값은 한 fact가 여러 값을 담거나 질문에만 주어진 값도 있어서 **new/followup user fact 수를 값 개수로 간주하지 않았다**. evidence의 해당 proxy는 판정에 쓰지 않는다.
- 인용 존재/문서 범위/엔티티/소제목 검사는 의미 entailment나 source 라벨의 정답성을 증명하지 않는다. U008 및 이전 교차검수 지적처럼 구조 통과와 채점 타당성은 별개다.
- FastAPI18개 생성 시점 ead6f6d와 Spring fdadcd4 사이에는 공통 제목 오탐 제외, literal entity fallback, user 대안 grounding 처리와 final 상태 허용 차이가 있다. 핵심 validate_scenario_v2 함수는 동일하지만 전체 validator byte는 같지 않다. 023689f의 승인된 FastAPI 사후 보정과 fdadcd4의 공용 버그 수정으로 설명되며 Spring용 수치 완화는 아니다.

## 5. 모델 호출 조건 판정

| 항목 | FastAPI 기록/코드 | Spring 실제 로그 | 판정 |
|---|---|---|---|
| 요청 모델 | gpt-6.1-sol | gpt-6.1-sol/provider openai | 요청명 동일 |
| 불변 서버 모델 ID | served_model에 alias; raw response 없음; client fallback 가능 | provider_served_snapshot=null | 확인 불가 |
| reasoning | metadata null, server_default | thread/start reasoningEffort=low20/20 | 제어 방식 차이, 실제 동등성 미확인 |
| temperature | 요청 안 함(null) | 미지정/미관측(null) | 실제 기본값 동일성 확인 불가 |
| seed | metadata42 | 미지정(null) | 다름;42도 결정론 보장 아님 |
| 출력 한도 |40000/max_completion_tokens | 대응 한도 미지정·미관측 | 다름 |
| system | API system 메시지 | native baseInstructions | 제공 문자열은 재사용, 전체 플랫폼 지시문 미확인 |
| repair | assistant JSON 포함 전체 messages 재전송 | 같은 native thread에 repair user 추가 | 문맥 상태/숨은 reasoning 차이 가능 |
| finish/usage | API finish/raw_usage/cost 기록 설계, raw 미보유 | native completed/usage, API usage/cost=null | 지표가 다름 |

FastAPI `served_model=gpt-6.1-sol`도 snapshot 증명이 아니다. src/llm.py:L404–419,450–456은 서버 model이 없으면 요청명을 fallback으로 기록할 수 있다. 따라서 **양쪽 모두 실제 서버 snapshot의 동일성을 입증하지 못했다.** API default effort/temperature의 실제 수치를 추정하지 않았다. Native context window475000이 기록됐고 compaction 관측0이지만 API와 전체 문맥 스택이 같다는 뜻은 아니다.

Native 사용량 합계는 input732565/output209138 등으로 보존돼 있으나 API 청구량이 아니다. 이번 감사는 모델 호출을 안 했고, 과거 개인 Codex 생성에 대한 API 비용/실제 snapshot 메타데이터를 새로 만들어 기록하지 않았다.

## 6. 데이터셋 특성 — 생성과 수정 구분

FastAPI “최초 보존 합성”은 원시 응답이 아니라 **6afa558의 v2 샘플2개+ead6f6d의 v3 나머지18개**다. sample2의 후속 분할 전이므로380턴이다. ead6f6d에는 closed-book 주석도 있으므로 이를 서버 원시 생성본이라고 부르지 않는다. 현재 FastAPI는 최종381턴/835 facts다. Spring 생성본은 모든 마지막 raw response와 일치가 확인된351041b(770), 수정본은d92aa404(807)다.

| 항목 | FastAPI 최초 보존 합성 | FastAPI 최종 | Spring 생성 351041b | Spring 수정 d92aa404 |
|---|---|---|---|---|
| 시나리오/턴 | 20/380 | 20/381 | 20/381 | 20/381 |
| new/followup/recall/synthesis/update/same_doc | 160/40/60/40/40/40 | 161/40/60/40/40/40 | 161/40/60/40/40/40 | 161/40/60/40/40/40 |
| multi/code/fact/procedure | 278/86/9/7 | 281/84/10/6 | 290/42/48/1 | 290/42/48/1 |
| key_facts | 813 | 835 | 770 | 807 |
| setup 수 / 비율 | 92 / 11.32% | 102 / 12.22% | 94 / 12.21% | 88 / 10.90% |
| source doc/user | 600/213 | 621/214 | 570/200 | 613/194 |
| recall+synthesis source doc/user | 137/106 | 137/106 | 130/105 | 130/105 |
| bundle pages min/median/max | 8/9.0/9 | 8/9.0/9 | 9/12.0/14 | 9/12.0/14 |
| bundle 문서 토큰 min/median/max | 14718/16627.0/19015 | 14718/16627.0/19015 | 14602/16080.0/18199 | 14602/16080.0/18199 |
| reference history min/median/max | 16675/18495.0/21275 | 16675/18495.0/21275 | 16198/17619.5/19733 | 16198/17614.5/20366 |
| 인용 ≥200자 / 전체 | 4/1046 | 4/1070 | 28/929 | 65/986 |

최종 history는 기존 scenario_report/ratio_overflow 정의와 같이 **마지막 질문 직전, turn0~n−2의 user_message(첨부 문서 포함)+참고 정답 토큰 합**이다. system·마지막 질문/정답·모델 실제 출력·API framing은 제외한다. 토크나이저 o200k_base를 로컬 사용했다. 실제 Replay trajectory/압축 성능 측정값이 아니다. FastAPI는 mt_answer_v2, Spring은 동일 user 템플릿에 도메인 system 이름만 바꾼 것을 사용하며 system은 계산에서 빠진다.

번호를 나란히 둔 것은 **주제가 매칭된 실험 쌍이라는 뜻이 아니다**. 전체 첨부 순서·각 시나리오 facts/source/tag/validation 결과·해시/통계는 evidence.json에 있다.

| 번호 | FA bundle | SB bundle | FA 최종 history | SB 생성 history | SB 수정 history | FA recall 거리 | SB recall 거리 | SB synthesis 의존수 |
|---|---|---|---|---|---|---|---|---|
| 1 | 9 | 14 | 18191 | 19733 | 19733 | 6,15,7 | 6,13,17 | 3,2 |
| 2 | 9 | 14 | 20782 | 18639 | 18639 | 8,12,16 | 8,16,12 | 3,3 |
| 3 | 8 | 13 | 19599 | 17277 | 17277 | 9,8,16 | 10,16,13 | 3,2 |
| 4 | 9 | 11 | 17421 | 16385 | 16390 | 8,16,12 | 9,12,12 | 4,3 |
| 5 | 9 | 13 | 16693 | 17158 | 17158 | 9,12,12 | 7,16,11 | 3,4 |
| 6 | 9 | 14 | 17690 | 18554 | 18554 | 9,15,15 | 9,16,10 | 3,2 |
| 7 | 8 | 12 | 17457 | 18546 | 18546 | 9,15,17 | 6,15,17 | 3,3 |
| 8 | 8 | 12 | 19509 | 16597 | 16597 | 9,16,9 | 8,8,16 | 3,3 |
| 9 | 8 | 10 | 18668 | 17372 | 17386 | 9,13,16 | 8,16,13 | 3,3 |
| 10 | 9 | 11 | 19645 | 18275 | 18275 | 7,16,6 | 9,16,6 | 3,2 |
| 11 | 9 | 10 | 17236 | 18408 | 18408 | 9,16,14 | 9,13,12 | 3,2 |
| 12 | 9 | 11 | 19326 | 17721 | 17721 | 9,6,9 | 9,15,13 | 3,2 |
| 13 | 9 | 9 | 21275 | 17010 | 17010 | 9,15,7 | 7,16,7 | 3,4 |
| 14 | 8 | 13 | 18825 | 18099 | 18099 | 9,8,6 | 9,16,15 | 3,3 |
| 15 | 9 | 11 | 17348 | 17066 | 17066 | 9,16,5 | 9,13,17 | 3,2 |
| 16 | 9 | 14 | 20626 | 16198 | 16198 | 9,6,14 | 9,11,14 | 3,2 |
| 17 | 8 | 12 | 16675 | 18304 | 18304 | 8,12,7 | 9,12,17 | 3,3 |
| 18 | 9 | 11 | 16972 | 16968 | 16978 | 8,16,12 | 8,16,9 | 3,3 |
| 19 | 9 | 14 | 19216 | 17518 | 17508 | 8,11,13 | 9,16,5 | 3,3 |
| 20 | 8 | 13 | 18322 | 18932 | 20366 | 9,15,6 | 8,13,17 | 3,3 |

FastAPI와 Spring은 최종 turn_type 개수는 같으나 **code84 vs42, fact10 vs48**, bundle 경계수, 길이 및 source/fact 집계는 다르다. 이 관측은 생성기의 인과효과만을 입증하지 않는다. corpus의 원문 보존/Codex 방식과 기존 FastAPI의 재서술 구조, 주제 구성, sample v2 계보, 플랫폼과 검수 단계가 함께 바뀌었다. source/user 비율 및 type·history·문서 token·recall거리·synthesis폭으로 층화하고, FastAPI v3 18개만의 민감도 분석을 함께 보고하는 것이 적절하다. 기준 정답을 길게 만들거나 쉬운/어려운 문항을 버려 수치를 맞추는 것은 권고하지 않는다.

최종 recall+synthesis user 비중은 FastAPI106/243=43.62%, Spring105/235=44.68%로 모두30~50% 집계 범위다(규칙은 시나리오별이며 모든 최종 시나리오도 통과). synthesis 직접 의존수는 FA 2/3/4/5개가2/34/3/1턴, SB는2/3/4개가8/29/3턴이다. 같은 최소 규칙이 동일한 분포를 뜻하지 않는다.

## 7. 연구 판단과 최종 검수 전 권고

1. **충실히 따랐는가?** v3 핵심 설계·동일 helper/최종 규칙·한 번 schema 보정·grounding 실패 보존은 확인했다. 전체20개를 API 방식·동일 sampling·동일 서버 snapshot·동일 프롬프트로 생성했다는 주장은 불가하다.
2. **타당성에 영향을 줄 차이?** bundle 경계/길이/type, 19~20 목표, API/CLI role/상태, effort·seed·출력cap, source provenance 및 사후 검수 차이를 통제변수/제한으로 보고한다. 플랫폼 차이가 실제 성능에 미치는 크기는 이번 감사로 측정하지 않았다.
3. **재생성이 필수인가?** 현재 증거로 **전체 재생성이 반드시 필요하다고 판단하지 않는다**. Spring20개는 실제 저장 입력·출력이 연결되고 파서/로그 훼손이 없다. 동일 sampling의 통제 실험이 연구의 필수 주장이라면 별도 동일 실행환경 cohort가 필요할 수 있으나 원래 FastAPI snapshot/기본값 미관측을 재생성만으로 소급 해결할 수는 없다. 기존 자료는 조건을 명시한 외부 일반화 자료로 유지할 수 있다. 이번에 재생성은 하지 않았다.
4. **보고할 변수?** 생성 프롬프트/코드·bundle hash와버전, v2/v3 계보, 플랫폼·논리 모델/unknown snapshot, effort/seed/temperature/cap의 관측·미관측, 문서/질문 type와 history/recall/synthesis/source/setup/fact 분모, 큐레이션 단계와 승인 상태, closed-book 미실행을 보고한다.
5. **최종 검수 전 필수 해결?** 현재 sb_v2_20 중복첨부는 원래 exact-once 원칙과 충돌하므로 별도 승인 아래 해결하거나 프로토콜 예외로 연구 설계를 명시해야 한다. U008(source/setup와same_doc 충돌) 및 의미 변경3건/30개 연구 결정도 닫히지 않았다. FastAPI raw run 확보·정확한 동일성 주장 축소·성능에 따른 선별 금지 정책을 먼저 확정한다. 근거 없는 과거 sampling 값 복원이나 validator 완화는 하지 않는다.

## 8. 검증·보존과 재현

보조 [audit_checks.py](audit_checks.py)는 이 폴더의 evidence.json만 쓰며 원본은 읽기만 한다. socket.connect를 차단하고 local tokenizer cache를 사용한다. scenario_gen.generate/main, Codex Session/main, closed-book, Replay 실행 진입점은 호출하지 않았다. 문서/답변/참고 history를 로컬 계산한 것을 Replay 실행으로 혼동하지 않는다.

```sh
HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 \
TIKTOKEN_CACHE_DIR=/private/tmp/tokenlab-tiktoken OPENWIKI_DIR=data/openwiki/en PYTHONPATH=src \
python docs/experiments/springboot_multiturn_v2/generation_audit/audit_checks.py
```

로컬 ignored native 원시로그192개와 캐시가 있어야 완전 재현된다. Git으로 공유된 해시 목록만으로 원시 로그 내용을 복원할 수는 없다. FastAPI 원시로그는 이번 환경에서 부재하므로 확보 후 별도 보완해야 한다. 이 한계를 확인 불가 판정으로 남겼다. 새 일반 프로젝트 테스트를 돌려 이미 통과한 데이터의 의미 타당성을 다시 승인했다고 쓰지 않으며, 이번에는 감사 스크립트 자체의 실데이터 전수 assertions와 보존 해시 확인을 수행했다.

아래 표의 경로는 각 `results/springboot_codex/<generation.run_id>/`다. prompt/request/checks의 키와 JSON line, events의 완료 행을 근거로 삼는다. 모든 마지막 response는 metadata와 status 처리 후351041b와 일치한다.

| 시나리오 | 시도 | 초기 schema 오류 | 이벤트 완료 행 | 원생성 grounding 오류수 |
|---|---|---|---|---|
| sb_v2_01 | 2 | sb_v2_01 턴 3: standalone_question 에 원래 질문에 없던 key_entity ['kestrel_aux_.*'] (답 누설) | 8315,16625 | 0 |
| sb_v2_02 | 1 | 없음 | 7891 | 0 |
| sb_v2_03 | 1 | 없음 | 8190 | 0 |
| sb_v2_04 | 2 | sb_v2_04 턴 7: standalone_question 에 원래 질문에 없던 key_entity ['@JacksonMixin'] (답 누설) | 7798,15590 | 1 |
| sb_v2_05 | 1 | 없음 | 7900 | 0 |
| sb_v2_06 | 1 | 없음 | 8582 | 0 |
| sb_v2_07 | 1 | 없음 | 7511 | 1 |
| sb_v2_08 | 1 | 없음 | 8236 | 0 |
| sb_v2_09 | 1 | 없음 | 7251 | 1 |
| sb_v2_10 | 1 | 없음 | 8428 | 0 |
| sb_v2_11 | 1 | 없음 | 7131 | 0 |
| sb_v2_12 | 2 | sb_v2_12 턴 13: standalone_question 에 원래 질문에 없던 key_entity ['MockMvc'] (답 누설) | 8307,16604 | 0 |
| sb_v2_13 | 2 | sb_v2_13 턴 3: standalone_question 에 원래 질문에 없던 key_entity ['@TestConfiguration'] (답 누설) | 7141,14281 | 0 |
| sb_v2_14 | 1 | 없음 | 8231 | 0 |
| sb_v2_15 | 1 | 없음 | 7569 | 0 |
| sb_v2_16 | 1 | 없음 | 8295 | 0 |
| sb_v2_17 | 1 | 없음 | 7545 | 0 |
| sb_v2_18 | 2 | sb_v2_18 턴 7: standalone_question 에 원래 질문에 없던 key_entity ['@JacksonMixin'] (답 누설) | 7387,14765 | 1 |
| sb_v2_19 | 2 | sb_v2_19 턴 16: 질문에 출처 단서 'back to the' | 7692,15377 | 1 |
| sb_v2_20 | 1 | 없음 | 7897 | 0 |

이전 JSON40개(양 도메인)의 SHA와 주요 코드/프롬프트/bundle 버전별 SHA를 evidence.json에 고정했다. 커밋 대상은 generation_audit/의 신규 자료뿐이며 데이터셋·검증규칙·기존 검수 결과 및 다른 worktree는 변경하지 않는다. main 병합·push 없음.
