# Spring Boot multiturn-v2 — 20 draft scenarios / 381 turns

Generation is complete. The original personal ChatGPT/Codex generation recorded
`gpt-6.1-sol`; no immutable provider snapshot was exposed (`served_model=null`).
Generation and repair history are preserved in `docs/experiments/springboot_multiturn_v2/`.

All 20 scenarios remain **draft**. Automated validation and AI crosschecks are
not human verdicts or final approval. The crosscheck corrections do not regenerate
questions/answers and use no paid API, closed-book or Replay calls.

The frozen OpenWiki is `data/openwiki/springboot-en/`: Spring Boot v4.2.0,
source SHA `3a36e91f4d92d2e5986092baf8fa1e4848098f01`.
Use `scripts/springboot_crosscheck.py` for the current source/schema checks and
`docs/experiments/springboot_multiturn_v2/crosscheck_fixes/REPORT.md` for all 111
issue dispositions, exact before/after values and unresolved design questions.

**Known unresolved:** U-008 (sb_v2_09 T0) still masks the DataSource URL property
inside setup. Adding the direct URL evidence conflicts with T7's different-heading
rule. Structural validation passes but this semantic scoring defect is not closed.
Thirty priority-4 design/analysis decisions also remain pending, including approval
of the prior meaning changes at sb_v2_09 T0, sb_v2_18 T14 and sb_v2_19 T4.

The original 234-target human review package is a frozen pre-correction snapshot;
its fingerprint must not be used to apply labels to the corrected drafts. No human
labels have been automatically filled. Review current patch/audit records first.

Scoring remains the unchanged FastAPI v2 `fact_judge_v3` per_fact interface, with
`source=doc/user`, alternatives and setup excluded from main accuracy. Added/split
facts change the denominator: compare old/new fact and setup counts in validation.json.
Actual paid judge behavior, closed-book and Replay remain untested in this step.
