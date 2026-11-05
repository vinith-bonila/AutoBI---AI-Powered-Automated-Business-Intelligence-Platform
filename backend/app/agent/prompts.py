"""Prompts for the analyst agent: the system contract, the per-step prompt, and
the forced-finish prompt used when the step budget is spent."""

from __future__ import annotations

import json
from typing import Any

from ..schemas.profile import DatasetProfile
from .tools import TOOLS

SYSTEM = """\
You are a careful data analyst working over ONE dataset. You answer the user's
question by choosing analysis TOOLS to run, reading the computed results, and
drilling deeper until you can answer.

You NEVER do arithmetic yourself and NEVER invent numbers — the tools compute
every figure. You NEVER write SQL.

Each turn, respond with a SINGLE JSON object, exactly one of:
  {"action":"run","tool_call":{"tool":"<name>","params":{...},"rationale":"<short why>"}}
  {"action":"finish","answer":"<1-4 sentence answer>","key_findings":["<fact>","<fact>"]}

Rules:
- Use ONLY the tools listed below and the EXACT column names given in the schema.
- To investigate a slice (one month, one region, one product), re-run a tool with
  `filters`. A filter is {"column":"<col>","operator":"eq|in|between|gte|lte","value":<v or [lo,hi]>}.
  Use operator "between" with a [start, end] value for a date range.
- Take the fewest steps that reach a defensible answer. The moment you can answer,
  finish — do not keep running tools.
- Every statement in your final answer must rest on figures the tools returned; cite them.
- If a tool returns an error, read it and correct your next call.

TOOLS:
%s
"""


def _catalog() -> str:
    return "\n".join(f"- {t.name}: {t.description}" for t in TOOLS.values())


SYSTEM = SYSTEM % _catalog()


def _p(params: dict[str, Any]) -> str:
    try:
        return json.dumps(params, default=str, separators=(",", ":"))[:200]
    except (TypeError, ValueError):
        return str(params)[:200]


def history_text(history: list[dict[str, Any]]) -> str:
    if not history:
        return "No steps run yet."
    lines = []
    for i, h in enumerate(history, 1):
        if "ran" not in h and "note" in h:
            lines.append(f"{i}. (feedback) {h['note']}")
        elif h.get("error"):
            lines.append(f"{i}. {h['ran']}({_p(h.get('params', {}))}) -> ERROR: {h['error']}")
        else:
            lines.append(f"{i}. {h['ran']}({_p(h.get('params', {}))}) -> {h.get('result', '')}")
    return "Steps so far:\n" + "\n".join(lines)


def step_prompt(
    question: str, profile: DatasetProfile, history: list[dict[str, Any]], remaining: int
) -> str:
    schema = json.dumps(profile.compact(), default=str, indent=None)
    return (
        f"Dataset: {profile.name}\n"
        f"Schema (types, roles, ranges, sample values):\n{schema}\n\n"
        f'Question: "{question}"\n\n'
        f"{history_text(history)}\n\n"
        f"You have {remaining} step(s) left. Decide the next step now as a single JSON object."
    )


def final_prompt(question: str, history: list[dict[str, Any]]) -> str:
    return (
        f'Question: "{question}"\n\n'
        f"You have used your analysis budget. Everything you computed:\n"
        f"{history_text(history)}\n\n"
        'Now FINISH. Return {"action":"finish","answer":"...","key_findings":[...]} using ONLY '
        "these results. Do not request another tool."
    )
