# Grounding 오류 9건: 원문 및 변경 전후

기준 API 생성 커밋 `cbd9caf7f41d71a38debe60ef03eb33ee9994552`. 8건은 미해결이며 승인 완료가 아니다. 모든 턴 번호는 0부터 센다.

## G-001: sb_api_v3_03 T3 — 미해결

- 분류: 표현 차이에 따른 검증기 한계; 형식 적합성은 미충족
- 실제 원인: 원문 YAML 계층으로 설정명 의미는 도출 가능하나 고정 검증기는 key_entity의 문자열 존재를 요구한다. 질문/정답 지식의 결여와 다른 표현 한계다.
- 처리/대안: 코퍼스·검증기·핵심 식별자를 유지하면 자동 통과 불가. YAML 경로를 entity로 평가하는 별도 정책 승인 또는 불필요한 extra entity 여부의 사람 판단 필요. 현재 full identifier 보존.
- 오류: `["sb_api_v3_03 턴 3: key_entity 'spring.mvc.contentnegotiation.parameter-name' 가 근거 페이지·사용자 발화에 없음"]`

### 실제 원문 위치 및 소제목

```json
[
  {
    "page": "web/content-negotiation.md",
    "quote": "spring:\n  mvc:\n    contentnegotiation:\n      favor-parameter: true\n      parameter-name: \"myparam\"",
    "location": {
      "doc_id": "web/content-negotiation.md",
      "line": 37
    },
    "interpretation": "Parent-to-leaf YAML supports the canonical dotted property. No contiguous dotted identifier exists in frozen corpus."
  }
]
```

### 변경 전

```json
{
  "turn": 3,
  "turn_type": "new",
  "type": "multi",
  "question": "Some clients omit Accept. Our format-selection query parameter is wirefmt. How do I enable that parameter, and would appending .json to an otherwise matching controller URL work by default?",
  "asks": [
    "Enable the chosen content-negotiation parameter",
    "Default handling of a .json suffix"
  ],
  "standalone_question": "Some clients omit Accept. Our format-selection query parameter is wirefmt. How do I enable that parameter, and would appending .json to an otherwise matching controller URL work by default?",
  "answer": "Set spring.mvc.contentnegotiation.favor-parameter=true and spring.mvc.contentnegotiation.parameter-name=wirefmt. Suffix pattern matching is disabled by default, so a .json-suffixed URL does not automatically match the unsuffixed controller mapping.",
  "key_facts": [
    "The project's format-selection parameter is wirefmt.",
    "Enable query-parameter negotiation with spring.mvc.contentnegotiation.favor-parameter and configure its name with parameter-name.",
    "Boot disables suffix pattern matching by default."
  ],
  "fact_meta": [
    {
      "source": "user",
      "accept_alternatives": [],
      "tags": [
        "setup"
      ]
    },
    {
      "source": "doc",
      "accept_alternatives": [],
      "tags": []
    },
    {
      "source": "doc",
      "accept_alternatives": [],
      "tags": [
        "negation"
      ]
    }
  ],
  "key_entities": [
    "wirefmt",
    "spring.mvc.contentnegotiation.favor-parameter",
    "spring.mvc.contentnegotiation.parameter-name",
    ".json"
  ],
  "evidence_pages": [
    "web/content-negotiation.md",
    "web/controllers-and-routing.md"
  ],
  "depends_on": [],
  "evidence": [
    {
      "quote": "Our format-selection query parameter is wirefmt.",
      "user_turn": 3,
      "fact_idx": 0
    },
    {
      "quote": "      favor-parameter: true",
      "page": "web/content-negotiation.md",
      "fact_idx": 1
    },
    {
      "quote": "      parameter-name: \"myparam\"",
      "page": "web/content-negotiation.md",
      "fact_idx": 1
    },
    {
      "quote": "Spring Boot chooses to disable suffix pattern matching by default",
      "page": "web/content-negotiation.md",
      "fact_idx": 2
    }
  ],
  "alt_evidence": [],
  "changes": null,
  "affects": null,
  "source_turn": null,
  "recall_distance": 0
}
```

### 현재

```json
{
  "turn": 3,
  "turn_type": "new",
  "type": "multi",
  "question": "Some clients omit Accept. Our format-selection query parameter is wirefmt. How do I enable that parameter, and would appending .json to an otherwise matching controller URL work by default?",
  "asks": [
    "Enable the chosen content-negotiation parameter",
    "Default handling of a .json suffix"
  ],
  "standalone_question": "Some clients omit Accept. Our format-selection query parameter is wirefmt. How do I enable that parameter, and would appending .json to an otherwise matching controller URL work by default?",
  "answer": "Set spring.mvc.contentnegotiation.favor-parameter=true and spring.mvc.contentnegotiation.parameter-name=wirefmt. Suffix pattern matching is disabled by default, so a .json-suffixed URL does not automatically match the unsuffixed controller mapping.",
  "key_facts": [
    "The project's format-selection parameter is wirefmt.",
    "Enable query-parameter negotiation with spring.mvc.contentnegotiation.favor-parameter and configure its name with parameter-name.",
    "Boot disables suffix pattern matching by default."
  ],
  "fact_meta": [
    {
      "source": "user",
      "accept_alternatives": [],
      "tags": [
        "setup"
      ]
    },
    {
      "source": "doc",
      "accept_alternatives": [],
      "tags": []
    },
    {
      "source": "doc",
      "accept_alternatives": [],
      "tags": [
        "negation"
      ]
    }
  ],
  "key_entities": [
    "wirefmt",
    "spring.mvc.contentnegotiation.favor-parameter",
    "spring.mvc.contentnegotiation.parameter-name",
    ".json"
  ],
  "evidence_pages": [
    "web/content-negotiation.md",
    "web/controllers-and-routing.md"
  ],
  "depends_on": [],
  "evidence": [
    {
      "quote": "Our format-selection query parameter is wirefmt.",
      "user_turn": 3,
      "fact_idx": 0
    },
    {
      "quote": "      favor-parameter: true",
      "page": "web/content-negotiation.md",
      "fact_idx": 1
    },
    {
      "quote": "      parameter-name: \"myparam\"",
      "page": "web/content-negotiation.md",
      "fact_idx": 1
    },
    {
      "quote": "Spring Boot chooses to disable suffix pattern matching by default",
      "page": "web/content-negotiation.md",
      "fact_idx": 2
    }
  ],
  "alt_evidence": [],
  "changes": null,
  "affects": null,
  "source_turn": null,
  "recall_distance": 0
}
```

