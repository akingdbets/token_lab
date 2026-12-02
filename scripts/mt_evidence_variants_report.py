"""
hybrid_recent 변형(cover, section) 오프라인 비교 표 (docs/results/hybrid_recent_variants_offline.md 의 판단 기준).

    python scripts/mt_evidence_variants_report.py
        -> docs/results/hybrid_recent_variants_offline_tables.md

입력: results/offline/hybrid_recent_variants/<domain>_{facts,turns}.csv (mt_evidence_retention.py --out hybrid_recent_variants)
회귀 확인: 같은 run 의 rule>recent 판정이 0단계(results/offline/hybrid_recent) 와 fact 단위로 같은지.
"""

from __future__ import annotations

import csv
import random
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
IN = ROOT / "results" / "offline" / "hybrid_recent_variants"
OLD = ROOT / "results" / "offline" / "hybrid_recent"
DEV, CHECK = ["fastapi", "duckdb"], ["kafka", "springboot"]
BASE = "per_message(rule)>query_select_hybrid_recent"
VARS = {"cover": "per_message(rule)>query_select_hybrid_recent_cover",
        "section": "per_message(rule)>query_select_hybrid_recent_section"}
TYPES = ["new", "followup", "recall", "update", "same_doc_new_topic", "synthesis"]
RATIOS = ["0.25", "0.5"]


def load(folder, kind, domains):
    rows = []
    for d in domains:
        p = folder / f"{d}_{kind}.csv"
        if p.exists():
            rows += list(csv.DictReader(open(p, encoding="utf-8")))
    return rows


def ok(s):
    return s in ("kept", "form_only")


