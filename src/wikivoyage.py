"""Collect official MediaWiki revision sources; analyze offline without altering markup.

PYTHONPATH=src python -m wikivoyage collect --root data/wikivoyage/en
PYTHONPATH=src python -m wikivoyage analyze --root data/wikivoyage/en --output docs/analysis/wikivoyage/analysis.json
"""
from __future__ import annotations
import argparse
import hashlib
import json
import re
import time
from datetime import datetime, timezone
from pathlib import Path
from statistics import median
from urllib.parse import quote

API = 'https://en.wikivoyage.org/w/api.php'
LICENSE = 'https://creativecommons.org/licenses/by-sa/4.0/'
USER_AGENT = 'TokenLabResearch/0.2 (https://github.com/akingdbets/token_lab; offline corpus analysis)'
PROTECTED = re.compile(r'<!--.*?-->|<(nowiki|pre|source|syntaxhighlight)\b(?![^>]*?/\s*>)[^>]*>.*?</\1\s*>', re.I | re.S)
HEADING = re.compile(r'^(={1,6})[ \t]*(.*?)[ \t]*\1[ \t]*$', re.M)
INTERNAL_LINK = re.compile(r'\[\[([^\]\n]+)\]\]')
EXTERNAL_LINK = re.compile(r'(?<!\[)\[(https?://[^\s\]]+)(?:\s+[^\]]*)?\]')
BARE_URL = re.compile(r'https?://[^\s<>\[\]{}|]+')


def digest(data):
    return hashlib.sha256(data).hexdigest()


def read_json(path):
    return json.loads(path.read_text())


def write_json(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + '.tmp')
    tmp.write_text(json.dumps(value, ensure_ascii=False, indent=2)+'\n')
    tmp.replace(path)


def token_counter():
    import tiktoken
    enc = tiktoken.get_encoding('o200k_base')
    return lambda text: len(enc.encode(text, disallowed_special=()))


def masked(text):
    # Retain character offsets and newlines, exclude literal/comment pseudo-headings.
    return PROTECTED.sub(lambda m: re.sub(r'[^\n]', ' ', m.group()), text)


def headings(text):
    return [{'start':m.start(), 'level':len(m.group(1)), 'title':m.group(2).strip()}
            for m in HEADING.finditer(masked(text))]


def source_chunks(text, count, target=4000):
    """Disjoint, exhaustive source intervals, recursively split oversized sections.

    Prefer level-2 topic sections; use deeper headings only when necessary.
    Never truncate or split prose to force a token target. Lead is its own interval.
    """
    if target <= 0:
        raise ValueError('target must be positive')
    hs = headings(text)

    def split(start, end):
        n = count(text[start:end])
        interior = [h for h in hs if start < h['start'] < end]
        if n <= target or not interior:
            return [{'start':start, 'end':end, 'tokens':n, 'over_target':n>target}]
        level = min(h['level'] for h in interior)
        cuts = [start] + [h['start'] for h in interior if h['level']==level] + [end]
        return [c for a,b in zip(cuts, cuts[1:]) for c in split(a,b)]

    cuts = sorted({0,len(text),*(h['start'] for h in hs if h['level']<=2)})
    chunks = [c for a,b in zip(cuts,cuts[1:]) if a<b for c in split(a,b)]
    for c in chunks:
        c['sha256'] = digest(text[c['start']:c['end']].encode())
        c['heading'] = next((h['title'] for h in reversed(hs) if h['start']<=c['start']), 'Lead')
    validate_chunks(text, chunks, count)
    return chunks


def validate_chunks(text, chunks, count):
    cursor = 0
    for c in chunks:
        if c['start'] != cursor or not cursor < c['end'] <= len(text):
            raise ValueError('chunk gap, overlap, or invalid bounds')
        body = text[c['start']:c['end']]
        if digest(body.encode()) != c['sha256'] or count(body) != c['tokens']:
            raise ValueError('chunk hash/token mismatch')
        cursor = c['end']
    if cursor != len(text) or ''.join(text[c['start']:c['end']] for c in chunks) != text:
        raise ValueError('incomplete reconstruction')


