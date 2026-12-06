# 실제 PostgreSQL / Grafana 실행 검증

2026-12-06(KST), main `7cf43ef9ab898ba6870c5714894de7936a8ebb98` 기준 별도 worktree/Compose 프로젝트에서 실행했다. 기존 `dashboard` 프로젝트의 볼륨을 재사용하거나 삭제하지 않았다. 검증용 주소는 <http://127.0.0.1:13001/d/tokenlab-multiturn>이며, 기본 Compose 주소는3001이다. 검증용 프로젝트에만 로컬 익명 Viewer를 허용했다. 기본 Compose의 관리자 인증은 유지된다. 실제 비밀번호·renderer 토큰은 Git 밖에 두었고 화면에도 포함하지 않았다.

## 검증 결과

- PostgreSQL17.11, Grafana12.2.0, importer psycopg3.2.10.
- 기존 singleton6 Run·537 trial·15 집계와 멀티턴7,600 trial·6도메인×10조건60 집계 수입.
- 전체 importer 테스트16개, 실패/오류/skip0. 기존 singleton이 있는 별도 테스트 DB에서001→002 적용, 체크섬 변경 거부, 두 번째 마이그레이션 no-op, 재수입 no-op, 상이한 source hash 거부, 실패 시 전체 트랜잭션 rollback을 확인했다.
- 빈 DB와 수입 후 DB에서 실제 모든 패널 SQL 실행. 실제 Grafana `/api/ds/query`에서도 멀티턴29쿼리×자료 있음/없음, 싱글턴12쿼리의 오류0.
- 실제 재수입은7개 모두SKIPPED. runs/trials/run_compressor_metrics/mt_studies/mt_metrics/mt_trials의 전체 행 해시가 전후 동일하다.
- R25 총 절감66.83%, 유지율98.07%; H50 총44.76%, 유지율99.87%. 실측 값을 덮어쓰지 않고 Grafana에서 소수 둘째 자리로 표시한다.
- 연구 원본6개와FROZEN_SET은 기준 main과 바이트 단위 동일. source hash/pointer도 DB에 보존한다.
- 신규 유료 LLM API 호출0. 테스트와 수입은 기존 저장 파일만 사용한다.

## 화면 산출물

모두 **실제 Grafana 패널**을 공식 [Grafana Image Renderer](https://grafana.com/docs/grafana/latest/setup-grafana/image-rendering/) API에서1920×1080으로 캡처했다. Python으로 그래프를 만든 이미지가 아니며, 이 이미지들을 대시보드 패널에 붙이지 않는다. 데이터는 PostgreSQL 조회 기반이다.

- [개요·전체10조건](multiturn-overview.png)
- [성능표](multiturn-performance.png)
- [산점도](multiturn-scatter.png): 명시적10시리즈, R25는 빈 사각형으로 강조. K25와 겹쳐도 좌표를 바꾸지 않는다. Y축50–105%를 명시한다.
- [Window 실패](multiturn-window.png)
- [Summary 실패](multiturn-summary.png)
- [S25 입력/총 토큰 절감](multiturn-summary-overhead.png)
- [압축 예산 초과](multiturn-budget.png)
- [6도메인 유지율](multiturn-domains.png): 100% 초과 값도 표시.
- [자료 없는 산점도](multiturn-empty.png): NULL을0으로 바꾸지 않고 빈 좌표·범례를 표시(Err 없음).
- [기존 싱글턴](singleton-preserved.png)

초기 실제 렌더링에서 pluginVersion 없는 XY가 구형 옵션으로 마이그레이션되어 첫 frame만 보이는 문제를 발견했다.12.2.0을 명시하고10개 frame을 매핑해 해결했다. 빈 XY의 Err는 NULL 타입을 보존하는 LEFT JOIN으로 해결했다. 테이블 PK상 각 조건은 최대1행이므로 원값을 재집계하거나 수정하지 않는다. 완료 건수가8K로 반올림되던 표시도 locale 정수7,600으로 바꾸었다.

Renderer 이미지는 `grafana/grafana-image-renderer@sha256:7ec15ea713a82d0cc16aaf1575b5416a6f8b178f475f4d1685e3322a5ce3fae3`를 사용했다. Renderer와 익명 Viewer 설정은 검증 환경에만 존재하며 기본 실행 의존성에 추가하지 않았다. 일반 사용자 캡처는 브라우저 kiosk/패널 View를 사용하면 된다.

## 원본 검증 기록

[테스트](importer-tests.log), [재수입](reimport.log), [행 해시·수치·원본 해시](runtime-validation.json), [Grafana 실제 query 응답](grafana-query-verification.json). 레거시 지표의 NULL은 기존 UI대로 N/A이며0과 구분했다. 사람 검수0/380·AI 검수와 통화 비교2건의 추가 확인 상태도 그대로 표시했다.
