"""Read frozen research artifacts, never regenerate or rescore their metrics."""
from __future__ import annotations
import gzip,json,re
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
try:
    from .import_results import ImportFailure,ImportConflict,_parse_json,_sha256,_canonical_hash,_optional_number
except ImportError:
    from import_results import ImportFailure,ImportConflict,_parse_json,_sha256,_canonical_hash,_optional_number

CONDITIONS=('N','W50','H25','H50','R25','R50','K25','K50','S25','S50')
TYPES=('new','followup','recall','update','same_doc_new_topic','synthesis')
STUDY='wikivoyage_20261203_formal'
BASE='analysis/wikivoyage-experiment/'
REQUIRED=(BASE+'final_analysis.json',BASE+'domain_baselines.json',BASE+'trial_metrics.jsonl.gz',
          'review/wikivoyage_ai_first_pass.json','results/multiturn_v2_stage1.md','results/multiturn_v2_combos.md',
          BASE+'artifact_manifest.json',BASE+'result_summary.json')

def check(ok,message):
    if not ok:raise ImportFailure(message)

def tables(text):
    """Return actual Markdown table cells with line numbers, not hand-entered values."""
    result=[];current=[]
    for n,line in enumerate(text.splitlines(),1):
        if line.startswith('|'):
            current.append((n,[c.strip().replace('**','') for c in line.strip().strip('|').split('|')]))
        elif current:
            result.append(current);current=[]
    if current:result.append(current)
    return result

def fastapi_facts(stage,combos):
    matches=[t for t in tables(stage) if all(any(name in cell for cell in t[0][1]) for name in TYPES)]
    check(bool(matches),'FastAPI question-type table missing')
    table=matches[0];header=table[0][1];out=[]
    names={'none':'N','window_budget(r=0.5)':'W50','query_select_hybrid(r=0.5)':'H50'}
    for line,cells in table[2:]:
        if cells[0] not in names:continue
        for tt in TYPES:
            idx=next(i for i,c in enumerate(header) if c.split()[0]==tt)
            match=re.fullmatch(r'([0-9.]+)(?:\s*\(\d+\))?',cells[idx])
            check(match is not None,'invalid FastAPI published accuracy cell')
            out.append((names[cells[0]],tt,float(match[1]),f'line {line}, column {idx+1}'))
    check(len(out)==18,'FastAPI N/W50/H50 six-type coverage incomplete')
    candidates=[t for t in tables(combos) if '그중 overflow 턴' in t[0][1] and '틀린 trial (/80)' in t[0][1]]
    check(len(candidates)==1,'FastAPI update failure table missing/ambiguous')
    table=candidates[0];row=next((r for r in table[2:] if r[1][0]=='hybrid'),None)
    check(row is not None,'FastAPI hybrid failure row missing')
    line,cells=row;header=table[0][1]
    observations=[('H25_update_errors',int(cells[header.index('틀린 trial (/80)')]),f'line {line}, 틀린 trial (/80)'),
                  ('H25_update_errors_with_overflow',int(cells[header.index('그중 overflow 턴')]),f'line {line}, 그중 overflow 턴')]
    return out,observations

@dataclass
class Bundle:
    digest:str
    sources:list
    analysis:dict
    domains:dict
    review:dict
    trials:list
    question_types:list
    observations:list
    api_failures:int

