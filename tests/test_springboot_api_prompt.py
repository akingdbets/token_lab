"""API prompt changes domain examples only; existing v3 rules stay byte-identical."""
import importlib.util
from pathlib import Path
import unittest
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('scenario_gen',ROOT/'src/multiturn/scenario_gen.py')
gen=importlib.util.module_from_spec(spec);spec.loader.exec_module(gen)
PROMPT=ROOT/'docs/experiments/springboot_multiturn_v2/api_regeneration/mt_scenario_gen_springboot_api_v3.md'

class SpringBootApiPromptTest(unittest.TestCase):
    def test_full_prompt_diff_is_only_named_domain_replacements(self):
        original=(ROOT/'src/prompts/mt_scenario_gen_v3.md').read_text()
        expected=original.replace('# mt_scenario_gen_v3','# mt_scenario_gen_springboot_api_v3')
        expected=expected.replace('with FastAPI and asks','with Spring Boot and asks')
        expected=expected.replace('for example the code uses timedelta(minutes=17)','for example a Java duration uses Duration.ofMinutes(17)')
        expected=expected.replace('which cookie name and token lifetime are we\n  using now, and which status does the middleware return for a rejected preflight?',
            'which profile name and server port are we\n  using now, and which property changes the shutdown grace period?')
        expected=expected.replace('Avoid general FastAPI/HTTP knowledge (what 404 means, that Depends injects dependencies).',
            'Avoid general Spring Boot/HTTP knowledge (what 404 means, that @Bean registers a bean).')
        self.assertEqual(PROMPT.read_text(),expected)

    def test_repair_and_structure_bounds_unchanged(self):
        source=gen.load_gen_prompt();target=gen.load_gen_prompt(path=PROMPT)
        self.assertEqual(source['repair'],target['repair'])
        self.assertIn('16 to 20 turns.',target['user'])
        self.assertNotIn('19 to 20 turns for this Spring Boot',target['user'])
        self.assertIn('Every bundle page is attached exactly once',target['user'])
        self.assertIn('earlier user message',target['user'])
        self.assertIn('FastAPI',source['system'])
        self.assertNotIn('FastAPI',target['system']+target['user'])

if __name__=='__main__':unittest.main()
