import gzip
import json
from pathlib import Path
import sys
import unittest
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from wikivoyage import read_json
from wikivoyage_markdown_overflow import COLUMNS

class ConvertedOverflowTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.summary=read_json(ROOT/'docs/analysis/wikivoyage-markdown/overflow.json')
        raw=json.loads(gzip.decompress((ROOT/'docs/analysis/wikivoyage-markdown/overflow-rows.json.gz').read_bytes()))
        cls.rows=[dict(zip(raw['columns'],r)) for r in raw['rows']]
        cls.manifest=read_json(ROOT/'data/wikivoyage/markdown-v1/manifest.json')

    def test_every_eligible_page_runs_all_ten_frozen_conditions(self):
        expected={(f,r) for f in ['query_select_hybrid','per_message(rule)>query_select_hybrid',
            'per_message(rule)>query_select_hybrid_keep_user','per_message(rule)>summary_keep_user'] for r in [.25,.5]}
        expected|={('none',None),('window_budget',.5)}
        actual={}
        for r in self.rows:
            if r['past_turns']==1:actual.setdefault(r['doc_id'],set()).add((r['family'],r['ratio']))
        eligible={p['doc_id'] for p in self.manifest['pages'] if p['eligible']}
        self.assertEqual(set(actual),eligible)
        self.assertTrue(all(v==expected for v in actual.values()))
        self.assertEqual(len(self.rows),len(eligible)*13+27)
        self.assertEqual(len(self.rows),len({(r['doc_id'],r['family'],r['ratio'],r['past_turns']) for r in self.rows}))

    def test_budget_and_context_flags_match_actual_measurements(self):
        for r in self.rows:
            with self.subTest(doc=r['doc_id'],family=r['family'],n=r['past_turns']):
                if r['history_budget'] is not None:
                    self.assertEqual(r['history_budget'],max(1,round(r['raw_history_tokens']*r['ratio'])))
                    self.assertEqual(r['budget_exceeded'],r['compressed_history_tokens']>r['history_budget'])
                    self.assertEqual(r['budget_excess_tokens'],max(0,r['compressed_history_tokens']-r['history_budget']))
                self.assertEqual(r['input_over_8192'],r['prompt_tokens_estimate']>8192)
                self.assertEqual(r['input_plus_4096_over_8192'],r['prompt_tokens_estimate']+4096>8192)
        self.assertTrue(any(r['budget_exceeded'] and not r['input_over_8192'] for r in self.rows))
        self.assertTrue(any(not r['budget_exceeded'] and r['input_over_8192'] for r in self.rows))

    def test_no_model_calls_or_quality_rejected_sources(self):
        self.assertEqual(self.summary['paid_llm_api_calls'],0)
        self.assertTrue(all(not r['doc_id'].startswith(('39/','47/')) for r in self.rows))
        self.assertEqual(self.summary['cases'],len(self.rows))
