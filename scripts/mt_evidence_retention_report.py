"""
mt_evidence_retention.py 결과(results/offline/hybrid_recent/*_facts.csv, *_turns.csv)를 표로 묶는다.

    python scripts/mt_evidence_retention_report.py
        -> docs/results/hybrid_recent_offline_tables.md (표), docs/results/hybrid_recent_offline.csv (조건별 요약)

보존율 = (kept + form_only) / fact 수. setup 태그 fact 와 원문에서도 못 찾은 fact(raw_status=lost) 는 뺀다 (setup 은 따로 표).
짝 비교: 같은 (도메인, 시나리오, 턴, fact, 비율) 에서 hybrid → hybrid_recent (rule 여부가 같은 쌍).
턴 단위 부트스트랩 (턴을 다시 뽑음, 2,000회, seed 42) 95% 구간을 함께 적는다.
R 구간: recent 행의 recent_tokens(R) 와 예산 B (같은 rule 여부·비율의 hybrid 행에도 같은 구간을 붙인다).
"""

from __future__ import annotations

import csv
import random
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
IN = ROOT / "results" / "offline" / "hybrid_recent"
DOMAINS = ["fastapi", "duckdb", "kafka", "springboot"]
TYPES = ["new", "followup", "recall", "update", "same_doc_new_topic", "synthesis"]
PAIRS = [("query_select_hybrid", "query_select_hybrid_recent"),
         ("per_message(rule)>query_select_hybrid", "per_message(rule)>query_select_hybrid_recent")]
SHORT = {"query_select_hybrid": "hybrid", "query_select_hybrid_recent": "recent",
         "per_message(rule)>query_select_hybrid": "rule>hybrid",
         "per_message(rule)>query_select_hybrid_recent": "rule>recent"}
CONDS = list(SHORT)
RATIOS = ["0.25", "0.5"]


def load(kind):
    rows = []
    for d in DOMAINS:
        p = IN / f"{d}_{kind}.csv"
        if p.exists():
            rows += list(csv.DictReader(open(p, encoding="utf-8")))
    return rows


def ok(s):
    return s in ("kept", "form_only")


def pct(a, b):
    return f"{100 * a / b:.1f}%" if b else "–"


def rule_of(c):
    return c.startswith("per_message")


