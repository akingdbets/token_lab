# 실제 API 실행 및 검수 방법

실행 기준 worktree HEAD는 `22ade0f3177bdb878545a4b815381708ade3b500`이다. 실행한 기준 구현은 `src/multiturn/scenario_gen.py`, 해당 파일의 마지막 변경 커밋은 `fdadcd43e076825bf21c1aa0eb9238f5d4aabcc8`이다. 이 작업에서 기준 생성기, FastAPI 기본 경로, `src/prompts/mt_scenario_gen_v3.md`, `src/multiturn/scenario_v2.py`는 변경하지 않는다.

`scripts/springboot_api_generation.py`는 별도 생성기가 아니라 기존 `scenario_gen.main(argv)` 진입점을 호출하는 실행·HTTP 기록 래퍼다. 기존 코드의 문서 bundle 로딩 → build_messages → make_llm(LLM(role="answer")) → generate → parse_json → fill_derived → validate_scenario_v2 → 최대 1회 스키마 repair → check_grounding_v2 → rule_report → generation/status=draft 저장 흐름을 그대로 실행한다. JSON 오류도 원래 repair 대상이다. grounding 실패는 재생성하지 않는다. 새 결과를 수동으로 고쳐 검사를 통과시키지 않는다.

## 인증과 설정

worktree에는 `.env`가 없다. 따라서 래퍼가 프로젝트 루트 `/Users/jeonkangmu/Desktop/token_lab/.env`의 **명시적인 ANSWER_BACKEND/ANSWER_BASE_URL/ANSWER_API_KEY**만 읽어 프로세스에 설정한다. generic LLM_API_KEY, GEN_API_KEY, JUDGE_API_KEY는 비워 과거 키 fallback을 막는다. `.env`를 복사하거나 수정하지 않는다. Codex CLI/ChatGPT 인증은 사용하지 않는다. 프로세스는 새 Answer 키로 `https://api.openai.com/v1/chat/completions`를 호출한다. 키 원문·Authorization 헤더는 기록하지 않는다.

요청 모델은 `gpt-6.1-sol`로 고정한다. 서버 응답 model 필드는 원본 HTTP 응답에서 별도 집계한다. 이 문자열이 alias인 경우 내부 snapshot/가중치 버전까지 동일하다고 해석하지 않는다. 동일 제공 모델/계산 경로의 보장은 응답에서 확인 가능한 범위로 한정한다.

FastAPI 기준 기본 설정을 그대로 사용한다.

- reasoning_effort=server_default: 요청에 보내지 않음. 실제 내부 reasoning level은 확인 불가.
- temperature=server_default: 요청에 보내지 않음. 실제 내부 temperature는 확인 불가.
- 출력 상한 40,000; seed=42(best effort).
- 원래 LLM의 max_tokens 거부(HTTP 400) 감지 후 max_completion_tokens로 재전송하는 처리를 그대로 사용. 이 400과 후속 요청 둘 다 기록.
- 스키마 repair 최대 1회(최대 생성 응답 2개). HTTP 차원의 오류 재시도와 별개다.
- HTTP 기본 최대 시도는 CFG.max_retries(기본 3), 연결 오류·timeout 뒤 추가 대기는 기존 (5,15,30,60,120)초. timeout의 서버 도달·과금 여부는 확인 불가로 기록하며 무과금이라고 단정하지 않음.
- tiktoken:o200k_base는 로컬 사전 추정만 사용한다. 실제 사용량 집계는 서버 usage만 사용.

## 프롬프트·문서 입력

별도 `mt_scenario_gen_springboot_api_v3.md`는 원본 FastAPI v3의 전체 텍스트에서 제목, FastAPI→Spring Boot, Python timedelta→Java Duration, 기술 예시만 치환했다. 전체 diff는 `prompt_diff.patch`다. 16~20턴, 유형별 최소 수, recall 거리, synthesis, update, same_doc, source/setup, fact 최대 3개, evidence/대안 규칙과 repair 문장은 그대로다. 과거 Codex 파생 프롬프트의 19~20턴 강제 및 짧은 페이지 묶음 안내는 가져오지 않았다. 기존 bundle 순서와 OpenWiki 페이지 원문을 build_messages가 그대로 읽는다. 기존 후보의 질문·정답·fact는 생성 입력에 넣지 않는다.

FastAPI의 v2 프롬프트 파일럿 2개와 v3 본 실험 18개를 구분한다. 이번 생성 규칙 비교 대상은 **FastAPI v3 18개**이며, FastAPI 전체 20개가 모두 v3로 생성됐다고 기술하지 않는다.

새 출력 경로는 `data/evalsets/springboot-multiturn-v2-api/`, ID는 `sb_api_v3_01`~`sb_api_v3_20`이다. 기존 `data/evalsets/springboot-multiturn-v2/`는 보존한다.

