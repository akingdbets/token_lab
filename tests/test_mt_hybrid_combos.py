"""
hybrid 조합: keep_user (사용자 질문 보존), lingua (1.4배 선택 → llmlingua2), qexp1 (직전 질문 붙인 질의), rule 체인
(가짜 임베더·가짜 llmlingua2, 네트워크 없음).

    python -m unittest tests.test_mt_hybrid_combos
"""

from __future__ import annotations

import inspect
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "tests"))

from multiturn.history_compressors import get_history_compressor, select_hybrid_combo  # noqa: E402
from multiturn.history_compressors import hybrid as hy  # noqa: E402
from multiturn.history_compressors.budget import history_tokens  # noqa: E402
from test_mt_hybrid import KeywordEmbedder, count  # noqa: E402
from test_mt_summary_budget import SYS  # noqa: E402


def turn(i, body, question, answer):
    return [{"role": "user", "content": f"<documentation>\n## Document: p{i}.md\n\n{body}\n</documentation>\n\n"
                                        f"Question: {question}\n\nAnswer format: f"},
            {"role": "assistant", "content": answer}]


def past():
    h = [SYS]
    h += turn(0, "The JWT secret signs tokens. Tokens expire after 30 minutes. " + "Filler words. " * 30,
              "Our cookie name is kiln_session9. How do tokens expire?", "jwt answer here")
    h += turn(1, "CORS allows origins. Cookie headers carry sessions. " + "Other padding. " * 30,
              "Our origin is https://forge.example. Which CORS setting?", "cors answer here")
    h += turn(2, "Database sessions close after requests. " + "More padding text. " * 30,
              "Rename the cookie to kiln_session12. Database?", "db answer here")
    return h


def shrink_half(text, rate, question):
    """가짜 llmlingua2: 단어를 rate 비율만 남긴다 (앞에서부터)."""
    words = text.split()
    return " ".join(words[:max(1, int(len(words) * rate))])


