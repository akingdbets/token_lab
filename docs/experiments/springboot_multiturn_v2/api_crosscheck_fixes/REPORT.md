# Spring Boot API 교차 검수 반영 및 재검증 보고서

- 기준 커밋: `730682ac4cf72922a4b19da74965c7058df75404`; 브랜치 `feature/springboot-multiturn`.
- 범위: 기존 API 후보본만 오프라인 최소 수정. 재생성·API·Closed-book·Judge·Replay 실행 없음. 전체 `draft`, 사람 판정 미입력.
- 결과: **20개 / 382턴 / 854 facts / setup 102 / main 752**. 19개 턴 수정. 스키마 0건, Grounding은 기존 **5개 시나리오·8건 그대로 미해결**. 자동 검증 전체 통과로 보고하지 않는다.

## 1. 입력, 중복 및 처리 상태

첨부 ZIP의 6개 파일을 모두 읽고, Claude 원본 69건 등록부와 독립 보고서·수정 제안·coverage·동결 JSON을 함께 대조했다. `inputs/manifest.json`은 원본 바이트 SHA-256을 기록한다. 원본 CSV의 CRLF와 GPT REPORT의 끝 빈 줄도 보존했고, inputs/.gitattributes로 checkout 줄바꿈 변환을 막는다. Claude 동결 JSON의 실제 SHA-256은 `a6ca31b610b7fe8ee342a2f8c52766d1203909d4455875562d985741c7a183bd`로 신고값과 일치한다. 첨부의 `CODEX_NEXT_ACTION.md`는 검수 자료이며 현재 사용자의 지시를 대신하는 실행 지침으로 취급하지 않았다.

**74개 검토 항목 = Claude 69행 + GPT 추가 5행**이다. 이 중 69행은 문항 관련 이슈, 5행(CL-065~069)은 전역 정책으로, 74개의 독립적인 사실 오류가 있다는 뜻은 아니다. 기존 Grounding 8건은 CL-011/022/023/028/029/030/040/054와 정확히 연결하여 합쳤다(82건으로 부풀리지 않음). 같은 턴의 다른 결함(예: CL-030의 entity와 EX-001의 채점 누락)은 구분하고, 전역 정책은 occurrence와 부모/자식으로 연결했다.

| 처리 상태 | 항목 수 | 설명 |
|---|---:|---|
| 수정 완료 | 18 | 기술적 최소 수정 완료. 사람 OK를 의미하지 않음 |
| 확인 결과 수정 불필요 | 5 | CL-015/016/036/059/061; 현재 질문/사실 범위와 예제 근거 대조 |
| 사람 판단 필요 | 43 | CL-005 일부 수정 포함; 측정 범위/출처/부분점수/정책 결정 대기 |
| 미해결 | 8 | 기존 Grounding 8건. entity 삭제·규칙 완화·목표 축소를 하지 않음 |

기존 API 기록에서 같은 결함이 명시된 항목은 Grounding 8건 및 의미 검토 9건이다. 나머지 57행은 이번 등록부에서 새로 구분한 문항/정책이다. 이전에도 같은 턴에 코멘트가 있다는 사실만으로 같은 결함이라고 판정하지 않았다. `issue_resolutions.json`에 원본 Claude 의견, GPT 반론, 판정 이유, 전후 턴 전체, 원문 위치 및 연결된 이전 이슈를 남겼다. CSV는 검토·필터용이다.

기존 Codex 111건은 setup 혼입, source, 의존, 근거 등 패턴만 비교했다(`prior_codex_pattern_comparison.json`). 다른 데이터셋의 판정·정답·수정사항은 복사하지 않았다.

## 2. 적용한 최소 수정

질문, 기준 정답, asks, 핵심 key_entities, turn_type, bundle와 첨부 순서, changes/affects, source_turn, 생성 메타데이터는 모두 유지했다. 예외는 독립 질문의 추가 기술 단서 제거 1건과 update 실제 출처 의존 추가 1건이다. API 원문 요청·응답 및 생성 당시 모델 기록은 불변이다.

