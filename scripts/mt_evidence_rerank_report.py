"""
hybrid_rerank 오프라인 비교 표 (docs/results/hybrid_rerank_offline.md 의 판단 기준).

    python scripts/mt_evidence_rerank_report.py
        -> docs/results/hybrid_rerank_offline_tables.md

입력: results/offline/hybrid_rerank/<domain>_{facts,turns}.csv (mt_evidence_retention.py --out hybrid_rerank)
회귀 확인: 이 run 의 hybrid / rule>hybrid 판정이 0단계(results/offline/hybrid_recent) 와 fact 단위로 같은지.
"""

from __future__ import annotations

import csv
import random
import statistics
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
IN = ROOT / "results" / "offline" / "hybrid_rerank"
OLD = ROOT / "results" / "offline" / "hybrid_recent"
DOMAINS = ["fastapi", "duckdb", "kafka", "springboot"]
PAIRS = {"rule": ("per_message(rule)>query_select_hybrid", "per_message(rule)>query_select_hybrid_rerank"),
         "plain": ("query_select_hybrid", "query_select_hybrid_rerank")}
TYPES = ["new", "followup", "recall", "update", "same_doc_new_topic", "synthesis"]
RATIOS = ["0.25", "0.5"]
OUT = ROOT / "docs" / "results" / "hybrid_rerank_offline_tables.md"


def load(folder, kind):
    rows = []
    for d in DOMAINS:
        p = folder / f"{d}_{kind}.csv"
        if p.exists():
            rows += list(csv.DictReader(open(p, encoding="utf-8")))
    return rows


def ok(s):
    return s in ("kept", "form_only")


def fkey(r):
    return (r["domain"], r["scenario_id"], r["turn"], r["ratio"], r["fact_idx"])


def tkey(r):
    return (r["domain"], r["scenario_id"], r["turn"])


def paired(facts, base, tgt, ratio, flt=lambda r: True):
    """[(턴 키, base 남음, tgt 남음)] (setup 제외, 원문에서도 없는 fact 제외)."""
    b = {fkey(r): r for r in facts if r["condition"] == base and r["ratio"] == ratio}
    out = []
    for r in facts:
        if r["condition"] != tgt or r["ratio"] != ratio or r["setup"] == "True" or not ok(r["raw_status"]):
            continue
        br = b.get(fkey(r))
        if br is None or not flt(r):
            continue
        out.append((tkey(r), ok(br["status"]), ok(r["status"])))
    return out


def boot(rows, n=2000, seed=42):
    by = defaultdict(list)
    for k, a, c in rows:
        by[k].append((a, c))
    keys = list(by)
    if not keys:
        return None
    rng = random.Random(seed)
    diffs = []
    for _ in range(n):
        sa = sc = cnt = 0
        for _ in keys:
            for a, c in by[keys[rng.randrange(len(keys))]]:
                sa += a
                sc += c
                cnt += 1
        diffs.append(100 * (sc - sa) / cnt)
    diffs.sort()
    return diffs[int(0.025 * n)], diffs[int(0.975 * n) - 1]


def summarize(rows):
    n = len(rows)
    a = sum(x[1] for x in rows)
    c = sum(x[2] for x in rows)
    lost = sum(1 for x in rows if x[1] and not x[2])
    gain = sum(1 for x in rows if not x[1] and x[2])
    ci = boot(rows)
    return n, 100 * a / n, 100 * c / n, 100 * (c - a) / n, ci, lost, gain


def fmt(s):
    n, a, c, d, ci, lost, gain = s
    cis = f"[{ci[0]:+.2f}, {ci[1]:+.2f}]" if ci else "–"
    return f"{n} | {a:.1f}% | {c:.1f}% | {d:+.2f} | {cis} | {lost} | {gain}"


