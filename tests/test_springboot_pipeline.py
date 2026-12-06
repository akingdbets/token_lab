"""Fail-closed orchestration checks; no actual dataset or endpoint calls."""
import importlib.util
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest import mock

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
spec=importlib.util.spec_from_file_location('springboot_pipeline',ROOT/'scripts/springboot_multiturn_v2.py')
pipeline=importlib.util.module_from_spec(spec);spec.loader.exec_module(pipeline)

class PipelineGuardsTest(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory();self.addCleanup(tmp.cleanup);self.root=Path(tmp.name)
        for key,path in [('RUNS',self.root/'runs'),('DATA',self.root/'data'),('BUNDLES',self.root/'bundles.json')]:
            p=mock.patch.object(pipeline,key,path);p.start();self.addCleanup(p.stop)
        pipeline.BUNDLES.write_text(json.dumps({'sb_v2_01':{},'sb_v2_02':{},'sb_v2_03':{}}))

    def test_expired_auth_is_unknown_availability_and_not_ready(self):
        denied=mock.Mock(status_code=401,ok=False)
        denied.json.return_value={'error':{'message':'Your API key has expired.'}}
        good=mock.Mock(status_code=200,ok=True)
        good.json.return_value={'data':[{'id':'deepseek-flash'}]}
        with mock.patch('requests.get',side_effect=[denied,good]) as request:
            result=pipeline.preflight()
        self.assertFalse(result['ready'])
        self.assertEqual(result['checks'][0]['available'],{'gpt-6.1-sol':None,'gpt-6-luna':None})
        self.assertEqual(request.call_count,2)
        self.assertTrue((pipeline.RUNS/'api_preflight.json').is_file())

    def test_samples_do_not_call_generator_after_failed_preflight(self):
        with mock.patch.object(pipeline,'preflight',return_value={'ready':False}), \
             mock.patch('multiturn.scenario_gen.generate') as generate:
            with self.assertRaisesRegex(RuntimeError,'no generation calls'):
                pipeline.generate_stage(False)
        generate.assert_not_called()
        self.assertFalse(pipeline.DATA.exists())

    def test_remaining_requires_real_verified_samples_before_any_network(self):
        with mock.patch.object(pipeline,'preflight') as check:
            with self.assertRaisesRegex(RuntimeError,'first two samples'):
                pipeline.generate_stage(True)
        check.assert_not_called()

    def test_review_does_not_fabricate_empty_or_placeholder_dataset(self):
        with self.assertRaisesRegex(RuntimeError,'20 actual generated'):
            pipeline.review()
        self.assertFalse(pipeline.DATA.exists())

if __name__=='__main__':unittest.main()
