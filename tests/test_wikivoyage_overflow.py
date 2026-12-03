import json
import sys
import tempfile
import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
import wikivoyage as w
import wikivoyage_overflow as ov

class OverflowArtifactTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.result=w.read_json(ROOT/'docs/analysis/wikivoyage/overflow.json')
        cls.analysis=w.read_json(ROOT/'docs/analysis/wikivoyage/analysis.json')
        cls.manifest=w.read_json(ROOT/'data/wikivoyage/en/manifest.json')

    def test_dependency_hash_guard(self):
        with tempfile.TemporaryDirectory() as folder:
            p=Path(folder)/'fake.py'
            p.write_text('raise AssertionError("must never execute")')
            with self.assertRaisesRegex(ValueError,'source hash mismatch'):ov.load_tool(p)

    def test_all_frozen_conditions_on_all_sources(self):
        self.assertEqual(self.result['cases'],1174)
        expected={(f,r) for f in ['query_select_hybrid','per_message(rule)>query_select_hybrid',
                 'per_message(rule)>query_select_hybrid_keep_user','per_message(rule)>summary_keep_user'] for r in [.25,.5]}
        expected|={('none',None),('window_budget',.5)}
        for doc in self.manifest['pages']:
            for representation in ('full_source','largest_section'):
                found={(r['family'],r['ratio']) for r in self.result['rows'] if r['id']==doc['id'] and
                       r['representation']==representation and r['past_turns']==1}
                self.assertEqual(found,expected)

    def test_numeric_overflow_and_context_are_independent(self):
        rows=self.result['rows']
        for row in rows:
            if row['history_budget'] is not None:
                self.assertEqual(row['history_budget'],max(1,round(row['ratio']*row['raw_history_tokens'])))
                self.assertEqual(row['budget_exceeded'],row['compressed_history_tokens']>row['history_budget'])
                self.assertEqual(row['budget_excess_tokens'],max(0,row['compressed_history_tokens']-row['history_budget']))
        self.assertTrue(any(r['budget_exceeded'] and not r['input_over_8192'] for r in rows))
        self.assertTrue(any(not r['budget_exceeded'] and r['input_over_128000'] for r in rows))
        self.assertTrue(any(r['legacy_overflow'] and not r['budget_exceeded'] and r['summary_skipped'] for r in rows))

    def test_actual_full_and_section_input_counts(self):
        count=w.token_counter()
        for p in self.manifest['pages']:
            text=(ROOT/'data/wikivoyage/en'/p['raw_path']).read_text()
            a=next(a for a in self.analysis['rows'] if a['id']==p['id'])
            c=max(a['chunks'],key=lambda c:c['tokens'])
            for representation,body in [('full_source',text),('largest_section',text[c['start']:c['end']])]:
                row=next(r for r in self.result['rows'] if r['id']==p['id'] and r['representation']==representation and r['family']=='window_budget' and r['past_turns']==1)
                history=count(ov.user(body))+count('Use the travel guide.')
                self.assertEqual(row['compressed_history_tokens'],history)
                expected=count('Answer using travel documents.')+history+count(ov.user(body))+4*4+3
                self.assertEqual(row['prompt_tokens_estimate'],expected)

    def test_source_map_payload_is_preserved_and_measured(self):
        for title in ['Cape Town','Brisbane']:
            row=next(r for r in self.analysis['rows'] if r['title']==title)
            self.assertGreater(row['mapmask_tokens'],20000)
            p=next(p for p in self.manifest['pages'] if p['id']==row['id'])
            text=(ROOT/'data/wikivoyage/en'/p['raw_path']).read_text()
            self.assertIn('{{Mapmask',text)
