"""
시연 사이트용 data.js 만들기.

    python demo/build_data.py
    (run 폴더가 다른 곳에 있으면)  TOKENLAB_RESULTS=<results 폴더> python demo/build_data.py

실험 결과와 평가셋(data/evalsets/<이름>/*.json)을 읽어 demo/data.js (window.DEMO_DATA) 하나로 묶는다.
index.html 은 이 파일만 읽으므로, 실험이 끝나면 아래 CONFIG 만 고치고 이 스크립트를 다시 돌리면 된다.

- METHODS: 채팅에서 고를 수 있는 압축기 (순서대로 칩이 나온다). id 는 summary.json 의 압축기 이름 그대로.
  지금은 FROZEN_SET (docs/experiments/FROZEN_SET.md) 의 10조건이다. 모든 도메인이 같은 10조건으로 돌았다.
- BEST: "최적" 으로 강조할 압축기 id.
- DOMAINS: 도메인마다 평가셋 폴더와 결과 출처. 결과는 아래 순서로 찾고, 처음 찾은 것을 쓴다.
    1. runs: results 폴더 아래 run 폴더 후보 (summary.json + turn_trials.jsonl). 답변 원문·채점·토큰이 모두 나온다.
    2. metrics: 저장소에 들어 있는 trial 단위 지표 (답변 원문 없음). 채점·토큰은 실제 값, 답변 자리는 기준 답안.
    3. report: 결과 문서의 조건별 집계만. 채팅 답변 자리는 기준 답안, 오른쪽 기법 비교만 실제 값.
  run 폴더를 구해 오면 results/runs/ 에 넣고 다시 돌리기만 하면 1번으로 바뀐다.
- SAMPLE_IDX: 반복 측정 중 화면에 보여줄 sample. 정확도·토큰 표는 전체 집계를 그대로 쓴다.
"""
from __future__ import annotations

import gzip
import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RESULTS = Path(os.environ.get("TOKENLAB_RESULTS") or ROOT / "results")
OUT = Path(__file__).resolve().parent / "data.js"

# ----------------------------------------------------------------------------- CONFIG
# 다섯 도메인 모두에서 정확도 유지 확인을 통과하고 입력을 약 67% 줄인 조건 (FastAPI·DuckDB·Kafka·Spring Boot·Wikivoyage)
BEST = "per_message(rule)>query_select_hybrid(r=0.25)"

METHODS = [
    # (id, 화면 이름, 한 줄 설명)
    ("none", "원본", "압축하지 않은 전체 대화 기록 (기준선)"),
    (BEST, "규칙+하이브리드 r=0.25", "규칙 정제(형식 잡음·중복 제거) 뒤, 질문과 관련된 과거 조각만 BM25+임베딩으로 골라 예산 25% 안에 담음"),
    ("per_message(rule)>query_select_hybrid(r=0.5)", "규칙+하이브리드 r=0.5", "규칙 정제 뒤 하이브리드 선택, 예산 50%"),
    ("per_message(rule)>query_select_hybrid_keep_user(r=0.25)", "규칙+발화 보존 r=0.25", "규칙 정제 → 하이브리드 선택, 사용자 발화는 원문 그대로 보존 (예산 25%)"),
    ("per_message(rule)>query_select_hybrid_keep_user(r=0.5)", "규칙+발화 보존 r=0.5", "규칙 정제 → 하이브리드 선택, 사용자 발화 원문 보존 (예산 50%)"),
    ("query_select_hybrid(r=0.25)", "하이브리드 r=0.25", "질문과 관련된 과거 조각만 BM25+임베딩으로 골라 예산 25% 안에 담음"),
    ("query_select_hybrid(r=0.5)", "하이브리드 r=0.5", "하이브리드 선택, 예산 50%"),
    ("per_message(rule)>summary_keep_user(r=0.25)[sre=server_default]", "규칙+요약 r=0.25", "규칙 정제 → 예산을 넘는 과거를 LLM 요약 하나로, 사용자 발화는 원문 보존 (예산 25%)"),
    ("per_message(rule)>summary_keep_user(r=0.5)[sre=server_default]", "규칙+요약 r=0.5", "규칙 정제 → 과거를 LLM 요약으로, 사용자 발화 원문 보존 (예산 50%)"),
    ("window_budget(r=0.5)", "최근 창 r=0.5", "최근 턴부터 예산 50% 까지만 원문 유지, 나머지 버림 (하한 기준선)"),
]

BASELINES = "docs/analysis/wikivoyage-experiment/domain_baselines.json"  # 도메인별 10조건 집계 (보고서 값)

