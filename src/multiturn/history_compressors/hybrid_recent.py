"""
query_select_hybrid_recent(B): 최근 턴 문서도 골라내는 hybrid (실험 A, 2026-12-02, overflow 해소용).

query_select_hybrid 는 최근 1턴(keep_recent=1)을 원문으로 둔다. 그 턴에 긴 문서가 붙어 있으면 그것만으로 예산이 차서
더 앞 턴의 문서 조각·답변·사용자 값이 모두 빠진다 (overflow). 이 압축기는 최근 턴 원문 토큰 R 과 예산 B 를 비교해

    R ≤ c·B   query_select_hybrid 와 완전히 같다 (select_hybrid 를 그대로 부른다, 출력 바이트까지 같음)
    R > c·B   최근 턴의 질문 줄(Answer format 포함 user 메시지의 문서 밖 부분)과 assistant 답변은 원문으로 남기고,
              최근 턴의 **문서 조각만** hybrid 점수(현재 질문으로 BM25 0.5 + bge-m3 0.5, _units_of_turn 과 같은 조각 규칙)로
              골라 최근 턴 전체가 c·B 안에 들도록 채운다 (탐욕, 점수 내림차순, 동점은 원래 순서).
              남은 예산 (B − 줄인 최근 턴) 으로 더 앞 턴 조각을 select_hybrid 와 같은 방법으로 채운다.
              최근 턴 질문+답변만으로 c·B 를 넘으면 최근 문서는 모두 빠진다. 질문+답변만으로 B 를 넘으면
              앞 턴 조각도 들어가지 못하고 overflow 로 표시된다 (기존과 같은 의미).

출력 형식 (2026-12-02 확인): 앞 턴 조각은 지금처럼 <selected_history> 메시지 하나. 최근 턴은 원래 (user, assistant) 메시지를
유지하고 user 메시지의 <documentation> 안만 고른 조각으로 바꾼다:
    - 고른 조각이 있는 페이지만 `## Document: <page>` 머리줄을 남긴다 (고른 것이 없는 페이지는 통째로 뺀다)
    - 원래 연속한 조각 사이는 원문 그대로의 구분(줄바꿈 등), 사이에 빠진 조각이 있으면 `[...]` 한 줄
    - 페이지 끝 쪽 조각이 빠졌으면 끝에 `[...]`, 블록 안에서 고른 조각이 하나도 없으면 블록 내용은 `[...]`
    모든 조각을 고르면 원래 블록과 글자까지 같다.

받는 것: 현재 질문, 과거 기록, 예산, 토큰 카운터, 임베더 (정답·key_facts·evidence·turn_type 은 받지 않는다).
c 는 생성자 인자 (기본 0.5). 실험에서는 바꾸지 않는다.
"""

from __future__ import annotations

from multiturn.history_compressors.base import HistoryResult, split_turns
from multiturn.history_compressors.budget import _ratio_extra, budget_info, history_tokens, question_of
from multiturn.history_compressors.hybrid import QuerySelectHybrid, _hybrid_scores, select_hybrid
from multiturn.prompt import DOC_BLOCK_RE

RECENT_SHARE = 0.5          # c: 최근 턴이 이 비율 × 예산을 넘을 때만 최근 턴 문서를 줄인다 (고정값)
OMIT = "[...]"


def _doc_units(user: str) -> list[dict]:
    """최근 턴 user 메시지의 문서 조각. _units_of_turn 과 같은 조각·텍스트(strip)·label 을 쓰고, 원문 위치를 함께 둔다."""
    from compressors.question_preserve import units as qp_units
    from multiturn.history_compressors.budget import _DOC_HEADER_RE

    out = []
    for bi, block in enumerate(DOC_BLOCK_RE.finditer(user)):
        doc = block.group(2)
        headers = [(h.start(), h.group(1).strip()) for h in _DOC_HEADER_RE.finditer(doc)]
        for si, (a, z, kind) in enumerate(qp_units(doc)):
            if kind == "header":
                continue
            page = next((name for pos, name in reversed(headers) if pos <= a), "")
            text = doc[a:z].strip()
            if text:
                out.append({"block": bi, "span": si, "kind": kind, "label": f"document {page}".strip(), "text": text,
                            "order": len(out)})
    return out


