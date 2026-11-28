"""Selection, provenance and read-only preparation of the human review package."""
import hashlib
import importlib.util
import json
from pathlib import Path
import tempfile
import subprocess
import unittest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('springboot_human_review', ROOT / 'scripts/springboot_human_review.py')
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class HumanReviewTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = module.prepare()

    def test_targets_cover_mandatory_edits_and_all_risk_types(self):
        rows = self.data['rows']
        self.assertEqual(len(rows), 381)
        for r in rows:
            if (r['scenario_id'], r['turn']) in module.MANDATORY:
                self.assertIn('mandatory:', r['review_target'])
            if r['turn_type'] in ('same_doc_new_topic', 'update', 'recall', 'synthesis'):
                self.assertIn('risk:', r['review_target'])
        self.assertEqual(self.data['manifest']['targets'], 234)

    def test_every_scenario_has_disjoint_random_sample(self):
        rows = self.data['rows']
        for sid, s in self.data['manifest']['strata'].items():
            self.assertGreaterEqual(s['sample'], 1)
            samples = [r for r in rows if r['scenario_id'] == sid and r['review_target'].startswith('d:')]
            self.assertEqual([r['turn'] for r in samples], s['sample_turns'])
            self.assertEqual(len(samples), max(1, round(len(s['remaining_pool']) * module.SAMPLE_RATE)))
        self.assertEqual(module.prepare(), self.data)

    def test_review_values_empty_and_dataset_hashes_unchanged(self):
        for r in self.data['rows']:
            for k in ('verdict', 'reviewer', 'memo', 'standalone_same_fact', 'alt_judge_label'):
                self.assertEqual(r[k], '')
        for path, sha in self.data['manifest']['dataset_hashes'].items():
            self.assertEqual(hashlib.sha256(subprocess.check_output(['git', 'show', f'86d3bcc:{path}'], cwd=ROOT)).hexdigest(), sha)
            self.assertEqual(json.loads((ROOT / path).read_text())['status'], 'draft')

    def test_evidence_and_dependencies_have_embedded_full_context(self):
        for r in self.data['rows']:
            x = self.data['items'][r['row_id']]
            for e in x['turn']['evidence']:
                if 'page' in e:
                    self.assertIn(' '.join(e['quote'].split()), ' '.join(self.data['docs'][e['page']]['text'].split()))
                else:
                    self.assertIn(e['quote'], self.data['dialogues'][x['scenario_id']][e['user_turn']]['question'])
            for d in x['turn']['depends_on']:
                self.assertIn(d, x['chain'])
                self.assertLess(d, x['turn']['turn'])

    def test_existing_review_package_is_never_overwritten(self):
        with tempfile.TemporaryDirectory() as d:
            out = Path(d) / 'review'
            out.mkdir()
            sentinel = out / 'labels.json'
            sentinel.write_text('human work')
            with self.assertRaises(FileExistsError):
                module.build(out)
            self.assertEqual(sentinel.read_text(), 'human work')

    def test_committed_page_matches_frozen_payload_and_has_no_network_scripts(self):
        page = (ROOT / 'docs/review/springboot_multiturn_v2_human/index.html').read_text()
        payload = page.split('const DATA=', 1)[1].split(';\nconst $=', 1)[0]
        self.assertEqual(json.loads(payload), self.data)
        self.assertNotIn('<script src=', page)
        self.assertIn('validateBackup', page)
        self.assertIn('localStorage', page)


if __name__ == '__main__':
    unittest.main()
