"""Offline per-error source analysis; original requests and validators unchanged."""
import json,sys,importlib.util,copy,subprocess,re
from pathlib import Path
root=Path(__file__).resolve().parents[1];spec=importlib.util.spec_from_file_location('fix',root/'scripts/springboot_api_corrections.py');fix=importlib.util.module_from_spec(spec);spec.loader.exec_module(fix)
fix.guard_reports()
old=fix.original();current={p.stem:json.loads(p.read_text())for p in fix.DATA.glob('*.json')};docs=fix.review.audit.load_docs()
cases=[(3,3,'dotted_yaml_identifier',False),(6,0,'document_not_yet_available',False),(6,4,'document_not_yet_available',False),(8,2,'dotted_yaml_identifier',False),(8,5,'dotted_yaml_identifier',False),(8,11,'dotted_yaml_identifier',False),(11,7,'same_section_used_by_intervening_turn',False),(12,6,'nonverbatim_markdown_escape',True),(18,15,'same_section_lifecycle_fact',False)]
from multiturn.scenario import grounding_pages
rows=[]
for i,(n,k,kind,fixed) in enumerate(cases,1):
 sid=f'sb_api_v3_{n:02}';b=old[sid];s=current[sid];bt=b['turns'][k];at=s['turns'][k]
 errors=[e for e in fix.check_grounding_v2(b,docs)if f' 턴 {k}:'in e]
 refs=[]
 for e in bt['evidence']:
  if 'page'in e:
   doc=docs.get(e['page']);refs.append({**e,'location':docs.locate(e['page'],e['quote']),'section':fix.section_of(doc.text,e['quote']),'document_sha256':doc.sha256})
 actual=[]
 if kind=='dotted_yaml_identifier':
  page=bt['evidence_pages'][0]if n==3 or(n==8 and k==5)else 'web/static-content.md'if k==2 else'web/api-versioning.md'
  if n==3:quote='spring:\n  mvc:\n    contentnegotiation:\n      favor-parameter: true\n      parameter-name: "myparam"'
  elif k==2:
   text=docs.get(page).text;start=text.index('spring:',text.index('A "fixed"'));quote=text[start:text.index('```',start)].rstrip()
  else:quote='spring:\n  mvc:\n    apiversion:\n      default: 1.0.0\n      use:\n        header: X-Version'
  actual=[{'page':page,'quote':quote,'location':docs.locate(page,quote),'interpretation':'Parent-to-leaf YAML supports the canonical dotted property. No contiguous dotted identifier exists in frozen corpus.'}]
  cause='원문 YAML 계층으로 설정명 의미는 도출 가능하나 고정 검증기는 key_entity의 문자열 존재를 요구한다. 질문/정답 지식의 결여와 다른 표현 한계다.'
  remedy='코퍼스·검증기·핵심 식별자를 유지하면 자동 통과 불가. YAML 경로를 entity로 평가하는 별도 정책 승인 또는 불필요한 extra entity 여부의 사람 판단 필요. 현재 full identifier 보존.'
  classification='표현 차이에 따른 검증기 한계; 형식 적합성은 미충족'
  if k==2:remedy+=' 이 턴의 질문/facts는 고정 전략 동작과 Webjars 의존성을 묻고 해당 설정명은 정답의 부가 설명이므로 extra entity 제거의 타당성을 사람이 결정할 수 있으나 이번에 삭제하지 않음.'
 elif kind=='document_not_yet_available':
  page='web/embedded-server-customization.md';quote='Network settings: Listen port for incoming HTTP requests (`server.port`), interface address to bind to (`server.address`), and so on.'
  actual=[{'page':page,'quote':quote,'location':docs.locate(page,quote),'attached_at':15,'available_to_target':page in grounding_pages(b,k)}]
  cause='server.port를 설명하는 문서는 T15에 처음 첨부된다. T0/T4가 접근 가능한 profiles/property-precedence 문서는 포트 속성명을 뒷받침하지 않는다. 설정명 채점 fact도 누락.'
  remedy='관련 문서를 먼저 도입해야 한다. T0는 이미 2페이지이고 T15는 new 도입 턴이라 단순 이동은 다른 근거/첨부 규칙을 깨뜨린다. 첨부/턴 배치 재설계 허용 여부 사람 판단 필요. 미래 의존/중복/3페이지 추가는 거부.'
  classification='실제 데이터셋 접근 범위 결함'
 elif kind.startswith('same_section'):
  source=bt['source_turn'];page='data/jpa-and-repositories.md'if n==11 else'configuration/json.md'
  targets={fix.section_of(docs.get(page).text,e['quote'])for e in bt['evidence']if e.get('page')==page}
  collisions=[{'turn':u['turn'],'quote':e['quote'],'section':fix.section_of(docs.get(page).text,e['quote'])}for u in b['turns'][source:k]for e in u['evidence']if e.get('page')==page and fix.section_of(docs.get(page).text,e['quote'])in targets]
  actual=[{'page':page,'target_sections':sorted(str(t)for t in targets),'earlier_collisions':collisions}]
  if n==11:
   cause='T1은 Entity Classes이지만 중간 followup T2가 이미 Spring Data JPA Repositories의 findAllByState를 인용한다. T7의 다른 repository 메서드는 같은 소제목이므로 전체 과거 소제목 재사용 금지에 걸린다.'
   remedy='T2나 T7의 주제/턴 배치를 바꾸거나 turn_type 프로토콜 재설계가 필요. 기존 Q/A와 측정 조건을 보존하는 인용 교체는 없음. 상태 유지 후 사람 판단.'
  else:
   cause='T15의 모듈/mapper는 Jackson 2 소제목에 있으나 수명주기(4.x 제거/이행 지원)는 머리말에만 있다. T0가 기본 Jackson 3 사실로 같은 머리말을 사용했다.'
   remedy='수명주기 사실을 삭제/축소하거나 T0/T15 주제를 바꾸면 평가 목적이 달라짐. Jackson 2 섹션의 deprecated 한마디로 제거 시점 전체를 대신 인용하지 않음. 사람 판단.'
  classification='실제 same_doc_new_topic 프로토콜 결함; 정답 사실 자체는 원문에 존재'
 else:
  page='testing/detecting-configuration.md';quote=next(e['quote']for e in at['evidence']if 'directive'in e['quote']);actual=[{'page':page,'quote':quote,'location':docs.locate(page,quote)}]
  cause='인용에서 원문 @SpringBootApplication`\\-annotated의 역슬래시 1자가 누락됐다. 문장 의미는 맞지만 verbatim 근거 규칙 위반.'
  remedy='원문의 literal Markdown escape를 복원했다. 질문/정답/facts/의존 관계는 동일.'
  classification='실제 비정확 인용 결함; 답변 의미는 적합'
 rows.append({'issue_id':f'G-{i:03}','scenario_id':sid,'turn':k,'type':kind,'before_errors':errors,'current_errors':[e for e in fix.check_grounding_v2(s,docs)if f' 턴 {k}:'in e],
 'before':bt,'after':at,'original_evidence_locations':refs,'actual_source':actual,'classification':classification,'cause':cause,'remedy':remedy,'status':'수정 완료'if fixed else'미해결','human_verdict':None})
