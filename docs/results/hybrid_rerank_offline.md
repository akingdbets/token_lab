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

## 결과 (2026-12-06, 전체 표: [hybrid_rerank_offline_tables.md](hybrid_rerank_offline_tables.md))

- **판정: 넘기지 않음.** 주 비교 r=0.25 rule>hybrid → rule>rerank 는 **+0.10%p, 95% 구간 [−0.42, +0.62]** (94.2% → 94.3%,
  잃음 25 / 얻음 28). 기준 +1.3%p 에 한참 못 미친다. 네 도메인 모두 −0.14 ~ +0.29%p.
- 예상대로 **overflow 턴은 차이 0** (고를 자리가 없음). overflow 아닌 턴에서도 +0.12%p 로, hybrid 가 이미 96.4% 를 남겨 여지가 없었다.
- 유형별로도 뚜렷한 이득이 없다. followup +0.70%p (얻음 2, 잃음 0), same_doc_new_topic +0.67%p 는 작고, update −0.48%p.
  FastAPI 만 볼 때 recall +3.25%p 였던 것은 네 도메인 합에서 0.00%p 로 사라졌다.
- **r=0.5 는 오히려 조금 나쁘다**: −0.28%p [−0.53, −0.07] (잃음 9 / 얻음 1), 대부분 update (−1.92%p). update 는 바뀌기 전 값과
  바뀐 값이 둘 다 남아야 하는데, reranker 는 현재 질문과 가장 닮은 조각을 올려 예전 값 쪽 조각이 밀리는 것으로 보인다 (사례 확인은 하지 않음).
- rule 없는 짝 (hybrid → rerank) 도 r=0.25 −0.21%p, r=0.5 −0.24%p 로 이득 없음.
- 토큰은 같다 (같은 예산을 채우므로). 압축 시간은 rule>rerank r=0.25 가 턴당 평균 0.60초 (hybrid 0.16초).
  같은 조건 묶음에서 먼저 돈 r=0.25 가 reranker 계산을 맡고 r=0.5 는 디스크 캐시를 써서 r=0.5 시간은 실제보다 작게 보인다.
  실행 전체는 GPU(RTX 4060 Ti) 에서 네 도메인 약 1시간 40분.
- 회귀: hybrid / rule>hybrid 판정이 0단계 결과와 fact 13,164개 모두 같다.

해석: reranker 가 순위를 더 정확히 매기더라도, 우리 과제에서 hybrid 손실은 순위가 아니라 **예산 구조(overflow) 와 update 의 두 조각 의존**에서 나온다.
그래서 순위 모델을 바꿔도 남는 근거가 늘지 않았다. 이 결과는 근거 보존율이며 정확도가 아니다.
