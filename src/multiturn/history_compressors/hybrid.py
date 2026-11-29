"""
query_select_hybrid: 현재 질문으로 과거 조각을 BM25 + 임베딩(bge-m3) 코사인 유사도를 합친 점수로 고른다.

query_select(budget.py) 와 같은 규칙
    - 예산: 절대 토큰 또는 비율(r=0.5: 그 턴 원본 과거 기록의 50%)
    - 최근 keep_recent 턴은 원문으로 남기고, 나머지 턴의 조각(_units_of_turn: 문장·코드·Q/A)을 점수 순으로 예산까지 고른다
    - 고른 조각은 원래 순서대로 <selected_history> 메시지 하나에 넣는다 (어느 턴에서 왔는지 표시)
    - 받는 것: 현재 질문, 과거 기록, 예산, 토큰 카운터. 정답·key_facts·evidence·turn_type·depends_on 은 받지 않는다
다른 점
    - 점수 = w_bm25 × minmax(BM25) + w_emb × minmax(cos(질문, 조각)). 기본 0.5 : 0.5 (--hybrid-bm25-weight)
    - query_select 는 BM25 점수가 0 보다 큰 조각만 후보로 둔다. hybrid 는 모든 조각이 후보다 (임베딩 점수가 있으므로)
    - 질의 = 현재 질문만 (직전 질문을 붙이는 변형은 측정에서 근거가 줄어 넣지 않는다, scratch/feasibility/REPORT.md)

임베딩
    OllamaEmbedder: Ollama /api/embed (CFG.embed_base_url, CFG.embed_model = bge-m3). 단위 벡터로 정규화해 둔다.
    같은 (모델, 텍스트) 는 한 번만 계산한다: 메모리 캐시 + 디스크 캐시(results/cache/embeddings.sqlite, --resume 때도 재사용).
    sample 이 달라도 기록이 같으면 같은 결과다 (결정적).

조합 (2026-11-29, 모두 위 규칙을 따르고 예산은 원래 기록 기준)
    query_select_hybrid_keep_user   과거 사용자 발화(질문 줄: 질문, 사용자가 정한 값·변경)는 항상 원문으로 남기고
                                    (예산에 포함), 문서 조각과 assistant 답변에서만 hybrid 로 고른다.
                                    주의: "사용자 발화 보존" 과 "질문·답변 조각 분리"(Q/A 한 조각 -> 답변만 한 조각)가 함께 바뀐다.
    query_select_hybrid_lingua      남은 예산의 1.4배(고정, LINGUA_OVERSELECT)까지 hybrid 로 고른 뒤, 고른 문서 조각에만
                                    llmlingua2 를 적용해 예산까지 줄인다 (Q/A 조각·최근 턴은 그대로). 보호 식별자는 현재 질문에서.
                                    그래도 예산을 넘으면 점수가 낮은 조각부터 뺀다 (뺀 수를 info 에 기록).
    query_select_hybrid_qexp1       검색 질의 = 현재 질문 + 직전 1턴의 사용자 질문 (문자열만 붙임)
    per_message(rule)>... 체인으로 rule 을 앞에 붙일 수 있다.
"""

from __future__ import annotations

import hashlib
import json
import math
import sqlite3
import threading
from pathlib import Path

from multiturn.history_compressors.base import HistoryResult, split_turns
from multiturn.history_compressors.budget import (
    BudgetCompressor, _ratio_extra, _units_of_turn, budget_info, history_tokens, question_of, render_selected,
)


class EmbeddingError(RuntimeError):
    """임베딩 서버 호출 실패. 원문이나 BM25 만으로 대체하지 않는다."""


