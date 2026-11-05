"""Phase 2 — analyst agent orchestrator loop.

A scripted (fake) LLM returns a fixed sequence of decisions, so the loop's
behaviour — drill-down, step budget, de-duplication, bad-call feedback and the
deterministic fallback — is verified without any API key or network.
"""

from __future__ import annotations

import asyncio

import pandas as pd
import pytest

from app.agent.orchestrator import run_analysis
from app.agent.schemas import AgentDecision, ToolCall
from app.analysis.query import DatasetQuery
from app.config import Settings
from app.profiling.profiler import profile_dataset


@pytest.fixture(scope="module")
def dataset():
    monthly = {"2026-01": 100, "2026-02": 110, "2026-03": 40, "2026-04": 120}
    rows = []
    for month, base in monthly.items():
        for region, share in (("EMEA", 0.5), ("APAC", 0.3), ("AMER", 0.2)):
            amt = 5 if (month == "2026-03" and region == "EMEA") else base * share
            rows.append({"date": f"{month}-15", "region": region, "sales": amt})
    df = pd.DataFrame(rows)
    df["date"] = pd.to_datetime(df["date"])
    settings = Settings(ai_provider="none")
    profile = profile_dataset(df, dataset_id="t", name="sales.csv", settings=settings)
    query = DatasetQuery(df)
    yield profile, query
    query.close()


class FakeAI:
    """Returns scripted AgentDecision objects, one per structured() call."""

    def __init__(self, decisions, *, enabled=True):
        self._decisions = list(decisions)
        self._enabled = enabled
        self.calls = 0

    @property
    def is_enabled(self):
        return self._enabled

    @property
    def provider_name(self):
        return "fake"

    @property
    def model_name(self):
        return "fake"

    async def structured(self, *, system, prompt, schema, max_tokens=None, temperature=None):
        self.calls += 1
        return self._decisions.pop(0) if self._decisions else None


def _run(tool, params=None, rationale=None):
    return AgentDecision(action="run", tool_call=ToolCall(tool=tool, params=params or {}, rationale=rationale))


def _finish(answer, findings=None):
    return AgentDecision(action="finish", answer=answer, key_findings=findings or [])


def go(coro):
    return asyncio.run(coro)


MARCH = {"column": "date", "operator": "between", "value": ["2026-03-01", "2026-03-31"]}


class TestDrillDown:
    def test_agent_drills_to_root_cause(self, dataset):
        profile, query = dataset
        ai = FakeAI([
            _run("trend_over_time", {"measure": "sales", "grain": "month"}, "see the trend"),
            _run("aggregate_by_dimension",
                 {"dimension": "region", "measure": "sales", "sort": "value_asc", "filters": [MARCH]},
                 "break March down by region"),
            _finish("Sales dropped in March because EMEA collapsed to 5.",
                    ["March is the trough", "EMEA fell to 5 in March"]),
        ])
        ans = go(run_analysis("Why did sales drop in March?", profile, query,
                              ai=ai, settings=Settings(ai_provider="none")))
        assert ans.steps_taken == 2
        assert ans.ai_used is True
        assert ans.warning is None
        assert "EMEA" in ans.answer
        # The trend step found March as the trough; the drill-down found EMEA at the bottom.
        assert ans.steps[0].tool == "trend_over_time" and ans.steps[0].ok
        assert ans.steps[1].ok and ans.steps[1].rows[0]["label"] == "EMEA"
        assert ans.steps[1].rows[0]["value"] == pytest.approx(5.0)


class TestBudget:
    def test_budget_forces_finish(self, dataset):
        profile, query = dataset
        ai = FakeAI([
            _run("metric", {"measure": "sales", "aggregation": "sum"}),
            _run("metric", {"measure": "sales", "aggregation": "avg"}),
            _finish("Final synthesis.", ["f"]),  # consumed by the forced-finish call
        ])
        ans = go(run_analysis("totals?", profile, query,
                              ai=ai, settings=Settings(ai_provider="none", agent_max_steps=2)))
        assert ans.steps_taken == 2
        assert ans.warning and "budget" in ans.warning.lower()
        assert ans.answer == "Final synthesis."

    def test_budget_synthesises_when_model_wont_finish(self, dataset):
        profile, query = dataset
        ai = FakeAI([_run("metric", {"measure": "sales", "aggregation": "sum"})])  # then None
        ans = go(run_analysis("total?", profile, query,
                              ai=ai, settings=Settings(ai_provider="none", agent_max_steps=1)))
        assert ans.steps_taken == 1
        # No final answer from the model → deterministic synthesis from the trace.
        assert ans.answer and "355" in ans.answer.replace(",", "")
        assert "budget" in ans.warning.lower()


class TestGuards:
    def test_duplicate_call_is_rejected(self, dataset):
        profile, query = dataset
        ai = FakeAI([
            _run("metric", {"measure": "sales", "aggregation": "sum"}),
            _run("metric", {"measure": "sales", "aggregation": "sum"}),  # identical → fed back
            _finish("done", []),
        ])
        ans = go(run_analysis("q", profile, query, ai=ai, settings=Settings(ai_provider="none")))
        assert ans.steps_taken == 1  # the duplicate did not execute
        assert ans.answer == "done"

    def test_missing_tool_call_is_fed_back(self, dataset):
        profile, query = dataset
        ai = FakeAI([
            AgentDecision(action="run", tool_call=None),  # malformed
            _run("metric", {"measure": "sales", "aggregation": "sum"}),
            _finish("ok", []),
        ])
        ans = go(run_analysis("q", profile, query, ai=ai, settings=Settings(ai_provider="none")))
        assert ans.steps_taken == 1
        assert ans.answer == "ok"

    def test_invalid_tool_call_recorded_and_loop_continues(self, dataset):
        profile, query = dataset
        ai = FakeAI([
            _run("metric", {"measure": "revenue"}),  # unknown column → error step
            _finish("done", []),
        ])
        ans = go(run_analysis("q", profile, query, ai=ai, settings=Settings(ai_provider="none")))
        assert ans.steps_taken == 1
        assert ans.steps[0].ok is False and "Unknown column" in ans.steps[0].error
        assert ans.answer == "done"


class TestFallback:
    def test_ai_disabled_uses_deterministic_planner(self, dataset):
        profile, query = dataset
        ai = FakeAI([], enabled=False)
        ans = go(run_analysis("What is the total sales?", profile, query,
                              ai=ai, settings=Settings(ai_provider="none")))
        assert ai.calls == 0  # the agent loop never ran
        assert ans.ai_used is False
        assert ans.warning and "disabled" in ans.warning.lower()
        assert ans.answer  # the keyword planner produced an answer
        assert ans.steps_taken == 1

    def test_model_silent_returns_graceful_answer(self, dataset):
        profile, query = dataset
        ai = FakeAI([])  # enabled, but no decisions → structured() returns None
        ans = go(run_analysis("q", profile, query, ai=ai, settings=Settings(ai_provider="none")))
        assert ans.steps_taken == 0
        assert ans.warning and "did not respond" in ans.warning.lower()
        assert ans.answer  # the graceful "could not reach a conclusion" message