DOMAINS = [
    {
        "id": "fastapi", "name": "FastAPI", "desc": "FastAPI 공식 문서 → OpenWiki (영어)",
        "wiki": "data/openwiki/en", "evalset": "data/evalsets/multiturn-v2",
        "runs": ["runs/mt_20261128-173341"],
    },
    {
        "id": "duckdb", "name": "DuckDB", "desc": "DuckDB 공식 문서 → OpenWiki (영어)",
        "wiki": "data/openwiki/duckdb-en", "evalset": "data/evalsets/duckdb-multiturn-v2",
        "runs": ["runs/mt_20261129-232442"],
        "report": {"baseline": "DuckDB", "doc": "docs/results/multiturn_v2_duckdb.md", "run_id": "mt_20261129-232442", "n_trials": 7340},
    },
    {
        "id": "kafka", "name": "Kafka", "desc": "Apache Kafka 공식 문서 → OpenWiki (영어)",
        "wiki": "data/openwiki/kafka-en", "evalset": "data/evalsets/kafka-multiturn-v2",
        "runs": ["runs/mt_20261130-145322"],
        "report": {"baseline": "Kafka", "doc": "docs/results/kafka_multiturn_v2_frozen.md", "run_id": "mt_20261130-145322", "n_trials": 7280},
    },
    {
        "id": "springboot", "name": "Spring Boot", "desc": "Spring Boot 공식 문서 → OpenWiki (영어)",
        "wiki": "data/openwiki/springboot-en", "evalset": "data/evalsets/springboot-multiturn-v2-api",
        "runs": ["runs/mt_20261201-014700"],
        "report": {"baseline": "Spring Boot", "doc": "docs/results/springboot_multiturn_v2_frozen.md", "run_id": "mt_20261201-014700", "n_trials": 7640},
    },
    {
        "id": "wikivoyage", "name": "Wikivoyage", "desc": "Wikivoyage 여행 안내서 → OpenWiki (영어)",
        "wiki": "data/openwiki/wikivoyage-en", "evalset": "data/evalsets/wikivoyage-multiturn-v2",
        "runs": ["runs/wikivoyage_20261203_formal", "wikivoyage_compression_20261203_ce80caeb", "wikivoyage_formal_20261203"],
        "metrics": {
            "trials": "docs/analysis/wikivoyage-experiment/trial_metrics.jsonl.gz",
            "summary": "docs/analysis/wikivoyage-experiment/result_summary.json",
            "doc": "docs/results/wikivoyage_multiturn_v2_frozen.md",
        },
    },
]

SAMPLE_IDX = 0
GOALS = {"input_reduction_pct": 50, "retention_pct": 90}
# -----------------------------------------------------------------------------

METHOD_IDS = [m[0] for m in METHODS]
# domain_baselines.json 의 줄임 이름 → 압축기 id
CODES = {
    "N": "none", "W50": "window_budget(r=0.5)",
    "H25": "query_select_hybrid(r=0.25)", "H50": "query_select_hybrid(r=0.5)",
    "R25": "per_message(rule)>query_select_hybrid(r=0.25)", "R50": "per_message(rule)>query_select_hybrid(r=0.5)",
    "K25": "per_message(rule)>query_select_hybrid_keep_user(r=0.25)", "K50": "per_message(rule)>query_select_hybrid_keep_user(r=0.5)",
    "S25": "per_message(rule)>summary_keep_user(r=0.25)[sre=server_default]",
    "S50": "per_message(rule)>summary_keep_user(r=0.5)[sre=server_default]",
}


def read_json(p: Path):
    return json.loads(p.read_text(encoding="utf-8"))


def method_stat(a: dict) -> dict:
    """summary.json 의 compressors[x]['all'] (또는 같은 모양의 conditions[x]) 에서."""
    nf = a.get("not_found_rate") or {}
    return {
        "input_reduction_pct": a.get("input_reduction_pct"),
        "total_token_reduction_pct": a.get("total_token_reduction_pct"),
        "accuracy": a["accuracy"]["compressed"],
        "accuracy_none": a["accuracy"]["none"],
        "retention_pct": a.get("retention_pct"),
        "not_found_rate": nf.get("compressed"),
        "non_inferior": (a.get("non_inferiority") or {}).get("non_inferior"),
        "n_pairs": a.get("n_pairs"),
    }


