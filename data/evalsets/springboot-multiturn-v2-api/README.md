# Spring Boot multiturn-v2: API evaluation candidate (draft)

Current corrected candidate: **20 scenarios, 382 turns, 841 key facts (105 setup / 736 main)**, all `draft`. The API-generated baseline at `cbd9caf7f41d71a38debe60ef03eb33ee9994552` had 826 facts. Offline minimal corrections added 15 independent document facts; questions, answers, turn protocol, bundle attachments/dependencies, entities and generation metadata remain unchanged. One explicitly documented alternative was added.

Generated through the existing `src/multiturn/scenario_gen.py` CLI and actual Answer API calls requesting `gpt-6.1-sol`. The response model field was `gpt-6.1-sol`; an immutable underlying snapshot ID is unavailable. Original requests/responses and generation history were not rewritten.

**Not final-approved.** Schema checks pass, but **8 grounding errors remain across 5 scenarios** under the unchanged rules. One of the original 9 errors was corrected by restoring a literal Markdown escape. Remaining YAML identifier representation, document access and same-section protocol issues need explicit design/review decisions; identifiers were not deleted and validators were not relaxed to manufacture a pass. Other scoring-scope issues remain in the review report. Closed-book, Judge, Replay and any additional API calls were not run during corrections.

Use the [current correction report](../../../docs/experiments/springboot_multiturn_v2/api_corrections/REPORT.md), [current validation](../../../docs/experiments/springboot_multiturn_v2/api_corrections/validation.json), and [current human review page](../../../docs/experiments/springboot_multiturn_v2/api_corrections/human_review.html). Human verdicts start blank in a separate revision namespace.

The [API generation report](../../../docs/experiments/springboot_multiturn_v2/api_regeneration/REPORT.md) and its validation/output-integrity records are frozen historical evidence for the original commit, not the corrected files. See `api_corrections/changes.json` for every before/after edit.

The previous Codex-generated 20-scenario/381-turn candidate remains unchanged in `../springboot-multiturn-v2/` with its separate audit/review history. It is not mixed into this candidate.
