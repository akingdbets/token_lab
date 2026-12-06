"""Formal, preregistered Wikivoyage dataset orchestration; no performance subset."""
from __future__ import annotations
import argparse
from collections import Counter,defaultdict
from concurrent.futures import ThreadPoolExecutor,as_completed
from pathlib import Path
import json,re,hashlib
from wikivoyage import read_json,write_json,digest,distribution
from wikivoyage_markdown import ROOT,SOURCE,DEST,AUDIT,read_audit
from wikivoyage_markdown_validate import corpus_at

BUNDLES=ROOT/'docs/experiments/wikivoyage_multiturn_v2/bundles.json'
OUT=ROOT/'data/evalsets/wikivoyage-multiturn-v2'
PUBLIC=ROOT/'docs/analysis/wikivoyage-eval'
RUN=ROOT/'results/wikivoyage-formal'
GROUPS=[('Europe',[[1,2,3],[4,5,6],[7,8,9],[10,1,4]]),
('Asia',[[11,12,13],[14,15,16],[17,18,19],[20,14,16]]),
('Africa',[[21,22,23],[24,25,26],[27,28,29],[30,21,25]]),
('Americas',[[31,32,33],[34,35,36],[37,38,40],[31,35,38]]),
('Oceania',[[41,42,43],[44,45,46],[48,49,50],[41,45,49]])]


def category(text):
    context=' '.join(re.findall(r'^Section context: (.*)$',text,re.M)).lower()
    for k,r in [('transport',r'get in|get around|rail|bus|airport'),('accommodation',r'sleep|hotel|accommodation'),
                ('food',r'\beat\b|drink|food'),('safety',r'safe|cope|crime'),('sights',r'\bsee\b|\bdo\b|attraction')]:
        if re.search(r,context):return k
    return 'overview'