def stats_from_conditions(conds: dict) -> dict:
    stats = {name: method_stat(e.get("all", e)) for name, e in conds.items()}
    # none 자체 행은 없으므로 기준선 값으로 만든다
    any_entry = next(iter(conds.values()))
    any_entry = any_entry.get("all", any_entry)
    stats["none"] = {
        "input_reduction_pct": 0.0, "total_token_reduction_pct": 0.0,
        "accuracy": any_entry["accuracy"]["none"], "accuracy_none": any_entry["accuracy"]["none"],
        "retention_pct": 100.0, "not_found_rate": (any_entry.get("not_found_rate") or {}).get("none"),
        "non_inferior": True, "n_pairs": any_entry.get("n_pairs"),
    }
    return stats


def stats_from_baseline(name: str) -> dict:
    m = read_json(ROOT / BASELINES)["domains"][name]["metrics"]
    acc_none = m["N"]["accuracy"]
    return {
        CODES[code]: {
            "input_reduction_pct": v.get("input_reduction_pct"),
            "total_token_reduction_pct": v.get("total_token_reduction_pct"),
            "accuracy": v.get("accuracy"),
            "accuracy_none": acc_none,
            "retention_pct": v.get("retention_pct"),
            "not_found_rate": None,
            "non_inferior": True if code == "N" else (v.get("non_inferiority") or {}).get("non_inferior"),
            "n_pairs": None,
        }
        for code, v in m.items()
    }


def trial_rows(lines, with_resp: bool) -> dict:
    """(scenario, turn, method) -> 결과. SAMPLE_IDX 만."""
    out = {}
    for line in lines:
        r = json.loads(line)
        if r.get("sample_idx") != SAMPLE_IDX or r["compressor"] not in METHOD_IDS:
            continue
        out[(r["scenario_id"], r["turn"], r["compressor"])] = {
            "resp": (r.get("response") or "") if with_resp else None,
            "acc": r.get("answer_accuracy"),
            "facts": r.get("fact_satisfied") or [],
            "nf": bool(r.get("not_found")),
            "sf": bool(r.get("summary_failed")),
            "in": r.get("prompt_tokens") or r.get("input_tokens_est") or 0,
            "out": r.get("completion_tokens") or 0,
            "reas": r.get("reasoning_tokens") or 0,
            "cin": r.get("compress_llm_prompt_tokens") or 0,
            "cout": r.get("compress_llm_completion_tokens") or 0,
            "hraw": r.get("history_tokens_raw") or 0,
            "hc": r.get("history_tokens_compressed") or 0,
            "ovf": r.get("overflow"),
        }
    return out


def load_results(dom: dict):
    """(stats, meta, trials). 찾은 출처에 따라 meta['source'] 가 trials / metrics / report."""
    for rel in dom.get("runs", []):
        run = RESULTS / rel
        if (run / "summary.json").exists() and (run / "turn_trials.jsonl").exists():
            s = read_json(run / "summary.json")
            with (run / "turn_trials.jsonl").open(encoding="utf-8") as f:
                trials = trial_rows(f, True)
            meta = {"source": "trials", "run_id": run.name, "n_trials": s.get("n_trials"),
                    "answer_model": "gpt-6-luna", "judge": list(s.get("judge_versions") or [])}
            return stats_from_conditions(s["compressors"]), meta, trials
    if "metrics" in dom:
        mt = dom["metrics"]
        s = read_json(ROOT / mt["summary"])
        with gzip.open(ROOT / mt["trials"], "rt", encoding="utf-8") as f:
            trials = trial_rows(f, False)
        with gzip.open(ROOT / mt["trials"], "rt", encoding="utf-8") as f:
            run_id = json.loads(f.readline()).get("run_id")
        meta = {"source": "metrics", "run_id": run_id, "n_trials": s.get("n_trials"),
                "answer_model": "gpt-6-luna", "judge": ["fact_judge_v3"], "doc": mt["doc"]}
        return stats_from_conditions(s["conditions"]), meta, trials
    if "report" in dom:
        rp = dom["report"]
        meta = {"source": "report", "run_id": rp["run_id"], "n_trials": rp["n_trials"],
                "answer_model": "gpt-6-luna", "judge": ["fact_judge_v3"], "doc": rp["doc"]}
        return stats_from_baseline(rp["baseline"]), meta, {}
    return {}, None, {}


def load_scenarios(evalset: Path) -> list[dict]:
    scen = []
    for p in sorted(evalset.glob("*.json")):
        d = read_json(p)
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
        stats, meta, trials = load_results(dom)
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
        missing = [m for m in METHOD_IDS if stats and m not in stats]
        src = meta["source"] if meta else "없음"
        print(f"{dom['name']}: 시나리오 {len(scen)}, 턴 결과 {n_res}, 출처 {src}" + (f", 집계 빠짐 {missing}" if missing else ""))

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
