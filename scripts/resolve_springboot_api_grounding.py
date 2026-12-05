"""Resolve API grounding using exact YAML witnesses and local protocol edits.

No model calls. Baseline backups are copied byte-for-byte from Git. Refuse
unknown data or human verdicts; preserve all generation metadata and drafts.
"""
from __future__ import annotations
import argparse,copy,hashlib,importlib.util,json,subprocess
from collections import Counter
from pathlib import Path
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
BASE='393cc3fc21d56f4430a406056713ab7a90867779'
DATA=ROOT/'data/evalsets/springboot-multiturn-v2-api'
OUT=ROOT/'docs/experiments/springboot_multiturn_v2/grounding_resolution'
spec=importlib.util.spec_from_file_location('api_fix',ROOT/'scripts/springboot_api_corrections.py')
prior=importlib.util.module_from_spec(spec);spec.loader.exec_module(prior)
from multiturn.scenario_v2 import fill_derived,validate_scenario_v2,check_grounding_v2
from multiturn.yaml_grounding import yaml_property_witnesses

# New position -> original position. All 19 conversations, questions and answers
# retained. Move the immutable-settings followup together with its introduction.
ORDER_06=[0,1,2,3,4,7,5,6,8,11,9,13,10,12,15,14,16,17,18]

def baseline():
 return {p.stem:json.loads(subprocess.check_output(['git','show',f'{BASE}:{p.relative_to(ROOT)}'],cwd=ROOT)) for p in sorted(DATA.glob('*.json'))}

