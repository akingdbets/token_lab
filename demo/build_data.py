"""
시연 사이트용 data.js 만들기.

    python demo/build_data.py

실험 결과(results/runs/<run_id>/summary.json, turn_trials.jsonl)와 평가셋(data/evalsets/<이름>/*.json)을 읽어
demo/data.js (window.DEMO_DATA) 하나로 묶는다. index.html 은 이 파일만 읽으므로, 실험이 끝나면
아래 CONFIG 만 고치고 이 스크립트를 다시 돌리면 된다.

- METHODS: 채팅에서 고를 수 있는 압축기 (순서대로 칩이 나온다). id 는 summary.json 의 압축기 이름 그대로.
- BEST: "최적" 으로 강조할 압축기 id. 실험 후 바꾼다.
- DOMAINS: 도메인마다 평가셋 폴더와 run 폴더. run 이 없으면(None) 질문·정답만 나오고 답변은 "결과 없음" 으로 표시된다.
- SAMPLE_IDX: 반복 측정 중 화면에 보여줄 sample. 정확도·토큰 표는 summary.json 의 전체 집계를 그대로 쓴다.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = Path(__file__).resolve().parent / "data.js"

# ----------------------------------------------------------------------------- CONFIG
BEST = "per_message(rule)>query_select_hybrid_keep_user(r=0.25)"

METHODS = [
    # (id, 화면 이름, 한 줄 설명)
    ("none", "원본", "압축하지 않은 전체 대화 기록 (기준선)"),
    (BEST, "하이브리드 r=0.25", "규칙 정제 → 질문과 관련된 과거 조각만 BM25+임베딩으로 선택, 사용자 발화는 원문 보존"),
    ("query_select(r=0.5)", "질의 선택 r=0.5", "현재 질문 BM25 로 과거 조각을 골라 예산 50% 안에 담음"),
    ("per_message(rule)", "규칙 정제", "형식 잡음·중복 제거 (문서 블록만)"),
    ("per_message(llmlingua2)", "LLMLingua-2", "소형 모델로 저정보 토큰 삭제 (retain 0.5)"),
    ("presummary", "사전 요약", "위키 구축 때 만든 페이지 요약으로 과거 문서 대체"),
    ("rolling_summary(r=0.5)[sre=server_default]", "재귀 요약 r=0.5", "예산을 넘으면 오래된 턴을 요약 하나로 다시 씀"),
    ("window_budget(r=0.25)", "최근 창 r=0.25", "최근 턴부터 예산 25% 까지만 원문 유지, 나머지 버림"),
]

DOMAINS = [
    {
        "id": "fastapi",
        "name": "FastAPI",
        "desc": "FastAPI 공식 문서 → OpenWiki (영어)",
        "wiki": "data/openwiki/en",
        "evalset": "data/evalsets/multiturn-v2",
        "run": "results/runs/mt_20261128-173341",
    },
    {
        "id": "duckdb",
        "name": "DuckDB",
        "desc": "DuckDB 공식 문서 → OpenWiki (영어)",
        "wiki": "data/openwiki/duckdb-en",
        "evalset": "data/evalsets/duckdb-multiturn-v2",
        "run": None,  # 실험이 끝나면 run 폴더로 바꾼다
    },
]

SAMPLE_IDX = 0
GOALS = {"input_reduction_pct": 50, "retention_pct": 90}
# -----------------------------------------------------------------------------

METHOD_IDS = [m[0] for m in METHODS]


def method_stat(entry: dict) -> dict:
    a = entry["all"]
    return {
        "input_reduction_pct": a.get("input_reduction_pct"),
        "total_token_reduction_pct": a.get("total_token_reduction_pct"),
        "accuracy": a["accuracy"]["compressed"],
        "accuracy_none": a["accuracy"]["none"],
        "retention_pct": a.get("retention_pct"),
        "not_found_rate": a["not_found_rate"]["compressed"],
        "non_inferior": a["non_inferiority"]["non_inferior"],
        "n_pairs": a.get("n_pairs"),
    }


def load_stats(run: Path) -> dict:
    s = json.loads((run / "summary.json").read_text(encoding="utf-8"))
    stats = {name: method_stat(e) for name, e in s["compressors"].items()}
    # none 자체 행은 compressors 에 없으므로 기준선 값으로 만든다
    any_entry = next(iter(s["compressors"].values()))["all"]
    stats["none"] = {
        "input_reduction_pct": 0.0,
        "total_token_reduction_pct": 0.0,
        "accuracy": any_entry["accuracy"]["none"],
        "accuracy_none": any_entry["accuracy"]["none"],
        "retention_pct": 100.0,
        "not_found_rate": any_entry["not_found_rate"]["none"],
        "non_inferior": True,
        "n_pairs": any_entry.get("n_pairs"),
    }
    meta = {
        "run_id": run.name,
        "n_trials": s.get("n_trials"),
        "answer_model": "gpt-6-luna",
        "judge": list(s.get("judge_versions") or []),
    }
    return stats, meta


def load_trials(run: Path) -> dict:
    """(scenario, turn, method) -> 결과. SAMPLE_IDX 만."""
    out = {}
    with (run / "turn_trials.jsonl").open(encoding="utf-8") as f:
        for line in f:
            r = json.loads(line)
            if r.get("sample_idx") != SAMPLE_IDX or r["compressor"] not in METHOD_IDS:
                continue
            out[(r["scenario_id"], r["turn"], r["compressor"])] = {
                "resp": r.get("response") or "",
                "acc": r.get("answer_accuracy"),
                "facts": r.get("fact_satisfied") or [],
                "nf": bool(r.get("not_found")),
                "sf": bool(r.get("summary_failed")),
                "in": r.get("prompt_tokens") or r.get("input_tokens_est") or 0,
                "out": r.get("completion_tokens") or 0,
                "reas": r.get("reasoning_tokens") or 0,
                "cin": r.get("compress_llm_prompt_tokens") or 0,
                "cout": (r.get("compress_llm_completion_tokens") or 0),
                "hraw": r.get("history_tokens_raw") or 0,
                "hc": r.get("history_tokens_compressed") or 0,
                "ovf": r.get("overflow"),
            }
    return out


def load_scenarios(evalset: Path) -> list[dict]:
    scen = []
    for p in sorted(evalset.glob("*.json")):
        d = json.loads(p.read_text(encoding="utf-8"))
        if "turns" not in d:
            continue
        turns = []
        for t in d["turns"]:
            meta = t.get("fact_meta") or [{}] * len(t.get("key_facts", []))
            facts = [
                {"text": kf, "source": (m or {}).get("source"), "setup": "setup" in ((m or {}).get("tags") or [])}
                for kf, m in zip(t.get("key_facts", []), meta)
            ]
            turns.append({
                "turn": t["turn"],
                "turn_type": t.get("turn_type"),
                "type": t.get("type"),
                "question": t["question"],
                "answer": t.get("answer"),
                "facts": facts,
                "evidence": [
                    {k: e[k] for k in ("quote", "page", "user_turn", "fact_idx") if k in e}
                    for e in (t.get("evidence") or [])
                ],
                "pages": t.get("evidence_pages") or [],
                "depends_on": t.get("depends_on") or [],
            })
        scen.append({
            "id": d["scenario_id"],
            "title": d.get("title"),
            "topic": d.get("topic"),
            "bundle": d.get("bundle") or [],
            "turns": turns,
        })
    return scen


def main() -> None:
    domains = []
    for dom in DOMAINS:
        scen = load_scenarios(ROOT / dom["evalset"])
        stats, meta, trials = {}, None, {}
        if dom["run"]:
            run = ROOT / dom["run"]
            stats, meta = load_stats(run)
            trials = load_trials(run)
        for s in scen:
            for t in s["turns"]:
                t["results"] = {
                    m: trials[(s["id"], t["turn"], m)] for m in METHOD_IDS if (s["id"], t["turn"], m) in trials
                }
        domains.append({
            "id": dom["id"], "name": dom["name"], "desc": dom["desc"], "wiki": dom["wiki"],
            "evalset": dom["evalset"], "run": meta, "stats": stats, "scenarios": scen,
        })
        n_res = sum(len(t["results"]) for s in scen for t in s["turns"])
        print(f"{dom['name']}: 시나리오 {len(scen)}, 결과 {n_res}")

    data = {
        "best": BEST,
        "goals": GOALS,
        "methods": [{"id": i, "label": l, "desc": d} for i, l, d in METHODS],
        "domains": domains,
    }
    OUT.write_text(
        "// build_data.py 가 만든 파일. 직접 고치지 말고 스크립트의 CONFIG 를 고친 뒤 다시 만든다.\n"
        "window.DEMO_DATA = " + json.dumps(data, ensure_ascii=False, separators=(",", ":")) + ";\n",
        encoding="utf-8",
    )
    print(f"-> {OUT} ({OUT.stat().st_size / 1e6:.1f} MB)")


if __name__ == "__main__":
    main()
