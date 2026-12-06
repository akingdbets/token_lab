"""Offline analysis of the complete immutable Wikivoyage formal matrix."""
from __future__ import annotations
import argparse,gzip,json
from pathlib import Path
from statistics import mean
import wikivoyage_experiment as experiment
from wikivoyage import read_json,write_json,digest
ROOT=Path(__file__).resolve().parents[1]

def audit_rows(rows):
    expected={(s['scenario_id'],t['turn'],c,n) for f in sorted(experiment.DATA.glob('*.json'))
        for s in [read_json(f)] for t in s['turns'] for c in experiment.frozen_config().compressors for n in range(2)}
    keys=[(r['scenario_id'],r['turn'],r['compressor'],r['sample_idx']) for r in rows]
    report=dict(rows=len(rows),unique=len(set(keys)),duplicates=len(keys)-len(set(keys)),
        expected=len(expected),missing=len(expected-set(keys)),unexpected=len(set(keys)-expected),
        judge_failed=sum(bool(r.get('judge_failed')) for r in rows),
        missing_accuracy=sum(r.get('answer_accuracy') is None for r in rows),
        summary_failed=sum(bool(r.get('summary_failed')) for r in rows))
    if any(report[k] for k in ('duplicates','missing','unexpected','judge_failed','missing_accuracy')):
        raise ValueError('incomplete or invalid formal matrix: '+str(report))
    return report

def token_total(rows):
    return sum(sum(r.get(k) or 0 for k in ('prompt_tokens','completion_tokens',
        'compress_llm_prompt_tokens','compress_llm_completion_tokens')) for r in rows)

def reduction(base,value):return 100*(1-value/base) if base else None

def build(rows,summary):
    audit=audit_rows(rows)
    if summary['n_trials']!=len(rows):raise ValueError('summary trial count mismatch')
    cfg=summary['config']['replay']
    for k,v in dict(model='gpt-6-luna',samples=2,reference_sample=0,keep_recent=1,
        temperature='server_default',reasoning_effort='server_default',margin=.1,boot=10000,seed=42).items():
        if cfg[k]!=v:raise ValueError('unfrozen summary setting: '+k)
    baseline=[r for r in rows if r['compressor']=='none'];base_acc=mean(r['answer_accuracy'] for r in baseline)
    base_input=sum(r['prompt_tokens'] for r in baseline);base_total=token_total(baseline)
    metrics={}
    for label,comp in zip(experiment.CONDITIONS,experiment.frozen_config().compressors):
        group=[r for r in rows if r['compressor']==comp];acc=mean(r['answer_accuracy'] for r in group)
        budget_rows=[r for r in group if r.get('history_budget_effective') is not None]
        excess=[r['history_tokens_compressed']-r['history_budget_effective'] for r in budget_rows
            if r['history_tokens_compressed']>r['history_budget_effective']]
        block=None if comp=='none' else summary['compressors'][comp]['all']
        if block and abs(block['accuracy']['compressed']-acc)>.000051:raise ValueError('summary accuracy mismatch')
        data=dict(compressor=comp,trials=len(group),accuracy=acc,retention_pct=100*acc/base_acc,
            input_tokens=sum(r['prompt_tokens'] for r in group),total_tokens=token_total(group),
            input_reduction_pct=0 if comp=='none' else block['input_reduction_pct'],
            total_token_reduction_pct=0 if comp=='none' else block['total_token_reduction_pct'],
            overflow_rows=sum(bool(r.get('overflow')) for r in group),
            overflow_rate=sum(bool(r.get('overflow')) for r in group)/len(group),
            measured_budget_exceeded_rows=len(excess),max_budget_excess_tokens=max(excess,default=0),
            max_prompt_tokens=max(r['prompt_tokens'] for r in group),
            input_plus_reserved_4096_over_verified_1050000=sum(r['prompt_tokens']+4096>1050000 for r in group),
            summary_failed=sum(bool(r.get('summary_failed')) for r in group),
            output_limit_hits=sum(r.get('finish_reason')=='length' for r in group),
            by_turn_type={t:mean(r['answer_accuracy'] for r in group if r['turn_type']==t)
                for t in sorted({r['turn_type'] for r in group})},
            overflow_by_turn={str(t):sum(bool(r.get('overflow')) for r in group if r['turn']==t)
                for t in sorted({r['turn'] for r in group})},
            paired_bootstrap_turn=None if block is None else block['paired_bootstrap_turn'],
            non_inferiority=None if block is None else block['non_inferiority'],
            cluster_bootstrap_scenario=None if block is None else block['cluster_bootstrap_scenario'],
            non_inferiority_cluster=None if block is None else block['non_inferiority_cluster'],
            excluding_overflow=None if block is None else block['excluding_overflow'])
        if not data['summary_failed']:
            if abs(data['input_reduction_pct']-reduction(base_input,data['input_tokens']))>.011:raise ValueError('input reduction mismatch')
            if abs(data['total_token_reduction_pct']-reduction(base_total,data['total_tokens']))>.011:raise ValueError('total reduction mismatch')
        metrics[label]=data
    return dict(audit=audit,metrics=metrics,definitions=dict(accuracy='Mean setup-excluded per-turn fact satisfaction; all samples retained.',
        total_tokens='Answer input + output + compression LLM input + output. Output already includes reasoning. Judge and reference-trajectory spend excluded from compression-efficiency metric, included in actual API usage separately.',
        overflow='Legacy compression-budget flag, not model context overflow. Measured budget exceedance separately counts compressed history > effective history budget.',
        context='Verified model input window 1,050,000; conservative input + reserved answer output 4,096 check. Not a claim that legacy overflow is context failure.',
        inference='Existing frozen paired bootstrap, turn primary / scenario cluster auxiliary, 10,000 resamples, seed42, relative margin10%. No post-hoc exclusion of overflow or difficult questions.'),
        limitations=['Human review: 0/380, dataset remains draft; automatic grounding does not establish human semantic validation.',
            'All380 questions retained, including closed-book successes; no score-based filtering.',
            'Cross-domain comparisons are descriptive. Corpora, question mixtures and review status differ.'])

