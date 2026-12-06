# Spring Boot 실제 API 재생성 및 검수 보고서

**실제 기존 scenario_gen.py를 API로 실행해 20개·382턴의 새 draft를 생성했다.** 원래 검증기를 그대로 사용했으며 스키마 오류 0건, grounding 오류 9건이다. 두 검사 및 첨부/입력 검사를 모두 통과한 시나리오는 14/20개다. 생성은 완료했으나 근거·채점 의미 결함 및 사람 검토가 남아 **연구용 최종 확정본은 아니다**. 수동으로 데이터를 고쳐 검사 실패를 숨기지 않았다.

## 1. 실행 코드와 인증

- 브랜치 `feature/springboot-multiturn`, 실행 당시 HEAD `22ade0f3177bdb878545a4b815381708ade3b500`. 실제 생성기 `src/multiturn/scenario_gen.py`의 마지막 변경 커밋은 `fdadcd43e076825bf21c1aa0eb9238f5d4aabcc8`이다.
- `scripts/springboot_api_generation.py`가 **기존 scenario_gen.main(argv)**를 호출했다. build_messages, API LLM 호출, parse_json, fill_derived, validate_scenario_v2, 최대 1회 schema repair, check_grounding_v2, rule_report, 생성 기록/draft 저장을 기존 코드 그대로 실행했다. 기준 생성기·v3 원본·validator 및 FastAPI 기본 설정/출력 경로는 변경하지 않았다.
- 프로젝트 루트 `.env`의 새 명시적 ANSWER_* 설정 사용. worktree에 .env를 복사하지 않았으며 기존 common key/Codex CLI 인증으로 fallback하지 않았다. JUDGE/GEN/generic 키는 실행 프로세스에서 비웠다. 키 원문·Authorization은 기록하지 않았다.
- 모델 목록 GET은 HTTP 200이며 gpt-6.1-sol 지원을 확인했다. 첫 sandbox 연결 실패도 provider_preflight_01_sandbox.json에 남겼다. 모델 목록은 상태와 model ID 목록을 보존했다. 실제 모델 호출 시험 및 생성 POST의 모든 HTTP 요청/원본 응답은 로컬 results에 보존했다.

## 2. 모델 및 기본 호출 설정

- 요청 모델: `gpt-6.1-sol`; 실제 성공 응답의 model 필드: `{'gpt-6.1-sol': 24}`. 이것은 실제 응답 값이며 요청 이름으로 대신 채운 값이 아니다. alias 외 별도 snapshot/서버 내부 가중치 식별자는 확인 불가.
- reasoning_effort와 temperature는 FastAPI 기본 server_default로 **미전송**. 실제 내부 level/temperature는 확인 불가. 출력 상한 40,000, seed 42(best effort). 클라이언트의 원래 HTTP retry 정책을 유지했다.
- max_tokens를 거부한 HTTP 400 후 max_completion_tokens로 바꾸는 **기존 LLM 처리**를 그대로 사용했다. 이 재전송과 schema repair는 서로 다른 층이다. 모든 400 및 후속 전송 payload를 기록했다.
- 스키마 repair 3회, 초기 스키마 실패 3개 응답. grounding 오류를 이유로 추가 재생성한 횟수는 0이다. 프로세스 exit 0은 CLI 실행 종료를 뜻하며 문항 검증 통과와 같지 않다.
- 요청·원본 응답·실제 usage·요청 ID·sampling·프롬프트/bundle SHA·시도별 오류·생성 당시 코드 SHA는 execution_summary.json, generation_outcomes.json 및 각 run 폴더 참조. 코드 기본 정책과 실제 설정의 자세한 설명은 [METHOD.md](METHOD.md).

## 3. 프롬프트·bundle 동등성

