"""Domain isolation and unchanged FastAPI generation conditions (no API calls)."""
from __future__ import annotations

import copy
import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
sys.path.insert(0, str(ROOT / 'tests'))

from llm import LLMResult
from multiturn import scenario_gen as gen
from test_mt_scenario_v2 import CORPUS, valid


class FakeLLM:
    backend = 'openai'
    base_url = 'https://example.invalid'

    def __init__(self, responses, model='gpt-6.1-sol'):
        self.responses = iter(responses)
        self.model = model
        self.calls = []

    def sampling_info(self):
        return {'model': self.model, 'temperature': None, 'seed': 42,
                'reasoning_effort': None, 'max_tokens': 40000}

    def chat(self, messages):
        self.calls.append(copy.deepcopy(messages))
        response = next(self.responses)
        if isinstance(response, Exception):
            raise response
        return LLMResult(text=response, model=self.model + '-served', prompt_tokens=123,
                         completion_tokens=456, reasoning_tokens=200, latency=.01,
                         finish_reason='stop', raw_usage={'prompt_tokens': 123, 'completion_tokens': 456})


class GeneratorDomainConfigTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.scenario = valid()
        self.scenario['scenario_id'] = 'springboot_test'
        self.bundle = self.root / 'bundles.json'
        self.bundle.write_text(json.dumps({'test': {'topic': 'test', 'pages': self.scenario['bundle']}}))
        self.output = self.root / 'springboot-evalset'
        self.run = self.root / 'run'
        self.prompt = self.root / 'mt_scenario_gen_springboot_v3.md'
        self.prompt.write_text('## system\nSpring Boot generation only.\n\n## user\n'
                               'ID {scenario_id}; topic {topic}; bundle {bundle}; pages {pages}\n\n'
                               '## repair\nFix only schema errors:\n{errors}\n')

    def generate(self, llm, **kwargs):
        options = {'bundles_path': self.bundle, 'out_dir': self.output, 'prompt_path': self.prompt}
        options.update(kwargs)
        return gen.generate('test', 'springboot_test', corpus=CORPUS, llm=llm,
                            run_dir=self.run, **options)

    def test_fastapi_prompt_and_llm_defaults_are_unchanged(self):
        prompt = gen.load_gen_prompt()
        raw = (ROOT / 'src/prompts/mt_scenario_gen_v3.md').read_text().replace('\r\n', '\n')
        self.assertEqual(prompt['version'], 'mt_scenario_gen_v3')
        self.assertEqual(prompt['sha256'], hashlib.sha256(raw.encode()).hexdigest()[:12])
        self.assertIn('with FastAPI', prompt['system'])
        llm = gen.make_llm(40000, 'server_default')
        info = llm.sampling_info()
        self.assertEqual(info['model'], 'gpt-6.1-sol')
        self.assertEqual(info['max_tokens'], 40000)
        self.assertEqual(info['seed'], gen.CFG.seed)
        self.assertIsNone(info['temperature'])
        self.assertIsNone(info['reasoning_effort'])
        self.assertEqual(gen.BUNDLES, ROOT / 'docs/experiments/multiturn_v2/bundles.json')
        self.assertEqual(gen.OUT_DIR, ROOT / 'data/evalsets/multiturn-v2')

    def test_custom_bundle_output_prompt_and_model_are_isolated(self):
        llm = FakeLLM([json.dumps(self.scenario)], model='explicit-generator')
        checks = self.generate(llm, model='explicit-generator')
        self.assertEqual(checks['validate_errors'], [])
        self.assertEqual(checks['grounding_errors'], [])
        result = json.loads((self.output / 'springboot_test.json').read_text())
        self.assertEqual(result['status'], 'draft')
        self.assertEqual(result['generation']['model'], 'explicit-generator')
        self.assertEqual(result['generation']['served_model'], 'explicit-generator-served')
        self.assertEqual(result['generation']['prompt'][0], 'mt_scenario_gen_springboot_v3')
        self.assertEqual(result['generation']['prompt_sha256'], hashlib.sha256(self.prompt.read_bytes()).hexdigest())
        self.assertEqual(llm.calls[0][0]['content'], 'Spring Boot generation only.')
        self.assertIn('The limit is 10 by default.', llm.calls[0][1]['content'])
        request = json.loads((self.run / 'request_0.json').read_text())
        self.assertEqual(request['bundles_path'], str(self.bundle.resolve()))
        self.assertEqual(request['requested_model'], 'explicit-generator')
        self.assertEqual(request['settings']['temperature'], None)
        response = json.loads((self.run / 'response_0.json').read_text())
        self.assertEqual(response['raw_usage']['completion_tokens'], 456)
        self.assertEqual(response['reasoning_tokens'], 200)
        self.assertIn('cost', response)

    def test_omitting_new_options_still_uses_legacy_constants(self):
        legacy_output = self.root / 'legacy-output'
        llm = FakeLLM([json.dumps(self.scenario)])
        with patch.object(gen, 'BUNDLES', self.bundle), patch.object(gen, 'OUT_DIR', legacy_output):
            gen.generate('test', 'springboot_test', corpus=CORPUS, llm=llm, run_dir=self.run)
        self.assertTrue((legacy_output / 'springboot_test.json').exists())
        self.assertIn('with FastAPI', llm.calls[0][0]['content'])
        self.assertFalse(self.output.exists())

    def test_default_repair_budget_is_one_and_records_both_responses(self):
        llm = FakeLLM(['not JSON', json.dumps(self.scenario)])
        checks = self.generate(llm)
        self.assertEqual(len(llm.calls), 2)
        self.assertEqual(len(checks['attempts']), 2)
        self.assertEqual(checks['validate_errors'], [])
        self.assertTrue((self.run / 'response_1.json').exists())
        self.assertIn('JSON', llm.calls[1][-1]['content'])
        self.assertEqual(llm.calls[1][-2]['content'], 'not JSON')

    def test_exhausted_schema_retry_never_becomes_unlimited(self):
        llm = FakeLLM(['not JSON', 'still not JSON'])
        checks = self.generate(llm)
        self.assertEqual(len(llm.calls), 2)
        self.assertTrue(checks['validate_errors'])
        self.assertFalse(self.output.exists())

    def test_grounding_error_is_flagged_without_regenerating(self):
        self.scenario['turns'][0]['evidence'][0]['quote'] = 'This quotation is not in the corpus.'
        llm = FakeLLM([json.dumps(self.scenario)])
        checks = self.generate(llm)
        self.assertEqual(checks['validate_errors'], [])
        self.assertTrue(checks['grounding_errors'])
        self.assertEqual(len(llm.calls), 1)
        self.assertEqual(json.loads((self.output / 'springboot_test.json').read_text())['status'], 'draft')

    def test_api_failure_propagates_without_fallback_model(self):
        llm = FakeLLM([RuntimeError('401 expired API key')])
        with self.assertRaisesRegex(RuntimeError, '401 expired'):
            self.generate(llm)
        self.assertEqual(len(llm.calls), 1)
        self.assertEqual(llm.model, 'gpt-6.1-sol')
        self.assertTrue((self.run / 'request_0.json').exists())
        self.assertFalse(self.output.exists())

    def test_explicit_prompt_file_has_normalized_full_and_short_hashes(self):
        self.prompt.write_bytes(b'## system\r\nSpring Boot.\r\n## user\r\n{pages}\r\n## repair\r\n{errors}\r\n')
        prompt = gen.load_gen_prompt('ignored-version', self.prompt)
        expected = hashlib.sha256(self.prompt.read_bytes().replace(b'\r\n', b'\n')).hexdigest()
        self.assertEqual(prompt['version'], 'mt_scenario_gen_springboot_v3')
        self.assertEqual(prompt['sha256_full'], expected)
        self.assertEqual(prompt['sha256'], expected[:12])


if __name__ == '__main__':
    unittest.main()
