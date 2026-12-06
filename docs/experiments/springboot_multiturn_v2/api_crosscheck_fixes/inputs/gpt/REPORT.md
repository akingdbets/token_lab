# TokenLab — Spring Boot API v3 평가셋 GPT 독립 교차 검증

- 기준: `feature/springboot-multiturn`, 원본 커밋 `730682ac4cf72922a4b19da74965c7058df75404`
- 자료: `springboot_api_independent_review.zip`, `springboot_api_review_reference.zip`, `claude_api_review_bundle.zip`
- 범위: Claude 이슈 등록부 **69건**, Codex 선행 검증·수정 기록, API 생성본의 **20 시나리오 / 382턴 / 841 facts** 중 문제 관련 턴·근거 문서 직접 대조. 새로운 패턴도 별도 탐색함
- **한계:** 이번 작업은 **Claude 69건 교차 검증과 새로운 문제 탐색**이다. 이번 턴에서 382턴·841 facts 전체를 처음부터 각각 완전 재검수한 것은 아니다. 최초 Claude 전수 검수 역시 인간 검수를 대체하지 않는다.
- 원본 API 평가 JSON 및 검수 verdict는 **수정하지 않음**. 새 API/Judge/Closed-book/Replay 호출 없음.

## 1. 무결성·재현성

- 독립 검수용 ZIP: SHA256SUMS **155/155 일치**.
- 비교 자료 ZIP: SHA256SUMS **269/269 일치**.
- Claude 동결 파일 실제 SHA-256: `a6ca31b610b7fe8ee342a2f8c52766d1203909d4455875562d985741c7a183bd` — 신고값과 일치.
- 원본 데이터 자체 집계: **20개 / 382턴 / 841 facts / setup 105 / 대안 1**.
- 업로드에 포함된 **실제 `review_tools/validate_offline.py`를 네트워크 차단 상태로 재실행**: `validate_scenario_v2` 20개 오류 0건, `check_grounding_v2` **5개 시나리오·8건** 오류, bundle 중복·누락 없음. 정확한 오류는 `independent_validation.json`에 보존.
- 이 재현은 검증기 자체의 판단을 재현한 것이며 모든 근거의 **의미적 진실성**을 자동 증명하는 것이 아님.

## 2. Claude 69건의 교차 검증 결과

`claude_69_reverification.csv`를 참조. 각 행에는 실제 턴·fact·현재 문서 인용, 반박 또는 수용 이유를 남겼음.

| GPT 교차 판정 | 건수 | 의미 |
|---|---:|---|
| 독립확인 | 30 | 실제 질문·facts·이전 대화 등에서 지적된 문제가 관찰됨 |
| 공식 검증기 위반 확인·정책 결정 필요 | 4 | YAML dotted 전체 경로가 문서에 문자열 그대로 없음; 의미상 설정 경로는 유효 |
| 부분 수용·수정 필요성 검토 | 26 | 결함 가능성·부분점수 위험은 있으나 단정적 오류 또는 즉시 변경 대상은 아님 |
| 규칙·연구 설계 결정 | 5 | 소제목 기준·엔티티 지표·사용자 값 설계에 대한 의사결정 요구 |
| 추가 정책 검토 | 2 | 범용 엔티티·반복 출제의 분석상 위험, 직접적인 원본 오류와 구분 |
| 기각 | **2** | Claude의 해당 오류 진단에 동의하지 않음 |

기각은 아래 두 건:

- **CL-015 / `sb_api_v3_03` T9:** 질문이 명시적으로 **formatter-registration hook**을 요구한다. `WebMvcConfigurer.addFormatters`와 자동 `Formatter` bean 등록은 허용 가능한 다른 기술이지만 *동일한 hook 답변*은 아니다. 대안 미등록을 오류로 분류하기 어려움. 원래 T0의 일반적인 커스터마이징 질문과 구분 필요.
- **CL-059 / `sb_api_v3_19` T2:** 원 질문의 *remove the package declaration*을 standalone의 *default package*로 바꾼 것은 같은 현상에 대한 기술적 재서술. 정답의 핵심인 **왜 문제가 되는지(스캔 범위)**는 노출되지 않으므로 실질적 정답 누출로 보기 어려움. 표현 통일은 가능하나 누출 수정 대상으로 강제하지 않음.

