"""Evaluation harness for the AI Data Analyst Agent.

Scoring is grounded in the data itself: each question's "gold" is **recomputed
deterministically** from the dataset via the agent's own query tools, never
hand-entered — so gold cannot drift when the sample data or cleaning changes.

An item's answer is judged correct only on the agent's final `answer` +
`key_findings` (not the raw step trace), so the metric reflects whether the agent
actually *concluded* correctly, not merely that a number appeared somewhere.

This module is pure logic (no LLM, no I/O) so the comparator and metrics can be
unit-tested offline; `run.py` wires in a real model and the dataset files.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any, Callable

from app.agent.schemas import AgentAnswer
from app.agent.tools import run_tool
from app.analysis.query import DatasetQuery
from app.schemas.profile import DatasetProfile

# --------------------------------------------------------------------------
# number handling — tolerant matching of figures inside free-text answers
# --------------------------------------------------------------------------
_NUM_RE = re.compile(r"\$?\s?(\d[\d,]*(?:\.\d+)?)\s*([KMB])?", re.IGNORECASE)
_MULT = {"": 1.0, "K": 1e3, "M": 1e6, "B": 1e9}


def extract_numbers(text: str) -> list[float]:
    out: list[float] = []
    for m in _NUM_RE.finditer(text or ""):
        raw = m.group(1).replace(",", "")
        try:
            val = float(raw)
        except ValueError:
            continue
        out.append(val * _MULT[(m.group(2) or "").upper()])
    return out


def number_present(numbers: list[float], gold: float, *, rel: float = 0.05) -> bool:
    tol = max(0.5, abs(gold) * rel)
    return any(abs(n - gold) <= tol for n in numbers)


# --------------------------------------------------------------------------
# gold recomputation — from the dataset, via the tools
# --------------------------------------------------------------------------
def recompute_metric(spec: dict[str, Any], query: DatasetQuery, profile: DatasetProfile) -> float | None:
    res = run_tool("metric", spec, query, profile)
    return res.facts.get("value") if res.ok else None


def recompute_top(spec: dict[str, Any], query: DatasetQuery, profile: DatasetProfile) -> str | None:
    params = {"limit": 1, "sort": spec.get("sort", "value_desc"), **spec}
    res = run_tool("aggregate_by_dimension", params, query, profile)
    if res.ok and res.rows:
        return str(res.rows[0]["label"])
    return None


# --------------------------------------------------------------------------
# scoring one item
# --------------------------------------------------------------------------
@dataclass
class EvalResult:
    id: str
    dataset: str
    tags: list[str]
    correct: bool
    steps_taken: int
    invalid_calls: int
    finished: bool
    detail: str


def check_answer(
    answer: AgentAnswer, expect: dict[str, Any], query: DatasetQuery, profile: DatasetProfile
) -> tuple[bool, str]:
    blob = " ".join([answer.answer or "", *answer.key_findings]).lower()
    numbers = extract_numbers(blob)
    ok = True
    notes: list[str] = []

    if "metric" in expect:
        gold = recompute_metric(expect["metric"], query, profile)
        if gold is None:
            ok = False
            notes.append("metric: gold could not be computed")
        else:
            hit = number_present(numbers, gold)
            ok = ok and hit
            notes.append(f"metric gold≈{gold:.2f} {'✓' if hit else '✗'}")

    if "top" in expect:
        label = recompute_top(expect["top"], query, profile)
        if label is None:
            ok = False
            notes.append("top: gold could not be computed")
        else:
            hit = label.lower() in blob
            ok = ok and hit
            notes.append(f"top gold='{label}' {'✓' if hit else '✗'}")

    for text in expect.get("text", []):
        hit = str(text).lower() in blob
        ok = ok and hit
        notes.append(f"text '{text}' {'✓' if hit else '✗'}")

    return ok, "; ".join(notes)


def evaluate(
    items: list[dict[str, Any]],
    datasets: dict[str, tuple[DatasetProfile, DatasetQuery]],
    run_fn: Callable[[str, DatasetProfile, DatasetQuery], AgentAnswer],
) -> list[EvalResult]:
    """Run each question through `run_fn` and score it. `run_fn` is synchronous
    (the caller wraps any async agent), so this stays easy to test offline."""
    results: list[EvalResult] = []
    for item in items:
        name = item["dataset"]
        if name not in datasets:
            continue
        profile, query = datasets[name]
        answer = run_fn(item["question"], profile, query)
        correct, detail = check_answer(answer, item.get("expect", {}), query, profile)
        invalid = sum(1 for s in answer.steps if not s.ok)
        results.append(EvalResult(
            id=item["id"], dataset=name, tags=item.get("tags", []),
            correct=correct, steps_taken=answer.steps_taken, invalid_calls=invalid,
            finished=answer.warning is None, detail=detail,
        ))
    return results


# --------------------------------------------------------------------------
# aggregate metrics
# --------------------------------------------------------------------------
@dataclass
class Summary:
    n: int
    accuracy: float
    avg_steps: float
    invalid_call_rate: float
    finished_rate: float
    by_tag: dict[str, float] = field(default_factory=dict)


def summarize(results: list[EvalResult]) -> Summary:
    n = len(results)
    if n == 0:
        return Summary(0, 0.0, 0.0, 0.0, 0.0, {})
    total_steps = sum(r.steps_taken for r in results)
    total_invalid = sum(r.invalid_calls for r in results)
    by_tag: dict[str, list[bool]] = {}
    for r in results:
        for tag in r.tags or ["untagged"]:
            by_tag.setdefault(tag, []).append(r.correct)
    return Summary(
        n=n,
        accuracy=sum(r.correct for r in results) / n,
        avg_steps=total_steps / n,
        invalid_call_rate=(total_invalid / total_steps) if total_steps else 0.0,
        finished_rate=sum(r.finished for r in results) / n,
        by_tag={t: sum(v) / len(v) for t, v in sorted(by_tag.items())},
    )


def format_report(summary: Summary, results: list[EvalResult]) -> str:
    lines = [
        "AI Data Analyst Agent — evaluation",
        "=" * 44,
        f"Questions         : {summary.n}",
        f"Answer accuracy   : {summary.accuracy:.0%}",
        f"Avg steps/question: {summary.avg_steps:.2f}",
        f"Invalid-call rate : {summary.invalid_call_rate:.0%}",
        f"Finished in budget: {summary.finished_rate:.0%}",
        "",
        "By difficulty tag:",
    ]
    for tag, acc in summary.by_tag.items():
        lines.append(f"  {tag:<12} {acc:.0%}")
    lines += ["", "Per question:"]
    for r in results:
        mark = "PASS" if r.correct else "FAIL"
        lines.append(f"  [{mark}] {r.id:<22} steps={r.steps_taken} — {r.detail}")
    return "\n".join(lines)
