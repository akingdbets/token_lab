"""
요약형 history 압축기 (상태가 쌓인다): rolling_summary(B), frozen_summary(B)

상태는 replay 가 (시나리오, 압축기, 예산, sample) 체인마다 initial_state(sample_idx) 로 만들고,
턴 0 부터 차례로 compress_history(..., state=이전 HistoryResult.state) 로 넘긴다.

rolling_summary(B)
    기록이 예산 B 를 넘으면 최근 keep_recent 턴을 뺀 미요약 턴 전부를 (기존 요약이 있으면 그것과 합쳐) 요약 하나로 다시 쓴다.
    [system] [<conversation_summary turns="0-k">] [최근 원문 턴...] [현재 턴]
frozen_summary(B)
    넘치면 새로 넘친 턴만 새 요약 블록으로 만들어 기존 블록 뒤에 붙인다. 기존 블록은 절대 다시 쓰지 않는다
    (블록마다 user 메시지 하나라서 앞쪽 메시지가 글자 그대로 남는다 -> 프롬프트 캐시 접두부 유지).
    블록이 2개 이상 쌓여 예산을 넘을 때만 전체 블록을 한 번 다시 요약한다 (재압축, info.recompressed).
    [system] [블록 1] [블록 2] ... [최근 원문 턴...] [현재 턴]

요약 실패 (빈 요약 또는 finish_reason=length)
    실패한 응답은 응답 캐시에 저장하지 않고, 같은 설정으로 최대 2번 다시 시도한다 (총 3번).
    그래도 실패하면 HistoryResult.info.summary_failed=True 로 돌려준다 (messages 는 비어 있음).
    원문을 남기는 식의 대체는 하지 않는다. replay 가 그 체인을 그 턴부터 summary_failed 로 표시하고 남은 턴을 건너뛴다.

요약기는 접을 과거 턴과 이전 요약만 받는다. 현재 턴 메시지·정답·key_facts·key_entities 를 받는 인자가 없다.
요약에 쓴 LLM 토큰(실패한 시도 포함, 추론 포함)은 HistoryResult.llm_prompt_tokens / llm_completion_tokens 에 담고,
호출별 LLMResult 는 info["_llm_results"] 로 넘긴다 (replay 가 비용 계산 뒤 지운다. JSON 으로 저장하지 않음).
"""

from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass, field
from pathlib import Path

from multiturn.history_compressors.base import HistoryCompressor, HistoryResult, split_turns
from multiturn.history_compressors.budget import BudgetCompressor, budget_info, history_tokens

PROMPTS_DIR = Path(__file__).resolve().parents[2] / "prompts"
MIN_TARGET_TOKENS = 200
SUMMARY_HEADER = "Summary of earlier turns (documentation excerpts and answers), written by a summarizer:"


@dataclass
class SummaryPrompt:
    version: str
    sha256: str
    system: str
    previous_block: str
    user: str


def load_summary_prompt(version: str = "v1", stem: str = "mt_summary") -> SummaryPrompt:
    """src/prompts/<stem>_<version>.md (기본 mt_summary_v1). summary_keep_user 는 stem="compact_summary"."""
    path = PROMPTS_DIR / f"{stem}_{version}.md"
    text = path.read_text(encoding="utf-8").replace("\r\n", "\n")
    sections, cur = {}, None
    for line in text.split("\n"):
        m = re.match(r"## (\w+)\s*$", line)
        if m:
            cur = m.group(1)
            sections[cur] = []
        elif cur:
            sections[cur].append(line)
    sections = {k: "\n".join(v).strip() for k, v in sections.items()}
    missing = {"system", "previous_block", "user"} - sections.keys()
    if missing:
        raise ValueError(f"{path}: 섹션이 없습니다: {sorted(missing)}")
    return SummaryPrompt(version, hashlib.sha256(text.encode("utf-8")).hexdigest()[:12],
                         sections["system"], sections["previous_block"], sections["user"])


