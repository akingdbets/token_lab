# Spring Boot API 후보본 오류 수정 및 재검증 보고서

기준: `cbd9caf7f41d71a38debe60ef03eb33ee9994552`, 작업 브랜치 `feature/springboot-multiturn`. 대상은 API 생성본만이다. 이전 Codex 후보/검수 판정은 가져오지 않았다.

**결과: 원래 grounding 9건 중 인용 오류 1건을 수정했고 8건은 명시적으로 미해결이다.** 핵심 식별자 삭제, 검증기 완화, 근거 삭제로 0건을 만들지 않았다. 별도로 새 API 후보의 채점 결함을 최소 수정했다. 최종 연구용 확정 및 정식 Closed-book 준비 완료로 판정하지 않는다.

## 1. 최종 규모 및 보존 범위

| 항목 | API 생성 기준본 | 현재 수정 후보 |
|---|---:|---:|
| 시나리오 / 턴 | 20 / 382 | 20 / 382 |
| facts | 826 | 841 |
| setup | 105 | 105 |
| 주 채점 facts | 721 | 736 |
| source=doc / user | 617 / 209 | 632 / 209 |
| accept_alternatives | 0 | 1 |

- 19개 턴, 11개 시나리오를 수정했다. 문서 fact 15개를 추가했고 사용자 value fact 개수/setup 분모는 유지했다. 모든 턴의 question/standalone_question/answer/asks/turn_type/key_entities/depends_on/evidence_pages/changes/affects/source_turn/거리와 모든 시나리오의 generation·상위 메타데이터는 그대로다. 본문 질문·정답·평가 주제를 바꾼 턴은 없다.
- 20개 모두 draft다. 생성 모델/요청·응답 원문/생성 당시 설정을 소급 수정하지 않았다. 새 생성/LLM API/Closed-book/Judge/Replay 호출은 **0회**다.
- 보호 대상 tracked 파일 297개와 원본 로컬 실행 artifact 264개가 기준 SHA와 일치한다. 누락·변경 0개. [preservation.json](preservation.json).
- API 생성 보고서의 826 facts/9 errors/output-integrity=true는 **원래 생성 커밋에 관한 동결 기록**이다. 현재 데이터는 changes.json으로부터 재현되는 수정 후보이며 원본 API 응답과 완전히 동일하다고 주장하지 않는다. 이전 기록은 재작성하지 않았다.

## 2. Grounding 9건의 개별 처리

| ID | 문항 | 원인 | 결과 |
|---|---|---|---|
| G-001 | sb_api_v3_03 T3 | dotted_yaml_identifier | 미해결 |
| G-002 | sb_api_v3_06 T0 | document_not_yet_available | 미해결 |
| G-003 | sb_api_v3_06 T4 | document_not_yet_available | 미해결 |
| G-004 | sb_api_v3_08 T2 | dotted_yaml_identifier | 미해결 |
| G-005 | sb_api_v3_08 T5 | dotted_yaml_identifier | 미해결 |
| G-006 | sb_api_v3_08 T11 | dotted_yaml_identifier | 미해결 |
| G-007 | sb_api_v3_11 T7 | same_section_used_by_intervening_turn | 미해결 |
| G-008 | sb_api_v3_12 T6 | nonverbatim_markdown_escape | 수정 완료 |
| G-009 | sb_api_v3_18 T15 | same_section_lifecycle_fact | 미해결 |

[GROUNDING_ERRORS.md](GROUNDING_ERRORS.md)에 각 9건의 질문·기준 정답·facts/meta·인용·첨부 페이지·실제 원문/행·소제목 및 전후 전체 객체를 나란히 구분해 수록했다. 기계 판독본은 [grounding_cases.json](grounding_cases.json)이다.