def main():
    p=argparse.ArgumentParser(__doc__);p.add_argument('--summary',type=Path)
    p.add_argument('--metrics',type=Path,default=ROOT/'docs/analysis/wikivoyage-experiment/trial_metrics.jsonl.gz')
    p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    manifest=read_json(ROOT/'docs/analysis/wikivoyage-experiment/artifact_manifest.json')
    if digest(a.metrics.read_bytes())!=manifest['numeric_trials']['sha256']:raise ValueError('metric artifact changed')
    rows=[json.loads(l) for l in gzip.decompress(a.metrics.read_bytes()).splitlines() if l.strip()]
    audit_rows(rows)
    if a.summary:
        expected=next(f['sha256'] for f in manifest['private_files'] if f['path'].endswith('/summary.json'))
        if digest(a.summary.read_bytes())!=expected:raise ValueError('original summary changed')
        summary=read_json(a.summary)
    else:
        from dataclasses import asdict
        from multiturn.replay import compare_block
        from multiturn.mt_stats import pair_rows
        cfg=experiment.frozen_config()
        summary=dict(n_trials=len(rows),config=dict(replay=asdict(cfg)),compressors={
            c:dict(all=compare_block(pair_rows(rows,c),cfg,20)) for c in cfg.compressors if c!='none'})
    report=build(rows,summary)
    from multiturn.mt_stats import pair_rows,bootstrap_diff
    names=experiment.frozen_config().compressors
    pairs=pair_rows(rows,names[4],base=names[3])
    report['R25_minus_H50']=dict(turn=bootstrap_diff(pairs,boot=10000,seed=42),
        scenario=bootstrap_diff(pairs,unit='scenario',boot=10000,seed=42),
        note='Descriptive focused pair; no multiple-comparison adjustment, not a global winner claim.')
    report['sources']=dict(metrics_sha256=digest(a.metrics.read_bytes()),
        summary_sha256=digest(a.summary.read_bytes()) if a.summary else None,
        statistics='original frozen summary' if a.summary else 'recomputed offline, same frozen compare_block',
        dataset_manifest_sha256=experiment.validate_inputs()['dataset_sha256'])
    write_json(a.output,report)
if __name__=='__main__':main()