def main():
    doms = DEV + CHECK
    facts = [f for f in load(IN, "facts", doms) if f["setup"] != "True" and f["raw_status"] != "lost"]
    turns = load(IN, "turns", doms)
    idx = {(f["domain"], f["scenario_id"], f["turn"], f["fact_idx"], f["condition"], f["ratio"]): f for f in facts}
    T = {(t["domain"], t["scenario_id"], t["turn"], t["condition"], t["ratio"]): t for t in turns}
    out = []
    w = out.append

    # 회귀 확인
    old = {(f["domain"], f["scenario_id"], f["turn"], f["fact_idx"], f["ratio"]): f["status"]
           for f in load(OLD, "facts", doms) if f["condition"] == BASE}
    new = {k[:4] + (k[5],): f["status"] for k, f in idx.items() if k[4] == BASE}
    same = sum(old.get(k) == v for k, v in new.items())
    w(f"회귀 확인: 이번 run 의 rule>recent 판정이 0단계와 같은 fact {same} / {len(new)} (setup 제외)\n")

    def paired(var, ra, domains, flt=lambda k, f: True):
        per = defaultdict(lambda: [0, 0, 0])
        gain = loss = 0
        for k, f in idx.items():
            if k[4] != BASE or k[5] != ra or k[0] not in domains or not flt(k, f):
                continue
            g = idx.get(k[:4] + (var, ra))
            if g is None:
                continue
            x, y = ok(f["status"]), ok(g["status"])
            p = per[k[:3]]
            p[0] += 1
            p[1] += x
            p[2] += y
            gain += (not x) and y
            loss += x and not y
        return per, gain, loss

    def stats(per, reps=2000, seed=42):
        keys = list(per)
        if not keys:
            return None
        def d(ks):
            n = sum(per[k][0] for k in ks)
            return (sum(per[k][2] for k in ks) - sum(per[k][1] for k in ks)) / n if n else 0.0
        rng = random.Random(seed)
        ds = sorted(d([keys[rng.randrange(len(keys))] for _ in keys]) for _ in range(reps))
        n = sum(v[0] for v in per.values())
        return {"n": n, "a": sum(v[1] for v in per.values()) / n, "b": sum(v[2] for v in per.values()) / n,
                "d": d(keys), "lo": ds[int(0.025 * reps)], "hi": ds[int(0.975 * reps) - 1]}

    def cell(s, gain, loss):
        if s is None:
            return "– | – | – | – | –"
        return (f"{100 * s['a']:.1f}% | {100 * s['b']:.1f}% | {100 * s['d']:+.2f}%p [{100 * s['lo']:+.2f}, {100 * s['hi']:+.2f}] | "
                f"{gain} | {loss}")

    # 1. 판단 기준
    w("## 판단 기준 적용\n")
    w("| 변형 | 1. 개발 r=0.25 하한 > 0 | 2. 개발 r=0.5 하한 > −0.5%p | 3. 개발 r=0.25 유형별 −2%p 미만 하락 없음 | 4. 확인 r=0.25 차이 > 0 | 판정 |")
    w("|---|---|---|---|---|---|")
    verdict = {}
    for name, var in VARS.items():
        s1 = stats(paired(var, "0.25", DEV)[0])
        s2 = stats(paired(var, "0.5", DEV)[0])
        worst = []
        for ty in TYPES:
            s = stats(paired(var, "0.25", DEV, lambda k, f, ty=ty: f["turn_type"] == ty)[0])
            if s:
                worst.append((s["d"], ty))
        wd, wt = min(worst)
        s4 = stats(paired(var, "0.25", CHECK)[0])
        c1 = s1["d"] > 0 and s1["lo"] > 0
        c2 = s2["lo"] > -0.005
        c3 = wd >= -0.02
        c4 = s4["d"] > 0
        v = ("확인 통과" if c4 else "개발 통과, 확인 실패") if (c1 and c2 and c3) else "개발 실패"
        verdict[name] = v
        w(f"| {name} | {'✓' if c1 else '✗'} {100 * s1['d']:+.2f}%p [{100 * s1['lo']:+.2f}, {100 * s1['hi']:+.2f}] | "
          f"{'✓' if c2 else '✗'} {100 * s2['d']:+.2f}%p [{100 * s2['lo']:+.2f}, {100 * s2['hi']:+.2f}] | "
          f"{'✓' if c3 else '✗'} 최저 {wt} {100 * wd:+.2f}%p | {'✓' if c4 else '✗'} {100 * s4['d']:+.2f}%p "
          f"[{100 * s4['lo']:+.2f}, {100 * s4['hi']:+.2f}] | **{v}** |")

    # 2. 도메인별 짝 비교
    w("\n## 도메인별 짝 비교 (rule>recent → 변형)\n")
    w("| 변형 | 비율 | 도메인 | rule>recent | 변형 | 차이 (95% 구간) | 얻음 | 잃음 |")
    w("|---|---|---|---|---|---|---|---|")
    for name, var in VARS.items():
        for ra in RATIOS:
            for label, ds in [(d, [d]) for d in doms] + [("개발 합", DEV), ("확인 합", CHECK), ("전체", doms)]:
                per, gain, loss = paired(var, ra, ds)
                w(f"| {name} | {ra} | {label} | {cell(stats(per), gain, loss)} |")

    # 3. 턴 유형별
    w("\n## 턴 유형별 (r=0.25, 개발 합 / 확인 합)\n")
    w("| 변형 | 턴 유형 | 개발: rule>recent | 개발: 변형 | 개발 차이 | 확인: rule>recent | 확인: 변형 | 확인 차이 |")
    w("|---|---|---|---|---|---|---|---|")
    for name, var in VARS.items():
        for ty in TYPES:
            cells = []
            for ds in (DEV, CHECK):
                s = stats(paired(var, "0.25", ds, lambda k, f, ty=ty: f["turn_type"] == ty)[0])
                cells.append(f"{100 * s['a']:.1f}% | {100 * s['b']:.1f}% | {100 * s['d']:+.2f}%p [{100 * s['lo']:+.2f}, {100 * s['hi']:+.2f}]"
                             if s else "– | – | –")
            w(f"| {name} | {ty} | " + " | ".join(cells) + " |")

    # 4. R 구간별
    w("\n## 최근 턴 크기 구간별 (r=0.25, 네 도메인)\n")
    w("| 변형 | R 구간 | rule>recent | 변형 | 차이 | 얻음 | 잃음 |")
    w("|---|---|---|---|---|---|---|")

    def bk(k):
        t = T.get(k[:3] + (BASE, k[5]))
        if t is None:
            return "?"
        R, B = float(t["recent_tokens"] or 0), float(t["budget"] or 1)
        return "R≤0.5B" if R <= 0.5 * B else ("0.5B<R≤B" if R <= B else "R>B")

    for name, var in VARS.items():
        for b in ["R≤0.5B", "0.5B<R≤B", "R>B"]:
            per, gain, loss = paired(var, "0.25", doms, lambda k, f, b=b: bk(k) == b)
            w(f"| {name} | {b} | {cell(stats(per), gain, loss)} |")

    # 5. 토큰·시간
    w("\n## 입력 절감·압축 시간 (네 도메인)\n")
    w("| 비율 | 조건 | 입력 절감 (기록) | 입력 절감 (기록+현재 턴) | 압축 시간/턴 |")
    w("|---|---|---|---|---|")
    for ra in RATIOS:
        for name, c in [("rule>recent", BASE)] + list(VARS.items()):
            ts = [t for t in turns if t["condition"] == c and t["ratio"] == ra]
            raw = sum(float(t["raw_hist_tokens"]) for t in ts)
            comp = sum(float(t["comp_hist_tokens"]) for t in ts)
            cur = sum(float(t["current_tokens"]) for t in ts)
            sec = sum(float(t["compress_sec"]) for t in ts) / max(1, len(ts))
            w(f"| {ra} | {name} | {100 * (raw - comp) / raw:.1f}% | {100 * (raw - comp) / (raw + cur):.1f}% | {sec:.2f}s |")

    md = ROOT / "docs" / "results" / "hybrid_recent_variants_offline_tables.md"
    md.write_text("# hybrid_recent 변형 오프라인 표 (자동 생성: scripts/mt_evidence_variants_report.py)\n\n" + "\n".join(out) + "\n",
                  encoding="utf-8")
    print(md)
    print(verdict)


if __name__ == "__main__":
    main()