def inspect_multiturn(docs:Path):
    if not (docs/REQUIRED[0]).exists():
        check(not any((docs/p).exists() for p in REQUIRED if p.startswith(BASE) or p.startswith('review/wikivoyage_ai_')),'partial multiturn source bundle; final_analysis missing')
        return None
    content={}
    for path in REQUIRED:
        check((docs/path).is_file(),'multiturn source missing: '+path)
        content[path]=(docs/path).read_bytes()
    sources=[dict(path='docs/'+p,sha256=_sha256(data)) for p,data in content.items()]
    def obj(p):return _parse_json(content[p],p)
    a=obj(REQUIRED[0]);domains=obj(REQUIRED[1]);review=obj(REQUIRED[3]);manifest=obj(REQUIRED[6]);summary=obj(REQUIRED[7])
    check(_sha256(content[REQUIRED[2]])==manifest['numeric_trials']['sha256'],'trial artifact hash mismatch')
    check(a['sources']['metrics_sha256']==_sha256(content[REQUIRED[2]]),'analysis/trial hash mismatch')
    check(set(a['metrics'])==set(CONDITIONS),'expected all ten conditions')
    check(set(domains['domains'])=={'FastAPI','DuckDB','Kafka','Spring Boot','GOV.UK'},'expected five baseline domains')
    check(review['review_kind']=='AI_first_pass' and review['human_review']=='not_performed','unexpected review status')
    for domain in domains['domains'].values():check(set(domain['metrics'])==set(CONDITIONS),'incomplete baseline conditions')
    trials=[_parse_json(l,'multiturn trial') for l in gzip.decompress(content[REQUIRED[2]]).splitlines() if l.strip()]
    names={v['compressor']:k for k,v in a['metrics'].items()};keys=set();counts=Counter()
    for row in trials:
        check(row['compressor'] in names,'unknown trial compressor')
        label=names[row['compressor']];key=(row['scenario_id'],row['turn'],label,row['sample_idx'])
        check(key not in keys,'duplicate multiturn trial');keys.add(key);counts[label]+=1
        check(isinstance(row['turn'],int) and 0<=row['turn']<19 and row['sample_idx'] in (0,1),'invalid turn/sample')
    expected={(f'wikivoyage_v2_{n:02}',t,c,s) for n in range(1,21) for t in range(19) for c in CONDITIONS for s in (0,1)}
    check(keys==expected,'incomplete 7600-trial grid')
    audit=a['audit']
    for field in ['rows','unique','expected']:check(audit[field]==len(keys),'audit size differs from actual trials')
    check(audit['duplicates']==len(trials)-len(keys) and audit['missing']==len(expected-keys) and audit['unexpected']==len(keys-expected),'audit integrity differs')
    check(audit['missing_accuracy']==sum(r.get('answer_accuracy') is None for r in trials),'missing accuracy audit differs')
    for label,m in a['metrics'].items():
        check(m['trials']==counts[label],'condition trial count differs')
        check(set(m['by_turn_type'])==set(TYPES),'missing question types')
        for field in ['accuracy','retention_pct','input_reduction_pct','total_token_reduction_pct','overflow_rate']:
            _optional_number(m[field],label+'.'+field)
        if label!='N':check(isinstance(m['non_inferiority']['non_inferior'],bool),'missing NI verdict')
    check(sum(bool(r.get('judge_failed')) for r in trials)==audit['judge_failed'],'judge failure audit differs')
    check(sum(bool(r.get('summary_failed')) for r in trials)==audit['summary_failed'],'summary failure audit differs')
    check(summary['n_trials']==len(trials),'summary trial count differs')
    api=summary['failed_trials_this_run'];check(isinstance(api,int) and api>=0,'API task failure count missing')
    qtypes,observations=fastapi_facts(content[REQUIRED[4]].decode(),content[REQUIRED[5]].decode())
    return Bundle(_canonical_hash(sources),sources,a,domains,review,trials,qtypes,observations,api)

def import_multiturn(conn,b:Bundle,namespace:str):
    from psycopg.types.json import Jsonb
    with conn.transaction():
        conn.execute('SELECT pg_advisory_xact_lock(hashtextextended(%s,0))',(namespace+':'+STUDY,))
        old=conn.execute('SELECT source_digest FROM mt_studies WHERE namespace=%s AND study_id=%s',(namespace,STUDY)).fetchone()
        if old:
            if old[0]==b.digest:return 'SKIPPED'
            raise ImportConflict('multiturn study has different source hashes; existing snapshot retained')
        conn.execute('INSERT INTO mt_studies(namespace,study_id,source_digest,sources,audit,api_failures,review_counts,human_reviewed,review_raw) VALUES(%s,%s,%s,%s,%s,%s,%s,%s,%s)',
            (namespace,STUDY,b.digest,Jsonb(b.sources),Jsonb(b.analysis['audit']),b.api_failures,Jsonb(b.review['counts']),b.review['human_reviewed_turns'],Jsonb(b.review)))
        domains={k:(v['metrics'],v) for k,v in b.domains['domains'].items()}
        domains['Wikivoyage']=(b.analysis['metrics'],dict(source_path='docs/'+REQUIRED[0],precision='original analysis; presentation rounding only'))
        for domain,(metrics,provenance) in domains.items():
            for i,label in enumerate(CONDITIONS):
                m=metrics[label];ni=m.get('non_inferiority')
                conn.execute('INSERT INTO mt_metrics VALUES(%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)',
                    (namespace,STUDY,domain,label,i,m.get('trials'),m.get('accuracy'),m.get('retention_pct'),m.get('input_reduction_pct'),
                     m.get('total_token_reduction_pct'),m.get('overflow_rate'),ni.get('non_inferior') if ni else None,Jsonb(m),Jsonb(provenance)))
        for label,m in b.analysis['metrics'].items():
            for tt,value in m['by_turn_type'].items():
                conn.execute('INSERT INTO mt_question_metrics VALUES(%s,%s,%s,%s,%s,%s,%s,%s)',
                    (namespace,STUDY,'Wikivoyage',label,tt,value,'docs/'+REQUIRED[0],f'/metrics/{label}/by_turn_type/{tt}'))
        for label,tt,value,pointer in b.question_types:
            conn.execute('INSERT INTO mt_question_metrics VALUES(%s,%s,%s,%s,%s,%s,%s,%s)',
                (namespace,STUDY,'FastAPI',label,tt,value,'docs/'+REQUIRED[4],pointer))
        for name,value,pointer in b.observations:
            conn.execute('INSERT INTO mt_observations VALUES(%s,%s,%s,%s,%s,%s,%s)',
                (namespace,STUDY,'FastAPI',name,value,'docs/'+REQUIRED[5],pointer))
        names={v['compressor']:k for k,v in b.analysis['metrics'].items()}
        with conn.cursor() as cursor:
            cursor.executemany('INSERT INTO mt_trials VALUES(%s,%s,%s,%s,%s,%s,%s)',
                [(namespace,STUDY,r['scenario_id'],r['turn'],names[r['compressor']],r['sample_idx'],Jsonb(r)) for r in b.trials])
    return 'IMPORTED'
