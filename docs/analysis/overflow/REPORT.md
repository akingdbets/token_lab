# PR 1 — Overflow 오프라인 검증

기준: origin/main `9105f13`, FROZEN_SET 및 기존 압축기 변경 없음. 유료 API 0회.

## 실행과 측정 범위

```sh
PYTHONPATH=src python -m multiturn.overflow_offline --output docs/analysis/overflow/measurements.json
python -m unittest discover -s tests -p test_overflow_offline.py
```

Python 3 / tiktoken o200k_base 사용. 문서 반복 수 0/10/100, 과거 턴 수 1/2/4/8, 현재 문서 반복 수 0/500, r .25/.5, 5개 계열 = 240조건. 각 조건은 모든 앞선 턴부터 상태를 진행하고 최종 턴을 측정한다. window_budget .25는 경계 진단용 추가 조건이며 동결 정식 조건은 .5다. none은 예산이 없어 행렬에서 제외했다.

실제 factory·rule·hybrid 선택·keep_user·summary 상태 코드를 실행했다. 임베딩은 일정한 단위 벡터, 요약기는 짧은 고정 텍스트를 반환하는 명시적 대역이다. 따라서 선택 품질·정확도·실제 LLM 요약 길이 분포는 검증하지 않는다. socket 연결을 차단하여 새 코드가 API를 호출하면 실패한다. tiktoken 캐시는 실행 전에 로컬에 존재해야 한다.

컨텍스트 8192와 출력 예약 4096은 **가상의 진단 한도**다. FROZEN_SET의 bge-m3 8192는 임베딩 한도이며 답변 모델 한도가 아니다. 모델 최대 컨텍스트를 추측해 고정하지 않았다. 입력 토큰 추정은 본문 합 + 메시지당 4 + 3이며 서버의 실제 usage/채팅 템플릿과 다를 수 있다. `input_context_exceeded`와 `context_with_reserve_exceeded`를 별도로 제공한다. 실제 답변 모델의 한도를 확인한 뒤 같은 계산에 적용해야 한다.

## 코드 수준 원인

- `budget.py:BudgetCompressor.effective_budget`: B=max(1, round(r×원본 과거 본문 토큰)). Python round(동률은 짝수)이므로 일부 보고서의 ceil 설명과 다르다. 코드와 동결 설정을 그대로 유지했다.
- `base.py:HistoryCompressor.compress_history`: system과 현재 질문/문서를 떼고 과거만 압축한다. 따라서 B는 전체 요청의 상한이 아니다. RAW_PAST는 rule 체인 전의 기록을 유지한다.
- `WindowBudget`, `select_hybrid`: 최근 1턴은 예산보다 커도 보존한다. 최근 턴 크기 R>B이면 구조적으로 예산 준수가 불가능하다. 동일 길이 턴 n개라면 대략 n<1/r 구간에 집중되며 실제 경계는 토큰 반올림과 rule 결과에 달린다.
- `hybrid.py:select_hybrid_combo`: keep_user는 오래된 질문 렌더링까지 강제 보존한다. 최근 턴이 B보다 작아도 질문 누적으로 초과할 수 있다.
- `summary.py:SummaryKeepUser.compress_past`: 목표=B−최근 턴−질문−20. 목표<200이면 요약을 생략하고 legacy overflow를 강제 설정한다. 즉 기존 overflow는 숫자 예산 초과와 같은 뜻이 아니다. 목표보다 긴 요약도 자르지 않아 추가 초과 가능성이 있다(기존 summary 회귀 테스트 포함).
- rule은 최근 과거 문서도 줄일 수 있지만 링크 없는 일반 산문·사용자 질문·답변·현재 문서는 크게 줄이지 못한다.

새 진단기는 legacy flag를 유지하고 `budget_exceeded`, `budget_excess_tokens`, `summary_skipped`를 따로 계산한다. 동결 실행 의미를 바꾸는 수정은 하지 않았다.

## 실측 결과

각 행은 24조건. 합성 입력의 빈도이므로 도메인 실험 발생률로 해석하지 않는다.

| 계열 | r | 숫자 예산 초과 | legacy overflow | 입력 >8192 | 입력+예약 >8192 |
|---|---:|---:|---:|---:|---:|
| window | .25 | 12 | 12 | 4 | 12 |
| window | .5 | 6 | 6 | 5 | 13 |
| hybrid | .25 | 12 | 12 | 4 | 12 |
| hybrid | .5 | 6 | 6 | 5 | 13 |
| rule>hybrid | .25 | 10 | 10 | 4 | 12 |
| rule>hybrid | .5 | 4 | 4 | 5 | 13 |
| rule>keep_user | .25 | 14 | 14 | 4 | 12 |
| rule>keep_user | .5 | 10 | 10 | 5 | 13 |
| rule>summary | .25 | 14 | 20 | 4 | 12 |
| rule>summary | .5 | 10 | 14 | 4 | 12 |

