"""
query_select_hybrid_rerank(B): hybrid 로 뽑은 상위 후보를 cross-encoder reranker 로 다시 정렬해 고른다 (오프라인 비교용, 2026-12-06).

query_select_hybrid 와 같은 규칙 (예산, keep_recent=1 원문, 조각 = _units_of_turn, 탐욕 채우기, 출력 = <selected_history>).
다른 점은 순위 하나다.
    1) hybrid 점수(BM25 0.5 + bge-m3 0.5) 로 모든 후보를 정렬한다 (select_hybrid 와 같은 순위)
    2) 그 상위 TOP_K(=200, 고정) 개만 reranker 점수(질문, 조각) 내림차순으로 다시 정렬한다 (동점은 hybrid 순위)
    3) 순서 = [재정렬한 상위 TOP_K] + [나머지 hybrid 순위] 로 예산까지 탐욕으로 채운다
TOP_K 200 은 FastAPI 6개 시나리오 측정 (턴당 후보 중앙값 334, r=0.25 선택 중앙값 54 / 최대 148) 을 보고 정했다.

reranker 입력은 (현재 질문, 조각 원문) 그대로다 (hybrid 임베딩과 같은 텍스트). 정답·key_facts·evidence 는 받지 않는다.

CrossEncoderReranker: transformers AutoModelForSequenceClassification, 기본 BAAI/bge-reranker-v2-m3, fp32, max_length 1024.
같은 (모델, max_length, 질문, 조각) 은 한 번만 계산한다 (메모리 + results/cache/rerank.sqlite).
GPU/CPU 는 속도만 다르다 (fp32 고정, 점수 차이는 부동소수점 오차 수준).
"""

from __future__ import annotations

import hashlib
import json
import sqlite3
import threading
from pathlib import Path

from multiturn.history_compressors.base import HistoryResult, split_turns
from multiturn.history_compressors.budget import (
    _ratio_extra, _units_of_turn, budget_info, history_tokens, question_of, render_selected,
)
from multiturn.history_compressors.hybrid import QuerySelectHybrid, _hybrid_scores

TOP_K = 200
DEFAULT_MODEL = "BAAI/bge-reranker-v2-m3"


class CrossEncoderReranker:
    """score_many(question, texts) -> 점수 목록 (logit, 클수록 관련). 스레드 안전."""

    def __init__(self, model: str = DEFAULT_MODEL, device: str | None = None, max_length: int = 1024, batch: int = 32,
                 cache_path: str | Path | None = None):
        self.model_name, self.max_length, self.batch = model, max_length, batch
        self.device = device
        if cache_path is None:
            from config import CFG
            cache_path = CFG.results_dir / "cache" / "rerank.sqlite"
        self.cache_path = Path(cache_path)
        self._tok = self._model = None
        self._mem: dict[str, float] = {}
        self._lock = threading.Lock()
        self._db_conn = None
        self.stats = {"pairs_scored": 0, "disk_hits": 0}

    def _load(self):
        if self._model is None:
            import torch
            from transformers import AutoModelForSequenceClassification, AutoTokenizer
            self.device = self.device or ("cuda" if torch.cuda.is_available() else "cpu")
            self._tok = AutoTokenizer.from_pretrained(self.model_name)
            self._model = AutoModelForSequenceClassification.from_pretrained(
                self.model_name, torch_dtype=torch.float32).to(self.device).eval()

    def _db(self):
        if self._db_conn is None:
            self.cache_path.parent.mkdir(parents=True, exist_ok=True)
            self._db_conn = sqlite3.connect(self.cache_path, timeout=30, check_same_thread=False)
            self._db_conn.execute("CREATE TABLE IF NOT EXISTS rr (key TEXT PRIMARY KEY, score REAL NOT NULL)")
            self._db_conn.commit()
        return self._db_conn

    def _key(self, q: str, t: str) -> str:
        return hashlib.sha256(json.dumps([self.model_name, self.max_length, q, t], ensure_ascii=False)
                              .encode("utf-8")).hexdigest()

    def score_many(self, question: str, texts: list[str]) -> list[float]:
        import torch
        with self._lock:
            keys = [self._key(question, t) for t in texts]
            db = self._db()
            todo = []
            for k, t in dict.fromkeys(zip(keys, texts)):
                if k in self._mem:
                    continue
                row = db.execute("SELECT score FROM rr WHERE key = ?", (k,)).fetchone()
                if row:
                    self._mem[k] = row[0]
                    self.stats["disk_hits"] += 1
                else:
                    todo.append((k, t))
            if todo:
                self._load()
                # 길이순으로 묶어 패딩을 줄인다 (점수는 순서와 무관)
                todo.sort(key=lambda kt: len(kt[1]))
                for i in range(0, len(todo), self.batch):
                    chunk = todo[i:i + self.batch]
                    enc = self._tok([question] * len(chunk), [t for _, t in chunk], padding=True, truncation="only_second",
                                    max_length=self.max_length, return_tensors="pt").to(self.device)
                    with torch.no_grad():
                        logits = self._model(**enc).logits.view(-1).float().cpu().tolist()
                    for (k, _), s in zip(chunk, logits):
                        self._mem[k] = s
                        db.execute("INSERT OR IGNORE INTO rr VALUES (?, ?)", (k, s))
                    self.stats["pairs_scored"] += len(chunk)
                db.commit()
            return [self._mem[k] for k in keys]

    def config(self) -> dict:
        return {"model": self.model_name, "max_length": self.max_length, "dtype": "float32", "device": self.device,
                "cache": str(self.cache_path)}


