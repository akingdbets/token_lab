"""Offline cross-review corrections. Uses frozen 730682a, no model calls.

Only exact baseline/already-planned data may be written. Original validators,
API transcripts, old candidates and human verdicts are never edited.
"""
from __future__ import annotations
import argparse, collections, copy, csv, hashlib, importlib.util, json, re, subprocess, sys
from pathlib import Path
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
BASE='730682ac4cf72922a4b19da74965c7058df75404'
DATA=ROOT/'data/evalsets/springboot-multiturn-v2-api'
OUT=ROOT/'docs/experiments/springboot_multiturn_v2/api_crosscheck_fixes'
spec=importlib.util.spec_from_file_location('prior_api_fix',ROOT/'scripts/springboot_api_corrections.py')
prior=importlib.util.module_from_spec(spec);spec.loader.exec_module(prior)
review=prior.review
validate_scenario_v2=prior.validate_scenario_v2
check_grounding_v2=prior.check_grounding_v2

def original():
 return {p.stem:json.loads(subprocess.check_output(['git','show',f'{BASE}:{p.relative_to(ROOT)}'],cwd=ROOT)) for p in sorted(DATA.glob('*.json'))}

def save(name,value):
 (OUT/name).write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n')

def plan(old,docs,include_extra=True):
 data=copy.deepcopy(old);reasons=collections.defaultdict(list)
 def get(n,k,ids):
  sid=f'sb_api_v3_{n:02}';reasons[sid,k].extend(ids.split(','));return data[sid]['turns'][k]
 def split(t,idx,facts,groups,tags=None):
  """Replace one compound fact with individually scored claims, remap citations."""
  assert len(t['key_facts'])+len(facts)-1<=3
  oldmeta=copy.deepcopy(t['fact_meta'][idx]);assert not oldmeta['accept_alternatives']
  evs=copy.deepcopy(t['evidence']);tail=len(t['key_facts'])
  t['key_facts'][idx]=facts[0]
  for fact in facts[1:]:t['key_facts'].append(fact);t['fact_meta'].append(copy.deepcopy(oldmeta))
  indices=[idx]+list(range(tail,tail+len(facts)-1))
  if tags:
   for i,tag in zip(indices,tags):t['fact_meta'][i]['tags']=tag
  t['evidence']=[e for e in evs if e['fact_idx']!=idx]
  for dest,group in zip(indices,groups):
   for source in group:
    e=copy.deepcopy(evs[source]);e['fact_idx']=dest;t['evidence'].append(e)
 t=get(1,3,'CL-002');split(t,1,['`server.port` sets the listener port.','Command-line arguments override packaged config data.'],[[1],[2,3,4]])
 t=get(1,15,'CL-005');split(t,0,['Enable Problem Details with `spring.mvc.problemdetails.enabled=true`.','The unknown-project example uses `application/problem+json` and title `Unknown project`.'],[[0],[1,2]],tags=[[],['example']])
 t=get(2,14,'CL-008');split(t,0,['The production group contains proddb and prodmq.','Selecting the production group activates production, proddb and prodmq.'],[[1],[0]])
 t=get(9,11,'CL-035');split(t,1,['Activate the profile through spring.profiles.active.','spring.profiles.active is allowed only in non-profile-specific documents.'],[[1],[2]],tags=[[],['condition','negation']])
 t=get(10,0,'CL-037');split(t,1,['A ConnectionFactoryOptionsBuilderCustomizer bean can override ConnectionFactoryOptions.PORT while retaining other external configuration options.','The supplied port-customizer example uses 5432.'],[[1],[1]],tags=[[],['example','confusable']])
 text=docs.get('data/r2dbc.md').text
 quote=next(line for line in text.splitlines()if line.startswith('To customize the connections created'))
 t['evidence'].append({'page':'data/r2dbc.md','quote':quote,'fact_idx':1})
 t=get(10,5,'CL-039');split(t,1,['spring.jdbc.template.max-rows configures the template row cap.','The supplied JDBC template example sets the row cap to 500.'],[[1,2],[2]],tags=[[],['example','confusable']])
 t['evidence']=[e for e in t['evidence']if not(e.get('page')=='data/jdbc-template.md'and e['fact_idx']==1)]
 t['evidence'].append({'page':'data/jdbc-template.md','fact_idx':1,'quote':'spring:\n  jdbc:\n    template:\n      max-rows: 500'})
 t=get(13,11,'CL-044');split(t,1,['Activate a profile group through spring.profiles.active.','Declare spring.profiles.group only in non-profile-specific documents.'],[[1],[2]],tags=[[],['condition']])
 t=get(18,1,'CL-055');split(t,1,['Use @JsonTest with an autowired JacksonTester and isEqualToJson to compare the serialized output with a JSON fixture.','The JSON fixture is in the same package as the test.'],[[1,2,4],[3]],tags=[['example'],['example']])
 t=get(18,7,'CL-056');split(t,0,['Gson mapper configuration uses spring.gson.* properties.','GsonBuilderCustomizer beans provide greater control.'],[[0],[1]])
 t=get(19,4,'CL-060');split(t,1,['@RequestMapping supplies routing information.','@RestController renders the returned string directly to the caller.'],[[1],[2]])
 # Independent document scoring for both requested properties; given values stay
 # in the question/evidence, rather than consume a redundant setup-only slot.
 t=get(15,0,'EX-002')
 t['key_facts'][1]='spring.mvc.apiversion.use.header selects the version header.'
 t['fact_meta'][1]={'source':'doc','accept_alternatives':[],'tags':[]}
 t['key_facts'].append('spring.mvc.apiversion.default selects the fallback version.')
 t['fact_meta'].append({'source':'doc','accept_alternatives':[],'tags':[]})
 t['evidence']=[e for e in t['evidence']if e['fact_idx']!=1]
 version_yaml='spring:\n  mvc:\n    apiversion:\n      default: 1.0.0\n      use:\n        header: X-Version'
 for i in [1,2]:t['evidence'].append({'page':'web/api-versioning.md','fact_idx':i,'quote':version_yaml})
 if include_extra:
  t=get(5,3,'EX-003')
  t['key_facts'][0]='Use @ConfigurationProperties on the record to declare its configuration prefix.'
  t['fact_meta'][0]={'source':'doc','accept_alternatives':[],'tags':[]}
  t['evidence']=[e for e in t['evidence']if e['fact_idx']!=0]
  t['evidence'].append({'page':'configuration/constructor-binding.md','fact_idx':0,'quote':'@ConfigurationProperties("my.service")'})
  t=get(8,11,'EX-001')
  t['key_facts'][0]='spring.mvc.apiversion.use.header selects the version header.'
  t['fact_meta'][0]={'source':'doc','accept_alternatives':[],'tags':[]}
  t['key_facts'][1]='Keep the recalled fallback assignment spring.mvc.apiversion.default=6.4.2.'
  t['evidence']=[e for e in t['evidence']if e['fact_idx']!=0]
  for i in [0,1]:t['evidence'].append({'page':'web/api-versioning.md','fact_idx':i,'quote':version_yaml})
 t=get(20,2,'CL-062')
 t['key_facts'].append('spring.jdbc.template.max-rows is the setting to put in the additional external configuration.')
 t['fact_meta'].append({'source':'doc','accept_alternatives':[],'tags':[]})
 for e in t['evidence']:
  if e.get('page')=='configuration/config-files.md':e['fact_idx']=2
 t['evidence'].append({'page':'data/jdbc-template.md','fact_idx':2,'quote':'spring:\n  jdbc:\n    template:\n      max-rows: 500'})
 t=get(8,16,'CL-034')
 t['key_facts'][0]='src/main/webapp is unsuitable for jar packaging and works only with war packaging.'
 t['key_facts'].append('The application is packaged as an executable jar.')
 t['fact_meta'].append({'source':'user','accept_alternatives':[],'tags':[]})
 for e in t['evidence']:
  if e.get('user_turn')==1:e['fact_idx']=2
 t=get(6,13,'CL-024')
 t['key_facts'][2]='Use --spring.config.additional-location=optional:file:/srv/harbor-overrides/ to load the revised optional directory while preserving the default search.'
 # This applied setting combines recalled user path and documented mechanism;
 # label the origin of the changed payload honestly, do not call it setup.
 t['fact_meta'][2]['source']='user'
 optional=next(line for line in docs.get('configuration/config-files.md').text.splitlines()if 'optional:'in line and 'do not exist'in line)
 t['evidence'].append({'page':'configuration/config-files.md','fact_idx':2,'quote':optional})
 t=get(12,11,'CL-042');t['depends_on']=[1,10]
 t['evidence'].append({'user_turn':1,'fact_idx':0,'quote':'Our browser error marker will be CEDAR-FAIL-83.'})
 # Genuine extra answer clue, not legitimate resolution of a missing antecedent.
 t=get(17,14,'CL-053');t['standalone_question']='For browser cookie behavior, what session-cookie property/value pair does the example show, and what cookie-name regex does the Lax supplier example match?'
 # The broad T0 converter question permits this alternative. T13 explicitly asks
 # for a configurer method, so bean registration is not an alternative there.
 t=get(8,0,'CL-031')
 t['fact_meta'][0]['accept_alternatives']=['Register Converter, GenericConverter, or Formatter beans for automatic MVC registration, retaining Boot MVC auto-configuration without @EnableWebMvc.']
 t['alt_evidence']=[{'page':'web/mvc-auto-configuration.md','fact_idx':0,'alt_idx':0,'quote':'Automatic registration of `Converter`, `GenericConverter`, and `Formatter` beans.'},{'page':'web/mvc-auto-configuration.md','fact_idx':0,'alt_idx':0,'quote':'It replaces the need for `@EnableWebMvc` and the two cannot be used together.'}]
 for s in data.values():prior.fill_derived(s)
 changes=[]
 for sid,s in data.items():
  for b,t in zip(old[sid]['turns'],s['turns']):
   if b!=t:changes.append({'scenario_id':sid,'turn':t['turn'],'issue_ids':reasons[sid,t['turn']],'changed_fields':[k for k in t if t[k]!=b[k]],'before':b,'after':t,'human_verdict':None})
 return data,changes