fix.save('grounding_cases.json',rows)
# Show why the coupled scope fix is not silently applied.
s=copy.deepcopy(current['sb_api_v3_06']);s['turns'][0]['evidence_pages']=['configuration/profiles.md','web/embedded-server-customization.md'];s['turns'][4]['evidence_pages']=['configuration/property-precedence.md'];t=s['turns'][15];t.update(turn_type='same_doc_new_topic',evidence_pages=[],depends_on=[0],source_turn=0);fix.fill_derived(s)
for k in [0,4]:
 t=s['turns'][k];t['key_facts'].append('server.port configures the HTTP listener port.');t['fact_meta'].append({'source':'doc','tags':[],'accept_alternatives':[]});t['evidence'].append({'page':'web/embedded-server-customization.md','fact_idx':2,'quote':'Network settings: Listen port for incoming HTTP requests (`server.port`), interface address to bind to (`server.address`), and so on.'})
s['turns'][4]['evidence'].append({'user_turn':0,'fact_idx':0,'quote':'Our deployment profile is harbor-live and our HTTP port is 9473.'})
fix.save('rejected_scope_candidate.json',{'applied':False,'changed_turns':[0,4,15],'question_answer_unchanged':True,'protocol_changes':'new→same_doc_new_topic; third-coverage violation remains','schema_errors':fix.validate_scenario_v2(s),'grounding_errors':fix.check_grounding_v2(s,docs),'candidate':s})
print([(r['issue_id'],r['status'])for r in rows])
# Independent all-turn leakage screen, source/setup and grading-scope recheck.
import collections,hashlib
rx=re.compile(r'@[A-Z]\w*|\b(?:[A-Za-z_]\w*\.)+[\w-]+|\b[a-z]+[A-Z]\w*|\b[A-Z][a-z]+(?:[A-Z]\w*)+')
leaks=[]
for sid,s in sorted(current.items()):
 for t in s['turns']:
  added=sorted({m.rstrip('.')for m in rx.findall(t['standalone_question'])if m.rstrip('.')not in t['question']and m.rstrip('.')in t['answer']})
  leaks.append({'scenario_id':sid,'turn':t['turn'],'question':t['question'],'standalone_question':t['standalone_question'],
   'added_answer_symbols':added,'existing_entity_leaks':fix.review.leak_entities(t),'semantic_leakage_human_verdict':None})