def format_turns(turns: list[tuple[int, list[dict]]]) -> str:
    parts = []
    for idx, msgs in turns:
        body = "\n".join(f"[{m['role']}]\n{m['content']}" for m in msgs)
        parts.append(f"### Turn {idx}\n{body}")
    return "\n\n".join(parts)


def summary_message(text: str, first: int, last: int) -> dict:
    return {"role": "user",
            "content": f'<conversation_summary turns="{first}-{last}">\n{SUMMARY_HEADER}\n{text.strip()}\n</conversation_summary>'}


def summary_ok(res) -> bool:
    return bool((res.text or "").strip()) and res.finish_reason != "length"


@dataclass
class SummaryOutcome:
    text: str | None
    results: list = field(default_factory=list)     # 시도마다 LLMResult
    cache_hits: list = field(default_factory=list)
    failed: bool = False
    reason: str | None = None
    target_requested: int | None = None             # 예산에서 남은 몫
    target_used: int | None = None                  # 상한(max_target) 적용 뒤 실제 목표

    @property
    def prompt_tokens(self):
        return sum(r.prompt_tokens for r in self.results)

    @property
    def completion_tokens(self):
        return sum(r.completion_tokens for r in self.results)


class Summarizer:
    """요약 LLM 호출. cached 는 multiturn.response_cache.CachedLLM (요약 모델을 감쌈)."""

    def __init__(self, cached, prompt: SummaryPrompt | None = None, max_attempts: int = 3,
                 max_target: int | None = None):
        """max_target: 요약 목표 길이 상한 (토큰). 목표 = min(예산에서 최근 원문 턴을 뺀 값, max_target).
        실서비스의 요약은 짧다는 가정이고, 비율 예산이 커져 요약이 출력 한도에 걸려 실패하는 것을 막는다. None 이면 상한 없음."""
        self.cached = cached
        self.prompt = prompt or load_summary_prompt("v1")
        self.max_attempts = max_attempts
        if max_target is not None and (not isinstance(max_target, int) or max_target < MIN_TARGET_TOKENS):
            raise ValueError(f"max_target 은 {MIN_TARGET_TOKENS} 이상의 정수")
        self.max_target = max_target

    def cap_target(self, target: int) -> int:
        return int(target) if self.max_target is None else min(int(target), self.max_target)

    def build_messages(self, turns: list[tuple[int, list[dict]]], previous: str | None, target_tokens: int) -> list[dict]:
        prev = self.prompt.previous_block.format(summary=previous.strip()) + "\n\n" if previous else ""
        user = self.prompt.user.format(previous=prev, turns=format_turns(turns) or "(none)",
                                       target_tokens=max(int(target_tokens), MIN_TARGET_TOKENS))
        return [{"role": "system", "content": self.prompt.system}, {"role": "user", "content": user}]

    def summarize(self, turns: list[tuple[int, list[dict]]], previous: str | None, target_tokens: int,
                  sample_idx: int) -> SummaryOutcome:
        messages = self.build_messages(turns, previous, target_tokens)
        out = SummaryOutcome(text=None)
        for _ in range(self.max_attempts):
            res, hit = self.cached.chat(messages, sample_idx=sample_idx, store_if=summary_ok)
            out.results.append(res)
            out.cache_hits.append(hit)
            if summary_ok(res):
                out.text = res.text.strip()
                return out
            out.reason = "length" if res.finish_reason == "length" else "empty"
        out.failed = True
        return out

    def config(self) -> dict:
        llm = self.cached.llm
        return {"prompt": [self.prompt.version, self.prompt.sha256], "max_attempts": self.max_attempts,
                "max_target": self.max_target,
                "sampling": llm.sampling_info(), "backend": llm.backend, "base_url": llm.base_url}


