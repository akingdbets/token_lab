"""Offline checks and full human review sheet for new API drafts. No data edits."""
import collections,difflib,html,importlib.util,json,re,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
spec=importlib.util.spec_from_file_location('old_audit',ROOT/'scripts/springboot_crosscheck.py')
audit=importlib.util.module_from_spec(spec);spec.loader.exec_module(audit)
from multiturn.scenario_v2 import chain_turns,leak_entities,section_of,suspect_reasons,topic_warnings
DATA=ROOT/'data/evalsets/springboot-multiturn-v2-api'
OUT=ROOT/'docs/experiments/springboot_multiturn_v2/api_regeneration'

def build():
 docs=audit.load_docs();scenarios=[];rows=[];allrisks=[];alternatives=[]
 notes_path=OUT/'technical_review_notes.json'
 manual_notes=json.loads(notes_path.read_text()) if notes_path.exists() else []
 for p in sorted(DATA.glob('*.json')):
  s=json.loads(p.read_text());sid=s['scenario_id'];attached=collections.Counter(pg for t in s['turns'] for pg in t['evidence_pages'])
  expected=json.loads((ROOT/'docs/experiments/springboot_multiturn_v2/bundles.json').read_text()).get('sb_v2_'+p.stem.rsplit('_',1)[-1])
  input_errors=[]
  if sid!=p.stem:input_errors.append('Scenario ID differs from requested filename')
  if expected and s['bundle']!=expected['pages']:input_errors.append('Bundle page list/order differs from requested bundle')
  schema=audit.validate_scenario_v2(s);ground=audit.check_grounding_v2(s,docs)
  bundle={'duplicates':{pg:n for pg,n in attached.items() if n>1},'missing':sorted(set(s['bundle'])-set(attached)),
   'outside':sorted(set(attached)-set(s['bundle'])),'over_two':[t['turn'] for t in s['turns'] if len(t['evidence_pages'])>2]}
  scenarios.append({'scenario_id':sid,'turns':len(s['turns']),'schema_errors':schema,'grounding_errors':ground,'input_integrity_errors':input_errors,'attachments':bundle,'status':s['status'],'topic_warnings':topic_warnings(s),'rule_report':audit.rule_report(s,docs) if not schema else None})
  for t in s['turns']:
   risks=[{'kind':'original_validation_error','message':e} for e in schema+ground if re.search(r'턴 '+str(t['turn'])+r'\D',e)]
   if leak_entities(t):risks.append({'kind':'entity_leak','values':leak_entities(t),'confirmed_by':'existing validator'})
   risks.extend({'kind':'ai_technical_review_note','finding':n['finding'],'action':n['action'],'human_verdict':None} for n in manual_notes if n['scenario_id']==sid and n['turn']==t['turn'])
   risks.extend({'kind':'existing_review_suspect','reason':x,'confirmed':False} for x in suspect_reasons(s,t))
   # Extra token candidates are triage only: coreference expansion can be legitimate.
   tokens=lambda x:set(re.findall(r'\b(?:[A-Za-z_][\w]*[.][\w.=-]+|\d+(?:[.~-]\w+)*|@[A-Z]\w+)\b',x))
   added=sorted((tokens(t['standalone_question'])-tokens(t['question']))&tokens(t['answer']))
   if added:risks.append({'kind':'standalone_answer_value_suspect','values':added,'confirmed':False})
   symbols=lambda x:{v.rstrip('.') for v in re.findall(r'(?:spring\.[\w.-]+|server\.[\w.-]+|@[A-Z]\w+)',x)}
   missing=sorted(symbols(t['answer'])-symbols(' '.join(t['key_facts'])))
   if missing:risks.append({'kind':'answer_identifier_absent_from_facts','values':missing,'confirmed':False})
   for i,(fact,m) in enumerate(zip(t['key_facts'],t['fact_meta'])):
    if m['source']=='user' and re.search(r'\b(?:spring\.[\w.-]+|server\.port|[A-Z]\w+\.[a-z]\w+)',fact):
     risks.append({'kind':'user_fact_may_mix_document_identifier','fact_idx':i,'setup':'setup' in m['tags'],'confirmed':False})
    for j,alt in enumerate(m['accept_alternatives']):
     es=[e for e in t.get('alt_evidence',[]) if e['fact_idx']==i and e['alt_idx']==j]
     doc_refs=[e for e in es if 'page'in e and docs.locate(e['page'],e['quote'])]
     alternatives.append({'scenario_id':sid,'turn':t['turn'],'fact_idx':i,'alt_idx':j,'alternative':alt,'document_supported_quote_exists':bool(doc_refs),'evidence':es,'semantic_support_human_verdict':None})
     if not doc_refs:risks.append({'kind':'alternative_without_document_evidence','fact_idx':i,'alt_idx':j,'strict_review':'not accepted under strengthened review; original draft preserved'})
   if re.search(r'\b(?:we discussed|was recommended|were offered|remind me)\b',t['question'],re.I):risks.append({'kind':'previous_conversation_premise_to_review','confirmed':False})
   refs=[]
   for e in t['evidence']+t.get('alt_evidence',[]):
    r=dict(e)
    if 'page'in e:
     d=docs.get(e['page']);loc=docs.locate(e['page'],e['quote']);r.update(location=loc,section=section_of(d.text,e['quote']),document_sha256=d.sha256)
     if loc:
      lines=d.text.splitlines();k=loc['line']-1;r['context']='\n'.join(lines[max(0,k-2):min(len(lines),k+len(e['quote'].splitlines())+3)])
     else:
      match=difflib.SequenceMatcher(None,e['quote'],d.text,autojunk=False).find_longest_match()
      line=d.text[:match.b].count('\n');lines=d.text.splitlines();nearest='\n'.join(lines[max(0,line-1):line+3])
      r['context']='QUOTE NOT FOUND. Similar source passage for review only (not replacement evidence):\n'+nearest
    else:r['user_question']=s['turns'][e['user_turn']]['question']
    refs.append(r)
   row={'scenario_id':sid,'turn':t['turn'],'turn_type':t['turn_type'],'question':t['question'],'standalone_question':t['standalone_question'],'answer':t['answer'],'key_facts':t['key_facts'],'fact_meta':t['fact_meta'],'asks':t['asks'],'evidence':refs,'depends_on':[{'turn':d,'question':s['turns'][d]['question'],'answer':s['turns'][d]['answer']} for d in t['depends_on']],'dependency_chain':chain_turns(s,t['turn']),'changes':t.get('changes'),'affects':t.get('affects'),'source_turn':t.get('source_turn'),'risks':risks,'human_verdict':None}
   rows.append(row);allrisks.extend({'scenario_id':sid,'turn':t['turn'],**r} for r in risks)
 metas=[m for r in rows for m in r['fact_meta']]
 report={'scenarios':scenarios,'scenario_count':len(scenarios),'turns':len(rows),'facts':len(metas),'setup':sum('setup'in m['tags'] for m in metas),'sources':dict(collections.Counter(m['source'] for m in metas)),'main_facts':sum('setup' not in m['tags'] for m in metas),'turn_types':dict(collections.Counter(r['turn_type'] for r in rows)),'schema_error_count':sum(len(s['schema_errors']) for s in scenarios),'grounding_error_count':sum(len(s['grounding_errors']) for s in scenarios),'input_integrity_error_count':sum(len(s['input_integrity_errors']) for s in scenarios),'risk_flags':allrisks,'alternatives':alternatives,'human_review_complete':False,'semantic_entailment':'Requires human review; quote matching is not entailment proof','closed_book':'Not run by this offline review'}
 return report,rows

