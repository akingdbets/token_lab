"""Deterministic, audited Wikitext -> Markdown (no transclusion or LLM calls)."""
from __future__ import annotations
import argparse
from collections import Counter
import html
import gzip
import json
from pathlib import Path
import re
from urllib.parse import quote

import mwparserfromhell as mw
from mwparserfromhell import nodes as N
from wikivoyage import read_json, write_json, digest, token_counter, distribution

ROOT=Path(__file__).resolve().parents[1]
POLICY=ROOT/'docs/analysis/wikivoyage-markdown/policy.json'
SOURCE=ROOT/'data/wikivoyage/en'
DEST=ROOT/'data/openwiki/wikivoyage-en'
AUDIT=ROOT/'data/wikivoyage/markdown-v1'
LISTINGS={'listing','see','do','buy','eat','drink','sleep','go','marker','event','embassy'}
STATUS={'guidecity','usablecity','usableregion','starcity','starcountry','guidecountry',
        'starregion','guideregion','outlinecountry','extraregion','disamb','featurenomination',
        'hasdocent','printdistricts','districts discussion','movetodistrict','cbignore'}
DISPLAY_TAG_ATTRS={'class','style','align','width','height','valign','bgcolor','border','cellpadding','cellspacing'}
FIELD_LABELS={'alt':'Alternative name','name':'Name','content':'Description','address':'Address',
    'directions':'Directions','hours':'Hours','price':'Price','checkin':'Check-in','checkout':'Check-out',
    'phone':'Phone','tollfree':'Toll-free','email':'Email','fax':'Fax','lat':'Latitude','long':'Longitude',
    'lastedit':'Last edited','wikidata':'Wikidata','wikipedia':'Wikipedia','url':'Website'}
UNITS={'c':'°C','celsius':'°C','f':'°F','km':'km','m':'m','mi':'mi','mile':'mi','ft':'ft',
       'meter':'m','mm':'mm','kmh':'km/h','km2':'km²'}


def normalize(text):
    text=html.unescape(text)
    text=re.sub(r'</?[A-Za-z][^>]*>','',text)
    text=re.sub(r'\[([^\]]*)\]\([^)]*\)',r'\1',text)
    return re.sub(r'[^\w]+','',text,flags=re.U).casefold()


def tag_content_offset(node):
    if node.wiki_markup:
        return len(node.wiki_markup)+sum(len(str(a)) for a in node.attributes)+len(node.padding or '')+len(node.wiki_style_separator or '')
    return (2 if node.invalid else 1)+len(str(node.tag))+sum(len(str(a)) for a in node.attributes)+len(node.padding or '')+1


def wiki_url(target):
    target=target.strip().lstrip(':')
    if '#' in target:
        name,anchor=target.split('#',1)
        return 'https://en.wikivoyage.org/wiki/'+quote(name.replace(' ','_'),safe=':/')+'#'+quote(anchor.replace(' ','_'),safe='')
    return 'https://en.wikivoyage.org/wiki/'+quote(target.replace(' ','_'),safe=':/')


def url_target(url):
    # Parentheses/spaces must not prematurely close a Markdown link.
    return str(url).strip().replace(' ','%20').replace('(','%28').replace(')','%29')


