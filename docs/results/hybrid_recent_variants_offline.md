# hybrid_recent 변형 2종 오프라인 비교 (2026-12-02)

[0단계 결과](hybrid_recent_offline.md) 의 남은 손실(r=0.25 rule>recent 105/2,899)을 보고 만든 변형 두 개를, API 없이 근거 보존율로 비교한다.
변형은 실패 사례를 보고 만들었으므로 같은 데이터로 좋아 보이는 것은 당연하다. 그래서 **개발 도메인(FastAPI·DuckDB, 기준 궤적 있음)** 에서
판단하고, **확인 도메인(Kafka·Spring Boot, 시나리오 answer 근사)** 에서 같은 방향인지만 본다.

## 판단 기준 (실행 전에 정함)

비교 짝: `per_message(rule)>query_select_hybrid_recent` (기준) → 변형. 같은 fact, 턴 단위 부트스트랩 2,000회 seed 42.

1. 개발 도메인 합, r=0.25: 차이 > 0 이고 95% 구간 하한 > 0
2. 개발 도메인 합, r=0.5: 95% 구간 하한 > −0.5%p (r=0.5 를 해치지 않음)
3. 개발 도메인 합, r=0.25 턴 유형별: 어느 유형도 −2%p 보다 크게 떨어지지 않음
4. 확인 도메인 합, r=0.25: 차이가 양(+) (구간은 참고)

1~3 을 넘으면 "개발 통과", 4 까지 맞으면 "확인 통과" 로 적는다. 통과한 변형만 1단계(API) 후보로 올린다.
두 변형을 합친 조건은 둘 다 통과할 때만 따로 만든다 (이번에는 돌리지 않는다).

## 변형

- **cover** (`query_select_hybrid_recent_cover`): 최근 턴 규칙은 recent 와 같다. 앞 턴 조각을 고를 때 먼저 **앞 턴마다 점수 1등 조각 하나**를
  (턴의 1등 점수가 높은 순으로) 예산 안에서 넣고, 남은 예산은 지금처럼 점수 순으로 채운다. 노린 것: synthesis 처럼 여러 앞 턴의 근거가 필요한 턴.
- **section** (`query_select_hybrid_recent_section`): 앞 턴 선택은 recent 와 같다. 최근 턴 문서를 줄일 때 문장 조각 대신 **섹션**
  (페이지 시작 또는 `#` 으로 시작하는 마크다운 제목 줄부터 다음 제목 전까지) 단위로 고른다. 섹션 점수 = 그 안 조각 점수의 최댓값,
  섹션을 점수 순으로 통째로 넣고, 남은 자리는 조각 단위로 채운다. 노린 것: followup 에서 빠진 표 한 줄·코드 한 줄·경고 문장.

고정값(c = 0.5, 점수 0.5:0.5, 질의 = 현재 질문)은 바꾸지 않는다.

## 결과 (2026-12-02 실행, 전체 표: [hybrid_recent_variants_offline_tables.md](hybrid_recent_variants_offline_tables.md))

**두 변형 모두 개발 실패. rule>recent 를 그대로 1단계 후보로 둔다.**
회귀 확인: 같은 run 의 rule>recent 판정이 0단계와 fact 5,798 / 5,798 같다 (변형 코드를 넣어도 recent 출력은 그대로).

| 변형 | 1. 개발 r=0.25 | 2. 개발 r=0.5 | 3. 개발 유형별 최저 | 4. 확인 r=0.25 | 판정 |
|---|---|---|---|---|---|
| cover | ✗ −0.07%p [−0.49, +0.35] | ✓ +0.07%p [+0.00, +0.21] | ✓ update −1.94%p | ✗ +0.00%p [−0.41, +0.35] | 개발 실패 |
| section | ✗ −0.35%p [−1.13, +0.35] | ✓ +0.00%p [−0.28, +0.28] | ✗ followup −3.45%p | ✗ −0.61%p [−1.37, +0.07] | 개발 실패 |

- **cover:** 노린 synthesis 는 예상한 방향으로 올랐다 (개발 +1.25%p, 확인 +0.84%p, 둘 다 구간이 0 포함). 그러나 앞 턴마다 1등 조각을
  먼저 넣는 데 예산이 쓰여 update(−1.94%p)·recall(−0.41%p)·same_doc_new_topic(−0.68%p) 이 조금씩 내려가 합은 0 이다.
  r=0.25 에서 바꾼 fact 는 얻음 8 / 잃음 9 로 거의 바꾸지 못했다. synthesis 손실의 원인이 "한 턴에 몰림" 이라는 가설은 약하게만 맞다.
- **section:** 노린 followup 이 오히려 내려갔다 (개발 −3.45%p, 확인 −5.76%p). R>B 구간에서 얻음 11 / 잃음 23.
  제목 단위 섹션이 커서 c·B 안에 한두 개만 들어가고, 점수 1등 섹션이 직전 답의 근거 섹션이 아니면 조각 단위로 흩어 고를 때보다 더 많이 놓친다.
  followup 질문이 근거와 단어를 거의 공유하지 않는다는 진단(0단계 후속 확인)과 같은 이유로, 점수가 틀린 상태에서는 고르는 단위를 키워도 고쳐지지 않는다.
- 토큰 절감은 세 조건이 같다 (r=0.25 기록 75.2%). 압축 시간은 section 이 조금 빠르다 (섹션 통째 추가로 탐욕 횟수가 줄어듦).

## 결론

- 실험 A 의 1단계(API) 후보는 0단계 그대로 `per_message(rule)>query_select_hybrid_recent` (r=0.25, 0.5).
- 남은 손실(followup 의 R>B 턴, 질문과 단어가 겹치지 않는 근거)은 조각 배분이나 단위 규칙이 아니라 **점수 자체**의 한계다.
  질문과 문단을 함께 읽는 점수(실험 B 의 Provence) 가 다음 후보로 맞다.
- cover·section 클래스는 재현용으로 코드에 남긴다 (FROZEN_SET 에 넣지 않음).

## 재현

```powershell
python scripts/mt_evidence_retention.py --out hybrid_recent_variants --conditions "per_message(rule)>query_select_hybrid_recent,per_message(rule)>query_select_hybrid_recent_cover,per_message(rule)>query_select_hybrid_recent_section"
python scripts/mt_evidence_variants_report.py
```

약 13분 (임베딩은 0단계 캐시 재사용, 새 임베딩 0개).