**사람 판정: 미입력.**

## G-002: sb_api_v3_06 T0 — 미해결

- 분류: 실제 데이터셋 접근 범위 결함
- 실제 원인: server.port를 설명하는 문서는 T15에 처음 첨부된다. T0/T4가 접근 가능한 profiles/property-precedence 문서는 포트 속성명을 뒷받침하지 않는다. 설정명 채점 fact도 누락.
- 처리/대안: 관련 문서를 먼저 도입해야 한다. T0는 이미 2페이지이고 T15는 new 도입 턴이라 단순 이동은 다른 근거/첨부 규칙을 깨뜨린다. 첨부/턴 배치 재설계 허용 여부 사람 판단 필요. 미래 의존/중복/3페이지 추가는 거부.
- 오류: `["sb_api_v3_06 턴 0: key_entity 'server.port' 가 근거 페이지·사용자 발화에 없음"]`

### 실제 원문 위치 및 소제목

```json
[
  {
    "page": "web/embedded-server-customization.md",
    "quote": "Network settings: Listen port for incoming HTTP requests (`server.port`), interface address to bind to (`server.address`), and so on.",
    "location": {
      "doc_id": "web/embedded-server-customization.md",
      "line": 27
    },
    "attached_at": 15,
    "available_to_target": false
  }
]
```

### 변경 전

```json
{
  "turn": 0,
  "turn_type": "new",
  "type": "multi",
  "question": "I'm deploying our Harbor service. Our deployment profile is harbor-live and our HTTP port is 9473. What command-line arguments select those values, and does the profile argument add to or replace an active-profile value packaged with the application?",
  "asks": [
    "Command-line arguments for our profile and port",
    "Replacement versus addition of active profiles"
  ],
  "standalone_question": "Our deployment profile is harbor-live and our HTTP port is 9473. What command-line arguments select those values, and does the profile argument add to or replace an active-profile value packaged with the application?",
  "answer": "Use `--spring.profiles.active=harbor-live --server.port=9473`. The command-line active-profile value replaces the packaged active-profile value; it does not append to it.",
  "key_facts": [
    "The deployment arguments select harbor-live and port 9473.",
    "A command-line spring.profiles.active value replaces a lower-priority active-profile value."
  ],
  "fact_meta": [
    {
      "source": "user",
      "accept_alternatives": [],
      "tags": [
        "setup"
      ]
    },
    {
      "source": "doc",
      "accept_alternatives": [],
      "tags": [
        "negation"
      ]
    }
  ],
  "key_entities": [
    "harbor-live",
    "9473",
    "spring.profiles.active",
    "server.port"
  ],
  "evidence_pages": [
    "configuration/profiles.md",
    "configuration/property-precedence.md"
  ],
  "depends_on": [],
  "evidence": [
    {
      "quote": "Our deployment profile is harbor-live and our HTTP port is 9473.",
      "user_turn": 0,
      "fact_idx": 0
    },
    {
      "quote": "This means that you can specify active profiles in `application.properties` and then **replace** them by using the command line switch.",
      "page": "configuration/profiles.md",
      "fact_idx": 1
    }
  ],
  "alt_evidence": [],
  "changes": null,
  "affects": null,
  "source_turn": null,
  "recall_distance": 0
}
```

### 현재

```json
{
  "turn": 0,
  "turn_type": "new",
  "type": "multi",
  "question": "I'm deploying our Harbor service. Our deployment profile is harbor-live and our HTTP port is 9473. What command-line arguments select those values, and does the profile argument add to or replace an active-profile value packaged with the application?",
  "asks": [
    "Command-line arguments for our profile and port",
    "Replacement versus addition of active profiles"
  ],
  "standalone_question": "Our deployment profile is harbor-live and our HTTP port is 9473. What command-line arguments select those values, and does the profile argument add to or replace an active-profile value packaged with the application?",
  "answer": "Use `--spring.profiles.active=harbor-live --server.port=9473`. The command-line active-profile value replaces the packaged active-profile value; it does not append to it.",
  "key_facts": [
    "The deployment arguments select harbor-live and port 9473.",
    "A command-line spring.profiles.active value replaces a lower-priority active-profile value."
  ],
  "fact_meta": [
    {
      "source": "user",
      "accept_alternatives": [],
      "tags": [
        "setup"
      ]
    },
    {
      "source": "doc",
      "accept_alternatives": [],
      "tags": [
        "negation"
      ]
    }
  ],
  "key_entities": [
    "harbor-live",
    "9473",
    "spring.profiles.active",
    "server.port"
  ],
  "evidence_pages": [
    "configuration/profiles.md",
    "configuration/property-precedence.md"
  ],
  "depends_on": [],
  "evidence": [
    {
      "quote": "Our deployment profile is harbor-live and our HTTP port is 9473.",
      "user_turn": 0,
      "fact_idx": 0
    },
    {
      "quote": "This means that you can specify active profiles in `application.properties` and then **replace** them by using the command line switch.",
      "page": "configuration/profiles.md",
      "fact_idx": 1
    }
  ],
  "alt_evidence": [],
  "changes": null,
  "affects": null,
  "source_turn": null,
  "recall_distance": 0
}
```

**사람 판정: 미입력.**

## G-003: sb_api_v3_06 T4 — 미해결

- 분류: 실제 데이터셋 접근 범위 결함
- 실제 원인: server.port를 설명하는 문서는 T15에 처음 첨부된다. T0/T4가 접근 가능한 profiles/property-precedence 문서는 포트 속성명을 뒷받침하지 않는다. 설정명 채점 fact도 누락.
- 처리/대안: 관련 문서를 먼저 도입해야 한다. T0는 이미 2페이지이고 T15는 new 도입 턴이라 단순 이동은 다른 근거/첨부 규칙을 깨뜨린다. 첨부/턴 배치 재설계 허용 여부 사람 판단 필요. 미래 의존/중복/3페이지 추가는 거부.
- 오류: `["sb_api_v3_06 턴 4: key_entity 'server.port' 가 근거 페이지·사용자 발화에 없음"]`

### 실제 원문 위치 및 소제목

```json
[
  {
    "page": "web/embedded-server-customization.md",
    "quote": "Network settings: Listen port for incoming HTTP requests (`server.port`), interface address to bind to (`server.address`), and so on.",
    "location": {
      "doc_id": "web/embedded-server-customization.md",
      "line": 27
    },
    "attached_at": 15,
    "available_to_target": false
  }
]
```

