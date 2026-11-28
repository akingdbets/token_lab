"""Prepare existing v2 review tools without API calls or rewriting drafts."""
import os,sys,json,csv
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
os.environ['OPENWIKI_DIR']=str(ROOT/'data/openwiki/springboot-en');os.environ['TOKENIZER']='tiktoken:o200k_base';sys.path.insert(0,str(ROOT/'src'))
from corpus import load_corpus
from multiturn.review_targets import mark
from multiturn.review_sheet import rows_for,errors_by_turn,COLUMNS,TEMPLATE
paths=sorted((ROOT/'data/evalsets/springboot-multiturn-v2').glob('*.json'))
if len(paths)!=20:raise SystemExit('Review preparation requires all 20 actual generated drafts')
scenarios=[json.loads(p.read_text()) for p in paths];counts=mark(scenarios);corpus=load_corpus();rows=[];whole={}
for s in scenarios:
 by,w=errors_by_turn(s,corpus);rows+=rows_for(s,by);whole[s['scenario_id']]=w
name='springboot_multiturn_v2_codex_review';out=ROOT/'docs/review'
if (out/(name+'.csv')).exists() or (out/(name+'.html')).exists():raise SystemExit('Existing review work preserved; choose a new output name')
with (out/(name+'.csv')).open('x',encoding='utf-8-sig',newline='') as f:
 writer=csv.DictWriter(f,fieldnames=COLUMNS,lineterminator="\n");writer.writeheader();writer.writerows(rows)
page=TEMPLATE.replace('__ROWS__',json.dumps(rows,ensure_ascii=False).replace('</','<\\/')).replace('__COLS__',json.dumps(COLUMNS)).replace('__WHOLE__',json.dumps(whole,ensure_ascii=False)).replace('__NAME__',json.dumps(name))
(out/(name+'.html')).write_text(page)
(ROOT/'docs/experiments/springboot_multiturn_v2/codex/review_counts.json').write_text(json.dumps(counts,ensure_ascii=False,indent=2)+'\n')
print('Review rows:',len(rows),'marked targets:',sum(x['targets'] for x in counts.values()),'; closed-book not run')
