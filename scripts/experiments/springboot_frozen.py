"""Frozen Spring Boot run launcher; reuses main replay without algorithm changes."""
import os
from pathlib import Path
import sys
import tempfile
ROOT = Path(__file__).resolve().parents[2]
os.chdir(ROOT)
sys.path.insert(0, str(ROOT / 'src'))
os.environ.setdefault('TIKTOKEN_CACHE_DIR', str(Path(tempfile.gettempdir()) / 'tokenlab-tiktoken'))
os.environ['OPENWIKI_DIR'] = str(ROOT / 'data/openwiki/springboot-en')
os.environ['TOKENIZER'] = 'tiktoken:o200k_base'
os.environ['ANSWER_MODEL'] = 'gpt-6-luna'
os.environ['JUDGE_MODEL'] = 'deepseek-flash'
os.environ['JUDGE_MODE'] = 'per_fact'
os.environ['EMBED_MODEL'] = 'bge-m3'
os.environ['EMBED_CTX'] = '8192'
os.environ['LLM_SEED'] = '42'
from multiturn.replay import main
ARGS = ['--scenarios', 'data/evalsets/springboot-multiturn-v2-api', '--model', 'gpt-6-luna',
 '--compressors', 'none,window_budget(r=0.5),query_select_hybrid(r=0.25),query_select_hybrid(r=0.5),per_message(rule)>query_select_hybrid(r=0.25),per_message(rule)>query_select_hybrid(r=0.5),per_message(rule)>query_select_hybrid_keep_user(r=0.25),per_message(rule)>query_select_hybrid_keep_user(r=0.5),per_message(rule)>summary_keep_user(r=0.25),per_message(rule)>summary_keep_user(r=0.5)',
 '--samples', '2', '--reference-sample', '0', '--reasoning-effort', 'server_default',
 '--temperature', 'server_default', '--max-completion-tokens', '4096', '--summary-model', 'gpt-6-luna',
 '--summary-reasoning-effort', 'server_default', '--summary-max-tokens', '16384',
 '--keep-recent', '1', '--hybrid-bm25-weight', '0.5', '--cost-mode', 'none',
 '--concurrency', '10', '--boot', '10000', '--prompt', 'v2_springboot', '--judge-mode', 'per_fact']
if __name__ == '__main__':
 main(ARGS + sys.argv[1:])