def write():
 report,rows=build()
 for n,obj in [('validation.json',report),('human_review.json',rows)]:
  (OUT/n).write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n')
 esc=lambda x:html.escape(str(x))
 parts=['<!doctype html><html lang="ko"><meta charset="utf-8"><title>Spring Boot API draft 검수</title><style>body{font:15px system-ui;margin:24px;max-width:1600px}article{border-top:2px solid #667;padding:16px 0}section{display:grid;grid-template-columns:1fr 1fr;gap:18px}pre{white-space:pre-wrap;overflow-wrap:anywhere;background:#f3f5f7;padding:12px}blockquote{border-left:3px solid #bbb;padding:12px}select,textarea,button{font:inherit;margin:6px}textarea{width:70%}.risk{color:#a31}</style><h1>Spring Boot API draft: 사람 검수</h1><p>AI 위험 표시는 의심 항목이며 판정이 아닙니다. 모든 턴을 전수 표시합니다. 판정은 이 브라우저에만 저장됩니다. JSON 내보내기로 별도 전달하며 원본 draft는 변경하지 않습니다.</p><button onclick="save()">판정 JSON 내보내기</button>']
 for r in rows:
  key=f'{r["scenario_id"]}:T{r["turn"]}'
  parts += [f'<article data-key="{key}"><h2>{key} · {r["turn_type"]}</h2>',f'<p class="risk">위험 표시: {esc(json.dumps(r["risks"],ensure_ascii=False))}</p>',f'<section><div><h3>질문</h3><pre>{esc(r["question"])}</pre><h3>독립 질문</h3><pre>{esc(r["standalone_question"])}</pre></div><div><h3>정답</h3><pre>{esc(r["answer"])}</pre><p>asks: {esc(r["asks"])}</p><h3>fact / source / tags</h3><pre>{esc(json.dumps(list(zip(r["key_facts"],r["fact_meta"])),ensure_ascii=False,indent=2))}</pre></div></section>','<h3>근거 및 원문 문맥</h3>']
  for e in r['evidence']:
   page=e.get('page');label=f'{page}:{(e.get("location")or{}).get("line","?")} / {e.get("section","")}' if page else f'user T{e["user_turn"]}'
   link=f'<a href="../../../../data/openwiki/springboot-en/{esc(page)}">{esc(label)}</a>' if page else esc(label)
   parts+=[f'<p>F{e["fact_idx"]} {"alternative "+str(e["alt_idx"]) if "alt_idx" in e else "primary evidence"} {link}</p><blockquote>{esc(e["quote"])}</blockquote><details><summary>원문 주변 / 사용자 발화</summary><pre>{esc(e.get("context",e.get("user_question","")))}</pre></details>']
  parts += [f'<p>update changes: {esc(r.get("changes"))} · affects: {esc(r.get("affects"))} · source_turn: {esc(r.get("source_turn"))}</p><h3>의존한 이전 턴</h3><pre>{esc(json.dumps(r["depends_on"],ensure_ascii=False,indent=2))}</pre><label>판정 <select><option value="">미검수</option><option>OK</option><option>수정 필요</option><option>제외</option></select></label><textarea placeholder="검수 메모"></textarea></article>']
 parts+=['''<script>
const prefix='springboot-api-v3-review:';
for(const a of document.querySelectorAll('article')) {let s=a.querySelector('select'),t=a.querySelector('textarea'),v={};try{v=JSON.parse(localStorage.getItem(prefix+a.dataset.key)||'{}');}catch(e){}s.value=v.verdict||'';t.value=v.note||'';let f=()=>{try{localStorage.setItem(prefix+a.dataset.key,JSON.stringify({verdict:s.value,note:t.value}));}catch(e){}};s.onchange=f;t.oninput=f;}
function save(){let rows=[...document.querySelectorAll('article')].map(a=>({item:a.dataset.key,verdict:a.querySelector('select').value||null,note:a.querySelector('textarea').value}));let b=new Blob([JSON.stringify(rows,null,2)],{type:'application/json'}),u=URL.createObjectURL(b),a=document.createElement('a');a.href=u;a.download='springboot_api_human_verdicts.json';a.click();URL.revokeObjectURL(u);}
</script></html>''']
 (OUT/'human_review.html').write_text('\n'.join(parts))
 print(json.dumps({k:v for k,v in report.items() if k not in ['scenarios','risk_flags','alternatives']},ensure_ascii=False))

if __name__=='__main__':write()