fix.save('standalone_recheck.json',leaks)
changes=json.loads((fix.OUT/'changes.json').read_text());semantic=[]
for c in changes:
 if c['scenario_id']=='sb_api_v3_12':continue
 semantic.append({'scenario_id':c['scenario_id'],'turn':c['turn'],'status':'수정 완료','finding':' / '.join(c['reason']),
  'before':{'facts':c['before']['key_facts'],'meta':c['before']['fact_meta'],'evidence':c['before']['evidence'],'alt_evidence':c['before']['alt_evidence']},
  'after':{'facts':c['after']['key_facts'],'meta':c['after']['fact_meta'],'evidence':c['after']['evidence'],'alt_evidence':c['after']['alt_evidence']},'human_verdict':None})
pending=[(6,0,'server.port 초기 접근 범위 및 설정명 채점 누락. G-002와 결합해 검토.'),
 (6,4,'server.port 초기 접근 범위 및 설정명 채점 누락. G-003와 결합해 검토.'),
 (6,13,'수정된 디렉터리 경로 /srv/harbor-overrides/가 정답에는 있으나 fact는 일반 additional-location만 채점. profile·port·path·property 독립 채점 4개가 3슬롯과 충돌; 임의 결합하지 않음.'),
 (8,11,'새 header·이전 fallback 회상·resolver로 3슬롯 사용. 질문이 요구한 두 설정명 별도 채점까지 넣으면 한도 초과. setup 재진술을 빼도 header/default/recall fallback/resolver 4개라 설계 판단 필요.'),
 (20,2,'설정명 max-rows 누락 외에 config-files 우선순위 인용이 사용자 row cap 사실을 지지하지 않음. 이 인용을 지워 T1 depends_on을 제거하면 followup의 직전 턴 의존 규칙 위반. 새로운 무관 fact/인용으로 채우지 않고 Q/턴 배치 판단 대기.'),
 (5,3,'prefix 값을 선언하는 @ConfigurationProperties는 정답에 있으나 주 채점 fact가 registration/record/null-security에 집중. 현재 3슬롯에서 독립 annotation 채점은 범위 설계 검토 필요.'),
 (11,0,'질문의 transaction isolation between test methods는 참고 정답의 테스트 종료 rollback 의미로 읽힐 수 있으나 DB isolation level로 오해 가능. 질문 의미를 자동 변경하지 않음.'),
 (14,18,'source=user 회상 fact에 import 설정 지식이 결합됨. setup이 아니어서 주 정확도에서 제외되지는 않고 doc/user 근거가 모두 있음. 출처별 분석과 부분 점수의 연구 판단 필요.'),
 (19,13,'source=user 회상 fact에 profile activation 설정 지식이 결합됨. setup이 아니며 실제 문서·사용자 근거 모두 있음. 독립 분해는 3슬롯 제약과 연구 출처 해석 문제.'),
 (1,15,'Problem Details 설정·예시 media type·title을 한 fact로 채점. 질문 범위에는 맞지만 부분 채점 단위 수용 여부는 사람 판단.'),
 (1,17,'예제를 논의한 T10 이후 메서드명을 새로 회상하며 메서드명은 당시 첨부 문서에만 존재. 대화 Q/A 회상과 원문 유지 회상의 측정 정의를 사람이 확인.')]
