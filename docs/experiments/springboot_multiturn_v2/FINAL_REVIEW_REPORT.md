# Spring Boot 멀티턴 v2 최종 검수 준비 보고서

기준 커밋: `5d7d0b76b279514168efad2dc20e2e9067133f70`. 기존 생성본을 유지했다. 이번 데이터 수정은 **sb_v2_20 T12의 첨부·의존·파생 거리 3필드뿐**이다. 전체 자동 구조 검증은 통과했으나 **U-008의 실제 채점 결함과 사람 판단 30건이 남아 최종 연구용 평가셋 승인은 보류**한다. 20개 모두 `draft`다. 턴 번호는 0부터 시작한다.

## 1. 최종 규모

| 지표 | 생성 당시 `351041b` | 현재 |
|---|---:|---:|
| 시나리오 | 20 | 20 |
| 턴 | 381 | 381 |
| key_facts | 770 | **807** |
| setup (주 정확도 제외) | 94 | **88** |
| 주 정확도 대상 fact | 676 | **719** |
| source=doc | 570 | 613 |
| source=user | 200 | 194 |

현재 값은 수정 커밋 `d92aa404`의 규모와 동일하다. 이번에 fact를 추가·삭제하거나 source/setup을 변경하지 않았다. “분리된 37개”는 **총 fact의 순증 37개**이며, 37개의 새 독립 항목만 단순 추가했다는 뜻은 아니다. doc 분류 수는 +43, user 수는 -6이다. 기존 수정에서 이미 질문에 있는 사용자 값의 setup 재진술 슬롯 일부를 없애고 독립 문서 지식을 채점하도록 분리했기 때문이다. 예를 들어 sb_v2_16 T3·sb_v2_20 T3는 port 속성, shutdown 속성, 기본 활성화를 각각 별도 슬롯으로 보존한다. 두 속성을 한 fact로 합치지 않았다. 생성 시점 대비 변경 턴별 fact·meta 전후는 [fact_changes_since_generation.json](final_review/fact_changes_since_generation.json)에 보존했다. setup 보조 지표 분모의 변화는 실험 보고에 명시해야 한다.

턴 유형은 new 161, followup 40, update 40, same_doc_new_topic 40, recall 60, synthesis 40이다.

## 2. 이번 수정: sb_v2_20 T11·T12

| 대상 | 변경 전 | 변경 후 |
|---|---|---|
| T11 문서 첨부 | property-precedence.md 도입 | 그대로 유지 |
| T12 evidence_pages | buildpacks.md, property-precedence.md | **buildpacks.md만 첨부** |
| T12 depends_on | `[]` | **`[11]`** |
| T12 recall_distance | 0 | **1** (`fill_derived` 결과) |

T12의 Maven/Gradle fact는 새로 첨부하는 `deployment/buildpacks.md`의 직접 인용으로 유지한다. CLI가 OS 환경 변수보다 우선한다는 fact는 T11에서 도입된 `configuration/property-precedence.md`를 의존 사슬을 통해 읽는다. 해당 페이지에는 “뒤의 속성 출처가 앞의 값을 재정의”하는 규칙과 OS 환경 변수 5번, CLI 11번이 실제 존재한다. T11→T12 의존은 문서 접근을 위한 관계이며 포트 9289의 사용 관계가 아니다. 따라서 T11의 포트 변경 `affects=[13,16]`에 T12를 임의로 추가하지 않았다.

질문·정답·asks·standalone_question·key_facts·fact_meta·근거 인용·turn_type·changes·affects는 전부 유지했다. 동일 bundle 페이지는 각 시나리오에서 정확히 한 번만 첨부된다. 20개 전체에서 중복·누락·bundle 밖 첨부·턴당 2페이지 초과는 모두 0건이다. 원본과 수정본 전체: [changes.json](final_review/changes.json), 실제 기준 커밋 diff 재계산: [verified_changes.json](final_review/verified_changes.json).

## 3. 통합 111건 재대조

| 우선순위 | 수정 기록 유지·재대조 | 미해결 | 사람 판단 필요 |
|---|---:|---:|---:|
| 1순위 25건 | 24 | 1 (U-008) | 0 |
| 2순위 15건 | 15 | 0 | 0 |
| 3순위 41건 | 41 | 0 | 0 |
| 4순위 30건 | 0 | 0 | 30 |
| 합계 | **80** | **1** | **30** |

