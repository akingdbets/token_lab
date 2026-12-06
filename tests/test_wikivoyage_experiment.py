from pathlib import Path
import sys,tempfile,sqlite3
import unittest
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
import wikivoyage_experiment as w

class FrozenExperimentTest(unittest.TestCase):
    def test_export_refuses_completed_matrix_with_failed_grading(self):
        import json
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);run=root/'runs'/('mt_'+w.RUN_ID);run.mkdir(parents=True)
            (run/'turn_trials.jsonl').write_text(json.dumps(dict(answer_accuracy=None))+'\n')
            with patch.object(w,'completion',return_value={'judge_failed_rows':1}), \
                 self.assertRaisesRegex(RuntimeError,'grading incomplete'):
                w.export_results(root)

    def test_usage_excludes_seeded_calls_and_does_not_double_count_reasoning(self):
        import json
        from dataclasses import asdict
        from llm import LLMResult
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);(root/'cache').mkdir()
            w.write_json(root/'initial_cache_keys.json',{'keys':['seed']})
            result=LLMResult('answer',100,20,1,model='gpt-6-luna',reasoning_tokens=15)
            with sqlite3.connect(root/'cache/responses.sqlite') as db:
                db.execute('CREATE TABLE responses(key TEXT,model TEXT,result TEXT)')
                for key in ['seed','new']:
                    db.execute('INSERT INTO responses VALUES(?,?,?)',(key,result.model,json.dumps(asdict(result))))
            with patch.object(w,'PUBLIC',root/'public'):
                report=w.incremental_usage(root)
            group=report['models']['gpt-6-luna']
            self.assertEqual((group['calls'],group['input_tokens'],group['output_tokens'],group['reasoning_tokens']),(1,100,20,15))
            self.assertAlmostEqual(report['total_usd'],.00002)

    def test_exact_frozen_matrix_and_settings(self):
        c=w.frozen_config()
        self.assertEqual(len(c.compressors),10)
        self.assertEqual(list(w.CONDITIONS),['N','W50','H25','H50','R25','R50','K25','K50','S25','S50'])
        self.assertEqual((c.model,c.samples,c.reference_sample,c.keep_recent),('gpt-6-luna',2,0,1))
        self.assertEqual((c.reasoning_effort,c.temperature,c.max_completion_tokens),('server_default','server_default',4096))
        self.assertEqual((c.summary_model,c.summary_max_tokens,c.summary_max_target),('gpt-6-luna',16384,None))
        self.assertEqual((c.judge_mode,c.hybrid_bm25_weight,c.margin,c.boot,c.seed),('per_fact',.5,.10,10000,42))

    def test_all_immutable_inputs_match(self):
        r=w.validate_inputs()
        self.assertEqual((r['scenarios'],r['turns'],r['expected_trials'],r['verified_documents']),(20,380,7600,160))
        self.assertEqual(r['human_reviewed_turns'],0)

    def test_tampered_dataset_stops_before_paid_run(self):
        original=w.read_json(ROOT/'docs/analysis/wikivoyage-eval/dataset_manifest.json')
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);path=root/'docs/analysis/wikivoyage-eval/dataset_manifest.json'
            w.write_json(path,original)
            first=root/original['files'][0]['path'];first.parent.mkdir(parents=True);first.write_text('{}')
            with patch.object(w,'ROOT',root),self.assertRaisesRegex(ValueError,'frozen dataset changed'):
                w.validate_inputs()

    def test_resume_never_overwrites_existing_response_cache(self):
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);source=root/'initial.sqlite'
            with sqlite3.connect(source) as db:
                db.execute('CREATE TABLE responses(key TEXT PRIMARY KEY)');db.execute("INSERT INTO responses VALUES('old')")
            target=w.initialize_cache(root/'run',source)
            with sqlite3.connect(target) as db:db.execute("INSERT INTO responses VALUES('new')")
            w.initialize_cache(root/'run',source)
            with sqlite3.connect(target) as db:self.assertEqual(db.execute('SELECT count(*) FROM responses').fetchone()[0],2)
            self.assertEqual(w.read_json(root/'run/initial_cache_keys.json')['keys'],['old'])

    def test_missing_and_duplicate_trials_do_not_falsely_complete(self):
        import json
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);public=root/'public';run=root/'runs'/('mt_'+w.RUN_ID);run.mkdir(parents=True)
            sid=w.read_json(ROOT/'docs/analysis/wikivoyage-eval/dataset_manifest.json')['files'][0]['scenario_id']
            row=dict(scenario_id=sid,turn=0,compressor='none',sample_idx=0)
            (run/'turn_trials.jsonl').write_text(json.dumps(row)+'\n'+json.dumps(row)+'\n')
            with patch.object(w,'PUBLIC',public),self.assertRaisesRegex(RuntimeError,'resume'):
                w.completion(root)
            status=w.read_json(public/'completion.json')
            self.assertEqual((status['completed'],status['missing']),(1,7599))

    def test_quota_failure_is_recorded_without_claiming_completion(self):
        from config import CFG
        import multiturn.replay as replay
        from unittest.mock import Mock
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);public=root/'public'
            w.write_json(public/'cost_preflight.json',{'wikivoyage':{'judge_usd':3.05}})
            response=Mock();response.json.return_value={'is_available':True,'balance_infos':[{'currency':'USD','total_balance':'100'}]}
            with patch.object(w,'PUBLIC',public),patch.object(CFG,'results_dir',root),patch.object(CFG,'openwiki_dir',CFG.openwiki_dir), \
                 patch('requests.get',return_value=response),patch.object(replay,'main',side_effect=SystemExit('OpenAI 잔액 부족 HTTP 429 insufficient_quota')), \
                 patch.object(w,'completion') as complete,self.assertRaises(SystemExit):
                w.run(root)
            complete.assert_not_called()
            self.assertEqual(w.read_json(public/'execution_status.json')['status'],'blocked_quota')
            self.assertEqual(w.read_json(public/'balance_guard.json')['openai_quota'],'rejected: insufficient_quota')
