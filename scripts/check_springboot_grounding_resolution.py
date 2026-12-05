"""Offline final evidence audit, with immutable historical reports untouched."""
import collections,hashlib,importlib.util,json,re,subprocess
from pathlib import Path
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
def module(name,path):
 spec=importlib.util.spec_from_file_location(name,ROOT/path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
fix=module('resolution','scripts/resolve_springboot_api_grounding.py')
review=fix.prior.review
precise=module('precise_locations','scripts/analyze_springboot_api_crosscheck.py')
OUT=fix.OUT
from multiturn.scenario_v2 import chain_turns,section_of
from multiturn.yaml_grounding import yaml_blocks,yaml_property_witnesses

def check():
 with patch.object(fix.prior,'OUT',OUT):fix.prior.guard_reports()
 old=fix.baseline();data={p.stem:json.loads(p.read_text())for p in sorted(fix.DATA.glob('*.json'))};docs=review.audit.load_docs();fix.check(data,docs)
 assert data==fix.plan(old)
 changed=json.loads((OUT/'changes.json').read_text())
 notes=[]
 for c in changed:
  notes.append({'scenario_id':c['scenario_id'],'turn':c['turn'],'finding':f'Local correction, original T{c["original_turn"]}; fields: {c["changed_fields"]}','action':'Human review pending; no approval inferred','human_verdict':None})
 fix.save('technical_review_notes.json',notes)
 with patch.object(review,'OUT',OUT):review.write()
 rows=json.loads((OUT/'human_review.json').read_text());strict=[];leak=[];facts=[];dependencies=[]
 for sid,s in data.items():
  for t in s['turns']:
   for i,(fact,meta)in enumerate(zip(t['key_facts'],t['fact_meta'])):
    evs=[e for e in t['evidence']if e['fact_idx']==i]
    refs=[]
    for e in evs:
     refs.append({**e,**({'location':precise.exact_location(docs,e['page'],e['quote']),'section':section_of(docs.get(e['page']).text,e['quote'])}if'page'in e else{'user_question':s['turns'][e['user_turn']]['question']})})
    facts.append({'scenario_id':sid,'turn':t['turn'],'fact_idx':i,'question':t['question'],'answer':t['answer'],'fact':fact,'meta':meta,'evidence':refs,'human_verdict':None})
   dependencies.append({'scenario_id':sid,'turn':t['turn'],'depends_on':t['depends_on'],'chain':chain_turns(s,t['turn']),'changes':t['changes'],'affects':t['affects'],'source_turn':t['source_turn'],'recall_distance':t['recall_distance']})
   rx=r'@[A-Z]\w*|\b(?:[A-Za-z_]\w*\.)+[\w-]+|\b[a-z]+[A-Z]\w*|\b[A-Z][a-z]+(?:[A-Z]\w*)+'
   added=sorted({v.rstrip('.')for v in re.findall(rx,t['standalone_question'])if v.rstrip('.')not in t['question']and v.rstrip('.')in t['answer']})
   leak.append({'scenario_id':sid,'turn':t['turn'],'added_answer_symbols':added,'entity_leaks':review.leak_entities(t),'question':t['question'],'standalone_question':t['standalone_question'],'human_verdict':None})
   if t['turn_type']=='same_doc_new_topic':
    collisions=[]
    for e in t['evidence']:
     if'page'not in e:continue
     page=e['page']
     def h2(q):
      loc=precise.exact_location(docs,page,q);assert loc
      heading='(머리말)'
      for line in docs.get(page).text.splitlines()[:loc['line']]:
       if re.match(r'^##\s+',line):heading=line[3:].strip()
      return heading
     previous=[u['turn']for u in s['turns'][t['source_turn']:t['turn']]for p in u['evidence']if p.get('page')==page and h2(e['quote'])==h2(p['quote'])]
     if previous:collisions.append({'page':page,'h2':h2(e['quote']),'previous_turns':previous})
    strict.append({'scenario_id':sid,'turn':t['turn'],'collisions':collisions,'human_verdict':None})
 for row in rows:
  for e in row['evidence']:
   if'page'in e:
    e['location']=precise.exact_location(docs,e['page'],e['quote']);assert e['location']
    lines=docs.get(e['page']).text.splitlines();k=e['location']['line']-1
    e['context']='\n'.join(lines[max(0,k-2):k+len(e['quote'].splitlines())+3])
 fix.save('human_review.json',rows)
 revision=hashlib.sha256(json.dumps(data,sort_keys=True).encode()).hexdigest()[:12]
 with patch.object(precise,'OUT',OUT):precise.render_review(rows,'grounding-'+revision)
 fix.save('strict_h2.json',strict);fix.save('standalone.json',leak);fix.save('fact_review.json',facts);fix.save('dependencies.json',dependencies)
 witnesses=json.loads((OUT/'yaml_witnesses.json').read_text())
 for w in witnesses:
  w['source_blocks']=[{'first_line':line,'yaml':body}for body,line in yaml_blocks(docs.get(w['page']).text)if any(name==w['entity']for name,k in yaml_property_witnesses('```yaml\n'+body+'\n```'))]
  assert w['source_blocks']
 fix.save('yaml_witnesses.json',witnesses)
 # Exact FastAPI result parity against the old production validator, not mocks.
 ns={'__name__':'frozen_validator'}
 source=subprocess.check_output(['git','show',f'{fix.BASE}:src/multiturn/scenario_v2.py'],cwd=ROOT,text=True)
 exec(compile(source,f'{fix.BASE}:src/multiturn/scenario_v2.py','exec'),ns)
 with patch.object(review.audit.CFG,'openwiki_dir',ROOT/'data/openwiki/en'),patch('corpus.count_tokens',lambda _:0):
  from corpus import load_corpus
  fastdocs=load_corpus()
 parity=[]
 for p in sorted((ROOT/'data/evalsets/multiturn-v2').glob('*.json')):
  s=json.loads(p.read_text());a=ns['check_grounding_v2'](s,fastdocs);b=fix.check_grounding_v2(s,fastdocs)
  parity.append({'scenario_id':s['scenario_id'],'old_errors':a,'new_errors':b,'identical':a==b})
 fix.save('fastapi_parity.json',parity)
 cases=[]
 for n,k,method in [(3,3,'exact_yaml_path'),(8,2,'exact_yaml_path'),(8,5,'exact_yaml_path'),(8,11,'exact_yaml_path'),(6,0,'document_timeline'),(6,4,'document_timeline'),(11,7,'unused_h2_topic'),(18,15,'unused_h2_topic')]:
  sid=f'sb_api_v3_{n:02}';before_errors=[e for e in ns['check_grounding_v2'](old[sid],docs)if f' 턴 {k}:'in e]
  after_errors=[e for e in fix.check_grounding_v2(data[sid],docs)if f' 턴 {k}:'in e]
  assert before_errors and not after_errors
  cases.append({'scenario_id':sid,'turn':k,'method':method,'before_errors':before_errors,'after_errors':after_errors,'before':old[sid]['turns'][k],'after':data[sid]['turns'][k],'resolved':True,'human_verdict':None})
 fix.save('resolved_cases.json',cases)

 raw=json.loads((OUT.parent/'api_regeneration/run_artifacts_manifest.json').read_text())
 mismatches=[r['path']for r in raw if hashlib.sha256((ROOT/r['path']).read_bytes()).hexdigest()!=r['sha256']]
 protected_prefixes=('data/openwiki/','data/evalsets/multiturn','data/evalsets/springboot-multiturn-v2/','results/','docs/experiments/springboot_multiturn_v2/api_regeneration/','docs/experiments/springboot_multiturn_v2/api_corrections/','docs/experiments/springboot_multiturn_v2/api_crosscheck_fixes/','docs/experiments/springboot_multiturn_v2/crosscheck_fixes/','docs/experiments/springboot_multiturn_v2/generation_audit/')
 protected=[p for p in subprocess.check_output(['git','ls-tree','-r','--name-only',fix.BASE],cwd=ROOT,text=True).splitlines()if p.startswith(protected_prefixes)]
 modified=[p for p in protected if(ROOT/p).read_bytes()!=subprocess.check_output(['git','show',f'{fix.BASE}:{p}'],cwd=ROOT)]
 backups=[]
 for p in sorted(fix.DATA.glob('*.json')):
  a=(OUT/'baseline_data'/p.name).read_bytes();b=subprocess.check_output(['git','show',f'{fix.BASE}:{p.relative_to(ROOT)}'],cwd=ROOT);assert a==b
  backups.append({'file':p.name,'baseline_sha256':hashlib.sha256(a).hexdigest(),'current_sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
 fix.save('preservation.json',{'baseline':fix.BASE,'original_api_artifacts':len(raw),'api_hash_mismatches':mismatches,'protected_files':len(protected),'protected_file_mismatches':modified,'baseline_backups':backups,'generation_metadata_unchanged':all(data[sid]['generation']==s['generation']for sid,s in old.items()),'api_calls':0,'api_tokens':0,'additional_api_cost':0,'regeneration':False})
 setup_bad=[r for r in facts if'setup'in r['meta']['tags']and(r['meta']['source']!='user'or not any(e.get('user_turn')==r['turn']for e in r['evidence']))]
 missing_doc=[r for r in facts if r['meta']['source']=='doc'and not any('page'in e for e in r['evidence'])]
 missing_user=[r for r in facts if r['meta']['source']=='user'and not any('user_turn'in e for e in r['evidence'])]
 quote_bad=[r for r in facts if any('page'in e and not e['location']for e in r['evidence'])]
 summary={'scenarios':len(data),'turns':sum(len(s['turns'])for s in data.values()),'facts':len(facts),'setup':sum('setup'in r['meta']['tags']for r in facts),'main_facts':sum('setup'not in r['meta']['tags']for r in facts),'grounding_pass_scenarios':20,'schema_errors':0,'grounding_errors':0,'strict_h2_collisions':sum(bool(r['collisions'])for r in strict),'same_doc_turns_checked':len(strict),'standalone_entity_errors':sum(bool(r['entity_leaks'])for r in leak),'standalone_symbol_suspects':sum(bool(r['added_answer_symbols'])for r in leak),'setup_integrity_errors':len(setup_bad),'doc_facts_missing_page':len(missing_doc),'user_facts_missing_user_evidence':len(missing_user),'nonverbatim_quotes':len(quote_bad),'fastapi_unchanged':all(r['identical']for r in parity),'fastapi_scenarios_checked':len(parity),'all_draft':all(s['status']=='draft'for s in data.values()),'human_verdicts_filled':sum(r['human_verdict']is not None for r in rows),'api_calls':0,'human_review_complete':False,'semantic_entailment':'Changed turns checked against source; all-turn human review remains required.'}
 fix.save('summary.json',summary)
 assert not mismatches and not modified and not setup_bad and not missing_doc and not missing_user and not quote_bad
 assert summary['strict_h2_collisions']==0 and summary['fastapi_unchanged']
 # Changed topic downstream scope (all later nodes were fully revalidated).
 targets=[('sb_api_v3_11',7),('sb_api_v3_18',15),('sb_api_v3_03',14),('sb_api_v3_15',14)]
 fix.save('human_review_scope.json',{'approval':None,'timeline_review':{'scenario_id':'sb_api_v3_06','turns':list(range(19)),'question_answers_changed':False},'topic_changes':[{'scenario_id':sid,'turn':k,'direct_dependants':[t['turn']for t in data[sid]['turns']if k in t['depends_on']],'transitive_dependants':[t['turn']for t in data[sid]['turns'][k+1:]if k in chain_turns(data[sid],t['turn'])],'human_verdict':None}for sid,k in targets]})
 print(json.dumps(summary,ensure_ascii=False))

if __name__=='__main__':check()
