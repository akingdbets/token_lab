# query_select_hybrid_recent 오프라인 근거 보존율 (실험 A 0단계, 2026-12-02)

API 를 부르지 않고, 압축된 과거 기록 + 현재 턴 안에 각 key_fact 의 근거 인용문이 남는지 센 결과다. **정확도가 아니라 근거 보존율**이므로
1단계(API) 결과를 대신하지 않는다. 전체 표: [hybrid_recent_offline_tables.md](hybrid_recent_offline_tables.md), 조건별 요약 CSV: [hybrid_recent_offline.csv](hybrid_recent_offline.csv).

## 요약

- **r=0.25 에서 recent 가 근거를 더 남긴다.** 네 도메인 합 hybrid 92.9% → recent 96.5% (+3.62%p, 턴 부트스트랩 95% 구간 [+2.65, +4.67]),
  rule>hybrid 94.2% → rule>recent 96.4% (+2.17%p [+1.40, +3.04]). 도메인별로도 hybrid→recent 는 네 도메인 모두 구간 하한 > 0
  (FastAPI +1.91, DuckDB +5.15, Kafka +4.37, Spring Boot +3.17%p). rule 짝은 FastAPI 만 구간이 0 을 포함 (+0.55%p).
- **r=0.5 에서는 차이가 없다** (+0.07%p / −0.10%p, 구간이 0 포함). r=0.5 는 이미 근거가 99% 남아 여지가 없다.
- **이득은 예상한 곳에서 나온다.** update +22.6%p (67.8 → 90.4%), recall +7.3%p, same_doc_new_topic +5.0%p (r=0.25, hybrid→recent).
  기존 overflow 턴(R>B) +17.4%p, 그다음 0.5B<R≤B +5.7%p. R≤0.5B 에서는 출력이 hybrid 와 같다 (차이 0, 테스트와 일치).
  사용자 발화 근거(출처 user)도 91.9 → 98.5% 로 늘었다 (잃은 것 0).
- **위험도 예상한 곳에 있다: followup.** r=0.25 hybrid→recent 에서 잃은 22건 중 19건이 followup 이고 18건이 R>B 턴이다.
  최근 턴 문서가 아주 길면 recent 는 그것을 0.5B 로 자르는데, followup 질문은 지시어가 많아 ("그 설정은 어디에 두나?") 현재 질문만으로
  고른 조각이 직전 답의 근거를 놓친다. followup 전체는 −1.06%p (92.6 → 91.5%) 이고 FastAPI 에서 두드러진다
  (−11.27%p [−20.27, −2.94], 잃음 9 / 얻음 1). DuckDB·Kafka·Spring Boot 의 followup 은 0 근처 또는 양(+)이다.
- **토큰:** recent 는 예산을 넘지 않는다 (overflow 0%). 그래서 입력 절감이 hybrid 보다 조금 크다 (r=0.25 기록+현재 턴 기준 67.2 → 69.1%).
- **압축 시간:** 턴당 0.3~0.8초 (임베딩 첫 계산 포함 평균). 첫 계산 뒤에는 디스크 캐시로 더 빠르다.

## 판단에 쓸 점

- 1단계(API) 에서 볼 핵심: r=0.25 의 rule>hybrid → rule>recent 가 정확도로도 기준(> 1.3%p, 구간 하한 > 0)을 넘는지,
  그리고 followup 정확도 하락이 근거 보존율 하락(−0.70%p)보다 커지지 않는지. 근거 보존율 차이 +2.17%p 는 기준 1.3%p 보다 크지만
  정확도로 옮겨질 때 줄어드는 것이 보통이라 (근거가 남아도 틀리는 턴, 근거가 없어도 맞히는 턴) 결과는 불확실하다.
- r=0.5 는 근거 보존율 차이가 없으므로 API 에서도 차이가 없을 가능성이 높다. 계획대로 두 비율을 다 돌리면 비교 대상이 하나 늘 뿐 비용은 작다
  (rule>hybrid 0.5 의 FastAPI 실측 비용 약 $0.80).