class OllamaEmbedder:
    """bge-m3 임베딩 (Ollama). embed_many 는 단위 벡터 목록을 돌려준다. 스레드 안전."""

    def __init__(self, base_url: str | None = None, model: str | None = None, ctx: int | None = None,
                 cache_path: str | Path | None = None, batch: int = 32, timeout: int = 600):
        from config import CFG
        self.base_url = (base_url or CFG.embed_base_url).rstrip("/")
        self.model = model or CFG.embed_model
        self.ctx = ctx or CFG.embed_ctx
        self.batch, self.timeout = batch, timeout
        self.cache_path = Path(cache_path) if cache_path else CFG.results_dir / "cache" / "embeddings.sqlite"
        self._mem: dict[str, list[float]] = {}
        self._lock = threading.Lock()          # 캐시·디스크 쓰기
        self._call_lock = threading.Lock()     # 서버 호출은 한 번에 하나 (CPU 임베딩이라 동시 호출해도 빨라지지 않음)
        self.stats = {"calls": 0, "texts_embedded": 0, "disk_hits": 0}
        self._db_conn = None

    def _db(self):
        if self._db_conn is None:
            self.cache_path.parent.mkdir(parents=True, exist_ok=True)
            self._db_conn = sqlite3.connect(self.cache_path, timeout=30, check_same_thread=False)
            self._db_conn.execute("CREATE TABLE IF NOT EXISTS emb (key TEXT PRIMARY KEY, model TEXT, vec TEXT NOT NULL)")
            self._db_conn.commit()
        return self._db_conn

    def _key(self, text: str) -> str:
        return hashlib.sha256(json.dumps([self.model, text], ensure_ascii=False).encode("utf-8")).hexdigest()

    def _request(self, texts: list[str]) -> list[list[float]]:
        """연결 오류·HTTP 오류는 requests 예외 그대로 올린다 (replay 의 with_backoff 가 다시 부른다)."""
        import requests
        r = requests.post(f"{self.base_url}/api/embed",
                          json={"model": self.model, "input": texts, "truncate": False,
                                "options": {"num_ctx": self.ctx}}, timeout=self.timeout)
        r.raise_for_status()
        vecs = r.json().get("embeddings")
        if not isinstance(vecs, list) or len(vecs) != len(texts):
            raise EmbeddingError(f"임베딩 응답 형식이 다릅니다 ({self.base_url}, {self.model}): {len(vecs or [])}/{len(texts)}")
        return vecs

    def embed_many(self, texts: list[str]) -> list[list[float]]:
        with self._lock:
            missing = [t for t in dict.fromkeys(texts) if t not in self._mem]
            if missing:
                db = self._db()
                for t in missing:
                    row = db.execute("SELECT vec FROM emb WHERE key = ?", (self._key(t),)).fetchone()
                    if row:
                        self._mem[t] = json.loads(row[0])
                        self.stats["disk_hits"] += 1
            todo = [t for t in dict.fromkeys(texts) if t not in self._mem]
        for i in range(0, len(todo), self.batch):
            chunk = todo[i:i + self.batch]
            with self._call_lock:
                chunk = [t for t in chunk if t not in self._mem]        # 기다리는 동안 다른 스레드가 만들었을 수 있다
                if not chunk:
                    continue
                vecs = self._request(chunk)
                self.stats["calls"] += 1
                self.stats["texts_embedded"] += len(chunk)
            with self._lock:
                db = self._db()
                for t, v in zip(chunk, vecs):
                    n = math.sqrt(sum(x * x for x in v)) or 1.0
                    unit = [x / n for x in v]
                    self._mem[t] = unit
                    db.execute("INSERT OR IGNORE INTO emb VALUES (?, ?, ?)", (self._key(t), self.model, json.dumps(unit)))
                db.commit()
        return [self._mem[t] for t in texts]

    def config(self) -> dict:
        return {"backend": "ollama", "base_url": self.base_url, "model": self.model, "ctx": self.ctx,
                "cache": str(self.cache_path)}


def minmax(xs: list[float]) -> list[float]:
    lo, hi = min(xs), max(xs)
    return [0.0 if hi == lo else (x - lo) / (hi - lo) for x in xs]