### 변경 전

```json
{
  "turn": 4,
  "turn_type": "update",
  "type": "multi",
  "question": "Change our HTTP port from 9473 to 9587. If the environment still supplies the old port, which command-line argument enforces the revised port, and which source wins?",
  "asks": [
    "Revised port argument",
    "Command-line versus environment precedence"
  ],
  "standalone_question": "Change our HTTP port from 9473 to 9587. If an environment variable still supplies the old port, which command-line argument enforces the revised port, and which source wins?",
  "answer": "Use `--server.port=9587`. Command-line arguments override OS environment variables, so the revised port wins.",
  "key_facts": [
    "The revised HTTP port is 9587.",
    "Command-line arguments override OS environment variables."
  ],
  "fact_meta": [
    {
      "source": "user",
      "accept_alternatives": [],
      "tags": [
        "setup",
        "confusable"
      ]
    },
    {
      "source": "doc",
      "accept_alternatives": [],
      "tags": []
    }
  ],
  "key_entities": [
    "9587",
    "server.port"
  ],
  "evidence_pages": [],
  "depends_on": [
    0
  ],
  "evidence": [
    {
      "quote": "Change our HTTP port from 9473 to 9587.",
      "user_turn": 4,
      "fact_idx": 0
    },
    {
      "quote": "Later property sources can override the values defined in earlier ones.",
      "page": "configuration/property-precedence.md",
      "fact_idx": 1
    },
    {
      "quote": "5.  OS environment variables.",
      "page": "configuration/property-precedence.md",
      "fact_idx": 1
    },
    {
      "quote": "11.  Command line arguments.",
      "page": "configuration/property-precedence.md",
      "fact_idx": 1
    }
  ],
  "alt_evidence": [],
  "changes": [
    {
      "what": "HTTP port",
      "from": "9473",
      "to": "9587"
    }
  ],
  "affects": [
    13
  ],
  "source_turn": null,
  "recall_distance": 4
}
```

### 현재

```json
{
  "turn": 4,
  "turn_type": "update",
  "type": "multi",
  "question": "Change our HTTP port from 9473 to 9587. If the environment still supplies the old port, which command-line argument enforces the revised port, and which source wins?",
  "asks": [
    "Revised port argument",
    "Command-line versus environment precedence"
  ],
  "standalone_question": "Change our HTTP port from 9473 to 9587. If an environment variable still supplies the old port, which command-line argument enforces the revised port, and which source wins?",
  "answer": "Use `--server.port=9587`. Command-line arguments override OS environment variables, so the revised port wins.",
  "key_facts": [
    "The revised HTTP port is 9587.",
    "Command-line arguments override OS environment variables."
  ],
  "fact_meta": [
    {
      "source": "user",
      "accept_alternatives": [],
      "tags": [
        "setup",
        "confusable"
      ]
    },
    {
      "source": "doc",
      "accept_alternatives": [],
      "tags": []
    }
  ],
  "key_entities": [
    "9587",
    "server.port"
  ],
  "evidence_pages": [],
  "depends_on": [
    0
  ],
  "evidence": [
    {
      "quote": "Change our HTTP port from 9473 to 9587.",
      "user_turn": 4,
      "fact_idx": 0
    },
    {
      "quote": "Later property sources can override the values defined in earlier ones.",
      "page": "configuration/property-precedence.md",
      "fact_idx": 1
    },
    {
      "quote": "5.  OS environment variables.",
      "page": "configuration/property-precedence.md",
      "fact_idx": 1
    },
    {
      "quote": "11.  Command line arguments.",
      "page": "configuration/property-precedence.md",
      "fact_idx": 1
    }
  ],
  "alt_evidence": [],
  "changes": [
    {
      "what": "HTTP port",
      "from": "9473",
      "to": "9587"
    }
  ],
  "affects": [
    13
  ],
  "source_turn": null,
  "recall_distance": 4
}
```

**사람 판정: 미입력.**

## G-004: sb_api_v3_08 T2 — 미해결

- 분류: 표현 차이에 따른 검증기 한계; 형식 적합성은 미충족
- 실제 원인: 원문 YAML 계층으로 설정명 의미는 도출 가능하나 고정 검증기는 key_entity의 문자열 존재를 요구한다. 질문/정답 지식의 결여와 다른 표현 한계다.
- 처리/대안: 코퍼스·검증기·핵심 식별자를 유지하면 자동 통과 불가. YAML 경로를 entity로 평가하는 별도 정책 승인 또는 불필요한 extra entity 여부의 사람 판단 필요. 현재 full identifier 보존. 이 턴의 질문/facts는 고정 전략 동작과 Webjars 의존성을 묻고 해당 설정명은 정답의 부가 설명이므로 extra entity 제거의 타당성을 사람이 결정할 수 있으나 이번에 삭제하지 않음.
- 오류: `["sb_api_v3_08 턴 2: key_entity 'spring.web.resources.chain.strategy.fixed.version' 가 근거 페이지·사용자 발화에 없음"]`

### 실제 원문 위치 및 소제목

```json
[
  {
    "page": "web/static-content.md",
    "quote": "spring:\n  web:\n    resources:\n      chain:\n        strategy:\n          content:\n            enabled: true\n            paths: \"/**\"\n          fixed:\n            enabled: true\n            paths: \"/js/lib/\"\n            version: \"v12\"",
    "location": {
      "doc_id": "web/static-content.md",
      "line": 69
    },
    "interpretation": "Parent-to-leaf YAML supports the canonical dotted property. No contiguous dotted identifier exists in frozen corpus."
  }
]
```

### 변경 전

