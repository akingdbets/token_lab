"""Reproducible, offline minimal corrections to API drafts, never generation.

Historical API response/log files and original validators are immutable.
--apply accepts only exact baseline or already-patched files; no unknown edits.
"""
from __future__ import annotations
import argparse,copy,hashlib,importlib.util,json,re,subprocess,sys
from pathlib import Path
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
BASE='cbd9caf7f41d71a38debe60ef03eb33ee9994552'
DATA=ROOT/'data/evalsets/springboot-multiturn-v2-api'
OUT=ROOT/'docs/experiments/springboot_multiturn_v2/api_corrections'
sys.path.insert(0,str(ROOT/'src'))
spec=importlib.util.spec_from_file_location('api_review',ROOT/'scripts/review_springboot_api.py')
review=importlib.util.module_from_spec(spec);spec.loader.exec_module(review)
from multiturn.scenario_v2 import validate_scenario_v2,check_grounding_v2,fill_derived,chain_turns,section_of

def original():
 return {p.stem:json.loads(subprocess.check_output(['git','show',f'{BASE}:{p.relative_to(ROOT)}'],cwd=ROOT)) for p in sorted(DATA.glob('*.json'))}

def plan(old):
 data=copy.deepcopy(old);reasons={}
 def turn(n,k,why):
  sid=f'sb_api_v3_{n:02}';reasons.setdefault((sid,k),[]).append(why);return data[sid]['turns'][k]
 def add_doc(t,fact,page,quote,tags=()):
  idx=len(t['key_facts']);assert idx<3
  t['key_facts'].append(fact);t['fact_meta'].append({'source':'doc','accept_alternatives':[],'tags':list(tags)})
  t['evidence'].append({'page':page,'quote':quote,'fact_idx':idx})
 static_quote='By default, resources are mapped on `/**`, but you can tune that with the `spring.mvc.static-path-pattern` property.'
 for n,k,userfact in [(4,10,'The chosen static URL mapping is /assets-vault/**.'),(8,1,'The chosen browser asset mapping is /console-assets/**.'),(8,4,'The updated browser asset mapping is /browser-kit/**.')]:
  t=turn(n,k,'Split user-provided path from the requested document property; preserve Q/A and existing setup slot.')
  t['key_facts'][0]=userfact
  t['evidence']=[e for e in t['evidence'] if not(e['fact_idx']==0 and 'page'in e)]
  add_doc(t,'spring.mvc.static-path-pattern configures the static-resource URL mapping.','web/static-content.md',static_quote)
 t=turn(4,11,'Score the explicitly requested mapping property separately from the supplied new path and the distinct resource-location property.')
 add_doc(t,'spring.mvc.static-path-pattern configures the static-resource URL mapping.','web/static-content.md',static_quote)
 t=turn(11,10,'Split user-provided profile name from the active-profile property; do not score document knowledge as setup.')
 t['key_facts'][0]='The dedicated test profile is repo-lab-73.'
 add_doc(t,'spring.profiles.active selects the active profiles.','configuration/profiles.md','You can use a `spring.profiles.active` `Environment` property to specify which profiles are active.')
 t=turn(15,1,'Split supplied port value from listener property knowledge; preserve example port as its own fact.')
 t['key_facts'][0]="The project's local port is 9187."
 add_doc(t,'server.port configures the HTTP listener port.','web/embedded-server-customization.md','Network settings: Listen port for incoming HTTP requests (`server.port`), interface address to bind to (`server.address`), and so on.')
 version_yaml='spring:\n  mvc:\n    apiversion:\n      default: 1.0.0\n      use:\n        header: X-Version'
 t=turn(15,4,'Separate the supplied header from its requested property; use literal parent-to-leaf YAML as direct evidence.')
 t['key_facts'][0]='The new project version header is X-Edition-Track.'
 add_doc(t,'spring.mvc.apiversion.use.header configures the API version header.','web/api-versioning.md',version_yaml)
 negotiation_yaml='spring:\n  mvc:\n    contentnegotiation:\n      favor-parameter: true\n      parameter-name: "myparam"'
 t=turn(15,11,'Restore scoring of the requested parameter-name assignment without changing the rename or suffix-default fact.')
 add_doc(t,'spring.mvc.contentnegotiation.parameter-name configures the negotiation parameter name.','web/content-negotiation.md',negotiation_yaml)
 t=turn(5,4,'Score the annotation explicitly requested by the unchanged question, independently from the user prefix and Component restriction.')
 add_doc(t,'Use @ConfigurationProperties to set the configuration-properties prefix.','configuration/constructor-binding.md','@ConfigurationProperties("my.service")')
 t=turn(5,11,'Name the requested @Profile identifier in the existing location fact; no new requirement added.')
 t['key_facts'][1]='For @EnableConfigurationProperties registration, @Profile belongs on the enabling @Configuration class.'
 t=turn(14,0,'Score the settings-type annotation requested alongside enabling configuration annotations.')
 add_doc(t,'Use @ConfigurationProperties on the settings type to declare its prefix.','configuration/enabling-properties.md','@ConfigurationProperties("some.properties")')
 t=turn(16,2,'Include the exact requested @Import annotation in the already-scored explicit-import fact.')
 t['key_facts'][1]='The no-scanning example uses @Import({ SomeConfiguration.class, AnotherConfiguration.class }).'
 t=turn(20,0,'Add the datasource username property requested by the original question, using full direct datasource YAML rather than JNDI inference.')
 add_doc(t,'spring.datasource.username configures the datasource username.','data/datasources.md','spring:\n  datasource:\n    url: "jdbc:mysql://localhost/test"\n    username: "dbuser"\n    password: "dbpass"')
 timeout_quote='To configure the timeout period, configure the `spring.lifecycle.timeout-per-shutdown-phase` property, as shown in the following example:'
 t=turn(20,3,'Separate the supplied grace period from the requested timeout property, keeping the customizer example separate.')
 t['key_facts'][0]="The project's shutdown grace period is 37s."
 add_doc(t,'spring.lifecycle.timeout-per-shutdown-phase configures the shutdown grace period.','web/graceful-shutdown.md',timeout_quote)
 t=turn(20,4,'Score the requested timeout property rather than only supplied duration and default graceful shutdown behavior.')
 add_doc(t,'spring.lifecycle.timeout-per-shutdown-phase configures the shutdown grace period.','web/graceful-shutdown.md',timeout_quote)
 t=turn(10,1,'Score the explicitly requested record-prefix annotation separately from supplied prefix and constructor/registration rules.')
 add_doc(t,'Use @ConfigurationProperties on the settings record to declare its prefix.','configuration/constructor-binding.md','@ConfigurationProperties("my.service")')
 t=turn(15,17,'Separate recalled user port from document property name; retain the customizer interface as its own fact.')
 t['key_facts'][0]='The chosen local port is 9187.'
 add_doc(t,'server.port configures the HTTP listener port.','web/embedded-server-customization.md','Network settings: Listen port for incoming HTTP requests (`server.port`), interface address to bind to (`server.address`), and so on.')
 t=turn(3,0,'The question does not mandate addFormatters; admit the independently documented automatic Formatter-bean registration alternative.')
 t['fact_meta'][2]['accept_alternatives']=['Register custom Formatter beans for automatic MVC registration, retaining Boot auto-configuration without @EnableWebMvc.']
 t['alt_evidence']=[{'page':'web/mvc-auto-configuration.md','quote':'Automatic registration of `Converter`, `GenericConverter`, and `Formatter` beans.','fact_idx':2,'alt_idx':0},
  {'page':'web/mvc-auto-configuration.md','quote':'It replaces the need for `@EnableWebMvc` and the two cannot be used together.','fact_idx':2,'alt_idx':0}]
 t=turn(12,6,'Restore the literal Markdown escape in the source quote; keep its claim and answer unchanged.')
 for e in t['evidence']:
  if 'directive' in e['quote']:e['quote']=e['quote'].replace('Application`-annotated','Application`\\-annotated')
 changes=[]
 for sid,s in data.items():
  for a,b in zip(s['turns'],old[sid]['turns']):
   if a!=b:changes.append({'scenario_id':sid,'turn':a['turn'],'reason':reasons[sid,a['turn']],
    'changed_fields':[key for key in a if a[key]!=b.get(key)],'before':b,'after':a,'question_changed':a['question']!=b['question'],'answer_changed':a['answer']!=b['answer']})
 return data,changes

