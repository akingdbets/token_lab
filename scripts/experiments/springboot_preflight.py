"""Validate immutable data with main checks and exact YAML witnesses."""
import hashlib
import json
import runpy
from pathlib import Path
runpy.run_path(str(Path(__file__).with_name('springboot_frozen.py')))
from yaml_grounding import yaml_property_witnesses
from corpus import load_corpus
from multiturn.scenario import load_scenarios, grounding_pages
from multiturn.scenario_v2 import validate_scenario_v2, check_grounding_v2
from multiturn.replay import build_parser, config_from_args, check_tokenizer
from springboot_frozen import ARGS
ss = load_scenarios('data/evalsets/springboot-multiturn-v2-api')
c = load_corpus()
errors, witnesses, raw = [], [], []
for s in ss:
 errors.extend(validate_scenario_v2(s))
 for error in check_grounding_v2(s,c):
  raw.append(error)
  matched = False
  for t in s['turns']:
   for ent in t.get('key_entities',[]):
    if f"{s['scenario_id']} 턴 {t['turn']}: key_entity {ent!r} " not in error:
     continue
    for page in grounding_pages(s,t['turn']):
     for name,line in yaml_property_witnesses(c.get(page).text):
      if name == ent:
       witnesses.append(dict(scenario=s['scenario_id'],turn=t['turn'],entity=ent,page=page,line=line))
       matched = True
  if not matched: errors.append(error)
cfg=config_from_args(build_parser().parse_args(ARGS))
out=dict(scenarios=len(ss),turns=sum(len(s['turns']) for s in ss),key_facts=sum(len(t['key_facts']) for s in ss for t in s['turns']),setup=sum('setup' in m.get('tags',[]) for s in ss for t in s['turns'] for m in t['fact_meta']),raw_main_grounding_errors=raw,exact_yaml_witnesses=witnesses,unresolved_errors=errors,tokenizer=check_tokenizer(cfg.model,False),compressors=cfg.compressors,dataset_hashes={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in Path('data/evalsets/springboot-multiturn-v2-api').glob('*.json')},corpus_hashes={d.doc_id:d.sha256 for d in c.docs()})
Path('results/springboot_preflight/validated.json').write_text(json.dumps(out,ensure_ascii=False,indent=2))
print(json.dumps(out,ensure_ascii=False,indent=2))
assert (out['scenarios'],out['turns'],out['key_facts'],out['setup'])==(20,382,859,102)
assert not errors
assert len(cfg.compressors)==10
