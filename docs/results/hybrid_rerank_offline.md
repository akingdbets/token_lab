# query_select_hybrid_rerank 오프라인 근거 보존율 (판단 기준, 실행 전 2026-12-06)

질문: hybrid(BM25 + bge-m3) 순위를 cross-encoder reranker 로 다시 정렬하면, 같은 예산에서 정답 근거가 더 남는가.
API 를 부르지 않는다 (답변·채점 LLM 없음). 임베딩은 로컬 Ollama bge-m3, reranker 는 로컬 GPU.

## 조건

- 압축기: [rerank.py](../../src/multiturn/history_compressors/rerank.py). hybrid 순위 상위 200 후보만 reranker 점수로 다시 정렬하고
  나머지는 hybrid 순위 그대로, 그 순서로 예산까지 탐욕으로 채운다. 그 밖(예산, keep_recent=1, 조각, 출력 형식)은 hybrid 와 같다.
  - 200 은 FastAPI 6개 시나리오 측정(턴당 후보 중앙값 334·최대 590, rule>hybrid r=0.25 선택 중앙값 54·최대 148)을 보고 정했다. 바꾸지 않는다.
  - reranker: `BAAI/bge-reranker-v2-m3`, fp32, max_length 1024, 입력 = (현재 질문, 조각 원문).
- 4조건 × r=0.25, 0.5: `query_select_hybrid`, `query_select_hybrid_rerank`, `per_message(rule)>` 두 가지.
- 도메인·과거 기록·판정: [hybrid_recent_offline.md](hybrid_recent_offline.md) 와 같다 (FastAPI, DuckDB 는 기준 궤적 답변, Kafka, Spring Boot 는 시나리오 answer 근사).
- 스크립트: `python scripts/mt_evidence_retention.py --domain <d> --conditions ... --out hybrid_rerank` (도메인을 하나씩 차례로, GPU 메모리 때문),
  `python scripts/mt_evidence_rerank_report.py`.

## 판단 기준 (실행 전에 정함)

- 주 비교: **r=0.25, rule>hybrid → rule>rerank** (R25 에 reranker 를 붙인 것), 네 도메인 합, setup 제외 fact 의 근거 보존율 차이.
  짝 = 같은 (도메인, 시나리오, 턴, fact), 턴 단위 부트스트랩 2,000회 seed 42.
- **API 단계로 넘길 가치 있음**: 차이 ≥ +1.3%p **그리고** 95% 구간 하한 > 0 **그리고** 어느 도메인도 구간 상한 < 0 이 아님.
- 그 밖은 "넘기지 않음". 차이가 + 이지만 기준 미달이면 "경향" 으로만 적는다.
- 보조 (판정에 쓰지 않음): r=0.5, rule 없는 짝, 턴 유형별, overflow 턴 / 아닌 턴, 압축 시간.
- 예상 (실행 전): overflow 턴은 고를 자리가 없어 차이가 0 이고, 나머지 턴에서 hybrid 가 이미 약 96~98% 를 남겨 여지가 작다.
  그래서 기준을 넘지 못할 가능성이 높다고 본다.

## 결과

(실행 후 채움)