- followup 손실을 줄이는 변형(예: 최근 턴 문서를 고를 때만 직전 질문을 질의에 붙임)은 이번 실험에서 c 를 고정한 것과 같은 이유로 **넣지 않았다**.
  1단계에서 followup 하락이 크면 다음 후보로 둔다.

## 방법

- 압축기: [hybrid_recent.py](../../src/multiturn/history_compressors/hybrid_recent.py) (c = 0.5 고정). R ≤ c·B 이면 select_hybrid 를 그대로 부르고,
  R > c·B 이면 최근 턴 질문·답변은 원문, 최근 턴 문서 조각만 hybrid 점수로 골라 최근 턴 전체가 c·B 안에 들게 한 뒤 남은 예산으로 앞 턴 조각을 고른다.
  최근 턴 문서는 원래 user 메시지 안에서 고른 조각만 원래 순서로 두고, 빠진 자리에 `[...]` 한 줄을 넣는다 (형식은 2026-12-02 확인).
- 스크립트: `python scripts/mt_evidence_retention.py` (네 도메인을 별도 프로세스로 동시에, 약 38분, GPU Ollama bge-m3) →
  `python scripts/mt_evidence_retention_report.py`. 원 자료는 `results/offline/hybrid_recent/` (git 제외).
- 과거 기록: replay 와 같은 메시지. user 는 mt_answer_v2 의 user 틀 (도메인 판 지시문은 system 첫 줄만 다르고 user 틀은 같음을 확인),
  문서는 각 도메인 OpenWiki (`data/openwiki/en`, `duckdb-en`, `kafka-en`, `springboot-en`).
- assistant 답변:
  | 도메인 | 출처 |
  |---|---|
  | FastAPI | 기준 궤적 (run mt_20261128-173341 의 reference_grades.json, 재측정 전 시나리오지만 질문·정답·key_fact 는 같음) |
  | DuckDB | 기준 궤적 (run mt_20261129-232442) |
  | Kafka | 시나리오 answer (이 PC 에 run 없음, **근사**) |
  | Spring Boot | 시나리오 answer (`origin/experiment/springboot-multiturn-v2-frozen` 의 springboot-multiturn-v2-api, feature/springboot-multiturn 과 같은 파일, **근사**) |

  answer 로 대신하면 답변 길이가 기준 궤적과 달라 예산과 R 구간이 바뀐다. Kafka·Spring Boot 수치는 같은 도메인 안의 조건 비교로만 읽는다.
- 판정 (combos 5절과 같은 근사): 마크다운 기호·공백 정규화, 소문자. 인용문이 그대로 있으면 남음, 4글자 이상 단어 90% 이상이면 형태만 남음,
  아니면 빠짐. 한 fact 의 인용문이 여럿이면 가장 나쁜 판정. 보존율 = 남음 + 형태만 남음. 현재 턴은 압축하지 않으므로 그 안의 근거는 항상 남는다.
  원문에서도 못 찾은 fact 는 0 / 3,291. setup fact 는 따로 (r=0.25 hybrid 99.2%, recent 100%).
- 짝 비교: 같은 (도메인, 시나리오, 턴, fact, 비율) 에서 hybrid → recent, 턴 단위 부트스트랩 2,000회 seed 42.
  R 구간은 recent 압축기 info 의 recent_tokens (rule 체인이면 rule 적용 뒤) 와 예산 B 로 정하고 같은 짝의 hybrid 에도 붙였다.

## 한계

- 근거가 남는 것과 맞히는 것은 다르다. 특히 recent 는 최근 턴 문서를 조각으로 잘라 `[...]` 를 넣으므로, 근거 문장이 남아도 앞뒤 문맥이 빠져
  답이 나빠질 수 있다 (이 판정은 그것을 보지 못한다).
- 근거 인용문이 다른 페이지나 다른 턴에도 같은 글로 있으면 그쪽이 남아도 "남음" 으로 센다.
- 다중 비교 보정을 하지 않았다 (FROZEN_SET 판단 기준과 같음).
