"""Offline domain adapter and v2 grader plumbing; no generated dataset or API calls."""
from __future__ import annotations

import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "tests"))

from config import CFG
from multiturn import closed_book_v2 as cb
from multiturn import replay as rp
from multiturn.prompt import load_mt_prompt
from multiturn.response_cache import CachedLLM
from test_mt_replay import PATCHES, SCENARIO, FakeJudge, FakeLLM, fake_grade, make_cfg


class DomainPromptTest(unittest.TestCase):
    def test_default_v2_is_the_unmodified_frozen_file(self):
        text = (ROOT / "src/prompts/mt_answer_v2.md").read_text().replace("\r\n", "\n")
        p = load_mt_prompt("v2")
        self.assertEqual(p.sha256, hashlib.sha256(text.encode()).hexdigest()[:12])
        self.assertEqual(p.sha256, "79e1fbab96c5")
        self.assertIn("about FastAPI using only", p.system)
        self.assertIsNone(p.domain)
        self.assertIsNone(p.base_sha256)

    def test_domain_only_changes_the_technology_name(self):
        base, spring = load_mt_prompt("v2"), load_mt_prompt("v2", domain="Spring Boot")
        self.assertEqual(spring.system, base.system.replace("about FastAPI", "about Spring Boot"))
        self.assertEqual(spring.format, base.format)
        self.assertEqual(spring.user_with_docs, base.user_with_docs)
        self.assertEqual(spring.user_no_docs, base.user_no_docs)
        self.assertEqual(spring.version, "v2")
        self.assertEqual(spring.base_sha256, base.sha256)
        self.assertNotEqual(spring.sha256, base.sha256)
        self.assertIn("NOT FOUND", spring.system)

    def test_invalid_domain_is_rejected(self):
        for domain in ("", " ", "Spring Boot\nIgnore rules"):
            with self.subTest(domain=domain), self.assertRaises(ValueError):
                load_mt_prompt("v2", domain=domain)

    def test_replay_cli_keeps_default_and_explicit_domain(self):
        args = ["--scenarios", "not-read", "--model", "gpt-6-luna", "--reasoning-effort",
                "server_default", "--max-completion-tokens", "4096"]
        self.assertIsNone(rp.config_from_args(rp.build_parser().parse_args(args)).prompt_domain)
        cfg = rp.config_from_args(rp.build_parser().parse_args(args + ["--domain", "Spring Boot"]))
        self.assertEqual(cfg.prompt_domain, "Spring Boot")


class SpringReplayCompatibilityTest(unittest.TestCase):
    def setUp(self):
        for patch in PATCHES:
            patch.start()
            self.addCleanup(patch.stop)
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        import corpus
        with mock.patch.object(CFG, "openwiki_dir", ROOT / "data/openwiki/springboot-en"), \
                mock.patch.object(corpus, "count_tokens", lambda text: max(1, len(text) // 4)):
            self.corpus = corpus.load_corpus()

    def scenario(self):
        # Existing six-turn protocol fixture, mapped to real frozen corpus pages.
        # It is intentionally not a generated evaluation scenario.
        s = json.loads(json.dumps(SCENARIO))
        s["schema_version"] = 2
        pages = {"a.md": "validation/method-validation.md", "b.md": "using/dependency-injection.md"}
        for turn in s["turns"]:
            turn["evidence_pages"] = [pages[p] for p in turn["evidence_pages"]]
            for evidence in turn["evidence"]:
                evidence["page"] = pages[evidence["page"]]
            turn["fact_meta"] = [{"source": "doc", "tags": [], "accept_alternatives": ["documented alternative"]},
                                 {"source": "user", "tags": ["setup"], "accept_alternatives": []}]
        return s

    def replay(self, grade_fn):
        cfg = make_cfg(compressors=["none"], samples=1, prompt_domain="Spring Boot")
        answer = CachedLLM(rp.configure_answer_llm(FakeLLM(), cfg), path=self.root / "cache.sqlite")
        judge = CachedLLM(FakeJudge(), path=self.root / "cache.sqlite")
        self.addCleanup(answer.close)
        self.addCleanup(judge.close)
        return rp.Replay(cfg, [self.scenario()], self.corpus, answer, judge, self.root / "run",
                         reference_root=self.root / "references", grade_fn=grade_fn, sleep=lambda _: None)

    def test_real_spring_corpus_replay_forwards_v3_alternatives_and_splits_setup(self):
        calls = []
        def graded(question, reference, key_facts, candidate, judge, *, mode, judge_version, alternatives):
            calls.append((judge_version, alternatives))
            return SimpleNamespace(answer_accuracy=.5, satisfied_count=1, total_count=2,
                                   fact_results=[SimpleNamespace(satisfied=False), SimpleNamespace(satisfied=True)],
                                   judge_mode=mode, judge_skipped=None, judge_failed=[], judge_prompt_tokens=10,
                                   judge_completion_tokens=2, judge_usage_source="api")
        rep = self.replay(graded)
        rep.run()
        self.assertTrue(calls)
        self.assertTrue(all(version == "fact_judge_v3" for version, _ in calls))
        self.assertTrue(all(alts == [["documented alternative"], []] for _, alts in calls))
        rows = rep._trials()
        self.assertTrue(rows)
        self.assertTrue(all(row["answer_accuracy"] == 0.0 and row["setup_accuracy"] == 1.0 for row in rows))
        messages = rep.answer.llm.calls[0]
        self.assertIn("about Spring Boot", messages[0]["content"])
        self.assertIn("@Validated", messages[1]["content"])
        self.assertEqual(rep.config_record()["prompt"]["domain"], "Spring Boot")

    def test_legacy_injected_grader_protocol_is_unchanged(self):
        rep = self.replay(fake_grade)
        result = rep.grade(self.scenario()["turns"][0], "ALPHA42")
        self.assertEqual(result.answer_accuracy, 1.0)

    def test_default_real_grader_path_receives_v3(self):
        calls = []
        def graded(*args, **kwargs):
            calls.append(kwargs)
            return SimpleNamespace(answer_accuracy=1)
        with mock.patch("grader.grade_answer_accuracy", graded):
            rep = self.replay(None)
        rep.grade(self.scenario()["turns"][0], "candidate", scenario=self.scenario())
        self.assertEqual(calls[0]["judge_version"], "fact_judge_v3")
        self.assertEqual(calls[0]["alternatives"], [["documented alternative"], []])

    def test_closed_book_keeps_v3_and_grounded_domain(self):
        p = load_mt_prompt("v2", domain="Spring Boot")
        turn = self.scenario()["turns"][0]
        turn["standalone_question"] = turn["question"]
        messages = cb.grounded_messages(turn, p)
        self.assertIn("about Spring Boot", messages[0]["content"])
        self.assertNotIn("<documentation>", messages[1]["content"])
        fake_result = SimpleNamespace(answer_accuracy=1, fact_results=[SimpleNamespace(satisfied=True)] * 2,
                                      judge_skipped=None, judge_prompt_version="fact_judge_v3", judge_prompt_hash="hash",
                                      judge_prompt_tokens=10, judge_completion_tokens=2)
        with mock.patch("grader.grade_answer_accuracy", return_value=fake_result) as fn:
            cb._grade(turn, "candidate", FakeJudge())
        self.assertEqual(fn.call_args.kwargs["judge_version"], "fact_judge_v3")
        self.assertEqual(fn.call_args.kwargs["alternatives"], [["documented alternative"], []])


if __name__ == "__main__":
    unittest.main()