def prepare():
    manifest=read_json(AUDIT/'manifest.json');originals=read_json(SOURCE/'manifest.json')
    source_info={p['id']:p for p in originals['pages']};candidates=defaultdict(list);exclusions=Counter()
    for source in manifest['sources']:
        if not source['eligible']:continue
        data=read_audit(AUDIT/(source['source_id']+'.json.gz'))
        unsafe=[t for t in data['templates'] if t['disposition']=='unexpanded_preserved']
        for p in data['pages']:
            if not 800<=p['tokens']<=2600:exclusions['length_outside_800_2600']+=1;continue
            if any(t['start']<m['source_end'] and m['source_start']<t['end'] for t in unsafe for m in p['mappings']):
                exclusions['source_block_intersects_unexpanded_template']+=1;continue
            text=(DEST/p['doc_id']).read_text()
            candidates[source['source_id']].append(dict(**{k:v for k,v in p.items() if k!='mappings'},category=category(text),
                multi_section=sum(line.startswith(('## ','### ')) for line in text.splitlines())>=2))
    used=set();bundles={};coverage=Counter();topics=Counter()
    for region,groups in GROUPS:
        for group_index,ids in enumerate(groups,1):
            cities=[f'{x:02}' for x in ids];selected=[];theme=Counter()
            # Two pages/city then two more, balancing explicit topics and matching old document sizes.
            for iteration in range(8):
                city=(cities[iteration%3] if iteration<6 else min(cities,key=lambda c:(sum(p['source_id']==c for p in selected),-sum(p['doc_id'] not in used for p in candidates[c]),c)))
                available=[p for p in candidates[city] if p['doc_id'] not in used]
                if not available:raise ValueError('insufficient preregistered safe pages for '+city)
                available.sort(key=lambda p:(theme[p['category']],not p['multi_section'],abs(p['tokens']-1700),p['doc_id']))
                chosen=available[0];selected.append(chosen);used.add(chosen['doc_id']);theme[chosen['category']]+=1
                coverage[city]+=1;topics[chosen['category']]+=1
            sid=f'wikivoyage_v2_{len(bundles)+1:02}'
            names=', '.join(source_info[c]['title'] for c in cities)
            bundles[sid]=dict(topic=f'{region} multi-city travel decisions: {names}. Use explicit resolved prose and named listing fields only; never infer unexpanded template meanings.',
                region=region,pages=[p['doc_id'] for p in selected],source_ids=cities,
                tokens=sum(p['tokens'] for p in selected),topics=dict(theme),
                multi_section_pages=sum(p['multi_section'] for p in selected))
            if bundles[sid]['multi_section_pages']<2:raise ValueError('same_doc_new_topic capacity insufficient')
    if set(coverage)!={s['source_id'] for s in manifest['sources'] if s['eligible']}:raise ValueError('source coverage incomplete')
    write_json(BUNDLES,bundles)
    # Only domain-specific prose differs; schema, skeleton and validation rules remain verbatim.
    base=(ROOT/'src/prompts/mt_scenario_gen_v3.md').read_text()
    replacements={
      'a developer builds something with FastAPI':'a traveller plans a trip using Wikivoyage',
      'Avoid general FastAPI/HTTP knowledge (what 404 means, that Depends injects dependencies).':
      'Avoid general travel knowledge (famous landmarks, that passports are used for international travel).'}
    variant=base
    for old,new in replacements.items():
        if variant.count(old)!=1:raise ValueError('domain prompt anchor changed')
        variant=variant.replace(old,new)
    (ROOT/'src/prompts/mt_scenario_gen_v3_wikivoyage.md').write_text('# Domain variant: traveller/Wikivoyage and travel-knowledge examples only.\n'+variant)
    from multiturn.scenario_gen import build_messages,load_gen_prompt
    from llm import count_message_tokens
    with corpus_at(DEST) as corpus:
        sizes=[count_message_tokens(build_messages(load_gen_prompt('v3_wikivoyage'),sid,b['topic'],b['pages'],corpus)) for sid,b in bundles.items()]
    plan=dict(scenarios=20,expected_turns=380,pages_per_scenario=8,unique_pages=len(used),source_coverage=dict(sorted(coverage.items())),
        region_scenarios=dict(Counter(b['region'] for b in bundles.values())),topic_pages=dict(topics),
        bundle_tokens=distribution([b['tokens'] for b in bundles.values()]),generation_input_tokens=distribution(sizes),
        unsafe_selection='Reject page if any mapped original AST block intersects any of the 924 unresolved templates; no accuracy used',
        quality_exclusions=dict(exclusions),bundles_sha256=digest(BUNDLES.read_bytes()),
        generation_settings=dict(model='gpt-6.1-sol',reasoning='server_default',temperature='server_default',max_tokens=40000,max_schema_repairs=1),
        generation_expected_usd=round(sum(sizes)*2/1e6+20*20000*10/1e6,4),
        generation_output_cap_usd=round(sum(sizes)*2/1e6+20*40000*10/1e6,4),
        baseline='FROZEN_SET: generation+closed-book about $4.5–5; full experiment about $7.5. Output/reasoning and schema repair dominate upper bound.',
        human_review_status='not_performed',pilot_performance_experiment=False)
    write_json(PUBLIC/'pre_registration.json',plan)
    return plan


def cached(llm):
    from multiturn.response_cache import CachedLLM
    return CachedLLM(llm,path=RUN/'cache/responses.sqlite').bind(0)


def generate_all(workers=4):
    from multiturn.scenario_gen import generate,make_llm
    bundles=read_json(BUNDLES)
    with corpus_at(DEST) as corpus:
        def one(sid):
            run=RUN/'generation'/sid
            if (run/'checks.json').exists() and (OUT/(sid+'.json')).exists():return read_json(run/'checks.json')
            result=generate(sid,sid,corpus=corpus,llm=cached(make_llm(40000,'server_default')),run_dir=run,
                max_repairs=1,prompt_version='v3_wikivoyage',bundles_path=BUNDLES,out_dir=OUT)
            print(sid,'schema',len(result['validate_errors']),'grounding',len(result['grounding_errors']),flush=True)
            return result
        with ThreadPoolExecutor(max_workers=workers) as pool:
            results=list(pool.map(one,bundles))
    write_json(PUBLIC/'generation_checks.json',results)
    return results


def main():
    p=argparse.ArgumentParser(__doc__);p.add_argument('command',choices=['prepare','generate','validate','closed-book','usage']);p.add_argument('--workers',type=int,default=4)
    a=p.parse_args()
    if a.command=='prepare':result=prepare()
    elif a.command=='generate':result={'completed':len(generate_all(a.workers))}
    elif a.command=='validate':result=validate_dataset()
    elif a.command=='closed-book':result=closed_book_all(a.workers)
    else:result=api_usage()
    print(json.dumps(result,ensure_ascii=False))