111건 전부를 기존 `crosscheck_fixes/issue_resolutions.json`의 before/after 및 현재 데이터와 대조했다. 특정 턴 기록과 현재 턴의 불일치는 0건이며, 문서 전체 항목 U-041의 README 수정도 그대로다. 기존 기록은 덮어쓰지 않았다. 각 문제의 원래 설명·처리 이유·이번 점검 메모·현재 원문 인용/행/소제목/SHA/주변 문맥은 [issue_recheck.json](final_review/issue_recheck.json)에서 확인할 수 있다. 현재 807개 fact 각각의 Q/A, asks, source/setup, 직접 근거와 의존 정보는 [fact_review.json](final_review/fact_review.json)에 정리했다. 원문 인용의 존재와 source 분류를 검증했으며, 단순 문자열 일치를 모든 fact의 의미적 함의나 사람 승인으로 간주하지 않았다.

주요 내용 재점검:

- **문서 지식/setup 분리:** parameter-name, profile CLI, static-path-pattern, API version header/default, server.port, shutdown timeout, JacksonTester 메서드 식별자가 실제 doc 채점 슬롯에 남아 있다. YAML에서 펼친 설정 키는 실제 중첩 원문과 대조한다. 알려진 setup 혼입 U-008은 예외로 명시한다.
- **서로 다른 설정 독립 채점:** sb_v2_16 T3, sb_v2_20 T3, sb_v2_08 T8, sb_v2_15 T0의 서로 다른 속성명은 별도 fact다. 다만 사용자 값의 setup 재진술을 제거한 슬롯은 값 자체의 점수 분모에도 영향을 주므로 이전 후보와 동일 지표라고 주장하지 않는다.
- **직접 근거:** SecurityFilterChain/UserDetailsService 예외, explicit registration과 scan의 @Profile 위치, canonical placeholder와 환경 변수 변환, WebMvcRegistrations, 캐시된 테스트 컨텍스트와 컨테이너 생명주기, HTTP 서버 트랜잭션, layers.idx가 반영되는 조건을 실제 인용 문맥과 대조했다. sb_v2_18 T15의 정답 경로는 그대로이며 근거 트리에 `public/`→`error/`→`404.html`이 함께 들어 있다.
- **의존 관계:** 기존 U-027/U-032/U-033/U-034/U-080의 실제 사용자 값 설정/변경 턴 인용과 depends_on은 유지됐다. 각 턴의 의존 사슬, 직접 의존을 지지하는 인용, changes/affects/source_turn 전체를 [dependencies.json](final_review/dependencies.json)에 남겼다. 규칙 검사는 문서 접근 가능성을 보장하며 모든 의존이 인지적으로 필수라는 증명은 아니다.
- **잘못된 대화 전제:** sb_v2_20 T16의 과거 잘못된 “논의했던” 표현은 제거된 상태다. 그러나 U-088(sb_v2_04 T9 `were offered`), U-090(sb_v2_04 T16 `was recommended`), U-093(sb_v2_06 T17 `remind`)에는 이전 Q/A가 아니라 첨부 문서에서만 소개된 내용이 남는다. 문서 회상도 회상으로 허용할지, 표현을 고칠지 사람 결정이 필요하다. 의미적으로 모두 정상이라고 승인하지 않았다.
- **평가 목적·채점 범위:** U-086/091/092/097/099의 여러 사실 결합, U-106/110의 user 회상 fact에 문서 메서드·속성명이 결합된 경우, U-098/102의 source_turn에서 첨부만 되고 실제 인용되지 않은 문서, U-103 key_entities 불일치 등은 기존 4순위 처리 그대로다. 주 정확도/부분 정답/회상 측정 정의와 연결되므로 자동 승인하지 않는다.

이번 T12 중복 수정은 기존 111건과 별도로 발견·해결한 구조 오류다. 위 “80건 수정”은 과거 AI 수정 상태의 유지 확인이며 **사람 검수 80건 완료**라는 뜻이 아니다. 기존 HTML/CSV와 판정은 변경하지 않았다. 과거 검수 화면은 동결 스냅샷이므로 현재본 검수에는 이 보고서의 전후 자료와 현재 JSON을 함께 사용해야 한다.

## 4. U-008 및 의미 변경 3건