- **G-008 (sb_api_v3_12 T6), 수정 완료:** 인용의 `@SpringBootApplication` 뒤 hyphen 앞에 원문 literal 역슬래시 1자를 복원했다. 문장의 기술 의미와 모든 Q/A/facts는 그대로이며 실제 문서 위치를 확인했다.
- **G-001/004/005/006, 표현 한계:** 원문에 YAML 계층은 있지만 전체 dotted 설정명 문자열이 없다. 설정 지식의 의미적 근거는 있으나 고정 literal entity 규약은 충족하지 못한다. 규칙 적용 자체를 오탐이라고 무시할 수 없다. full entity를 leaf로 줄이거나 문자열을 삭제하지 않았다. G-004의 fixed.version은 질문/facts가 직접 요구하지 않은 정답 부가 식별자일 가능성이 있어 metadata 대상의 적정성을 사람이 별도 결정할 수 있다.
- **G-002/003, 실제 접근 결함:** sb_api_v3_06 T0/T4의 server.port 문서는 T15에야 첨부된다. 앞에 옮기고 T4에 precedence를 도입하는 후보를 실제 원래 함수로 검사했다. 포트 문서 접근은 해결되지만 T15를 new→same_doc_new_topic으로 바꾸게 되고 뒤 1/3 첨부 턴 최소 2개 규칙이 깨진다. [거부 후보](rejected_scope_candidate.json)는 미적용이며 Q/A는 같더라도 프로토콜 변경을 몰래 수용하지 않았다.
- **G-007, 실제 소제목 재사용:** T1 자체는 Entity Classes다. 그러나 중간 T2가 이미 Spring Data JPA Repositories에서 findAllByState를 물어, T7의 다른 메서드가 같은 소제목을 재사용한다. 단순히 source_turn과만 비교하면 이 원인을 놓친다. 기존 규칙은 중간 턴도 확인하므로 판정은 정상이다.
- **G-009, 실제 소제목 재사용:** Jackson 2 모듈·mapper는 Jackson 2 절에 있지만 4.x 제거/이행용 수명주기 사실은 머리말에만 있다. T0가 이미 같은 머리말을 사용했다. 후반의 deprecated 한마디로 제거 시점 근거를 대체하거나 사실을 축소하지 않았다.

현재 조건에서 0건을 달성하려면 YAML entity 표현 기준, 문서 도입/턴 배치, same_doc 주제 중 적어도 관련 조건에 대한 명시적 연구 판단이 필요하다. corpus·PR #72·validator를 바꾸거나 해당 질문을 새 주제로 교체하는 방법은 실행하지 않았다.

## 3. 채점·setup·출처 최소 수정

원래 API JSON과 실제 OpenWiki 인용을 새로 대조했다. 기존 Codex 수정 목록을 복사하지 않았다. 모든 변경 전후 및 직접 근거는 [changes.json](changes.json)에 기록했다.

| 문항 | 수정 내용 |
|---|---|
| sb_api_v3_03 T0 | 문서 근거가 있는 Formatter bean 대안 1개 추가 |
| sb_api_v3_04 T10 | Split user-provided path from the requested document property; preserve Q/A and existing setup slot. |
| sb_api_v3_04 T11 | Score the explicitly requested mapping property separately from the supplied new path and the distinct resource-location property. |
| sb_api_v3_05 T4 | Score the annotation explicitly requested by the unchanged question, independently from the user prefix and Component restriction. |
| sb_api_v3_05 T11 | Name the requested @Profile identifier in the existing location fact; no new requirement added. |
| sb_api_v3_08 T1 | Split user-provided path from the requested document property; preserve Q/A and existing setup slot. |
| sb_api_v3_08 T4 | Split user-provided path from the requested document property; preserve Q/A and existing setup slot. |
| sb_api_v3_10 T1 | Score the explicitly requested record-prefix annotation separately from supplied prefix and constructor/registration rules. |
| sb_api_v3_11 T10 | Split user-provided profile name from the active-profile property; do not score document knowledge as setup. |
| sb_api_v3_14 T0 | Score the settings-type annotation requested alongside enabling configuration annotations. |
| sb_api_v3_15 T1 | Split supplied port value from listener property knowledge; preserve example port as its own fact. |
| sb_api_v3_15 T4 | Separate the supplied header from its requested property; use literal parent-to-leaf YAML as direct evidence. |
| sb_api_v3_15 T11 | Restore scoring of the requested parameter-name assignment without changing the rename or suffix-default fact. |
| sb_api_v3_15 T17 | Separate recalled user port from document property name; retain the customizer interface as its own fact. |
| sb_api_v3_16 T2 | Include the exact requested @Import annotation in the already-scored explicit-import fact. |
| sb_api_v3_20 T0 | Add the datasource username property requested by the original question, using full direct datasource YAML rather than JNDI inference. |
| sb_api_v3_20 T3 | Separate the supplied grace period from the requested timeout property, keeping the customizer example separate. |
| sb_api_v3_20 T4 | Score the requested timeout property rather than only supplied duration and default graceful shutdown behavior. |