```json
{
  "turn": 2,
  "turn_type": "followup",
  "type": "multi",
  "question": "For the dynamically loaded modules, our fixed resource version is r37. Can the fixed strategy use that version without renaming files, and what dependency enables version-agnostic Webjars URLs?",
  "asks": [
    "Fixed version strategy without renaming module files",
    "Dependency for version-agnostic Webjars URLs"
  ],
  "standalone_question": "For dynamically loaded modules whose fixed resource version is r37, can the fixed strategy use that version without renaming files, and what dependency enables version-agnostic Webjars URLs?",
  "answer": "Yes. Set spring.web.resources.chain.strategy.fixed.version to r37 as part of an enabled fixed strategy; the strategy adds a version string to the URL without changing the filename. Add org.webjars:webjars-locator-lite for version-agnostic Webjars URLs.",
  "key_facts": [
    "The project's fixed resource version is r37.",
    "A fixed strategy adds a version string to the URL without changing the filename.",
    "Version-agnostic Webjars URLs require org.webjars:webjars-locator-lite."
  ],
  "fact_meta": [
    {
      "source": "user",
      "accept_alternatives": [],
      "tags": [
        "setup"
      ]
    },
    {
      "source": "doc",
      "accept_alternatives": [],
      "tags": [
        "negation"
      ]
    },
    {
      "source": "doc",
      "accept_alternatives": [],
      "tags": []
    }
  ],
  "key_entities": [
    "r37",
    "spring.web.resources.chain.strategy.fixed.version",
    "org.webjars:webjars-locator-lite"
  ],
  "evidence_pages": [],
  "depends_on": [
    1
  ],
  "evidence": [
    {
      "quote": "our fixed resource version is r37.",
      "user_turn": 2,
      "fact_idx": 0
    },
    {
      "quote": "A \"fixed\" strategy adds a static version string in the URL without changing the file name, as shown in the following example:",
      "page": "web/static-content.md",
      "fact_idx": 1
    },
    {
      "quote": "To use version agnostic URLs for Webjars, add the `org.webjars:webjars-locator-lite` dependency.",
      "page": "web/static-content.md",
      "fact_idx": 2
    }
  ],
  "alt_evidence": [],
  "changes": null,
  "affects": null,
  "source_turn": null,
  "recall_distance": 1
}
```

### 현재

```json
{
  "turn": 2,
  "turn_type": "followup",
  "type": "multi",
  "question": "For the dynamically loaded modules, our fixed resource version is r37. Can the fixed strategy use that version without renaming files, and what dependency enables version-agnostic Webjars URLs?",
  "asks": [
    "Fixed version strategy without renaming module files",
    "Dependency for version-agnostic Webjars URLs"
  ],
  "standalone_question": "For dynamically loaded modules whose fixed resource version is r37, can the fixed strategy use that version without renaming files, and what dependency enables version-agnostic Webjars URLs?",
  "answer": "Yes. Set spring.web.resources.chain.strategy.fixed.version to r37 as part of an enabled fixed strategy; the strategy adds a version string to the URL without changing the filename. Add org.webjars:webjars-locator-lite for version-agnostic Webjars URLs.",
  "key_facts": [
    "The project's fixed resource version is r37.",
    "A fixed strategy adds a version string to the URL without changing the filename.",
    "Version-agnostic Webjars URLs require org.webjars:webjars-locator-lite."
  ],
  "fact_meta": [
    {
      "source": "user",
      "accept_alternatives": [],
      "tags": [
        "setup"
      ]
    },
    {
      "source": "doc",
      "accept_alternatives": [],
      "tags": [
        "negation"
      ]
    },
    {
      "source": "doc",
      "accept_alternatives": [],
      "tags": []
    }
  ],
  "key_entities": [
    "r37",
    "spring.web.resources.chain.strategy.fixed.version",
    "org.webjars:webjars-locator-lite"
  ],
  "evidence_pages": [],
  "depends_on": [
    1
  ],
  "evidence": [
    {
      "quote": "our fixed resource version is r37.",
      "user_turn": 2,
      "fact_idx": 0
    },
    {
      "quote": "A \"fixed\" strategy adds a static version string in the URL without changing the file name, as shown in the following example:",
      "page": "web/static-content.md",
      "fact_idx": 1
    },
    {
      "quote": "To use version agnostic URLs for Webjars, add the `org.webjars:webjars-locator-lite` dependency.",
      "page": "web/static-content.md",
      "fact_idx": 2
    }
  ],
  "alt_evidence": [],
  "changes": null,
  "affects": null,
  "source_turn": null,
  "recall_distance": 1
}
```

**사람 판정: 미입력.**

## G-005: sb_api_v3_08 T5 — 미해결

- 분류: 표현 차이에 따른 검증기 한계; 형식 적합성은 미충족
- 실제 원인: 원문 YAML 계층으로 설정명 의미는 도출 가능하나 고정 검증기는 key_entity의 문자열 존재를 요구한다. 질문/정답 지식의 결여와 다른 표현 한계다.
- 처리/대안: 코퍼스·검증기·핵심 식별자를 유지하면 자동 통과 불가. YAML 경로를 entity로 평가하는 별도 정책 승인 또는 불필요한 extra entity 여부의 사람 판단 필요. 현재 full identifier 보존.
- 오류: `["sb_api_v3_08 턴 5: key_entity 'spring.mvc.apiversion.use.header' 가 근거 페이지·사용자 발화에 없음"]`

### 실제 원문 위치 및 소제목

```json
[
  {
    "page": "web/api-versioning.md",
    "quote": "spring:\n  mvc:\n    apiversion:\n      default: 1.0.0\n      use:\n        header: X-Version",
    "location": {
      "doc_id": "web/api-versioning.md",
      "line": 33
    },
    "interpretation": "Parent-to-leaf YAML supports the canonical dotted property. No contiguous dotted identifier exists in frozen corpus."
  }
]
```

### 변경 전