def validate_dataset(scenario_ids=None):
    """Automatic validation only; never claim human approval or filter by closed-book score."""
    from multiturn.scenario_v2 import validate_scenario_v2,check_grounding_v2
    from wikivoyage_markdown import normalize
    bundles=read_json(BUNDLES);reports=[];origins=[]
    if digest(BUNDLES.read_bytes())!=read_json(PUBLIC/'pre_registration.json')['bundles_sha256']:raise ValueError('preregistered bundles changed')
    with corpus_at(DEST) as corpus:
        for sid,bundle in bundles.items():
            if scenario_ids is not None and sid not in scenario_ids:continue
            s=read_json(OUT/(sid+'.json'));schema=validate_scenario_v2(s);grounding=check_grounding_v2(s,corpus)
            if s['bundle']!=bundle['pages']:schema.append('bundle differs from pre-registration')
            for t in s['turns']:
                for e in t['evidence']+t.get('alt_evidence',[]):
                    if 'page' not in e:
                        q=s['turns'][e['user_turn']]['question']
                        origins.append(dict(scenario_id=sid,turn=t['turn'],fact_idx=e['fact_idx'],source_kind='user',user_turn=e['user_turn'],quote=e['quote'],question_sha256=digest(q.encode())))
                        continue
                    doc=corpus.get(e['page']);quote=e['quote'];start=doc.text.find(quote)
                    if start<0:
                        match=re.search(re.escape(quote).replace(r'\ ',r'\s+'),doc.text)
                        start=match.start() if match else -1
                    audit=read_audit(AUDIT/(e['page'].split('/')[0]+'.json.gz'))
                    page=next(p for p in audit['pages'] if p['doc_id']==e['page'])
                    if not page['eligible']:grounding.append('quality-rejected evidence')
                    unsafe=[u for u in audit['templates'] if u['disposition']=='unexpanded_preserved']
                    if any(u['start']<m['source_end'] and m['source_start']<u['end'] for u in unsafe for m in page['mappings']):
                        grounding.append('unverified template source used')
                    mappings=[m for m in page['mappings'] if start<m['markdown_end'] and m['markdown_start']<start+len(quote)]
                    if start<0 or not mappings:grounding.append('evidence outside rendered original body')
                    origins.append(dict(scenario_id=sid,turn=t['turn'],fact_idx=e['fact_idx'],page=e['page'],quote=quote,
                        source_kind='document',markdown_start=start,source_pageid=audit['source_record']['pageid'],revision=audit['source_record']['revid'],
                        revision_url=audit['source_record']['revision_url'],source_sha256=audit['source_record']['sha256'],
                        source_spans=[dict(start=m['source_start'],end=m['source_end'],sha256=m['source_sha256']) for m in mappings]))
            reports.append(dict(scenario_id=sid,turns=len(s['turns']),types=dict(Counter(t['turn_type'] for t in s['turns'])),
                schema_errors=schema,grounding_errors=grounding,human_review='not_performed',status=s['status']))
    result=dict(scenarios=len(reports),turns=sum(r['turns'] for r in reports),reports=reports,
        schema_errors=sum(len(r['schema_errors']) for r in reports),grounding_errors=sum(len(r['grounding_errors']) for r in reports),
        human_reviewed_turns=0,closed_book_used_for_selection=False)
    write_json(PUBLIC/'validation.json',result)
    import gzip
    (PUBLIC/'evidence_provenance.json.gz').write_bytes(gzip.compress((json.dumps(origins,ensure_ascii=False,indent=1)+'\n').encode(),mtime=0))
    return result


