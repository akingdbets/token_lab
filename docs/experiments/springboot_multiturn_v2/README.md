# 최신 API 후보 상태 (2026-11-30 KST)

사용자가 API 후보 **20개·382턴·859 facts(setup 102)** 전체를 직접 확인하고 모든 항목을 OK로 판정했음을 확인했다. 사람 검수 수행·완료 및 팀 요구사항 충족을 **사용자 직접 확인**에 근거해 기록한다. Codex는 해당 확인을 전사했으며 사람 검수자가 아니다. 데이터셋은 별도 final 승인 없이 계속 `draft`다.

최신 기록: [최종 보고서](FINAL_DATASET_REPORT.md), [검수 상태](finalization/human_review_status.json), [사용자 확인과 데이터 해시](finalization/human_review_confirmation.json), [382턴 OK 전사](finalization/human_review_verdicts.json). Closed-book knowledge 49.39%, grounded 2.88%는 유지된다.

**아래 본문 및 기존 `status.json`은 최초 API 인증 실패 시점의 역사적 준비 기록이다. 최신 데이터셋·검수 상태를 뜻하지 않는다.** 원래 파일은 finalization/human_review_history/에 바이트 그대로 보존했다.

---

# Spring Boot multiturn-v2 pipeline reproduction

**Incomplete: OpenAI API authentication failed before generation. 0/20 actual
scenarios, 0 turns. No substitute model or hand-authored dataset was used.**

The intended completion criterion (20 actual generated drafts, automatic and
closed-book checks, CSV/HTML review preparation) is not met. Current work is a
ready-to-resume preparation checkpoint, not a completed evaluation dataset.

## Blocking evidence and actual usage

The configured OpenAI endpoint returned HTTP **401**: `Your API key has expired.
Create a new API key to continue.` Its requested gpt-6.1-sol and gpt-6-luna model
availability is unknown because authentication failed, not evidence that they
are absent. DeepSeek returned HTTP 200 and lists `deepseek-flash`.
See [api_preflight.json](api_preflight.json).

No chat-completion call was made in this task. Actual generator/answer/judge
model IDs have therefore not been observed; LLM input/output tokens and computed
LLM cost are **0 / 0 / $0**. The two model-list GET requests are authentication
checks, not dataset generation. Tests use mocked endpoints with network blocked.

Refresh `ANSWER_API_KEY` in `/Users/jeonkangmu/Desktop/token_lab/.env` locally.
Never paste the secret into chat or commit it. The wrapper accepts this external
.env explicitly; no credential file was copied into this worktree.

## Reused and separated components

Reviewed the FastAPI DESIGN/bundles/README/sample, scenario_gen, scenario,
scenario_v2, closed_book_v2, review_targets, review_sheet, scenario_report,
replay and mt_scenario_gen_v3. PR #66's numeric constraints and human-review
rules are retained. No schema or difficulty thresholds were weakened.

- Shared generation function and LLM configuration remain in scenario_gen.py.
  Optional bundles/output/prompt/model arguments replace only previously fixed
  domain paths. Existing FastAPI defaults are unchanged and tested.
- Corpus is selected with OPENWIKI_DIR. Existing corpus loading is read-only;
  no shared manifest is written during this task.
- Data output: `data/evalsets/springboot-multiturn-v2/`.
- Spring generation prompt: `mt_scenario_gen_springboot_v3`, hash
  `8211376b6d89` (full SHA recorded in status.json and requests).
- Answer prompt remains **mt_answer_v2**. Its original system sentence explicitly
  says FastAPI, so an optional domain adapter changes **only that technology name**
  to Spring Boot. Original hash `79e1fbab96c5` remains the default; Spring-derived
  hash `8e1bdc091a32` is recorded separately. NOT FOUND and all other instructions
  are unchanged. No frozen prompt file was edited.
- Grading: **fact_judge_v3**, per_fact, setup exclusion and alternatives preserved.
- Closed-book: same two knowledge/grounded checks, answer gpt-6-luna and judge
  deepseek-flash. No performance-based item exclusion/regeneration.
- Review targets: original seed **20261128**, same a/b/c rules and 10% remaining
  per-scenario sample. Human labels remain blank and status remains draft.

## Requested model settings

