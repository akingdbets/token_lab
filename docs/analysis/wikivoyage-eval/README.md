# Formal Wikivoyage dataset — PR 4

Base: `data/wikivoyage-markdown` (PR #82), `d63c14f22c65cd38d126d67caa2c0e5b23f67aa2`. Existing main/FROZEN_SET/other PRs are unchanged. This is a stacked PR.

Implementation: `src/wikivoyage_eval.py`. Existing `scenario_gen.generate` performs one initial request and at most one schema repair, never a grounding/accuracy-based regeneration. Existing knowledge/grounded closed-book and fact_judge_v3 are reused, with exact request caching and per-check resume artifacts. Dataset results remain draft and human review is honestly unperformed.

20 fixed bundles use 160 unique pages from all 48 original guides. Four scenarios per region, eight documents per scenario. Bundle token median14,176 (10,291–17,301); generation input maximum20,424 plus output cap40,000 is within the verified model context. Expected generation cost about $4.69; cap without schema repair about $8.69. Reasoning/output and the permitted schema repair determine the higher bound. This is comparable to the FROZEN_SET generation/closed-book estimate of $4.5–5; actual usage is reported separately.

`pre_registration.json` locks the page selection before any answer outcomes. Template safety is conservative: reject any page mapped to an original AST block that intersects an unexpanded template. The generator's schema, turn skeleton, fact rules and validation are unchanged; only travel-specific domain text differs.

`environment_probe.json` uses non-billable model/balance queries; exact account balance is private, not published. `context_limits.json` records official model limits and pricing sources. `paid_preflight.json` records the three tiny technical connectivity/quota checks, not performance measurements. bge-m3 was restored using an official verified temporary Ollama binary and the existing F16 weights (digest recorded), context8192, 1024-dimensional vectors.

The PR is initially Draft while remaining scenarios and closed-book checks complete. No questions will be selected or discarded based on closed-book scores. Human-review CSV/HTML will be generated with empty reviewer/verdict fields. Automatic validation must pass before the full frozen 10-condition, sample2 experiment proceeds.
