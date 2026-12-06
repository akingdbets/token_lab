"""Network-free structural overflow sweep; embeddings/summary are deterministic doubles.
Run: PYTHONPATH=src python -m multiturn.overflow_offline --output PATH
"""
import argparse
import itertools
import json
import socket
from contextlib import contextmanager
from pathlib import Path
from unittest.mock import patch

import tiktoken
from multiturn.history_compressors import get_history_compressor
from multiturn.history_compressors.budget import history_tokens
from multiturn.history_compressors.summary import SummaryOutcome

ENC = tiktoken.get_encoding('o200k_base')

def count(text):
    return len(ENC.encode(text))

@contextmanager
def offline():
    # Fail closed even if a future compressor starts making network requests.
    with patch.object(socket.socket, 'connect', side_effect=AssertionError('network forbidden')), \
         patch.object(socket, 'create_connection', side_effect=AssertionError('network forbidden')):
        yield

class Embedder:
    def embed_many(self, texts):
        return [[1.0, 0.0] for _ in texts]

class Summary:
    max_target = None

    def summarize(self, turns, previous, target, sample_idx):
        return SummaryOutcome(text='Travel details retained.')

FAMILIES = ['window_budget', 'query_select_hybrid',
            'per_message(rule)>query_select_hybrid',
            'per_message(rule)>query_select_hybrid_keep_user',
            'per_message(rule)>summary_keep_user']

def turn(repeats, question='Which hotel?'):
    return [{'role': 'user', 'content': '<documentation>\n## Document: travel.md\n\n' +
             '**Hotel** [booking](https://example.test): cancellation before arrival. ' * repeats +
             '\n</documentation>\n\nQuestion: ' + question + '\n\nAnswer format: concise'},
            {'role': 'assistant', 'content': 'Cancel before arrival.'}]

def measure(family, ratio, repeats, turns, current_repeats, context_limit=8192, output_reserve=4096):
    history = [{'role': 'system', 'content': 'Answer using travel documents.'}]
    comp = get_history_compressor(f'{family}(r={ratio})', token_counter=count,
                                  embedder=Embedder(), summarizer=Summary(), keep_recent=1)
    state = comp.initial_state(0) if getattr(comp, 'stateful', False) else None
    # Exercise the real stateful path at every prefix, rather than only the last turn.
    for _ in range(turns):
        current = turn(repeats)[0]['content']
        result = comp.compress_history(history, current, state=state)
        state = result.state
        history += turn(repeats)
    current = turn(current_repeats)[0]['content']
    result = comp.compress_history(history, current, state=state)
    budget = result.info['history_budget']
    actual = history_tokens(result.messages[1:-1], count)
    # Explicit estimate, NOT provider usage or a verified model-specific chat template.
    prompt_estimate = sum(count(m['content']) + 4 for m in result.messages) + 3
    return dict(family=family, ratio=ratio, document_repeats=repeats, past_turns=turns,
                current_document_repeats=current_repeats, raw_history_tokens=history_tokens(history, count),
                history_budget=budget, compressed_history_tokens=actual,
                budget_excess_tokens=max(0, actual-budget), budget_exceeded=actual>budget,
                legacy_overflow=bool(result.info['overflow']),
                summary_skipped=bool(result.info.get('summary_skipped')),
                summary_target=result.info.get('summary_target_requested'),
                prompt_tokens_estimate=prompt_estimate, context_limit=context_limit,
                output_reserve=output_reserve, input_context_exceeded=prompt_estimate>context_limit,
                context_with_reserve_exceeded=prompt_estimate+output_reserve>context_limit)

def sweep():
    with offline():
        return [measure(*args) for args in itertools.product(FAMILIES, (0.25, 0.5),
                (0, 10, 100), (1, 2, 4, 8), (0, 500))]

def main():
    parser = argparse.ArgumentParser(__doc__)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    rows = sweep()
    payload = dict(tokenizer='o200k_base', context_policy='hypothetical 8192; reserve 4096; 4/message + 3 framing estimate',
                   embedding='constant deterministic double (not bge-m3 quality)',
                   summary='short deterministic double (not LLM quality)', paid_api_calls=0, rows=rows)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(payload, ensure_ascii=False, indent=2)+'\n')
    print(json.dumps({k: sum(r[k] for r in rows) for k in ['budget_exceeded', 'legacy_overflow',
         'input_context_exceeded', 'context_with_reserve_exceeded']}, sort_keys=True))
    print('cases:', len(rows))

if __name__ == '__main__':
    main()