class Renderer:
    def __init__(self,source,policy,count):
        self.source=source;self.policy=policy;self.count=count
        self.excluded=[];self.syntax=[];self.atoms=[];self.templates=[];self.links=[]
        self.tables=[];self.node_types=Counter()

    def span(self,a,b,reason):
        raw=self.source[a:b]
        return dict(start=a,end=b,reason=reason,sha256=digest(raw.encode()),tokens=self.count(raw))

    def exclude(self,a,b,reason):
        if a<b:self.excluded.append(self.span(a,b,reason))

    def syntax_span(self,a,b):
        if a<b:self.syntax.append(self.span(a,b,'converted markup syntax'))

    def atom(self,text,a,b,kind='text'):
        if normalize(text):self.atoms.append(dict(start=a,end=b,text=text,kind=kind))

    def render(self,code,offset=0):
        out=[];pos=offset
        for node in code.nodes:
            raw=str(node);end=pos+len(raw)
            self.node_types[type(node).__name__]+=1
            if isinstance(node,N.Text):
                value=raw.replace('{{',r'\{\{').replace('}}',r'\}\}')
                self.atom(value,pos,end)
            elif isinstance(node,N.HTMLEntity):
                value=node.normalize();self.atom(value,pos,end,'entity')
            elif isinstance(node,N.Comment):
                self.exclude(pos,end,'hidden editorial comment');value=''
            elif isinstance(node,N.Heading):
                at=raw.find(str(node.title))
                self.syntax_span(pos,pos+at);self.syntax_span(pos+at+len(str(node.title)),end)
                # Existing loader understands levels <=3; detailed ancestry is in provenance.
                value='\n\n'+'#'*min(3,node.level)+' '+self.render(node.title,pos+at).strip()+'\n\n'
            elif isinstance(node,N.Wikilink):
                target=str(node.title)
                label=self.render(node.text,pos+2+len(target)+1) if node.text is not None else target
                if re.match(r'^:?(File|Image):',target,re.I):
                    opts=label.split('|')
                    label=' | '.join(opts)
                if not re.match(r'^:?(File|Image):',target,re.I):
                    label=label.replace('[','\\[').replace(']','\\]')
                value=(f'File: [{target}]({url_target(wiki_url(target))}) — '+label if re.match(r'^:?(File|Image):',target,re.I) else f'[{label}]({url_target(wiki_url(target))})')
                self.links.append(dict(target=target,url=wiki_url(target),start=pos,end=end))
                self.syntax_span(pos,pos+2);self.syntax_span(end-2,end)
                if node.text is None:self.atom(target,pos+2,end-2,'link label')
            elif isinstance(node,N.ExternalLink):
                original_url=str(node.url)
                url_parts=[];annotations=[];urlpos=pos+(1 if node.brackets else 0)
                for part in node.url.nodes:
                    if isinstance(part,N.Template):annotations.append(self.render(mw.parse(str(part)),urlpos))
                    elif isinstance(part,N.HTMLEntity):url_parts.append(part.normalize())
                    else:url_parts.append(str(part))
                    urlpos+=len(str(part))
                url=''.join(url_parts)
                at=raw.find(str(node.title)) if node.title is not None else 0
                label=self.render(node.title,pos+at) if node.title is not None else url
                value=f'[{label}]({url_target(url)})'+(' '+ ' '.join(annotations) if annotations else '')
                self.links.append(dict(target=original_url,url=url,start=pos,end=end,embedded_template_status=bool(annotations)))
                if node.title is None:self.atom(url,pos+(1 if node.brackets else 0),pos+(1 if node.brackets else 0)+len(original_url.split('{{',1)[0]),'URL')
            elif isinstance(node,N.Template):
                value=self.template(node,pos)
            elif isinstance(node,N.Tag):
                value=self.tag(node,pos)
            elif isinstance(node,N.Argument):
                value='**Unexpanded argument '+str(node.name)+'**'
                if node.default is not None:
                    at=raw.rfind(str(node.default));value+=': '+self.render(node.default,pos+at)
            else:
                # Fail closed rather than silently dropping a new AST construct.
                raise ValueError(f'Unsupported AST node {type(node).__name__}')
            out.append(value);pos=end
        return ''.join(out)

    def template(self,node,pos):
        raw=str(node);name=str(node.name).strip();key=name.lower().replace('_',' ')
        end=pos+len(raw)
        rec=dict(name=name,key=key,start=pos,end=end,disposition='converted')
        self.templates.append(rec)
        if key in STATUS:
            self.exclude(pos,end,'editorial/navigation template '+name)
            rec['disposition']='sidecar';return ''
        self.syntax_span(pos,pos+2);self.syntax_span(end-2,end)
        params=[];cursor=pos+2+len(str(node.name))
        for param in node.params:
            pr=str(param);value=str(param.value);start=cursor+1+len(pr)-len(value)
            self.syntax_span(cursor,cursor+1)
            field=str(param.name).strip();fieldkey=field.lower()
            display=fieldkey in self.policy['excluded_payload']['display_parameters'] or bool(re.fullmatch(r'region\d+color',fieldkey))
            if key=='mapmask' and re.fullmatch(r'\s*-?\d+(?:\.\d+)?\s*,\s*-?\d+(?:\.\d+)?\s*',value):display=True
            if display and (key in {'mapmask','mapshape','mapshapes','mapframe','regionlist','pagebanner','climate chart','climate'}):
                self.exclude(cursor+1,cursor+1+len(pr),'display/geometry parameter '+name+'.'+field)
            else:
                rendered=self.render(param.value,start).strip()
                if rendered:params.append((field,rendered))
            cursor+=1+len(pr)
        if key=='mapmask':
            rec['disposition']='display_split'
            return ('**Map metadata:** '+ '; '.join(k+': '+v for k,v in params)+'\n') if params else ''
        if key in LISTINGS:
            lines=['**'+name.title()+'**']
            for field,value in params:
                label=FIELD_LABELS.get(field.lower(),field)
                if field.lower()=='url' and re.match(r'^https?://[^\s]+$',value):value=f'[{value}]({url_target(value)})'
                lines.append(f'{label}: {value}')
            return '; '.join(lines)
        if key=='dead link':return '**Dead link**'+(' ('+'; '.join(k+': '+v for k,v in params)+')' if params else '')
        if key in UNITS and len(params)==1:
            return params[0][1]+' '+UNITS[key]
        if key in {'iata','flag'}:
            return ('IATA: ' if key=='iata' else '')+'; '.join(v for _,v in params)
        if key=='lang':return '**Language ('+(params[0][1] if params else '?')+'):** '+'; '.join(v for _,v in params[1:])
        if key in {'cautionbox','warningbox','infobox','hatnote','quote'}:
            return '\n\n**'+name.title()+':** '+'; '.join((k+': ' if not k.isdigit() else '')+v for k,v in params)+'\n\n'
        if key=='pagebanner':
            return '**Banner:** '+'; '.join(k+': '+v for k,v in params)
        if key=='geo' or key=='mapframe':
            return '**Location:** '+'; '.join(({'1':'Latitude','2':'Longitude'}.get(k,k))+': '+v for k,v in params)
        if key in {'regionlist','routebox','routebox2','routebox entry','routebox-2','routebox-2','mapshape','mapshapes','main','main topic','see also','seealso','related','relatedwikipedia','otheruses','other uses'}:
            return '**'+name+':**\n\n'+'\n'.join('- '+k+': '+v for k,v in params)+'\n'
        # Exact parameter values stay visible; expansion is never guessed (e.g. future dates).
        rec['disposition']='unexpanded_preserved'
        return '**Unexpanded template '+name+':** '+('; '.join(k+': '+v for k,v in params) if params else '(no explicit values)')

    def tag(self,node,pos):
        raw=str(node);tag=str(node.tag).lower()
        if node.wiki_markup in ('*','#',':',';') and not str(node.contents):
            self.syntax_span(pos,pos+len(raw));return '\ufff0'+str(node.wiki_markup)
        contents=str(node.contents or '')
        # Tag contents are a contiguous suffix before its closing syntax.
        close=raw.rfind(str(node.closing_wiki_markup or '</')) if not node.self_closing else len(raw)
        at=tag_content_offset(node) if contents else len(raw)
        if tag=='table':return self.table(node,pos)
        if contents:
            self.syntax_span(pos,pos+at);self.syntax_span(pos+at+len(contents),pos+len(raw))
        value=self.render(node.contents,pos+at) if node.contents is not None else ''
        for attr in node.attributes:
            field=str(attr.name).lower();ar=str(attr);a=raw.find(ar)
            if field in DISPLAY_TAG_ATTRS:self.exclude(pos+a,pos+a+len(ar),'HTML display attribute '+field)
            elif field not in {'rowspan','colspan'}:value+=' ['+ar+']'
        if tag=='b':return '**'+value+'**'
        if tag=='i':return '*'+value+'*'
        if tag=='br':return '<br>'
        if tag in {'code','pre','syntaxhighlight','source','nowiki'}:
            if tag in {'pre','syntaxhighlight','source'}:return '\n```text\n'+value+'\n```\n'
            return '`'+value+'`' if tag=='code' else value
        if tag=='gallery':return '\n\n**Gallery file references:**\n'+value+'\n\n'
        if tag in {'li','dd','dt'}:return ('- ' if tag=='li' else '')+value
        if tag=='ref':return ' (Reference: '+value+')'
        return value

    def table(self,node,pos):
        raw=str(node);content=str(node.contents);base=pos+tag_content_offset(node)
        rows=[];current=[];cursor=base
        def cell(n,at):
            text=tidy(self.render(n.contents,at+tag_content_offset(n))).strip()
            spans=[str(a) for a in n.attributes if str(a.name).lower() in {'colspan','rowspan'}]
            return text+(' ['+', '.join(spans)+']' if spans else '')
        for child in node.contents.nodes:
            if isinstance(child,N.Tag) and str(child.tag) in {'td','th'}:
                current.append(cell(child,cursor))
            elif isinstance(child,N.Tag) and str(child.tag)=='tr':
                if current:rows.append(current);current=[]
                subbase=cursor+tag_content_offset(child);subcursor=subbase;cells=[]
                for sub in child.contents.nodes:
                    if isinstance(sub,N.Tag) and str(sub.tag) in {'td','th'}:cells.append(cell(sub,subcursor))
                    elif str(sub).strip():
                        value=self.render(mw.parse(str(sub)),subcursor).strip()
                        if value:cells.append(value.replace('\n','<br>').replace('|','\\|'))
                    subcursor+=len(str(sub))
                if cells:rows.append(cells)
            elif str(child).strip():
                value=self.render(mw.parse(str(child)),cursor).strip()
                if value:current.append(value.replace('\n','<br>').replace('|','\\|'))
            cursor+=len(str(child))
        if current:rows.append(current)
        self.tables.append(dict(start=pos,end=pos+len(raw),rows=len(rows),cells=sum(map(len,rows))))
        if not rows:return ''
        width=max(map(len,rows));lines=[]
        if self.count('\n'.join(' | '.join(v.replace('\n','<br>') for v in row) for row in rows))>self.policy['page_target_body_tokens']:
            # Large layout tables become explicit row/column blocks; no cell values are dropped.
            out=[]
            for rownum,row in enumerate(rows,1):
                for colnum,value in enumerate(row,1):
                    out.append(f'### Table row {rownum}, column {colnum}\n\n'+value+'\n\n')
            return '\n'+''.join(out)
        rows=[[v.replace('\n','<br>').replace('|','\\|') for v in row] for row in rows]
        for i,row in enumerate(rows):
            lines.append('| '+' | '.join(row+['']*(width-len(row)))+' |')
            if i==0:lines.append('| '+' | '.join(['---']*width)+' |')
        return '\n\n'+'\n'.join(lines)+'\n\n'