U-008은 여전히 실제 결함이다. `spring.datasource.url` 속성 지식이 user/setup이라 주 정확도에서 제외된다. 사용자 발화에는 URL 값만 있다. 직접 근거는 `data/datasources.md:65`의 **DataSource Configuration**이며, T7의 Tomcat 설명(:84)과 같은 소제목이다. doc fact로 정상 분리한 후보를 메모리에서 재검사하면 기존 검증기가 T7의 same_doc_new_topic 충돌을 정확히 반환한다. 현재 JSON에 적용하지 않았다. JNDI 대체 속성 목록만으로 근거를 끼워 맞추거나 문서 소제목/검증 규칙을 바꾸지 않았다.

[해결 대안과 장단점](final_review/u008_options.md)에 턴 유형/배치 재설계, T7 주제 교체와 후속 T18 영향, 별도 버전 코퍼스 등 선택지를 정리했다. 현재 측정 목적·턴 배치·고정 문서를 모두 보존하는 안전한 자동 해결은 확인하지 못했다. 우선 턴 배치 재설계 허용 여부를 사람이 결정하는 방안을 권고한다.

필수 검수 3건은 [나란히 비교한 검수표](final_review/meaning_change_review.md)와 [구조화 자료](final_review/meaning_change_review.json)에 이전/현재 질문·정답, 변경 이유, 측정 목표, 실제 원문, 후속 영향을 기록했다.

| 문항 | 측정 변화 | 기술 권고 / 승인 상태 |
|---|---|---|
| sb_v2_09 T0 | URL 생략 동작 → 지원 내장 DB 식별 | U-008도 남음. 현 상태 최종 승인 비권고 / 사람 판정 미입력 |
| sb_v2_18 T14 | validator 이름·static 이유 → Jackson 2 모듈·mapper 설정 | 변경 후 자체 근거는 적합. 원래 목표 유지와는 다름 / 사람 판정 미입력 |
| sb_v2_19 T4 | 사용자 DataSource 정의 시 후퇴 → 특정 자동 구성 제외 속성 | route update와 후속 영향은 보존. 보조 측정 목표 수용 필요 / 사람 판정 미입력 |

과거 기록에서 주제 변경을 “불가피”하다고 기술한 것은 유일한 해법이라는 증명이 아니다. 이번 권고는 이를 바로잡되 과거 생성·검수 기록 자체는 소급 변경하지 않는다.

## 5. 자동 재검증 및 평가 호환성

[validation.json](final_review/validation.json)에 시나리오별 원래 검사 결과·rule_report·의존 관계·현재 JSON SHA를 보존했다.

| 검사 | 결과 |
|---|---|
| 기존 validate_scenario_v2 | 20개 모두 통과, 오류 0 |
| 기존 check_grounding_v2 | 20개 모두 통과, 오류 0 |
| schema/fact_meta/source/setup/최대 fact 수 | 통과 (기존 규칙 그대로) |
| bundle 중복·누락·범위 밖·턴당 첨부 한도 | 모두 0 |
| recall/synthesis/update/affects/same_doc 구조 규칙 | 통과 |
| standalone_question 엔티티 누설 검사 | 오류 0 (자유로운 의미 누설 전체에 대한 증명은 아님) |
| 실제 문서 인용 위치 및 사용자 인용 접근 사슬 | 807개 fact의 근거 연결 확인 |
| 파생 recall_distance 재계산 일치 | 모두 일치 |
| status | 20개 모두 draft |
| 시나리오 상위 필드·generation 메타데이터 | 기준 커밋과 동일 |
| 전체 회귀 테스트 | **450 tests, OK (skipped=1)** |

테스트 로그: [tests.log](final_review/tests.log). 기존 444개에 이번 의미 있는 회귀 테스트 6개를 더했다. skip은 기존 `test_final_experiment_artifacts.FrozenArtifactTests`의 별도 독립 데이터셋 미생성 조건이며 이번 문제 때문에 생긴 skip이 아니다. socket.connect를 차단하고 HF/Transformers offline 상태로 전체 suite를 실행했다. FastAPI v2 채점기의 per-fact 판정과 setup 분리, 독립 설정 슬롯의 부분 정답 처리, 381턴 전체 인터페이스 호환성 테스트가 통과했다. 이는 결정적 judge 대역을 통한 **입출력 계약 검증**이며 실제 유료 모델의 의미 채점이나 성능 평가가 아니다.