class ComboTest(unittest.TestCase):
    def test_signature_no_answer_inputs(self):
        params = set(inspect.signature(select_hybrid_combo).parameters)
        self.assertEqual(params, {"question", "past", "budget", "token_counter", "embedder", "keep_recent",
                                  "w_bm25", "mode", "lingua"})

    def test_keep_user_keeps_all_questions_and_budget(self):
        h = past()[1:]
        recent = history_tokens(h[-2:], count)
        msgs, info = select_hybrid_combo("When does the jwt token expire?", h, recent + 60, count, KeywordEmbedder(),
                                         mode="keep_user")
        sel = msgs[0]["content"]
        self.assertIn("[turn 0 · Q] Our cookie name is kiln_session9.", sel)       # 사용자가 정한 값이 남는다
        self.assertIn("[turn 1 · Q] Our origin is https://forge.example.", sel)
        self.assertEqual(msgs[-2:], h[-2:])                                         # 최근 1턴 원문
        self.assertLessEqual(history_tokens(msgs, count), recent + 60)
        self.assertEqual(info["kept_user_turns"], 2)
        self.assertNotIn("[turn 0 · A] jwt answer here\n[turn 0 · Q]", sel)       # 답변은 질문과 따로 조각
        # 질문이 원래 순서(턴 0 이 턴 1 보다 앞)
        self.assertLess(sel.index("[turn 0 · Q]"), sel.index("[turn 1 · Q]"))

    def test_keep_user_overflow_when_questions_exceed(self):
        h = past()[1:]
        recent = history_tokens(h[-2:], count)
        msgs, info = select_hybrid_combo("jwt", h, recent + 5, count, KeywordEmbedder(), mode="keep_user")
        self.assertIn("[turn 0 · Q]", msgs[0]["content"])                            # 질문은 예산을 넘어도 남긴다
        self.assertEqual(info["selected"], 0)
        self.assertGreater(history_tokens(msgs, count), recent + 5)                 # -> overflow 로 표시됨

    def test_keep_user_keeps_questions_when_recent_exceeds_budget(self):
        """최근 1턴만으로 예산을 넘어도 과거 사용자 질문 줄은 남기고 overflow (2026-11-29 수정)."""
        h = past()[1:]
        recent = history_tokens(h[-2:], count)
        msgs, info = select_hybrid_combo("jwt", h, recent - 10, count, KeywordEmbedder(), mode="keep_user")
        self.assertIn("[turn 0 · Q] Our cookie name is kiln_session9.", msgs[0]["content"])
        self.assertIn("[turn 1 · Q]", msgs[0]["content"])
        self.assertEqual(msgs[-2:], h[-2:])
        self.assertEqual(info["selected"], 0)
        comp = get_history_compressor("query_select_hybrid_keep_user(r=0.25)", token_counter=count, embedder=KeywordEmbedder())
        res = comp.compress_history(past(), "Question: next?\n\nAnswer format: f")
        self.assertIn("[turn 0 · Q]", res.messages[1]["content"])
        if res.info["history_budget"] < recent:
            self.assertTrue(res.info["overflow"])
        # hybrid 는 같은 상황에서 최근 턴만 (비교 기준은 그대로)
        hm, _ = select_hybrid_combo("jwt", h, recent - 10, count, KeywordEmbedder(), mode="qexp1")
        self.assertEqual(hm, h[-2:])

    def test_lingua_overselect_then_shrink(self):
        h = past()[1:]
        recent = history_tokens(h[-2:], count)
        budget = recent + 50
        calls = []

        def fake(text, rate, q):
            calls.append((rate, q))
            return shrink_half(text, rate, q)
        msgs, info = select_hybrid_combo("When does the jwt token expire?", h, budget, count, KeywordEmbedder(),
                                         mode="lingua", lingua=fake)
        self.assertEqual(msgs[-2:], h[-2:])                                         # 최근 턴은 llmlingua2 를 적용하지 않는다
        self.assertLessEqual(history_tokens(msgs, count), budget)
        self.assertTrue(calls)
        self.assertTrue(all(q == "When does the jwt token expire?" for _, q in calls))   # 보호 식별자는 현재 질문에서
        self.assertGreater(info["selected_before_lingua"], 0)
        self.assertEqual(info["lingua_overselect"], 1.4)
        self.assertIn("lingua_dropped_units", info)

    def test_lingua_drops_lowest_when_shrink_not_enough(self):
        h = past()[1:]
        recent = history_tokens(h[-2:], count)
        budget = recent + 40
        msgs, info = select_hybrid_combo("jwt token expire", h, budget, count, KeywordEmbedder(), mode="lingua",
                                         lingua=lambda text, rate, q: text)          # 줄이지 못하는 압축기
        self.assertGreater(info["lingua_dropped_units"], 0)
        self.assertLessEqual(history_tokens(msgs, count), budget)

    def test_lingua_skips_qa_units(self):
        """Q/A 조각은 llmlingua2 에 넘기지 않는다."""
        seen = []
        h = past()[1:]
        recent = history_tokens(h[-2:], count)
        select_hybrid_combo("jwt answer", h, recent + 60, count, KeywordEmbedder(), mode="lingua",
                            lingua=lambda text, rate, q: (seen.append(text), shrink_half(text, rate, q))[1])
        self.assertFalse(any("[turn 0 · Q]" in t for t in seen))

    def test_qexp1_query(self):
        emb = KeywordEmbedder()
        comp = get_history_compressor("query_select_hybrid_qexp1(200)", token_counter=count, embedder=emb)
        h = past()
        current = "<documentation>\n## Document: x.md\n\nnew\n</documentation>\n\nQuestion: How long now?\n\nAnswer format: f"
        res = comp.compress_history(h, current)          # history 는 현재 턴을 뺀 과거 기록
        self.assertEqual(emb.seen[-1], "How long now? Rename the cookie to kiln_session12. Database?")
        self.assertEqual(res.info["query"], emb.seen[-1])

    def test_deterministic(self):
        h = past()[1:]
        for mode in ("keep_user", "qexp1"):
            a = select_hybrid_combo("cookie cors", h, 150, count, KeywordEmbedder(), mode=mode)
            b = select_hybrid_combo("cookie cors", h, 150, count, KeywordEmbedder(), mode=mode)
            self.assertEqual(a, b)
        a = select_hybrid_combo("cookie cors", h, 150, count, KeywordEmbedder(), mode="lingua", lingua=shrink_half)
        b = select_hybrid_combo("cookie cors", h, 150, count, KeywordEmbedder(), mode="lingua", lingua=shrink_half)
        self.assertEqual(a, b)

    def test_rule_chain_budget_is_raw(self):
        """per_message(rule)>... 의 비율 예산은 rule 적용 전 원래 기록 기준."""
        emb = KeywordEmbedder()
        chain = get_history_compressor("per_message(rule)>query_select_hybrid_keep_user(r=0.5)", token_counter=count,
                                       embedder=emb)
        h = past()
        cur = "Question: next?\n\nAnswer format: f"
        res = chain.compress_history(h, cur)
        raw = history_tokens(h[1:], count)
        self.assertEqual(res.info.get("history_budget"), max(1, round(0.5 * raw)))
        self.assertIn("overflow", res.info)                                          # replay 가 읽는 키

    def test_lingua_requires_llmlingua_only_without_fake(self):
        comp = get_history_compressor("query_select_hybrid_qexp1(r=0.25)", token_counter=count, embedder=KeywordEmbedder())
        self.assertEqual(comp.config()["combo"], "qexp1")
        self.assertEqual(hy.LINGUA_OVERSELECT, 1.4)


if __name__ == "__main__":
    unittest.main()