- setup 혼입 6곳(sb04 T10, sb08 T1/T4, sb11 T10, sb15 T1/T4): 기존 사용자 value fact와 setup은 유지하면서 속성명을 독립 source=doc fact로 분리했다. 사용자 값만 맞히고 속성명을 빠뜨린 답이 주 정확도 만점이 되는 문제를 해당 항목에서 바로잡았다. 테스트는 새 doc fact만 틀린 부분 답변의 주 정확도가 1 미만임을 확인한다.
- 설정명·annotation 누락: static mapping, profile 선택, server port, shutdown timeout, datasource username, immutable prefix annotation, explicit @Import 등 실제 질문이 요구한 기존 목표를 보완했다. 최대 3 facts를 넘기지 않았고 서로 다른 설정을 새로 한 fact로 합쳐 우회하지 않았다.
- 예시 값과 사용자 값을 분리했고 서버 customizer 9000 등 기존 예시 측정은 그대로다. 새 근거는 전체 parent-to-leaf YAML 또는 정확한 산문/Java annotation을 쓴다. 불완전한 JNDI 속성 나열을 설정 행동 근거로 대신하지 않았다.

## 4. 전수 추가 점검과 남은 의미 문제

- **독립 질문:** 전체 382턴에 기존 leak_entities/validator 및 추가 annotation·camelCase·dotted symbol/정답값 문자열 교차 검사를 수행했다. 확인된 추가 답변 식별자 누출 0건. [standalone_recheck.json](standalone_recheck.json)에 원 질문과 독립 질문을 보존했다. 의미적 동의어·암시 누출까지 완전 자동 증명한 것은 아니며 사람 판정은 전부 공란이다.
- **식별자 경고:** API 생성 당시의 67개 문자열 경고를 현재 질문·fact와 다시 대조했다. [identifier_warning_recheck.json](identifier_warning_recheck.json). 정답의 보조 @Override/@Test/대조 속성이 모두 별도 채점 목표인 것은 아니다. 실제 누락과 추가 설명을 구분하고, 코드 완전성/3슬롯 제약/접근 범위에 걸린 경우 사람 판단으로 남겼다. 단순 문자열 없음=실제 오류로 자동 판정하지 않았다.
- **대안:** 기존 0개 구조를 무조건 적합하다고 보지 않았다. sb_api_v3_03 T0는 addFormatters라는 특정 구현을 요구하지 않으며, 첨부된 MVC 문서가 Formatter bean 자동 등록도 명시한다. 그래서 F2에 이 대안 1개와 문서 alt_evidence 2개를 추가했다. source=user만의 대안이나 외부 상식 대안은 없다. 일반적인 의미적 재표현은 원래 grader.py:312의 meaning 기준이 허용하므로 모든 문장 변형을 대안 목록에 나열하지 않았다. 이 대안도 draft이며 최종 사람 검수가 필요하다.
- **출처:** 수정 후 setup fact의 Spring 설정명 혼입 후보는 추가 검사상 0건이다. 단, 이는 모든 의미적 source 분류가 완벽하다는 증명이 아니다. sb14 T18·sb19 T13의 user 회상 fact는 문서 지식과 사용자 값을 결합하고 실제 문서/user 근거가 모두 있다. non-setup이므로 주 정확도에서 빠지는 문제는 아니지만 출처별 분석·부분 점수 수용은 사람 판단이다.
- **새 실제 의심 결함:** sb_api_v3_20 T2의 config-files 우선순위 인용은 row cap=643을 지지하지 않는다. T1 dependency를 채우는 인용을 제거하고 T1을 빼면 followup의 직전 턴 의존 규칙이 깨진다. 무관한 문서 인용/새 fact를 끼워 넣지 않고 문항/턴 배치 판단을 요청 대상으로 남겼다.
- **채점 범위 미해결:** sb06 T13의 변경 디렉터리 실제 값, sb08 T11의 header/default 설정명 및 이전 fallback 회상/resolver를 각각 독립 채점하려면 현재 3슬롯과 충돌한다. sb05 T3의 prefix annotation 범위, sb11 T0의 “transaction isolation”과 rollback 표현 차이, 복합 fact의 부분 채점 단위도 검수 대상이다. 이번에 질문·난이도를 임의 변경하지 않았다.