for n,k,text in pending:
 sid=f'sb_api_v3_{n:02}';t=current[sid]['turns'][k]
 semantic.append({'scenario_id':sid,'turn':k,'status':'사람 판단 필요','finding':text,'question':t['question'],'answer':t['answer'],'facts':t['key_facts'],'meta':t['fact_meta'],'evidence':t['evidence'],'human_verdict':None})
fix.save('semantic_findings.json',semantic)
# Re-evaluate the 67 API-generation lexical warnings; never import Codex verdicts.
base_risks=json.loads((root/'docs/experiments/springboot_multiturn_v2/api_regeneration/validation.json').read_text())['risk_flags']
identifier_rows=[]
sensitive={(5,3),(6,0),(6,3),(6,4),(6,8),(8,11),(12,10),(18,3),(20,2)}
for r in base_risks:
 if r['kind']!='answer_identifier_absent_from_facts':continue
 sid=r['scenario_id'];k=r['turn'];t=current[sid]['turns'][k];n=int(sid[-2:]);missing=[];covered=[]
 for symbol in r['values']:
  (covered if any(re.search(r'(?<!\w)'+re.escape(symbol.rstrip('.'))+r'(?!\w)',f) for f in t['key_facts'])else missing).append(symbol)
 if not missing:status='수정 완료'if t!=old[sid]['turns'][k]else'확인 결과 수정 불필요';reason='해당 식별자의 현재 fact 포함 여부와 원문을 확인했다.'
 elif (n,k)in sensitive:status='사람 판단 필요';reason='코드 완전성/독립 채점 범위 또는 3슬롯·문서 접근 제약이 있어 자동 확대하지 않음.'
 else:status='확인 결과 수정 불필요';reason='질문이 요구한 값·동작·범위를 기존 fact가 채점한다. 참고 답변의 모든 보조 annotation/대조 속성을 별도 fact로 요구하면 질문 측정 범위를 확대한다. 남은 문자열 경고 자체는 보존하며 최종 수용은 사람 검수 대상.'
 identifier_rows.append({'scenario_id':sid,'turn':k,'original_warning':r['values'],'covered_literals_now':covered,'missing_literals_now':missing,'status':status,'reason':reason,'question':t['question'],'answer':t['answer'],'facts':t['key_facts'],'human_verdict':None})
fix.save('identifier_warning_recheck.json',identifier_rows)
# Hash-check both tracked historical artifacts and original local raw API logs.
folders=['src','data/evalsets/multiturn-v2','data/evalsets/springboot-multiturn-v2','data/openwiki/springboot-en','docs/review',
 'docs/experiments/springboot_multiturn_v2/api_regeneration','docs/experiments/springboot_multiturn_v2/generation_audit',
 'docs/experiments/springboot_multiturn_v2/crosscheck_fixes','docs/experiments/springboot_multiturn_v2/final_review']
protected=subprocess.check_output(['git','ls-tree','-r','--name-only',fix.BASE,*folders],cwd=root,text=True).splitlines()
tracked_bad=[p for p in protected if (root/p).read_bytes()!=subprocess.check_output(['git','show',f'{fix.BASE}:{p}'],cwd=root)]
manifest=json.loads((root/'docs/experiments/springboot_multiturn_v2/api_regeneration/run_artifacts_manifest.json').read_text())
raw_bad=[r['path']for r in manifest if not(root/r['path']).exists()or hashlib.sha256((root/r['path']).read_bytes()).hexdigest()!=r['sha256']]
fix.save('preservation.json',{'baseline':fix.BASE,'protected_tracked_files':len(protected),'changed_protected_files':tracked_bad,'raw_api_artifacts':len(manifest),'missing_or_changed_raw_files':raw_bad,
 'generation_metadata_preserved':all(s['generation']==old[sid]['generation']for sid,s in current.items()),'api_calls_this_stage':0})
if tracked_bad or raw_bad:raise SystemExit('Historical artifact integrity failure')
print('Standalone cases:',len(leaks),'identifier warnings rechecked:',len(identifier_rows),'raw artifacts:',len(manifest))

fix.save('technical_review_notes.json',[{'scenario_id':r['scenario_id'],'turn':r['turn'],'finding':r['finding'],'action':'사람의 수정/수용/제외 판단 대기. 현재 Q/A 자동 변경 금지.','human_verdict':None}for r in semantic if r['status']=='사람 판단 필요'])
