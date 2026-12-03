# Formal Wikivoyage dataset — PR 4

Base: `data/wikivoyage-markdown` (PR #82), `d63c14f22c65cd38d126d67caa2c0e5b23f67aa2`. Existing main/FROZEN_SET/other PRs are unchanged. This is a stacked PR.

Implementation: `src/wikivoyage_eval.py`. Existing `scenario_gen.generate` performs one initial request and at most one schema repair, never a grounding/accuracy-based regeneration. Existing knowledge/grounded closed-book and fact_judge_v3 are reused, with exact request caching and per-check resume artifacts. Dataset results remain draft and human review is honestly unperformed.

20 fixed bundles use 160 unique pages from all 48 original guides. Four scenarios per region, eight documents per scenario. Bundle token median14,176 (10,291–17,301); generation input maximum20,424 plus output cap40,000 is within the verified model context. Expected generation cost about $4.69; cap without schema repair about $8.69. Reasoning/output and the permitted schema repair determine the higher bound. This is comparable to the FROZEN_SET generation/closed-book estimate of $4.5–5; actual usage is reported separately.

`pre_registration.json` locks the page selection before any answer outcomes. Template safety is conservative: reject any page mapped to an original AST block that intersects an unexpanded template. The generator's schema, turn skeleton, fact rules and validation are unchanged; only travel-specific domain text differs.

`environment_probe.json` uses non-billable model/balance queries; exact account balance is private, not published. `context_limits.json` records official model limits and pricing sources. `paid_preflight.json` records the three tiny technical connectivity/quota checks, not performance measurements. bge-m3 was restored using an official verified temporary Ollama binary and the existing F16 weights (digest recorded), context8192, 1024-dimensional vectors.

The PR is initially Draft while remaining scenarios and closed-book checks complete. No questions will be selected or discarded based on closed-book scores. Human-review CSV/HTML will be generated with empty reviewer/verdict fields. Automatic validation must pass before the full frozen 10-condition, sample2 experiment proceeds.

## Final automatic results

20/20 scenarios, exactly380 turns,765 key facts (106 setup;659 main), six turn types preserved: new160/followup40/recall60/update40/same_doc40/synthesis40. All schema, grounding and raw-source provenance checks pass. Actual questions380/380 unique. Eighteen scenarios passed on first generation; two used the one permitted schema repair. No grounding- or accuracy-based regeneration occurred.

Closed-book checks760/760: knowledge105/380 fully correct (27.63%; mean main fact accuracy35.83%), grounded1/380 (0.26%). The grounded-memory turn is flagged and retained. Questions excluded by score:0. This is below the reported FastAPI knowledge53% and does not indicate an unusually high general-knowledge share. No scores were used to change the generated set.

`docs/review/wikivoyage_multiturn_v2_review.csv/.html` contains380 rows. Actual human-reviewed turns: **0/380**, reviewer/verdict empty; scenario status remains **draft**, not final/reviewed. Automatic validation is complete, and the user's requested full experiment proceeds with that limitation explicitly recorded. Results must not be described as human-validated.

API-reported usage, unique successful cached calls: generator22 (includes two schema repairs), answer760, judge542, plus3 uncached technical preflight calls. Generation prompt399,883/output206,960 tokens; closed-book answer prompt86,133/output243,406; judge prompt125,066/output110,940. Existing-pricing usage estimate total**$3.283143176**, not an invoice: generation$2.98235, closed-book$0.30070, technical checks$0.0000936. No anomalous cost increase relative to the historical generation estimate was observed.

Private original requests/responses/cache and execution logs were durably archived to workspace `results/wikivoyage_formal_20261203` (Git-ignored),831 files /8,958,662 bytes; file hashes are public in `private_artifacts_manifest.json`. Account balance amounts and API keys are not published. The immutable dataset/corpus hashes for the full experiment are in `dataset_manifest.json`.

Tests:50 Wikivoyage tests passed with network connections blocked, including all20 scenarios,760 closed-book checks, unresolved-template safety, duplicate-question checks, and honest human-review status. Original50 sources, PR #82 conversion artifacts, FROZEN_SET and existing model/compression/validation code were not modified.

Reproduction (existing credentials supplied through environment; do not commit `.env`):

```sh
export OPENWIKI_DIR=data/openwiki/wikivoyage-en TOKENIZER=tiktoken:o200k_base HF_HUB_OFFLINE=1
PYTHONPATH=src python -m wikivoyage_eval prepare
PYTHONPATH=src python -m wikivoyage_eval generate --workers 4
PYTHONPATH=src python -m wikivoyage_eval closed-book --workers 8
PYTHONPATH=src python -m wikivoyage_eval validate
PYTHONPATH=src python -m wikivoyage_eval usage
```

Generation/closed-book commands are paid unless exact cached or per-check results already exist. Raw result directories and the cache must be restored to resume without duplicate billing. No preliminary performance experiment was run.
