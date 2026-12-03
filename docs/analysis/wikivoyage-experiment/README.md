# Wikivoyage formal compression experiment — completed

All **7,600/7,600** trials completed:20 scenarios ×19 turns ×10 frozen conditions ×2 samples. Every condition has760 rows. Missing, unexpected and duplicate keys are0; API task errors, judge failures, summary failures and reference warnings are0. The20 scenario files,160 Markdown pages, bundle and corpus manifests still match PR #83's immutable hashes. Human review remains **0/380**, status draft.

Base: `eval/wikivoyage-formal` / PR #83 (`b3aad47ad40bd80c1b39d9c9078c0e2e4be38c97`), dependent on PR #82. No main, FROZEN_SET or prior PR was changed or merged.

## Fixed protocol

N/W50/H25/H50/R25/R50/K25/K50/S25/S50; sample2, reference sample0, keep_recent1. Answer/summary gpt-6-luna, server-default temperature/reasoning, output4096/16384, uncapped summary target; deepseek-flash, per_fact/fact_judge_v3; o200k_base; bge-m3; BM25=.5; concurrency10; relative NI margin10%, bootstrap10,000/seed42. Invocation and frozen-input guard are committed. No pilot performance run or score-based data selection occurred.

Initial technical preflight failed with OpenAI `insufficient_quota`, creating0 trials. After the user updated the local credential, answer/judge/embedding preflight passed and the full matrix ran with the same settings and cache. Parameter-name negotiation from max_tokens to max_completion_tokens is existing client behavior, not a changed output limit.

## Actual measurements

Baseline accuracy0.9792. R25 accuracy0.9603, retention98.07%, input reduction67.59%, total-token reduction66.83%, compression-budget overflow12.89%; frozen turn-level NI passes. H50 accuracy0.9779, retention99.87%, input reduction45.30%, total reduction44.76%, budget overflow8.16%; NI passes. All nine compressed alternatives, including failures to meet NI, are in `result_summary.json`; no condition was omitted. PR #6 supplies interpretation and domain comparisons.

Actual input-window check: maximum provider-reported prompt **19390** tokens; input plus reserved4096 above the verified1,050,000 context limit: **0**. Legacy `overflow` is compression-budget overflow and must not be interpreted as a model context error.

Incremental successful API usage (excluding1,324 seeded cache entries): gpt-6-luna7,392 calls,35,102,540 input/1,517,061 output; DeepSeek9,117 calls,2,214,581 input/918,891 output. Two uncached successful technical preflight calls add50 input/13 output tokens. Output already includes reasoning. Existing-rate usage estimate **$4.588309839** (OpenAI approximately$2.83227, DeepSeek$1.75604), not an invoice. Failed requests without provider usage are not quantified. The pre-run conservative projection was$14.1772 vs FastAPI$15.1924 under identical assumptions; the projection is not a spending cap. Cache reuse and shorter actual output explain lower actual cost.

Run segment16:54:57–21:24:44 KST on2026-12-03 (4h29m47s), then frozen statistics. Summary-chain calls were slow (a measured call took67s); no experimental setting or concurrency was changed to shorten the run.

## Reproduction and preservation

`src/wikivoyage_experiment.py` provides immutable-input validation, exact replay invocation, resume/cache, completion checks, incremental usage accounting and guarded numeric export. Public `trial_metrics.jsonl.gz` contains all7,600 numeric trial records with response text omitted (742,622 bytes). `artifact_manifest.json` hashes original private files and the compact artifact. Original responses, cache, reference trajectories, execution logs and balance receipt remain in Git-ignored workspace `results/wikivoyage_compression_20261203_ce80caeb`; PR #4's separate archive remains untouched. Keys and large raw logs are not committed.

Same run/resume command (credentials supplied locally):

```sh
PYTHONPATH=src TOKENIZER=tiktoken:o200k_base HF_HUB_OFFLINE=1 python -m wikivoyage_experiment run \
  --credentials /path/to/credentials.env \
  --results-dir /path/to/results/wikivoyage_compression_20261203_ce80caeb \
  --initial-cache /path/to/results/wikivoyage_formal_20261203/cache/responses.sqlite
```

The internal resume ID is fixed to `wikivoyage_20261203_formal`. Run storage must be reused to avoid duplicate spend. Actual research inputs and the10 conditions remain frozen.

Validation: **58 offline Wikivoyage regression tests passed with socket connections blocked**, including8 focused experiment tests. Matrix/hash/grounding guards passed. Remaining limitation: no human semantic review has been performed; automatic grounding and strong measured accuracy must not be called human verification. No further paid performance experiment was started.
