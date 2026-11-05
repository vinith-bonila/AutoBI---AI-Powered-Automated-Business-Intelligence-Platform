"""The analyst agent's control loop.

Each turn the LLM returns an `AgentDecision` — run a tool or finish. The loop
validates and executes tool calls deterministically, summarises each result back
into the next prompt, and enforces the guardrails: a step budget, de-duplication
of identical calls, readable feedback on bad calls, and a deterministic fallback
when AI is unavailable. The model decides what to run; DuckDB computes the numbers.
"""

from __future__ import annotations

import json
from typing import Any

from ..ai.client import AIService
from ..analysis.query import DatasetQuery
from ..config import Settings
from ..schemas.api import FilterValue
from ..schemas.profile import DatasetProfile
from ..services import ask as ask_service
from ..utils.logging import get_logger
from . import prompts
from .schemas import AgentAnswer, AgentDecision, AgentStep
from .tools import ROW_CAP, run_tool

log = get_logger(__name__)


def _canonical(params: dict[str, Any]) -> str:
    try:
        return json.dumps(params, sort_keys=True, default=str)
    except (TypeError, ValueError):
        return str(params)


def _observation(tool: str, params: dict[str, Any], result) -> dict[str, Any]:
    obs: dict[str, Any] = {"ran": tool, "params": params}
    if result.ok:
        obs["result"] = result.summary
    else:
        obs["error"] = result.error
    return obs


def _to_step(tool: str, params: dict[str, Any], rationale: str | None, result) -> AgentStep:
    return AgentStep(
        tool=tool, params=params, rationale=rationale, ok=result.ok,
        summary=result.summary, columns=result.columns, rows=result.rows,
        chart=result.chart, error=result.error,
    )


def _synthesize(question: str, steps: list[AgentStep], warning: str | None) -> AgentAnswer:
    """Deterministic fallback answer built from the step trace (no LLM)."""
    good = [s for s in steps if s.ok and s.summary]
    if good:
        answer = good[-1].summary
        findings = [s.summary for s in good][-3:]
    else:
        answer = "I could not reach a conclusion from this dataset within the step budget."
        findings = []
    return AgentAnswer(
        question=question, answer=answer, key_findings=findings, steps=steps,
        steps_taken=len(steps), ai_used=True, warning=warning,
    )


async def _fallback(
    question: str, profile: DatasetProfile, query: DatasetQuery,
    *, ai: AIService, settings: Settings, base_filters: list[FilterValue],
) -> AgentAnswer:
    """When AI is disabled: answer deterministically via the keyword planner."""
    resp = await ask_service.answer_question(
        question, profile, query, ai=ai, settings=settings, base_filters=base_filters
    )
    step = AgentStep(
        tool="deterministic_plan", params={}, ok=True,
        summary=resp.interpretation or resp.answer,
        columns=resp.table_columns, rows=resp.table[:ROW_CAP],
    )
    return AgentAnswer(
        question=question, answer=resp.answer,
        key_findings=[resp.answer] if resp.answer else [],
        steps=[step], steps_taken=1, ai_used=resp.ai_used,
        warning=resp.warning or "AI is disabled — answered with the deterministic planner.",
    )


async def run_analysis(
    question: str,
    profile: DatasetProfile,
    query: DatasetQuery,
    *,
    ai: AIService,
    settings: Settings,
    base_filters: list[FilterValue] | None = None,
) -> AgentAnswer:
    """Run the agentic analysis loop and return a grounded answer with its trace."""
    base_filters = list(base_filters or [])
    if not (ai.is_enabled and settings.agent_enabled):
        return await _fallback(
            question, profile, query, ai=ai, settings=settings, base_filters=base_filters
        )

    max_steps = max(1, int(settings.agent_max_steps))
    steps: list[AgentStep] = []
    history: list[dict[str, Any]] = []
    seen: set[tuple[str, str]] = set()
    warning: str | None = None

    for taken in range(max_steps):
        remaining = max_steps - taken
        decision = await ai.structured(
            system=prompts.SYSTEM,
            prompt=prompts.step_prompt(question, profile, history, remaining),
            schema=AgentDecision,
            temperature=0.1,
        )
        if decision is None:
            warning = "The analyst model did not respond; returning the best answer so far."
            break

        if decision.action == "finish":
            if decision.answer and decision.answer.strip():
                return AgentAnswer(
                    question=question, answer=decision.answer.strip(),
                    key_findings=decision.key_findings, steps=steps,
                    steps_taken=len(steps), ai_used=True, warning=warning,
                )
            # Finished without an answer — synthesise from the trace.
            return _synthesize(question, steps, warning)

        tc = decision.tool_call
        if tc is None or not tc.tool:
            history.append({"note": "You chose action=run but gave no tool_call. "
                                    "Provide tool_call with a tool and params, or finish."})
            continue

        key = (tc.tool, _canonical(tc.params))
        if key in seen:
            history.append({"note": f"You already ran {tc.tool} with those exact parameters. "
                                    "Try a different tool, a different breakdown or filter, or finish."})
            continue
        seen.add(key)

        # Merge any base (dashboard) filters in, without the model having to know them.
        merged = _with_base_filters(tc.params, base_filters)
        result = run_tool(tc.tool, merged, query, profile)
        steps.append(_to_step(tc.tool, tc.params, tc.rationale, result))
        history.append(_observation(tc.tool, tc.params, result))
        log.info("agent step %d: %s ok=%s", taken + 1, tc.tool, result.ok)

    # Budget spent (or model went quiet) without a finish — force a final synthesis.
    if warning is None:
        warning = "Reached the analysis step budget."
    final = await ai.structured(
        system=prompts.SYSTEM,
        prompt=prompts.final_prompt(question, history),
        schema=AgentDecision,
        temperature=0.2,
    )
    if final is not None and final.answer and final.answer.strip():
        return AgentAnswer(
            question=question, answer=final.answer.strip(),
            key_findings=final.key_findings, steps=steps,
            steps_taken=len(steps), ai_used=True, warning=warning,
        )
    return _synthesize(question, steps, warning)


def _with_base_filters(
    params: dict[str, Any] | None, base_filters: list[FilterValue]
) -> dict[str, Any]:
    params = dict(params or {})
    if not base_filters:
        return params
    existing = params.get("filters") or []
    base = [f.model_dump(mode="json") for f in base_filters]
    params["filters"] = base + list(existing)
    return params
