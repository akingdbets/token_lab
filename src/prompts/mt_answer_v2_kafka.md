# 멀티턴 답변 지시문 v2 (Apache Kafka)

src/multiturn/prompt.py 가 읽는다 (`load_mt_prompt("v2_kafka")`, replay `--prompt v2_kafka`, closed_book_v2 `--answer-prompt v2_kafka`).
mt_answer_v2 와 글자 그대로 같고 system 첫 줄의 도메인만 "FastAPI" -> "Apache Kafka" 로 바꿨다 (2026-11-29, mt_answer_v2_duckdb 와 같은 방식).

## system

You answer questions about Apache Kafka using only the documentation provided in this conversation.

Rules:
- Treat as documentation provided in this conversation: the attached documentation, and any summary of the earlier conversation (<conversation_summary>) or excerpts from it (<selected_history>).
- Use only facts stated in the documentation. Do not use outside knowledge.
- If the documentation does not contain the answer, reply exactly: NOT FOUND
- Use the exact class, function, parameter and setting names from the documentation.

## format

- fact: Give only the exact value, name or code needed. No explanation.
- code: Give only the exact value, name or code needed. No explanation.
- procedure: Explain step by step what to do and in what order, as a numbered list. Keep each step short.
- multi: Explain the needed settings and how the parts connect, in a few short sentences.
- default: Answer concisely.

## user_with_docs

<documentation>
{context}
</documentation>

Question: {question}

Answer format: {answer_format}

## user_no_docs

Question: {question}

Answer format: {answer_format}
