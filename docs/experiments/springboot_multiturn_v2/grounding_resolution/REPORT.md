# Spring Boot API Grounding 8건 해결 결과

기준: `393cc3fc21d56f4430a406056713ab7a90867779`, `feature/springboot-multiturn`. **8/8 해결, Grounding 20/20 통과, 오류 0건.** 재생성 및 API 호출 없이 실제 데이터를 수정했다. 모든 시나리오는 draft이며 사람 verdict는 비어 있다.

## 적용 결과

| 대상 | 실제 수정 |
|---|---|
| 03 T3 / 08 T2·T5·T11 (4건) | 실제 YAML mapping의 부모→자식→scalar leaf 전체 경로를 exact dotted identifier와 비교. entity·원문·질문·정답 유지. |
| 06 T0·T4 (2건) | server 문서를 T0, precedence 문서를 T4에 첨부. 19개 턴을 재배치해 모든 질문·정답을 그대로 유지. port 설정명을 doc fact로 추가. |
| 11 T7 | 이미 사용한 repository 절 대신 미사용 Envers 절의 revision repository 선언을 묻도록 국소 교체. |
| 18 T15 | module/mapper 요구는 유지. 재사용한 머리말 lifecycle 요구를 미사용 Jackson 2 절의 namespace/customizer 요구로 교체. |

원래 검증기는 통과했지만 프롬프트의 엄격한 ## 기준에 충돌하던 **03 T14, 15 T14도 함께 수정**했다. 각각 미사용 JSON-B / Kotlin Serialization 절의 직접 근거로 교체했다. 따라서 기존 검증기의 ##/### 기준과 프롬프트의 ## 기준을 둘 다 만족한다. 주제 변경 4건의 질문·정답·측정 목표와 정확한 원문 파일 위치는 [TOPIC_CHANGES.md](TOPIC_CHANGES.md)에 기록했다.

## 06 대화 보존

새 턴 번호 순서에 대응하는 원래 번호는 다음과 같다.

```text
새:  0  1  2  3  4  5  6  7  8  9 10 11 12 13 14 15 16 17 18
원:  0  1  2  3  4  7  5  6  8 11  9 13 10 12 15 14 16 17 18
```

- 모든 19개 question/standalone_question/answer/asks/changes는 원래 값 그대로다. 번호 변경에 맞춰 depends_on, user_turn 인용, source_turn, affects를 전부 재매핑하고 fill_derived로 거리를 다시 계산했다.
- 기존 mutable 설정 도입/직후 followup을 새 T6/T7로 함께 이동했다. 두 update는 T4/T9로, 해당 사용자 상태를 사용하는 synthesis는 T11/T18로 대응한다. 사용자 값이나 갱신의 의미는 변하지 않았다.
- 원래 T15의 server customizer 질문은 새 T14의 same_doc_new_topic(source T0)이 됐다. T0/T4는 머리말 Network settings, T14는 미사용 ## Programmatic Customization을 인용한다.
- 첨부 턴은 앞 구간(0..5) 0/1/3/4, 중간(6..11) 6/8, 뒤(12..18) 12/13이다. bundle 14페이지를 각 1회 첨부하며 미래 문서 사용은 없다. 마지막 3턴에는 거리 6 이상 recall(T16)과 synthesis(T18)가 있다.
- 06은 new 7, followup 2, recall 3, update 2, synthesis 2, same_doc_new_topic 3으로 모든 최소 개수 조건을 만족한다. new 1개가 same_doc으로 바뀌었으므로 원래 유형 분포/거리와 완전히 같다고 기술하면 안 된다. 이 배치 변화는 사람 검수 대상으로 남겼다.

## 결정적 YAML 증명과 FastAPI 호환

`src/multiturn/yaml_grounding.py`는 완전히 닫힌 yaml/yml 코드 fence만 SafeLoader node로 읽는다. 실제 string mapping key를 순서대로 이어 scalar leaf에서 얻은 전체 경로만 인정한다. key의 case·하이픈·모든 경로 요소를 그대로 비교하며 부분 문자열, suffix/prefix, 다른 branch, 값/주석/문자열 본문, 서로 다른 fence/문서 조합을 인정하지 않는다. quoted dotted mapping key는 정확한 flattening으로 처리한다. alias/anchor/merge/tag/중복 key·flattened path/복잡 key/sequence/잘못된 YAML은 해당 block 전체를 인정하지 않는 방식이다.

기존 literal/normalized 근거 검사는 유지하고, 실패한 entity만 **해당 턴에서 접근 가능한 문서들**의 구조적 증명으로 보완한다. 사용자 질문을 YAML로 해석하거나 미래 문서/전체 코퍼스를 검색하지 않는다. 네 건의 전체 YAML 블록, 정확한 경로/leaf line, 원문 SHA-256은 [yaml_witnesses.json](yaml_witnesses.json)에 보존했다. PyYAML 실제 실행 버전은 6.0.3이고 의존성을 requirements.txt에 명시했다.