- 새 프롬프트는 [mt_scenario_gen_springboot_api_v3.md](mt_scenario_gen_springboot_api_v3.md). 원본 v3에서 FastAPI→Spring Boot, timedelta→Java Duration, 기술 예시 및 제목만 치환했다. [전체 diff](prompt_diff.patch). 예전 Codex 파생 프롬프트의 19~20턴 강제/짧은 페이지 안내는 사용하지 않았다.
- 16~20턴, turn_type 최소 수, recall 거리, synthesis, update/affects, same_doc 소제목, source/setup, 최대 3 facts, evidence 및 repair 규칙은 같다. 원본 v3와의 제한된 전체 치환 일치·repair 동일성을 테스트했다.
- FastAPI 비교군의 v2 파일럿 2개와 v3 생성 18개를 구분한다. 이번 규칙 동등성 비교 대상은 v3 18개다.
- 기존 Spring Boot bundle의 순서·문서 범위를 사용했다. input_document_audit.json은 각 실제 첫 요청에서 추출한 페이지 순서와 문서 본문 SHA를 검증한다. 공통 build_messages의 strip 외 문서 변환은 없었다. 기존 후보의 Q/A/key_facts를 모델 입력이나 새 결과에 복사하지 않았다. output_integrity_audit.json은 20개 모두 실제 마지막 API 응답 JSON에 기존 fill_derived/generation/status 처리만 적용한 결과와 일치함을 확인한다.
- dry-run 입력은 샘플 1: 21,398 / 샘플 2: 20,408 로컬 추정 토큰. 이는 실제 서버 과금 토큰과 다르다. sample_gate.json에 2개·38턴·85 facts/setup 12개, 검사 통과 후 18개 진행 결정을 보존했다. 나머지는 3개씩 독립 실행했다.

## 4. 새 데이터 규모 및 시나리오별 결과

- 출력 `data/evalsets/springboot-multiturn-v2-api/`. 총 **20개·382턴·826 facts**, setup **105**, non-setup **721**, source=doc **617**, source=user **209**. 전부 draft.
- 턴 유형: `{'new': 162, 'followup': 40, 'update': 40, 'same_doc_new_topic': 40, 'recall': 60, 'synthesis': 40}`.
- 기존 Codex 후보 20개·381턴·807 facts/setup 88개 및 그 생성/감사/검수 이력은 보존했다. 아래 결과는 새 API 생성본만의 수치다.

| 시나리오 | 턴 | 생성 응답 수 | 스키마 오류 | grounding 오류 |
|---|---:|---:|---:|---:|
| sb_api_v3_01 | 19 | 1 | 0 | 0 |
| sb_api_v3_02 | 19 | 1 | 0 | 0 |
| sb_api_v3_03 | 19 | 1 | 0 | 1 |
| sb_api_v3_04 | 19 | 2 | 0 | 0 |
| sb_api_v3_05 | 19 | 1 | 0 | 0 |
| sb_api_v3_06 | 19 | 2 | 0 | 2 |
| sb_api_v3_07 | 19 | 1 | 0 | 0 |
| sb_api_v3_08 | 19 | 1 | 0 | 3 |
| sb_api_v3_09 | 19 | 1 | 0 | 0 |
| sb_api_v3_10 | 19 | 1 | 0 | 0 |
| sb_api_v3_11 | 19 | 1 | 0 | 1 |
| sb_api_v3_12 | 19 | 1 | 0 | 1 |
| sb_api_v3_13 | 19 | 1 | 0 | 0 |
| sb_api_v3_14 | 19 | 1 | 0 | 0 |
| sb_api_v3_15 | 19 | 1 | 0 | 0 |
| sb_api_v3_16 | 19 | 1 | 0 | 0 |
| sb_api_v3_17 | 19 | 1 | 0 | 0 |
| sb_api_v3_18 | 20 | 1 | 0 | 1 |
| sb_api_v3_19 | 19 | 2 | 0 | 0 |
| sb_api_v3_20 | 20 | 1 | 0 | 0 |

## 5. 필수 여섯 가지 검사

**A. 독립 질문 누출:** 최종 기존 key_entities 누출 0건, 추가 정답 값/식별자 문자열 누출 의심 0건. 초기 스키마 누출 오류는 시도 기록에 남아 있다. 문자열 0건은 의미적 누출 전체가 없다는 증명이 아니다. 모든 원 질문/standalone/정답을 사람 화면에 함께 표시한다.

**B. Closed-book:** **사용자 후속 명시 지시로 전체 보류**. JUDGE 키 및 gpt-6-luna/deepseek-flash를 호출하지 않았다. knowledge/grounded 정확도는 null(미실행)이며 0%가 아니다. 기존 절차는 METHOD.md와 closed_book_status.json에 기록했다. 임의 모델 대체나 답변만 선행 호출도 하지 않았다.

