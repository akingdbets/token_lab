# Spring Boot multiturn-v2: actual API generation drafts

20 scenarios, 382 turns, 826 key facts (105 setup / 721 main), all `draft`.

Generated through the existing `src/multiturn/scenario_gen.py` CLI and real Answer API calls requesting `gpt-6.1-sol`. The actual response model field was `gpt-6.1-sol`; an underlying immutable snapshot ID is unavailable. The v3 prompt differs only in domain/language examples. No Codex CLI backend was used.

**Not a final approved evaluation set.** All schema checks pass, but 9 grounding errors remain across 6 scenarios. Additional semantic scoring issues include document property knowledge embedded in user/setup facts. No generated questions, answers, facts, citations, or dependencies were manually edited to force validation to pass. Closed-book was explicitly held by the user; Replay was not run.

The previous Codex-generated 20-scenario/381-turn candidate remains unchanged in `../springboot-multiturn-v2/` with its audit/review history.

See [the full report](../../../docs/experiments/springboot_multiturn_v2/api_regeneration/REPORT.md), [validation](../../../docs/experiments/springboot_multiturn_v2/api_regeneration/validation.json), and [human review page](../../../docs/experiments/springboot_multiturn_v2/api_regeneration/human_review.html). The review page starts with blank human verdicts. Raw API requests/responses are preserved locally under ignored `results/` paths indexed by the report's artifact manifest.
