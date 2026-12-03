"""Use PR #80's pinned offline diagnostic helpers on actual Wikivoyage sources.
No dependency code is copied into this PR. Export the file with git show (see README).
"""
import argparse
import importlib.util
from pathlib import Path
from functools import lru_cache
from wikivoyage import analyze, read_json, write_json, digest, distribution

PR80_COMMIT='cdb011e4f2bffca769834bef1f32bf6d3465a6db'
PR80_SHA256='e9b9fbf05bf75910f97abbc15d8f162cb6ba235318c7bb47afba1b9c577569fd'


def load_tool(path):
    path=Path(path)
    if digest(path.read_bytes())!=PR80_SHA256:
        raise ValueError('PR80 diagnostic source hash mismatch')
    spec=importlib.util.spec_from_file_location('pr80_overflow',path)
    module=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def user(text):
    return '<documentation>\n## Document: travel.wiki\n\n'+text+'\n</documentation>\n\nQuestion: How can I get in and find accommodation?\n\nAnswer format: concise'


def run(root,tool_path):
    from multiturn.history_compressors import get_history_compressor
    from multiturn.history_compressors.budget import history_tokens
    tool=load_tool(tool_path)
    tool.count=lru_cache(maxsize=512)(tool.count)
    root=Path(root)
    manifest=read_json(root/'manifest.json')
    analysis=analyze(root)
    pages={p['id']:(root/p['raw_path']).read_text() for p in manifest['pages']}
    # Structural length extremes are diagnostics, not a filtered evaluation set.
    ordered=sorted(analysis['rows'],key=lambda r:(r['tokens'],r['id']))
    representative=[ordered[0]['id'],ordered[len(ordered)//2]['id'],ordered[-1]['id']]
    rows=[]
    def evaluate(doc_id,family,ratio,past_count,representation='full_source'):
        text=pages[doc_id]
        if representation in ('largest_section','first_section'):
            row=next(r for r in analysis['rows'] if r['id']==doc_id)
            part=max(row['chunks'],key=lambda c:c['tokens']) if representation=='largest_section' else row['chunks'][0]
            text=text[part['start']:part['end']]
        comp=get_history_compressor('none' if family=='none' else f'{family}(r={ratio})', token_counter=tool.count,
            embedder=tool.Embedder(),summarizer=tool.Summary(),keep_recent=1)
        history=[{'role':'system','content':'Answer using travel documents.'}]
        state=comp.initial_state(0) if getattr(comp,'stateful',False) else None
        pair=[{'role':'user','content':user(text)},{'role':'assistant','content':'Use the travel guide.'}]
        for _ in range(past_count):
            result=comp.compress_history(history,user(text),state=state)
            state=result.state
            history+=pair
        result=comp.compress_history(history,user(text),state=state)
        actual=history_tokens(result.messages[1:-1],tool.count)
        budget=result.info.get('history_budget')
        prompt=sum(tool.count(m['content'])+4 for m in result.messages)+3
        rows.append(dict(id=doc_id,representation=representation,family=family,ratio=ratio,
            past_turns=past_count,raw_history_tokens=history_tokens(history,tool.count),history_budget=budget,
            compressed_history_tokens=actual,budget_excess_tokens=max(0,actual-budget) if budget is not None else 0,
            budget_exceeded=actual>budget if budget is not None else False,legacy_overflow=bool(result.info.get('overflow')),
            summary_skipped=bool(result.info.get('summary_skipped')),
            prompt_tokens_estimate=prompt,
            input_over_8192=prompt>8192,input_plus_4096_over_8192=prompt+4096>8192,
            input_over_128000=prompt>128000,input_plus_4096_over_128000=prompt+4096>128000))
    with tool.offline():
        # All 50 sources: all 10 frozen conditions, full and largest natural section.
        for doc_id in pages:
            for representation in ('full_source','largest_section'):
                evaluate(doc_id,'none',None,1,representation)
                for family in tool.FAMILIES:
                    for ratio in (.25,.5):
                        if family=='window_budget' and ratio==.25: continue
                        evaluate(doc_id,family,ratio,1,representation)
            # History accumulation with the real frozen lower bound; no model calls.
            for n in (2,4,8): evaluate(doc_id,'window_budget',.5,n)
            print(f'Completed all-source diagnostic {doc_id}',flush=True)
        # Exercise selector/summary state on each representative's first complete section.
        # Full-source length risks are covered above; this is not an accuracy test.
        for doc_id in representative:
            for family in tool.FAMILIES[1:]:
                for ratio in (.25,.5): evaluate(doc_id,family,ratio,4,'first_section')
    keys=['budget_exceeded','legacy_overflow','input_over_8192','input_plus_4096_over_8192',
          'input_over_128000','input_plus_4096_over_128000']
    groups={}
    for row in rows:
        key=f'{row["representation"]}|{row["family"]}|r={row["ratio"]}|past={row["past_turns"]}'
        g=groups.setdefault(key,dict(cases=0,**{k:0 for k in keys}))
        g['cases']+=1
        for k in keys:g[k]+=row[k]
    return dict(pr80_commit=PR80_COMMIT,pr80_source_sha256=PR80_SHA256,
        dependency='Analysis-only pinned source export; PR base remains main; no PR80 modifications or merge',
        assumptions='Raw unexpanded wikitext, repeated same source per trajectory, fixed short assistant answer; synthetic conversation, real documents; constant embedding and short summary doubles; not accuracy evaluation',
        context_policy='Hypothetical limits 8192 and 128000; reserve 4096; content sum +4/message +3; not verified answer-model limits',
        paid_llm_api_calls=0,representative_ids=representative,cases=len(rows),groups=groups,rows=rows)


def main():
    p=argparse.ArgumentParser(__doc__)
    p.add_argument('--root',type=Path,default=Path('data/wikivoyage/en'))
    p.add_argument('--pr80-tool',type=Path,required=True)
    p.add_argument('--output',type=Path,default=Path('docs/analysis/wikivoyage/overflow.json'))
    args=p.parse_args()
    result=run(args.root,args.pr80_tool)
    write_json(args.output,result)
    print('cases:',result['cases'])
    for key,value in result['groups'].items(): print(key,value)

if __name__=='__main__': main()