def select_hybrid(question: str, past: list[dict], budget: int, token_counter, embedder, keep_recent: int = 1,
                  w_bm25: float = 0.5) -> tuple[list[dict], dict]:
    """현재 질문과 과거 기록·예산·토큰 카운터·임베더만 받아 기록을 고른다 (정답·key_facts 를 받지 않음)."""
    from compressors.question_preserve import bm25

    w_emb = 1.0 - w_bm25
    turns = split_turns(past)
    recent = turns[len(turns) - keep_recent:] if keep_recent else []
    older = turns[:len(turns) - len(recent)]
    recent_msgs = [m for t in recent for m in t]
    remaining = budget - history_tokens(recent_msgs, token_counter)
    cands = [u for i, t in enumerate(older) for u in _units_of_turn(i, t)]
    info = {"candidates": len(cands), "selected": 0, "hybrid_bm25_weight": w_bm25}
    if not cands or remaining <= 0:
        return recent_msgs, info
    text, spans, pos = "", [], 0
    for u in cands:
        spans.append((pos, pos + len(u["text"]), u["kind"]))
        text += u["text"] + "\n"
        pos = len(text)
    b = bm25(question, text, spans)
    vecs = embedder.embed_many([u["text"] for u in cands] + [question])
    qv, uv = vecs[-1], vecs[:-1]
    cos = [sum(a * c for a, c in zip(qv, v)) for v in uv]
    score = [w_bm25 * x + w_emb * y for x, y in zip(minmax(b), minmax(cos))]
    ranked = sorted(range(len(cands)), key=lambda i: (-score[i], i))
    chosen: list[dict] = []
    for i in ranked:
        trial = chosen + [cands[i]]
        if token_counter(render_selected(trial)) <= remaining:
            chosen = trial
    info["selected"] = len(chosen)
    if not chosen:
        return recent_msgs, info
    # render_selected 는 조각을 원래 순서(턴, 위치)대로 놓는다
    return [{"role": "user", "content": render_selected(chosen)}] + recent_msgs, info


class QuerySelectHybrid(BudgetCompressor):
    family = "query_select_hybrid"

    def __init__(self, budget=None, keep_recent: int = 1, token_counter=None, ratio=None, embedder=None,
                 bm25_weight: float = 0.5):
        super().__init__(budget, keep_recent, token_counter, ratio=ratio)
        if not 0.0 <= bm25_weight <= 1.0:
            raise ValueError("hybrid_bm25_weight 는 0 이상 1 이하")
        self.embedder = embedder if embedder is not None else OllamaEmbedder()
        self.bm25_weight = bm25_weight

    def config(self):
        cfg = getattr(self.embedder, "config", None)
        return {**super().config(), "bm25_weight": self.bm25_weight, "embedding_weight": round(1 - self.bm25_weight, 6),
                "embedder": cfg() if callable(cfg) else None}

    def compress_past(self, past, current_user, budget_tokens, state):
        budget = self.effective_budget(past)
        msgs, sel = select_hybrid(question_of(current_user), past, budget, self.count, self.embedder,
                                  self.keep_recent, self.bm25_weight)
        return HistoryResult(messages=msgs, info=budget_info(msgs, budget, self.count, **sel, **_ratio_extra(self, budget)))


# ---------------- 조합 (keep_user / lingua / qexp1) ----------------

LINGUA_OVERSELECT = 1.4         # hybrid>llmlingua2: 남은 예산의 몇 배까지 고를지 (고정값, 튜닝하지 않음)


def _hybrid_scores(question: str, cands: list[dict], embedder, w_bm25: float) -> list[float]:
    from compressors.question_preserve import bm25
    text, spans, pos = "", [], 0
    for u in cands:
        spans.append((pos, pos + len(u["text"]), u["kind"]))
        text += u["text"] + "\n"
        pos = len(text)
    b = bm25(question, text, spans)
    vecs = embedder.embed_many([u["text"] for u in cands] + [question])
    qv, uv = vecs[-1], vecs[:-1]
    cos = [sum(a * c for a, c in zip(qv, v)) for v in uv]
    return [w_bm25 * x + (1.0 - w_bm25) * y for x, y in zip(minmax(b), minmax(cos))]


def _split_units(turn_idx: int, turn: list[dict]) -> tuple[dict, list[dict]]:
    """keep_user 용: (질문 조각, [문서 조각..., 답변 조각]). 질문은 항상 남기고 나머지만 고른다."""
    units = _units_of_turn(turn_idx, turn)
    user = next((m["content"] for m in turn if m["role"] == "user"), "")
    answer = "\n".join(m["content"] for m in turn if m["role"] == "assistant").strip()
    docs = [u for u in units if u["kind"] != "qa"]
    q = {"turn": turn_idx, "order": -1, "kind": "question", "label": "Q",
         "text": f"[turn {turn_idx} · Q] {question_of(user)}"}
    a = {"turn": turn_idx, "order": 10 ** 6, "kind": "answer", "label": "A", "text": f"[turn {turn_idx} · A] {answer}"}
    return q, docs + ([a] if answer else [])