def plan(old):
 data=copy.deepcopy(old);s=data['sb_api_v3_06'];mapping={k:i for i,k in enumerate(ORDER_06)}
 s['turns']=[s['turns'][k]for k in ORDER_06]
 for i,t in enumerate(s['turns']):
  t['turn']=i;t['depends_on']=[mapping[k]for k in t['depends_on']]
  if t['source_turn']is not None:t['source_turn']=mapping[t['source_turn']]
  if t['affects']is not None:t['affects']=[mapping[k]for k in t['affects']]
  for e in t['evidence']+t['alt_evidence']:
   if'user_turn'in e:e['user_turn']=mapping[e['user_turn']]
 s['turns'][0]['evidence_pages']=['configuration/profiles.md','web/embedded-server-customization.md']
 s['turns'][4]['evidence_pages']=['configuration/property-precedence.md']
 port_quote='Network settings: Listen port for incoming HTTP requests (`server.port`), interface address to bind to (`server.address`), and so on.'
 for k in [0,4]:
  t=s['turns'][k];idx=len(t['key_facts']);assert idx==2
  t['key_facts'].append('server.port configures the HTTP listener port.')
  t['fact_meta'].append({'source':'doc','accept_alternatives':[],'tags':[]})
  t['evidence'].append({'page':'web/embedded-server-customization.md','fact_idx':idx,'quote':port_quote})
 t=s['turns'][14];t.update(turn_type='same_doc_new_topic',evidence_pages=[],depends_on=[0],source_turn=0)
 # Fresh ##, repository-code retrieval remains a single code fact.
 t=data['sb_api_v3_11']['turns'][7]
 t.update(question='For revision-history support, what repository declaration does the sample use to combine revision access with the entity repository?',
  standalone_question='For revision-history support, what repository declaration does the sample use to combine revision access with the entity repository?',
  asks=['Sample repository declaration combining revision access with the entity repository'],
  answer='public interface CountryRepository extends RevisionRepository<Country, Long, Integer>, Repository<Country, Long> {',
  key_facts=['The sample declares CountryRepository extending RevisionRepository<Country, Long, Integer> and Repository<Country, Long>.'],
  fact_meta=[{'source':'doc','accept_alternatives':[],'tags':['example']}],
  key_entities=['CountryRepository','RevisionRepository','Country','Long','Integer'],
  evidence=[{'page':'data/jpa-and-repositories.md','fact_idx':0,'quote':'public interface CountryRepository extends RevisionRepository<Country, Long, Integer>, Repository<Country, Long> {'}])
 # Keep Jackson 2 module/mapper; replace the reused preface lifecycle question
 # with customization facts actually under the untouched Jackson 2 ## section.
 t=data['sb_api_v3_18']['turns'][15]
 t.update(question='A migration branch still needs Jackson 2. Which module supplies its auto-configuration and which mapper bean does it create, and how can that mapper be customized?',
  standalone_question='Which module supplies Jackson 2 auto-configuration, which mapper bean does it create, and how can that mapper be customized?',
  asks=['Jackson 2 module and mapper','Jackson 2 configuration properties and customizer bean type'],
  answer='spring-boot-jackson2 supplies the deprecated auto-configuration and automatically configures an ObjectMapper bean when the module is on the classpath. Customize it with spring.jackson2.* properties or Jackson2ObjectMapperBuilderCustomizer beans.',
  key_facts=['The spring-boot-jackson2 module automatically configures an ObjectMapper bean when present on the classpath.','spring.jackson2.* properties customize Jackson 2 configuration.','Jackson2ObjectMapperBuilderCustomizer beans provide more control.'],
  fact_meta=[{'source':'doc','accept_alternatives':[],'tags':['condition','confusable']},{'source':'doc','accept_alternatives':[],'tags':[]},{'source':'doc','accept_alternatives':[],'tags':[]}],
  key_entities=['spring-boot-jackson2','ObjectMapper','spring.jackson2.*','Jackson2ObjectMapperBuilderCustomizer'],
  evidence=t['evidence'][:2]+[{'page':'configuration/json.md','fact_idx':1,'quote':'Several `spring.jackson2.*` configuration properties are provided for customizing the configuration.'},{'page':'configuration/json.md','fact_idx':2,'quote':'To take more control, define one or more `Jackson2ObjectMapperBuilderCustomizer` beans.'}])
 # These two previously passed ##/### matching but violated prompt-level ##.
 # Resolve them too instead of presenting partial protocol compliance as final.
 t=data['sb_api_v3_03']['turns'][14]
 t.update(question='For a separate utility that uses the JSON-B API, which bean is auto-configured when an implementation is on the classpath, and which implementation is preferred?',
  standalone_question='For a utility using the JSON-B API with an implementation on the classpath, which bean is auto-configured and which implementation is preferred?',
  asks=['Auto-configured JSON-B bean','Preferred JSON-B implementation'],
  answer='A Jsonb bean is automatically configured. Eclipse Yasson is the preferred implementation, for which dependency management is provided.',
  key_facts=['A Jsonb bean is automatically configured when the JSON-B API and an implementation are on the classpath.','Eclipse Yasson is the preferred JSON-B implementation.'],
  fact_meta=[{'source':'doc','accept_alternatives':[],'tags':['condition']},{'source':'doc','accept_alternatives':[],'tags':[]}],
  key_entities=['Jsonb','Eclipse Yasson'],
  evidence=[{'page':'configuration/json.md','fact_idx':0,'quote':'When the JSON-B API and an implementation are on the classpath a `Jsonb` bean will be automatically configured.'},{'page':'configuration/json.md','fact_idx':1,'quote':'The preferred JSON-B implementation is Eclipse Yasson for which dependency management is provided.'}])
 t=data['sb_api_v3_15']['turns'][14]
 t.update(question='When kotlinx-serialization-json is on the classpath, which bean is automatically configured and which property namespace customizes it?',
  standalone_question='When kotlinx-serialization-json is on the classpath, which bean is automatically configured and which property namespace customizes it?',
  asks=['Auto-configured Kotlin serialization bean','Kotlin serialization property namespace'],
  answer='A Json bean is automatically configured. Customize its configuration with spring.kotlinx.serialization.json.* properties.',
  key_facts=['A Json bean is automatically configured when kotlinx-serialization-json is on the classpath.','spring.kotlinx.serialization.json.* properties customize the Kotlin serialization configuration.'],
  fact_meta=[{'source':'doc','accept_alternatives':[],'tags':['condition']},{'source':'doc','accept_alternatives':[],'tags':[]}],
  key_entities=['kotlinx-serialization-json','Json','spring.kotlinx.serialization.json.*'],
  evidence=[{'page':'configuration/json.md','fact_idx':0,'quote':'When `kotlinx-serialization-json` is on the classpath a [Json](https://kotlinlang.org/api/kotlinx.serialization/kotlinx-serialization-json/kotlinx.serialization.json/-json/) bean is automatically configured.'},{'page':'configuration/json.md','fact_idx':1,'quote':'Several `spring.kotlinx.serialization.json.*` configuration properties are provided for customizing the configuration.'}])
 for s in data.values():fill_derived(s)
 return data