## 3. 반드시 다뤄야 할 기존 P1

Claude가 정한 10턴은 모두 검토할 가치가 있음. 그러나 결함 유형을 구분해 처리해야 함.

### 3.1 Grounding 오류 8건 (실제 재현)

| 문항 | 문제 | GPT 판단 |
|---|---|---|
| 03/T3 | YAML dotted 식별자 | 문자열 규칙 위반 확인. **설정 의미 자체는 코퍼스에서 지지됨** |
| 06/T0 | `server.port` 문서 미래 첨부 | **실제 문서 접근 오류** |
| 06/T4 | `server.port` 문서 의존 불가 | **실제 문서 접근 오류** |
| 08/T2 | YAML dotted 식별자 | 문자열 규칙 위반 확인·지표 정책 필요 |
| 08/T5 | YAML dotted 식별자 | 문자열 규칙 위반 확인·지표 정책 필요 |
| 08/T11 | YAML dotted 식별자 | 문자열 규칙 위반 확인·지표 정책 필요. **설정명 채점 누락 별도 발견** |
| 11/T7 | 앞에서 쓴 소제목 재사용 | **실제 same_doc_new_topic 위반** |
| 18/T15 | T0 머리말 소제목 재사용 | **실제 same_doc_new_topic 위반** |

**중요:** dotted key_entity를 `fixed`, `apiversion` 같은 범용 leaf 토큰으로 일괄 축소하면 validator는 통과할 수 있지만 *어떤 정확한 Spring 속성이 보존돼야 하는지* 측정 능력이 약해진다. `answer`/`key_facts`의 전체 dotted 경로를 유지한 채 `key_entities`의 표기 단위만 변경하는 것은 현실적인 선택지지만, **엔티티 보존 지표의 변경을 먼저 연구 규칙으로 승인**하고 변경 전후 분모를 보고해야 한다. 검증기를 조용히 완화하거나 의미 없는 문자열 근거를 덧붙여 통과시키면 안 됨.

**06/T0·T4:** Claude의 '포트 요구 삭제' 안은 실행 가능해 보이나 **질문 목표를 바꿈**. 초기 문서 배치를 재설계하는 안은 후반 1/3 구간 문서 첨부 수 규칙과 충돌. 따라서 동등한 질문 목표 유지가 어려우면 사람에게 선택지를 보여 승인받아야 함.

**11/T7·18/T15:** 단순 근거를 삭제하지 말고 문서의 **실제 다른 `##` 주제**에 대응하는 질문·정답·facts를 최소 범위로 재작성할지 승인 필요. 기존 출력과 비교할 때 평가 목표 변화 기록.

### 3.2 주 정확도 채점 문제

- **06/T13 (CL-024):** T11의 업데이트 값 `/srv/harbor-overrides/`가 질문과 reference answer에는 있으나 채점 F2에는 없음. 옛 디렉터리를 답해도 사실상 점수를 얻을 위험. 반드시 수정. `source=user` + 문서 기술을 하나의 fact로 결합하게 되면 부분점수·출처 정책을 다시 검토.
- **20/T2 (CL-062):** `spring.jdbc.template.max-rows`라는 속성명을 묻는데 setup F0은 숫자 643, F1은 NamedParameterJdbcTemplate 조건만 채점. 또한 T1 문서 근거가 setup F0에 붙어 있어 followup의 실제 이전 대화 의존성을 본평가에 반영하기 어려움. 단지 F2를 추가하는 수정과 T1 의존 조정을 **함께** 검토해야 함.

## 4. Claude 등록부 밖에서 추가 발견한 5건

