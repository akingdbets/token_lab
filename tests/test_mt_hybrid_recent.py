"""
query_select_hybrid_recent: R ≤ c·B 에서 hybrid 와 같은 출력, R > c·B 에서 최근 질문·답변 유지 + 최근 문서 축소,
앞 턴 조각이 실제로 들어감, 정답 필드 없이 동작 (가짜 임베더, 네트워크 없음).

    python -m unittest tests.test_mt_hybrid_recent
"""

from __future__ import annotations

import inspect
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "tests"))

from multiturn.history_compressors import get_history_compressor, select_hybrid, select_hybrid_recent  # noqa: E402
from multiturn.history_compressors.budget import history_tokens  # noqa: E402
from multiturn.history_compressors.hybrid_recent import OMIT, _doc_units, render_recent_user  # noqa: E402
from test_mt_hybrid import KeywordEmbedder, count  # noqa: E402

SYS = {"role": "system", "content": "SYS"}


def turn(i, body, answer, q=None):
    return [{"role": "user", "content": f"<documentation>\n## Document: p{i}.md\n\n{body}\n</documentation>\n\n"
                                        f"Question: {q or f'question {i}'}\n\nAnswer format: f"},
            {"role": "assistant", "content": answer}]


def history(recent_filler: int, older_filler: int = 0):
    """앞 두 턴은 짧고(older_filler 로 늘림), 마지막(최근) 턴 문서 길이를 recent_filler 로 조절한다."""
    h = [SYS]
    pad = "".join(f" Older filler {k} here." for k in range(older_filler))
    h += turn(0, "The JWT secret signs tokens. Tokens expire after 30 minutes." + pad, "jwt expires in 30 minutes",
              q="When does the jwt expire?")
    h += turn(1, "CORS allows origins. Cookie headers carry sessions.", "cookie answer", q="cookie?")
    body = ("Database sessions close after requests. Use a login dependency.\n\n"
            + "\n".join(f"Padding sentence number {k} about nothing." for k in range(recent_filler))
            + "\n\n```python\nsecret = 'x'\n```")
    h += turn(2, body, "db answer", q="How do database sessions close?")
    return h


Q = "When does the jwt token expire after login?"
CUR = f"Question: {Q}\n\nAnswer format: f"


class HybridRecentTest(unittest.TestCase):
    def test_signature_has_no_answer_inputs(self):
        params = set(inspect.signature(select_hybrid_recent).parameters)
        self.assertEqual(params, {"question", "past", "budget", "token_counter", "embedder", "keep_recent", "w_bm25", "c"})

    def test_identical_to_hybrid_when_recent_small(self):
        """(1) R ≤ c·B: select_hybrid 와 메시지가 바이트까지 같다 (여러 예산, 단독·rule 체인)."""
        h = history(2, older_filler=40)
        past = h[1:]
        R = history_tokens(past[-2:], count)
        for budget in (2 * R, 3 * R, 10 * R):
            a, _ = select_hybrid(Q, past, budget, count, KeywordEmbedder())
            b, info = select_hybrid_recent(Q, past, budget, count, KeywordEmbedder())
            self.assertEqual(a, b)
            self.assertFalse(info["recent_selected"])
        for spec in ("query_select_hybrid(r=0.9)", "per_message(rule)>query_select_hybrid(r=0.9)"):
            old = get_history_compressor(spec, token_counter=count, embedder=KeywordEmbedder()).compress_history(h, CUR)
            new = get_history_compressor(spec.replace("hybrid(", "hybrid_recent("), token_counter=count,
                                         embedder=KeywordEmbedder()).compress_history(h, CUR)
            self.assertLessEqual(new.info["recent_tokens"], 0.5 * new.info["history_budget"])
            self.assertEqual(old.messages, new.messages)
            self.assertFalse(new.info["recent_selected"])

    def test_recent_doc_shrinks_and_qa_kept(self):
        """(2) R > c·B: 최근 질문 줄·Answer format·답변은 원문, 최근 턴 전체가 c·B 이하."""
        h = history(40)
        past = h[1:]
        R = history_tokens(past[-2:], count)
        budget = R                                     # c·B = R/2 < R
        msgs, info = select_hybrid_recent(Q, past, budget, count, KeywordEmbedder())
        self.assertTrue(info["recent_selected"])
        user, asst = msgs[-2], msgs[-1]
        self.assertEqual(asst, past[-1])
        self.assertTrue(user["content"].endswith("Question: How do database sessions close?\n\nAnswer format: f"))
        self.assertIn("## Document: p2.md", user["content"])
        self.assertIn(OMIT, user["content"])
        self.assertLessEqual(history_tokens(msgs[-2:], count), 0.5 * budget)
        self.assertLess(info["recent_doc_units_selected"], info["recent_doc_units_total"])
        self.assertEqual(info["recent_tokens"], R)

    def test_older_units_enter(self):
        """(3) hybrid 는 overflow 라 앞 턴이 비지만, recent 는 앞 턴 조각(jwt 답·문서)을 넣는다."""
        h = history(40)
        past = h[1:]
        budget = history_tokens(past[-2:], count) - 5   # 최근 턴만으로 넘침
        old, _ = select_hybrid(Q, past, budget, count, KeywordEmbedder())
        self.assertNotIn("<selected_history>", old[0]["content"])
        new, _ = select_hybrid_recent(Q, past, budget, count, KeywordEmbedder())
        self.assertIn("<selected_history>", new[0]["content"])
        self.assertIn("30 minutes", new[0]["content"])
        self.assertLessEqual(history_tokens(new, count), budget)

    def test_qa_alone_over_limit(self):
        """최근 질문+답변만으로 c·B 를 넘으면 최근 문서는 모두 빠지고 질문·답변은 남는다."""
        h = history(40)
        h[-1] = {"role": "assistant", "content": "long " * 400}
        past = h[1:]
        budget = 100
        msgs, info = select_hybrid_recent(Q, past, budget, count, KeywordEmbedder())
        self.assertTrue(info["recent_qa_over_limit"])
        self.assertEqual(info["recent_doc_units_selected"], 0)
        self.assertEqual(msgs[-1], past[-1])
        self.assertIn(f"<documentation>\n{OMIT}\n</documentation>", msgs[-2]["content"])

    def test_render_all_is_identity(self):
        user = history(5)[-2]["content"]
        units = _doc_units(user)
        self.assertEqual(render_recent_user(user, units, {u["order"] for u in units}), user)

    def test_render_marks_gaps_in_original_order(self):
        user = "<documentation>\n## Document: a.md\n\nOne. Two.\nThree.\nFour.\n</documentation>\n\nQuestion: q"
        units = _doc_units(user)
        texts = [u["text"] for u in units]
        self.assertEqual(texts, ["One.", "Two.", "Three.", "Four."])
        out = render_recent_user(user, units, {units[0]["order"], units[2]["order"]})
        self.assertEqual(out, "<documentation>\n## Document: a.md\n\nOne.\n[...]\nThree.\n[...]\n</documentation>\n\nQuestion: q")

    def test_factory_and_chain_budget_raw(self):
        """(4) 정답 필드 없이 팩토리·rule 체인으로 동작, 비율 예산은 rule 적용 전 원본 기준, replay 가 읽는 키."""
        h = history(40)
        for spec in ("query_select_hybrid_recent(r=0.25)", "per_message(rule)>query_select_hybrid_recent(r=0.25)"):
            comp = get_history_compressor(spec, token_counter=count, embedder=KeywordEmbedder())
            res = comp.compress_history(h, CUR)
            raw = history_tokens(h[1:], count)
            self.assertEqual(res.info["history_budget"], max(1, round(0.25 * raw)))
            for k in ("overflow", "recent_tokens", "recent_selected", "recent_doc_units_selected",
                      "recent_doc_units_total"):
                self.assertIn(k, res.info)
            self.assertEqual(res.messages[-1], {"role": "user", "content": CUR})
        self.assertEqual(get_history_compressor("query_select_hybrid_recent(r=0.5)", token_counter=count,
                                                embedder=KeywordEmbedder()).config()["recent_share"], 0.5)