```json
{
  "turn": 5,
  "turn_type": "new",
  "type": "multi",
  "question": "For browser API requests, our version header is X-Release-Lane and our fallback version is 6.4.2. How do I configure that header-based selection with properties, and which path does the global CORS registration example cover?",
  "asks": [
    "Properties for the chosen version header and fallback",
    "Path covered by the global CORS example"
  ],
  "standalone_question": "For browser API requests whose version header is X-Release-Lane and fallback version is 6.4.2, how is header-based version selection configured with properties, and which path does the global CORS registration example cover?",
  "answer": "Set spring.mvc.apiversion.use.header=X-Release-Lane and spring.mvc.apiversion.default=6.4.2. The global CORS example registers /api/** through WebMvcConfigurer.addCorsMappings.",
  "key_facts": [
    "Use X-Release-Lane as the version header and 6.4.2 as the fallback version.",
    "The header and fallback properties are spring.mvc.apiversion.use.header and spring.mvc.apiversion.default.",
    "The global CORS example registers /api/** in addCorsMappings."
  ],
  "fact_meta": [
    {
      "source": "user",
      "accept_alternatives": [],
      "tags": [
        "setup"
      ]
    },
    {
      "source": "doc",
      "accept_alternatives": [],
      "tags": [
        "example"
      ]
    },
    {
      "source": "doc",
      "accept_alternatives": [],
      "tags": [
        "example"
      ]
    }
  ],
  "key_entities": [
    "X-Release-Lane",
    "6.4.2",
    "spring.mvc.apiversion.use.header",
    "spring.mvc.apiversion.default",
    "/api/**",
    "addCorsMappings"
  ],
  "evidence_pages": [
    "web/api-versioning.md",
    "web/cors.md"
  ],
  "depends_on": [],
  "evidence": [
    {
      "quote": "our version header is X-Release-Lane and our fallback version is 6.4.2.",
      "user_turn": 5,
      "fact_idx": 0
    },
    {
      "quote": "    apiversion:\n      default: 1.0.0\n      use:\n        header: X-Version",
      "page": "web/api-versioning.md",
      "fact_idx": 1
    },
    {
      "quote": "\t\t\tpublic void addCorsMappings(CorsRegistry registry) {",
      "page": "web/cors.md",
      "fact_idx": 2
    },
    {
      "quote": "\t\t\t\tregistry.addMapping(\"/api/**\");",
      "page": "web/cors.md",
      "fact_idx": 2
    }
  ],
  "alt_evidence": [],
  "changes": null,
  "affects": null,
  "source_turn": null,
  "recall_distance": 0
}
```

### 현재

```json
{
  "turn": 5,
  "turn_type": "new",
  "type": "multi",
  "question": "For browser API requests, our version header is X-Release-Lane and our fallback version is 6.4.2. How do I configure that header-based selection with properties, and which path does the global CORS registration example cover?",
  "asks": [
    "Properties for the chosen version header and fallback",
    "Path covered by the global CORS example"
  ],
  "standalone_question": "For browser API requests whose version header is X-Release-Lane and fallback version is 6.4.2, how is header-based version selection configured with properties, and which path does the global CORS registration example cover?",
  "answer": "Set spring.mvc.apiversion.use.header=X-Release-Lane and spring.mvc.apiversion.default=6.4.2. The global CORS example registers /api/** through WebMvcConfigurer.addCorsMappings.",
  "key_facts": [
    "Use X-Release-Lane as the version header and 6.4.2 as the fallback version.",
    "The header and fallback properties are spring.mvc.apiversion.use.header and spring.mvc.apiversion.default.",
    "The global CORS example registers /api/** in addCorsMappings."
  ],
  "fact_meta": [
    {
      "source": "user",
      "accept_alternatives": [],
      "tags": [
        "setup"
      ]
    },
    {
      "source": "doc",
      "accept_alternatives": [],
      "tags": [
        "example"
      ]
    },
    {
      "source": "doc",
      "accept_alternatives": [],
      "tags": [
        "example"
      ]
    }
  ],
  "key_entities": [
    "X-Release-Lane",
    "6.4.2",
    "spring.mvc.apiversion.use.header",
    "spring.mvc.apiversion.default",
    "/api/**",
    "addCorsMappings"
  ],
  "evidence_pages": [
    "web/api-versioning.md",
    "web/cors.md"
  ],
  "depends_on": [],
  "evidence": [
    {
      "quote": "our version header is X-Release-Lane and our fallback version is 6.4.2.",
      "user_turn": 5,
      "fact_idx": 0
    },
    {
      "quote": "    apiversion:\n      default: 1.0.0\n      use:\n        header: X-Version",
      "page": "web/api-versioning.md",
      "fact_idx": 1
    },
    {
      "quote": "\t\t\tpublic void addCorsMappings(CorsRegistry registry) {",
      "page": "web/cors.md",
      "fact_idx": 2
    },
    {
      "quote": "\t\t\t\tregistry.addMapping(\"/api/**\");",
      "page": "web/cors.md",
      "fact_idx": 2
    }
  ],
  "alt_evidence": [],
  "changes": null,
  "affects": null,
  "source_turn": null,
  "recall_distance": 0
}
```

**사람 판정: 미입력.**

## G-006: sb_api_v3_08 T11 — 미해결

- 분류: 표현 차이에 따른 검증기 한계; 형식 적합성은 미충족
- 실제 원인: 원문 YAML 계층으로 설정명 의미는 도출 가능하나 고정 검증기는 key_entity의 문자열 존재를 요구한다. 질문/정답 지식의 결여와 다른 표현 한계다.
- 처리/대안: 코퍼스·검증기·핵심 식별자를 유지하면 자동 통과 불가. YAML 경로를 entity로 평가하는 별도 정책 승인 또는 불필요한 extra entity 여부의 사람 판단 필요. 현재 full identifier 보존.
- 오류: `["sb_api_v3_08 턴 11: key_entity 'spring.mvc.apiversion.use.header' 가 근거 페이지·사용자 발화에 없음"]`

### 실제 원문 위치 및 소제목

```json
[
  {
    "page": "web/api-versioning.md",
    "quote": "spring:\n  mvc:\n    apiversion:\n      default: 1.0.0\n      use:\n        header: X-Version",
    "location": {
      "doc_id": "web/api-versioning.md",
      "line": 33
    },
    "interpretation": "Parent-to-leaf YAML supports the canonical dotted property. No contiguous dotted identifier exists in frozen corpus."
  }
]
```

### 변경 전

