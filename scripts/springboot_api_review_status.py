"""Read user-attested review status without manufacturing human judgments.

Only explicit, dataset-bound user evidence can produce completion. A stale or
incomplete confirmation raises before callers write outputs; it never silently
downgrades an existing completed review. Dataset final approval is separate.
"""
from __future__ import annotations
import hashlib,json
from datetime import date
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
FINAL=Path('docs/experiments/springboot_multiturn_v2/finalization')
DATA=Path('data/evalsets/springboot-multiturn-v2-api')
CONFIRMATION=FINAL/'human_review_confirmation.json'
VERDICTS=FINAL/'human_review_verdicts.json'
FLAGS=('human_review_performed','human_review_complete','team_human_review_requirement_met')

def load_review_status(root=ROOT):
 root=Path(root);path=root/CONFIRMATION
 if not path.exists():
  status_path=root/FINAL/'human_review_status.json'
  previous=json.loads(status_path.read_text())if status_path.exists()else{}
  if any(previous.get(k)is True for k in FLAGS):
   raise ValueError('Completed human review requires its user confirmation record')
  return {**previous,**{k:False for k in FLAGS},'dataset_status':'draft','decision':previous.get('decision','Human review not confirmed; no AI approval inferred.')}
 evidence=json.loads(path.read_text())
 if evidence.get('reviewer_type')!='human_user'or evidence.get('evidence_type')!='user_direct_confirmation'or evidence.get('result')!='all_OK'or not evidence.get('user_confirmation_quote'):
  raise ValueError('Human review requires explicit user-originated all-OK confirmation')
 date.fromisoformat(evidence['review_date'])
 if evidence.get('review_timezone')!='Asia/Seoul':raise ValueError('Review timezone must explicitly identify KST')
 files=sorted((root/DATA).glob('*.json'))
 actual={p.name:hashlib.sha256(p.read_bytes()).hexdigest()for p in files}
 if not files or actual!=evidence.get('dataset_sha256'):
  raise ValueError('Human confirmation does not match the current dataset bytes')
 turns={};facts=setup=0
 for p in files:
  s=json.loads(p.read_text())
  for t in s['turns']:
   key=(s['scenario_id'],t['turn'])
   if key in turns:raise ValueError('Duplicate review target')
   turns[key]=t;facts+=len(t['key_facts']);setup+=sum('setup'in m['tags']for m in t['fact_meta'])
 counts={'scenarios':len(files),'turns':len(turns),'facts':facts,'setup':setup}
 if evidence.get('coverage')!=counts:raise ValueError('User confirmation coverage mismatch')
 rows=json.loads((root/VERDICTS).read_text());seen=set()
 for row in rows:
  key=(row['scenario_id'],row['turn'])
  if key in seen or key not in turns:raise ValueError('Duplicate or unknown user verdict target')
  if row.get('verdict')!='OK'or row.get('verdict_source')!='user_direct_confirmation'or row.get('reviewer_type')!='human_user'or row.get('review_date')!=evidence['review_date']or row.get('evidence')!=CONFIRMATION.as_posix():
   raise ValueError('Verdict must transcribe the same user confirmation')
  seen.add(key)
 if seen!=set(turns):raise ValueError('User verdict coverage incomplete')
 return {'claude_independent_review':True,'chatgpt_independent_crosscheck':True,'codex_corrections_and_automatic_checks':True,**{k:True for k in FLAGS},'review_result':'all_OK','review_date':evidence['review_date'],'review_timezone':evidence['review_timezone'],'review_date_label':evidence['review_date']+' (KST)','reviewer_type':'human_user','review_evidence_type':'user_direct_confirmation','review_evidence':CONFIRMATION.as_posix(),'review_verdicts':VERDICTS.as_posix(),'user_confirmed_OK_turn_count':len(rows),'ai_originated_verdict_count':0,'recorded_by':'Codex, transcription of user confirmation only; not the human reviewer','decision':'User confirmed direct full-dataset review and OK for every item. Completion is based on that statement, not AI review.','dataset_status':'draft','dataset_final_approval_granted':False,'candidate_designation':'API final candidate; user-confirmed human review complete; separate dataset final approval not granted'}

def review_metadata(status):
 return {k:status[k]for k in (*FLAGS,'review_result','review_date','review_timezone','reviewer_type','review_evidence_type','review_evidence')if k in status}

def review_text(status):
 if status['human_review_complete']:
  return f"사용자가 {status['review_date']} (KST) 데이터셋 전체를 직접 확인하고 모든 항목을 OK로 판정했음을 확인했다. 이 사용자 직접 확인을 근거로 사람 검수 완료 및 팀의 사람 검수 요구사항 충족을 기록한다. Codex는 확인 내용을 전사했으며 사람 검수자가 아니다."
 return '사람 검수 미완료. AI 검토는 사람 승인으로 처리하지 않는다.'
