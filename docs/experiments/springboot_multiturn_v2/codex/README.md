# Personal Codex generation continuation

The API-key run at fdadcd4 is historical. Do not renew or use its team key.
This continuation uses the VS Code installation's Codex CLI app-server and its
shared cached ChatGPT login, with `forced_login_method="chatgpt"`. The observed
account type is ChatGPT, personal plan Plus. Credential files and .env are not
read/copied by this adapter; only Codex itself uses its normal login cache.

The subprocess environment is allowlisted (HOME/PATH/user/locale/temp/CODEX_HOME),
excluding all API keys, access-token overrides, provider URLs and proxies. Each
session verifies personal-plan ChatGPT auth and the resolved exact model
`gpt-6.1-sol` / provider `openai` before inference; no fallback is implemented.

`springboot_codex_generate.py` reuses load_gen_prompt/build_messages/parse_json
and unchanged validate_scenario_v2/check_grounding_v2. The existing Spring Boot
v3 system text is passed as baseInstructions, the original user text as the first
turn, and the original repair text as at most one further user turn. Ephemeral,
read-only sessions have no project instruction sources and cannot approve tools.
The original FastAPI and frozen Spring Boot inputs are not rewritten.

API seed, temperature and output-token limit are not enforceable/observed through
this interface and are recorded as null, not as equivalent API settings. Native
resolved reasoning effort is recorded from thread/start. Native Codex usage is
retained only when emitted; it is not API billing usage. No provider-served
snapshot ID or USD charge is inferred. The logical resolved session model and
requested model are recorded separately from an unavailable served snapshot.

Prompts, exact requests, native event stream, final responses, session/auth
summaries and checks are under ignored `results/springboot_codex/<run>/`.
Account email/tokens are not included in summaries. No previous run is overwritten.

Commands (do not provide --env-file or API credentials):

```bash
TIKTOKEN_CACHE_DIR=/private/tmp/tokenlab-tiktoken \
  /Users/jeonkangmu/Desktop/token_lab/.venv/bin/python \
  scripts/springboot_codex_generate.py --stage samples
# Only after the two real samples have zero schema/grounding errors:
TIKTOKEN_CACHE_DIR=/private/tmp/tokenlab-tiktoken \
  /Users/jeonkangmu/Desktop/token_lab/.venv/bin/python \
  scripts/springboot_codex_generate.py --stage remaining --workers 3
TIKTOKEN_CACHE_DIR=/private/tmp/tokenlab-tiktoken \
  /Users/jeonkangmu/Desktop/token_lab/.venv/bin/python \
  scripts/springboot_codex_report.py
```

Closed-book gpt-6-luna and deepseek-flash calls and Replay are intentionally not
run. Drafts are not final human-reviewed datasets. Old API status reports are
retained as historical evidence; codex_resume_report.json describes this run.

Official authentication reference: https://learn.chatgpt.com/docs/auth
CLI and IDE share cached login; ChatGPT login is distinct from API-key billing.