合計: 숫자 예산 초과 98/240, legacy 108/240, 입력 컨텍스트 추정 초과 44/240, 출력 예약 포함 초과 124/240.

예: window .25 / 문서 반복100 / 과거1턴 / 현재 반복0: 원본=1526, B=382, 압축 후=1526, 초과=1144, 입력 추정=1571. 과거8턴이면 원본=12208, B=3052, 압축 후=3052, 초과=0, 입력 추정=3105. 원본/출력/초과량은 모든 조건별 JSON에 보존했다.

## 기존 결과와 여행 실험 위험

FastAPI 근거: `docs/results/multiturn_v2_combos.md` (main). r=.25 hybrid 17.6%→rule 13.6%, rule>keep_user 15.5%; r=.5 각각 7.3%, 5.2%, 5.8%. update 실패가 짧은 초기 기록과 직전 문서 첨부에 집중된다는 분석과 구조적으로 일치한다.

Spring Boot 근거: 기존 별도 브랜치 `experiment/springboot-multiturn-v2-frozen` / `eeada6c`, `docs/results/springboot_multiturn_v2_frozen.md`의 계단별 결과. H25 overflow 16.23%→R25 12.57%; R25 정확도 95.86%, H25 대비 +2.57%p. 해당 PR/브랜치는 수정하지 않았고 최신 main에 결과가 아직 없으므로 이 비교는 별도 브랜치의 기존 보고 값임을 명시한다. 정확도 개선은 overflow 감소만으로 인과를 확정할 수 없다. 기존 보고서의 overflow는 legacy 정의이므로 숫자 예산 초과나 모델 컨텍스트 오류율로 바꿔 읽으면 안 된다.

여행 문서는 긴 예약 조건·일정·교통 표가 최근 턴을 지배할 수 있다. 취소/환불 예외처럼 오래된 정보가 필요한 update·recall에서 최근 문서만 남으면 오류 위험이 크다. 날짜·예산·동행자 조건을 긴 질문으로 계속 추가하면 keep_user의 고정 비용이 커진다. 현재 문서 다중 첨부는 기록 압축만으로 막을 수 없는 컨텍스트 초과를 일으킨다. 일반 산문 위주 문서는 개발 문서의 Markdown 정리보다 rule 절감이 작을 수 있다.

## 해결 및 후속

측정상 혼동은 독립 필드와 회귀 테스트로 해결했다. 보호 규칙 자체의 초과는 동결 설계로 유지했다. 모델 한도 확인, 실제 bge-m3 선택 품질, 실제 요약 길이와 정확도 검증은 남아 있다. 기존 실험 원본 로그/캐시를 수정하거나 새 유료 호출을 실행하지 않았다.

다음 PR 2는 여행 원문 수집과 출처·라이선스·파일 해시 보존, 페이지별 o200k 토큰 분포 측정이다. 실제 문서의 긴 꼬리와 초기 문서 첨부 위험을 기록하되 FROZEN_SET 값을 바꾸지 않는다. 이 PR에서는 수집을 시작하지 않았다.

## 최종 검증

환경: Python 3.12.13, tiktoken 0.14.0. 신규 5개 및 압축기 관련 기존 85개, 총 **90개 통과**. 실행 시 socket 연결 차단, `TOKENIZER=tiktoken:o200k_base HF_HUB_OFFLINE=1` 적용. 대상 모듈: test_overflow_offline, test_mt_v2_compressors, test_mt_hybrid, test_mt_hybrid_combos, test_mt_summary_budget, test_mt_summary_cap, test_mt_summary_keep_user. tests.log에는 신규 및 집중 회귀 결과를 보존했다.

추가 탐색으로 전체 `test_mt_*py` 185개 중 184개 통과, `test_mt_balance.DetectTest.test_quota_not_retried` 1개 실패. main `9105f13`를 git archive로 별도 추출하여 해당 모듈 10개를 실행해 동일 실패(9통과)를 확인했다. quota 오류에서 sleep이 호출되는 기존 문제이며 이 PR의 범위를 벗어나 수정하지 않았다. 초기 회귀 실행의 기본 Qwen tokenizer가 Hugging Face 조회를 시도해 최종 집중 검증은 위 환경변수로 로컬 o200k를 강제했다. quota/API 오류 출력은 기존 테스트가 생성하는 모의 응답이며 실제 유료 호출이 아니다.

측정 JSON 재생성 후 `cmp` 바이트 일치, `git diff --check` 통과. 측정 파일은 약148KiB로 조건별 작은 오프라인 기록만 포함하며 원문 대형 로그·비밀키는 포함하지 않는다.
