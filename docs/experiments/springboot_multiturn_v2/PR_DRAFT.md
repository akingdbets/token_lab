# feat: Add Spring Boot API multiturn v2 evaluation candidate

Spring Boot OpenWiki 기반 API 생성 평가 후보 20개·382턴·859 facts(setup 102)를 추가하고 기존 FastAPI Closed-book 두 모드를 적용했다. 기존 Codex CLI 후보는 별도 보존하며 새 API 후보와 섞지 않는다.

- 생성: 기존 scenario_gen.py, gpt-6.1-sol API, v3 도메인 치환. 기존 FastAPI 기본 실행/프롬프트와 평가셋은 보존.
- Closed-book: gpt-6-luna + deepseek-flash, knowledge/grounded 각각 382턴, 문서/이력 미제공, setup 제외 main 정확도.
- 결과: knowledge main macro 49.39%, grounded 2.88%. 상세 분모/응답/usage/비용은 FINAL_DATASET_REPORT.md 및 closed_book_api/.
- 검증: schema/grounding 20/20, 전체 회귀 506개 실패 0/skip 1.
- **사용자가 2026-11-30 (KST) 데이터셋 전체를 직접 확인하고 모든 항목을 OK로 판정했음을 확인했다. 이 사용자 직접 확인을 근거로 사람 검수 완료 및 팀의 사람 검수 요구사항 충족을 기록한다. Codex는 확인 내용을 전사했으며 사람 검수자가 아니다.** 모든 status는 draft이며 별도 데이터셋 final 승인은 부여하지 않았다.
- 원본 API 요청·응답·기존 후보·검수/감사 기록 보존. 결과에 따른 문항 삭제·재생성 없음. Replay 미실행.
- 독립 OpenWiki PR #72의 코퍼스를 사용한다. 최종 자동 검증·Closed-book 결과와 원문 hash 목록 포함.

기존 PR #76(https://github.com/akingdbets/token_lab/pull/76)의 검수 상태 정정 자료다. 같은 브랜치에 커밋/push하며 새 PR이나 main 병합은 하지 않는다.