**C. Grounded:** 원래 check_grounding_v2 오류 9건을 그대로 보존. bundle 중복/누락/범위 밖/2페이지 초과 및 요청 ID·bundle 목록/순서 불일치는 별도 검사했다. 구조/문자 검사와 의미적 함의를 분리했다. 원문 문맥과 Q/A/fact를 human_review에 연결했으며, 인용 미존재 시 비슷한 원문은 “대체 근거가 아님”으로 표시한다.

**D. Setup:** setup 105, non-setup 721. 구조 태그 검사를 통과해도 doc 설정명을 user/setup으로 분류하는 의미 결함이 있다. 예: sb_api_v3_04 T10, sb_api_v3_08 T1/T4, sb_api_v3_11 T10, sb_api_v3_15 T1/T4. 이들을 자동 수정/승인하지 않았다. 기존 per_fact/setup 분리 인터페이스는 전체 턴의 결정적 judge 대역 검사로 확인했다(grading_compatibility.json). 실제 모델 채점은 아니다.

**E. 대안 답변:** accept_alternatives/alt_evidence 전수 검사 결과 대안 0개. doc quote 없는 대안은 강화 검수에서 자동 인정하지 않는다. 원본 생성 규칙은 이전 user 발화 근거도 허용하지만 강화 후속 기준은 문서 근거가 필요하다는 차이를 명시한다. 원본 배열은 바꾸지 않았다.

**F. 사람 검토:** [human_review.html](human_review.html), [구조화 검수 자료](human_review.json)에 **전체 382턴** 수록. 위험 표시 120개 / 해당 턴 93개이며 서로 중복된다. 판정은 전부 공란이다. OK/수정 필요/제외 및 메모를 브라우저 로컬에 기록하고 JSON으로 내보낼 수 있도록 준비했다. 자동 의미 검토 완료를 사람 승인으로 처리하지 않았다.

- 실제 브라우저 시각 확인은 연결 host unavailable로 완료하지 못했다. 폼 수·문서 링크·JS syntax는 검사했고, 브라우저 판정/내보내기 동작 실사용 확인은 남는다(ui_validation.json).

## 6. 실패 검사 및 남은 의미 문제

| 시나리오 | 원래 grounding 오류 |
|---|---|
| sb_api_v3_03 | sb_api_v3_03 턴 3: key_entity 'spring.mvc.contentnegotiation.parameter-name' 가 근거 페이지·사용자 발화에 없음 |
| sb_api_v3_06 | sb_api_v3_06 턴 0: key_entity 'server.port' 가 근거 페이지·사용자 발화에 없음 |
| sb_api_v3_06 | sb_api_v3_06 턴 4: key_entity 'server.port' 가 근거 페이지·사용자 발화에 없음 |
| sb_api_v3_08 | sb_api_v3_08 턴 2: key_entity 'spring.web.resources.chain.strategy.fixed.version' 가 근거 페이지·사용자 발화에 없음 |
| sb_api_v3_08 | sb_api_v3_08 턴 5: key_entity 'spring.mvc.apiversion.use.header' 가 근거 페이지·사용자 발화에 없음 |
| sb_api_v3_08 | sb_api_v3_08 턴 11: key_entity 'spring.mvc.apiversion.use.header' 가 근거 페이지·사용자 발화에 없음 |
| sb_api_v3_11 | sb_api_v3_11 턴 7: same_doc_new_topic 이 앞서 물은 소제목과 같은 부분을 묻습니다 ['Spring Data JPA Repositories'] |
| sb_api_v3_12 | sb_api_v3_12 턴 6: 인용문이 testing/detecting-configuration.md 에 없음: 'If you are using an explicit `@ComponentScan` directive on y' |
| sb_api_v3_18 | sb_api_v3_18 턴 15: same_doc_new_topic 이 앞서 물은 소제목과 같은 부분을 묻습니다 ['(머리말)'] |

