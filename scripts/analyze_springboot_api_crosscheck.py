"""Offline, evidence-linked disposition of all Claude/GPT review items.

Supplementary strict-## and semantic triage are reports, never new acceptance
rules. No human verdict is inferred from an AI or a successful regex check.
"""
import collections,csv,hashlib,html,importlib.util,json,re,subprocess
from pathlib import Path
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('crossfix',ROOT/'scripts/springboot_api_crosscheck_fixes.py')
fix=importlib.util.module_from_spec(spec);spec.loader.exec_module(fix)
OUT=fix.OUT

def readcsv(path):
 with path.open(encoding='utf-8-sig',newline='')as f:return list(csv.DictReader(f))

def exact_location(docs,page,quote):
 """Match full whitespace-normalized quote, not corpus longest-line/token search."""
 text=docs.get(page).text;flat=[];positions=[]
 for match in re.finditer(r"\S+",text):
  if flat:flat.append(' ');positions.append(match.start())
  flat.append(match.group());positions.extend(range(match.start(),match.end()))
 pos=''.join(flat).find(' '.join(quote.split()))
 if pos<0:return None
 offset=positions[pos];line=text[:offset].count('\n')+1
 raw=(ROOT/'data/openwiki/springboot-en'/page).read_text()
 body_start=raw.find(text)
 return {'doc_id':page,'line':line,'offset':offset,'file_line':raw[:body_start+offset].count('\n')+1 if body_start>=0 else None,'matching':'whole quote, whitespace normalized'}

def render_review(rows,revision):
 esc=lambda v:html.escape(v if isinstance(v,str)else json.dumps(v,ensure_ascii=False,indent=2))
 parts=['<!doctype html><html lang="ko"><meta charset="utf-8"><title>Spring Boot API 교차 검수 후 draft</title><style>body{font:15px system-ui;margin:24px}article{border-top:2px solid #789;padding:18px 0}section{display:grid;grid-template-columns:1fr 1fr;gap:20px}pre{white-space:pre-wrap;overflow-wrap:anywhere;background:#f4f6f8;padding:12px}textarea{width:80%;min-height:60px}blockquote{border-left:3px solid #888;padding:12px}.risk{color:#a31}</style><h1>API 후보본: 382턴 사람 검수</h1><p>AI 수정/위험 표시는 사람 승인과 다릅니다. 판정은 처음에 비어 있으며 브라우저에 저장됩니다. 내보낸 JSON으로 별도 반영합니다. 본문 line은 frontmatter 제외, file_line은 실제 파일 기준입니다.</p><button onclick="save()">사람 판정 JSON 내보내기</button>']
 for r in rows:
  key=f"{r['scenario_id']}:T{r['turn']}"
  parts.append(f'<article data-key="{key}"><h2>{key} · {esc(r["turn_type"])}</h2><p class="risk">{esc(r["risks"])}</p><section><div><h3>질문 / 독립 질문 / asks</h3><pre>{esc(r["question"])}</pre><pre>{esc(r["standalone_question"])}</pre><pre>{esc(r["asks"])}</pre></div><div><h3>정답 / facts & meta</h3><pre>{esc(r["answer"])}</pre><pre>{esc(list(zip(r["key_facts"],r["fact_meta"])))}</pre></div></section>')
  for e in r['evidence']:
   page=e.get('page');label=esc(page or f"user T{e.get('user_turn')}")
   if page:label=f'<a href="../../../../data/openwiki/springboot-en/{esc(page)}">{label}</a>'
   parts.append(f'<h3>F{e["fact_idx"]} {label} {esc(e.get("location"))} {esc(e.get("section", ""))} {"alternative" if "alt_idx" in e else "primary"}</h3><blockquote>{esc(e["quote"])}</blockquote><details><summary>원문 문맥</summary><pre>{esc(e.get("context",e.get("user_question","")))}</pre></details>')
  parts.append(f'<h3>이전 턴 의존 / update</h3><pre>{esc(r["depends_on"])}</pre><pre>{esc({k:r.get(k) for k in ["changes","affects","source_turn","dependency_chain"]})}</pre><label>사람 판정 <select><option value="">미검수</option><option>OK</option><option>수정 필요</option><option>제외</option></select></label><textarea placeholder="사람 검수 메모"></textarea></article>')
 parts.append("""<script>
const prefix='springboot-api-crosscheck-REV:';
for(const a of document.querySelectorAll('article')) {let s=a.querySelector('select'),t=a.querySelector('textarea'),v={};try{v=JSON.parse(localStorage.getItem(prefix+a.dataset.key)||'{}');}catch(e){}s.value=v.verdict||'';t.value=v.note||'';const f=()=>{try{localStorage.setItem(prefix+a.dataset.key,JSON.stringify({verdict:s.value,note:t.value}));}catch(e){}};s.onchange=f;t.oninput=f;}
function save(){const rows=[...document.querySelectorAll('article')].map(a=>({item:a.dataset.key,verdict:a.querySelector('select').value||null,note:a.querySelector('textarea').value}));const b=new Blob([JSON.stringify(rows,null,2)],{type:'application/json'}),u=URL.createObjectURL(b),a=document.createElement('a');a.href=u;a.download='springboot_api_crosscheck_human_verdicts.json';a.click();URL.revokeObjectURL(u);}
</script></html>""".replace('REV',revision))
 (OUT/'human_review.html').write_text('\n'.join(parts))

