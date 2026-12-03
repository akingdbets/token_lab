# PR 5 — Frozen Wikivoyage formal compression run

**Formal execution resumed after the user updated the credential.** Answer, judge and embedding preflight all passed. All20 reference trajectories (380 turns) are stored, and the exact7,600-trial matrix is running with existing cache/resume. This PR remains Draft until completion and verification. The initial quota rejection is retained as execution history; no model/condition substitution was made.

Base: `eval/wikivoyage-formal` (PR #83), `b3aad47ad40bd80c1b39d9c9078c0e2e4be38c97`. PR #83 contains the completed20-scenario/380-turn automatically validated set,760 closed-book checks,50 passing tests and honest human review0/380. Dataset/corpus hashes are immutable; main/FROZEN_SET/previous PRs are unchanged.

`src/wikivoyage_experiment.py` implements:

- Exact N/W50/H25/H50/R25/R50/K25/K50/S25/S50 matrix, sample2, reference sample0, keep_recent1.
- gpt-6-luna answer/summary, server-default temperature/reasoning, limits4096/16384; deepseek-flash/per_fact/fact_judge_v3; o200k_base; BM25=.5; summary target uncapped; margin10%, bootstrap10,000/seed42.
- Hash checks for20 scenario files, corpus manifest,160 document files and fixed bundles before paid calls and after completion.
- Existing response cache and replay resume; separate mutable run storage seeded from an immutable backup of PR #4's cache. A process lock prevents concurrent copies of the full run.
- Completion requires all7,600 unique keys, not merely a successful exit or repeated rows. Missing trials require the same immutable resume command.
- DeepSeek balance query and the existing technical preflight. Private balance amounts are not published. The initial OpenAI preflight rejected exhausted quota; the subsequent user-updated credential passed and formal replay started.

## Cost check

The no-cache budget-target projection is **$14.1772 Wikivoyage vs $15.1924 FastAPI** under identical conservative assumptions:300 visible answer+1,000 reasoning tokens,300+1,000 summary tokens, judge261 input/101 output. The ratio is0.9332. This does not show an abnormal travel-corpus increase. The historical about$7.5 used measured output/reasoning rather than these conservative placeholders, explaining the larger absolute projection.

This is a fast token-budget projection, not a performance measurement or strict spending cap. It counts actual document/question lengths and recent/user floors, ignores Rule savings and prompt cache discounts, and assumes shared summary-cache calls. A summary can exceed its requested target. Actual cost must be measured from API usage when credits permit the run.

The existing exact offline ranking estimator was computationally expensive and was interrupted before any paid calls; it produced no performance results. The committed projection uses the same assumptions for both domains and discloses its approximations. No small performance run was performed or proposed.

## Preserved state and resume

Private operational storage: workspace `results/wikivoyage_compression_20261203_ce80caeb` (Git-ignored). It contains the seeded response cache, initial-key snapshot, private balance receipt and original preflight-failure log. The original PR #4 archive remains untouched. Public status records resumed execution; the original private failure log remains preserved.

Resume uses the same command with credentials supplied locally:

```sh
PYTHONPATH=src TOKENIZER=tiktoken:o200k_base HF_HUB_OFFLINE=1 \
python -m wikivoyage_experiment run \
  --credentials /path/to/credentials.env \
  --results-dir /path/to/workspace/results/wikivoyage_compression_20261203_ce80caeb \
  --initial-cache /path/to/workspace/results/wikivoyage_formal_20261203/cache/responses.sqlite
```

`--resume wikivoyage_20261203_formal` is fixed internally; completed requests/trials are reused. No funding, model or sampling setting is changed automatically. No API key or full runtime log is committed.

Tests:7 focused checks pass, including exact frozen settings, input immutability, cache preservation, duplicate/missing trial detection, and quota failure recording without claiming completion. PR #6 analysis must wait for actual results. Remaining issue: complete and verify the full matrix. Human review also remains unperformed and must stay visible in any future interpretation.

Final offline regression:57 Wikivoyage tests passed with socket connections blocked (focused experiment tests7 included). The initial blocked attempt created0 successful new cache records; the resumed run is creating successful calls. Pre-run OpenAI projection was57,428,302 input and10,764,000 output tokens (output includes assumed reasoning), about$11.1248 under the frozen rates. DeepSeek projection is$3.05235. These are conservative workload projections, not an exact purchasable-token deficit or guaranteed spending cap. The provider reported exhausted OpenAI credits, not a context/token-length error.