- sb_api_v3_03 T3, sb_api_v3_08 T2/T5/T11: YAML 중첩 키를 dotted 식별자로 표현할 때의 문자열 검사 불일치가 포함된다. 직접 YAML 근거가 있다는 점과 현재 검증 실패라는 사실을 함께 남긴다. 식별자 삭제/검증 완화로 통과시키지 않았다.
- sb_api_v3_06 T0/T4: server.port 근거 페이지가 후반 T15에 도입돼 초기 접근 범위 문제가 남는다. 설정명 채점 fact 누락도 별도 문제다.
- sb_api_v3_11 T7 및 sb_api_v3_18 T15: 같은 소제목 재사용. sb_api_v3_12 T6: 원문 Markdown escape를 빠뜨린 비정확 인용. 자동 재생성/문항 이동/인용 수정은 하지 않았다.
- setup의 문서 지식 혼입, 요청한 설정명의 fact 누락, update에서 바뀐 사용자 값이 실제 채점되지 않는 사례 및 복합 fact의 부분 채점 문제를 technical_review_notes.json에 구분했다. 단순 “정답에 있으나 fact에 없는 식별자” 경고는 부가 코드/동의 표현에 따른 오탐도 있어 실제 결함과 동일시하지 않는다.
- 모든 의미적 함의·질문 범위·대화 전제·user 회상 fact의 복합 출처를 완전하게 자동 증명했다고 주장하지 않는다. 전체 문항에 대한 실제 사람 검수 및 명시적인 다음 수정 단계가 필요하다.

## 7. API 사용량 및 비용

- 실제 POST 요청 45회, 상태별 `{'400': 21, '200': 24}`. 성공 응답 24회(짧은 연결 시험 포함). 모델 목록 GET은 별도이며 토큰 생성 호출이 아니다.
- 서버 usage 합계: input **474,848**, completion **244,851**, total **719,699**. 입력 cached 57,430, cache-write 417,338; completion에 포함된 reasoning 22,991. reasoning을 출력 비용에 다시 더하지 않았다.
- [확인한 공식 Standard 단가](https://developers.openai.com/api/docs/pricing)와 서버 usage로 환산한 금액 **USD 3.49775800**. 확인일 2026-11-29, short context/30분 cache-write 가정. 이 값은 실제 청구 영수증이 아니다. invoice_charge_usd는 null이며 계약·서비스 등급·크레딧·세금·캐시 보존 등 확인되지 않은 청구 조건을 추측하지 않는다.
- 실제 API 키 사용량이며 개인 ChatGPT/Codex 구독 사용량을 이용한 생성은 아니다. 사용량 없는 오류 응답의 토큰/비용을 추정해 실제값으로 기록하지 않았다. 사용량·단가 계산 근거와 성공 응답별 내역은 execution_summary.json에 있다.

## 8. 회귀 테스트·보존·재현

- 전체 회귀: **457 tests, OK (skipped=1)**. socket.connect 차단 + HF/Transformers offline으로 실행. 기본 FastAPI generator/config/validator 테스트를 포함한다. skip은 기존 독립 실험 artifact 미생성 조건이다. tests_before_generation.log / tests_after_tools.log / tests_final.log(마지막 응답 전 도구 점검) / tests_after_generation.log(20개 생성 후)에 단계별 결과를 남겼다.
- 신규 테스트는 도메인 치환 외 프롬프트 불변, repair·턴 범위 불변, 강화 대안 근거, 추가 값 누출 의심, 요청 bundle 불일치, 비정확 인용을 원본 수정 없이 표시하는 동작을 확인한다.
- 기존 FastAPI 데이터, 기존 Codex Spring Boot 20개·381턴, OpenWiki/PR #72, 기존 감사·검수 자료 및 .env는 변경하지 않았다. 기존 파일 해시 검사는 execution_summary.json의 all_protected_existing_files_preserved와 각 provenance를 참조한다.
- 원문 실행 로그는 기존 정책대로 Git 제외인 `results/scenario_gen/` 및 `results/springboot_api_generation/`에 로컬 보존하며 경로·SHA·크기를 run_artifacts_manifest.json에 기록한다. 요청·응답을 사후 재구성한 파일이 아니다. Git에는 새 draft, 스크립트, 검수 자료와 요약/해시 목록을 남긴다.
- 오프라인 재검증: `PYTHONPATH=src .venv/bin/python scripts/review_springboot_api.py` 및 `scripts/summarize_springboot_api.py` (이 worktree에서는 프로젝트 루트 .venv의 절대 경로 사용). API 재실행은 추가 비용을 발생시키며 래퍼는 기존 API draft 덮어쓰기를 거부한다.
- 원본 생성 규칙/실행 흐름의 일치화는 달성했다. **연구용 확정은 grounding 실패 처리, 채점 의미 결함의 명시적 수정/재검증, 실제 사람 검수 및 이후 승인된 Closed-book 단계까지 보류**한다. Replay, 최종 사람 승인, main 병합/push는 실행하지 않았다.