def _greedy(ranked: list[int], cands: list[dict], fixed: list[dict], limit: int, token_counter) -> list[dict]:
    chosen: list[dict] = []
    for i in ranked:
        trial = chosen + [cands[i]]
        if token_counter(render_selected(fixed + trial)) <= limit:
            chosen = trial
    return chosen


def select_hybrid_combo(question: str, past: list[dict], budget: int, token_counter, embedder, keep_recent: int = 1,
                        w_bm25: float = 0.5, mode: str = "keep_user", lingua=None) -> tuple[list[dict], dict]:
    """조합 선택. 받는 것은 select_hybrid 와 같다 (정답·key_facts 를 받지 않음). mode: keep_user | lingua | qexp1.
    lingua: 문서 조각 텍스트를 줄이는 함수 (text, rate, question) -> text (기본은 llmlingua2)."""
    turns = split_turns(past)
    recent = turns[len(turns) - keep_recent:] if keep_recent else []
    older = turns[:len(turns) - len(recent)]
    recent_msgs = [m for t in recent for m in t]
    remaining = budget - history_tokens(recent_msgs, token_counter)
    info = {"combo": mode, "hybrid_bm25_weight": w_bm25, "candidates": 0, "selected": 0}
    query = question
    if mode == "qexp1":
        prev_user = next((m["content"] for m in reversed(past) if m["role"] == "user"), None)
        if prev_user is not None:
            query = f"{question} {question_of(prev_user)}"
        info["query"] = query
    fixed: list[dict] = []
    if mode == "keep_user":
        split = [_split_units(i, t) for i, t in enumerate(older)]
        fixed = [q for q, _ in split]
        cands = [u for _, us in split for u in us]
        info["kept_user_turns"] = len(fixed)
        info["kept_user_tokens"] = token_counter(render_selected(fixed)) if fixed else 0
    else:
        cands = [u for i, t in enumerate(older) for u in _units_of_turn(i, t)]
    info["candidates"] = len(cands)
    if not cands and not fixed:
        return recent_msgs, info
    if remaining <= 0 or not cands:
        # keep_user: 최근 1턴만으로 예산을 넘어도 과거 사용자 질문 줄은 항상 남긴다 (예산 초과 -> overflow 로 표시됨)
        if fixed:
            return [{"role": "user", "content": render_selected(fixed)}] + recent_msgs, info
        return recent_msgs, info
    score = _hybrid_scores(query, cands, embedder, w_bm25)
    ranked = sorted(range(len(cands)), key=lambda i: (-score[i], i))
    if mode != "lingua":
        chosen = _greedy(ranked, cands, fixed, remaining, token_counter)
        info["selected"] = len(chosen)
        sel = fixed + chosen
        if not sel:
            return recent_msgs, info
        return [{"role": "user", "content": render_selected(sel)}] + recent_msgs, info

    # lingua: 1.4배로 고르고, 문서 조각만 줄여 예산을 맞춘다
    over = int(remaining * LINGUA_OVERSELECT)
    chosen = _greedy(ranked, cands, [], over, token_counter)
    info["selected_before_lingua"] = len(chosen)
    rank_of = {id(cands[i]): r for r, i in enumerate(ranked)}
    lingua = lingua or _llmlingua2_shrink
    cache: dict = {}

    def groups_of(units):
        g: dict = {}
        for u in sorted((u for u in units if u["kind"] != "qa"), key=lambda u: (u["turn"], u["order"])):
            g.setdefault((u["turn"], u["label"]), []).append(u)
        return g

    def build(units, rate):
        out = [u for u in units if u["kind"] == "qa"]
        for (t, label), us in groups_of(units).items():
            text = "\n".join(u["text"] for u in us)
            if rate < 1.0:
                key = (text, round(rate, 4))
                if key not in cache:
                    cache[key] = lingua(text, rate, question)
                text = cache[key]
            out.append({"turn": t, "order": us[0]["order"], "kind": "prose", "label": label, "text": text})
        return out

    def doc_text_tokens(units):
        return sum(token_counter(u["text"]) for u in units if u["kind"] != "qa")

    # 1) 목표 비율로 한 번 줄이고, 2) 넘치면 넘친 만큼 비율을 낮춰 최대 2번 다시 줄인다 (llmlingua2 는 보호 규칙 때문에
    #    요청한 비율보다 덜 줄이는 일이 많다), 3) 그래도 넘치면 점수가 낮은 조각부터 뺀다 (비율은 고정, 바뀐 묶음만 다시 줄임)
    raw_docs = doc_text_tokens(chosen)
    total_raw = token_counter(render_selected(chosen)) if chosen else 0
    overhead = total_raw - raw_docs                      # 머리줄·Q/A 조각 (줄이지 않는 부분)
    target = remaining - overhead
    rate = 1.0 if raw_docs <= 0 or total_raw <= remaining else max(0.01, min(1.0, target / raw_docs))
    units = build(chosen, rate)
    passes = 1 if rate < 1.0 else 0
    for _ in range(2):
        cur = token_counter(render_selected(units)) if units else 0
        if cur <= remaining or rate >= 1.0:
            break
        got = doc_text_tokens(units)
        if got <= 0:
            break
        rate = max(0.01, rate * max(target, 1) / got)
        units = build(chosen, rate)
        passes += 1
    dropped = 0
    while chosen and token_counter(render_selected(units)) > remaining:
        worst = max(chosen, key=lambda u: rank_of[id(u)])      # 점수가 가장 낮은 조각부터 뺀다
        chosen = [u for u in chosen if u is not worst]
        dropped += 1
        units = build(chosen, rate)
    info.update({"selected": len(chosen), "lingua_rate": round(rate, 4), "lingua_passes": passes,
                 "lingua_dropped_units": dropped, "lingua_overselect": LINGUA_OVERSELECT,
                 "lingua_doc_tokens_before": raw_docs, "lingua_doc_tokens_after": doc_text_tokens(units)})
    if not units:
        return recent_msgs, info
    return [{"role": "user", "content": render_selected(units)}] + recent_msgs, info