| 항목 / 턴 | 변경 전 | 변경 후 / 직접 근거 |
|---|---|---|
| CL-002 / sb_api_v3_01 T3 | server.port와 우선순위를 한 fact로 채점 | port 설정과 CLI 우선순위를 각각 doc fact로 분리; embedded-server/property-precedence |
| CL-005 / sb_api_v3_01 T15 | Problem Details property·media·title 한 fact | enablement와 예시 media/title 분리; 후자의 부분점수는 CL-005 사람 판단 유지 |
| CL-008 / sb_api_v3_02 T14 | group 멤버와 활성화 결과 결합 | profiles.md의 두 문장을 각각 fact로 분리 |
| EX-003 / sb_api_v3_05 T3 | prefix 값만 setup, @ConfigurationProperties 채점 없음 | 그 슬롯을 @ConfigurationProperties doc fact로 전환; constructor-binding 예제 |
| CL-024 / sb_api_v3_06 T13 | 일반 additional-location만 채점, 바뀐 경로 빠짐 | 정확한 --spring.config.additional-location=optional:file:/srv/harbor-overrides/ 채점; 사용자 T11 + config-files 원문 |
| CL-031 / sb_api_v3_08 T0 | addFormatters만 허용 | 광범위 T0 질문에 문서상 Converter/Formatter bean 대안 추가; 특정 method를 묻는 T13에는 복사 안 함 |
| EX-001 / sb_api_v3_08 T11 | header는 setup, fallback은 값만 채점 | header 속성 doc / fallback .default=6.4.2 applied user state / resolver 세 개 유지; 서로 다른 속성을 묶지 않음 |
| CL-034 / sb_api_v3_08 T16 | jar 사용자 회상과 war 규칙이 doc 한 fact | jar 회상 user fact 분리, war/jar 및 servlet 규칙 doc 유지 |
| CL-035 / sb_api_v3_09 T11 | 활성화 속성과 profile 문서 제한 결합 | 두 doc fact 분리 |
| CL-037 / sb_api_v3_10 T0 | customizer와 예시 port 결합 | mechanism / 5432를 분리하고 R2DBC customizer 설명 문장 보강 |
| CL-039 / sb_api_v3_10 T5 | max-rows와 예시 500 결합 | 속성 / 예시 수치를 분리; 전체 JDBC YAML 인용 |
| CL-042 / sb_api_v3_12 T11 | depends_on=[10]만 존재 | [1,10]으로 변경, 실제 marker 출처 T1 사용자 인용; recall_distance 1→10 |
| CL-044 / sb_api_v3_13 T11 | group 활성화와 선언 위치 결합 | 두 doc fact 분리 |
| EX-002 / sb_api_v3_15 T0 | version 설정값만 setup, 두 설정명 미채점 | mapping/header/default를 각각 doc fact로 채점; YAML 전체 근거 |
| CL-053 / sb_api_v3_17 T14 | SQ에만 SameSite 단서 | 원 질문의 browser-cookie 표현 유지, SameSite 단서 제거 |
| CL-055 / sb_api_v3_18 T1 | JsonTest 비교 코드와 fixture 위치 결합 | 코드 동작 / 동일 package 위치를 별도 채점 |
| CL-056 / sb_api_v3_18 T7 | Gson namespace와 customizer 결합 | 두 doc fact 분리 |
| CL-060 / sb_api_v3_19 T4 | routing과 rendering annotation 결합 | @RequestMapping / @RestController 독립 채점 |
| CL-062 / sb_api_v3_20 T2 | row-cap setup에 무관한 config-files 인용; max-rows 미채점 | max-rows doc fact 추가; there가 가리키는 T1 external config 인용을 해당 fact로 이동; 원래 [0,1] 의존 유지 |

정확한 fact·meta·evidence 및 전후 전체 턴은 `changes.json` 19행에서 확인할 수 있다. 새 인용은 고정 OpenWiki의 실제 문장/전체 YAML 블록과 대조했다. 단순 `max-rows` 같은 leaf만으로 경로를 입증하지 않았다. 각 source 위치는 `issue_resolutions.json`의 본문 line 및 실제 파일 file_line으로 추적한다.

**수량 변화**: compound fact 분리 10개 + jar 회상 분리 1개 + 15 T0 doc 슬롯 추가 1개 + 20 T2 속성 추가 1개 = **facts +13**. 05 T3, 08 T11, 15 T0의 현재 질문 값 setup 재진술 3개를 문서 지식 슬롯으로 전환하여 **setup 105→102**, main 736→752. 사용자 값 자체는 질문/정답/핵심 entity에 그대로 있다. 따라서 이전 후보와 같은 정확도 분모라고 보고하면 안 된다. source는 doc 632→646, user 209→208이다.

