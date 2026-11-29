"""
summary_keep_user (실무형 compaction): 과거 질문 줄 원문 + 나머지 누적 요약 (가짜 LLM, 네트워크 없음).

    python -m unittest tests.test_mt_summary_keep_user
"""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "tests"))

from multiturn import replay as rp  # noqa: E402
from multiturn.history_compressors import Summarizer, get_history_compressor  # noqa: E402
from multiturn.history_compressors.budget import history_tokens  # noqa: E402
from multiturn.history_compressors.summary import COMPACT_MIN_TARGET  # noqa: E402
from multiturn.response_cache import CachedLLM  # noqa: E402
from test_mt_hybrid_combos import past as _short_past  # noqa: E402
from test_mt_summary_budget import SYS  # noqa: E402


def past():
    """문서가 긴 3턴 기록 (요약 목표가 200 토큰을 넘게)."""
    h = [SYS]
    for m in _short_past()[1:]:
        m = dict(m)
        if m["role"] == "user":
            m["content"] = m["content"].replace("\n</documentation>",
                                                " " + "Long padding sentence here. " * 120 + "\n</documentation>")
        h.append(m)
    return h


from test_mt_replay import PATCHES, SCENARIO, FakeCorpus, FakeJudge, FakeLLM, fake_grade, make_cfg  # noqa: E402
from test_mt_summary_budget import FakeSummaryLLM  # noqa: E402


def count(t):
    return len(t.split())


SECRET_Q = "WHAT_IS_THE_CURRENT_SECRET_QUESTION"
CURRENT = f"Question: {SECRET_Q}?\n\nAnswer format: f"


class SummaryKeepUserTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.caches = []

    def tearDown(self):
        for c in self.caches:
            c.close()
        self.tmp.cleanup()

    def comp(self, spec="summary_keep_user(r=0.5)", llm=None):
        llm = llm or FakeSummaryLLM()
        c = CachedLLM(llm, path=self.root / "s.sqlite", enabled=True)
        self.caches.append(c)
        return get_history_compressor(spec, token_counter=count, summarizer=Summarizer(c, max_target=3000)), llm

    def test_questions_kept_summary_replaces_rest(self):
        comp, llm = self.comp()
        h = past()
        res = comp.compress_history(h, CURRENT, None, comp.initial_state(0))
        sent = res.messages[1]["content"]
        self.assertIn("<conversation_summary", sent)
        self.assertIn("[turn 0 · Q] Our cookie name is kiln_session9.", sent)
        self.assertIn("[turn 1 · Q] Our origin is https://forge.example.", sent)
        self.assertNotIn("Long padding sentence", sent.split("</conversation_summary>")[1])   # 과거 문서는 요약으로 대체
        self.assertEqual(res.messages[-3:-1], h[-2:])               # 최근 1턴 원문
        self.assertEqual(len(llm.calls), 1)

    def test_current_question_not_in_summary_input(self):
        comp, llm = self.comp()
        comp.compress_history(past(), CURRENT, None, comp.initial_state(0))
        body = json.dumps(llm.calls, ensure_ascii=False)
        self.assertNotIn(SECRET_Q, body)
        self.assertIn("Target length: at most", body)               # 목표 토큰 수 명시
        self.assertIn("Change history of user-set values", body)    # compact_summary_v1

    def test_no_cap_and_budget(self):
        comp, llm = self.comp()
        h = past()
        res = comp.compress_history(h, CURRENT, None, comp.initial_state(0))
        info = res.info
        self.assertIsNone(comp.summarizer.max_target)                # 3000 상한을 쓰지 않는다
        self.assertEqual(info["summary_target"], info["summary_target_requested"])
        self.assertFalse(info["overflow"])
        self.assertLessEqual(history_tokens(res.messages[1:-1], count), info["history_budget"])

    def test_accumulates_previous_summary(self):
        comp, llm = self.comp("summary_keep_user(r=0.9)")
        h = past()
        st = comp.initial_state(0)
        r1 = comp.compress_history(h[:5], CURRENT, None, st)          # 턴 0, 1 이 과거
        r2 = comp.compress_history(h, CURRENT, None, r1.state)       # 턴 2 가 새로 밀려남
        self.assertEqual(len(llm.calls), 2)
        second = llm.calls[1][-1]["content"]
        self.assertIn("Previous summary", second)                    # 직전 요약을 넣어 다시 요약
        self.assertIn("### Turn 1", second)
        self.assertNotIn("### Turn 0", second)                       # 이미 요약한 턴은 다시 넣지 않는다

    def test_small_target_skips_summary_and_defers(self):
        comp, llm = self.comp("summary_keep_user(r=0.1)")
        h = past()
        st = comp.initial_state(0)
        res = comp.compress_history(h, CURRENT, None, st)
        self.assertLess(res.info["summary_target_requested"], COMPACT_MIN_TARGET)
        self.assertEqual(llm.calls, [])                              # 요약하지 않음
        self.assertTrue(res.info["overflow"])
        self.assertIn("[turn 0 · Q]", res.messages[1]["content"])   # 질문 줄은 남긴다
        self.assertNotIn("<conversation_summary", res.messages[1]["content"])
        self.assertEqual(res.state["through"], 0)                    # 밀려난 내용은 다음 요약으로 미룸
        comp2, llm2 = self.comp("summary_keep_user(r=0.9)")
        r2 = comp2.compress_history(h, CURRENT, None, res.state)
        self.assertIn("### Turn 0", llm2.calls[0][-1]["content"])

    def test_skipped_summary_marks_overflow_even_within_budget(self):
        """목표 < 200 이라 요약을 보내지 않은 턴은 기록이 예산 안이어도 overflow."""
        from multiturn.history_compressors.budget import render_selected
        from multiturn.history_compressors.hybrid import _split_units
        from multiturn.history_compressors.base import split_turns
        h = past()
        turns = split_turns(h[1:])
        q = render_selected([_split_units(i, tt)[0] for i, tt in enumerate(turns[:-1])])
        used = history_tokens(turns[-1], count) + count(q)
        comp, llm = self.comp(f"summary_keep_user({used + 100})")
        res = comp.compress_history(h, CURRENT, None, comp.initial_state(0))
        self.assertEqual(llm.calls, [])
        self.assertTrue(res.info["summary_skipped"])
        self.assertLessEqual(res.info["history_tokens"], res.info["history_budget"])
        self.assertTrue(res.info["overflow"])

    def test_same_summary_across_samples(self):
        comp, llm = self.comp()
        a = comp.compress_history(past(), CURRENT, None, comp.initial_state(0))
        b = comp.compress_history(past(), CURRENT, None, comp.initial_state(1))
        self.assertEqual(a.messages, b.messages)
        self.assertEqual(len(llm.calls), 1)                          # sample 1 은 같은 요청 -> 응답 캐시

    def test_rule_chain_and_stateful(self):
        comp, _ = self.comp("per_message(rule)>summary_keep_user(r=0.5)")
        self.assertTrue(getattr(comp, "stateful", False))
        res = comp.compress_history(past(), CURRENT, None, comp.initial_state(0))
        self.assertIn("history_budget", res.info)

    def test_replay_end_to_end(self):
        for p in PATCHES:
            p.start()
        try:
            cfg = make_cfg(compressors=["none", "summary_keep_user(r=0.5)"], summary_model="gpt-6-luna",
                           summary_reasoning_effort="server_default", summary_max_tokens=1000)
            path = self.root / "c.sqlite"
            answer = CachedLLM(rp.configure_answer_llm(FakeLLM(), cfg), path=path, enabled=True)
            judge = CachedLLM(FakeJudge(), path=path, enabled=True)
            sl = FakeSummaryLLM()
            summ = Summarizer(CachedLLM(rp.configure_summary_llm(sl, cfg), path=path, enabled=True), max_target=3000)
            self.caches += [answer, judge, summ.cached]
            summary = rp.Replay(cfg, [SCENARIO], FakeCorpus(), answer, judge, self.root / "run",
                                reference_root=self.root / "refs", grade_fn=fake_grade, sleep=lambda s: None,
                                summarizer=summ).run()
        finally:
            for p in reversed(PATCHES):
                p.stop()
        name = "summary_keep_user(r=0.5)[sre=server_default]"
        self.assertIn(name, summary["compressors"])
        rows = [json.loads(l) for l in (self.root / "run" / "turn_trials.jsonl").read_text(encoding="utf-8").splitlines()]
        self.assertEqual(len([r for r in rows if r["compressor"] == name]), 12)
        n_calls = len(sl.calls)
        self.assertLessEqual(n_calls, len(SCENARIO["turns"]))       # sample 2 개가 같은 요약 (호출은 턴당 많아야 1번)


if __name__ == "__main__":
    unittest.main()
