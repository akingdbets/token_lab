"""
API 없이 근거 보존율 비교 (실험 A 0단계, 2026-12-02).

압축된 과거 기록 + 현재 턴 안에 각 key_fact 의 evidence 인용문이 남았는지 센다. 답변 LLM·채점 LLM 을 부르지 않는다.
임베딩만 로컬 Ollama bge-m3 (results/cache/embeddings.sqlite 캐시 재사용).

    python scripts/mt_evidence_retention.py                 # 네 도메인을 도메인마다 별도 프로세스로 동시에 돈다
    python scripts/mt_evidence_retention.py --domain kafka  # 한 도메인만

과거 기록: replay 와 같은 메시지. user = mt_answer_v2 틀의 user 메시지(문서 첨부 포함, 도메인 판 지시문과 user 틀은 같음),
assistant = 기준 궤적 답변(run 의 reference_grades.json 의 response: 기준 궤적 sample 0) 이 있으면 그것, 없으면 시나리오 answer
(answer_source 열에 기록; answer 는 길이가 달라 근사).

판정 (combos 5절과 같은 근사): 마크다운 기호·공백을 정규화하고 소문자로 바꾼 뒤 인용문이 그대로 있으면 kept,
4글자 이상 단어의 90% 이상이 있으면 form_only, 아니면 lost. 한 fact 에 인용문이 여럿이면 가장 나쁜 판정.
원문 기록(압축 전) + 현재 턴에서도 kept/form_only 가 아닌 fact 는 raw_missing 으로 따로 둔다 (집계에서 뺌).
현재 턴은 압축하지 않으므로 현재 턴에 있는 근거는 항상 남는다.

출력: results/offline/hybrid_recent/<domain>_facts.csv (fact 단위), <domain>_turns.csv (턴 단위: 토큰·overflow·R 구간·시간)
"""

from __future__ import annotations

import argparse
import csv
import glob
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

DOMAINS = {
    "fastapi": {"scenarios": "data/evalsets/multiturn-v2", "openwiki": "data/openwiki/en",
                "run": "results/runs/mt_20261128-173341"},
    "duckdb": {"scenarios": "data/evalsets/duckdb-multiturn-v2", "openwiki": "data/openwiki/duckdb-en",
               "run": "results/runs/mt_20261129-232442"},
    "kafka": {"scenarios": "data/evalsets/kafka-multiturn-v2", "openwiki": "data/openwiki/kafka-en", "run": None},
    # origin/experiment/springboot-multiturn-v2-frozen 에서 꺼낸 시나리오 (feature/springboot-multiturn 과 같음, git 제외 폴더)
    "springboot": {"scenarios": "results/offline/inputs/springboot-multiturn-v2-api", "openwiki": "data/openwiki/springboot-en",
                   "run": None},
}
CONDITIONS = ["query_select_hybrid", "per_message(rule)>query_select_hybrid",
              "query_select_hybrid_recent", "per_message(rule)>query_select_hybrid_recent"]
RATIOS = [0.25, 0.5]
OUT = ROOT / "results" / "offline" / "hybrid_recent"

_MD = re.compile(r"[*_`#>\[\]()|~]+")
_WS = re.compile(r"\s+")
_WORD = re.compile(r"[a-z0-9][a-z0-9._-]*[a-z0-9]|[a-z0-9]")


def norm(s: str) -> str:
    return _WS.sub(" ", _MD.sub(" ", s.lower())).strip()


def judge(quote: str, text_norm: str, words: set[str]) -> str:
    q = norm(quote)
    if not q or q in text_norm:
        return "kept"
    ws = [w for w in _WORD.findall(q) if len(w) >= 4]
    if ws and sum(w in words for w in ws) / len(ws) >= 0.9:
        return "form_only"
    return "lost"


RANK = {"kept": 0, "form_only": 1, "lost": 2}


def fact_status(quotes: list[str], text: str) -> str:
    tn = norm(text)
    words = set(_WORD.findall(tn))
    return max((judge(q, tn, words) for q in quotes), key=RANK.get, default="lost")