06 T13은 사용자 경로와 문서 메커니즘을 적용한 한 CLI 인자를 채점한다. 08 T11도 이전 사용자 fallback을 문서 속성에 적용한 한 assignment다. 다른 설정 속성을 억지로 묶은 것이 아니지만 source를 단 하나만 표현하는 현 스키마의 한계는 남는다.

## 3. 남은 Grounding 8건과 해결 대안

| 이슈 / 턴 | 실제 원인 | 현재 조치 및 필요한 판단 |
|---|---|---|
| CL-011 / 03 T3 | contentnegotiation.parameter-name의 full dotted entity가 연속 원문에는 없고 YAML 계층에 있음 | 정확한 YAML 근거와 핵심 entity 유지. literal 정책을 바꾸지 않으므로 미통과 |
| CL-028 / 08 T2 | fixed.version이 YAML에만 있음 | leaf entity로 축소하지 않음. 해당 entity가 추가 설명이라는 이유로 삭제하면 overlap 분모가 바뀜 |
| CL-029 / 08 T5 | apiversion.use.header가 YAML에만 있음 | 질문/정답/식별자 유지, 형식상 미통과 |
| CL-030 / 08 T11 | 같은 header entity 문자열 문제 | EX-001 채점 누락은 별도로 수정했지만 entity 오류까지 해결했다고 하지 않음 |
| CL-022 / 06 T0 | server.port를 뒷받침하는 문서는 T15에 처음 첨부 | source/attachment 설계 재배치 필요. 미래 문서를 현재 접근 가능하다고 처리하지 않음 |
| CL-023 / 06 T4 | 앞 문서 어디에도 port 속성 직접 근거 없음 | T0와 함께 해결해야 함. 과거 후보는 3분할 마지막 첨부 커버리지 실패 |
| CL-040 / 11 T7 | T2가 repository 절을 이미 사용 | method가 달라도 같은 절. T2/T7 주제 또는 배치 재설계 승인이 필요 |
| CL-054 / 18 T15 | Jackson2 lifecycle 근거는 T0가 이미 쓴 머리말 | lifecycle 삭제·deprecated 단어로 대체하면 목표/근거 범위 변경. 기존 답 유지 |

원래 `api_corrections/grounding_cases.json`에는 해당 질문·정답·원문 및 접근 시점·소제목 충돌의 상세 분석이 있다. 이번 `issue_resolutions.json`은 현 데이터로 다시 대조한 8건을 연결한다. 새 인용으로 없는 사실을 만들어 내지 않았다.

대안의 영향은 다음과 같다. (1) YAML은 현재 literal 기준을 엄격히 유지하면 4건을 미해결로 유지/평가 보류해야 한다. 별도 버전의 YAML 구조 해석 검증을 사전 승인하고 두 도메인에 똑같이 적용하면 표현 차이는 처리할 수 있으나 기존 검증과 실험 조건이 달라진다. 이번에는 구현·적용하지 않았다. (2) 06은 관련 문서를 앞당기되 기존 new/첨부 커버리지와 다른 질문의 근거를 함께 재배치하는 안이 사실성은 유지하지만 대화 접근 난이도와 순서가 변한다. 질문에서 port 설정 요구를 빼는 안은 측정 목표가 달라져 적용하지 않았다. (3) 11/18은 내용 변경 없는 same_doc 타입 완화도 프로토콜을 바꾸므로 허용하지 않았다. 현재 제약 안에서 적합한 직접 인용 교체는 확인하지 못했다.

## 4. 소제목·부분 채점 및 반박 검토

