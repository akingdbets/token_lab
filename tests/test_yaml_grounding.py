"""Deterministic equivalence, including adversarial false-positive cases."""
import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from multiturn.yaml_grounding import yaml_has_dotted_property as has,yaml_property_witnesses

def fence(value,language='yaml'):return f'```{language}\n{value}\n```'

class YamlGroundingTest(unittest.TestCase):
 def test_complete_mapping_paths_and_sibling_order(self):
  text=fence('spring:\n  mvc:\n    apiversion:\n      default: 1.0\n      use:\n        header: X-Version\n  gson:\n    date-format: yyyy-MM')
  for name in ['spring.mvc.apiversion.default','spring.mvc.apiversion.use.header','spring.gson.date-format']:
   self.assertTrue(has(text,name))
  for name in ['mvc.apiversion.use.header','spring.mvc.header','spring.mvc.apiversion.header','spring.gson.use.header','spring.mvc.apiversion.use','spring.mvc.apiversion.use.headers','Spring.mvc.apiversion.use.header','spring.mvc.apiversion.use.header.extra']:
   self.assertFalse(has(text,name),name)
 def test_no_names_in_values_comments_scalar_strings_or_prose(self):
  text=fence('note: "spring.mvc.apiversion.use.header"\n# spring.mvc.apiversion.use.header\nspring:\n  value: |\n    mvc:\n      apiversion:\n        use:\n          header: X')
  self.assertFalse(has(text,'spring.mvc.apiversion.use.header'))
  self.assertFalse(has('spring:\n  mvc:\n    header: X','spring.mvc.header'))
 def test_no_paths_composed_across_blocks_or_documents(self):
  text=fence('spring:\n  mvc: null')+'\n'+fence('apiversion:\n  use:\n    header: X')
  self.assertFalse(has(text,'spring.mvc.apiversion.use.header'))
  self.assertFalse(has(fence('spring:\n  mvc: null\n---\napiversion:\n  use:\n    header: X'),'spring.mvc.apiversion.use.header'))
 def test_duplicate_keys_and_flattened_path_conflicts_fail_closed(self):
  for body in ['spring:\n  mvc:\n    header: X\n  mvc:\n    other: Y', 'spring:\n  mvc:\n    header: X\nspring.mvc.header: Y']:
   self.assertFalse(has(fence(body),'spring.mvc.header'))
 def test_alias_merge_anchor_tags_and_nonstring_keys_fail_closed(self):
  for body in ['spring: &a\n  mvc:\n    header: X\ncopy: *a','spring:\n  mvc:\n    header: X\ncopy:\n  <<: {}','spring:\n  mvc:\n    header: !!str X','1:\n  spring:\n    mvc:\n      header: X']:
   self.assertFalse(has(fence(body),'spring.mvc.header'))
 def test_nested_outer_fence_other_languages_and_frontmatter_ignored(self):
  body='spring:\n  mvc:\n    header: X'
  for text in [fence(body,'json'),fence(body,'python'),'---\n'+body+'\n---', '````text\n'+fence(body)+'\n````','```yaml\n'+body]:
   self.assertFalse(has(text,'spring.mvc.header'))
 def test_quoted_dotted_keys_and_yml_tilde_fences(self):
  self.assertTrue(has('~~~yml\nspring:\n  "mvc.header": X\n~~~','spring.mvc.header'))
  self.assertFalse(has(fence('spring:\n  "mvc.header-suffix": X'),'spring.mvc.header'))
 def test_malformed_indentation_and_incomplete_mapping_fail_closed(self):
  self.assertFalse(has(fence('spring:\n  mvc:\n    header: X\n   broken: Y'),'spring.mvc.header'))
  self.assertFalse(has(fence('spring: [mvc, header]'),'spring.mvc.header'))
 def test_witness_points_to_actual_leaf_line(self):
  text='A heading\n'+fence('spring:\n  mvc:\n    header: X')
  found=dict(yaml_property_witnesses(text));self.assertEqual(found['spring.mvc.header'],5)

if __name__=='__main__':unittest.main()
