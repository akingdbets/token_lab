# 팀원 역할 분담 (최종보고서용)

> 근거: `akingdbets/token_lab` 저장소의 PR 87개(#1~#87, 머지 82개·미머지 5개)와 커밋 기록 (2026-10-04 ~ 2026-12-06).
> 공식 분담표가 아니라 **실제 작업 기록**을 정리했다. GitHub 계정 기준이며 실명 표기는 보고서 작성 시 바꿔 넣는다.
>
> - `ungdeong` 과 `JunHee Lee` 는 같은 사람의 두 커밋 이름이다 (커밋 이메일이 같음). 아래에서는 `ungdeong` 으로 합쳤다.
> - `unknown` 커밋(2건)은 akingdbets 계정 이메일로 작성돼 akingdbets 로 합쳤다.

## 1. 한눈에 보기

| 팀원 | 작성 PR | 핵심 역할 | 담당 도메인 |
|---|---|---|---|
| **akingdbets** | 41 | 연구 총괄·실험 설계, 싱글턴→멀티턴 파이프라인 핵심 구현, 정식 실험 수행, 압축기 최종 집합(FROZEN_SET) 동결, 저장소 관리 | FastAPI (기준 도메인) |
| **ungdeong** | 20 | 초기 실험 파이프라인 골격, 평가셋 생성 도구, 모델 교체 구조, 근거 보존율·통계 분석, LLMLingua-2 버그 수정 | DuckDB |
| **JeonKangMu** | 15 | 채점기·6지표 평가 파이프라인, Grafana 대시보드, 근거 보존 압축, 도메인 확장 2종, 5도메인 비교 분석 | Spring Boot, Wikivoyage |
| **wujwenni** | 11 | LLMLingua-2 압축기 도입, 질문 기반 repair, test 평가셋·judge 사람 검수 | Kafka |

## 2. 단계별 진행과 담당

### 1단계: 기반 구축 (10/04 ~ 10/06)

| 작업 | 담당 | PR |
|---|---|---|
| 옛 위키 빌더 제거, OpenWiki 기준으로 문서 정리 | ungdeong | #1 |
| A/B 실험 파이프라인과 none·rule 압축기 | ungdeong | #2 |
| dev 문서 비례 샘플링, 기준 평가셋 v0 | ungdeong | #3 |
| OpenWiki 위키 추가(영어 실험용, 한국어 보관), 코퍼스를 영어 위키로 전환 | akingdbets | #4, #5 |
| key_facts 기반 답변 정확도 채점기, 6지표 압축 평가 파이프라인 | JeonKangMu | #6 |
| Claude 로 평가셋 후보 생성(claude-v1, 144문항), 생성 모델 선택·과금 보호, README 지표 설명 | ungdeong | #7, #8, #9 |

### 2단계: 싱글턴 실험 체계 확정 (10/11 ~ 10/20)

| 작업 | 담당 | PR |
|---|---|---|
| 답변 지시문 버전 관리, 지시문·문맥·질문을 하나의 압축 인터페이스로 | akingdbets | #10, #11 |
| 문항 유형별 답변 형식·문항 수 균형, 사람 검수 준비(검수표·apply_review) | akingdbets | #12, #13 |
| judge 결과 누락 수정, dev 35문항 검수 반영 | akingdbets | #14, #15 |
| judge 4조합 비교 → 판정 설정 확정(qwen2.5:7b per_fact), dev 기준선 v1 | akingdbets | #16, #17 |
| **LLMLingua-2 압축기 도입** | wujwenni | #18 |
| rule 압축기 머리말 처리 개선 | ungdeong | #19 |
| 답변·채점·임베딩 모델과 토크나이저를 역할별로 교체 가능하게 | ungdeong | #20 |
| **Grafana 실험 대시보드 MVP** | JeonKangMu | #21 |
| 상용 API 연결(gpt-6-luna 답변·deepseek-flash 채점), dev 기준선 v2 | akingdbets | #22, #23 |
| closed-book 재검사(문서 없이 66% 정답), empty 압축기, 재측정, drop_evidence·memory_suspect·judge FP 세트 | akingdbets | #24, #25, #26 |

### 3단계: LLMLingua-2 분석과 test 본실험 (10/28 ~ 11/05)

| 작업 | 담당 | PR |
|---|---|---|
| LLMLingua-2 dev 측정 v1·v2, 문서 경계 줄 원문 대체 수정 | akingdbets | #27, #28, #31 |
| **근거 보존율 지표** (압축 문맥에 정답 근거가 얼마나 남는지) | ungdeong | #29 |
| LLMLingua-2 식별자 쪼개짐 수정 | ungdeong | #30 |
| **압축기별 통계(bootstrap·McNemar·비용)와 압축률–손실 곡선** | ungdeong | #33 |
| memory_suspect 정규화 매칭 v1 / v2(두 축 분류) | akingdbets / ungdeong | #34 / #36 |
| 실행 이어 하기(--resume), 3회 반복 집계, LLMLingua-2 dev v3 | akingdbets | #35 |
| **test 139문항 사람 검수, judge 사실 60개 수동 검증** | wujwenni | #37, #38 |
| 문서 중복성 분석(redundancy) | akingdbets | #39 |
| 정답 사본 지우기 진단 압축기(C1 중복성 검증), test 검수표 평가셋 반영 | ungdeong | #40, #41 |
| test 본실험 분석 계획(실험 전 커밋)·결과(test_v1), 문항 수정 | akingdbets | #42~#45 |
| reasoning probe, 기본 설정 재측정(luna·terra) | akingdbets | #47, #48 |
| judge 검증 세트(80행 블라인드) 설계, 라벨링 HTML, 오답 분류, 일치율 분석 | akingdbets | #49, #53, #55, #56 |
| judge 검증 라벨링: D 담당 20행 / B 담당 20행 | ungdeong / JeonKangMu | #52 / #54 |
| LLMLingua-2 점·하이픈 표기 복원(_punct) | ungdeong | #50 |
| **질문 기반 문장 repair**, 설정별 test 이력·의미 손실 비교 문서 | wujwenni | #57, #58 |
| **토큰 예산 기반 근거 보존 압축** (evidence preservation) | JeonKangMu | #59 |

### 4단계: 멀티턴 전환과 FastAPI 정식 실험 (11/22 ~ 11/29)

| 작업 | 담당 | PR |
|---|---|---|
| 멀티턴 기반: 토큰 집계·비용 계산·궤적 포맷·응답 캐시 | akingdbets | #60 |
| 시나리오 포맷, compress_history, replay 실행기, 오프라인 비용 추정 | akingdbets | #61 |
| 요약 압축기 2종, 질문 기반 선택, 같은 예산 비교, 멀티턴 파일럿 v1 | akingdbets | #62 |
| multiturn-v2 압축기 정리(presummary·fact_notes), setup 항목 분리 | akingdbets | #63, #65 |
| FastAPI 정식 시나리오 20개 생성·검사 도구·검수 후 final | akingdbets | #66 |
| 추가 압축기 후보 가능성 확인(LongLLMLingua 제외, hybrid 추천) | akingdbets | #68 |
| 정식 실험 1단계(9조건×20시나리오×2회)·2단계(예산형 4종×r 0.25/0.75), fact_judge_v3 | akingdbets | #70 |
| 조합 실험, summary_keep_user, **최종 압축기 집합 동결(FROZEN_SET 10조건)** | akingdbets | #73 |
| FastAPI knowledge 도메인 줄 재측정, FROZEN_SET 도메인별 지시문 허용 규칙 | ungdeong | (#74 안) |

### 5단계: 도메인 확장과 교차 검증 (11/28 ~ 12/06)

FROZEN_SET 10조건을 그대로 다른 기술 문서에 적용해 일반화 여부를 확인했다. 팀원마다 도메인 하나씩
**코퍼스 구축 → 시나리오 20개(380턴) 생성 → closed-book 검사·사람 검수 → 동결 조건 실행 → 결과 문서** 순서로 진행했다.

| 도메인 | 담당 | 코퍼스 | 시나리오·검수 | 실험 결과 |
|---|---|---|---|---|
| DuckDB 2.0 | ungdeong | #64 | #74 (검수 대상 72턴 표시 → 1차 판정 → 전수 검토 → 수정 22턴 확정 → final) | #77 (10조건 결과, 계단 비교 스크립트) |
| Kafka | wujwenni | #67 | #75 (재생성 후 검수 → final) | #78 (10조건 결과) |
| Spring Boot 4.2 | JeonKangMu | #72 | #76 (교차 검증 이슈 111건 감사, 근거 오류 수정, closed-book 평가, 사람 검수 완료 기록) | #79 (동결 replay 7,640회) |
| Wikivoyage (여행, 비기술 도메인) | JeonKangMu | #81, #82 | #83 (사전 등록 정식 시나리오 380턴) | #84 (7,600회, quota 차단·resume 기록), #85 (5도메인 비교), #86 (AI 1차 검수) |

이 밖에 JeonKangMu 가 overflow 발생 조건 오프라인 분석(#80)과, 5도메인 결과를 Grafana 에 붙인 멀티턴 분석 대시보드(#87)를 맡았다.
wujwenni 의 DuckDB 초안(#69)과 Kafka 초안(#71)은 최종본(#74, #75)으로 대체돼 머지되지 않았다.

## 3. 팀원별 상세

### akingdbets — 연구 총괄·핵심 파이프라인
- 저장소 주인이며 PR 대부분을 리뷰·머지했다.
- **실험 설계**: 압축 대상(지시문+문맥+질문) 정의, 판정 설정 확정, 실험 전 분석 계획을 먼저 커밋하는 방식(#42, #44) 도입.
- **싱글턴 단계**: 상용 API 연결, 기준선 v1·v2, closed-book·empty 대조군, LLMLingua-2 dev 측정 v1~v3, test 본실험과 사후 분석(reasoning probe, 모델별 재측정).
- **judge 신뢰성**: judge 비교 실험, 80행 블라인드 검증 세트와 라벨링 도구, 사람–judge 일치율·민감도 분석, fact_judge_v3.
- **멀티턴 단계**: 기반 → replay 실행기 → 요약 압축기의 3단계 구현, FastAPI 시나리오 20개, 정식 실험 1·2단계, 조합 실험, FROZEN_SET 동결.

### ungdeong — 초기 파이프라인·분석 도구·DuckDB
- **초기 골격**: 첫 A/B 실험 파이프라인과 none·rule 압축기(#2), 평가셋 샘플링(#3), Claude 기반 평가셋 생성과 과금 보호(#7, #8).
- **구조 개선**: 답변·채점·임베딩 모델과 토크나이저를 역할별로 교체 가능하게(#20).
- **분석 지표**: 근거 보존율(#29), bootstrap·McNemar 통계와 압축률–손실 곡선(#33), memory_suspect v2(#36), C1 중복성 진단(#40).
- **LLMLingua-2 품질**: 식별자 쪼개짐(#30), 점·하이픈 표기 복원(#50).
- **검수**: test 검수표 반영(#41), judge 검증 D 담당 라벨(#52).
- **DuckDB 도메인**: 코퍼스(#64), 시나리오·검수(#74), FROZEN_SET 실행 결과(#77), FastAPI knowledge 도메인 줄 재측정.

### JeonKangMu — 평가·시각화·도메인 확장
- **평가 체계**: key_facts 채점기와 6지표 평가 파이프라인(#6).
- **시각화**: Grafana 실험 대시보드 MVP(#21)와 멀티턴 분석 확장(#87).
- **압축 기법**: 토큰 예산 기반 근거 보존 압축(#59).
- **검수**: judge 검증 B 담당 라벨(#54).
- **Spring Boot 도메인**: 코퍼스(#72), 시나리오와 교차 검증·사람 검수(#76), 동결 실험 7,640회(#79).
- **Wikivoyage 도메인**: 원문 수집·변환(#81, #82), 정식 평가셋(#83), 실험 7,600회(#84), 5도메인 비교 분석(#85), AI 1차 검수(#86).
- **추가 분석**: overflow 발생 조건(#80). 12/05 남은 PR(#76~#79) 통합도 맡았다.

### wujwenni — LLMLingua-2·검수·Kafka
- **압축 기법**: LLMLingua-2 압축기 도입(#18), 질문 기반 문장 repair(#57). 질문 기반 섹션 선택 압축기(#46)는 미머지.
- **검수**: test 139문항 사람 검수(#37), judge 사실 60개 수동 검증(#38).
- **문서**: 설정별 test 이력과 의미 손실 비교(#58).
- **Kafka 도메인**: 코퍼스(#67), 시나리오·검수(#75), FROZEN_SET 실행 결과(#78).