def fetch_revision(session, title=None, revision=None, sleep=time.sleep):
    params = dict(action='query', format='json', formatversion=2, prop='revisions',
                  rvprop='ids|timestamp|sha1|content', rvslots='main', maxlag=5)
    params.update({'revids':str(revision)} if revision else {'titles':title,'redirects':1})
    for attempt in range(4):
        response = session.get(API, params=params, timeout=60, headers={'User-Agent':USER_AGENT})
        if response.status_code in (429, 503):
            if attempt == 3:
                response.raise_for_status()
            delay = response.headers.get('Retry-After','5')
            sleep(min(60,float(delay)) if delay.isdigit() else 5)
            continue
        response.raise_for_status()
        result = response.json()
        if result.get('error',{}).get('code') == 'maxlag' and attempt<3:
            sleep(5)
            continue
        if 'error' in result:
            raise ValueError(f'MediaWiki API error: {result["error"]}')
        pages = result.get('query',{}).get('pages',[])
        if len(pages)!=1 or pages[0].get('missing') or pages[0].get('ns')!=0:
            raise ValueError(f'Not one mainspace article: {title or revision}')
        page = pages[0]
        rev = page['revisions'][0]
        if revision and rev['revid'] != revision:
            raise ValueError('revision mismatch')
        slot = rev['slots']['main']
        text = slot['content']
        if slot['contentmodel']!='wikitext' or not text.strip() or re.match(r'^\s*#redirect',text,re.I):
            raise ValueError('empty, redirect, or non-wikitext source')
        if hashlib.sha1(text.encode()).hexdigest() != rev['sha1']:
            raise ValueError('API source SHA1 mismatch')
        metadata = {k:v for k,v in rev.items() if k!='slots'}
        return page, metadata, text, result['query'].get('redirects',[]), result['query'].get('normalized',[])
    raise RuntimeError('retry exhausted')


def collect(root, pinned_manifest=None):
    import requests
    root = Path(root)
    selection = read_json(root/'selection.json')
    selection_hash = digest((root/'selection.json').read_bytes())
    path = root/'manifest.json'
    manifest = read_json(path) if path.exists() else dict(api=API, license=LICENSE,
        selection_sha256=selection_hash, pages=[], failures=[])
    if manifest['selection_sha256'] != selection_hash:
        raise ValueError('selection changed; use a new collection directory')
    pins = {p['id']:p['revid'] for p in read_json(pinned_manifest)['pages']} if pinned_manifest else {}
    done = {p['id']:p for p in manifest['pages']}
    with requests.Session() as session:
        for item in selection['pages']:
            doc_id = item['id']
            if doc_id in done:
                p=done[doc_id]
                if digest((root/p['raw_path']).read_bytes())!=p['sha256']:
                    raise ValueError('existing source hash mismatch')
                if pins and p['revid']!=pins[doc_id]:
                    raise ValueError('existing source revision mismatch')
                continue
            try:
                page, rev, text, redirects, normalized = fetch_revision(session,
                    item['requested_title'], pins.get(doc_id))
                raw_path = f'raw/{doc_id}.wiki'
                (root/'raw').mkdir(parents=True,exist_ok=True)
                (root/raw_path).write_bytes(text.encode())
                title = quote(page['title'].replace(' ','_'),safe='')
                record = dict(**item, **rev, title=page['title'], pageid=page['pageid'],
                    source_url=f'https://en.wikivoyage.org/wiki/{title}',
                    revision_url=f'https://en.wikivoyage.org/w/index.php?oldid={rev["revid"]}',
                    history_url=f'https://en.wikivoyage.org/w/index.php?title={title}&action=history',
                    collected_at=datetime.now(timezone.utc).isoformat(), license=LICENSE,
                    attribution=f'Wikivoyage contributors — {page["title"]}; see history_url for authors',
                    raw_path=raw_path, sha256=digest(text.encode()), bytes=len(text.encode()),
                    redirects=redirects, normalized=normalized)
                manifest['pages'].append(record)
                manifest['failures']=[f for f in manifest['failures'] if f['id']!=doc_id]
                write_json(path,manifest)
                print(f'{doc_id}: {page["title"]} revision={rev["revid"]} bytes={len(text.encode())}',flush=True)
            except Exception as exc:
                manifest['failures'].append(dict(id=doc_id,title=item['requested_title'],error=str(exc)))
                write_json(path,manifest)
                raise
            time.sleep(1)
    return manifest