_LINGUA_LOCK = threading.Lock()


def _llmlingua2_shrink(text: str, rate: float, question: str) -> str:
    """기존 llmlingua2 압축기(같은 모델·보호 규칙)로 text 를 보존 비율 rate 로 줄인다. 원문 대체(fallback)는 멈춘다."""
    from compressors import PromptParts
    from compressors.llmlingua2 import LLMLingua2Compressor
    from multiturn.history_compressors.simple import CompressorFallbackError, _error_detail, _statuses
    comp = LLMLingua2Compressor(name="llmlingua2_hybrid", retain_ratio=max(min(rate, 1.0), 0.01))
    with _LINGUA_LOCK:                      # 로컬 CPU 모델: 동시에 돌려도 빨라지지 않는다
        r = comp.compress(PromptParts(system="", context=text, question=question))
    if "fallback_error" in _statuses(r.info):
        raise CompressorFallbackError(f"query_select_hybrid_lingua: llmlingua2 오류로 원문이 돌아왔습니다 ({_error_detail(r.info)})")
    return r.context


class QuerySelectHybridCombo(QuerySelectHybrid):
    mode = "keep_user"

    def __init__(self, *a, lingua=None, **kw):
        super().__init__(*a, **kw)
        self.lingua = lingua
        if self.mode == "lingua" and lingua is None:
            from multiturn.history_compressors.simple import require_llmlingua
            require_llmlingua(self.name)

    def config(self):
        return {**super().config(), "combo": self.mode,
                **({"lingua_overselect": LINGUA_OVERSELECT} if self.mode == "lingua" else {})}

    def compress_past(self, past, current_user, budget_tokens, state):
        budget = self.effective_budget(past)
        msgs, sel = select_hybrid_combo(question_of(current_user), past, budget, self.count, self.embedder,
                                        self.keep_recent, self.bm25_weight, self.mode, self.lingua)
        return HistoryResult(messages=msgs, info=budget_info(msgs, budget, self.count, **sel, **_ratio_extra(self, budget)))


class QuerySelectHybridKeepUser(QuerySelectHybridCombo):
    family, mode = "query_select_hybrid_keep_user", "keep_user"


class QuerySelectHybridLingua(QuerySelectHybridCombo):
    family, mode = "query_select_hybrid_lingua", "lingua"


class QuerySelectHybridQexp1(QuerySelectHybridCombo):
    family, mode = "query_select_hybrid_qexp1", "qexp1"
