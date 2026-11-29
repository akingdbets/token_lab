# feat: Add Spring Boot API multiturn v2 evaluation candidate

Spring Boot OpenWiki 기반 API 생성 평가 후보 20개·382턴·859 facts(setup 102)를 추가하고 기존 FastAPI Closed-book 두 모드를 적용했다. 기존 Codex CLI 후보는 별도 보존하며 새 API 후보와 섞지 않는다.

- 생성: 기존 scenario_gen.py, gpt-6.1-sol API, v3 도메인 치환. 기존 FastAPI 기본 실행/프롬프트와 평가셋은 보존.
- Closed-book: gpt-6-luna + deepseek-flash, knowledge/grounded 각각 382턴, 문서/이력 미제공, setup 제외 main 정확도.
- 결과: knowledge main macro 49.39%, grounded 2.88%. 상세 분모/응답/usage/비용은 FINAL_DATASET_REPORT.md 및 closed_book_api/.
- 검증: schema/grounding 20/20, 전체 회귀 499개 실패 0/skip 1.
- **사람 검수 미실시. 팀 요구사항 미충족. AI 검수/자동 통과를 사람 OK로 처리하지 않았고 모든 status는 draft. 연구용 최종 승인본이 아닌 후보본이다.**
- 원본 API 요청·응답·기존 후보·검수/감사 기록 보존. 결과에 따른 문항 삭제·재생성 없음. Replay 미실행.
- 독립 OpenWiki PR #72의 코퍼스를 사용한다. 최종 자동 검증·Closed-book 결과와 원문 hash 목록 포함.

이 파일은 로컬 PR 준비 자료이며 push·실제 PR 제출·main 병합은 수행하지 않았다.
