# English Wikivoyage revision-source snapshot

Collected 2026-12-03, 12:16–12:18 Asia/Seoul (03:16–03:18 UTC) via the free official MediaWiki Action API. The 50 predeclared destinations are in `selection.json`; ten in each broad region, chosen for geographic coverage before collection or compression measurements. This is a convenience sample, not a representative random sample.

`raw/01.wiki` … `raw/50.wiki` are the unmodified UTF-8 revision-slot **wikitext**, including links, formatting, listings, comments, templates, file references and coordinates. No images were downloaded. These are source documents, not rendered HTML or finalized experimental Markdown. Templates are not expanded; the recorded page revision does not pin transcluded template revisions.

`manifest.json` provides the requested and resolved title, page ID, revision and parent ID, revision timestamp, collection timestamp, original/permanent/history URLs, API source SHA1, local SHA256, byte count, licence and contributor attribution for every file. Redirects and title normalization are recorded. `selection_sha256` locks the original selection. The collector fails on missing pages, content/hash mismatch, non-mainspace pages, or a changed selection. It resumes without overwriting already verified snapshots.

Two short pages were retained instead of silently replaced: Patagonia is an extra-region overview linking to Argentina/Chile guides; Queenstown is a disambiguation page. The other 48 pages are guide candidates, not yet fact-checked or approved evaluation material. This collection does not generate questions, answers or evaluation sets.

## Attribution and reuse

Copyright © Wikivoyage contributors. Text in `raw/` is distributed under **Creative Commons Attribution-ShareAlike 4.0 International**, https://creativecommons.org/licenses/by-sa/4.0/ . Each article's original and edit-history URL in `manifest.json` identifies its source and contributors. The revision-source text has not been modified. Splitting metadata refers to exact original character spans and does not alter that text.

Official guidance: [Copyleft](https://en.wikivoyage.org/wiki/Wikivoyage:Copyleft) and [How to re-use Wikivoyage guides](https://en.wikivoyage.org/wiki/Wikivoyage:How_to_re-use_Wikivoyage_guides). Linked images have separate licences; their files are not included in this snapshot. The dataset notice does not relicense the repository's application code.

## Reproduction

Use Python 3.12 and the repository dependencies (`tiktoken 0.14.0` used for these measurements). No LLM, Hugging Face model or embedding server is required. The local o200k_base tokenizer cache must already exist for fully offline execution.

```sh
# Online collection/resume; calls only the official Wikivoyage API, not an LLM.
PYTHONPATH=src python -m wikivoyage collect --root data/wikivoyage/en
# To reconstruct in a fresh directory, copy selection.json there and pass
# --pinned-manifest data/wikivoyage/en/manifest.json. This requests exact revision IDs.

# Offline integrity, source structure, lossless section spans and token counts.
PYTHONPATH=src python -m wikivoyage analyze
PYTHONPATH=src TOKENIZER=tiktoken:o200k_base HF_HUB_OFFLINE=1 python -m wikivoyage_compare
TOKENIZER=tiktoken:o200k_base HF_HUB_OFFLINE=1 python -m unittest discover -s tests -p 'test_wikivoyage*.py'

# Analysis-only dependency on PR #80, not merged or modified by PR #2.
# If absent locally: git fetch origin analysis/overflow-offline
# Inspect or reproduce using the exact pinned source, checked by SHA256 at runtime.
git show cdb011e4f2bffca769834bef1f32bf6d3465a6db:src/multiturn/overflow_offline.py > /tmp/tokenlab-pr80-overflow.py
PYTHONPATH=src TOKENIZER=tiktoken:o200k_base HF_HUB_OFFLINE=1 python -m wikivoyage_overflow --pr80-tool /tmp/tokenlab-pr80-overflow.py
```

The original source stays in this directory. Derived measurements and the suitability assessment are in `docs/analysis/wikivoyage/`. Section offsets are Python Unicode character offsets `[start,end)`; section hashes are SHA256 of the corresponding UTF-8 bytes. Never concatenate parent section ranges with child ranges. The recorded disjoint chunks reconstruct the original exactly; oversized indivisible sections are reported, not truncated. A 4,000-token diagnostic target does not alter FROZEN_SET or imply a new evaluation budget.