def check(data,docs):
 errors=[]
 for sid,s in data.items():
  errors+=validate_scenario_v2(s)+check_grounding_v2(s,docs)
  attached=Counter(p for t in s['turns']for p in t['evidence_pages'])
  if set(attached)!=set(s['bundle'])or any(n!=1 for n in attached.values()):errors.append(f'{sid}: attachment mismatch {attached}')
  assert s['status']=='draft'
 if errors:raise ValueError(errors)

def save(name,obj):
 (OUT/name).write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n')

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--apply',action='store_true');args=ap.parse_args()
 with patch.object(prior,'OUT',OUT):prior.guard_reports()
 old=baseline();data=plan(old);docs=prior.review.audit.load_docs();check(data,docs)
 assert all({k:v for k,v in s.items()if k!='turns'}=={k:v for k,v in old[sid].items()if k!='turns'}for sid,s in data.items())
 current={p.stem:json.loads(p.read_text())for p in sorted(DATA.glob('*.json'))}
 for sid,s in current.items():
  if s not in(old[sid],data[sid]):raise ValueError(f'Unknown modifications: {sid}')
 if not args.apply:
  print('Verified: 20/20 schema and grounding; unique complete bundles. No data written.');return
 OUT.mkdir(exist_ok=True);backup=OUT/'baseline_data';backup.mkdir(exist_ok=True)
 for sid,s in data.items():
  p=DATA/f'{sid}.json';raw=subprocess.check_output(['git','show',f'{BASE}:{p.relative_to(ROOT)}'],cwd=ROOT)
  bp=backup/p.name
  if bp.exists()and bp.read_bytes()!=raw:raise ValueError(f'Unknown backup bytes: {bp}')
  bp.write_bytes(raw)
  if current[sid]!=s:p.write_text(json.dumps(s,ensure_ascii=False,indent=1))
 changes=[]
 for sid,s in data.items():
  mapping=ORDER_06 if sid=='sb_api_v3_06'else list(range(len(s['turns'])))
  for k,t in enumerate(s['turns']):
   b=old[sid]['turns'][mapping[k]]
   if t!=b:changes.append({'scenario_id':sid,'original_turn':mapping[k],'turn':k,'before':b,'after':t,'changed_fields':[key for key in t if t[key]!=b[key]],'human_verdict':None})
 save('changes.json',changes);save('timeline_06.json',{'new_to_old':ORDER_06,'questions_answers_unchanged':True,'all_original_turns_preserved':True})
 with patch.object(prior.review,'OUT',OUT):prior.review.write()
 page=OUT/'human_review.html';revision=hashlib.sha256(json.dumps(data,sort_keys=True).encode()).hexdigest()[:12]
 page.write_text(page.read_text().replace('springboot-api-v3-review:',f'springboot-grounding-{revision}:'))
 witnesses=[]
 for n,k,entity,page in [(3,3,'spring.mvc.contentnegotiation.parameter-name','web/content-negotiation.md'),(8,2,'spring.web.resources.chain.strategy.fixed.version','web/static-content.md'),(8,5,'spring.mvc.apiversion.use.header','web/api-versioning.md'),(8,11,'spring.mvc.apiversion.use.header','web/api-versioning.md')]:
  doc=docs.get(page);found=[{'path':name,'line':line}for name,line in yaml_property_witnesses(doc.text)if name==entity];assert found
  witnesses.append({'scenario_id':f'sb_api_v3_{n:02}','turn':k,'entity':entity,'page':page,'document_sha256':doc.sha256,'witnesses':found})
 save('yaml_witnesses.json',witnesses)
 print('Applied local resolution. No API calls.')

if __name__=='__main__':main()