| Role | Required model | Settings |
|---|---|---|
| Scenario generator | gpt-6.1-sol | 40,000 completion-token limit; reasoning server_default; temperature server_default; seed 42 unless server rejects it |
| Closed-book answer | gpt-6-luna | 4,096 output-token limit; reasoning and temperature server_default; same seed handling |
| Fact judge | deepseek-flash | Existing configured per_fact grader behavior, fact_judge_v3 |

The recorded **requested** generation settings match FastAPI's generator.
The API adapter initially uses max_tokens and negotiates max_completion_tokens
if required, as before. FastAPI's stored served settings show the latter after
negotiation. No Spring Boot served settings or actual model ID are claimed before
a successful call. Unsupported parameter changes, requested/actual settings,
raw response, exact messages, usage/cost and served model will be logged by the
existing generator plus the audit wrapper. Schema errors permit one repair
request only; grounding failures stop for source review instead of regeneration.

## Twenty document bundles (not twenty generated scenarios)

The first two bundles deliberately contrast a servlet/security workflow and an
environment-bound SQL configuration workflow. Every bundle has distinct pages
and indexes are excluded. Across bundles all 50 non-index corpus pages are used.
Pages may recur across scenarios but are attached once within each scenario.
Related short pages can share a new turn; original one/two-page attachment and
one-topic rules remain. Sources with distinct real sections must be selected
for same_doc_new_topic; Related topics navigation is not factual evidence.

Estimated final history uses the existing design approximation:
`document tokens + 19 × 110 + 150`. These are **planning estimates**, not measured
generated conversation lengths. Actual reference-answer histories must be
checked after both sample calls; no documents were padded or repeated.

| Bundle | Topic | Pages | Document tokens | Estimated last history |
|---|---|---:|---:|---:|
| sb_v2_01 | Secure servlet API and browser access | 14 | 18,199 | 20,439 |
| sb_v2_02 | Environment-bound SQL service configuration | 14 | 17,208 | 19,448 |
| sb_v2_03 | Request conversion and validation contracts | 13 | 15,767 | 18,007 |
| sb_v2_04 | Response serialization and failure representation | 11 | 14,925 | 17,165 |
| sb_v2_05 | Bean ownership and application configuration | 13 | 15,727 | 17,967 |
| sb_v2_06 | External properties and deployment environments | 14 | 16,945 | 19,185 |
| sb_v2_07 | Servlet error pages and application shutdown | 12 | 17,247 | 19,487 |
| sb_v2_08 | Spring MVC extension points and browser resources | 12 | 15,054 | 17,294 |
| sb_v2_09 | SQL repository service and persistence tests | 10 | 16,005 | 18,245 |
| sb_v2_10 | Reactive and JDBC data access configuration | 11 | 16,734 | 18,974 |
| sb_v2_11 | Transactional repository test isolation | 10 | 17,017 | 19,257 |
| sb_v2_12 | MVC slice and full-stack application testing | 11 | 16,091 | 18,331 |
| sb_v2_13 | Container-backed database test lifecycles | 9 | 15,662 | 17,902 |
| sb_v2_14 | Profile activation and typed property binding | 13 | 16,533 | 18,773 |
| sb_v2_15 | Versioned web endpoints and content negotiation | 11 | 15,626 | 17,866 |
| sb_v2_16 | Production service startup and container deployment | 14 | 14,602 | 16,842 |
| sb_v2_17 | Security defaults and operational configuration | 12 | 16,911 | 19,151 |
| sb_v2_18 | JSON binding and focused web tests | 11 | 15,559 | 17,799 |
| sb_v2_19 | First service from bootstrap to database | 14 | 16,069 | 18,309 |
| sb_v2_20 | Database service rollout and shutdown | 13 | 17,391 | 19,631 |

Token range: documents **14,602–18,199**, estimated history **16,842–20,439**.
Existing FastAPI's real reference-answer history range is **16,675–21,275**.
There is enough corpus material for token-matched bundles without forcing an
8/9-page count. No claim is made that every actual generated answer history will
fall in that range before generation.

## Corpus composition comparison

Exact o200k_base counts; non-index includes quickstart. Frontmatter is removed
for body/code-share comparison, and fenced code inside blockquotes is included.

| Metric | FastAPI | Spring Boot |
|---|---:|---:|
| Non-index pages | 50 | 50 |
| Document tokens including frontmatter | 94,709 | 61,706 |
| Body tokens excluding frontmatter | 73,725 | 49,060 |
| Fenced code tokens | 24,042 | 13,207 |
| Fenced code blocks | 302 | 133 |
| Code / body | 32.61% | 26.92% |

