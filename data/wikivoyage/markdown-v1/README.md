# Audited Wikivoyage Markdown, policy v1

This directory is an audit artifact. Experimental Markdown is in `data/openwiki/wikivoyage-en/`. Original PR #81 wikitext remains unchanged in `data/wikivoyage/en/`.

Copyright Wikivoyage contributors, CC BY-SA 4.0: https://creativecommons.org/licenses/by-sa/4.0/ . Source article/permanent-revision/history attribution links for every derived page are in its source record and in the original manifest. No image files are included.

`manifest.json` lists all 1,159 converted pages, including two quality-rejected sources held under `quarantine/`. Only the 1,157 eligible pages are in the experimental corpus. Never add quarantine files to an evaluation bundle by globbing this audit directory.

`01.json.gz` … `50.json.gz` are deterministic gzip-compressed JSON, not large runtime logs. Each contains:

- Original page ID, revision, timestamps, contributor/history links and source SHA256.
- Policy SHA256, template dispositions, excluded display/editorial intervals and reasons.
- Exhaustive, disjoint original character blocks, hashes, rendered text and retained lexical atoms.
- Per-page mappings from Markdown character intervals to original source blocks and rendered subintervals.

Offsets are Unicode character offsets `[start,end)`; hashes are SHA256 of UTF-8 bytes. A long original AST block can map to multiple Markdown pages. Its source interval is intentionally shared, while its rendered intervals form a nonoverlapping, complete partition. Reconstruct original source using `blocks`, not by concatenating page source ranges. This avoids interpreting repeated provenance as duplicated guide content. `source_line_start/end` locates each original block; `atoms` provides finer source positions for retained prose/field values.

To inspect:

```python
import gzip, json
from pathlib import Path
record = json.loads(gzip.decompress(Path('data/wikivoyage/markdown-v1/01.json.gz').read_bytes()))
```

The source quality gate rejects disambiguation/extra-region overviews and requires 500 readable tokens plus three level-2 topics. It is applied without compression or answer-accuracy results. Queenstown and Patagonia remain available as original and quarantined Markdown, with all rejection reasons recorded.

Unknown templates retain names and explicit non-display parameter values with an **Unexpanded template** label. They are not equivalent to live MediaWiki transclusion. Do not infer hidden dates, conversions, or climate-month meanings from an unresolved template when creating future evidence.

Build/validation instructions, measurements and limitations: `docs/analysis/wikivoyage-markdown/REPORT.md`.
