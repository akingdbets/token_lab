> Historical generation report at `351041b`. The five grounding errors were subsequently corrected in a separate source-review change. Current validation and exact before/after edits: [grounding_fixes/REPORT.md](../grounding_fixes/REPORT.md). The generation-time counts and raw logs below remain historical.

# Personal ChatGPT/Codex generation result

20 actual GPT-6.1-Sol scenario drafts were generated, totaling 381 turns. The
first two were validated before the remaining18. Initial worktree was clean at
fdadcd4; the earlier API preparation and expired-key records are preserved.
No Codex adapter file had been completed before this continuation, so the new
isolated adapter was added without replacing those earlier files.

## Authentication/model/billing evidence

All20 native Codex sessions reported account type chatgpt, personal plan Plus,
resolved model gpt-6.1-sol and provider openai. This uses the existing VS Code
Codex login cache; no team .env, team key, replacement key or API-key login was
used. forced_login_method=chatgpt prevents switching to API-key authentication.
Subprocess environments exclude all API key/token/endpoint overrides.

The CLI is the VS Code extension's codex-cli 0.169.0-alpha.11.1. The system
instructions and user input are the frozen Spring Boot adaptation of
mt_scenario_gen_v3 (short hash 8211376b6d89). Requests are sent through native
Codex app-server turns, with the original repair prompt in the same session.
No project instructions were loaded; read-only sessions were used.

Logical session model gpt-6.1-sol is observed; a provider-served immutable
snapshot ID is not exposed and remains null. Seed, temperature and API output
limit are not observed/enforced here and remain null. Resolved reasoning effort
is low, as reported by the sessions. These are not claimed to reproduce all
API sampling settings exactly.

26 completed Codex turns were reported:20 initial generations and6 permitted
schema repairs. Native CLI usage (last usage per turn, without cumulative double
counting) totals input732,565 and output209,138 tokens, with293,760 cached input
and5,558 reasoning output tokens (subsets, not extra totals). These are native
Codex usage counters, not API billing. No separate API-key inference was made;
USD/API billing metadata is unavailable and is recorded as null, not invented.

## Validation result

- Schema:20/20 passed, using the unchanged scenario_v2 validator.
- Grounding:15/20 passed;5 drafts each have one outstanding grounding error.
- sb_v2_04 turn15: application/json is not present in the evidence/user text.
- sb_v2_07 turn8: cited static-content page is outside its dependency chain.
- sb_v2_09 turn7: same_doc_new_topic reuses DataSource Configuration.
- sb_v2_18 turn14: same_doc_new_topic reuses the introductory section.
- sb_v2_19 turn7: same_doc_new_topic reuses Gradually Replacing Auto-configuration.

The five drafts were not silently changed, excluded or regenerated. Existing
rules permit one schema repair but do not authorize extra regeneration for
failed grounding. They remain marked for human source review. None is final.
This is a generated, automatically checked draft dataset, not a claim that all
20 are ready for a formal experiment.

Type counts: new161, followup40, recall60, synthesis40, update40,
same_doc_new_topic40. All scenarios have19or20turns. Reference-answer history
lengths are16,198–19,733tokens; some are slightly below FastAPI's16,675lower end.
No unrelated/repeated documents or answer padding were added to inflate length.

The existing review tools produced381CSV/HTML rows, with80marked targets under
the existing seed20261128 rules. The five validation errors are also explicitly
listed in validation_errors.json and highlighted in each row's auto_check field;
reviewers must inspect them even if outside the random target sample. Human
labels are blank. The in-memory review annotations did not rewrite the drafts.

Closed-book gpt-6-luna/deepseek-flash and Replay were not executed because the
user prohibited separate paid API calls. Review sheets show these as not checked.

## Verification and artifacts

423 tests ran with zero failures/errors; one existing artifact class was
skipped. Tests used offline mode and blocked sockets. Frozen OpenWiki, FastAPI
scenarios, original manifests, source/compressor code and previous work remain
unchanged. Existing draft files are never overwritten by the adapter.

- ../codex_resume_report.json: complete per-scenario validation, metadata/lengths.
- generation_checks.json: attempts, exact errors and observed session/auth details.
- validation_errors.json: outstanding human-review issues.
- local_run_artifacts.json: hashes of complete local prompt/response/event logs.
- results/springboot_codex/: full raw prompts, requests, responses, events (ignored).
- docs/review/springboot_multiturn_v2_codex_review.csv and .html: review sheets.
- scripts/springboot_codex_generate.py: resumable generation, no API-key backend.
- scripts/springboot_codex_report.py and springboot_codex_review.py: local checks.

All previous files were preserved; this continuation adds files only. No main
merge or remote push was performed.