Spring Boot has a **lower** measured fenced-code share overall, despite its
verbose Java examples. Several short focused pages and a long Testcontainers
page make its length distribution different. No production transaction semantics
or monitoring detail absent from the frozen wiki is invented: transaction
coverage is the documented JPA test rollback/commit behavior; Actuator coverage
is the documented starter enablement. Full metrics:
[corpus_comparison.json](corpus_comparison.json).

## Minimal compatibility fixes and verification

1. Replay previously did not pass v2 fact_meta alternatives or fact_judge_v3 to
   its real grader. It now does. Legacy injected test graders retain their
   existing signatures; the grader implementation and compressor code are unchanged.
2. A valid user-origin alt_evidence passed schema checks but grounding treated
   it as page=None, and review_sheet raised KeyError('page'). User alternatives
   now use the existing dependency-chain and verbatim-user-quote validation;
   document alternatives retain their checks. Fabricated/out-of-chain user
   evidence is still rejected.
3. Domain adaptation is optional and defaults to the original FastAPI prompt,
   hashes and cache/reference behavior. Estimate-only uses the same domain prompt.

Offline tests read the real frozen Spring Boot corpus through Replay with a
protocol fixture and mocked answer/judge. They verify v3 alternative forwarding,
setup split, domain hash separation and legacy FastAPI paths. **This is not
compatibility validation with generated Spring Boot scenarios**, since none
exist yet. No compressor experiment was run.

Full tests: **418 run, 0 failures, 0 errors, 1 existing skip** (independent artifact
dataset absent). New tests cover isolated generator configuration/one-repair,
authentication failure without fallback, domain adaptation, user alternatives,
review CSV/HTML handling and stage guards. See [tests.log](tests.log).

## Resume commands after local credential renewal

From this worktree, use the existing Python environment and separate tokenizer
cache. The credential path is explicit and no secrets appear in run records.

```bash
TIKTOKEN_CACHE_DIR=/private/tmp/tokenlab-tiktoken \
  /Users/jeonkangmu/Desktop/token_lab/.venv/bin/python \
  scripts/springboot_multiturn_v2.py preflight \
  --env-file /Users/jeonkangmu/Desktop/token_lab/.env
```

Then run the same command with these stages, in order:

1. `prepare` — read-only corpus statistics and complete dry-run sample messages.
2. `samples` — **actual gpt-6.1-sol** calls for the first two bundles; stop on any
   post-repair schema/grounding errors. Inspect automatic checks and actual lengths.
3. `closed-book` — the two real samples, both checks and source-separated results.
4. `remaining` — gated on two actual valid samples, generate the remaining18.
5. `closed-book` — all20; skip already checked sample turns. Save each turn to
   limit loss if an endpoint fails; request/response audit is durable.
6. `review` — requires all20 and both checks; reuse review_targets, review_sheet
   and scenario_report, output CSV/HTML and counts. It never sets final status.

No stage runs a compressor experiment. Do not select or regenerate questions
because of closed-book success or compressor performance. If a previous
incomplete generation attempt exists, inspect its saved request/response rather
than silently issuing extra paid calls; the wrapper refuses that overwrite.

Full API data stays under ignored `results/springboot_multiturn_v2/`: generation
request/response/checks, calls.jsonl audit with actual usage and raw response,
closed-book checkpoints and complete dry-run input messages. Dry-run hashes are
in [dry_run_records.json](dry_run_records.json). Raw responses will remain absent
until actual model calls succeed.

## Current completion checklist

- Bundles20/configuration/prompt: prepared.
- Sample2: **0 generated**; remaining18: **0 generated**.
- Total turns/type distribution/actual conversation lengths: **unavailable**.
- Schema/grounding on actual generated data: **not run**.
- Closed-book knowledge/grounded results: **not run**.
- Human-review item count and populated CSV/HTML: **unavailable**; no empty output
  is presented as completed human-review preparation.
- Actual LLM cost/tokens: **$0 / 0**; no substitution or Codex/Claude generation.
- Frozen Spring Boot OpenWiki, FastAPI corpora/datasets/results, original
  manifests and compressor implementations: preserved.

The API credential is the only external blocker. Machine-readable status:
[status.json](status.json). Further data-dependent defects can only be assessed
after the real generator runs; tests are not a substitute for those calls.