FastAPI 실제 v2 20개를 종전 validator 원본과 새 코드로 비교해 오류 목록이 전부 동일함을 확인했다(`fastapi_parity.json`). 이전 수정 round의 테스트는 해당 Git 시점 JSON과 validator로 고정하여 역사적 8건을 정확히 재현한다. 현재 API 후보는 별도 테스트가 실제 20개 파일과 새 validator를 직접 검사한다. 기존 오류를 삭제/필터링하거나 기대값을 무조건 0으로 바꾸지 않았다.

## 최종 검증

| 항목 | 결과 |
|---|---|
| 규모 | 20 시나리오 / 382턴 / **859 facts / setup 102 / main 757** |
| fact 변화 | 854→859: 06 T0/T4 port doc fact +2, 18 T15 customizer 분리 +1, 03/15 T14 신규 절의 독립 fact 각 +1. setup 불변 |
| schema / grounding | 20/20, 각 오류 0 |
| 첨부 | 중복·누락·bundle 밖·미래 인용 0 |
| same_doc | 41턴 모두 원래 검사 및 엄격한 ## 진단 통과, 충돌 0 |
| source/setup/fact_meta | doc의 page 누락 0, user의 user 인용 누락 0, setup 현재 사용자 근거 위반 0, 최대 3 facts 유지 |
| 인용/대안 | 모든 실제 인용 전체를 공백만 정규화해 확인, 불일치 0. 기존 2개 문서 기반 대안 유지 |
| 누출 | 기존 entity 검사 및 추가 정답 기술토큰 검사 382턴 모두 0. 주제 변경 4건은 Q/SQ/A/근거 직접 대조; 의미 판단 최종 승인은 사람 검수 |
| 의존/업데이트 | chain·covers·source_turn·affects·recall 거리·user 비율·최종 recall/synthesis 검사 통과 |
| 전체 회귀 | **492 tests**, 실패 0, 오류 0, skip 1 (Independent dataset not yet created) |

새 회귀는 정확한 YAML 경로의 양/음성, alias/duplicate/유사 이름, 미래 YAML 문서 거부, 실제 FastAPI parity, 06 상태 및 질문·정답 보존, 모든 bundle/구간/말미 recall, ## 충돌, 기존 per_fact/split_grade 호환을 검사한다. 전체 테스트는 socket 연결을 차단하고 HF/Transformers offline으로 실행했다. 테스트 로그의 Replay/provider/Closed-book 표시는 기존 mock fixture이며 실제 실행이 아니다. `tests_first*`는 491개 통과한 중간 run, `tests*`는 미래 YAML 거부 통합 회귀까지 포함한 최종 492개 run이다.

## 보존 및 검수 범위

- 원본 API 로그 **264개** SHA-256 일치. 기존 FastAPI/Codex 후보/OpenWiki/생성·수정·검수·감사 기록 보호 파일 **500개** 기준 커밋과 바이트 차이 0. 생성 메타데이터도 그대로다.
- 기존 API 후보 20 JSON은 `baseline_data/`에 기준 커밋 바이트 그대로 백업하고 hash를 기록했다. 현재 데이터와 섞어 로딩하지 않는다. 변경 전후 전체 턴은 `changes.json`, 원래 8건의 전후 오류는 `resolved_cases.json`이다.
- **재생성 없음 / API 호출 0 / API 토큰 0 / 추가 API 비용 0**. 키 조회·교체, Closed-book, Judge, Replay, main 병합, push를 하지 않았다.
- 사람 확인 대상: 06의 재배치된 대화 전체 및 주제 변경 4문항. 네 주제 턴을 direct/transitive depends_on으로 사용하는 후속 턴은 없고, 이후 턴 전체도 재검증했다. `human_review_scope.json` 및 382턴 `human_review.html`을 제공한다. verdict는 전부 비어 있다.
- 이번 목표인 Grounding 8건은 모두 해결했다. 이전 round의 부분 점수/혼합 출처 등 연구 설계 항목을 자동 승인한 것은 아니며, 최종 평가셋 확정 전 사람 검수는 남는다.

재현 명령(네트워크 불필요):

```sh
/Users/jeonkangmu/Desktop/token_lab/.venv/bin/python scripts/resolve_springboot_api_grounding.py
/Users/jeonkangmu/Desktop/token_lab/.venv/bin/python scripts/resolve_springboot_api_grounding.py --apply
/Users/jeonkangmu/Desktop/token_lab/.venv/bin/python scripts/check_springboot_grounding_resolution.py
```

실제 적용 전 초안 dry-run에서 마지막 3턴의 원거리 recall 조건과 Kotlin 인용의 will/is 불일치를 검출했다. 해당 초안은 저장하지 않았고, 현재 배치/정확한 원문으로 수정한 후에만 적용했다. 오류를 제외하거나 검증 조건을 바꾸지 않았다.

현재 보고서가 포함된 로컬 커밋 SHA는 `git log -1 --format=%H -- docs/experiments/springboot_multiturn_v2/grounding_resolution/REPORT.md`로 확인한다.
