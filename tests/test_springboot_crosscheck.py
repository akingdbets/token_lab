"""Real crosscheck corrections and unchanged FastAPI per-fact grading contract.

All judge replies here are deterministic test doubles, never model judgments.
"""
import importlib.util
import json
from pathlib import Path
from types import SimpleNamespace
import unittest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('springboot_crosscheck', ROOT/'scripts/springboot_crosscheck.py')
audit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(audit)
from grader import grade_answer_accuracy
from multiturn.fact_tags import split_grade
from multiturn.scenario_v2 import check_grounding_v2, validate_scenario_v2, chain_turns


class StubJudge:
    def __init__(self, flags):
        self.flags = iter(flags)
        self.prompts = []

    def ask(self, prompt):
        self.prompts.append(prompt)
        return SimpleNamespace(text='YES' if next(self.flags) else 'NO', prompt_tokens=0,
            completion_tokens=0, finish_reason='stop', usage_source='test',
            cached_tokens=None, cache_write_tokens=None)


def grade(t, flags):
    judge = StubJudge(flags)
    g = grade_answer_accuracy(t['question'], t['answer'], t['key_facts'],
        'Synthetic compatibility fixture; not a model answer.', judge,
        mode='per_fact', judge_version='fact_judge_v3',
        alternatives=[m['accept_alternatives'] for m in t['fact_meta']])
    return split_grade(t, g), judge


class CrosscheckFixesTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = audit.read_data()
        cls.old = audit.load_baseline()
        cls.docs = audit.load_docs()
        cls.resolutions = json.loads((audit.OUT/'issue_resolutions.json').read_text())

    def test_all_current_drafts_pass_original_validators(self):
        report = audit.check(self.data, self.docs)
        self.assertEqual((report['scenarios'], report['turns']), (20, 381))
        self.assertEqual((report['schema_errors'], report['grounding_errors']), (0, 0))
        self.assertTrue(report['all_draft'])
        self.assertEqual(report['known_masked_setup'], [{'scenario_id':'sb_v2_09','turn':0,
            'fact_idx':0,'fact':'Set spring.datasource.url to jdbc:mysql://localhost/ledger73.'}])

    def test_all_111_dispositions_and_no_human_verdicts(self):
        self.assertEqual(len(self.resolutions),111)
        self.assertEqual(len({r['issue']['uid'] for r in self.resolutions}),111)
        for r in self.resolutions:
            self.assertTrue(r['reason'])
            self.assertIsNone(r['human_verdict'])
            if r['issue']['priority'].startswith('4'):
                self.assertEqual(r['status'],'사람 판단 필요')
            elif r['issue']['uid']=='U-008':
                self.assertEqual(r['status'],'미해결')
            else:
                self.assertEqual(r['status'],'수정 완료')
            if r['issue']['scenario_id']!='ALL':
                sid=r['issue']['scenario_id'];k=int(r['issue']['turn'])
                self.assertEqual(r['before'],self.old[sid]['turns'][k])
                self.assertEqual(r['after'],self.data[sid]['turns'][k])

    def test_question_meaning_and_reference_answers_preserved(self):
        for sid,s in self.data.items():
            for key in set(s)-{'turns'}:
                self.assertEqual(s[key],self.old[sid][key])
            for t,o in zip(s['turns'],self.old[sid]['turns']):
                self.assertEqual(t['answer'],o['answer'])
                self.assertEqual(t['turn_type'],o['turn_type'])
                self.assertEqual(t['changes'],o['changes'])
                self.assertEqual(t['affects'],o['affects'])
                self.assertLessEqual(len(t['key_facts']),3)
                if (sid,t['turn'])!=('sb_v2_20',16):
                    self.assertEqual(t['question'],o['question'])
                    self.assertEqual(t['standalone_question'],o['standalone_question'])
                self.assertFalse(t.get('review',{}).get('verdict'))
        self.assertNotIn('we discussed configuring',self.data['sb_v2_20']['turns'][16]['question'])

    def test_property_names_are_measured_not_just_setup(self):
        checks = [(4,5,'parameter-name'),(4,11,'parameter-name'),(5,5,'--spring.profiles.active'),
            (6,3,'--spring.profiles.active'),(8,1,'spring.mvc.static-path-pattern'),
            (8,8,'spring.mvc.apiversion.use.header'),(8,8,'spring.mvc.apiversion.default'),
            (8,11,'spring.mvc.apiversion.use.header'),(9,10,'spring.jdbc.template.max-rows'),
            (11,11,'--spring.profiles.active'),(15,0,'spring.mvc.apiversion.default'),
            (15,3,'parameter-name'),(15,4,'parameter-name'),(15,11,'spring.mvc.apiversion.use.header'),
            (15,15,'server.port'),(16,4,'server.port'),(18,1,'isEqualToJson'),(18,8,'parameter-name'),
            (18,11,'parameter-name'),(20,1,'--spring.profiles.active'),(20,4,'timeout-per-shutdown-phase'),(20,11,'server.port')]
        for sid,k,key in checks:
            t=self.data[f'sb_v2_{sid:02}']['turns'][k]
            self.assertTrue(any(key in f and m['source']=='doc' and 'setup' not in m['tags']
                for f,m in zip(t['key_facts'],t['fact_meta'])),(sid,k,key))

    def test_distinct_settings_have_distinct_scoring_slots(self):
        for sid,k,keys in [(16,3,['server.port','spring.lifecycle.timeout-per-shutdown-phase']),
            (20,3,['server.port','spring.lifecycle.timeout-per-shutdown-phase']),
            (8,8,['spring.mvc.apiversion.use.header','spring.mvc.apiversion.default']),
            (15,0,['spring.mvc.apiversion.use.header','spring.mvc.apiversion.default'])]:
            t=self.data[f'sb_v2_{sid:02}']['turns'][k]
            self.assertEqual(len(t['key_facts']),3)
            for i,key in enumerate(keys):
                self.assertIn(key,t['key_facts'][i])
                self.assertNotIn(keys[1-i],t['key_facts'][i])
            for flags,expected in [([True,False,True],2/3),([False,True,True],2/3),([False,False,True],1/3)]:
                scored,judge=grade(t,flags)
                self.assertEqual(len(judge.prompts),3)
                self.assertAlmostEqual(scored['answer_accuracy'],expected)

    def test_all_381_fit_existing_v3_per_fact_and_setup_split(self):
        for s in self.data.values():
            for t in s['turns']:
                n=len(t['key_facts'])
                result,judge=grade(t,[True]*n)
                self.assertEqual(result['answer_accuracy'],1.0)
                self.assertEqual(len(judge.prompts),n)
                result,_=grade(t,[False]*n)
                self.assertEqual(result['answer_accuracy'],0.0)

    def test_real_update_origins_and_recall_dependencies(self):
        for sid,k,d in [(9,4,1),(12,11,1),(13,11,2),(4,13,6),(19,9,2)]:
            s=self.data[f'sb_v2_{sid:02}'];t=s['turns'][k]
            self.assertIn(d,t['depends_on'])
            self.assertIn(d,chain_turns(s,k))
        for sid,k,d in [(9,4,1),(12,11,1),(13,11,2)]:
            t=self.data[f'sb_v2_{sid:02}']['turns'][k]
            self.assertTrue(any(e.get('user_turn')==d for e in t['evidence']))
            self.assertEqual(t['key_facts'],self.old[f'sb_v2_{sid:02}']['turns'][k]['key_facts'])

    def test_url_collision_is_unresolved_and_reproducible(self):
        u=json.loads((audit.OUT/'unresolved.json').read_text())['U-008']
        s=json.loads(json.dumps(self.data['sb_v2_09']))
        self.assertEqual(s['turns'][0],self.old['sb_v2_09']['turns'][0])
        s['turns'][0]=u['rejected_candidate_turn_0']
        errors=validate_scenario_v2(s)+check_grounding_v2(s,self.docs)
        self.assertEqual(errors,u['candidate_errors'])
        self.assertTrue(any('same_doc_new_topic' in e for e in errors))

    def test_exact_error_directory_and_noncontradictory_evidence(self):
        t=self.data['sb_v2_18']['turns'][15]
        self.assertEqual(t['answer'],self.old['sb_v2_18']['turns'][15]['answer'])
        self.assertTrue(any('+- public/' in e['quote'] and '+- error/' in e['quote'] and '404.html' in e['quote'] for e in t['evidence']))
        text=' '.join(e['quote'] for e in self.data['sb_v2_06']['turns'][3]['evidence'] if e['fact_idx']==0)
        self.assertIn('instead of automatic scanning',text)
        text=' '.join(e['quote'] for e in self.data['sb_v2_16']['turns'][12]['evidence'] if e['fact_idx']==0)
        self.assertIn('layers.idx',text)


if __name__=='__main__':
    unittest.main()