class SummaryCompressor(BudgetCompressor):
    stateful = True

    def __init__(self, budget: int | None, summarizer: Summarizer | None, keep_recent: int = 1, token_counter=None,
                 ratio: float | None = None):
        super().__init__(budget, keep_recent, token_counter, ratio=ratio)
        if summarizer is None:
            raise ValueError(f"{self.name} 는 요약기가 필요합니다 (--summary-model, --summary-reasoning-effort, "
                             "--summary-max-tokens)")
        self.summarizer = summarizer

    def initial_state(self, sample_idx: int) -> dict:
        return {"sample_idx": sample_idx, "through": 0, "blocks": [], "recompress_turns": [], "turn": 0}

    def config(self):
        return {**super().config(), "summarizer": self.summarizer.config()}

    # 공통
    def _fail(self, outcome, info):
        return HistoryResult(messages=[], llm_prompt_tokens=outcome.prompt_tokens,
                             llm_completion_tokens=outcome.completion_tokens, state=None,
                             info={**info, **self._target_info([outcome]), "summary_failed": True,
                                   "summary_fail_reason": outcome.reason,
                                   "summary_attempts": len(outcome.results), "_llm_results": outcome.results})

    def _call(self, state, calls, turns, previous, target):
        """target: 예산에서 남은 몫 (요청 목표). 요약기의 상한(max_target)을 적용한 값을 실제 목표로 쓴다."""
        used = self.summarizer.cap_target(target)
        o = self.summarizer.summarize(turns, previous, used, state["sample_idx"])
        o.target_requested, o.target_used = int(target), used
        calls.append(o)
        return o

    @staticmethod
    def _target_info(calls) -> dict:
        if not calls:
            return {}
        last = calls[-1]
        return {"summary_target_requested": getattr(last, "target_requested", None),
                "summary_target": getattr(last, "target_used", None),
                "summary_target_capped": getattr(last, "target_used", None) != getattr(last, "target_requested", None)}

    def _finish(self, state, msgs, calls, budget=None, **extra):
        budget = self.budget if budget is None else budget
        if self.ratio is not None:
            extra["history_budget_ratio"] = self.ratio
        info = budget_info(msgs, budget, self.count, summary_calls=sum(len(c.results) for c in calls),
                           summary_cache_hits=sum(sum(c.cache_hits) for c in calls),
                           summary_blocks=len(state["blocks"]), summarized_through=state["through"],
                           summary_max_target=self.summarizer.max_target, **self._target_info(calls), **extra)
        info["_llm_results"] = [r for c in calls for r in c.results]
        return HistoryResult(messages=msgs, llm_prompt_tokens=sum(c.prompt_tokens for c in calls),
                             llm_completion_tokens=sum(c.completion_tokens for c in calls), state=state, info=info)

    def _block_msgs(self, state):
        return [summary_message(b["text"], b["first"], b["last"]) for b in state["blocks"]]


class RollingSummary(SummaryCompressor):
    family = "rolling_summary"

    def compress_past(self, past, current_user, budget_tokens, state):
        budget = self.effective_budget(past)
        state = dict(state or self.initial_state(0))
        state["blocks"] = list(state["blocks"])
        turns = split_turns(past)
        raw = turns[state["through"]:]
        calls = []
        msgs = self._block_msgs(state) + [m for t in raw for m in t]
        if history_tokens(msgs, self.count) > budget and len(raw) > self.keep_recent:
            fold_n = len(raw) - self.keep_recent
            fold = [(state["through"] + i, t) for i, t in enumerate(raw[:fold_n])]
            recent = raw[fold_n:]
            previous = state["blocks"][0]["text"] if state["blocks"] else None
            target = budget - history_tokens([m for t in recent for m in t], self.count)
            o = self._call(state, calls, fold, previous, target)
            if o.failed:
                return self._fail(o, budget_info([], budget, self.count))
            state["through"] += fold_n
            state["blocks"] = [{"text": o.text, "first": 0, "last": state["through"] - 1}]
            msgs = self._block_msgs(state) + [m for t in recent for m in t]
        return self._finish(state, msgs, calls, budget)


