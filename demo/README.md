# 토큰 위고비: 최종 발표 시연 사이트

`index.html` 을 브라우저(Chrome)로 바로 열면 된다 (서버 필요 없음, file:// 로 동작).

## 화면

- 왼쪽: 도메인 문서(FastAPI, DuckDB, Kafka, Spring Boot, Wikivoyage) → 시나리오. 두 목록은 제목을 눌러 접을 수 있다. 시나리오 옆 숫자는 최적 기법의 입력 토큰 절감률과 정답 턴 수.
- 가운데: 보내기(또는 Enter)로 질문을 하나씩 보낸다. 답변은 원본(압축 없음)으로 먼저 나오고, 답변 위 칩으로 기법을 바꾼다.
  칩의 점 색은 그 기법의 채점 결과(초록 정답 · 노랑 부분 정답 · 빨강 오답/NOT FOUND). "토큰 사용량" 은 이 답변까지의 누적 절감.
- 오른쪽: 보고 있는 답변 기준의 컨텍스트 사용량, 턴별 입력 토큰, 채점(놓친 사실과 그 근거 문장), 전체 실험 기법 비교, 근거 문서.
- 패널 사이 경계를 끌어서 폭 조절(더블클릭하면 기본 폭). 폭·접힘 상태는 브라우저에 저장된다.
- 오른쪽 패널은 대화창을 최소 폭(320px)만 남기고 끝까지 넓힐 수 있다. 넓히면 카드가 2열(720px 이상)·3열(1100px 이상) 대시보드로 바뀌고, 좁아진 대화창은 글꼴이 한 단계씩 작아진다.

단축키: `Enter` 보내기 · `1`–`9`, `0` 기법 전환 (0 은 10번째) · `T` 토큰 패널 · `[` `]` 왼쪽/오른쪽 패널 · `Shift+R` 처음부터

## 데이터 바꾸기 (실험 후)

`build_data.py` 맨 위 CONFIG 만 고치고 다시 만든다.

```bash
.venv/Scripts/python.exe demo/build_data.py
```

- `BEST`: 최적으로 강조할 압축기 (summary.json 의 압축기 이름 그대로). 지금은 다섯 도메인 모두 정확도 유지 확인을 통과한 `per_message(rule)>query_select_hybrid(r=0.25)`.
- `METHODS`: 칩으로 보여 줄 압축기와 화면 이름. 지금은 FROZEN_SET 10조건 (단축키 1–9, 0).
- `DOMAINS[*]`: 도메인별 평가셋과 결과 출처. 결과는 아래 순서로 찾는다.
  1. `runs`: run 폴더 (summary.json + turn_trials.jsonl). 답변 원문까지 나온다. 왼쪽 표시 "결과 있음".
  2. `metrics`: 저장소의 trial 지표 (답변 원문 없음). 정답 배지·토큰은 실제 값, 답변 자리는 기준 답안. 표시 "채점·토큰".
  3. `report`: 결과 문서의 조건별 집계 (`docs/analysis/wikivoyage-experiment/domain_baselines.json`). 오른쪽 기법 비교만 실제 값. 표시 "집계만".

run 폴더는 git 에 없다. 메인 체크아웃의 `results/` 를 쓰려면 `TOKENLAB_RESULTS` 로 알려 준다.

```powershell
$env:TOKENLAB_RESULTS = "<token_lab>\results"; .venv\Scripts\python.exe demo\build_data.py
```

지금 상태 (2026-12-06): FastAPI·DuckDB 는 run 폴더, Wikivoyage 는 trial 지표, Kafka(`mt_20261130-145322`)·Spring Boot(`mt_20261201-014700`) 는 보고서 집계.
두 run 폴더나 Wikivoyage run 폴더(`wikivoyage_20261203_formal`)를 구하면 `results/runs/` 에 넣고 다시 만들면 답변 원문이 채워진다.

답변은 반복 측정 중 `SAMPLE_IDX`(기본 0) 한 번을 보여 주고, 기법 비교 표·유지율은 summary.json 의 전체 집계를 쓴다.

## 글꼴

`fonts/` 의 Maple Mono NF KR Regular(400)·Medium(500) 을 `@font-face` 로 읽는다. 글꼴이 다 불러와진 뒤 화면을 보여 준다.
디자인 규칙은 `DESIGN.md` (원본에서 글꼴 항목만 Maple Mono KR 로 바꾼 사본).