def distribution(values):
    values=sorted(values)
    if not values:
        return dict(count=0,total=0,min=None,median=None,max=None,p90=None)
    return dict(count=len(values),total=sum(values),min=values[0],median=median(values),max=values[-1],
                p90=values[min(len(values)-1, int((len(values)-1)*.9))])


def analyze(root, target=4000):
    root=Path(root)
    manifest=read_json(root/'manifest.json')
    selection=read_json(root/'selection.json')
    if manifest['selection_sha256'] != digest((root/'selection.json').read_bytes()):
        raise ValueError('selection hash mismatch')
    expected={p['id'] for p in selection['pages']}
    actual=[p['id'] for p in manifest['pages']]
    if manifest['failures'] or set(actual)!=expected or len(actual)!=len(expected):
        raise ValueError('collection incomplete or duplicate ID')
    if len({p['pageid'] for p in manifest['pages']}) != len(actual):
        raise ValueError('duplicate canonical pages')
    count=token_counter()
    rows=[]
    for p in manifest['pages']:
        raw=(root/p['raw_path']).read_bytes()
        if digest(raw)!=p['sha256'] or hashlib.sha1(raw).hexdigest()!=p['sha1']:
            raise ValueError('source hash mismatch')
        text=raw.decode()
        hs=headings(text)
        chunks=source_chunks(text,count,target)
        links=INTERNAL_LINK.findall(masked(text))
        rows.append(dict(id=p['id'],title=p['title'],source_sha256=p['sha256'],tokens=count(text),
            bytes=len(raw),headings=len(hs),top_level_topics=sum(h['level']==2 for h in hs),
            internal_links=len(links),external_bracket_links=len(EXTERNAL_LINK.findall(masked(text))),
            url_occurrences=len(BARE_URL.findall(masked(text))),template_openers=text.count('{{'),
            mapmask_tokens=sum(count(m.group()) for m in re.finditer(r'\{\{Mapmask\b.*?\}\}',text,re.I|re.S)),
            media_links=sum(bool(re.match(r'(?:File|Image):',x,re.I)) for x in links),
            needs_split=count(text)>target, chunks=chunks,
            reconstruction_verified=True, raw_format='MediaWiki wikitext',
            article_kind=('disambiguation' if re.search(r'\{\{disamb(?:ig)?[|}]',text,re.I) else
                          'extra_region_overview' if re.search(r'\{\{extraregion[|}]',text,re.I) else 'guide_candidate')))
    return dict(tokenizer='tiktoken:o200k_base',split_target=target,paid_llm_api_calls=0,
                distribution=distribution([r['tokens'] for r in rows]),
                split_needed=sum(r['needs_split'] for r in rows),
                unsplittable_chunks=sum(c['over_target'] for r in rows for c in r['chunks']),
                chunk_distribution=distribution([c['tokens'] for r in rows for c in r['chunks']]),rows=rows)


def main():
    parser=argparse.ArgumentParser(__doc__)
    parser.add_argument('command',choices=['collect','analyze'])
    parser.add_argument('--root',type=Path,default=Path('data/wikivoyage/en'))
    parser.add_argument('--pinned-manifest',type=Path)
    parser.add_argument('--output',type=Path,default=Path('docs/analysis/wikivoyage/analysis.json'))
    parser.add_argument('--split-target',type=int,default=4000)
    args=parser.parse_args()
    if args.command=='collect':
        collect(args.root,args.pinned_manifest)
    else:
        result=analyze(args.root,args.split_target)
        write_json(args.output,result)
        print(json.dumps({k:v for k,v in result.items() if k!='rows'},ensure_ascii=False))

if __name__=='__main__':
    main()
