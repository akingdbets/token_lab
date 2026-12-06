# Frozen Spring Boot replay

This adapter pins the conditions in `docs/experiments/FROZEN_SET.md` and calls
`src/multiturn/replay.py`. It does not replace compressors, grading, response
caching, reference generation, or bootstrap implementation.

The `.env` at the repository root supplies existing `ANSWER_*`, `JUDGE_*`, and
`EMBED_*` connection settings. The adapter pins the requested models, tokenizer,
corpus, seed, and replay arguments. It does not print credentials. Ollama must
serve the existing `bge-m3` model at the configured endpoint.

Use the project Python environment (set `TOKENLAB_PYTHON` for the shell wrapper):

```sh
export TOKENLAB_PYTHON=/path/to/token_lab/.venv/bin/python
"$TOKENLAB_PYTHON" scripts/experiments/springboot_preflight.py
"$TOKENLAB_PYTHON" scripts/experiments/springboot_frozen.py --estimate-only
caffeinate -i "$TOKENLAB_PYTHON" -u scripts/experiments/springboot_frozen.py --references-only --resume 20261201-014700
"$TOKENLAB_PYTHON" scripts/experiments/springboot_reference_audit.py 20261201-014700
caffeinate -i "$TOKENLAB_PYTHON" -u scripts/experiments/springboot_frozen.py --resume 20261201-014700
"$TOKENLAB_PYTHON" scripts/experiments/springboot_progress.py 20261201-014700
"$TOKENLAB_PYTHON" scripts/experiments/springboot_cost.py 20261201-014700
"$TOKENLAB_PYTHON" scripts/experiments/springboot_annotations.py
"$TOKENLAB_PYTHON" scripts/experiments/springboot_analyze.py 20261201-014700
```

`springboot_run.sh RUN_ID` sequences preflight, estimation, references, reference
audit, and replay. macOS `caffeinate -i` prevents idle sleep during API execution.
The tokenizer uses a writable temporary cache by default; `TIKTOKEN_CACHE_DIR`
can select a persistent cache.

The schema and grounding checks run against the unchanged main code. Four
main-checker failures involve exact dotted Spring properties written as nested
YAML in reachable source pages. `yaml_grounding.py` is the exact structural
witness helper from PR #76, used only by this separate validation adapter; it
does not modify model context or compressor behavior. Both raw checker errors
and the page/line witnesses are preserved.

`springboot_reference_audit.py` requires 20 reference files, 382 answers and
complete boolean fact grades, and then verifies their SHA-256 on subsequent
calls. `springboot_analyze.py` rejects incomplete/duplicated trial grids or
missing fact grades before creating publication tables. It uses the existing
`multiturn.mt_stats` bootstrap functions, with 10,000 iterations and seed 42.

The existing Closed-book annotations used for sensitivity analysis are extracted
read-only from PR #76's `closed_book_api/scored_scenarios/`; removing only the two
Closed-book fields must reproduce each original evaluation JSON exactly. The
original input has no `review.flags.grounded_memory` markers, so excluding the
10 existing grounded-correct turns is separately labelled. Annotations and
provenance are preserved in the aggregate JSON and local preflight directory;
no Closed-book calls or dataset edits are performed.

Raw `results/` logs, reference trajectories and SQLite caches remain local under
the repository's existing ignore policy. The analyzer always saves a numerical report draft in the run directory and preserves
an already reviewed publication report and same-run audit annotations. The final
narrative is reviewed against the recorded trial and trajectory evidence.
Publication artifacts are under
`docs/results/`. Usage-based costs use the repository's frozen prices and are
not provider invoices; experimental trial totals include response-cache reuse,
whereas the cost audit counts unique successful cached API responses.
