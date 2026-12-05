# 검토 범위와 한계

## 1. 실제 검수 수량

| 대상 | 전체 | 검수함 | NOT_VERIFIED |
|---|---|---|---|
| 시나리오 | 20 | 20 | 0 |
| 턴 | 382 | 382 | 0 |
| key_facts | 841 | 841 | 0 |
| setup facts | 105 | 105 | 0 |
| 근거 인용(evidence) | 전체 | 전체(문자열) | 0 |
| accept_alternatives | 1 | 1 | 0 |
| same_doc_new_topic | 40 | 40 (## 및 ##/### 두 기준) | 0 |
| update | 40 | 40 (changes·affects·이후 턴의 값 사용) | 0 |

판정 분포(턴): PASS 319 / FIX 22 / REVIEW 41 / EXCLUDE_RECOMMENDED 0 / NOT_VERIFIED 0.

## 2. 문자열 검사 (자동, 전수)

`scripts/autocheck.py`(원래 검증 함수 import, 네트워크 차단, 원본 읽기 전용)로 382턴·841 fact 에 대해:

- 공식 `validate_scenario_v2` / `check_grounding_v2` 결과 재현(schema 0, grounding 8)
- 모든 evidence 인용문의 원문 존재(공백 접기 후 글자 일치)와 소제목(`section_of`)
- key_entities: 원문 리터럴 존재 / 정규화 매칭 / dotted 표기인 경우 YAML·properties 코드 블록에서 재구성한 설정 경로 집합 포함 여부
- standalone 누출: 공식 `leak_entities` + 확장 토큰 검사(백틱·따옴표·숫자·경로·CamelCase·dotted·@annotation 중 standalone 에만 있고 정답/fact 에 있는 것)
- setup: source=user, 같은 턴 사용자 인용, fact 문장의 문서 식별자 혼입 정규식 검사
- 출처 혼합(doc fact 에 사용자 인용, user fact 에 문서 인용)
- update 이전 값이 이후 턴의 정답·fact·key_entities 에 남는지, affects 누락 여부
- same_doc 소제목을 `##/###`(검증기)와 `##`(프롬프트) 두 기준으로 재계산
- TOPIC_WARN, `suspect_reasons`, 물음표 수, user 비율, 유형 분포, 페이지 사용 빈도, 주제 반복, 범용 key_entities
- 생성 메타데이터: prompt/bundles SHA-256, bundle 페이지·topic 일치

## 3. 의미 검수 (수동, 전수)

- 시나리오마다 처음부터 끝까지 연속 대화로 읽음. 각 턴에서 question / standalone / asks / answer / key_facts+fact_meta / evidence 인용(소제목 포함) / depends_on / update·same_doc 메타데이터를 함께 대조.
- fact 가 근거 인용으로 직접 뒷받침되는지 판단했고, 인용만으로 판단이 어려운 경우 원문 페이지를 열어 확인함. 직접 원문을 연 지점(예): web-security L37·L48, property-precedence 목록·L98, datasources L73-80, placeholders L31, mvc-auto-configuration L17·L23, conversion-service L14-27, java-bean-binding L122-126, logging-levels L31, config-files L54-79, constructor-binding L164-212, message-converters L23, static-content L48-73, api-versioning L28-38, dependency-injection L36-51, jpa-tests L23·import 문, r2dbc L43-83, jpa-and-repositories 소제목·L171-181, profiles L93-114, content-negotiation L36-52, json.md L28-170, 그리고 주요 페이지 14개의 `##/###` 소제목 목록.
- 결과는 시나리오별 중간 파일(`findings/sb_api_v3_XX.json`)에 기록한 뒤 하나로 합쳐 동결.

## 4. 동결
- 파일: `CLAUDE_INDEPENDENT_REVIEW_FROZEN.json` (읽기 전용 권한으로 저장)
- SHA-256: `a6ca31b610b7fe8ee342a2f8c52766d1203909d4455875562d985741c7a183bd`
- 동결 이전에 다른 AI·이전 자동 검수 보고서를 보지 않았음(ZIP 에 포함되지 않았고 별도 reference ZIP 도 제공되지 않음).
- 동결 이후 변경: 없음. CSV·MD 산출물은 동결 파일에서 생성. 단 하나의 동결 후 분석(06 T0/T4 '안 B' 가 1/3 구간 첨부 규칙을 깨는지)은 등록부 해당 행과 보고서에 `[동결 후 확인]` 으로 표시해 동결 판정과 구분함.

## 5. 판단 한계 (확인하지 못한 것)

1. **코퍼스 전 페이지를 줄 단위로 통독하지는 않았다.** 각 fact 는 그 fact 의 인용문과 주변 문단으로 검증했고 의심 지점만 원문 전체 맥락을 열었다. 따라서 '인용은 맞지만 같은 페이지의 다른 문장이 fact 를 제한하는' 경우를 놓쳤을 가능성이 남는다(특히 PASS 로 둔 doc fact).
2. **repo://upstream 원본(AsciiDoc·Java 원본 저장소)은 ZIP 에 없어 확인하지 못했다.** 코퍼스가 원본을 정확히 옮겼는지는 검수 범위 밖이며, 판정 기준은 고정 코퍼스 텍스트다.
3. **생성 실행 기록(request/response/checks.json)이 ZIP 에 없다.** attempts=2(04·06·19)의 재시도 사유와 1차 오류 내용은 확인할 수 없었다. 메타데이터 해시 일치와 `scenario_gen.py` 정적 검토로만 생성 규칙 일치를 판단했다.
4. **Judge·Closed-book·Replay 를 실행하지 않았다.** 그래서 'fact 결합이 실제 judge 판정을 얼마나 바꾸는가', '일반 지식으로 맞히는 문항 비율', '범용 key_entities 가 보존율을 얼마나 부풀리는가' 는 정성 판단이며 수치가 아니다.
5. **'한 턴 한 주제' 판정은 주관적이다.** 13턴을 P2 로 기록했지만 경계 사례(예: 04 T8, 12 T3, 15 T12)는 PASS 로 두었다.
6. **standalone 의미 누출**은 2건만 기록했다. 원 질문과 다른 표현으로 개념을 구체화한 사례(예: 06 T4 'environment' → 'environment variable')는 측정 목표를 바꾸지 않는다고 보고 PASS 로 두었다.
7. 외부 최신 Spring Boot 문서로 정답을 바꾸지 않았다. 외부 지식으로는 맞지만 코퍼스가 명시하지 않는 4건은 P2(grounding_scope)로만 기록했다.
8. 사람 검수 verdict 칸은 채우지 않았고, 모든 판정은 AI 판정이다.

## 6. 재현 방법
```
python3 -I scripts/autocheck.py <ZIP 해제 루트>     # 자동 검사 → auto/*.json
python3 -I scripts/samedoc.py   <ZIP 해제 루트>     # same_doc ## / ##/### 재계산
python3 -I scripts/dump.py      <루트> sb_api_v3_XX # 시나리오 판독용 덤프
python3 -I scripts/build_outputs.py <루트>          # 동결 파일 → CSV 3종
```
스크립트는 원본 JSON·코퍼스를 읽기만 한다.