재현 명령 (프로젝트 루트가 아닌 이 worktree에서 실행):

```sh
PYTHONPATH=src /Users/jeonkangmu/Desktop/token_lab/.venv/bin/python scripts/springboot_final_review.py
HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 OPENWIKI_DIR=data/openwiki/en TOKENIZER=tiktoken:o200k_base TIKTOKEN_CACHE_DIR=/private/tmp/tokenlab-tiktoken PYTHONPATH=src /Users/jeonkangmu/Desktop/token_lab/.venv/bin/python - <<'PY'
import socket, unittest
from unittest.mock import patch
with patch.object(socket.socket, 'connect', side_effect=AssertionError('Network forbidden during offline regression')):
    result = unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.discover('tests'))
raise SystemExit(not result.wasSuccessful())
PY
```

전용 검사는 Spring Boot corpus를 CFG에 일시 지정한다. 구조 검증에는 토큰 수가 필요하지 않으므로 corpus 로딩의 count_tokens만 0으로 대역 처리한다. 인용·스키마·의존 규칙은 원본 함수를 그대로 쓴다. 전체 회귀의 기본 OPENWIKI_DIR는 FastAPI이며 Spring Boot 테스트만 독립 corpus를 지정한다. 기존 `springboot_crosscheck.py`의 고정 패치 재적용 CLI는 과거 d92aa404 산출물용이므로 이번 후속 수정 후 실행 결과를 현 상태 검수로 오해하지 않는다. 새 전용 스크립트는 현재 데이터를 읽고 보고서만 쓰며, 데이터나 이전 기록을 고치지 않는다.

## 6. Closed-book 및 최종 확정 조건

현재 형식은 FastAPI v2 평가 인터페이스와 호환되므로 기술적으로 후속 검사를 연결할 수 있다. 그러나 **공식 Closed-book 검사 준비 완료로 판정하지 않는다**. 먼저 U-008을 처리하고, 의미 변경 3건과 나머지 4순위 판단을 사람이 승인/수정/제외 결정하여 최종 후보를 동결해야 한다. 그 뒤 별도 모델 인증·정식 실험 조건 및 실행 승인이 확보되어야 한다. 이번에는 Closed-book, Replay, 생성, 유료 API를 한 번도 호출하지 않았다.

최종 연구용 평가셋 확정 전 남은 조건:

1. U-008 처리안의 사람 선택과 실제 수정 후 동일 자동 검사 재실행.
2. 의미 변경 3건 승인 여부 및 4순위 30건의 연구 설계/표현/부분 채점/문서 회상 정의 결정. 서로 중복되는 항목이므로 “31+3”개의 독립 문제가 아니다.
3. 현재 자료에 대한 실제 사람 판정과 최종 반영 이력. AI 자체 점검으로 승인 칸을 채우지 않음.
4. 생성 환경의 FastAPI와 차이, setup 분모 변화, 문서 기반 회상과 대화 회상의 차이를 연구 보고서에 명시. 기존 generation_audit의 제한사항은 그대로 유효함.
5. 별도 허가 후 Closed-book 등 정식 후속 절차 수행. 그 결과와 승인 기준을 충족한 뒤에만 status 확정.

기존 FastAPI 데이터·압축기·생성 파이프라인·모델 이력·원본 OpenWiki 및 PR #72·이전 검수 산출물은 변경하지 않았다. main 병합과 push도 하지 않는다.

## 7. 변경 파일

- `data/evalsets/springboot-multiturn-v2/sb_v2_20.json`: T12 첨부·의존·파생 거리 최소 수정.
- `scripts/springboot_final_review.py`: 현재 draft 전용 오프라인 검증/근거/111건 대조 보고서 생성.
- `tests/test_springboot_final_review.py`: 구조 오류와 보존 원칙 회귀 테스트 6개.
- 이 `FINAL_REVIEW_REPORT.md`.
- `final_review/`: changes.json, verified_changes.json, validation.json, issue_recheck.json, fact_review.json, dependencies.json, fact_changes_since_generation.json, meaning_change_review.md/json, u008_options.md, tests.log.

새 보고서는 현 상태를 기록한다. 과거 보고서의 당시 수치·해시·판정은 재작성하지 않았으며, 이후 사람 수정이 생기면 별도 이력을 남겨야 한다.