def tidy(text):
    # Keep Markdown emphasis/links/tables for the existing Rule compressor.
    text=re.sub(r'(?m)^((?:\ufff0[*#:;])+)[ \t]*',lambda m:'  '*(len(m.group(1))//2-1)+('1. ' if m.group(1)[-1]=='#' else '- '),text)
    text=re.sub(r'(?:\ufff0[*#:;])+','- ',text)
    return re.sub(r'\n{3,}','\n\n',text).strip()+'\n' if text.strip() else ''


def source_intervals(text):
    """Safe block boundaries outside complete top-level AST constructs."""
    code=mw.parse(text);cuts={0,len(text)};pos=0
    for node in code.nodes:
        raw=str(node)
        if isinstance(node,N.Heading):cuts.add(pos);cuts.add(pos+len(raw))
        if isinstance(node,N.Text):
            for match in re.finditer(r'\n\s*\n',raw):cuts.add(pos+match.end())
        if isinstance(node,N.Tag) and node.wiki_markup in ('*','#',';',':'):
            if not text[text.rfind('\n',0,pos)+1:pos].strip():cuts.add(pos)
        pos+=len(raw)
    assert pos==len(text)
    points=sorted(cuts)
    return list(zip(points,points[1:]))


def rendered_intervals(text,count,target):
    """Disjoint Markdown paragraphs/list entries, never split a pipe table or code fence."""
    if not text:return []
    long=count(text)>target
    cuts={0,len(text)};pos=0;fence=False
    for line in text.splitlines(keepends=True):
        stripped=line.strip()
        if stripped.startswith('```'):fence=not fence
        if not fence and not stripped.startswith('|'):
            if re.match(r'^#{1,3} ',line) or (long and (not stripped or re.match(r'^(?:[-*] |\d+\. )',line))):cuts.add(pos)
        pos+=len(line)
    points=sorted(cuts)
    spans=[]
    for a,b in zip(points,points[1:]):
        if a==b:continue
        if not text[a:b].strip() and spans:spans[-1]=(spans[-1][0],b)
        else:spans.append((a,b))
    return spans


def rendered_context(initial,text,start):
    context=list(initial)
    prefix=text[:start]
    lead=re.match(r'\s*(#{1,3}) (.+)',text[start:])
    matches=[(len(m.group(1)),m.group(2)) for m in re.finditer(r'(?m)^(#{1,3}) (.+)$',prefix)]
    if lead:matches.append((len(lead.group(1)),lead.group(2)))
    for level,title in matches:
        context=[h for h in context if h['level']<level]+[dict(level=level,title=title)]
    return context


def read_audit(path):
    return json.loads(gzip.decompress(Path(path).read_bytes()))


def source_line(text,pos):return text.count('\n',0,pos)+1


def union_intervals(spans):
    result=[]
    for a,b in sorted(spans):
        if result and a<=result[-1][1]:result[-1]=(result[-1][0],max(b,result[-1][1]))
        else:result.append((a,b))
    return result


def interval_tokens(text,spans,count):
    return sum(count(text[a:b]) for a,b in union_intervals(spans))


def frontmatter(record,policy_sha,title,spans):
    fields=dict(title=title,license='CC-BY-SA-4.0',source_pageid=record['pageid'],source_revision=record['revid'],
        source_url=record['revision_url'],source_sha256=record['sha256'],conversion_policy_sha256=policy_sha,
        source_ranges=';'.join(f'{a}:{b}' for a,b in spans))
    return '---\n'+''.join(k+': '+json.dumps(v,ensure_ascii=False)+'\n' for k,v in fields.items())+'---\n\n'


def build(source=SOURCE,dest=DEST,audit=AUDIT,policy_path=POLICY):
    source=Path(source);dest=Path(dest);audit=Path(audit)
    policy=read_json(policy_path);policy_sha=digest(Path(policy_path).read_bytes());count=token_counter()
    manifest=read_json(source/'manifest.json')
    from wikivoyage import analyze
    upstream=analyze(source)
    kinds={r['id']:r['article_kind'] for r in upstream['rows']}
    if mw.__version__!=policy['parser'].split('==')[1]:raise ValueError('parser version differs from policy')
    # A build must be clean: refuse stale artifacts rather than quietly leaving old pages.
    if dest.exists() or audit.exists():raise FileExistsError('use empty output directories')
    dest.mkdir(parents=True);audit.mkdir(parents=True)
    (dest/'.gitattributes').write_text('# Generated source-derived Markdown: preserve intentional whitespace and LF hashes.\n*.md text eol=lf -whitespace\n')
    (audit/'.gitattributes').write_text('quarantine/**/*.md text eol=lf -whitespace\n')
    all_pages=[];sources=[]
    for record in manifest['pages']:
        text=(source/record['raw_path']).read_bytes().decode()
        if digest(text.encode())!=record['sha256']:raise ValueError('source hash mismatch')
        renderer=Renderer(text,policy,count)
        blocks=[];context=[];topic=0
        for i,(a,b) in enumerate(source_intervals(text)):
            code=mw.parse(text[a:b]);heads=code.filter_headings(recursive=False)
            if heads:
                h=heads[0];level=h.level;title=h.title.strip_code().strip()
                context=[x for x in context if x['level']<level]+[dict(level=level,title=title)]
                if level<=2:topic+=1
            atom_start=len(renderer.atoms)
            body=tidy(renderer.render(code,a))
            blocks.append(dict(id=i,start=a,end=b,sha256=digest(text[a:b].encode()),
                source_line_start=source_line(text,a),source_line_end=source_line(text,max(a,b-1)),
                rendered=body,rendered_sha256=digest(body.encode()),tokens=count(body),
                context=list(context),topic=topic,atom_start=atom_start,atom_end=len(renderer.atoms)))
        # Fixed source-level quality gate; no compression/answer metrics enter this decision.
        rendered_all='\n'.join(b['rendered'] for b in blocks)
        min_topics=policy['quality']['source_min_level2_topics']
        topics=len(mw.parse(text).filter_headings(recursive=False))
        level2=sum(h.level==2 for h in mw.parse(text).filter_headings(recursive=False))
        reasons=[]
        if kinds[record['id']] in policy['quality']['reject_source_types']:reasons.append(kinds[record['id']])
        if count(rendered_all)<policy['quality']['source_min_readable_tokens']:reasons.append('below_min_readable_tokens')
        if level2<min_topics:reasons.append('below_min_level2_topics')
        eligible=not reasons
        batches=[];batch=[];used=0;last_topic=None
        units=[]
        for block in blocks:
            cuts=rendered_intervals(block['rendered'],count,policy['page_target_body_tokens'])
            for start,end in cuts:
                unit=dict(block,rendered=block['rendered'][start:end],rendered_start=start,rendered_end=end)
                unit['tokens']=count(unit['rendered'])
                unit['context']=rendered_context(block['context'],block['rendered'],start)
                unit['topic']=tuple(h['title'] for h in unit['context'] if h['level']<=2)
                units.append(unit)
        for block in units:
            if not block['rendered'].strip():continue
            if batch and any(re.sub(r'(?m)^#{1,3}.*$','',x['rendered']).strip() for x in batch) and (block['topic']!=last_topic or used+block['tokens']>policy['page_target_body_tokens']):
                batches.append(batch);batch=[];used=0
            batch.append(block);used+=block['tokens'];last_topic=block['topic']
        if batch:
            if batches and not any(re.sub(r'(?m)^#{1,3}.*$','',x['rendered']).strip() for x in batch):batches[-1].extend(batch)
            else:batches.append(batch)
        page_records=[]
        for i,batch in enumerate(batches,1):
            doc_id=f'{record["id"]}/part-{i:03}.md'
            title=record['title']+' — '+(' / '.join(x['title'] for x in batch[0]['context']) or 'Overview')+f' ({i})'
            heading_context=' > '.join(x['title'] for x in batch[0]['context'])
            # Context appears as prose to avoid duplicate Markdown H1 sections.
            body='# '+record['title']+'\n\n'+('Section context: '+heading_context+'\n\n' if heading_context else '')
            header=frontmatter(record,policy_sha,title,[(b['start'],b['end']) for b in batch])
            maps=[]
            for block in batch:
                md_start=len(header)+len(body)
                body+=block['rendered']+'\n'
                maps.append(dict(block=block['id'],source_start=block['start'],source_end=block['end'],
                    markdown_start=md_start,markdown_end=md_start+len(block['rendered']),
                    markdown_line_start=(header+body[:md_start-len(header)]).count('\n')+1,
                    source_sha256=block['sha256'],rendered_sha256=digest(block['rendered'].encode()),
                    rendered_start=block['rendered_start'],rendered_end=block['rendered_end']))
            document=header+body
            output_root=dest if eligible else audit/'quarantine'
            path=output_root/doc_id;path.parent.mkdir(parents=True,exist_ok=True);path.write_text(document)
            page=dict(doc_id=doc_id,source_id=record['id'],source_pageid=record['pageid'],source_revision=record['revid'],
                source_sha256=record['sha256'],source_url=record['revision_url'],license=record['license'],
                sha256=digest(document.encode()),tokens=count(document),body_tokens=count(body),output_area='corpus' if eligible else 'quarantine',
                eligible=eligible,source_quality_reasons=reasons,
                over_soft_max=count(body)>policy['page_soft_max_body_tokens'],mappings=maps)
            page_records.append(page);all_pages.append(page)
        cursor=0
        for block in blocks:
            if block['start']!=cursor:raise ValueError('source interval gap')
            cursor=block['end']
        if cursor!=len(text):raise ValueError('source coverage incomplete')
        # Every retained lexical atom must survive in its own converted source block.
        atom_failures=[]
        for block in blocks:
            out=normalize(block['rendered'])
            for atom in renderer.atoms[block['atom_start']:block['atom_end']]:
                # Exclude link-target URL normalization from prose checks; separately audited.
                if normalize(atom['text']) not in out:
                    atom_failures.append(dict(block=block['id'],**atom))
        if atom_failures:raise ValueError(f'{record["id"]}: retained atom mismatch: {atom_failures[:2]}')
        # Nonoverlapping excluded spans stay verbatim in the immutable source, referenced by hash.
        excluded=sorted(renderer.excluded,key=lambda x:x['start'])
        for x,y in zip(excluded,excluded[1:]):
            if x['end']>y['start']:raise ValueError('excluded spans overlap')
        source_audit=dict(source_id=record['id'],source_record=record,policy_sha256=policy_sha,
            eligible=eligible,quality_reasons=reasons,source_tokens=count(text),converted_body_tokens=count(rendered_all),
            excluded_source_tokens=interval_tokens(text,[(e['start'],e['end']) for e in excluded],count),
            markup_syntax_source_tokens=interval_tokens(text,[(e['start'],e['end']) for e in renderer.syntax],count),
            template_dispositions=dict(Counter(t['disposition'] for t in renderer.templates)),
            node_types=dict(renderer.node_types),templates=renderer.templates,excluded=excluded,links=renderer.links,
            tables=renderer.tables,atoms=renderer.atoms,retained_atoms=len(renderer.atoms),retained_atom_failures=0,blocks=blocks,pages=page_records)
        (audit/(record['id']+'.json.gz')).write_bytes(gzip.compress((json.dumps(source_audit,ensure_ascii=False,indent=2)+'\n').encode(),mtime=0))
        sources.append({k:v for k,v in source_audit.items() if k not in {'blocks','pages','templates','excluded','links','tables','atoms','source_record'}})
        print(f'{record["id"]}: {len(page_records)} pages, eligible={eligible}',flush=True)
    # One guide navigation index per original source, including ineligible sources.
    for rec in manifest['pages']:
        ps=[p for p in all_pages if p['source_id']==rec['id'] and p['eligible']]
        if not ps:continue
        index='# '+rec['title']+'\n\n'+'\n'.join(f'- [Part {i}]({Path(p["doc_id"]).name})' for i,p in enumerate(ps,1))+'\n'
        (dest/rec['id']/'index.md').write_text(index)
    (dest/'quickstart.md').write_text('# Wikivoyage snapshot\n\n'+'\n'.join(f'- [{r["title"]}]({r["id"]}/index.md)' for r in manifest['pages'] if any(p['source_id']==r['id'] and p['eligible'] for p in all_pages))+'\n')
    (dest/'SOURCE.md').write_text('# Source\n\nWikivoyage contributors, CC BY-SA 4.0: https://creativecommons.org/licenses/by-sa/4.0/\n\nOriginals: data/wikivoyage/en (PR #81, 4eaef0a).\nPolicy SHA256: '+policy_sha+'\n\nNo LLM generation. Each page has source revision/hash/ranges. Audit: data/wikivoyage/markdown-v1.\n')
    summary=dict(policy_sha256=policy_sha,source_pages=len(sources),converted_pages=len(all_pages),
        eligible_sources=sum(s['eligible'] for s in sources),eligible_pages=sum(p['eligible'] for p in all_pages),
        source_tokens=sum(s['source_tokens'] for s in sources),converted_body_tokens=sum(s['converted_body_tokens'] for s in sources),
        page_distribution=distribution([p['tokens'] for p in all_pages]),body_distribution=distribution([p['body_tokens'] for p in all_pages]),
        eligible_distribution=distribution([p['tokens'] for p in all_pages if p['eligible']]),
        oversized_pages=sum(p['over_soft_max'] for p in all_pages),
        excluded_source_tokens=sum(s['excluded_source_tokens'] for s in sources),
        markup_syntax_source_tokens=sum(s['markup_syntax_source_tokens'] for s in sources),
        sources=sources,pages=[{k:v for k,v in p.items() if k!='mappings'} for p in all_pages])
    write_json(audit/'manifest.json',summary)
    return summary

if __name__=='__main__':
    p=argparse.ArgumentParser(__doc__)
    p.add_argument('--source',type=Path,default=SOURCE);p.add_argument('--dest',type=Path,default=DEST)
    p.add_argument('--audit',type=Path,default=AUDIT)
    args=p.parse_args();build(args.source,args.dest,args.audit)