def main():
    facts, turns = load("facts"), load("turns")
    domains = [d for d in DOMAINS if any(r["domain"] == d for r in turns)]
    tkey = lambda r: (r["domain"], r["scenario_id"], r["turn"])          # noqa: E731
    T = {(tkey(r), r["condition"], r["ratio"]): r for r in turns}
    # R 구간 (recent 행 기준)
    bucket = {}
    for r in turns:
        if r["condition"].endswith("_recent"):
            R, B = float(r["recent_tokens"] or 0), float(r["budget"] or 1)
            b = "R≤0.5B" if R <= 0.5 * B else ("0.5B<R≤B" if R <= B else "R>B")
            bucket[(tkey(r), rule_of(r["condition"]), r["ratio"])] = b
    # hybrid 기준 overflow (짝 비교에서 같은 턴 집합으로 쓰기 위해 hybrid 행의 overflow)
    hyb_over = {(tkey(r), rule_of(r["condition"]), r["ratio"]): r["overflow"] == "True"
                for r in turns if not r["condition"].endswith("_recent")}

    main_f = [f for f in facts if f["setup"] != "True" and f["raw_status"] != "lost"]
    setup_f = [f for f in facts if f["setup"] == "True" and f["raw_status"] != "lost"]
    raw_lost = sum(1 for f in facts if f["raw_status"] == "lost" and f["condition"] == CONDS[0] and f["ratio"] == "0.5")
    raw_all = sum(1 for f in facts if f["condition"] == CONDS[0] and f["ratio"] == "0.5")

    def ret(rows):
        return sum(ok(f["status"]) for f in rows), len(rows)

    def group(rows, *keys):
        g = defaultdict(list)
        for f in rows:
            g[tuple(k(f) if callable(k) else f[k] for k in keys)].append(f)
        return g

    out, csv_rows = [], []
    w = out.append
    src = group([r for r in turns if r["condition"] == CONDS[0] and r["ratio"] == "0.5"], "domain")
    w("## 입력\n")
    w("| 도메인 | 시나리오 | 턴 | assistant 답변 출처 (턴 기준) |")
    w("|---|---|---|---|")
    for d in domains:
        rs = src[(d,)]
        n_ref = sum(r["answer_source"] == "reference" for r in rs)
        w(f"| {d} | {len({r['scenario_id'] for r in rs})} | {len(rs)} | 기준 궤적 {n_ref} / 시나리오 answer {len(rs) - n_ref} |")
    w(f"\n원문 기록 + 현재 턴에서도 인용문을 못 찾은 fact (집계에서 뺌): {raw_lost} / {raw_all}\n")

    # 1. 조건별
    w("## 1. 조건 × 비율 × 도메인 (setup 제외 근거 보존율)\n")
    w("| 도메인 | 비율 | 조건 | 보존율 | 그대로 남음 | 빠짐 | 입력 절감 (기록) | 입력 절감 (기록+현재 턴) | overflow | 최근 턴 줄임 | 압축 시간/턴 |")
    w("|---|---|---|---|---|---|---|---|---|---|---|")
    fg = group(main_f, "domain", "ratio", "condition")
    tg = group(turns, "domain", "ratio", "condition")
    for d in domains + ["전체"]:
        for ra in RATIOS:
            for c in CONDS:
                fs = [f for f in main_f if f["ratio"] == ra and f["condition"] == c] if d == "전체" else fg[(d, ra, c)]
                ts = [t for t in turns if t["ratio"] == ra and t["condition"] == c] if d == "전체" else tg[(d, ra, c)]
                if not ts:
                    continue
                k, n = ret(fs)
                kept = sum(f["status"] == "kept" for f in fs)
                lost = sum(f["status"] == "lost" for f in fs)
                raw = sum(float(t["raw_hist_tokens"]) for t in ts)
                comp = sum(float(t["comp_hist_tokens"]) for t in ts)
                cur = sum(float(t["current_tokens"]) for t in ts)
                over = sum(t["overflow"] == "True" for t in ts)
                sel = sum(t["recent_selected"] == "True" for t in ts)
                sec = sum(float(t["compress_sec"]) for t in ts) / len(ts)
                w(f"| {d} | {ra} | {SHORT[c]} | **{pct(k, n)}** | {pct(kept, n)} | {pct(lost, n)} | {pct(raw - comp, raw)} | "
                  f"{pct(raw - comp, raw + cur)} | {pct(over, len(ts))} | {pct(sel, len(ts)) if c.endswith('recent') else '–'} | {sec:.2f}s |")
                csv_rows.append({"domain": d, "ratio": ra, "condition": c, "facts": n, "retention": round(k / n, 4) if n else None,
                                 "kept_exact": round(kept / n, 4) if n else None, "lost": round(lost / n, 4) if n else None,
                                 "history_saving": round((raw - comp) / raw, 4) if raw else None,
                                 "input_saving": round((raw - comp) / (raw + cur), 4) if raw + cur else None,
                                 "overflow_rate": round(over / len(ts), 4), "recent_selected_rate": round(sel / len(ts), 4),
                                 "compress_sec_per_turn": round(sec, 3), "turns": len(ts)})

    # 2. 짝 비교
    w("\n## 2. 짝 비교: hybrid → hybrid_recent (같은 fact, 차이 = recent − hybrid)\n")
    w("턴 단위 부트스트랩 2,000회 (seed 42) 95% 구간. 얻음 = hybrid 에선 빠지고 recent 에선 남음, 잃음 = 반대.\n")
    w("| 도메인 | 비율 | 짝 | hybrid | recent | 차이 (95% 구간) | 얻음 | 잃음 |")
    w("|---|---|---|---|---|---|---|---|")
    idx = {(tkey(f), f["fact_idx"], f["condition"], f["ratio"]): f for f in main_f}

    def paired(rows_filter, a, b, ra, dom=None):
        per_turn = defaultdict(lambda: [0, 0, 0])          # [n, a_ok, b_ok]
        gain = loss = 0
        for (tk, fi, c, r), f in idx.items():
            if c != a or r != ra or (dom and tk[0] != dom) or not rows_filter(tk, f):
                continue
            g = idx.get((tk, fi, b, r))
            if g is None:
                continue
            x, y = ok(f["status"]), ok(g["status"])
            p = per_turn[tk]
            p[0] += 1
            p[1] += x
            p[2] += y
            gain += (not x) and y
            loss += x and not y
        return per_turn, gain, loss

    def boot(per_turn, reps=2000, seed=42):
        keys = list(per_turn)
        if not keys:
            return None, None, None
        def diff(ks):
            n = sum(per_turn[k][0] for k in ks)
            return (sum(per_turn[k][2] for k in ks) - sum(per_turn[k][1] for k in ks)) / n if n else 0.0
        d0 = diff(keys)
        rng = random.Random(seed)
        ds = sorted(diff([keys[rng.randrange(len(keys))] for _ in keys]) for _ in range(reps))
        return d0, ds[int(0.025 * reps)], ds[int(0.975 * reps) - 1]

    def acc(per_turn):
        n = sum(v[0] for v in per_turn.values())
        return (sum(v[1] for v in per_turn.values()) / n if n else None,
                sum(v[2] for v in per_turn.values()) / n if n else None)

    for dom in domains + [None]:
        for ra in RATIOS:
            for a, b in PAIRS:
                pt, gain, loss = paired(lambda tk, f: True, a, b, ra, dom)
                d0, lo, hi = boot(pt)
                xa, xb = acc(pt)
                if d0 is None:
                    continue
                w(f"| {dom or '전체'} | {ra} | {SHORT[a]} → {SHORT[b]} | {100 * xa:.1f}% | {100 * xb:.1f}% | "
                  f"{100 * d0:+.2f}%p [{100 * lo:+.2f}, {100 * hi:+.2f}] | {gain} | {loss} |")

    # 3. R 구간별
    w("\n## 3. 최근 턴 크기 구간별 (R = 최근 1턴 토큰, B = 예산)\n")
    w("R≤0.5B 는 두 압축기가 같아야 한다 (차이 0). 0.5B<R≤B 는 recent 가 최근 문서를 자르는 손해 위험 구간, R>B 는 기존 overflow.\n")
    w("| 비율 | 짝 | R 구간 | 턴 | fact | hybrid | recent | 차이 (95% 구간) | 얻음 | 잃음 |")
    w("|---|---|---|---|---|---|---|---|---|---|")
    for ra in RATIOS:
        for a, b in PAIRS:
            for bk in ["R≤0.5B", "0.5B<R≤B", "R>B"]:
                pt, gain, loss = paired(lambda tk, f, bk=bk, a=a, ra=ra: bucket.get((tk, rule_of(a), ra)) == bk, a, b, ra)
                nt = sum(1 for k, v in bucket.items() if k[1] == rule_of(a) and k[2] == ra and v == bk)
                d0, lo, hi = boot(pt)
                xa, xb = acc(pt)
                if d0 is None:
                    w(f"| {ra} | {SHORT[a]} → {SHORT[b]} | {bk} | {nt} | 0 | – | – | – | – | – |")
                    continue
                w(f"| {ra} | {SHORT[a]} → {SHORT[b]} | {bk} | {nt} | {sum(v[0] for v in pt.values())} | {100 * xa:.1f}% | "
                  f"{100 * xb:.1f}% | {100 * d0:+.2f}%p [{100 * lo:+.2f}, {100 * hi:+.2f}] | {gain} | {loss} |")

    # 4. 턴 유형별
    w("\n## 4. 턴 유형별 근거 보존율 (네 도메인 합)\n")
    for ra in RATIOS:
        w(f"\n### r = {ra}\n")
        w("| 턴 유형 | " + " | ".join(SHORT[c] for c in CONDS) + " | recent−hybrid | rule>recent−rule>hybrid |")
        w("|---|" + "---|" * (len(CONDS) + 2))
        for ty in TYPES:
            vals = []
            for c in CONDS:
                fs = [f for f in main_f if f["ratio"] == ra and f["condition"] == c and f["turn_type"] == ty]
                k, n = ret(fs)
                vals.append((k / n if n else None, n))
            cells = [f"{100 * v:.1f}% (n={n})" if v is not None else "–" for v, n in vals]
            # CONDS 순서: hybrid, recent, rule>hybrid, rule>recent
            d1 = (vals[1][0] - vals[0][0]) * 100 if None not in (vals[0][0], vals[1][0]) else None
            d2 = (vals[3][0] - vals[2][0]) * 100 if None not in (vals[2][0], vals[3][0]) else None
            fmt = lambda x: f"{x:+.2f}%p" if x is not None else "–"          # noqa: E731
            w(f"| {ty} | " + " | ".join(cells) + f" | {fmt(d1)} | {fmt(d2)} |")
        w("\nfollowup 도메인별 (recent − hybrid / rule>recent − rule>hybrid):\n")
        for dom in domains:
            parts = []
            for a, b in PAIRS:
                pt, gain, loss = paired(lambda tk, f: f["turn_type"] == "followup", a, b, ra, dom)
                d0, lo, hi = boot(pt)
                parts.append(f"{SHORT[a]}→{SHORT[b]} {100 * d0:+.2f}%p [{100 * lo:+.2f}, {100 * hi:+.2f}] (얻음 {gain}, 잃음 {loss})"
                             if d0 is not None else "–")
            w(f"- {dom}: " + "; ".join(parts))

    # 5. overflow 여부별, 출처별
    w("\n## 5. overflow 턴 / 아닌 턴 (hybrid 기준 overflow), 출처별\n")
    w("| 비율 | 짝 | 구분 | fact | hybrid | recent | 차이 | 얻음 | 잃음 |")
    w("|---|---|---|---|---|---|---|---|---|")
    for ra in RATIOS:
        for a, b in PAIRS:
            for name, flt in [("overflow 턴", lambda tk, f, a=a, ra=ra: hyb_over.get((tk, rule_of(a), ra))),
                              ("아닌 턴", lambda tk, f, a=a, ra=ra: not hyb_over.get((tk, rule_of(a), ra))),
                              ("출처 doc", lambda tk, f: f["source"] == "doc"),
                              ("출처 user", lambda tk, f: f["source"] == "user")]:
                pt, gain, loss = paired(flt, a, b, ra)
                xa, xb = acc(pt)
                n = sum(v[0] for v in pt.values())
                if not n:
                    continue
                w(f"| {ra} | {SHORT[a]} → {SHORT[b]} | {name} | {n} | {100 * xa:.1f}% | {100 * xb:.1f}% | "
                  f"{100 * (xb - xa):+.2f}%p | {gain} | {loss} |")

    # 6. setup
    w("\n## 6. setup fact (따로 집계)\n")
    w("| 비율 | " + " | ".join(SHORT[c] for c in CONDS) + " |")
    w("|---|" + "---|" * len(CONDS))
    for ra in RATIOS:
        cells = []
        for c in CONDS:
            k, n = ret([f for f in setup_f if f["ratio"] == ra and f["condition"] == c])
            cells.append(f"{pct(k, n)} (n={n})")
        w(f"| {ra} | " + " | ".join(cells) + " |")

    # 7. 잃은 예시
    w("\n## 7. 0.5B<R≤B 구간에서 recent 가 잃은 fact 예시 (hybrid 는 남김)\n")
    shown = 0
    for (tk, fi, c, r), f in sorted(idx.items()):
        if c not in (PAIRS[0][0], PAIRS[1][0]) or shown >= 12:
            continue
        b = PAIRS[0][1] if c == PAIRS[0][0] else PAIRS[1][1]
        g = idx.get((tk, fi, b, r))
        if g and ok(f["status"]) and not ok(g["status"]) and bucket.get((tk, rule_of(c), r)) == "0.5B<R≤B":
            w(f"- {tk[0]} {tk[1]} 턴 {tk[2]} ({f['turn_type']}), fact {fi} ({f['source']}, 근거 {f['evidence_kind']}), "
              f"r={r}, {SHORT[c]} → {SHORT[b]}")
            shown += 1
    if not shown:
        w("- 없음")

    md = ROOT / "docs" / "results" / "hybrid_recent_offline_tables.md"
    md.write_text("# hybrid_recent 오프라인 표 (자동 생성: scripts/mt_evidence_retention_report.py)\n\n" + "\n".join(out) + "\n",
                  encoding="utf-8")
    with open(ROOT / "docs" / "results" / "hybrid_recent_offline.csv", "w", newline="", encoding="utf-8") as fh:
        cw = csv.DictWriter(fh, fieldnames=list(csv_rows[0]))
        cw.writeheader()
        cw.writerows(csv_rows)
    print(md)


if __name__ == "__main__":
    main()