def analyze():
 with patch.object(fix.prior,'OUT',OUT):fix.prior.guard_reports()
 old=fix.original();data={p.stem:json.loads(p.read_text())for p in sorted(fix.DATA.glob('*.json'))};docs=fix.review.audit.load_docs()
 changes=json.loads((OUT/'changes.json').read_text());changed={i:c for c in changes for i in c['issue_ids']}
 original=readcsv(OUT/'inputs/claude/claude_api_issue_register.csv')
 gpt={r['issue_id']:r for r in readcsv(OUT/'inputs/gpt/claude_69_reverification.csv')}
 extras=readcsv(OUT/'inputs/gpt/additional_findings.csv')
 assert len(original)==69 and len(gpt)==69 and len(extras)==5
 remaining={'CL-011','CL-022','CL-023','CL-028','CL-029','CL-030','CL-040','CL-054'}
 nochange={'CL-015','CL-016','CL-036','CL-059','CL-061'}
 why={
 'CL-002':'port 속성명과 우선순위를 독립 doc fact로 분리. 두 원문의 인용을 각각 해당 사실에 연결.',
 'CL-005':'속성 enablement와 media/title 예시를 분리했다. 남은 3슬롯에서 media와 title 각각의 부분 점수까지 분리할 수 없어 이 부분은 사람 판단.',
 'CL-008':'group 멤버와 활성화 결과를 독립 fact로 분리. 원문은 두 문장을 모두 직접 제공한다.',
 'CL-024':'3 asks를 유지하고 마지막 fact에 실제 변경된 optional directory 전체 인자를 채점. 변경 경로의 origin은 user로 표시; setup 아님. 문서 기반 mechanism과 결합된 applied setting임을 출처별 분석의 제한으로 명시.',
 'CL-031':'T0는 특정 hook을 강제하지 않아 자동 Converter/Formatter bean 등록 대안을 문서 두 문장으로 인정. T13은 명시적으로 configurer method를 물으므로 그 턴에 대안을 복사하지 않음.',
 'CL-034':'jar 패키징 회상을 user non-setup으로 분리하고 war/jar 동작 및 servlet 동작은 doc fact로 보존. 전체 user 비율 규칙 재검증.',
 'CL-035':'activation 속성명과 profile-specific 문서 제한을 별도 fact로 분리.',
 'CL-037':'customizer mechanism과 예시 port 5432를 별도로 채점. mechanism 설명 문장과 기존 코드 인용을 직접 대조.',
 'CL-039':'max-rows 속성과 예시 500을 별도로 채점. 속성 근거는 전체 YAML parent-to-leaf 블록으로 보강.',
 'CL-042':'원래 marker가 실제 등장한 T1을 direct depends_on에 추가하고 그 사용자 발화를 인용. T10 의존 유지, recall_distance를 기존 fill_derived로 재계산.',
 'CL-044':'group 활성화 속성명과 선언 위치 제약을 독립 doc fact로 분리.',
 'CL-053':'원래 질문에 없던 SameSite 기술 단서를 standalone_question에서 제거. 원래 질문·정답·fact·entity를 변경하지 않음.',
 'CL-055':'JSON 비교 코드(annotation/tester/assertion)와 fixture 위치를 별도 doc fact로 채점.',
 'CL-056':'spring.gson.* namespace와 GsonBuilderCustomizer를 각각 독립 채점.',
 'CL-060':'routing @RequestMapping과 rendering @RestController를 독립 채점. 원래 질문의 remind 표현은 별도 premise 검토 대상으로 남김.',
 'CL-062':'질문의 setting to put there는 T1의 외부 설정을 지시한다. max-rows doc fact를 추가하고 기존 config-files 인용을 그 fact에 이동. 사용자 643 setup에 무관한 문서 인용을 붙이지 않으며 T0 JDBC/T1 외부 설정 의존을 그대로 유지.',
 'EX-002':'동일 path version mapping과 header/default 두 설정 속성을 세 개 doc fact로 독립 채점. 값은 이미 현재 질문에 주어지므로 setup 재진술 슬롯을 doc 슬롯으로 전환. setup -1, fact +1; 설정명을 임의 결합하지 않음.',
 'CL-015':'질문은 formatter-registration hook을 명시한다. addFormatters 대신 일반 bean 등록은 hook 질문에 대한 대체 정답이 아님. 별개의 T0 대안을 기계적으로 복사하지 않음.',
 'CL-016':'현재 F1은 spring.mvc.format.date 속성명만 채점하고 임의 pattern 문법을 추가 fact로 채점하지 않는다. 인용의 format namespace 및 DateTimeFormatter 표를 대조; 현재 범위 유지.',
 'CL-036':'단일 constructor 예제에 @Autowired가 없고 다중 constructor 선택 설명이 있다. 예제+대조 추론으로 기존 답변의 의미를 지지하므로 수정 불필요. 직접 선언문만 허용하는 강화 정책은 별도 연구 설계 판단.',
 'CL-059':'package declaration 제거는 default package와 같은 상태를 지칭하는 맥락 확장이다. SQ는 왜 모든 jar classes를 스캔하는지라는 정답 이유를 주지 않는다. ChatGPT 반박을 원문과 대조하여 누출로 확정하지 않음.',
 'CL-061':'JdbcTemplate 자동 구성과 단일 constructor 주입 예제가 실제 문서에 있다. 동일한 주입 예제 안의 설명으로 읽을 수 있어 현재 사실 유지. 예제/대조 추론이라는 한계는 사람 검수에 표시.',
 'EX-001':'header 값을 재진술한 setup 슬롯을 header 속성 doc fact로 교체하고, 기존 fallback 회상을 그 값이 적용된 default assignment로 명시. header/default/resolver는 별도 3 fact이며 서로 다른 설정 속성을 합치지 않음. fallback은 사용자 값+문서 문법의 단일 applied setting으로 user non-setup; 출처 분석 한계는 표시.',
 'EX-003':'현재 질문에 이미 주어진 prefix setup 재진술 슬롯을 @ConfigurationProperties 문서 지식 채점으로 교체. 기존 record 등록/constructor와 null-security 사실은 그대로 유지. 질문 목표를 삭제하거나 서로 다른 속성을 합치지 않으며 보조 setup 분모만 1 감소.',
 'EX-004':'14 T18 user recall fact가 import 문법 doc 지식과 결합. setup이 아니므로 main에서 제외되지는 않지만 출처별 분석/부분점수 문제는 남음; 3슬롯에서 임의 결합/목표 삭제하지 않음.',
 'EX-005':'19 T13 user recall fact에 profile 활성화 문법이 결합. main 채점 제외는 아니나 doc/user 구분과 부분 채점 설계 판단이 필요.',
 }
 for i in ['CL-011','CL-028','CL-029','CL-030']:
  why[i]='YAML parent-to-leaf 경로는 설정 의미를 지지하나 고정 OpenWiki에는 full dotted entity가 연속 문자열로 없다. 핵심 entity 삭제·leaf 축약·위키/검증기 변경은 하지 않음. 문자열 규칙 미충족 상태로 보존.'
 for i in ['CL-022','CL-023']:
  why[i]='server.port 근거 페이지가 T15에 처음 첨부되어 해당 시점에 접근 불가. T0 이미 2페이지/각3분할 첨부 커버리지 제약 때문에 단순 이동은 다른 규칙을 깨뜨림. 기존 api_corrections/rejected_scope_candidate.json의 실패도 재확인. 주제/첨부/턴 설계 승인 필요.'
 why['CL-040']='T2가 이미 repository 소제목을 인용해 T7의 다른 메서드라도 같은 소제목이다. 다른 내용 인용으로 현재 답을 지지할 수 없으며 turn_type/주제/배치를 바꿀 승인 필요.'
 why['CL-054']='T15의 Jackson 2 모듈/mapper는 해당 절에 있지만 lifecycle(4.x 제거/이행 지원)은 T0가 사용한 머리말에만 있다. lifecycle 사실 삭제는 목표 축소이므로 하지 않음.'
 for i in ['CL-012','CL-047','CL-067']:
  why[i]='생성 프롬프트는 다른 ##를 요구하지만 기존 section_of는 ##/###를 구분한다. 고정 검증기 통과와 프롬프트 ## 위반 가능성을 별도로 보고; 규칙·질문을 변경하지 않음. strict_h2_cases.json 참조.'
 why['CL-068']='4 YAML occurrence(CL-011/028/029/030)의 공통 정책 항목. occurrence 수에 다시 더하지 않는다. 문서 사실의 의미와 literal entity 검증의 차이를 분리.'
 for i in ['CL-003','CL-019','CL-051','CL-057']:
  why[i]='이전 값이 negation/confusable 대비와 entities에 남는다. key_entity를 삭제하면 overlap 분모/목표가 변하므로 자동 삭제하지 않음. stale 상태값과 대비 식별자를 구분하는 사람 판단 필요.'
 for i in ['CL-006','CL-020','CL-049','CL-052','CL-064']:
  why[i]='이전 Q/A에 말로 합의된 사실과 당시 첨부 원문에만 있던 예시가 섞인다. 답의 원문 사실은 존재하지만 recall 전제/측정 정의를 확정해야 하므로 질문을 조용히 바꾸지 않음.'
 for i in ['CL-025','CL-038','CL-045','CL-058']:
  why[i]='이미 3 fact 슬롯을 사용한다. 독립 부분 점수를 더 주려면 setup/다른 목표를 제거하거나 서로 다른 요구를 합쳐야 한다. 목표 보존을 우선해 구체적인 원래 asks/facts를 사람 판단 자료에 남김.'
 for i in ['CL-013','CL-014']:
  why[i]='질문에 주어진 값의 setup 재진술로 main에서는 제외되지만 해당 값을 다시 묻지 않는 보조 setup_accuracy의 적합성 판단이 필요. 기존 setup 규칙이 재질문을 필수로 명시하지 않아 자동 삭제하지 않음.'
 why['CL-048']='alias 선언과 HttpMessageConverter의 기능을 구분한 추론은 기술적으로 타당할 수 있으나 원문이 alias만으로 converter를 제공하지 않는다고 직접 부정하지 않는다. 현재 질문/답을 축소하지 않고 semantic sufficiency 사람 검수로 남김.'
 why['CL-041']='transaction isolation은 rollback 격리와 DB isolation level로 다르게 읽힐 수 있다. 기대 답은 rollback이나 질문을 재정의해야 하므로 승인 전 보존.'
 why['CL-010']='반복 recall이 같은 사용자 사실을 여러 번 가중한다. 이는 문서 오류가 아닌 반복 측정 설계 문제이며 다른 사실로 교체하면 난이도/목표가 변한다.'
 for i in ['CL-017','CL-018','CL-065']:why[i]='generic entity의 overlap 분모 기여를 어떻게 해석할지 연구 설계 판단. core entity 삭제로 검증 통과율/분모를 바꾸지 않음.'
 why['CL-066']='예시·설정 사실의 재노출/반복 측정은 독립성 및 가중치 문제. 데이터 삭제/재질문은 현재 범위를 벗어나므로 사실 계보를 사람이 검토.'
 why['CL-069']='임의 사용자 값 기억은 기술 일반화와 별개의 의도된 메모리 하위 과제일 수 있다. 별도 지표/ablation 설계를 승인받아야 하며 자동 삭제하지 않음.'
 # All remaining one_topic rows are protocol interpretation, not fabricated facts.
 for r in original:
  why.setdefault(r['issue_id'],'동시에 제시된 질문들이 하나의 구현 작업에 속하는지와 한 턴 한 주제 기준의 강도를 사람이 결정해야 함. 현재 질문/정답/asks 및 각 문서의 실제 인용을 보존; 분할/질문 삭제로 382턴이나 목표를 바꾸지 않음.')
 prior_cases=json.loads((OUT.parent/'api_corrections/grounding_cases.json').read_text())
 prior_sem=json.loads((OUT.parent/'api_corrections/semantic_findings.json').read_text())
 old_codex=json.loads((OUT.parent/'crosscheck_fixes/issue_resolutions.json').read_text())
 rows=[]
 for raw in original+extras:
  iid=raw.get('issue_id')or raw['finding_id'];sid=raw['scenario_id'];k=int(raw['turn'])if raw['turn']else None
  status='미해결'if iid in remaining else '확인 결과 수정 불필요'if iid in nochange else '수정 완료'if iid in changed and iid!='CL-005' else'사람 판단 필요'
  b=old[sid]['turns'][k]if sid in old else None;a=data[sid]['turns'][k]if sid in data else None
  refs=[]
  if a:
   for e in a['evidence']+a['alt_evidence']:
    refs.append({**e,**({'location':exact_location(docs,e['page'],e['quote']),'section':fix.prior.section_of(docs.get(e['page']).text,e['quote']),'document_sha256':docs.get(e['page']).sha256}if 'page'in e else{'actual_user_question':data[sid]['turns'][e['user_turn']]['question']})})
  legacy=[x['issue_id']for x in prior_cases if iid in remaining and x['scenario_id']==sid and x['turn']==k and x['status']!='수정 완료']
  sem=[j for j,x in enumerate(prior_sem)if x['scenario_id']==sid and x['turn']==k]
  rows.append({'issue_id':iid,'status':status,'scenario_id':sid,'turn':k,'priority':raw.get('severity',raw.get('priority')),'source_issue':raw,'gpt_reverification':gpt.get(iid),'reason':why[iid],'before':b,'after':a,'data_changed':b!=a,'applied_fix':iid in changed,'evidence_source_locations':refs,'legacy_grounding_ids':legacy,'prior_api_semantic_rows':sem,'prior_api_issue_status':'known grounding occurrence'if legacy else 'previously noted API semantic defect'if iid in {'CL-005','CL-006','CL-024','CL-041','CL-062','EX-001','EX-003','EX-004','EX-005'} else 'newly registered issue or policy; same-turn links do not prove same defect','related_policy_ids':['CL-068']if iid in {'CL-011','CL-028','CL-029','CL-030'}else['CL-067']if iid in {'CL-012','CL-047','CL-040','CL-054'}else[],'human_verdict':None})
 assert len(rows)==len({r['issue_id']for r in rows})==74
 fix.save('issue_resolutions.json',rows)
 with (OUT/'issue_resolutions.csv').open('w',newline='')as f:
  keys=['issue_id','scenario_id','turn','priority','status','applied_fix','data_changed','legacy_grounding_ids','reason','before','after']
  writer=csv.DictWriter(f,fieldnames=keys,lineterminator="\n");writer.writeheader()
  for row in rows:writer.writerow({k:json.dumps(row[k],ensure_ascii=False)if isinstance(row[k],(list,dict))else row[k] for k in keys})
 # Notes include unresolved/policy items; all human controls remain empty.
 notes=[{'scenario_id':r['scenario_id'],'turn':r['turn'],'finding':r['issue_id']+': '+r['reason'],'action':r['status']+'; human review pending','human_verdict':None}for r in rows if r['scenario_id']in data]
 fix.save('technical_review_notes.json',notes)
 with patch.object(fix.review,'OUT',OUT):fix.review.write()
 revision=json.loads((OUT/'baseline.json').read_text())['revision']
 review_rows=json.loads((OUT/'human_review.json').read_text())
 for row in review_rows:
  for e in row['evidence']:
   if 'page'not in e:continue
   e['location']=exact_location(docs,e['page'],e['quote'])
   if e['location']:
    lines=docs.get(e['page']).text.splitlines();k=e['location']['line']-1
    e['context']='\n'.join(lines[max(0,k-2):k+len(e['quote'].splitlines())+3])
 fix.save('human_review.json',review_rows);render_review(review_rows,revision)
 # Separate, read-only strict ## diagnostic. Keep original ##/### validator intact.
 def h2(page,q):
  loc=exact_location(docs,page,q)
  if not loc:return None
  last='(머리말)'
  for line in docs.get(page).text.splitlines()[:loc['line']]:
   if re.match(r'^##\s+',line):last=line[3:].strip()
  return last
 strict=[];leaks=[];facts=[]
 for sid,s in data.items():
  for t in s['turns']:
   if t['turn_type']=='same_doc_new_topic':
    collision=[]
    for e in t['evidence']:
     if 'page'not in e:continue
     section=h2(e['page'],e['quote'])
     previous=[{'turn':u['turn'],'quote':p['quote']}for u in s['turns'][t['source_turn']:t['turn']]for p in u['evidence']if p.get('page')==e['page'] and h2(e['page'],p['quote'])==section]
     if previous:collision.append({'page':e['page'],'section_h2':section,'current_quote':e['quote'],'previous':previous})
    strict.append({'scenario_id':sid,'turn':t['turn'],'source_turn':t['source_turn'],'collisions':collision,'human_verdict':None})
   rx=r'@[A-Z]\w*|\b(?:[A-Za-z_]\w*\.)+[\w-]+|\b[a-z]+[A-Z]\w*|\b[A-Z][a-z]+(?:[A-Z]\w*)+'
   added=sorted({v.rstrip('.')for v in re.findall(rx,t['standalone_question'])if v.rstrip('.')not in t['question']and v.rstrip('.')in t['answer']})
   leaks.append({'scenario_id':sid,'turn':t['turn'],'question':t['question'],'standalone_question':t['standalone_question'],'answer':t['answer'],'added_answer_symbols':added,'entity_leaks':fix.review.leak_entities(t),'human_verdict':None})
   for i,(fact,m)in enumerate(zip(t['key_facts'],t['fact_meta'])):
    evs=[e for e in t['evidence']if e['fact_idx']==i];dr=[e for e in evs if'page'in e];ur=[e for e in evs if'user_turn'in e]
    facts.append({'scenario_id':sid,'turn':t['turn'],'fact_idx':i,'question':t['question'],'answer':t['answer'],'fact':fact,'meta':m,'evidence':evs,'has_doc_evidence':bool(dr),'has_user_evidence':bool(ur),'mixed_source_evidence':bool(dr and ur),'setup_current_user_quote':any(e['user_turn']==t['turn']for e in ur),'quotes_all_found':all(exact_location(docs,e['page'],e['quote'])for e in dr),'semantic_entailment_human_verdict':None})
 fix.save('strict_h2_cases.json',strict);fix.save('standalone_recheck.json',leaks);fix.save('fact_review_all.json',facts)
 artifacts=json.loads((OUT.parent/'api_regeneration/run_artifacts_manifest.json').read_text())
 artifact_mismatches=[r['path']for r in artifacts if hashlib.sha256((ROOT/r['path']).read_bytes()).hexdigest()!=r['sha256']]
 protected_prefixes=['data/evalsets/springboot-multiturn-v2/','data/openwiki/','data/evalsets/multiturn','results/','docs/experiments/springboot_multiturn_v2/codex/','docs/experiments/springboot_multiturn_v2/crosscheck_fixes/','docs/experiments/springboot_multiturn_v2/api_corrections/','docs/experiments/springboot_multiturn_v2/api_regeneration/','docs/experiments/springboot_multiturn_v2/generation_audit/','src/']
 protected=[p for p in subprocess.check_output(['git','ls-tree','-r','--name-only',fix.BASE],cwd=ROOT,text=True).splitlines()if any(p.startswith(x)for x in protected_prefixes)]
 mismatches=[]
 for name in protected:
  before=subprocess.check_output(['git','show',f'{fix.BASE}:{name}'],cwd=ROOT)
  if (ROOT/name).read_bytes()!=before:mismatches.append(name)
 fix.save('preservation.json',{'baseline':fix.BASE,'api_calls':0,'raw_artifacts_checked':len(artifacts),'raw_artifact_mismatches':artifact_mismatches,'protected_files_checked':len(protected),'protected_file_mismatches':mismatches,'old_codex_issues_read':len(old_codex),'old_codex_verdicts_copied':False,'api_grounding_duplicates_merged':8,'source_items':74,'legacy_grounding_items_added_to_total':0,'policy_parent_rows_are_not_extra_occurrences':True})
 assert not artifact_mismatches and not mismatches
 report=json.loads((OUT/'validation.json').read_text())
 fix.save('summary.json',{'issues':len(rows),'status_counts':dict(collections.Counter(r['status']for r in rows)),'changed_turns':len(changes),'partially_fixed_issue_ids':[r['issue_id']for r in rows if r['applied_fix']and r['status']!='수정 완료'],'all_draft':all(s['status']=='draft'for s in data.values()),'schema_errors':report['schema_error_count'],'grounding_errors':report['grounding_error_count'],'facts':len(facts),'setup':sum('setup'in r['meta']['tags']for r in facts),'strict_h2_collision_turns':[[x['scenario_id'],x['turn']]for x in strict if x['collisions']],'standalone_suspect_turns':[[x['scenario_id'],x['turn']]for x in leaks if x['added_answer_symbols']or x['entity_leaks']],'mixed_source_fact_count':sum(r['mixed_source_evidence']for r in facts),'bad_setup_without_current_user_quote':sum('setup'in r['meta']['tags']and not r['setup_current_user_quote']for r in facts),'doc_fact_without_page':sum(r['meta']['source']=='doc'and not r['has_doc_evidence']for r in facts),'user_fact_without_user_quote':sum(r['meta']['source']=='user'and not r['has_user_evidence']for r in facts),'nonverbatim_doc_fact_count':sum(not r['quotes_all_found']for r in facts),'human_review_complete':False})
 print((OUT/'summary.json').read_text())

if __name__=='__main__':analyze()
