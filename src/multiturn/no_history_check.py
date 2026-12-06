"""
앞 턴 없이 풀리는지 검사 (no-history). depends_on 이 있는 턴만 본다.

    python src/multiturn/no_history_check.py data/evalsets/kafka-multiturn-v2/kafka_v2_*.json \
        --answer-prompt v2_kafka [--dry-run] [--workers 4]

- 실험에서 그 턴에 보내는 메시지에서 대화 기록만 뺀다: system + 이 턴의 user 메시지
  (prompt.user_message: 원래 question + 이 턴에 첨부한 evidence_pages 문서). standalone_question 이 아니라 question 을 쓴다.
- 답변 모델·채점은 closed_book_v2 와 같다 (gpt-6-luna, fact_judge_v3 per_fact, accept_alternatives).
  correct = setup 태그를 뺀 key_fact 정확도 1.0 → "앞 턴 없이 풀림".
- 시나리오 JSON 은 바꾸지 않는다. 결과는 results/no_history_v2/<run_id>/ (rows.jsonl, summary.json).
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from config import CFG  # noqa: E402
from multiturn.closed_book_v2 import (ANSWER_MODEL, JUDGE_VERSION, _alternatives, _usd,  # noqa: E402
                                      main_accuracy, make_llms)


def messages(t, prompt, corpus):
    return [{"role": "system", "content": prompt.system},
            {"role": "user", "content": prompt.user_message(t, corpus)}]


def check_turn(t, answer, judge, prompt, corpus):
    from grader import grade_answer_accuracy, is_not_found_answer
    res = answer.chat(messages(t, prompt, corpus))
    resp = (res.text or "").strip()
    g = grade_answer_accuracy(t["question"], t["answer"], t["key_facts"], resp, judge, mode="per_fact",
                              judge_version=JUDGE_VERSION, alternatives=_alternatives(t))
    r = {"accuracy": g.answer_accuracy, "fact_results": [x.satisfied for x in g.fact_results]}
    return {"response": resp, "not_found": is_not_found_answer(resp), "empty": not resp,
            "accuracy": g.answer_accuracy, "accuracy_main": main_accuracy(t, r), "fact_results": r["fact_results"],
            "judge_skipped": g.judge_skipped, "prompt_tokens": res.prompt_tokens,
            "completion_tokens": res.completion_tokens, "finish_reason": res.finish_reason, "model": res.model,
            "judge_prompt_tokens": g.judge_prompt_tokens, "judge_completion_tokens": g.judge_completion_tokens}


def main(argv=None):
    ap = argparse.ArgumentParser(description="앞 턴 없이 풀리는지 검사 (depends_on 이 있는 턴)")
    ap.add_argument("scenarios", nargs="+")
    ap.add_argument("--answer-prompt", default="v2", help="src/prompts/mt_answer_<버전>.md (Kafka 는 v2_kafka)")
    ap.add_argument("--workers", type=int, default=1)
    ap.add_argument("--dry-run", action="store_true", help="대상 턴 수와 입력 토큰만 센다 (API 호출 없음)")
    a = ap.parse_args(argv)
    from concurrent.futures import ThreadPoolExecutor

    from corpus import load_corpus
    from llm import count_tokens
    from multiturn.prompt import load_mt_prompt
    prompt, corpus = load_mt_prompt(a.answer_prompt), load_corpus()
    scenarios = [json.loads(Path(p).read_text(encoding="utf-8")) for p in a.scenarios]
    targets = [(s, t) for s in scenarios for t in s["turns"] if t["depends_on"]]
    if a.dry_run:
        tokens = sum(count_tokens(m["content"]) for _, t in targets for m in messages(t, prompt, corpus))
        print(json.dumps({"turns": len(targets), "input_tokens": tokens, "tokenizer": CFG.tokenizer}, ensure_ascii=False))
        return
    run_id = datetime.now().strftime("%Y%m%d-%H%M%S")
    out_dir = CFG.results_dir / "no_history_v2" / run_id
    out_dir.mkdir(parents=True, exist_ok=True)
    answer, _ = make_llms()

    def one(s):
        ans, jud = make_llms()
        rows = []
        for t in s["turns"]:
            if t["depends_on"]:
                r = check_turn(t, ans, jud, prompt, corpus)
                rows.append({"scenario_id": s["scenario_id"], "turn": t["turn"], "turn_type": t["turn_type"],
                             "depends_on": t["depends_on"], "solved_without_history": r["accuracy_main"] == 1.0, **r})
        print(f"{s['scenario_id']}: {sum(r['solved_without_history'] for r in rows)}/{len(rows)} 앞 턴 없이 풀림", flush=True)
        return rows

    with ThreadPoolExecutor(max_workers=max(1, a.workers)) as ex:
        rows = [r for part in ex.map(one, scenarios) for r in part]
    with open(out_dir / "rows.jsonl", "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    ans_usd, judge_usd = _usd(rows)
    out = {"run_id": run_id, "turns": len(rows), "solved_without_history": sum(r["solved_without_history"] for r in rows),
           "answer_usd_nocache": ans_usd, "judge_usd_nocache": judge_usd, "answer_model": ANSWER_MODEL,
           "settings": answer.sampling_info(), "answer_prompt": [f"mt_answer_{prompt.version}", prompt.sha256],
           "judge_version": JUDGE_VERSION, "scenarios": [s["scenario_id"] for s in scenarios]}
    (out_dir / "summary.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
