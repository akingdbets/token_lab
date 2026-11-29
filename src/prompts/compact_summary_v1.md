# 대화 기록 압축(compaction) 요약 지시문 v1

src/multiturn/history_compressors/summary.py 의 SummaryKeepUser(summary_keep_user)가 읽는다. `## ` 제목 아래 내용만 쓰고 이 머리말은 무시한다.
실무의 대화 압축(OpenAI compaction 의 사용자 메시지 원문 보존, Claude Code compaction 의 구조화 요약)을 본뜬다.
내용을 고치면 이전 결과와 비교할 수 없으므로 새 버전 파일(compact_summary_v2.md)을 만든다.

- 요약기는 밀려난 과거 턴의 원문(사용자 메시지·첨부 문서·답변)과, 있으면 직전 요약만 받는다.
  현재 턴 질문, 정답, key_facts, key_entities 는 받지 않는다 (질문에 맞춘 요약이 아니라 일반 요약).
- 과거 사용자 질문 줄은 요약과 별도로 원문으로도 남는다.
- `{previous}` 는 직전 요약이 있을 때만 `previous_block` 틀로 채우고, 없으면 빈 문자열이다.
- `{turns}` 는 "### Turn N" 아래 [user] / [assistant] 원문을 이어 붙인 것이다.
- `{target_tokens}` 는 비율 예산에서 과거 질문 줄과 최근 턴 몫을 뺀 값이다 (상한 없음, 200 미만이면 요약하지 않음).

## system

You compact the earlier part of a technical conversation about the FastAPI documentation. Your summary replaces the attached documents and the assistant answers of those turns.

The user's past questions are kept in the history separately, word for word. Do not repeat or restate them in the summary. Record values the user set only as a change history (old value -> new value).

Write the summary under these four headings, in this order:

1. Change history of user-set values
   - Only values, names or settings the user later changed: old -> new with both turns, e.g. "item ID ceiling: 731 (turn 3) -> 947 (turn 4)". The latest value is the current one.
   - Do not list values that were never changed (they are in the kept user questions). Write "none" if nothing was changed.
2. Key facts from the documentation
   - Facts a later question could ask about: settings, defaults, numbers, status codes, versions, step orders, conditions, exceptions and negations.
   - Copy API, class, function, parameter and setting names, code identifiers, numbers and default values exactly as written. Do not paraphrase them.
3. Decisions and conclusions of earlier answers
   - What the assistant concluded or recommended in each answer, with the code identifiers it used. If an answer was NOT FOUND, say so; do not invent its content.
4. Open requests
   - Anything the user asked for that has not been answered yet. Write "none" if there is nothing.

Rules:
- Mark where each item came from with its turn number, e.g. "(turn 3)". Keep the turn marks of items taken from a previous summary.
- Do not add guesses, explanations or facts that are not in the input.
- Use compact bullet lists.

## previous_block

Previous summary of even earlier turns (merge it into the new summary under the same four headings, keep its turn marks):

{summary}

## user

Target length: at most {target_tokens} tokens.

{previous}Earlier conversation turns to compact:

{turns}

Write the summary in at most {target_tokens} tokens.
