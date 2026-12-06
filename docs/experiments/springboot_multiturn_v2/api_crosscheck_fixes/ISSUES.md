# 전체 74개 항목 처리표

사람 판정은 모두 미입력. 자세한 전후 전체 턴/원문 위치: [issue_resolutions.json](issue_resolutions.json).

| ID | 시나리오 / 턴 | 상태 | 판정 이유 |
|---|---|---|---|
| CL-001 | sb_api_v3_01 T0 | 사람 판단 필요 | 동시에 제시된 질문들이 하나의 구현 작업에 속하는지와 한 턴 한 주제 기준의 강도를 사람이 결정해야 함. 현재 질문/정답/asks 및 각 문서의 실제 인용을 보존; 분할/질문 삭제로 382턴이나 목표를 바꾸지 않음. |
| CL-002 | sb_api_v3_01 T3 | 수정 완료 | port 속성명과 우선순위를 독립 doc fact로 분리. 두 원문의 인용을 각각 해당 사실에 연결. |
| CL-003 | sb_api_v3_01 T4 | 사람 판단 필요 | 이전 값이 negation/confusable 대비와 entities에 남는다. key_entity를 삭제하면 overlap 분모/목표가 변하므로 자동 삭제하지 않음. stale 상태값과 대비 식별자를 구분하는 사람 판단 필요. |
| CL-004 | sb_api_v3_01 T8 | 사람 판단 필요 | 동시에 제시된 질문들이 하나의 구현 작업에 속하는지와 한 턴 한 주제 기준의 강도를 사람이 결정해야 함. 현재 질문/정답/asks 및 각 문서의 실제 인용을 보존; 분할/질문 삭제로 382턴이나 목표를 바꾸지 않음. |
| CL-005 | sb_api_v3_01 T15 | 사람 판단 필요 | 속성 enablement와 media/title 예시를 분리했다. 남은 3슬롯에서 media와 title 각각의 부분 점수까지 분리할 수 없어 이 부분은 사람 판단. |
| CL-006 | sb_api_v3_01 T17 | 사람 판단 필요 | 이전 Q/A에 말로 합의된 사실과 당시 첨부 원문에만 있던 예시가 섞인다. 답의 원문 사실은 존재하지만 recall 전제/측정 정의를 확정해야 하므로 질문을 조용히 바꾸지 않음. |
| CL-007 | sb_api_v3_02 T3 | 사람 판단 필요 | 동시에 제시된 질문들이 하나의 구현 작업에 속하는지와 한 턴 한 주제 기준의 강도를 사람이 결정해야 함. 현재 질문/정답/asks 및 각 문서의 실제 인용을 보존; 분할/질문 삭제로 382턴이나 목표를 바꾸지 않음. |
| CL-008 | sb_api_v3_02 T14 | 수정 완료 | group 멤버와 활성화 결과를 독립 fact로 분리. 원문은 두 문장을 모두 직접 제공한다. |
| CL-009 | sb_api_v3_02 T15 | 사람 판단 필요 | 동시에 제시된 질문들이 하나의 구현 작업에 속하는지와 한 턴 한 주제 기준의 강도를 사람이 결정해야 함. 현재 질문/정답/asks 및 각 문서의 실제 인용을 보존; 분할/질문 삭제로 382턴이나 목표를 바꾸지 않음. |
| CL-010 | sb_api_v3_02 T16 | 사람 판단 필요 | 반복 recall이 같은 사용자 사실을 여러 번 가중한다. 이는 문서 오류가 아닌 반복 측정 설계 문제이며 다른 사실로 교체하면 난이도/목표가 변한다. |
| CL-011 | sb_api_v3_03 T3 | 미해결 | YAML parent-to-leaf 경로는 설정 의미를 지지하나 고정 OpenWiki에는 full dotted entity가 연속 문자열로 없다. 핵심 entity 삭제·leaf 축약·위키/검증기 변경은 하지 않음. 문자열 규칙 미충족 상태로 보존. |
| CL-012 | sb_api_v3_03 T14 | 사람 판단 필요 | 생성 프롬프트는 다른 ##를 요구하지만 기존 section_of는 ##/###를 구분한다. 고정 검증기 통과와 프롬프트 ## 위반 가능성을 별도로 보고; 규칙·질문을 변경하지 않음. strict_h2_cases.json 참조. |
| CL-013 | sb_api_v3_03 T0 | 사람 판단 필요 | 질문에 주어진 값의 setup 재진술로 main에서는 제외되지만 해당 값을 다시 묻지 않는 보조 setup_accuracy의 적합성 판단이 필요. 기존 setup 규칙이 재질문을 필수로 명시하지 않아 자동 삭제하지 않음. |
| CL-014 | sb_api_v3_03 T1 | 사람 판단 필요 | 질문에 주어진 값의 setup 재진술로 main에서는 제외되지만 해당 값을 다시 묻지 않는 보조 setup_accuracy의 적합성 판단이 필요. 기존 setup 규칙이 재질문을 필수로 명시하지 않아 자동 삭제하지 않음. |
| CL-015 | sb_api_v3_03 T9 | 확인 결과 수정 불필요 | 질문은 formatter-registration hook을 명시한다. addFormatters 대신 일반 bean 등록은 hook 질문에 대한 대체 정답이 아님. 별개의 T0 대안을 기계적으로 복사하지 않음. |
| CL-016 | sb_api_v3_03 T11 | 확인 결과 수정 불필요 | 현재 F1은 spring.mvc.format.date 속성명만 채점하고 임의 pattern 문법을 추가 fact로 채점하지 않는다. 인용의 format namespace 및 DateTimeFormatter 표를 대조; 현재 범위 유지. |
| CL-017 | sb_api_v3_04 T3 | 사람 판단 필요 | generic entity의 overlap 분모 기여를 어떻게 해석할지 연구 설계 판단. core entity 삭제로 검증 통과율/분모를 바꾸지 않음. |
| CL-018 | sb_api_v3_04 T5 | 사람 판단 필요 | generic entity의 overlap 분모 기여를 어떻게 해석할지 연구 설계 판단. core entity 삭제로 검증 통과율/분모를 바꾸지 않음. |
| CL-019 | sb_api_v3_04 T9 | 사람 판단 필요 | 이전 값이 negation/confusable 대비와 entities에 남는다. key_entity를 삭제하면 overlap 분모/목표가 변하므로 자동 삭제하지 않음. stale 상태값과 대비 식별자를 구분하는 사람 판단 필요. |
| CL-020 | sb_api_v3_04 T17 | 사람 판단 필요 | 이전 Q/A에 말로 합의된 사실과 당시 첨부 원문에만 있던 예시가 섞인다. 답의 원문 사실은 존재하지만 recall 전제/측정 정의를 확정해야 하므로 질문을 조용히 바꾸지 않음. |
| CL-021 | sb_api_v3_05 T0 | 사람 판단 필요 | 동시에 제시된 질문들이 하나의 구현 작업에 속하는지와 한 턴 한 주제 기준의 강도를 사람이 결정해야 함. 현재 질문/정답/asks 및 각 문서의 실제 인용을 보존; 분할/질문 삭제로 382턴이나 목표를 바꾸지 않음. |
| CL-022 | sb_api_v3_06 T0 | 미해결 | server.port 근거 페이지가 T15에 처음 첨부되어 해당 시점에 접근 불가. T0 이미 2페이지/각3분할 첨부 커버리지 제약 때문에 단순 이동은 다른 규칙을 깨뜨림. 기존 api_corrections/rejected_scope_candidate.json의 실패도 재확인. 주제/첨부/턴 설계 승인 필요. |
| CL-023 | sb_api_v3_06 T4 | 미해결 | server.port 근거 페이지가 T15에 처음 첨부되어 해당 시점에 접근 불가. T0 이미 2페이지/각3분할 첨부 커버리지 제약 때문에 단순 이동은 다른 규칙을 깨뜨림. 기존 api_corrections/rejected_scope_candidate.json의 실패도 재확인. 주제/첨부/턴 설계 승인 필요. |
| CL-024 | sb_api_v3_06 T13 | 수정 완료 | 3 asks를 유지하고 마지막 fact에 실제 변경된 optional directory 전체 인자를 채점. 변경 경로의 origin은 user로 표시; setup 아님. 문서 기반 mechanism과 결합된 applied setting임을 출처별 분석의 제한으로 명시. |
| CL-025 | sb_api_v3_06 T1 | 사람 판단 필요 | 이미 3 fact 슬롯을 사용한다. 독립 부분 점수를 더 주려면 setup/다른 목표를 제거하거나 서로 다른 요구를 합쳐야 한다. 목표 보존을 우선해 구체적인 원래 asks/facts를 사람 판단 자료에 남김. |
| CL-026 | sb_api_v3_06 T8 | 사람 판단 필요 | 동시에 제시된 질문들이 하나의 구현 작업에 속하는지와 한 턴 한 주제 기준의 강도를 사람이 결정해야 함. 현재 질문/정답/asks 및 각 문서의 실제 인용을 보존; 분할/질문 삭제로 382턴이나 목표를 바꾸지 않음. |
| CL-027 | sb_api_v3_07 T3 | 사람 판단 필요 | 동시에 제시된 질문들이 하나의 구현 작업에 속하는지와 한 턴 한 주제 기준의 강도를 사람이 결정해야 함. 현재 질문/정답/asks 및 각 문서의 실제 인용을 보존; 분할/질문 삭제로 382턴이나 목표를 바꾸지 않음. |
| CL-028 | sb_api_v3_08 T2 | 미해결 | YAML parent-to-leaf 경로는 설정 의미를 지지하나 고정 OpenWiki에는 full dotted entity가 연속 문자열로 없다. 핵심 entity 삭제·leaf 축약·위키/검증기 변경은 하지 않음. 문자열 규칙 미충족 상태로 보존. |
| CL-029 | sb_api_v3_08 T5 | 미해결 | YAML parent-to-leaf 경로는 설정 의미를 지지하나 고정 OpenWiki에는 full dotted entity가 연속 문자열로 없다. 핵심 entity 삭제·leaf 축약·위키/검증기 변경은 하지 않음. 문자열 규칙 미충족 상태로 보존. |
| CL-030 | sb_api_v3_08 T11 | 미해결 | YAML parent-to-leaf 경로는 설정 의미를 지지하나 고정 OpenWiki에는 full dotted entity가 연속 문자열로 없다. 핵심 entity 삭제·leaf 축약·위키/검증기 변경은 하지 않음. 문자열 규칙 미충족 상태로 보존. |
| CL-031 | sb_api_v3_08 T0 | 수정 완료 | T0는 특정 hook을 강제하지 않아 자동 Converter/Formatter bean 등록 대안을 문서 두 문장으로 인정. T13은 명시적으로 configurer method를 물으므로 그 턴에 대안을 복사하지 않음. |
| CL-032 | sb_api_v3_08 T1 | 사람 판단 필요 | 동시에 제시된 질문들이 하나의 구현 작업에 속하는지와 한 턴 한 주제 기준의 강도를 사람이 결정해야 함. 현재 질문/정답/asks 및 각 문서의 실제 인용을 보존; 분할/질문 삭제로 382턴이나 목표를 바꾸지 않음. |
| CL-033 | sb_api_v3_08 T5 | 사람 판단 필요 | 동시에 제시된 질문들이 하나의 구현 작업에 속하는지와 한 턴 한 주제 기준의 강도를 사람이 결정해야 함. 현재 질문/정답/asks 및 각 문서의 실제 인용을 보존; 분할/질문 삭제로 382턴이나 목표를 바꾸지 않음. |
| CL-034 | sb_api_v3_08 T16 | 수정 완료 | jar 패키징 회상을 user non-setup으로 분리하고 war/jar 동작 및 servlet 동작은 doc fact로 보존. 전체 user 비율 규칙 재검증. |
| CL-035 | sb_api_v3_09 T11 | 수정 완료 | activation 속성명과 profile-specific 문서 제한을 별도 fact로 분리. |
| CL-036 | sb_api_v3_09 T16 | 확인 결과 수정 불필요 | 단일 constructor 예제에 @Autowired가 없고 다중 constructor 선택 설명이 있다. 예제+대조 추론으로 기존 답변의 의미를 지지하므로 수정 불필요. 직접 선언문만 허용하는 강화 정책은 별도 연구 설계 판단. |
| CL-037 | sb_api_v3_10 T0 | 수정 완료 | customizer mechanism과 예시 port 5432를 별도로 채점. mechanism 설명 문장과 기존 코드 인용을 직접 대조. |
| CL-038 | sb_api_v3_10 T1 | 사람 판단 필요 | 이미 3 fact 슬롯을 사용한다. 독립 부분 점수를 더 주려면 setup/다른 목표를 제거하거나 서로 다른 요구를 합쳐야 한다. 목표 보존을 우선해 구체적인 원래 asks/facts를 사람 판단 자료에 남김. |
| CL-039 | sb_api_v3_10 T5 | 수정 완료 | max-rows 속성과 예시 500을 별도로 채점. 속성 근거는 전체 YAML parent-to-leaf 블록으로 보강. |
| CL-040 | sb_api_v3_11 T7 | 미해결 | T2가 이미 repository 소제목을 인용해 T7의 다른 메서드라도 같은 소제목이다. 다른 내용 인용으로 현재 답을 지지할 수 없으며 turn_type/주제/배치를 바꿀 승인 필요. |
| CL-041 | sb_api_v3_11 T0 | 사람 판단 필요 | transaction isolation은 rollback 격리와 DB isolation level로 다르게 읽힐 수 있다. 기대 답은 rollback이나 질문을 재정의해야 하므로 승인 전 보존. |
| CL-042 | sb_api_v3_12 T11 | 수정 완료 | 원래 marker가 실제 등장한 T1을 direct depends_on에 추가하고 그 사용자 발화를 인용. T10 의존 유지, recall_distance를 기존 fill_derived로 재계산. |
| CL-043 | sb_api_v3_13 T3 | 사람 판단 필요 | 동시에 제시된 질문들이 하나의 구현 작업에 속하는지와 한 턴 한 주제 기준의 강도를 사람이 결정해야 함. 현재 질문/정답/asks 및 각 문서의 실제 인용을 보존; 분할/질문 삭제로 382턴이나 목표를 바꾸지 않음. |
| CL-044 | sb_api_v3_13 T11 | 수정 완료 | group 활성화 속성명과 선언 위치 제약을 독립 doc fact로 분리. |
| CL-045 | sb_api_v3_13 T13 | 사람 판단 필요 | 이미 3 fact 슬롯을 사용한다. 독립 부분 점수를 더 주려면 setup/다른 목표를 제거하거나 서로 다른 요구를 합쳐야 한다. 목표 보존을 우선해 구체적인 원래 asks/facts를 사람 판단 자료에 남김. |
| CL-046 | sb_api_v3_14 T5 | 사람 판단 필요 | 동시에 제시된 질문들이 하나의 구현 작업에 속하는지와 한 턴 한 주제 기준의 강도를 사람이 결정해야 함. 현재 질문/정답/asks 및 각 문서의 실제 인용을 보존; 분할/질문 삭제로 382턴이나 목표를 바꾸지 않음. |
| CL-047 | sb_api_v3_15 T14 | 사람 판단 필요 | 생성 프롬프트는 다른 ##를 요구하지만 기존 section_of는 ##/###를 구분한다. 고정 검증기 통과와 프롬프트 ## 위반 가능성을 별도로 보고; 규칙·질문을 변경하지 않음. strict_h2_cases.json 참조. |
| CL-048 | sb_api_v3_15 T3 | 사람 판단 필요 | alias 선언과 HttpMessageConverter의 기능을 구분한 추론은 기술적으로 타당할 수 있으나 원문이 alias만으로 converter를 제공하지 않는다고 직접 부정하지 않는다. 현재 질문/답을 축소하지 않고 semantic sufficiency 사람 검수로 남김. |
| CL-049 | sb_api_v3_15 T18 | 사람 판단 필요 | 이전 Q/A에 말로 합의된 사실과 당시 첨부 원문에만 있던 예시가 섞인다. 답의 원문 사실은 존재하지만 recall 전제/측정 정의를 확정해야 하므로 질문을 조용히 바꾸지 않음. |
| CL-050 | sb_api_v3_16 T5 | 사람 판단 필요 | 동시에 제시된 질문들이 하나의 구현 작업에 속하는지와 한 턴 한 주제 기준의 강도를 사람이 결정해야 함. 현재 질문/정답/asks 및 각 문서의 실제 인용을 보존; 분할/질문 삭제로 382턴이나 목표를 바꾸지 않음. |
| CL-051 | sb_api_v3_16 T11 | 사람 판단 필요 | 이전 값이 negation/confusable 대비와 entities에 남는다. key_entity를 삭제하면 overlap 분모/목표가 변하므로 자동 삭제하지 않음. stale 상태값과 대비 식별자를 구분하는 사람 판단 필요. |
| CL-052 | sb_api_v3_16 T13 | 사람 판단 필요 | 이전 Q/A에 말로 합의된 사실과 당시 첨부 원문에만 있던 예시가 섞인다. 답의 원문 사실은 존재하지만 recall 전제/측정 정의를 확정해야 하므로 질문을 조용히 바꾸지 않음. |
| CL-053 | sb_api_v3_17 T14 | 수정 완료 | 원래 질문에 없던 SameSite 기술 단서를 standalone_question에서 제거. 원래 질문·정답·fact·entity를 변경하지 않음. |
| CL-054 | sb_api_v3_18 T15 | 미해결 | T15의 Jackson 2 모듈/mapper는 해당 절에 있지만 lifecycle(4.x 제거/이행 지원)은 T0가 사용한 머리말에만 있다. lifecycle 사실 삭제는 목표 축소이므로 하지 않음. |
| CL-055 | sb_api_v3_18 T1 | 수정 완료 | JSON 비교 코드(annotation/tester/assertion)와 fixture 위치를 별도 doc fact로 채점. |
| CL-056 | sb_api_v3_18 T7 | 수정 완료 | spring.gson.* namespace와 GsonBuilderCustomizer를 각각 독립 채점. |
| CL-057 | sb_api_v3_18 T18 | 사람 판단 필요 | 이전 값이 negation/confusable 대비와 entities에 남는다. key_entity를 삭제하면 overlap 분모/목표가 변하므로 자동 삭제하지 않음. stale 상태값과 대비 식별자를 구분하는 사람 판단 필요. |
| CL-058 | sb_api_v3_18 T19 | 사람 판단 필요 | 이미 3 fact 슬롯을 사용한다. 독립 부분 점수를 더 주려면 setup/다른 목표를 제거하거나 서로 다른 요구를 합쳐야 한다. 목표 보존을 우선해 구체적인 원래 asks/facts를 사람 판단 자료에 남김. |
| CL-059 | sb_api_v3_19 T2 | 확인 결과 수정 불필요 | package declaration 제거는 default package와 같은 상태를 지칭하는 맥락 확장이다. SQ는 왜 모든 jar classes를 스캔하는지라는 정답 이유를 주지 않는다. ChatGPT 반박을 원문과 대조하여 누출로 확정하지 않음. |
| CL-060 | sb_api_v3_19 T4 | 수정 완료 | routing @RequestMapping과 rendering @RestController를 독립 채점. 원래 질문의 remind 표현은 별도 premise 검토 대상으로 남김. |
| CL-061 | sb_api_v3_19 T5 | 확인 결과 수정 불필요 | JdbcTemplate 자동 구성과 단일 constructor 주입 예제가 실제 문서에 있다. 동일한 주입 예제 안의 설명으로 읽을 수 있어 현재 사실 유지. 예제/대조 추론이라는 한계는 사람 검수에 표시. |
| CL-062 | sb_api_v3_20 T2 | 수정 완료 | 질문의 setting to put there는 T1의 외부 설정을 지시한다. max-rows doc fact를 추가하고 기존 config-files 인용을 그 fact에 이동. 사용자 643 setup에 무관한 문서 인용을 붙이지 않으며 T0 JDBC/T1 외부 설정 의존을 그대로 유지. |
| CL-063 | sb_api_v3_20 T3 | 사람 판단 필요 | 동시에 제시된 질문들이 하나의 구현 작업에 속하는지와 한 턴 한 주제 기준의 강도를 사람이 결정해야 함. 현재 질문/정답/asks 및 각 문서의 실제 인용을 보존; 분할/질문 삭제로 382턴이나 목표를 바꾸지 않음. |
| CL-064 | sb_api_v3_20 T19 | 사람 판단 필요 | 이전 Q/A에 말로 합의된 사실과 당시 첨부 원문에만 있던 예시가 섞인다. 답의 원문 사실은 존재하지만 recall 전제/측정 정의를 확정해야 하므로 질문을 조용히 바꾸지 않음. |
| CL-065 | ALL T— | 사람 판단 필요 | generic entity의 overlap 분모 기여를 어떻게 해석할지 연구 설계 판단. core entity 삭제로 검증 통과율/분모를 바꾸지 않음. |
| CL-066 | ALL T— | 사람 판단 필요 | 예시·설정 사실의 재노출/반복 측정은 독립성 및 가중치 문제. 데이터 삭제/재질문은 현재 범위를 벗어나므로 사실 계보를 사람이 검토. |
| CL-067 | ALL T— | 사람 판단 필요 | 생성 프롬프트는 다른 ##를 요구하지만 기존 section_of는 ##/###를 구분한다. 고정 검증기 통과와 프롬프트 ## 위반 가능성을 별도로 보고; 규칙·질문을 변경하지 않음. strict_h2_cases.json 참조. |
| CL-068 | ALL T— | 사람 판단 필요 | 4 YAML occurrence(CL-011/028/029/030)의 공통 정책 항목. occurrence 수에 다시 더하지 않는다. 문서 사실의 의미와 literal entity 검증의 차이를 분리. |
| CL-069 | ALL T— | 사람 판단 필요 | 임의 사용자 값 기억은 기술 일반화와 별개의 의도된 메모리 하위 과제일 수 있다. 별도 지표/ablation 설계를 승인받아야 하며 자동 삭제하지 않음. |
| EX-001 | sb_api_v3_08 T11 | 수정 완료 | header 값을 재진술한 setup 슬롯을 header 속성 doc fact로 교체하고, 기존 fallback 회상을 그 값이 적용된 default assignment로 명시. header/default/resolver는 별도 3 fact이며 서로 다른 설정 속성을 합치지 않음. fallback은 사용자 값+문서 문법의 단일 applied setting으로 user non-setup; 출처 분석 한계는 표시. |
| EX-002 | sb_api_v3_15 T0 | 수정 완료 | 동일 path version mapping과 header/default 두 설정 속성을 세 개 doc fact로 독립 채점. 값은 이미 현재 질문에 주어지므로 setup 재진술 슬롯을 doc 슬롯으로 전환. setup -1, fact +1; 설정명을 임의 결합하지 않음. |
| EX-003 | sb_api_v3_05 T3 | 수정 완료 | 현재 질문에 이미 주어진 prefix setup 재진술 슬롯을 @ConfigurationProperties 문서 지식 채점으로 교체. 기존 record 등록/constructor와 null-security 사실은 그대로 유지. 질문 목표를 삭제하거나 서로 다른 속성을 합치지 않으며 보조 setup 분모만 1 감소. |
| EX-004 | sb_api_v3_14 T18 | 사람 판단 필요 | 14 T18 user recall fact가 import 문법 doc 지식과 결합. setup이 아니므로 main에서 제외되지는 않지만 출처별 분석/부분점수 문제는 남음; 3슬롯에서 임의 결합/목표 삭제하지 않음. |
| EX-005 | sb_api_v3_19 T13 | 사람 판단 필요 | 19 T13 user recall fact에 profile 활성화 문법이 결합. main 채점 제외는 아니나 doc/user 구분과 부분 채점 설계 판단이 필요. |
