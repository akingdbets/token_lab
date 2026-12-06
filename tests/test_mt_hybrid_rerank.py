"""
query_select_hybrid_rerank: 순위 규칙, 상위 K 밖은 hybrid 순위 유지, 정답 필드 없이 동작, 체인 생성 (가짜 임베더·reranker, 네트워크 없음).

    python -m unittest tests.test_mt_hybrid_rerank
"""

from __future__ import annotations

import inspect
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "tests"))

from multiturn.history_compressors import get_history_compressor, select_hybrid  # noqa: E402
from multiturn.history_compressors.rerank import rerank_order, select_hybrid_rerank  # noqa: E402
from test_mt_hybrid import KeywordEmbedder, count  # noqa: E402
from test_mt_hybrid_recent import CUR, Q, history  # noqa: E402


class ConstReranker:
    """모든 조각에 같은 점수: 순위가 hybrid 와 같아야 한다."""
    def score_many(self, q, texts):
        return [0.0] * len(texts)


class WordReranker:
    """조각에 word 가 있으면 높은 점수."""
    def __init__(self, word):
        self.word, self.calls = word, []

    def score_many(self, q, texts):
        self.calls.append(len(texts))
        return [1.0 if self.word in t.lower() else 0.0 for t in texts]


class RerankOrderTest(unittest.TestCase):
    def test_head_reordered_tail_kept(self):
        hybrid = [0.9, 0.8, 0.7, 0.6, 0.5]          # hybrid 순위 0,1,2,3,4
        order = rerank_order(hybrid, lambda idx: [1.0 if i == 2 else 0.0 for i in idx], top_k=3)
        self.assertEqual(order, [2, 0, 1, 3, 4])
        # 상위 K 밖 조각은 reranker 가 높아도 올라오지 않는다
        order = rerank_order(hybrid, lambda idx: [1.0 if i == 4 else 0.0 for i in idx], top_k=3)
        self.assertEqual(order, [0, 1, 2, 3, 4])

    def test_ties_keep_hybrid_order(self):
        self.assertEqual(rerank_order([0.1, 0.9, 0.5], lambda idx: [0.0] * len(idx), top_k=10), [1, 2, 0])


class SelectHybridRerankTest(unittest.TestCase):
    def test_signature_has_no_answer_inputs(self):
        params = set(inspect.signature(select_hybrid_rerank).parameters)
        self.assertEqual(params, {"question", "past", "budget", "token_counter", "embedder", "reranker", "keep_recent",
                                  "w_bm25", "top_k"})

    def test_constant_reranker_equals_hybrid(self):
        past = history(2, older_filler=40)[1:]
        for budget in (300, 600, 2000):
            a, _ = select_hybrid(Q, past, budget, count, KeywordEmbedder())
            b, info = select_hybrid_rerank(Q, past, budget, count, KeywordEmbedder(), ConstReranker())
            self.assertEqual(a, b)
            self.assertEqual(info["rerank_top_k"], 200)

    def test_reranker_changes_selection(self):
        past = history(2, older_filler=40)[1:]
        rr = WordReranker("cookie")
        msgs, info = select_hybrid_rerank(Q, past, 260, count, KeywordEmbedder(), rr)
        self.assertTrue(rr.calls and rr.calls[0] <= 200)
        self.assertIn("Cookie headers carry sessions.", msgs[0]["content"])

    def test_factory_and_chain(self):
        h = history(2, older_filler=40)
        for spec in ("query_select_hybrid_rerank(r=0.5)", "per_message(rule)>query_select_hybrid_rerank(r=0.25)"):
            hc = get_history_compressor(spec, token_counter=count, embedder=KeywordEmbedder())
            stage = hc.stages[-1] if hasattr(hc, "stages") else hc
            stage.reranker = ConstReranker()
            base = get_history_compressor(spec.replace("_rerank", ""), token_counter=count, embedder=KeywordEmbedder())
            self.assertEqual(hc.compress_history(h, CUR).messages, base.compress_history(h, CUR).messages)


if __name__ == "__main__":
    unittest.main()
