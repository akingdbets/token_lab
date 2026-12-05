import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from multiturn.overflow_offline import sweep, measure, offline, count, turn

class OverflowTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = sweep()

    def test_matrix(self):
        self.assertEqual(len(self.rows), 240)
        for row in self.rows:
            with self.subTest(row=row):
                self.assertEqual(row['history_budget'], max(1, round(row['ratio']*row['raw_history_tokens'])))
                self.assertEqual(row['budget_exceeded'], row['budget_excess_tokens']>0)
                if row['budget_exceeded']:
                    self.assertTrue(row['legacy_overflow'])

    def test_recent_turn_lower_bound(self):
        for ratio in (.25, .5):
            with offline():
                row = measure('window_budget', ratio, 100, 1, 0)
            self.assertTrue(row['budget_exceeded'])
            self.assertEqual(row['compressed_history_tokens'], sum(count(m['content']) for m in turn(100)))

    def test_context_independent_from_budget(self):
        self.assertTrue(any(r['budget_exceeded'] and not r['input_context_exceeded'] for r in self.rows))
        self.assertTrue(any(not r['budget_exceeded'] and r['input_context_exceeded'] for r in self.rows))
        self.assertTrue(any(r['context_with_reserve_exceeded'] and not r['input_context_exceeded'] for r in self.rows))

    def test_legacy_summary_flag_is_not_numeric_overflow(self):
        self.assertTrue(any(r['legacy_overflow'] and not r['budget_exceeded'] and r['summary_skipped'] for r in self.rows))

    def test_network_guard(self):
        import socket
        with offline(), self.assertRaisesRegex(AssertionError, 'network forbidden'):
            socket.create_connection(('example.com', 443))