```json
{
  "turn": 11,
  "turn_type": "update",
  "type": "multi",
  "question": "Switch our version header from X-Release-Lane to X-Client-Epoch, keeping the fallback unchanged. What are the two property assignments now, and which resolver bean type is available if we later need more control?",
  "asks": [
    "Updated version header and unchanged fallback property assignments",
    "Resolver bean type for greater control"
  ],
  "standalone_question": "Switch the project's API version header from X-Release-Lane to X-Client-Epoch while keeping its previously chosen fallback unchanged. What are the two property assignments now, and which resolver bean type is available for more control?",
  "answer": "Set spring.mvc.apiversion.use.header=X-Client-Epoch and spring.mvc.apiversion.default=6.4.2. For more control over resolution, define an ApiVersionResolver bean.",
  "key_facts": [
    "The new version header is X-Client-Epoch.",
    "The fallback version remains 6.4.2.",
    "An ApiVersionResolver bean provides more control over version resolution."
  ],
  "fact_meta": [
    {
      "source": "user",
      "accept_alternatives": [],
      "tags": [
        "setup"
      ]
    },
    {
      "source": "user",
      "accept_alternatives": [],
      "tags": []
    },
    {
      "source": "doc",
      "accept_alternatives": [],
      "tags": []
    }
  ],
  "key_entities": [
    "X-Client-Epoch",
    "6.4.2",
    "spring.mvc.apiversion.use.header",
    "spring.mvc.apiversion.default",
    "ApiVersionResolver"
  ],
  "evidence_pages": [],
  "depends_on": [
    5
  ],
  "evidence": [
    {
      "quote": "Switch our version header from X-Release-Lane to X-Client-Epoch, keeping the fallback unchanged.",
      "user_turn": 11,
      "fact_idx": 0
    },
    {
      "quote": "our version header is X-Release-Lane and our fallback version is 6.4.2.",
      "user_turn": 5,
      "fact_idx": 1
    },
    {
      "quote": "For more complete control, you can also define `ApiVersionResolver`, `ApiVersionParser` and `ApiVersionDeprecationHandler` beans which will be injected into the auto-configured Spring MVC configuration.",
      "page": "web/api-versioning.md",
      "fact_idx": 2
    }
  ],
  "alt_evidence": [],
  "changes": [
    {
      "what": "API version header",
      "from": "X-Release-Lane",
      "to": "X-Client-Epoch"
    }
  ],
  "affects": [
    13,
    17
  ],
  "source_turn": null,
  "recall_distance": 6
}
```

### 현재

```json
{
  "turn": 11,
  "turn_type": "update",
  "type": "multi",
  "question": "Switch our version header from X-Release-Lane to X-Client-Epoch, keeping the fallback unchanged. What are the two property assignments now, and which resolver bean type is available if we later need more control?",
  "asks": [
    "Updated version header and unchanged fallback property assignments",
    "Resolver bean type for greater control"
  ],
  "standalone_question": "Switch the project's API version header from X-Release-Lane to X-Client-Epoch while keeping its previously chosen fallback unchanged. What are the two property assignments now, and which resolver bean type is available for more control?",
  "answer": "Set spring.mvc.apiversion.use.header=X-Client-Epoch and spring.mvc.apiversion.default=6.4.2. For more control over resolution, define an ApiVersionResolver bean.",
  "key_facts": [
    "The new version header is X-Client-Epoch.",
    "The fallback version remains 6.4.2.",
    "An ApiVersionResolver bean provides more control over version resolution."
  ],
  "fact_meta": [
    {
      "source": "user",
      "accept_alternatives": [],
      "tags": [
        "setup"
      ]
    },
    {
      "source": "user",
      "accept_alternatives": [],
      "tags": []
    },
    {
      "source": "doc",
      "accept_alternatives": [],
      "tags": []
    }
  ],
  "key_entities": [
    "X-Client-Epoch",
    "6.4.2",
    "spring.mvc.apiversion.use.header",
    "spring.mvc.apiversion.default",
    "ApiVersionResolver"
  ],
  "evidence_pages": [],
  "depends_on": [
    5
  ],
  "evidence": [
    {
      "quote": "Switch our version header from X-Release-Lane to X-Client-Epoch, keeping the fallback unchanged.",
      "user_turn": 11,
      "fact_idx": 0
    },
    {
      "quote": "our version header is X-Release-Lane and our fallback version is 6.4.2.",
      "user_turn": 5,
      "fact_idx": 1
    },
    {
      "quote": "For more complete control, you can also define `ApiVersionResolver`, `ApiVersionParser` and `ApiVersionDeprecationHandler` beans which will be injected into the auto-configured Spring MVC configuration.",
      "page": "web/api-versioning.md",
      "fact_idx": 2
    }
  ],
  "alt_evidence": [],
  "changes": [
    {
      "what": "API version header",
      "from": "X-Release-Lane",
      "to": "X-Client-Epoch"
    }
  ],
  "affects": [
    13,
    17
  ],
  "source_turn": null,
  "recall_distance": 6
}
```

**사람 판정: 미입력.**

## G-007: sb_api_v3_11 T7 — 미해결

- 분류: 실제 same_doc_new_topic 프로토콜 결함; 정답 사실 자체는 원문에 존재
- 실제 원인: T1은 Entity Classes이지만 중간 followup T2가 이미 Spring Data JPA Repositories의 findAllByState를 인용한다. T7의 다른 repository 메서드는 같은 소제목이므로 전체 과거 소제목 재사용 금지에 걸린다.
- 처리/대안: T2나 T7의 주제/턴 배치를 바꾸거나 turn_type 프로토콜 재설계가 필요. 기존 Q/A와 측정 조건을 보존하는 인용 교체는 없음. 상태 유지 후 사람 판단.
- 오류: `["sb_api_v3_11 턴 7: same_doc_new_topic 이 앞서 물은 소제목과 같은 부분을 묻습니다 ['Spring Data JPA Repositories']"]`

### 실제 원문 위치 및 소제목

```json
[
  {
    "page": "data/jpa-and-repositories.md",
    "target_sections": [
      "Spring Data JPA Repositories"
    ],
    "earlier_collisions": [
      {
        "turn": 2,
        "quote": "For example, a `CityRepository` interface might declare a `findAllByState(String state)` method to find all the cities in a given state.",
        "section": "Spring Data JPA Repositories"
      }
    ]
  }
]
```

### 변경 전

```json
{
  "turn": 7,
  "turn_type": "same_doc_new_topic",
  "type": "code",
  "question": "For the location repository, what is the sample method declaration that matches both name and state while ignoring case?",
  "asks": [
    "Case-insensitive name-and-state repository method"
  ],
  "standalone_question": "What is the sample location repository method declaration that matches both name and state while ignoring case?",
  "answer": "City findByNameAndStateAllIgnoringCase(String name, String state);",
  "key_facts": [
    "The sample declares City findByNameAndStateAllIgnoringCase(String name, String state)."
  ],
  "fact_meta": [
    {
      "source": "doc",
      "accept_alternatives": [],
      "tags": [
        "example"
      ]
    }
  ],
  "key_entities": [
    "City",
    "findByNameAndStateAllIgnoringCase"
  ],
  "evidence_pages": [],
  "depends_on": [
    1
  ],
  "evidence": [
    {
      "quote": "City findByNameAndStateAllIgnoringCase(String name, String state);",
      "page": "data/jpa-and-repositories.md",
      "fact_idx": 0
    }
  ],
  "alt_evidence": [],
  "changes": null,
  "affects": null,
  "source_turn": 1,
  "recall_distance": 6
}
```