class FrozenSummary(SummaryCompressor):
    family = "frozen_summary"

    def compress_past(self, past, current_user, budget_tokens, state):
        budget = self.effective_budget(past)
        state = dict(state or self.initial_state(0))
        state["blocks"] = list(state["blocks"])
        state["recompress_turns"] = list(state["recompress_turns"])
        turns = split_turns(past)
        k = len(turns)                      # 현재 턴 번호 (과거 턴 수)
        raw = turns[state["through"]:]
        calls = []
        recompressed = False
        msgs = self._block_msgs(state) + [m for t in raw for m in t]
        if history_tokens(msgs, self.count) > budget and len(raw) > self.keep_recent:
            fold_n = len(raw) - self.keep_recent
            fold = [(state["through"] + i, t) for i, t in enumerate(raw[:fold_n])]
            recent = raw[fold_n:]
            recent_msgs = [m for t in recent for m in t]
            target = (budget - history_tokens(self._block_msgs(state), self.count)
                      - history_tokens(recent_msgs, self.count))
            o = self._call(state, calls, fold, None, target)          # 새 블록: 이전 요약은 넣지 않는다
            if o.failed:
                return self._fail(o, budget_info([], budget, self.count))
            first = state["through"]
            state["through"] += fold_n
            state["blocks"].append({"text": o.text, "first": first, "last": state["through"] - 1})
            msgs = self._block_msgs(state) + recent_msgs
            if history_tokens(msgs, self.count) > budget and len(state["blocks"]) >= 2:
                previous = "\n\n".join(m["content"] for m in self._block_msgs(state))
                o = self._call(state, calls, [], previous, budget - history_tokens(recent_msgs, self.count))
                if o.failed:
                    return self._fail(o, budget_info([], budget, self.count, recompressed=True))
                state["blocks"] = [{"text": o.text, "first": 0, "last": state["through"] - 1}]
                state["recompress_turns"].append(k)
                recompressed = True
                msgs = self._block_msgs(state) + recent_msgs
        return self._finish(state, msgs, calls, budget, recompressed=recompressed,
                            recompress_turns=list(state["recompress_turns"]))


# ---------------- summary_keep_user (실무형 compaction) ----------------

COMPACT_MIN_TARGET = 200        # 남은 예산이 이보다 작으면 요약하지 않고 overflow (밀려난 내용은 다음 요약으로 미룬다)
COMPACT_SAMPLE_IDX = 0          # 요약 호출의 sample 번호 고정: sample 끼리 같은 요약을 쓴다 (결과를 sample 사이에 재사용)


def compact_block(text: str, first: int, last: int) -> str:
    return f'<conversation_summary turns="{first}-{last}">\n{text.strip()}\n</conversation_summary>'