def check_plan(old,data,changes,docs):
 before=[e for s in old.values()for e in check_grounding_v2(s,docs)]
 after=[e for s in data.values()for e in check_grounding_v2(s,docs)]
 schemas=[e for s in data.values()for e in validate_scenario_v2(s)]
 if schemas:raise ValueError(('schema regression',schemas))
 if before!=after:raise ValueError(('unexpected grounding delta',before,after))
 for c in changes:
  for e in c['after']['evidence']+c['after']['alt_evidence']:
   if 'page'in e and not docs.locate(e['page'],e['quote']):raise ValueError(('quote not found',c['scenario_id'],c['turn'],e))
 for sid,s in data.items():
  assert s['status']=='draft'
  assert {k:v for k,v in s.items()if k!='turns'}=={k:v for k,v in old[sid].items()if k!='turns'}
  for b,t in zip(old[sid]['turns'],s['turns']):
   for key in ['question','answer','asks','turn_type','key_entities','evidence_pages','changes','affects','source_turn']:
    assert t[key]==b[key],(sid,t['turn'],key)
 return after

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--apply',action='store_true');args=ap.parse_args()
 with patch.object(prior,'OUT',OUT):prior.guard_reports()
 old=original();docs=review.audit.load_docs();data,changes=plan(old,docs)
 remaining=check_plan(old,data,changes,docs)
 current={p.stem:json.loads(p.read_text())for p in sorted(DATA.glob('*.json'))}
 previous,_=plan(old,docs,include_extra=False)
 for sid,s in current.items():
  if s not in (old[sid],data[sid],previous[sid]):raise ValueError(f'Refusing to overwrite unknown changes: {sid}')
 if args.apply:
  for sid,s in data.items():
   if s!=current[sid]:(DATA/f'{sid}.json').write_text(json.dumps(s,ensure_ascii=False,indent=1))
 if not args.apply and current!=data:
  print('Verified offline plan; pass --apply. Changed turns:',len(changes));return
 save('changes.json',changes)
 with patch.object(review,'OUT',OUT):review.write()
 revision=hashlib.sha256(json.dumps(data,sort_keys=True).encode()).hexdigest()[:12]
 page=OUT/'human_review.html';page.write_text(page.read_text().replace('springboot-api-v3-review:',f'springboot-api-crosscheck-{revision}:'))
 save('baseline.json',{'commit':BASE,'api_calls':0,'questions_answers_entities_bundles_and_generation_preserved':True,'standalone_question_changed':[['sb_api_v3_17',14]],'revision':revision,'remaining_grounding_errors':remaining})
 print('Changed turns:',len(changes),'remaining grounding:',len(remaining))

if __name__=='__main__':main()
