"""FROZEN_SET 계단 비교를 run 하나에 대해 계산한다 (도메인 실행 결과 문서용).

python scripts/multiturn_v2_domain_compare.py results/runs/mt_20261129-232442 [--json out.json]

- 정확도: trial 의 answer_accuracy (setup 제외 주 정확도). 같은 (시나리오, 턴, 압축기, sample) 는 마지막 행.
- 짝 비교: (시나리오, 턴) 단위로 sample 평균을 낸 뒤 두 압축기 차이를 쌍체 부트스트랩 (10,000회, seed 42).
  보조로 시나리오 군집 부트스트랩. "확실히 높음/낮음" = |차이| > 1.3%p 그리고 95% 구간이 0 을 넘음 (FROZEN_SET §2).
"""
import argparse
import json
import random
import sys
from collections import defaultdict
from pathlib import Path

R = "[sre=server_default]"
NAMES = {
    "none": "none",
    "window_budget(r=0.5)": "window_budget 0.5",
    "query_select_hybrid(r=0.25)": "hybrid 0.25",
    "query_select_hybrid(r=0.5)": "hybrid 0.5",
    "per_message(rule)>query_select_hybrid(r=0.25)": "rule>hybrid 0.25",
    "per_message(rule)>query_select_hybrid(r=0.5)": "rule>hybrid 0.5",
    "per_message(rule)>query_select_hybrid_keep_user(r=0.25)": "rule>keep_user 0.25",
    "per_message(rule)>query_select_hybrid_keep_user(r=0.5)": "rule>keep_user 0.5",
    f"per_message(rule)>summary_keep_user(r=0.25){R}": "rule>summary_keep_user 0.25",
    f"per_message(rule)>summary_keep_user(r=0.5){R}": "rule>summary_keep_user 0.5",
}
LADDER = []
for r in ("0.25", "0.5"):
    LADDER += [
        (f"hybrid {r}", f"rule>hybrid {r}", "rule 의 효과"),
        (f"rule>hybrid {r}", f"rule>keep_user {r}", "사용자 발화 보존 효과"),
        (f"hybrid {r}", f"rule>keep_user {r}", "hybrid 대비 rule>keep_user"),
        (f"rule>keep_user {r}", f"rule>summary_keep_user {r}", "선택 대 요약"),
    ]
TURN_TYPES = ["new", "followup", "recall", "update", "same_doc_new_topic", "synthesis"]


def load(run: Path):
    last = {}
    for line in open(run / "turn_trials.jsonl", encoding="utf-8"):
        d = json.loads(line)
        last[(d["scenario_id"], d["turn"], d["compressor"], d["sample_idx"])] = d
    per = defaultdict(lambda: defaultdict(list))      # name -> (scen, turn) -> [acc]
    ttype = {}
    for (s, t, c, _), d in last.items():
        name = NAMES.get(c)
        if name is None or d.get("answer_accuracy") is None:
            continue
        per[name][(s, t)].append(d["answer_accuracy"])
        ttype[(s, t)] = d["turn_type"]
    return {n: {k: sum(v) / len(v) for k, v in m.items()} for n, m in per.items()}, ttype


def boot(diffs: dict, unit: str, n=10000, seed=42):
    keys = sorted(diffs)
    if unit == "scenario":
        groups = defaultdict(list)
        for k in keys:
            groups[k[0]].append(diffs[k])
        units = [groups[g] for g in sorted(groups)]
    else:
        units = [[diffs[k]] for k in keys]
    rng = random.Random(seed)
    m = len(units)
    stats = []
    for _ in range(n):
        tot = cnt = 0
        for _ in range(m):
            u = units[rng.randrange(m)]
            tot += sum(u)
            cnt += len(u)
        stats.append(tot / cnt)
    stats.sort()
    return stats[int(0.025 * n)], stats[int(0.975 * n) - 1]