def run_domain(domain: str) -> None:
    spec = DOMAINS[domain]
    os.environ["OPENWIKI_DIR"] = str(ROOT / spec["openwiki"])
    os.environ["TOKENIZER"] = "tiktoken:o200k_base"
    sys.path.insert(0, str(ROOT / "src"))
    from corpus import load_corpus
    from llm import count_tokens
    from multiturn.history_compressors import OllamaEmbedder, get_history_compressor
    from multiturn.history_compressors.budget import history_tokens
    from multiturn.prompt import load_mt_prompt

    corpus = load_corpus()
    prompt = load_mt_prompt("v2")
    files = sorted(glob.glob(str(ROOT / spec["scenarios"] / "*.json")))
    scenarios = [json.load(open(f, encoding="utf-8")) for f in files]
    scenarios = [s for s in scenarios if s.get("schema_version") == 2]
    refs = {}
    if spec["run"] and (ROOT / spec["run"] / "reference_grades.json").exists():
        refs = json.loads((ROOT / spec["run"] / "reference_grades.json").read_text(encoding="utf-8"))

    _cache: dict[str, int] = {}

    def count(t: str) -> int:
        n = _cache.get(t)
        if n is None:
            n = count_tokens(t)
            if len(_cache) < 200_000:
                _cache[t] = n
        return n

    emb = OllamaEmbedder()
    comps = {(c, r): get_history_compressor(f"{c}(r={r})", token_counter=count, embedder=emb)
             for c in CONDITIONS for r in RATIOS}

    OUT.mkdir(parents=True, exist_ok=True)
    ff = open(OUT / f"{domain}_facts.csv", "w", newline="", encoding="utf-8")
    tf = open(OUT / f"{domain}_turns.csv", "w", newline="", encoding="utf-8")
    fw = csv.writer(ff)
    tw = csv.writer(tf)
    fw.writerow(["domain", "scenario_id", "turn", "turn_type", "condition", "ratio", "fact_idx", "source", "setup",
                 "evidence_kind", "status", "raw_status", "answer_source"])
    tw.writerow(["domain", "scenario_id", "turn", "turn_type", "condition", "ratio", "budget", "raw_hist_tokens",
                 "comp_hist_tokens", "current_tokens", "overflow", "recent_tokens", "recent_selected",
                 "recent_doc_sel", "recent_doc_total", "compress_sec", "answer_source"])
    t_start = time.time()
    for si, s in enumerate(scenarios):
        sid = s["scenario_id"]
        users = [prompt.user_message(t, corpus) for t in s["turns"]]
        ref = refs.get(sid, {})
        answers, src = [], []
        for t in s["turns"]:
            r = ref.get(str(t["turn"]))
            if r and r.get("response"):
                answers.append(r["response"])
                src.append("reference")
            else:
                answers.append(t["answer"])
                src.append("scenario_answer")
        for k, t in enumerate(s["turns"]):
            history = [{"role": "system", "content": prompt.system}]
            for j in range(k):
                history += [{"role": "user", "content": users[j]}, {"role": "assistant", "content": answers[j]}]
            cur = users[k]
            asrc = "reference" if all(x == "reference" for x in src[:k]) else "scenario_answer"
            raw_text = "\n".join(m["content"] for m in history[1:]) + "\n" + cur
            meta = t.get("fact_meta") or [{}] * len(t["key_facts"])
            quotes: dict[int, list[tuple[str, str]]] = {}
            for e in t.get("evidence") or []:
                kind = "user" if "user_turn" in e else "page"
                quotes.setdefault(e["fact_idx"], []).append((e["quote"], kind))
            raw_status = {fi: fact_status([q for q, _ in qs], raw_text) for fi, qs in quotes.items()}
            raw_hist = history_tokens(history[1:], count)
            cur_tok = count(cur)
            # R 구간은 recent 압축기 info 로 정하고 같은 (rule 여부, 비율) 의 hybrid 에도 쓴다 (turns.csv 의 recent_tokens)
            for (c, r), comp in comps.items():
                t0 = time.perf_counter()
                res = comp.compress_history(history, cur)
                dt = time.perf_counter() - t0
                past = res.messages[1:-1]
                text = "\n".join(m["content"] for m in past) + "\n" + cur
                info = res.info
                rt = info.get("recent_tokens")       # hybrid 행은 비움: 분석에서 같은 (rule 여부, 비율) recent 행 값을 쓴다
                tw.writerow([domain, sid, k, t["turn_type"], c, r, info.get("history_budget"), raw_hist,
                             history_tokens(past, count), cur_tok, info.get("overflow"), rt,
                             info.get("recent_selected"), info.get("recent_doc_units_selected"),
                             info.get("recent_doc_units_total"), round(dt, 3), asrc])
                for fi, qs in sorted(quotes.items()):
                    m = meta[fi] if fi < len(meta) else {}
                    kinds = "+".join(sorted({kd for _, kd in qs}))
                    fw.writerow([domain, sid, k, t["turn_type"], c, r, fi, m.get("source", ""),
                                 "setup" in (m.get("tags") or []), kinds, fact_status([q for q, _ in qs], text),
                                 raw_status[fi], asrc])
        ff.flush()
        tf.flush()
        print(f"[{domain}] {si + 1}/{len(scenarios)} {sid} 완료 ({time.time() - t_start:.0f}초, 임베딩 {emb.stats})",
              flush=True)
    ff.close()
    tf.close()
    print(f"[{domain}] 끝 ({time.time() - t_start:.0f}초)", flush=True)


def main():
    global OUT, CONDITIONS
    ap = argparse.ArgumentParser()
    ap.add_argument("--domain", choices=list(DOMAINS))
    ap.add_argument("--conditions", help="쉼표로 나눈 압축기 이름 (비율 없이). 기본은 0단계 4조건")
    ap.add_argument("--out", help="결과 폴더 이름 (results/offline/ 아래). 기본 hybrid_recent")
    a = ap.parse_args()
    if a.conditions:
        CONDITIONS = [c.strip() for c in a.conditions.split(",") if c.strip()]
    if a.out:
        OUT = ROOT / "results" / "offline" / a.out
    if a.domain:
        run_domain(a.domain)
        return
    extra = (["--conditions", a.conditions] if a.conditions else []) + (["--out", a.out] if a.out else [])
    procs = []
    for d in DOMAINS:
        OUT.mkdir(parents=True, exist_ok=True)
        log = open(OUT / f"{d}.log", "w", encoding="utf-8")
        procs.append((d, subprocess.Popen([sys.executable, __file__, "--domain", d, *extra], stdout=log,
                                          stderr=subprocess.STDOUT, env={**os.environ, "PYTHONIOENCODING": "utf-8"})))
    bad = [d for d, p in procs if p.wait() != 0]
    print("실패:", bad if bad else "없음")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
