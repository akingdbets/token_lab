"""Validate real corpus loading, groundings, prompt assembly and raw-source provenance."""
from __future__ import annotations
import argparse
from contextlib import contextmanager
from pathlib import Path
import re
from collections import Counter
from urllib.parse import unquote
from wikivoyage import read_json, write_json, digest, token_counter, distribution
from wikivoyage_markdown import ROOT,SOURCE,DEST,AUDIT,POLICY,read_audit,normalize,url_target

@contextmanager
def corpus_at(root):
    import corpus
    from unittest.mock import patch
    with patch.object(corpus.CFG,'openwiki_dir',Path(root)),patch.object(corpus.CFG,'index_page','quickstart.md'):
        yield corpus.load_corpus()


def validate(dest=DEST,audit=AUDIT,source=SOURCE,policy_path=POLICY):
    dest=Path(dest);audit=Path(audit);source=Path(source)
    manifest=read_json(audit/'manifest.json');count=token_counter()
    if manifest['policy_sha256']!=digest(Path(policy_path).read_bytes()):raise ValueError('policy mismatch')
    originals=read_json(source/'manifest.json')
    payload=Counter();checks=Counter();topic_counts=Counter();topic_source_atoms=Counter();excluded=Counter();template_counts=Counter()
    with corpus_at(dest) as corpus:
        eligible={p['doc_id'] for p in manifest['pages'] if p['eligible']}
        if set(d.doc_id for d in corpus.docs('page'))!=eligible:raise ValueError('corpus pages differ from eligible manifest')
        if any(d.broken_links for d in corpus):raise ValueError('broken local Markdown links')
        from multiturn.prompt import load_mt_prompt
        from multiturn.scenario_v2 import check_grounding_v2
        from llm import count_message_tokens,count_tokens
        prompt=load_mt_prompt('v2_wikivoyage')
        for original in originals['pages']:
            text=(source/original['raw_path']).read_bytes().decode()
            if digest(text.encode())!=original['sha256']:raise ValueError('original source changed')
            data=read_audit(audit/(original['id']+'.json.gz'))
            if data['source_record']!=original:raise ValueError('source record drift')
            cursor=0
            for block in data['blocks']:
                a,b=block['start'],block['end']
                if a!=cursor or b<=a:raise ValueError('source block gap/overlap')
                if digest(text[a:b].encode())!=block['sha256']:raise ValueError('source block hash mismatch')
                cursor=b
            if cursor!=len(text):raise ValueError('source reconstruction incomplete')
            checks['source_reconstruction']+=1
            retained=[];cursor=0
            for e in data['excluded']:
                retained.append(text[cursor:e['start']]);cursor=e['end']
                payload['excluded_characters']+=e['end']-e['start']
                payload['excluded_utf8_bytes']+=len(text[e['start']:e['end']].encode())
            retained.append(text[cursor:])
            payload['raw_source_tokens']+=count(text)
            payload['source_after_exclusions_tokens']+=count(''.join(retained))
            for e in data['excluded']:
                if digest(text[e['start']:e['end']].encode())!=e['sha256']:raise ValueError('excluded source not preserved')
                excluded[re.sub(r'(?i)(Mapmask)\.\d+',r'\1.coordinates',e['reason'])]+=e['tokens']
            template_counts.update(data['template_dispositions'])
            for atom in data['atoms']:
                if normalize(text[atom['start']:atom['end']])!=normalize(atom['text']):
                    raise ValueError('retained atom source offset mismatch')
            for block in data['blocks']:
                normalized=normalize(block['rendered'])
                atoms=data['atoms'][block['atom_start']:block['atom_end']]
                if any(normalize(a['text']) not in normalized for a in atoms):raise ValueError('retained text omitted or distorted')
                ancestry=' '.join(h['title'].lower() for h in block['context'])+' '+block['rendered'][:100].lower()
                for topic,regex in {'transport':r'get in|get around|rail|bus|airport|transport',
                    'accommodation':r'sleep|accommodation|hotel','sights':r'\bsee\b|sight|attraction',
                    'safety':r'safe|crime|warning|caution','food':r'\beat\b|food|restaurant|drink'}.items():
                    if re.search(regex,ancestry):topic_counts[topic]+=1;topic_source_atoms[topic]+=len(atoms)
            all_output='\n'.join(b['rendered'] for b in data['blocks'])
            for link in data['links']:
                if url_target(link['url']) not in all_output:raise ValueError('link destination lost')
            checks['links_preserved']+=len(data['links'])
            checks['retained_atoms']+=len(data['atoms'])
            # Every rendered parent block is partitioned exactly once across output mappings.
            coverage={b['id']:[] for b in data['blocks']}
            for p in data['pages']:
                root=dest if p['eligible'] else audit/'quarantine'
                doc=(root/p['doc_id']).read_text()
                if digest(doc.encode())!=p['sha256']:raise ValueError('Markdown hash mismatch')
                if count(doc)!=p['tokens']:raise ValueError('Markdown token count mismatch')
                if '\ufff0' in doc:raise ValueError('unconverted list marker')
                # Exclude generic annotation names; no raw template delimiters may leak through.
                if '{{' in doc or '}}' in doc:raise ValueError('unconverted template syntax')
                for m in p['mappings']:
                    b=data['blocks'][m['block']]
                    a,z=m['rendered_start'],m['rendered_end']
                    output=doc[m['markdown_start']:m['markdown_end']]
                    if output!=b['rendered'][a:z] or digest(output.encode())!=m['rendered_sha256']:
                        raise ValueError('rendered block mapping mismatch')
                    coverage[b['id']].append((a,z))
                if not p['eligible']:continue
                d=corpus.get(p['doc_id'])
                if d.tokens!=count_tokens(doc) or d.sha256!=p['sha256']:raise ValueError('existing loader/tokenizer disagrees')
                # Actual visible evidence line, never metadata: exercise existing v2 checker.
                span='\n'.join(doc[m['markdown_start']:m['markdown_end']] for m in p['mappings'])
                quote=next((line.strip() for line in span.splitlines() if len(line.strip())>=10 and not line.lstrip().startswith(('#','---','| ---'))),None)
                if quote is None:quote=span.strip()
                if not quote:raise ValueError('empty evidence page')
                scenario=dict(scenario_id='conversion-smoke',bundle=[],turns=[dict(turn=0,question='What does the attached passage say?',
                    depends_on=[],evidence_pages=[d.doc_id],evidence=[dict(page=d.doc_id,quote=quote)],key_entities=[])])
                errors=check_grounding_v2(scenario,corpus)
                if errors:raise ValueError('existing grounding check failed: '+str(errors))
                if corpus.locate(d.doc_id,quote) is None:raise ValueError('existing evidence location failed: '+d.doc_id+' '+repr(quote[:140]))
                turn=dict(question='What does the attached passage say?',evidence_pages=[d.doc_id],type='default')
                current=prompt.user_message(turn,corpus)
                if doc.strip() not in current:raise ValueError('prompt assembly dropped document')
                count_message_tokens([dict(role='system',content=prompt.system),dict(role='user',content=current)])
                checks['pipeline_pages']+=1
            for b in data['blocks']:
                spans=sorted(coverage[b['id']]);cursor=0
                for a,z in spans:
                    if a!=cursor or z<a:raise ValueError('rendered text overlap/gap')
                    cursor=z
                if b['rendered'].strip() and cursor!=len(b['rendered']):raise ValueError('rendered text not fully included')
            checks['render_reconstruction']+=1
        # Negative control: the actual grounding validator must reject absent evidence.
        first=next(iter(eligible))
        fake=dict(scenario_id='negative-smoke',bundle=[],turns=[dict(turn=0,question='What does the attached passage say?',
            depends_on=[],evidence_pages=[first],evidence=[dict(page=first,quote='THIS_SENTENCE_IS_NOT_IN_ANY_SOURCE_7F5A')],key_entities=[])])
        if not check_grounding_v2(fake,corpus):raise ValueError('negative grounding control accepted')
        checks['negative_grounding_rejected']=1
        if any(x in corpus for x in ['39/part-001.md','47/part-001.md']):raise ValueError('quality-rejected sources leaked into experiment corpus')
        checks['quarantine_isolated']=2
        loaded=len(corpus)
    payload['net_source_exclusion_delta_tokens']=payload['raw_source_tokens']-payload['source_after_exclusions_tokens']
    return dict(status='passed',excluded_payload=dict(payload),checks=dict(checks),loaded_documents_including_indexes=loaded,
        topic_blocks=dict(topic_counts),topic_retained_atoms=dict(topic_source_atoms),
        template_dispositions=dict(template_counts),excluded_token_breakdown=dict(excluded),
        page_distribution=manifest['eligible_distribution'],oversized_pages=manifest['oversized_pages'],
        semantic_scope='Automated lexical preservation, source offsets and existing pipeline checks; not a proof of transcluded-template equivalence or factual freshness.',paid_llm_api_calls=0)

if __name__=='__main__':
    p=argparse.ArgumentParser(__doc__)
    p.add_argument('--output',type=Path,default=ROOT/'docs/analysis/wikivoyage-markdown/validation.json')
    args=p.parse_args();result=validate();write_json(args.output,result);print({k:v for k,v in result.items() if k not in ['excluded_token_breakdown']})