def guard_reports():
 def has_human_work(value):
  if isinstance(value,dict):
   if value.get('human_verdict') is not None:return True
   if any(value.get(k) for k in ('human_note','human_comment','human_approved_at','reviewer')):return True
   return any(has_human_work(v) for v in value.values())
  return isinstance(value,list) and any(has_human_work(v) for v in value)
 for name in ('human_review.json','semantic_findings.json','grounding_cases.json','identifier_warning_recheck.json','technical_review_notes.json'):
  path=OUT/name
  if path.exists() and has_human_work(json.loads(path.read_text())):
   raise ValueError(f'Refusing to overwrite human review work: {path}')

def save(name,value):
 (OUT/name).write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n')

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--apply',action='store_true');a=ap.parse_args()
 guard_reports()
 old=original();planned,changes=plan(old);docs=review.audit.load_docs();OUT.mkdir(exist_ok=True)
 # Refuse unverified quotes or unexpected schema/grounding regressions before mutation.
 original_errors=[e for s in old.values()for e in check_grounding_v2(s,docs)]
 expected_errors=[e for e in original_errors if not(e.startswith('sb_api_v3_12 턴 6: 인용문이'))]
 expected_remaining=len(expected_errors)
 for sid,s in planned.items():
  if validate_scenario_v2(s):raise ValueError((sid,validate_scenario_v2(s)))
 for c in changes:
  for e in c['after']['evidence']+c['after']['alt_evidence']:
   if 'page'in e and not docs.locate(e['page'],e['quote']):raise ValueError(('unverified quote',c['scenario_id'],c['turn'],e))
 remaining=sum(len(check_grounding_v2(s,docs))for s in planned.values())
 current_errors=[e for s in planned.values()for e in check_grounding_v2(s,docs)]
 if current_errors!=expected_errors:raise ValueError(('Unexpected grounding change',current_errors,expected_errors))
 prior={sid:copy.deepcopy(s) for sid,s in planned.items()}
 for sid,k in [('sb_api_v3_03',0)]:
  prior[sid]['turns'][k]=copy.deepcopy(old[sid]['turns'][k])
 if a.apply:
  for sid,s in planned.items():
   p=DATA/f'{sid}.json';current=json.loads(p.read_text())
   if current not in (old[sid],s) and current != prior.get(sid):raise ValueError(f'Refusing unknown existing edits: {sid}')
  for sid,s in planned.items():
   if s!=old[sid]:(DATA/f'{sid}.json').write_text(json.dumps(s,ensure_ascii=False,indent=1))
 current={p.stem:json.loads(p.read_text())for p in sorted(DATA.glob('*.json'))}
 if current!=planned:raise SystemExit('Patch prepared/verified but not applied. Use --apply.')
 save('changes.json',changes)
 with patch.object(review,'OUT',OUT):
  report,rows=review.build();save('validation.json',report);save('human_review.json',rows);review.write()
  page=OUT/'human_review.html';revision=hashlib.sha256(json.dumps(current,sort_keys=True).encode()).hexdigest()[:12]
  page.write_text(page.read_text().replace("springboot-api-v3-review:",f"springboot-api-corrections-{revision}:"))
 save('baseline.json',{'commit':BASE,'scenario_hashes':{sid:hashlib.sha256(json.dumps(s,sort_keys=True).encode()).hexdigest()for sid,s in old.items()},'api_calls':0,'all_questions_answers_and_generation_preserved':all(
  {k:v for k,v in s.items() if k!='turns'}=={k:v for k,v in old[sid].items()if k!='turns'} and all(t['question']==b['question'] and t['answer']==b['answer'] and t['standalone_question']==b['standalone_question'] and t['turn_type']==b['turn_type'] and t['key_entities']==b['key_entities'] and t['depends_on']==b['depends_on'] and t['evidence_pages']==b['evidence_pages'] for t,b in zip(s['turns'],old[sid]['turns'])) for sid,s in current.items())})
 print('Corrected turns:',len(changes),'remaining grounding errors:',remaining)

if __name__=='__main__':main()