def _render_doc(doc: str, keep_spans: set[int]) -> str:
    """문서 블록 내용 하나를 고른 조각(qp_units 의 span 번호)만으로 다시 쓴다. 형식은 모듈 설명 참고."""
    from compressors.question_preserve import units as qp_units

    spans = qp_units(doc)
    # 페이지로 묶기: header span 이 새 페이지를 연다 (첫 header 앞 내용은 머리줄 없는 페이지)
    pages: list[tuple[int | None, list[int]]] = []
    for si, (a, z, kind) in enumerate(spans):
        if kind == "header":
            pages.append((si, []))
        else:
            if not pages:
                pages.append((None, []))
            if doc[a:z].strip():
                pages[-1][1].append(si)
    if all(si in keep_spans for _, body in pages for si in body):
        return doc                                           # 모두 골랐으면 원문 그대로
    parts = []
    for head, body in pages:
        kept = [si for si in body if si in keep_spans]
        if not kept:
            continue
        out = doc[spans[head][0]:spans[head][1]] if head is not None else ""
        prev = head
        for si in body:
            if si not in keep_spans:
                continue
            a = spans[si][0]
            skipped = any(x not in keep_spans for x in body if (prev is None or x > prev) and x < si)
            if prev is None:
                out += (OMIT + "\n") if skipped else ""
            elif skipped:
                out = out.rstrip("\n") + "\n" + OMIT + "\n"
            else:
                out += doc[spans[prev][1]:a]                 # 원래 연속: 원문 구분 그대로
            out += doc[a:spans[si][1]]
            prev = si
        if any(x > prev for x in body if x not in keep_spans):
            out = out.rstrip("\n") + "\n" + OMIT
        parts.append(out.rstrip("\n"))
    return "\n\n".join(parts) if parts else OMIT


def render_recent_user(user: str, units: list[dict], chosen: set[int]) -> str:
    """최근 턴 user 메시지에서 <documentation> 블록 안만 고른 조각(units 의 order 집합)으로 바꾼다."""
    keep: dict[int, set[int]] = {}
    for u in units:
        if u["order"] in chosen:
            keep.setdefault(u["block"], set()).add(u["span"])
    counter = iter(range(10 ** 6))

    def sub(m):
        bi = next(counter)
        return m.group(1) + _render_doc(m.group(2), keep.get(bi, set())) + m.group(3)

    return DOC_BLOCK_RE.sub(sub, user)


def select_hybrid_recent(question: str, past: list[dict], budget: int, token_counter, embedder, keep_recent: int = 1,
                         w_bm25: float = 0.5, c: float = RECENT_SHARE) -> tuple[list[dict], dict]:
    """현재 질문과 과거 기록·예산·토큰 카운터·임베더만 받아 기록을 고른다 (정답·key_facts 를 받지 않음)."""
    if keep_recent != 1:
        raise ValueError("query_select_hybrid_recent 는 keep_recent=1 만 지원합니다")
    turns = split_turns(past)
    recent = turns[-1] if turns else []
    R = history_tokens(recent, token_counter)
    limit = c * budget
    base = {"recent_tokens": R, "recent_limit": round(limit, 2), "recent_c": c, "recent_selected": False}
    user_idx = next((i for i, m in enumerate(recent) if m["role"] == "user"), None)
    units = _doc_units(recent[user_idx]["content"]) if user_idx is not None else []
    base.update({"recent_doc_units_total": len(units), "recent_doc_units_selected": len(units)})
    if R <= limit or not units:
        msgs, info = select_hybrid(question, past, budget, token_counter, embedder, keep_recent, w_bm25)
        return msgs, {**info, **base}

    user = recent[user_idx]["content"]

    def recent_with(chosen: set[int]) -> list[dict]:
        new = [dict(m) for m in recent]
        new[user_idx] = {**new[user_idx], "content": render_recent_user(user, units, chosen)}
        return new

    score = _hybrid_scores(question, units, embedder, w_bm25)
    ranked = sorted(range(len(units)), key=lambda i: (-score[i], i))
    chosen: set[int] = set()
    qa_only = history_tokens(recent_with(set()), token_counter)
    if qa_only <= limit:
        for i in ranked:
            trial = chosen | {units[i]["order"]}
            if history_tokens(recent_with(trial), token_counter) <= limit:
                chosen = trial
    new_recent = recent_with(chosen)
    older_msgs = [m for t in turns[:-1] for m in t]
    msgs, info = select_hybrid(question, older_msgs + new_recent, budget, token_counter, embedder, 1, w_bm25)
    base.update({"recent_selected": True, "recent_doc_units_selected": len(chosen),
                 "recent_tokens_after": history_tokens(new_recent, token_counter),
                 "recent_qa_tokens": qa_only, "recent_qa_over_limit": qa_only > limit})
    return msgs, {**info, **base}


class QuerySelectHybridRecent(QuerySelectHybrid):
    family = "query_select_hybrid_recent"

    def __init__(self, *a, recent_share: float = RECENT_SHARE, **kw):
        super().__init__(*a, **kw)
        if not 0.0 < recent_share <= 1.0:
            raise ValueError("recent_share(c) 는 0 초과 1 이하")
        if self.keep_recent != 1:
            raise ValueError("query_select_hybrid_recent 는 keep_recent=1 만 지원합니다")
        self.recent_share = recent_share

    def config(self):
        return {**super().config(), "recent_share": self.recent_share}

    def compress_past(self, past, current_user, budget_tokens, state):
        budget = self.effective_budget(past)
        msgs, sel = select_hybrid_recent(question_of(current_user), past, budget, self.count, self.embedder,
                                         self.keep_recent, self.bm25_weight, self.recent_share)
        return HistoryResult(messages=msgs, info=budget_info(msgs, budget, self.count, **sel, **_ratio_extra(self, budget)))
