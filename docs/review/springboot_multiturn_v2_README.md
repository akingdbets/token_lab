# Spring Boot multiturn-v2 review — pending actual generation

No review rows exist yet: the OpenAI generator credential expired before any
scenario was generated. CSV/HTML with invented or empty scenario rows have not
been labelled as a completed review sheet.

After both generation stages and both closed-book checks, run:

```bash
TIKTOKEN_CACHE_DIR=/private/tmp/tokenlab-tiktoken \
  /Users/jeonkangmu/Desktop/token_lab/.venv/bin/python \
  scripts/springboot_multiturn_v2.py review \
  --env-file /Users/jeonkangmu/Desktop/token_lab/.env
```

This reuses review_targets.mark (seed 20261128, unchanged 10% sampling rules),
review_sheet and scenario_report. Expected output:

- `docs/review/springboot_multiturn_v2_review.csv`
- `docs/review/springboot_multiturn_v2_review.html`
- `docs/experiments/springboot_multiturn_v2/review_counts.json`
- `docs/experiments/springboot_multiturn_v2/scenarios_report.md`

Human labels remain blank: standalone_same_fact, alt_judge_label, verdict,
memo, reviewer. Human review is separate; scripts never set final status.
Automatic schema/grounding checks, suspect flags and two closed-book kinds will
be shown, with user-origin alternative evidence labelled correctly.