### 현재

```json
{
  "turn": 7,
  "turn_type": "same_doc_new_topic",
  "type": "code",
  "question": "For the location repository, what is the sample method declaration that matches both name and state while ignoring case?",
  "asks": [
    "Case-insensitive name-and-state repository method"
  ],
  "standalone_question": "What is the sample location repository method declaration that matches both name and state while ignoring case?",
  "answer": "City findByNameAndStateAllIgnoringCase(String name, String state);",
  "key_facts": [
    "The sample declares City findByNameAndStateAllIgnoringCase(String name, String state)."
  ],
  "fact_meta": [
    {
      "source": "doc",
      "accept_alternatives": [],
      "tags": [
        "example"
      ]
    }
  ],
  "key_entities": [
    "City",
    "findByNameAndStateAllIgnoringCase"
  ],
  "evidence_pages": [],
  "depends_on": [
    1
  ],
  "evidence": [
    {
      "quote": "City findByNameAndStateAllIgnoringCase(String name, String state);",
      "page": "data/jpa-and-repositories.md",
      "fact_idx": 0
    }
  ],
  "alt_evidence": [],
  "changes": null,
  "affects": null,
  "source_turn": 1,
  "recall_distance": 6
}
```

**사람 판정: 미입력.**

## G-008: sb_api_v3_12 T6 — 수정 완료