class SummaryKeepUser(SummaryCompressor):
    """rolling_summary 를 실무형으로 바꾼 압축기 (rule>keep_user 와 "나머지를 고르느냐, 요약하느냐" 만 다르다).

    매 턴 보내는 과거 기록 = [요약 블록 + 과거 사용자 질문 줄 전부 (원래 순서)] + 최근 1턴 원문.
    - 과거 사용자 질문 줄: query_select_hybrid_keep_user 와 같은 코드(_split_units, render_selected). 예산에 포함하고,
      최근 1턴만으로 예산을 넘어도 남긴다 (overflow).
    - 나머지(과거 첨부 문서·assistant 답변): 요약 하나. 목표 = 비율 예산 − 질문 줄 − 최근 1턴 (상한 없음).
      목표가 COMPACT_MIN_TARGET 미만이면 요약을 만들지도 보내지도 않고 overflow 로 둔다. 밀려난 내용은 상태에 남아 다음 요약에 들어간다.
    - 누적 방식: 직전 요약 + 이번에 새로 밀려난 턴(사용자 메시지·문서·답변)을 다시 요약한다 (기존 rolling 과 같은 누적).
      다른 점: rolling 은 예산을 넘을 때만 접고 sample 마다 따로 요약한다. 이것은 과거 턴이 있으면 매 턴 요약하고 sample 끼리 같은 요약을 쓴다.
    - 요약 지시문 src/prompts/compact_summary_v1.md (4항목 구조화, 과거 사용자 질문은 반복하지 않고 사용자 값은 변경 이력으로만,
      목표 토큰 수 명시). 현재 질문·정답·key_facts 는 요약기에 주지 않는다.
    - 요약기의 목표 상한(max_target, rolling 의 3000)은 쓰지 않는다. 모델·추론·출력 한도는 rolling 과 같은 요약기 설정을 쓴다.
    """
    family = "summary_keep_user"

    def __init__(self, budget, summarizer, keep_recent: int = 1, token_counter=None, ratio=None):
        super().__init__(budget, summarizer, keep_recent, token_counter, ratio=ratio)
        # 같은 요약 LLM·설정, 지시문만 compact_summary_v1, 목표 상한 없음
        self.summarizer = Summarizer(summarizer.cached, load_summary_prompt("v1", stem="compact_summary"),
                                     summarizer.max_attempts, max_target=None) \
            if isinstance(summarizer, Summarizer) and type(summarizer) is Summarizer else summarizer
        if self.summarizer is not summarizer:
            pass
        elif hasattr(summarizer, "prompt"):           # 추정용(EstimateSummarizer) 등: 지시문만 바꾼다
            summarizer.prompt = load_summary_prompt("v1", stem="compact_summary")

    def initial_state(self, sample_idx: int) -> dict:
        return {"sample_idx": sample_idx, "summary": None, "first": 0, "through": 0, "turn": 0}

    def config(self):
        return {**super().config(), "prompt": "compact_summary_v1", "min_target": COMPACT_MIN_TARGET,
                "summary_sample_idx": COMPACT_SAMPLE_IDX}

    def compress_past(self, past, current_user, budget_tokens, state):
        from multiturn.history_compressors.budget import budget_info, render_selected
        from multiturn.history_compressors.hybrid import _split_units
        budget = self.effective_budget(past)
        state = dict(state or self.initial_state(0))
        turns = split_turns(past)
        recent = turns[len(turns) - self.keep_recent:] if self.keep_recent else []
        older = turns[:len(turns) - len(recent)]
        recent_msgs = [m for t in recent for m in t]
        questions = [_split_units(i, t)[0] for i, t in enumerate(older)]
        q_text = render_selected(questions) if questions else ""
        used = history_tokens(recent_msgs, self.count) + (self.count(q_text) if q_text else 0)
        target = budget - used - 20                       # 20: 요약 블록 머리줄·닫는 줄 몫
        calls = []
        pending = [(state["through"] + i, t) for i, t in enumerate(older[state["through"]:])]
        extra = {"kept_user_turns": len(questions), "kept_user_tokens": self.count(q_text) if q_text else 0,
                 "summary_target_requested": int(target), "summary_pending_turns": len(pending)}
        if pending and target >= COMPACT_MIN_TARGET:
            o = self.summarizer.summarize(pending, state["summary"], int(target), COMPACT_SAMPLE_IDX)
            o.target_requested, o.target_used = int(target), int(target)
            calls.append(o)
            if o.failed:
                return self._fail(o, budget_info([], budget, self.count, **extra))
            state["summary"] = o.text
            state["through"] = len(older)
            extra["summary_tokens"] = self.count(o.text)
            extra["summary_over_target"] = extra["summary_tokens"] > target
        parts = []
        if state["summary"] and target >= COMPACT_MIN_TARGET:
            parts.append(compact_block(state["summary"], state["first"], state["through"] - 1))
        else:
            extra["summary_skipped"] = bool(state["summary"] or pending)   # 예산이 모자라 요약을 보내지 않음
            if extra["summary_skipped"]:
                # rule>keep_user 의 overflow 턴과 조건을 맞춘다: 과거 문서·답변(요약)을 남기지 못한 턴은 overflow
                extra["overflow"] = True
        if q_text:
            parts.append(q_text)
        msgs = ([{"role": "user", "content": "\n\n".join(parts)}] if parts else []) + recent_msgs
        state["turn"] = len(turns)
        state["blocks"] = []
        if calls:                                   # 요약했으면 목표 기록은 _finish 가 넣는다 (_target_info)
            extra.pop("summary_target_requested", None)
        return self._finish(state, msgs, calls, budget, **extra)