정확한 데이터는 `additional_findings.csv` 참조.

1. **EX-001 / `sb_api_v3_08` T11 — P1, 추가 결함.** 질문은 헤더·fallback의 **두 속성 할당문**을 요구하지만 `key_facts` F0·F1은 사용자 값만, F2는 `ApiVersionResolver`만 채점. 잘못된 Spring property로 답해도 본채점에서 드러나지 않을 수 있음. Claude는 동일 턴의 *dotted entity 문자열 오류*만 이슈로 등록했다. Codex 기술 메모에는 설정명 채점 난제가 별도로 언급돼 있으므로 **Claude만의 완전한 신규 발견이라기보다 Claude 등록부의 누락을 독립 확인**한 것.
2. **EX-002 / `sb_api_v3_15` T0 — P1, 신규 확인.** 질문은 Spring MVC 버전 헤더·fallback **YAML 구성**을 요구. F0은 경로 다중 버전 매핑, F1은 헤더·버전 값을 재진술한 `source=user/setup`. `spring.mvc.apiversion.use.header`와 `.default`를 구현하는 문서 지식이 본채점에서 빠짐. `web/api-versioning.md` YAML에 직접 근거가 있고 현재 fact 2개이므로 **F2 문서 fact 추가**가 가능한 후보.
3. **EX-003 / `sb_api_v3_05` T3 — P2, Codex 메모와 독립 일치.** JSON reference answer은 `@ConfigurationProperties("harbor.client")`를 쓰지만 facts는 user prefix/setup, 명시 등록 방법, security=null만 검사. 질문의 'register it for binding' 요구 해석에 따라 어노테이션 누락 답변도 통과할 수 있음. 3 슬롯이 이미 가득 차 있어 범위를 결정해야 함.
4. **EX-004 / `sb_api_v3_14` T18 — P2.** user 경로와 doc `spring.config.import=optional:configtree:` 문법을 하나의 `source=user` 회상 fact로 채점. setup 제외 문제는 없으나 출처별 지표가 단순하지 않음.
5. **EX-005 / `sb_api_v3_19` T13 — P2.** source=user fact에 `harbor-db` 사용자 값과 `--spring.profiles.active` 문서 스위치가 결합. 주 정확도 문제보다는 출처별 분석 및 부분점수 정의 문제.

추가 발견을 감안하면 Claude의 원래 **P1 10턴만** 수정하고 종료해서는 안 됨. **최소한 15/T0를 필수 검수 대상에 추가**해야 하며, 08/T11의 설정명 채점 누락도 독립 이슈로 해결할 필요가 있음.

## 5. Claude의 다른 지적에 대한 정책·강도 조정