def closed_book_all(workers=8,scenario_ids=None):
    from multiturn.closed_book_v2 import make_llms,check_knowledge,check_grounded,main_accuracy
    from multiturn.prompt import load_mt_prompt
    prompt=load_mt_prompt('v2_wikivoyage');tasks=[]
    ids=scenario_ids or list(read_json(BUNDLES))
    import threading
    local=threading.local()
    for sid in ids:
        s=read_json(OUT/(sid+'.json'))
        for t in s['turns']:
            for kind in ['knowledge','grounded']:tasks.append((sid,t,kind))
    def one(task):
        sid,t,kind=task;path=RUN/'closed_book'/sid/f'{t["turn"]:02}-{kind}.json'
        if path.exists():return sid,t['turn'],kind,read_json(path)
        if not hasattr(local,'llms'):
            answer,judge=make_llms();local.llms=(cached(answer),cached(judge))
        answer,judge=local.llms
        row=check_knowledge(t,sid,answer,judge,'Wikivoyage') if kind=='knowledge' else check_grounded(t,answer,judge,prompt)
        row['accuracy_main']=main_accuracy(t,row);row['correct']=row['accuracy_main']==1.0
        row['kind']=kind;row['domain']='Wikivoyage';row['human_review']='not_performed'
        row['settings']=answer.sampling_info();row['judge']=judge.model
        row['judge_prompt']=[row.get('judge_prompt_version','fact_judge_v3'),row.get('judge_prompt_hash')]
        if kind=='knowledge':row['knowledge_prompt']=['closed_book','Wikivoyage']
        else:row['answer_prompt']=['mt_answer_v2_wikivoyage',prompt.sha256]
        write_json(path,row)
        return sid,t['turn'],kind,row
    rows=[]
    with ThreadPoolExecutor(max_workers=workers) as pool:
        for result in pool.map(one,tasks):
            rows.append(result)
            if len(rows)%50==0:print('closed-book completed',len(rows),'/',len(tasks),flush=True)
    scenarios={sid:read_json(OUT/(sid+'.json')) for sid in ids}
    for sid,turn,kind,row in rows:
        t=scenarios[sid]['turns'][turn];t['closed_book_'+kind]=row
        if kind=='grounded' and row['correct']:
            flags=t.setdefault('review',{}).setdefault('flags',[])
            if 'grounded_memory' not in flags:flags.append('grounded_memory')
    for sid,s in scenarios.items():write_json(OUT/(sid+'.json'),s)
    summary=dict(turns=len(tasks)//2,checks=len(rows),
        kinds={kind:dict(total=sum(k==kind for _,_,k,_ in rows),correct=sum(r['correct'] for _,_,k,r in rows if k==kind),
            accuracy_mean=sum((r['accuracy_main'] or 0) for _,_,k,r in rows if k==kind)/sum(k==kind for _,_,k,_ in rows)) for kind in ['knowledge','grounded']},
        excluded_by_score=0,human_reviewed_turns=0)
    write_json((PUBLIC/'closed_book_summary.json') if len(ids)==20 else RUN/'closed_book_partial_summary.json',summary)
    return summary



def api_usage():
    import sqlite3
    from cost import compute_cost
    from multiturn.response_cache import _result_from_json
    db=sqlite3.connect('file:'+str(RUN/'cache/responses.sqlite')+'?mode=ro',uri=True)
    groups={}
    for model,payload in db.execute('SELECT model,result FROM responses'):
        result=_result_from_json(payload)
        g=groups.setdefault(model,dict(successful_cached_api_calls=0,prompt_tokens=0,completion_tokens=0,reasoning_tokens=0,usd_usage_based=0.0))
        g['successful_cached_api_calls']+=1;g['prompt_tokens']+=result.prompt_tokens;g['completion_tokens']+=result.completion_tokens
        g['reasoning_tokens']+=result.reasoning_tokens or 0;g['usd_usage_based']+=compute_cost(result).usd or 0
    db.close()
    preflight=read_json(PUBLIC/'paid_preflight.json')
    summary=dict(models=groups,technical_preflight_calls=len(preflight),technical_preflight_usd=sum(r['usd'] or 0 for r in preflight),
        total_usd_usage_based=sum(g['usd_usage_based'] for g in groups.values())+sum(r['usd'] or 0 for r in preflight),
        pricing_sha256=digest((ROOT/'data/pricing.json').read_bytes()),
        basis='Unique successful response-cache rows plus uncached technical preflight; actual API-reported usage, existing pricing; not an invoice. 400 parameter-negotiation responses have no usage and are not counted as successful paid calls.')
    write_json(PUBLIC/'api_usage.json',summary)
    return summary


if __name__=='__main__':main()