def main():
    facts = load(IN, "facts")
    turns = load(IN, "turns")
    if not facts:
        raise SystemExit(f"입력 없음: {IN}")
    ov = {(tkey(r), r["condition"], r["ratio"]): r["overflow"] == "True" for r in turns}
    L = ["# hybrid_rerank 오프라인 근거 보존율 표", "",
         "자동 생성 (`scripts/mt_evidence_rerank_report.py`). 보존율 = 남음 + 형태만 남음, setup 제외, 원문에도 없는 fact 제외.",
         "차이 = rerank − hybrid (%p), 95% 구간 = 턴 단위 부트스트랩 2,000회 seed 42. 잃음 = hybrid 에서 남았는데 rerank 에서 빠짐.", ""]
    head = "| 구분 | n | hybrid | rerank | 차이 | 95% 구간 | 잃음 | 얻음 |\n|---|---|---|---|---|---|---|---|"
    verdict = None
    for pname, (base, tgt) in PAIRS.items():
        for ratio in RATIOS:
            L += [f"## {'rule>' if pname == 'rule' else ''}hybrid → {'rule>' if pname == 'rule' else ''}rerank, r={ratio}", "", head]
            allrows = paired(facts, base, tgt, ratio)
            tot = summarize(allrows)
            L.append(f"| **네 도메인 합** | {fmt(tot)} |")
            doms = {}
            for d in DOMAINS:
                rows = [x for x in allrows if x[0][0] == d]
                if rows:
                    doms[d] = summarize(rows)
                    L.append(f"| {d} | {fmt(doms[d])} |")
            for t in TYPES:
                rows = paired(facts, base, tgt, ratio, lambda r, t=t: r["turn_type"] == t)
                if rows:
                    L.append(f"| 유형 {t} | {fmt(summarize(rows))} |")
            for flag, name in ((True, "overflow 턴 (hybrid 기준)"), (False, "overflow 아닌 턴")):
                rows = [x for x in allrows if ov.get((x[0], base, ratio)) is flag]
                if rows:
                    L.append(f"| {name} | {fmt(summarize(rows))} |")
            L.append("")
            if pname == "rule" and ratio == "0.25":
                d, ci = tot[3], tot[4]
                dom_bad = [k for k, s in doms.items() if s[4] and s[4][1] < 0]
                passed = d >= 1.3 and ci[0] > 0 and not dom_bad
                verdict = (f"**주 비교 (r=0.25 rule>hybrid → rule>rerank): 차이 {d:+.2f}%p, 95% 구간 [{ci[0]:+.2f}, {ci[1]:+.2f}], "
                           f"구간 상한 < 0 인 도메인 {dom_bad or '없음'} → {'API 단계로 넘길 가치 있음' if passed else '넘기지 않음'}"
                           f"{' (경향)' if not passed and d > 0 else ''}.**")
    # 토큰·시간
    L += ["## 기록 토큰과 압축 시간", "", "| 조건 | 비율 | 압축 기록 토큰 평균 | overflow | 압축 시간 평균 (초) | 중앙값 |", "|---|---|---|---|---|---|"]
    by = defaultdict(list)
    for r in turns:
        by[(r["condition"], r["ratio"])].append(r)
    for (c, ra), rs in sorted(by.items()):
        tok = statistics.mean(int(r["comp_hist_tokens"]) for r in rs)
        o = 100 * sum(r["overflow"] == "True" for r in rs) / len(rs)
        secs = [float(r["compress_sec"]) for r in rs]
        L.append(f"| {c} | {ra} | {tok:.0f} | {o:.1f}% | {statistics.mean(secs):.2f} | {statistics.median(secs):.2f} |")
    L.append("")
    # 회귀
    old = {(fkey(r), r["condition"]): r["status"] for r in load(OLD, "facts")}
    same = diff = missing = 0
    for r in facts:
        if r["condition"] not in (PAIRS["rule"][0], PAIRS["plain"][0]):
            continue
        o = old.get((fkey(r), r["condition"]))
        if o is None:
            missing += 1
        elif o == r["status"]:
            same += 1
        else:
            diff += 1
    L += ["## 회귀 확인", "", f"hybrid / rule>hybrid 판정을 0단계(results/offline/hybrid_recent) 와 fact 단위로 비교: 같음 {same}, 다름 {diff}, 0단계에 없음 {missing}.", ""]
    L.insert(5, (verdict or "") + "\n")
    OUT.write_text("\n".join(L), encoding="utf-8")
    print(verdict)
    print(f"-> {OUT}")


if __name__ == "__main__":
    main()