[semantic_findings.json](semantic_findings.json)은 수정한 의미 항목과 별도 사람 판단 항목을 구분한다. 모든 382턴의 Q/A·근거 문맥·facts/meta·의존 이전 턴은 [새 검수 HTML](human_review.html)과 [JSON](human_review.json)에 있다. 수정본의 localStorage namespace는 데이터 SHA별로 분리해 과거 화면의 OK 판정을 자동 이관하지 않는다. 사람이 OK/수정 필요/제외를 입력하기 전에는 어느 항목도 승인 완료가 아니다.

## 5. 전체 재검증

| 검사 | 결과 |
|---|---|
| validate_scenario_v2 | 20개 전체 오류 0 |
| check_grounding_v2 | 8건 미해결, 원래 9건 중 정확한 인용 1건만 제거된 오류 목록임을 비교 |
| grounding 통과 시나리오 | 15/20 |
| bundle 중복 / 누락 / 범위 밖 / 턴당 2페이지 초과 | 모두 0 |
| 원래 bundle 목록·순서·ID 불일치 | 0 |
| fact_meta/source/setup 구조·최대 3 facts·recall/update/synthesis 규칙 | 원래 함수 통과 |
| 의존 관계 | 원래 구조 검사 통과. 별도 의미 결함 T20/T2 등은 위와 같이 미해결 |
| 전체 문서 인용 문자 존재 | 현재 primary/alternative 인용은 모두 실제 원문에서 위치 확인 |
| 기존 FastAPI per_fact/setup 평가 인터페이스 | 382턴 결정적 judge 대역으로 호환 확인. 실제 Judge 호출 아님 |
| 전체 회귀 | 465 tests, OK (skipped=1) |
| draft / 사람 verdict | 20개 draft / 모든 verdict 미입력 |

[validation.json](validation.json)에는 원래 함수별 전체 오류, rule_report, 새 의심 항목과 대안을 남겼다. [tests_final.log](tests_final.log)는 socket.connect 차단, HF/Transformers offline 상태에서 실행한 전체 회귀다. 이전 463-test/464-test 라운드도 tests_before_alternative.log와 tests.log에 보존했다. 마지막 추가 테스트는 사람이 입력한 판정을 보고서 재작성으로 덮어쓰지 못하게 하는 보호 장치를 검증한다. skip은 기존 별도 독립 실험 artifact 미생성 조건이며 이번 수정 실패로 생긴 skip이 아니다.

## 6. Closed-book 가능 여부 및 다음 결정

**기존 인터페이스상 후속 검사 연결은 가능하지만, 정식 연구용 Closed-book 실행 준비 완료는 아니다.** 현재 단계에서 호출하지 않았고 이전 사용자의 Judge 키 보류도 유지한다. 먼저 남은 grounding 8건 처리 방향, 명시된 source/채점 범위·잘못된 근거/의존 문제를 결정하고 사람 검수/동결 대상을 정해야 한다. 이후 별도 승인된 인증·모델 조건에서만 다음 단계를 실행한다.

사람에게 필요한 선택은 (1) 고정 YAML entity 표현의 평가 방법, (2) 초기 문서 도입·마지막 구간 첨부 조건을 함께 만족하는 턴 배치 재설계 허용 여부, (3) same_doc 두 문항의 질문/주제/프로토콜 변경 허용 여부, (4) 3-slot 복합 채점/회상 범위다. 이번에는 조건을 임의로 바꾸지 않았다.

## 7. 재현 및 커밋

```sh
PYTHONPATH=src /Users/jeonkangmu/Desktop/token_lab/.venv/bin/python scripts/springboot_api_corrections.py
PYTHONPATH=src /Users/jeonkangmu/Desktop/token_lab/.venv/bin/python scripts/analyze_springboot_api_corrections.py
```

위 명령은 API 호출 없이 현재 패치와 검수 자료를 재검증/재작성한다. 초기 기준본에서 패치를 적용할 때만 첫 명령에 --apply를 추가한다. 알 수 없는 기존 편집은 덮어쓰지 않는다. 보고서·사람 판정은 결과와 함께 별도 보존해야 하며, 원래 api_regeneration 보고서/원문 로그를 최신화 명목으로 덮어쓰지 않는다.

이 보고서와 수정본을 포함하는 별도 로컬 커밋 SHA는 완료 응답에 기록한다. 보고서 자체가 포함된 정확한 커밋은 `git log -1 --format=%H -- docs/experiments/springboot_multiturn_v2/api_corrections/REPORT.md`로 조회할 수 있다. main 병합·push는 하지 않는다.