- **14건 compound_fact:** 일부에서 부분 점수 구별이 어려워지는 점은 타당. 그러나 모든 결합 fact가 자동 오류는 아니며 세 슬롯과 synthesis `asks ↔ facts` 1:1 제약을 지켜야 함.
- **13건 one_topic:** 생성 프롬프트의 한 턴 한 주제 규칙과의 거리가 실제로 있으나 두 질문을 하나로 묶는 것이 항상 의미 오류는 아님. 변경하면 문서 1회 첨부·문서 토큰 분포가 흔들리므로 정책 결정 후에만 정리.
- **CL-013·014 미질문 setup:** 사용자가 그 턴에서 값 자체를 선언했고 기준 answer에 포함되어 있으므로 setup 구조상 허용될 수 있음. setup_accuracy의 해석 문제이지 주 정확도 결함은 아님.
- **CL-036·061 단일 생성자의 @Autowired:** 실제 문서의 단일 생성자 예제와 다중 생성자 조건으로 합리적 추론 가능함. 원문에 명시적인 긍정 문장이 없다는 이유만으로 근거 없는 정답이라 단정하지 않음.
- **CL-016 MVC 포맷:** 문서 `web/conversion-service.md` L21·25가 `spring.mvc.format.*` custom 및 `spring.mvc.format.date`의 사용을 뒷받침함. 정확한 패턴 형식에 대한 직접 예시는 부족하므로 문서 근거 강도는 개선 가능하지만 자동 정답 폐기는 부적절.
- **CL-048 media-type alias:** 문서의 별도 역할 설명에서 합리적으로 추론 가능하지만 'alias가 converter가 아니다'를 직접 인용한 것은 아니므로 근거 보강 또는 정답 범위 확인 권고.
- **CL-065 범용 key_entities:** 1,400개 중 '160개 범용'이라는 수치는 **어떤 토큰을 범용으로 볼지 정의**에 따라 달라진다. 실제 `key_entities`의 `true`, `spring`, `mvc` 등은 확인. 일괄 삭제 전 빈 엔티티·보존율 분모·질문 타입별 분포 검증 필요.
- **CL-066 반복 출제:** 특정 설정 반복은 시나리오 간 상관·통계적 독립성에 영향을 주지만 성능을 보고 문제를 선별·삭제하는 방식은 금지. 분석 시 클러스터/유형별 결과를 함께 제공하는 게 안전함.
- **CL-067 소제목 충돌:** 생성 프롬프트는 다른 `##` 제목을 요구하나 validator는 `##`·`###`를 각각 별개의 소제목으로 취급함. `03/T14`, `15/T14`는 validator PASS여도 프롬프트의 **실질적인 `##` 제약을 위반**할 수 있음. 검사기의 무조건적 완화/수정 대신 기준 정의를 먼저 합의해야 함.
- **CL-069 'Record it' 사용자 값:** 프로젝트 설정과 무관한 기억 값이더라도 recall 능력 측정에는 유효할 수 있음. 생성 설계가 이를 금지했는지 확인한 뒤에만 변경.

## 6. 우선순위와 의사결정

**먼저 팀원/검수 책임자에게 결정받아야 하는 항목:**

1. **same_doc_new_topic의 `##` 절만 인정할지, `##/###`를 인정할지** — 기존 생성 프롬프트와의 정합성이 최우선. 기존 규칙 임의 완화 금지.
2. **dotted YAML 전체 속성명**을 `key_entities`에 보존하는 정책. 전체 문자 경로를 리터럴 검색하는 현 검증기와의 긴장 및 보존율 분모 변경 문서화.
3. **06 T0·T4**에서 질문의 포트 인자 부분을 축소할지, 근거 접근을 위한 대화 구조를 재설계할지.
4. **3-fact 제한에 걸리는 복합 사실**의 부분점수 정책과 미질문 setup 값 포함 여부.
5. 범용 entity 및 'Record it' 값의 분석 정책.

**조건부 최소 수정 순서:** (a) 위 연구 규칙 동결, (b) 06 T13·20 T2·08 T11·15 T0의 채점 결함 먼저 해결, (c) Grounding 8건 중 실제 접근·소제목 문제 해결, (d) P2 중 증거가 강한 항목만 최소 수정, (e) 전체 재검증 및 두 AI 변경 후 확인, (f) 별도 모델·키 승인을 받아 Closed-book 검사, (g) **실제 사람 판정**과 `final` 확정.

미해결 오류가 남아 있는 지금은 **연구용 최종 확정 불가**. 정답 0건 오류라는 Claude의 결론도 '모든 정답이 완전히 증명됐다'는 뜻으로 해석해서는 안 된다.

## 7. 산출물

- `claude_69_reverification.csv`: 기존 Claude 문제 **69건 각각**에 대한 GPT 교차 판단, 참조한 턴·facts·근거.
- `additional_findings.csv`: Claude 등록부에 별도 문제로 기록되지 않은 5건.
- `independent_validation.json`: 업로드된 실제 검증기를 네트워크 차단으로 실행한 출력.
- `verification_counts.json`: 데이터셋 규모·교차 판정 집계.
- `CODEX_NEXT_ACTION.md`: Codex에 보내는 최소 수정·승인 분리 지시문.