## 2개 샘플 선행 검증

첫 2개를 각각 dry-run한 뒤 실제 API로 생성했다. 두 샘플은 19턴씩 38턴, 85 facts/setup 12개이며 원래 schema/grounding 오류 0, bundle 중복/누락/외부/과다 첨부 0, 엔티티 누출 0이었다. 대안 답변은 없었다. `sample_gate.json`에 그 시점의 결과를 보존한 뒤 나머지 18개를 3개씩 독립 실행했다. 병렬화는 시나리오 간 실행만 바꾸며 각 시나리오의 생성·스키마 repair 흐름은 기존 함수 그대로다. 사람 승인이나 의미적 무오류를 뜻하는 gate가 아니다.

## 여섯 가지 후속 검사

A. 기존 leak_entities/validate 검사와 추가 답변 값·식별자 문자열 후보 검사를 구분한다. 추가 휴리스틱은 오탐 가능하므로 사람 의심 항목으로 남긴다. 자유로운 의미적 누출 전체가 자동 검증됐다고 주장하지 않는다.

B. 기존 `src/multiturn/closed_book_v2.py`는 gpt-6-luna(server_default reasoning/temperature, 출력 4096)로 knowledge와 grounded 지시문 **두 종류 모두 문서·대화 없이** 답하게 하고 deepseek-flash fact_judge_v3/per_fact로 채점한다. 사용자의 후속 명시 지시에 따라 **JUDGE 키를 사용하지 않고 Closed-book 전체 보류**. 답변만 먼저 호출하거나 임의 모델/키로 바꾸지 않는다. 이 보류를 0% 정확도로 보고하지 않는다.

C. 이번 OpenWiki grounded 검사는 원래 check_grounding_v2(문자 인용, 접근 사슬, same_doc 소제목 등)와 별도 bundle exact-once/최대 2페이지 검사를 사용한다. 이는 B의 무문서 grounded 지시문 검사와 다른 절차다. 실제 원문 문맥·fact·정답을 검수 자료에 연결하며 의미적 함의는 AI 기술 메모와 사람 판정을 구분한다.

D. setup/source 및 fact_meta는 원래 validator로 검사하고 별도 개수 집계한다. user fact에 문서 설정명/메서드가 섞였을 가능성은 추가 경고다. setup을 제외한 주 정확도와 setup 보조 정확도의 기존 평가 인터페이스를 유지한다. 발견 오류를 몰래 수정하지 않는다.

E. 원본 생성 규칙은 페이지 **또는 이전 사용자 발화** 근거의 대안을 허용한다. 이번 강화 검수는 **실제 페이지 인용이 있는 대안만 후보로 허용**하고 user-only 대안은 미승인 위험으로 표시한다. 페이지 문자열 근거가 있어도 질문에 대한 동등성까지 사람 승인한 것은 아니다. 원본 accept_alternatives/alt_evidence는 변경하지 않는다.

F. `human_review.html/json`에 생성된 모든 턴의 Q/A·독립 질문·asks·facts/source/tags·근거 문맥·문서 링크·의존한 이전 Q/A·update/same_doc 정보를 표시한다. 사람의 OK/수정 필요/제외는 초기 공란이며 브라우저 로컬 저장과 JSON 내보내기로 별도 수집한다. AI 점검으로 승인 칸을 채우지 않는다.

## 로그 및 비용

`results/scenario_gen/<run>/`는 기존 코드의 request_n/response_n/checks.json을 그대로 보존한다. `results/springboot_api_generation/<run>/`에는 provenance, 실제 전송 payload(키 제외), 원본 HTTP JSON 응답, 오류와 request ID, 종료 상태를 추가 기록한다. 거부된 인자, 스키마 첫 실패 및 repair 응답도 모두 보존한다. 로컬 results는 기존 .gitignore 대상이므로 최종 `run_artifacts_manifest.json`에 전체 경로·SHA·크기를 기록한다. 보존 파일이 이미 있으면 재실행 래퍼는 기존 API draft를 덮어쓰지 않는다.

요금은 [공식 API 단가표](https://developers.openai.com/api/docs/pricing)를 2026-11-29에 확인했다. gpt-6.1-sol Standard의 100만 토큰당 입력 $2, 출력 $10, cached input $0.10, 30분 cache write $2.50 기준으로 실제 usage의 cached/write 세부를 반영해 **표준 단가 환산액**을 계산한다. 서버의 서비스 등급·캐시 보존·계약 할인·크레딧·세금이 실제 청구액을 바꿀 수 있으므로 invoice_charge_usd는 확인 전 null이다. 오류 응답에 usage가 없으면 사용량·비용을 추측해 채우지 않는다. 기존 compute_cost의 checks.usd도 청구 영수증으로 간주하지 않는다.
