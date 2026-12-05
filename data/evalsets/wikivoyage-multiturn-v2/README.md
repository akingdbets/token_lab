# Wikivoyage formal multiturn v2

Formal generation uses PR #82's immutable Markdown corpus, `gpt-6.1-sol`, the existing v3 schema/repair policy, and a domain-only prompt variant. No preliminary performance experiment is used. Target: 20 scenarios of about 19 turns, eight pages each; 48 original guides represented across five regions.

Pre-registration: `docs/analysis/wikivoyage-eval/pre_registration.json` and `docs/experiments/wikivoyage_multiturn_v2/bundles.json`. Selection uses source safety, topic/geographic coverage and document token size, never answer accuracy. Pages whose mapped AST blocks intersect any unresolved template are ineligible as generation evidence.

Generation is draft until automatic checks and both closed-book modes finish. Closed-book correct answers are annotated and never used to remove questions. Human review is **not performed**; no reviewer or verdict is fabricated. Original requests, responses, usage and response cache are kept under the ignored private run directory; public validation and compact evidence provenance link page IDs, revisions, original spans and hashes.

Wikivoyage evidence quotations and derived data: CC BY-SA 4.0, Wikivoyage contributors; attribution/history links are in `data/wikivoyage/en/manifest.json` and PR #82's audit files. No images or secret keys are included.

Final automatic generation and checks are complete:20 scenarios/380 turns/765 key facts; zero schema or grounding errors,380 unique questions,760 closed-book checks. Knowledge105/380, grounded1/380; every question retained. Human review remains **0/380**, status draft. The full experiment uses the immutable file/corpus hashes recorded in `docs/analysis/wikivoyage-eval/dataset_manifest.json`.