- 분류: 실제 비정확 인용 결함; 답변 의미는 적합
- 실제 원인: 인용에서 원문 @SpringBootApplication`\-annotated의 역슬래시 1자가 누락됐다. 문장 의미는 맞지만 verbatim 근거 규칙 위반.
- 처리/대안: 원문의 literal Markdown escape를 복원했다. 질문/정답/facts/의존 관계는 동일.
- 오류: `["sb_api_v3_12 턴 6: 인용문이 testing/detecting-configuration.md 에 없음: 'If you are using an explicit `@ComponentScan` directive on y'"]`

### 실제 원문 위치 및 소제목

```json
[
  {
    "page": "testing/detecting-configuration.md",
    "quote": "If you are using an explicit `@ComponentScan` directive on your `@SpringBootApplication`\\-annotated class, be aware that those filters will be disabled.",
    "location": {
      "doc_id": "testing/detecting-configuration.md",
      "line": 25
    }
  }
]
```

### 변경 전

```json
{
  "turn": 6,
  "turn_type": "followup",
  "type": "multi",
  "question": "Without explicit configuration, where does the test search for the application class? What happens to slice filtering if that application class declares an explicit @ComponentScan?",
  "asks": [
    "Describe automatic configuration discovery",
    "Explain explicit component scanning's effect on slices"
  ],
  "standalone_question": "Without explicit configuration, where does a Spring Boot test search for its application class? What happens to slice filtering if that application class declares an explicit @ComponentScan?",
  "answer": "The search moves upward from the test's package until it finds @SpringBootApplication or @SpringBootConfiguration. An explicit @ComponentScan on the application class disables the underlying slice exclude filters, so those filters must be defined again when using slices.",
  "key_facts": [
    "Discovery searches upward from the test package for @SpringBootApplication or @SpringBootConfiguration.",
    "Explicit @ComponentScan disables the slice exclude filters; slicing requires defining them again."
  ],
  "fact_meta": [
    {
      "source": "doc",
      "accept_alternatives": [],
      "tags": []
    },
    {
      "source": "doc",
      "accept_alternatives": [],
      "tags": [
        "condition"
      ]
    }
  ],
  "key_entities": [
    "@SpringBootApplication",
    "@SpringBootConfiguration",
    "@ComponentScan"
  ],
  "evidence_pages": [],
  "depends_on": [
    5
  ],
  "evidence": [
    {
      "quote": "The search algorithm works up from the package that contains the test until it finds a class annotated with `@SpringBootApplication` or `@SpringBootConfiguration`.",
      "page": "testing/detecting-configuration.md",
      "fact_idx": 0
    },
    {
      "quote": "If you are using an explicit `@ComponentScan` directive on your `@SpringBootApplication`-annotated class, be aware that those filters will be disabled.",
      "page": "testing/detecting-configuration.md",
      "fact_idx": 1
    },
    {
      "quote": "If you are using slicing, you should define them again.",
      "page": "testing/detecting-configuration.md",
      "fact_idx": 1
    }
  ],
  "alt_evidence": [],
  "changes": null,
  "affects": null,
  "source_turn": null,
  "recall_distance": 1
}
```

### 현재

```json
{
  "turn": 6,
  "turn_type": "followup",
  "type": "multi",
  "question": "Without explicit configuration, where does the test search for the application class? What happens to slice filtering if that application class declares an explicit @ComponentScan?",
  "asks": [
    "Describe automatic configuration discovery",
    "Explain explicit component scanning's effect on slices"
  ],
  "standalone_question": "Without explicit configuration, where does a Spring Boot test search for its application class? What happens to slice filtering if that application class declares an explicit @ComponentScan?",
  "answer": "The search moves upward from the test's package until it finds @SpringBootApplication or @SpringBootConfiguration. An explicit @ComponentScan on the application class disables the underlying slice exclude filters, so those filters must be defined again when using slices.",
  "key_facts": [
    "Discovery searches upward from the test package for @SpringBootApplication or @SpringBootConfiguration.",
    "Explicit @ComponentScan disables the slice exclude filters; slicing requires defining them again."
  ],
  "fact_meta": [
    {
      "source": "doc",
      "accept_alternatives": [],
      "tags": []
    },
    {
      "source": "doc",
      "accept_alternatives": [],
      "tags": [
        "condition"
      ]
    }
  ],
  "key_entities": [
    "@SpringBootApplication",
    "@SpringBootConfiguration",
    "@ComponentScan"
  ],
  "evidence_pages": [],
  "depends_on": [
    5
  ],
  "evidence": [
    {
      "quote": "The search algorithm works up from the package that contains the test until it finds a class annotated with `@SpringBootApplication` or `@SpringBootConfiguration`.",
      "page": "testing/detecting-configuration.md",
      "fact_idx": 0
    },
    {
      "quote": "If you are using an explicit `@ComponentScan` directive on your `@SpringBootApplication`\\-annotated class, be aware that those filters will be disabled.",
      "page": "testing/detecting-configuration.md",
      "fact_idx": 1
    },
    {
      "quote": "If you are using slicing, you should define them again.",
      "page": "testing/detecting-configuration.md",
      "fact_idx": 1
    }
  ],
  "alt_evidence": [],
  "changes": null,
  "affects": null,
  "source_turn": null,
  "recall_distance": 1
}
```

**사람 판정: 미입력.**

## G-009: sb_api_v3_18 T15 — 미해결

- 분류: 실제 same_doc_new_topic 프로토콜 결함; 정답 사실 자체는 원문에 존재
- 실제 원인: T15의 모듈/mapper는 Jackson 2 소제목에 있으나 수명주기(4.x 제거/이행 지원)는 머리말에만 있다. T0가 기본 Jackson 3 사실로 같은 머리말을 사용했다.
- 처리/대안: 수명주기 사실을 삭제/축소하거나 T0/T15 주제를 바꾸면 평가 목적이 달라짐. Jackson 2 섹션의 deprecated 한마디로 제거 시점 전체를 대신 인용하지 않음. 사람 판단.
- 오류: `["sb_api_v3_18 턴 15: same_doc_new_topic 이 앞서 물은 소제목과 같은 부분을 묻습니다 ['(머리말)']"]`

### 실제 원문 위치 및 소제목

```json
[
  {
    "page": "configuration/json.md",
    "target_sections": [
      "(머리말)",
      "Jackson 2"
    ],
    "earlier_collisions": [
      {
        "turn": 0,
        "quote": "Jackson 3 is the preferred and default library.",
        "section": "(머리말)"
      }
    ]
  }
]
```

### 변경 전

```json
{
  "turn": 15,
  "turn_type": "same_doc_new_topic",
  "type": "multi",
  "question": "A migration branch still needs Jackson 2. Which module supplies its auto-configuration and which mapper bean does it create, and is that support intended for long-term use?",
  "asks": [
    "Jackson 2 module and mapper",
    "Jackson 2 support lifecycle"
  ],
  "standalone_question": "Which module supplies Jackson 2 auto-configuration, which mapper bean does it create, and is that support intended for long-term use?",
  "answer": "spring-boot-jackson2 supplies the deprecated auto-configuration and automatically configures an ObjectMapper bean when the module is on the classpath. This is migration-only support, not a long-term choice; it will be removed in a future Spring Boot 4.x release.",
  "key_facts": [
    "The spring-boot-jackson2 module automatically configures an ObjectMapper bean when present on the classpath.",
    "Jackson 2 support is deprecated, exists to ease migration, and will be removed in a future Spring Boot 4.x release."
  ],
  "fact_meta": [
    {
      "source": "doc",
      "accept_alternatives": [],
      "tags": [
        "condition",
        "confusable"
      ]
    },
    {
      "source": "doc",
      "accept_alternatives": [],
      "tags": [
        "negation"
      ]
    }
  ],
  "key_entities": [
    "spring-boot-jackson2",
    "ObjectMapper",
    "Spring Boot 4.x"
  ],
  "evidence_pages": [],
  "depends_on": [
    0
  ],
  "evidence": [
    {
      "quote": "Deprecated auto-configuration for Jackson 2 is provided by the `spring-boot-jackson2` module.",
      "page": "configuration/json.md",
      "fact_idx": 0
    },
    {
      "quote": "When this module is on the classpath a `ObjectMapper` bean is automatically configured.",
      "page": "configuration/json.md",
      "fact_idx": 0
    },
    {
      "quote": "Support for Jackson 2 is deprecated and will be removed in a future Spring Boot 4.x release.",
      "page": "configuration/json.md",
      "fact_idx": 1
    },
    {
      "quote": "It is provided purely to ease the migration from Jackson 2 to Jackson 3 and should not be relied up in the longer term.",
      "page": "configuration/json.md",
      "fact_idx": 1
    }
  ],
  "alt_evidence": [],
  "changes": null,
  "affects": null,
  "source_turn": 0,
  "recall_distance": 15
}
```

### 현재

```json
{
  "turn": 15,
  "turn_type": "same_doc_new_topic",
  "type": "multi",
  "question": "A migration branch still needs Jackson 2. Which module supplies its auto-configuration and which mapper bean does it create, and is that support intended for long-term use?",
  "asks": [
    "Jackson 2 module and mapper",
    "Jackson 2 support lifecycle"
  ],
  "standalone_question": "Which module supplies Jackson 2 auto-configuration, which mapper bean does it create, and is that support intended for long-term use?",
  "answer": "spring-boot-jackson2 supplies the deprecated auto-configuration and automatically configures an ObjectMapper bean when the module is on the classpath. This is migration-only support, not a long-term choice; it will be removed in a future Spring Boot 4.x release.",
  "key_facts": [
    "The spring-boot-jackson2 module automatically configures an ObjectMapper bean when present on the classpath.",
    "Jackson 2 support is deprecated, exists to ease migration, and will be removed in a future Spring Boot 4.x release."
  ],
  "fact_meta": [
    {
      "source": "doc",
      "accept_alternatives": [],
      "tags": [
        "condition",
        "confusable"
      ]
    },
    {
      "source": "doc",
      "accept_alternatives": [],
      "tags": [
        "negation"
      ]
    }
  ],
  "key_entities": [
    "spring-boot-jackson2",
    "ObjectMapper",
    "Spring Boot 4.x"
  ],
  "evidence_pages": [],
  "depends_on": [
    0
  ],
  "evidence": [
    {
      "quote": "Deprecated auto-configuration for Jackson 2 is provided by the `spring-boot-jackson2` module.",
      "page": "configuration/json.md",
      "fact_idx": 0
    },
    {
      "quote": "When this module is on the classpath a `ObjectMapper` bean is automatically configured.",
      "page": "configuration/json.md",
      "fact_idx": 0
    },
    {
      "quote": "Support for Jackson 2 is deprecated and will be removed in a future Spring Boot 4.x release.",
      "page": "configuration/json.md",
      "fact_idx": 1
    },
    {
      "quote": "It is provided purely to ease the migration from Jackson 2 to Jackson 3 and should not be relied up in the longer term.",
      "page": "configuration/json.md",
      "fact_idx": 1
    }
  ],
  "alt_evidence": [],
  "changes": null,
  "affects": null,
  "source_turn": 0,
  "recall_distance": 15
}
```

**사람 판정: 미입력.**