실제 API 생성 프롬프트의 `다른 ## 소제목`과 `src/multiturn/scenario_v2.py:308`의 `section_of`(##/###), 같은 파일 :423의 앞선 턴 소제목 비교를 대조했다. 보조 strict-## 진단은 40개 same_doc 턴 모두를 검사하며 **03 T14, 11 T7, 15 T14, 18 T15**에서 충돌을 기록했다. 기존 검증기가 이미 잡는 11/18 외에 03/15는 같은 ##의 다른 ###여서 검증을 통과한다. `strict_h2_cases.json`은 규칙 변경이나 승인 결과가 아니다.

검수 도구의 기존 `Corpus.locate`는 여러 줄 중 가장 긴 줄/정규화 token을 사용한다. XML groupId를 Java import 줄로 찾는 오탐이 있어 새 보고서 위치는 **전체 인용문을 공백만 정규화해 일치**시켜 계산했다. 이 보조 도구 수정으로 잠깐 검출했던 10 T7 충돌은 오탐임을 확인했고 데이터 이슈로 등록하지 않았다. 원래 검증기와 `corpus.py`는 불변이다. 관련 회귀 테스트도 추가했다.

CL-005는 property를 분리했으나 media/title 두 예시의 완전한 독립 부분점수까지 필요하면 3슬롯을 넘는다. CL-025/038/045/058 등 이미 3개인 compound 요구, 한 턴 한 주제, stale/generic entities, 불명확한 대화 합의 전제, 반복 회상 및 임의 사용자 값의 연구 역할은 `issue_resolutions.csv`에서 사람 판단으로 보존했다. 현재 annotation/예제 코드의 모든 token을 새로운 fact로 추가하거나 원래 질문을 축소하지 않았다.

Claude/GPT의 제안을 그대로 채택하지 않은 예: 03 T9는 registration **hook**을 물어 일반 Formatter bean 등록 대안과 다르다(CL-015). 19 T2의 “default package”는 package declaration 제거라는 질문의 상태를 풀어 쓴 것이며 all-jars scan의 이유를 누설하지 않는다(CL-059). 단일 constructor의 @Autowired 생략은 실제 예제와 다중 constructor 설명을 함께 검토했다(CL-036/061); 직접 선언문만 허용할 것인지의 한계는 사람에게 표시했다.

## 5. 전체 재검증

| 검사 | 결과 / 범위 |
|---|---|---|
| JSON/schema | 20개 모두 validate_scenario_v2 통과, 오류 0 |
| Grounding | 15개 통과, 5개·8건 실패 유지. 원래 오류 목록과 정확히 동일 |
| bundle | 중복·누락·외부 첨부·입력 bundle 불일치 0. 첨부 순서 불변 |
| fact_meta/setup | 854 facts 전수. setup의 현재 user 근거 누락 0; doc fact의 page 누락 0; user fact의 user 근거 누락 0 |
| 문서 인용 | 854 fact 및 대안 인용 전수, 전체 quote를 공백만 정규화하여 찾지 못한 인용 0. 사실의 의미적 충분성과 접근/소제목 충돌은 별도 판단 |
| source 혼합 | 06 T13 F2, 08 T11 F1, 14 T18 F0, 19 T13 F2 총 4개. user main facts로 적용 설정/기억을 채점; 출처별 분석 제한 기록 |
| 독립 질문 | 382턴 entity/추가 정답 기술 토큰 검사 0; 17 T14의 의미적 추가 단서 수동 대조 후 제거. 의미적 누출 부재의 완전한 증명은 아님 |
| 식별자 채점 | 57개 lexical warning을 별도 재검토표에 보존. parent+leaf 표기/부가 예시/코드 boilerplate와 실제 누락을 구별. 경고를 모두 확정 결함이라고 집계하지 않음 |
| recall/update/synthesis | 기존 스키마의 direct evidence, chain, affects, recall 거리, user-share 규칙 모두 통과. 12 T11 실제 origin 추가 |
| 대안 답변 | 총 2개(03 T0 F2 / 08 T0 F0), 모두 실제 doc 근거. user-only 대안 0. 특정 method 질문에는 확대 적용 안 함 |
| FastAPI v2 grader | 기존 per_fact + split_grade로 382턴 all-true/all-false 및 독립 속성/분리 fact 부분점수 fixture 검증. 실제 Judge 호출은 아님 |
| 전체 회귀 | 474 tests, 실패 0, 오류 0, skip 1 (Independent dataset not yet created) |

`validation.json`, `fact_review_all.json`, `standalone_recheck.json`, `identifier_warning_recheck.json`, `tests.log`, `tests_stdout.log`, `tests_summary.json`에 실행 결과를 남겼다. 전체 회귀는 socket.connect/connect_ex/create_connection을 차단하고 HF/Transformers offline으로 실행했다. 로그의 Replay/Closed-book/provider 표시는 기존 단위 테스트 fixture 출력이며 실험·모델 호출 결과가 아니다.

테스트 개발 중 이전 Grounding ID를 “같은 턴의 모든 이슈”에 연결하여 8건이 10회로 집계되는 실패를 발견했다. 동일 턴의 다른 결함과 동일 결함을 구분하도록 연결을 바로잡은 후 전체 회귀를 통과했다. 이전 730682a 수정 테스트는 그 시점의 frozen Git JSON을 검사하도록 명시했고, 새 회귀는 현재 20개 JSON과 계획/원래 validator를 직접 검사한다. 고정 규칙이나 기존 테스트 기대값을 느슨하게 하지 않았다.

## 6. 사람 검수와 Closed-book 조건

`human_review.html`은 **382턴 전부**의 질문/SQ/정답/asks/facts/meta/실제 근거 문맥/이전 의존 턴/update를 보여 준다. 각 항목의 OK/수정 필요/제외는 비어 있고, 별도 revision localStorage namespace와 JSON export를 제공한다. `human_review.json`의 human_verdict는 전부 null이다. AI의 수정 완료 표시는 사람의 OK가 아니다.

남은 8개 형식·접근 오류, 엄격한 ##에서 추가되는 03/15 두 턴, 43개 사람 판단 항목(전역 정책 포함)을 먼저 결정해야 한다. 특히 alias가 converter를 제공하지 않는다는 부정 추론(CL-048), isolation 표현(CL-041), 실제 합의되지 않은 회상 전제, 부분점수와 혼합 출처를 확인해야 한다. 앞서 의미가 바뀌었던 sb_v2_09/18/19는 **이전 Codex 후보본** 문항이므로 이번 API 후보와 혼동하거나 승인하지 않았다.

**지금 상태를 오류 0의 확정 평가셋으로 Closed-book에 투입하는 것은 권고하지 않는다.** 검증 오류 처리와 프로토콜 정책, 사람 검수가 선행돼야 한다. 별도로 사용자가 JUDGE 키 사용 금지·Closed-book 보류를 지시한 상태이므로 이번 작업에서도 실행하지 않았다. 향후 명시적인 실행·인증 승인이 있어야 한다. 본 작업은 API 토큰 사용 0, 추가 API 비용 0이며 과거 생성 비용/모델 정보를 소급 변경하지 않았다.

## 7. 보존, 재현 및 변경 파일

원본 API run artifact **264개** SHA-256 일치. 별도로 FastAPI/이전 Codex/OpenWiki/기존 생성·감사·검수 기록/원래 src 등 보호 대상 **546개**를 기준 커밋의 실제 바이트와 비교해 차이 0개다(`preservation.json`). 프로젝트 API 인증을 사용하거나 키를 직접 조회·변경·전송하지 않았다. main 병합/push 및 OpenWiki PR #72 변경은 하지 않는다.

- 데이터: `data/evalsets/springboot-multiturn-v2-api/` 내 14개 JSON 및 README.
- 오프라인 수정/감사: `scripts/springboot_api_crosscheck_fixes.py`, `scripts/analyze_springboot_api_crosscheck.py`.
- 테스트: `tests/test_springboot_api_crosscheck_fixes.py`, 이전 round를 고정한 `tests/test_springboot_api_corrections.py`.
- 이번 입력·전후·검증·사람 검토 자료: 이 디렉터리. 기존 결과 디렉터리는 수정하지 않았다.

```sh
# 네트워크가 필요 없는 수정 계획 검증 (기준/알려진 이번 patch 외 변경은 거부)
/Users/jeonkangmu/Desktop/token_lab/.venv/bin/python scripts/springboot_api_crosscheck_fixes.py
# 이미 적용된 수정 재현 및 이번 round 보고서 작성; 사람 판정 파일이 있으면 덮어쓰기 거부
/Users/jeonkangmu/Desktop/token_lab/.venv/bin/python scripts/springboot_api_crosscheck_fixes.py --apply
/Users/jeonkangmu/Desktop/token_lab/.venv/bin/python scripts/analyze_springboot_api_crosscheck.py
```

전체 수정은 별도 로컬 커밋으로 저장한다. 이 보고서가 포함된 커밋 SHA는 `git log -1 --format=%H -- docs/experiments/springboot_multiturn_v2/api_crosscheck_fixes/REPORT.md`로 확인한다. 자기 자신의 커밋 SHA를 생성 이력에 소급 삽입하지 않는다.
