"""User-sourced alternatives remain grounded and visible throughout v2 review."""
from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from multiturn.review_sheet import _evidence, main as review_main
from multiturn.scenario_v2 import check_grounding_v2, validate_scenario_v2
from test_mt_scenario_v2 import CORPUS, valid


def with_user_alternative():
    s = valid()
    s["turns"][2]["question"] += " We can also express that expiry as 1020 seconds."
    t = s["turns"][15]
    t["fact_meta"][1]["accept_alternatives"] = ["The expiry is 1020 seconds."]
    t["alt_evidence"] = [{"quote": "express that expiry as 1020 seconds", "user_turn": 2,
                           "fact_idx": 1, "alt_idx": 0}]
    return s


class UserAlternativeEvidenceTest(unittest.TestCase):
    def test_valid_user_alternative_passes_both_checks(self):
        s = with_user_alternative()
        self.assertEqual(validate_scenario_v2(s), [])
        self.assertEqual(check_grounding_v2(s, CORPUS), [])

    def test_unrelated_user_turn_is_still_rejected(self):
        s = with_user_alternative()
        s["turns"][15]["alt_evidence"][0].update(user_turn=5, quote=s["turns"][5]["question"])
        self.assertTrue(any("대안 근거 사용자 발화 턴 5" in e and "사슬 밖" in e
                            for e in validate_scenario_v2(s)))

    def test_fabricated_user_quote_is_still_rejected(self):
        s = with_user_alternative()
        s["turns"][15]["alt_evidence"][0]["quote"] = "express that expiry as 9999 seconds"
        self.assertTrue(any("대안 근거 인용문" in e and "질문에 없음" in e
                            for e in validate_scenario_v2(s)))

    def test_doc_alternative_grounding_still_checks_page_and_quote(self):
        s = valid()
        t = s["turns"][15]
        t["fact_meta"][0]["accept_alternatives"] = ["The missing-item status is 404."]
        t["alt_evidence"] = [{"quote": "It returns 404 when missing.", "page": "p1.md",
                               "fact_idx": 0, "alt_idx": 0}]
        self.assertEqual(validate_scenario_v2(s), [])
        self.assertEqual(check_grounding_v2(s, CORPUS), [])
        self.assertIn("[0 대안 0] p1.md: It returns 404 when missing.", _evidence(t))
        t["alt_evidence"][0]["page"] = "p9.md"
        self.assertTrue(any("대안 인용 페이지 p9.md" in e for e in check_grounding_v2(s, CORPUS)))
        t["alt_evidence"][0].update(page="p1.md", quote="It returns 999 when missing.")
        self.assertTrue(any("대안 인용문이 p1.md 에 없음" in e for e in check_grounding_v2(s, CORPUS)))

    def test_csv_and_html_review_include_user_alternative(self):
        # Exercise the real review entrypoint: before the fix it raised KeyError('page').
        s = with_user_alternative()
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "scenario.json"
            path.write_text(json.dumps(s), encoding="utf-8")
            with patch("corpus.load_corpus", return_value=CORPUS):
                review_main([str(path), "--name", "user_alternatives", "--out-dir", tmp])
            for suffix in ("csv", "html"):
                rendered = (Path(tmp) / f"user_alternatives.{suffix}").read_text(encoding="utf-8-sig")
                self.assertIn("[1 대안 0] (사용자 발화, 턴 2): express that expiry as 1020 seconds", rendered)


if __name__ == "__main__":
    unittest.main()