class VariantTest(unittest.TestCase):
    """cover·section 변형 (2026-12-02 오프라인 비교용)."""

    def test_cover_takes_one_unit_per_older_turn(self):
        # 앞 턴 0 은 질문과 아주 가깝고 길다, 앞 턴 1 은 질문과 멀다. 보통 hybrid 는 턴 0 조각만 고르지만 cover 는 턴 1 조각도 넣는다
        h = [SYS]
        h += turn(0, " ".join(f"The jwt token expire rule {k}." for k in range(30)), "jwt answer", q="jwt?")
        h += turn(1, "Database sessions close after requests.", "db answer", q="db?")
        h += turn(2, "Short recent doc.", "recent answer", q="recent?")
        past = h[1:]
        budget = history_tokens(past[-2:], count) + 40
        cov = get_history_compressor(f"query_select_hybrid_recent_cover({budget})", token_counter=count,
                                     embedder=KeywordEmbedder()).compress_history(h, CUR)
        sel = cov.messages[1]["content"]
        self.assertIn("[turn 0", sel)
        self.assertIn("[turn 1", sel)
        self.assertGreaterEqual(cov.info["cover_units"], 2)
        self.assertLessEqual(history_tokens(cov.messages[1:-1], count), budget)

    def test_section_keeps_whole_section(self):
        body = ("# Tokens\nThe jwt token expires.\n| `.maxrows count` | rows |\nNote: tokens rotate.\n\n"
                "# Other\n" + "\n".join(f"Unrelated filler line {k}." for k in range(60)))
        h = [SYS] + turn(0, "Older doc.", "a0") + turn(1, body, "a1", q="tokens?")
        past = h[1:]
        budget = history_tokens(past[-2:], count) // 2
        res = get_history_compressor(f"query_select_hybrid_recent_section({budget})", token_counter=count,
                                     embedder=KeywordEmbedder()).compress_history(h, CUR)
        recent_user = res.messages[-3]["content"]
        self.assertTrue(res.info["recent_selected"])
        self.assertIn("| `.maxrows count` | rows |\nNote: tokens rotate.", recent_user)   # 섹션 통째, 원래 구분 그대로
        self.assertGreaterEqual(res.info["recent_sections_whole"], 1)
        self.assertLessEqual(history_tokens(res.messages[-3:-1], count), 0.5 * budget)

    def test_plain_recent_unchanged(self):
        """변형 코드를 넣은 뒤에도 recent 는 그대로 (cover·section 끔)."""
        h = history(40)
        comp = get_history_compressor("query_select_hybrid_recent(r=0.25)", token_counter=count, embedder=KeywordEmbedder())
        self.assertEqual(comp.config()["cover"], False)
        self.assertEqual(comp.config()["section"], False)
        msgs, _ = select_hybrid_recent(Q, h[1:], 60, count, KeywordEmbedder())
        self.assertIn("<selected_history>", msgs[0]["content"])


if __name__ == "__main__":
    unittest.main()
