# 생성 방법론의 연구 타당성 위험과 권고

기준 d92aa404, 생성 snapshot351041b. 이 문서는 수정 지시나 사람 승인으로 적용하지 않았다. 세부 판정은 comparison.csv(M번호), 원시검증은 evidence.json 및 REPORT.md.

| 위험 | 근거 | 영향과 권고 | 재생성 판단 |
|---|---|---|---|
| R1: 완전 동일 생성 주장 | M01/04/10/29–35 | v2/v3 혼합, 목표 턴/문서 경계, API/CLI sampling·플랫폼 차이를 명시. “핵심 v3 설계 재사용+도메인/실행환경 적응”으로 제한 | 현재 자료 전량 폐기 근거 없음. 엄격 통제 주장이 꼭 필요하면 별도 통제 cohort 검토 |
| R2: 모델 snapshot 미확인 | M29; src/llm.py:404–419 | alias 일치≠동일 weights/서비스. FastAPI fallback model 기록도 가능. 확인 불가로 보고하고 실제 snapshot을 발명하지 않음 | 소급 동일성은 새 생성으로 증명할 수 없음 |
| R3: 샘플링/출력 제어 | M30–33 | API seed42/cap40000/default effort vs CLI seed/cap 미관측/low. 실제 temperature/기본 effort 미관측. 동일 수치라고 채워 넣지 않음 | 기존 결과 유지 가능하나 도메인만 독립변수인 완전 통제 해석 금지 |
| R4: 문서 구조와 결과 분포 | M10/41; REPORT 통계 | bundle 8–9 vs9–14, code84 vs42 등. 토큰·문서 경계·질문 type·source·거리/종합폭 층화, FastAPI v3-only18 민감도 분석 | 수치 맞추기 위한 재생성·padding·성능 기반 제외 금지 |
| R5: 명시되지 않은 검증 공백 | M13–15/18/27 | exact-once/예시 비율/짧은 인용/의미적 entailment는 공통 validator가 보장하지 않음. 별도 전수표·사람 검수 필요 | validator 통과만으로 새 생성 불필요/필요를 판단하지 않음 |
| R6: 현재 exact-once 위반 | M14; sb_v2_20 T11/T12; evidence attachment_order | d92aa404에서 property-precedence.md 중복. 사용자에게 별도 승인 받아 문서 노출 및 실제 의존을 최소 수정하고 전체 프로토콜 재검증. 감사에서는 그대로 둠 | 국소 수정 후보이며 전량 재생성 사유 아님. 최종 검수 종료 전 해결/예외 설계 결정 필수 |
| R7: 채점/큐레이션 상태 | M16/17/42; crosscheck_fixes/unresolved.json | U008 미해결, 의미 변경3건과 연구 판단30건 pending. FastAPI835/102setup vs Spring807/88setup; 생성770과 혼용 금지 | 기존 draft 유지. 사람 승인 없이 final 금지 |
| R8: 보존 로그의 비대칭 | M37; evidence raw_run_search | FastAPI 실제 request/response 부재. 원실행자의 archived run 확보와 해시 검증 권고. Codex도 outgoing RPC 전체/system wire echo 없음 | 증거 부족은 새 결과로 옛 실행을 대체해 입증할 수 없음 |
| R9: Codex parse 예외 처리 | M23; scripts/springboot_codex_generate.py:106–107 | s를 비우지 않는 잠재 경로. 향후 생성 재사용 전에 API처럼 상태 정리를 수정/오프라인 테스트할 것. 현재26응답 모두 파싱 성공해 영향 없음 | 현재20개 재생성 요구 근거 없음 |
| R10: 평가 전 사전지식/설계 확인 | FastAPI README closed-book; Spring codex/RESULTS | Spring closed-book/Replay 미실행은 이번 감사에서 해소 안 됨. 향후 명시적 승인·별도 인증 후 두 도메인 같은 기준으로 표시/분석. 성능에 따른 재생성 금지 | API/Replay를 이번 단계에서 실행하지 않음 |

## 최종 검수 전 작업 순서 제안

1. 동일성 주장을 위처럼 제한하고 데이터/프롬프트/코드/해시·807 fact 기준 버전을 동결한다.
2. sb_v2_20의 문서 중복 노출과 U008을 사람 결정 아래 별도 최소 수정 단계에서 처리한다. 문서 수·turn수·quarter 규칙·진짜 의존을 다시 확인한다. 이번 감사는 어떤 후보도 자동 적용하지 않는다.
3. sb_v2_09 T0 / sb_v2_18 T14 / sb_v2_19 T4의 측정 목표 변경을 사람에게 승인받는다. “문서 근거 있음”을 “원래 측정 목표 승인”으로 바꾸지 않는다.
4. 남은 설계 결정과 최신 fingerprint의 실제 사람 검수 기록을 완료한다. 과거 검수 HTML이나 AI 검사 통과를 사람 완료로 복사하지 않는다.
5. 통제 가능한 변수와 미관측 변수를 보고하고 평가 실행은 별도 승인 단계에서 한다. 자료 유지/제외/재생성 정책을 성능을 보기 전에 명시한다.

## 현재 결론

즉시 반드시 재생성해야 하는 입력 손실·응답 조작·grounding 기반 자동 선별 증거는 발견하지 못했다. 다만 완전히 동일한 실행 조건이라는 주장은 지지하지 않는다. 기존 데이터는 제한을 명시해 보존할 수 있으며, 현재 중복 첨부와 알려진 채점/승인 문제를 해결하지 않은 채 최종 확정·일반화 성능의 단독 인과 해석으로 넘어가서는 안 된다.