_DEFAULT: CrossEncoderReranker | None = None
_DEFAULT_LOCK = threading.Lock()


def default_reranker() -> CrossEncoderReranker:
    global _DEFAULT
    with _DEFAULT_LOCK:
        if _DEFAULT is None:
            _DEFAULT = CrossEncoderReranker()
        return _DEFAULT


def rerank_order(hybrid_score: list[float], rerank_score_fn, top_k: int = TOP_K) -> list[int]:
    """hybrid 순위의 상위 top_k 만 reranker 점수로 다시 정렬하고 나머지는 hybrid 순위 그대로 붙인다."""
    ranked = sorted(range(len(hybrid_score)), key=lambda i: (-hybrid_score[i], i))
    head, tail = ranked[:top_k], ranked[top_k:]
    if not head:
        return ranked
    rs = rerank_score_fn(head)
    pos = {i: r for r, i in enumerate(head)}
    head = sorted(head, key=lambda i: (-rs[pos[i]], pos[i]))
    return head + tail


def select_hybrid_rerank(question: str, past: list[dict], budget: int, token_counter, embedder, reranker,
                         keep_recent: int = 1, w_bm25: float = 0.5, top_k: int = TOP_K) -> tuple[list[dict], dict]:
    turns = split_turns(past)
    recent = turns[len(turns) - keep_recent:] if keep_recent else []
    older = turns[:len(turns) - len(recent)]
    recent_msgs = [m for t in recent for m in t]
    remaining = budget - history_tokens(recent_msgs, token_counter)
    cands = [u for i, t in enumerate(older) for u in _units_of_turn(i, t)]
    info = {"candidates": len(cands), "selected": 0, "hybrid_bm25_weight": w_bm25, "rerank_top_k": top_k}
    if not cands or remaining <= 0:
        return recent_msgs, info
    score = _hybrid_scores(question, cands, embedder, w_bm25)
    order = rerank_order(score, lambda idx: reranker.score_many(question, [cands[i]["text"] for i in idx]), top_k)
    chosen: list[dict] = []
    for i in order:
        trial = chosen + [cands[i]]
        if token_counter(render_selected(trial)) <= remaining:
            chosen = trial
    info["selected"] = len(chosen)
    if not chosen:
        return recent_msgs, info
    return [{"role": "user", "content": render_selected(chosen)}] + recent_msgs, info


class QuerySelectHybridRerank(QuerySelectHybrid):
    family = "query_select_hybrid_rerank"

    def __init__(self, *a, reranker=None, top_k: int = TOP_K, **kw):
        super().__init__(*a, **kw)
        self.reranker = reranker if reranker is not None else default_reranker()
        self.top_k = top_k

    def config(self):
        cfg = getattr(self.reranker, "config", None)
        return {**super().config(), "rerank_top_k": self.top_k, "reranker": cfg() if callable(cfg) else None}

    def compress_past(self, past, current_user, budget_tokens, state):
        budget = self.effective_budget(past)
        msgs, sel = select_hybrid_rerank(question_of(current_user), past, budget, self.count, self.embedder,
                                         self.reranker, self.keep_recent, self.bm25_weight, self.top_k)
        return HistoryResult(messages=msgs, info=budget_info(msgs, budget, self.count, **sel, **_ratio_extra(self, budget)))
