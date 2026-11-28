# Spring Boot multiturn-v2 — generation pending

**Status: 0/20 generated. OpenAI authentication is blocked by an expired key.**
There are no scenario JSON files here. No placeholder or Codex/Claude-authored
scenario is presented as a gpt-6.1-sol result.

The frozen corpus is `data/openwiki/springboot-en/` (OpenWiki commit `14c382a`,
Spring Boot v4.2.0, source SHA `3a36e91f4d92d2e5986092baf8fa1e4848098f01`).
The independent 20-bundle plan, configuration, exact prompt hashes and current
blocking status are in `docs/experiments/springboot_multiturn_v2/`.

Required roles: scenario generator **gpt-6.1-sol**, closed-book answer
**gpt-6-luna**, judge **deepseek-flash**, grading **fact_judge_v3** per_fact.
Answer instructions are the unchanged mt_answer_v2 rules with only its domain
phrase adapted from FastAPI to Spring Boot and a separately recorded hash.

Generation must proceed as two samples, source/schema validation, then eighteen
remaining scenarios. Same v2 validators and one schema-repair request maximum;
no grounding/performance-based regeneration or rule relaxation. Every generated
scenario remains `draft` until separate human review. Setup facts are scored
separately; closed-book hits are recorded, not excluded.

No FastAPI dataset, OpenWiki file, original manifest or existing result changed.
No compressor experiment was run. See the experiment directory's README for
exact staged resume commands and outstanding completion criteria.
