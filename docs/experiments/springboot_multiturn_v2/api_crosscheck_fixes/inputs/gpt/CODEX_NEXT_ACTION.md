# Codex 요청 — API 생성 Spring Boot 데이터셋 교차 검수 결과 반영 및 최종 승인 준비

TokenLab 최신 Spring Boot API v3 후보본(커밋 `730682ac4cf72922a4b19da74965c7058df75404`)에 대한 Claude 독립 검수와 ChatGPT 교차 검증 결과를 첨부한다.

입력 파일: `REPORT.md`, `claude_69_reverification.csv`, `additional_findings.csv`, `independent_validation.json` 및 기존 `claude_api_issue_register.csv`.

## 먼저 수행할 일 (데이터셋 수정 이전)
1. `feature/springboot-multiturn`에서 현재 status/commit 확인. 기존 API 생성 원본 요청·응답 및 버전·이전 Codex 후보 보존.
2. Claude 69건과 GPT 추가 5건을 턴/fact 단위로 합친 **통합 수정 후보표** 작성. 중복 수정 또는 사실상 같은 오류를 식별하되 삭제하지 않고 연결.
3. 사람 판단이 필요한 다음 정책을 결정 전까지 `PENDING_DECISION`으로 분리: (a) same_doc `##` vs `##/###`, (b) YAML dotted 원문-문자열 기준과 key_entities 분모, (c) 06 T0/T4 실제 문서 접근 vs 질문 축소, (d) 사실 최대 3개/부분 채점, (e) generic entities/순수 기억 user values.
4. 질문·정답·측정 목표를 변경해야 하는 수정안은 사용자 승인 전 **적용하지 말고** 구체적인 전후 비교표를 작성.

## 승인 없이 가능한 최소 수정 후보(원문 재확인 후)
- `sb_api_v3_15` T0: property YAML을 점검하는 source=doc fact 추가를 우선 검토. 현재 2 fact라 3번째 슬롯 사용 가능.
- `sb_api_v3_06` T13: 바뀐 `/srv/harbor-overrides/`가 주 채점에 반영되도록 설계(현재 synthesis 3 asks ↔ 3 facts 유지). 문서+사용자 출처 혼합은 명시적으로 기록.
- `sb_api_v3_20` T2: `spring.jdbc.template.max-rows`가 non-setup으로 채점되도록 수정. 직전 T1 의존과 무관한 config-files 인용의 사실 연결 문제를 함께 해결.
- `sb_api_v3_08` T11: 헤더·fallback의 두 `spring.mvc.apiversion.*` 속성 할당이 주 채점에서 빠진 문제를 기존 3-fact 제한과 함께 재설계. 해당 턴의 YAML dotted key_entity 검사 오류와 **별개 결함**임.
- `sb_api_v3_05` T3: `@ConfigurationProperties("harbor.client")` annotation이 정답 필수 지식인지 판단(3 fact 이미 사용 중).
- `sb_api_v3_14` T18, `sb_api_v3_19` T13: 문서 속성/스위치와 사용자 값을 결합한 source=user fact의 지표 해석 기록.
- Claude `CL-015`, `CL-059`는 ChatGPT가 오류 진단을 기각했으므로 자동 수정하지 말고 두 해석을 나란히 기록.

## 끝에 수행할 일
- 허용된 최소 수정 후 기존 `validate_scenario_v2`, `check_grounding_v2` 그대로 재실행. 도메인별 프롬프트와 same_doc 원칙을 함께 검사.
- key_facts / setup / source / evidence / alt_evidence / user update 및 depends_on을 변화 전후로 보고. `key_entities` 변경 전후는 분모/지표에 미치는 영향을 반드시 남김.
- 전수 의미 검수는 개정된 JSON 기준 새로 해야 함. 기존 사람 판정 및 이전 AI `PASS`를 자동 이관하지 않음.
- `status=draft` 유지, 데이터셋 재생성/유료 API/Judge/Closed-book/Replay/팀원 파일 변경/main 병합/push 금지.
- 분쟁이 남은 항목의 재현 가능한 선택지와 각 안의 연구 영향, 별도 커밋, 테스트 결과 보고.

**이번 단계는 최종 승인 자체가 아니라, 근거를 갖춘 최소 수정과 사람 승인 자료를 마련하는 작업이다.**