def compare(acc, a, b):
    keys = sorted(set(acc[a]) & set(acc[b]))
    diffs = {k: acc[b][k] - acc[a][k] for k in keys}
    d = sum(diffs.values()) / len(diffs)
    lo, hi = boot(diffs, "turn")
    clo, chi = boot(diffs, "scenario")
    if d > 0.013 and lo > 0:
        verdict = "확실히 높음"
    elif d < -0.013 and hi < 0:
        verdict = "확실히 낮음"
    else:
        verdict = "차이 없음"
    return {"a": a, "b": b, "n_turns": len(keys), "diff": d, "ci_turn": [lo, hi], "ci_scenario": [clo, chi], "verdict": verdict}


def by_type(acc, ttype, name):
    out = {}
    for tt in TURN_TYPES:
        v = [x for k, x in acc[name].items() if ttype[k] == tt]
        out[tt] = sum(v) / len(v) if v else None
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("run")
    ap.add_argument("--json")
    a = ap.parse_args()
    run = Path(a.run)
    acc, ttype = load(run)
    summ = json.load(open(run / "summary.json", encoding="utf-8"))
    rows = []
    for comp, name in NAMES.items():
        if name not in acc:
            continue
        mean = sum(acc[name].values()) / len(acc[name])
        s = summ["compressors"].get(comp, {}).get("all", {}) if comp != "none" else {}
        rows.append({
            "name": name, "accuracy": mean,
            "retention_pct": s.get("retention_pct", 100.0 if comp == "none" else None),
            "input_reduction_pct": s.get("input_reduction_pct"),
            "total_token_reduction_pct": s.get("total_token_reduction_pct"),
            "overflow_rate": s.get("overflow_rate"),
            "non_inferior_turn": (s.get("non_inferiority") or {}).get("non_inferior"),
            "non_inferior_cluster": (s.get("non_inferiority_cluster") or {}).get("non_inferior"),
            "by_turn_type": by_type(acc, ttype, name),
        })
    ladder = [dict(compare(acc, x, y), what=w) for x, y, w in LADDER if x in acc and y in acc]
    out = {"run": run.name, "conditions": rows, "ladder": ladder,
           "noise_none_vs_none": summ.get("noise_none_vs_none", {}).get("all", {}).get("paired_bootstrap_turn")}
    if a.json:
        Path(a.json).write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    w = sys.stdout.write
    w(f"run {run.name}\n\n조건 | 정확도 | 유지율 | 입력 절감 | 총 토큰 절감 | overflow | 유지 확인(턴/군집)\n")
    for r in rows:
        f = lambda v, p="{:.1f}": "–" if v is None else p.format(v)
        ni = "–" if r["non_inferior_turn"] is None else ("✓" if r["non_inferior_turn"] else "✗") + " / " + ("✓" if r["non_inferior_cluster"] else "✗")
        w(f"{r['name']} | {r['accuracy']:.3f} | {f(r['retention_pct'])}% | {f(r['input_reduction_pct'])}% | {f(r['total_token_reduction_pct'])}% | "
          f"{f(None if r['overflow_rate'] is None else r['overflow_rate']*100)}% | {ni}\n")
    w("\n턴 유형별\n조건 | " + " | ".join(TURN_TYPES) + "\n")
    for r in rows:
        w(r["name"] + " | " + " | ".join("–" if r["by_turn_type"][t] is None else f"{r['by_turn_type'][t]:.3f}" for t in TURN_TYPES) + "\n")
    w("\n계단 비교 (b − a)\n")
    for c in ladder:
        w(f"{c['what']}: {c['a']} → {c['b']}  {c['diff']*100:+.2f}%p  턴 [{c['ci_turn'][0]*100:+.2f}, {c['ci_turn'][1]*100:+.2f}]  "
          f"군집 [{c['ci_scenario'][0]*100:+.2f}, {c['ci_scenario'][1]*100:+.2f}]  {c['verdict']}\n")


if __name__ == "__main__":
    main()
