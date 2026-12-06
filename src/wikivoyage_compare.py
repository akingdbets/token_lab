"""Offline source-format comparison; no corpus rewriting or API access."""
import argparse
import re
from pathlib import Path
from wikivoyage import analyze, distribution, token_counter, write_json, digest


def compare(root=Path('data/wikivoyage/en'), openwiki=Path('data/openwiki')):
    from corpus import parse_sections, LINK
    count=token_counter()
    result={}
    for domain in ['en','springboot-en','duckdb-en','kafka-en']:
        rows=[]
        base=openwiki/domain
        for path in sorted(base.rglob('*.md')):
            rel=path.relative_to(base)
            if any(part.startswith('.') for part in rel.parts) or path.name in ('INSTRUCTIONS.md','SOURCE.md','index.md','quickstart.md'):
                continue
            raw=path.read_bytes()
            text=raw.decode().replace('\r\n','\n')
            rows.append(dict(path=rel.as_posix(),sha256=digest(raw),tokens=count(text),
                headings=len(parse_sections(text)),markdown_link_occurrences=len(LINK.findall(text)),
                code_fence_occurrences=len(re.findall(r'^\s*```',text,re.M))))
        result[domain]=dict(selection='All visible Markdown body files excluding index.md, quickstart.md, INSTRUCTIONS.md and SOURCE.md; not necessarily the exact historical experiment subset',
            distribution=distribution([r['tokens'] for r in rows]),rows=rows)
    travel=analyze(root)
    paths=__import__('wikivoyage').read_json(root/'manifest.json')['pages']
    result['wikivoyage_loader_probe']=[dict(id=p['id'],markdown_headings=len(parse_sections((root/p['raw_path']).read_text())),
                markdown_links=len(LINK.findall((root/p['raw_path']).read_text()))) for p in paths]
    result['wikivoyage_source_distribution']=travel['distribution']
    result['govuk']='No GOV.UK source corpus or results found in main; no quantitative comparison claimed.'
    return result

if __name__=='__main__':
    p=argparse.ArgumentParser(__doc__)
    p.add_argument('--output',type=Path,default=Path('docs/analysis/wikivoyage/comparison.json'))
    args=p.parse_args()
    r=compare()
    write_json(args.output,r)
    for key,value in r.items():
        if isinstance(value,dict) and 'distribution' in value:print(key,value['distribution'])
