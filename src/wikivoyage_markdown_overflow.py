"""Reapply PR #80 diagnostics to the converted corpus using actual prompt assembly."""
from __future__ import annotations
import argparse
from collections import defaultdict
from functools import lru_cache
import gzip
import json
from pathlib import Path
from wikivoyage import read_json,write_json,digest
from wikivoyage_overflow import load_tool,PR80_COMMIT,PR80_SHA256
from wikivoyage_markdown import ROOT,DEST,AUDIT
from wikivoyage_markdown_validate import corpus_at

COLUMNS=['doc_id','family','ratio','past_turns','raw_history_tokens','history_budget','compressed_history_tokens',
    'budget_excess_tokens','budget_exceeded','legacy_overflow','summary_skipped','prompt_tokens_estimate',
    'input_over_8192','input_plus_4096_over_8192','input_over_128000']


def run(tool_path,dest=DEST,audit=AUDIT):
    tool=load_tool(tool_path);tool.count=lru_cache(maxsize=512)(tool.count)
    from multiturn.history_compressors import get_history_compressor
    from multiturn.history_compressors.budget import history_tokens
    from multiturn.prompt import load_mt_prompt
    from llm import count_message_tokens
    manifest=read_json(Path(audit)/'manifest.json');rows=[]
    prompt=load_mt_prompt('v2_wikivoyage')
    def evaluate(doc_id,family,ratio,n,current):
        comp=get_history_compressor('none' if family=='none' else f'{family}(r={ratio})',
            token_counter=tool.count,embedder=tool.Embedder(),summarizer=tool.Summary(),keep_recent=1)
        state=comp.initial_state(0) if getattr(comp,'stateful',False) else None
        history=[dict(role='system',content=prompt.system)]
        for _ in range(n):
            result=comp.compress_history(history,current,state=state);state=result.state
            history += [dict(role='user',content=current),dict(role='assistant',content='Use the travel guide.')]
        result=comp.compress_history(history,current,state=state)
        actual=history_tokens(result.messages[1:-1],tool.count);budget=result.info.get('history_budget')
        estimate=count_message_tokens(result.messages)
        rows.append([doc_id,family,ratio,n,history_tokens(history,tool.count),budget,actual,
            max(0,actual-budget) if budget is not None else 0,actual>budget if budget is not None else False,
            bool(result.info.get('overflow')),bool(result.info.get('summary_skipped')),estimate,
            estimate>8192,estimate+4096>8192,estimate>128000])
    with tool.offline(),corpus_at(dest) as corpus:
        pages=sorted((p for p in manifest['pages'] if p['eligible']),key=lambda p:p['doc_id'])
        lengths=sorted(pages,key=lambda p:(p['tokens'],p['doc_id']))
        representatives=[lengths[0]['doc_id'],lengths[len(lengths)//2]['doc_id'],lengths[-1]['doc_id']]
        for i,p in enumerate(pages,1):
            current=prompt.user_message(dict(question='How can I plan transport, accommodation and safety?',
                evidence_pages=[p['doc_id']],type='default'),corpus)
            conditions=[('none',None)]+[(f,r) for f in tool.FAMILIES for r in (.25,.5) if not(f=='window_budget' and r==.25)]
            for f,r in conditions:evaluate(p['doc_id'],f,r,1,current)
            for n in (2,4,8):evaluate(p['doc_id'],'window_budget',.5,n,current)
            if p['doc_id'] in representatives:
                for f,r in conditions:
                    if f!='window_budget':evaluate(p['doc_id'],f,r,4,current)
            if i%200==0:print('processed',i,flush=True)
    groups={}
    for row in rows:
        d=dict(zip(COLUMNS,row));key=f'{d["family"]}|r={d["ratio"]}|past={d["past_turns"]}'
        g=groups.setdefault(key,dict(cases=0,**{k:0 for k in ['budget_exceeded','legacy_overflow','input_over_8192',
            'input_plus_4096_over_8192','input_over_128000']}))
        g['cases']+=1
        for k in g:
            if k!='cases':g[k]+=d[k]
    summary=dict(pr80_commit=PR80_COMMIT,pr80_source_sha256=PR80_SHA256,eligible_pages=len(pages),cases=len(rows),
        representatives=representatives,groups=groups,prompt_version=prompt.version,prompt_sha256=prompt.sha256,
        framing='Existing llm.count_message_tokens(tiktoken:o200k_base); estimate, not provider usage',
        limits='Hypothetical 8192/128000; reserved output 4096; not verified answer model maxima',
        experiment='Real Markdown documents; synthetic repeated-page history, short answer, deterministic embedding/summary doubles; no accuracy evaluation',
        expected_nonzero_budget_overflow='keep_recent=1 intentionally exceeds ratio budget at early turns; flags are measurements, not failed tests',
        paid_llm_api_calls=0)
    return summary,dict(columns=COLUMNS,rows=rows)

if __name__=='__main__':
    p=argparse.ArgumentParser(__doc__);p.add_argument('--pr80-tool',type=Path,required=True)
    p.add_argument('--output-dir',type=Path,default=ROOT/'docs/analysis/wikivoyage-markdown')
    args=p.parse_args();summary,rows=run(args.pr80_tool)
    args.output_dir.mkdir(parents=True,exist_ok=True)
    write_json(args.output_dir/'overflow.json',summary)
    (args.output_dir/'overflow-rows.json.gz').write_bytes(gzip.compress((json.dumps(rows,ensure_ascii=False,separators=(',',':'))+'\n').encode(),mtime=0))
    print(summary)
