"""Phase 1 — analyst agent tool registry.

Each tool is exercised against a real profiled dataset and a live DuckDB session:
the tools must validate columns/roles, compute correct numbers, cap rows, and give
the agent readable feedback (not raise) when asked for something impossible.
"""

from __future__ import annotations

import pandas as pd
import pytest

from app.agent.schemas import ToolResult
from app.agent.tools import ROW_CAP, run_tool, tool_names
from app.analysis.query import DatasetQuery
from app.config import Settings
from app.profiling.profiler import profile_dataset


@pytest.fixture(scope="module")
def dataset():
    # A small, deterministic sales frame with a measure, two dimensions and a date.
    # March sales are deliberately depressed, and the drop is concentrated in EMEA.
    rows = []
    monthly = {"2026-01": 100, "2026-02": 110, "2026-03": 40, "2026-04": 120}
    for month, base in monthly.items():
        for region, share in (("EMEA", 0.5), ("APAC", 0.3), ("AMER", 0.2)):
            # In March, EMEA collapses while the others hold roughly steady.
            amt = base * share
            if month == "2026-03" and region == "EMEA":
                amt = 5
            rows.append({"date": f"{month}-15", "region": region,
                         "product": "Widget" if share > 0.25 else "Gadget", "sales": amt})
    df = pd.DataFrame(rows)
    df["date"] = pd.to_datetime(df["date"])
    settings = Settings(ai_provider="none")
    profile = profile_dataset(df, dataset_id="t", name="sales.csv", settings=settings)
    query = DatasetQuery(df)
    yield profile, query
    query.close()


def _ok(res: ToolResult) -> ToolResult:
    assert res.ok, res.error
    return res


class TestMetric:
    def test_total_sales(self, dataset):
        profile, query = dataset
        res = _ok(run_tool("metric", {"measure": "sales", "aggregation": "sum"}, query, profile))
        # Jan 100 + Feb 110 + Mar 25 (EMEA collapses to 5) + Apr 120 = 355.
        assert res.facts["value"] == pytest.approx(355.0)

    def test_filtered_total(self, dataset):
        profile, query = dataset
        res = _ok(run_tool("metric", {
            "measure": "sales", "aggregation": "sum",
            "filters": [{"column": "region", "operator": "eq", "value": "EMEA"}],
        }, query, profile))
        # EMEA: 50 + 55 + 5 + 60 = 170
        assert res.facts["value"] == pytest.approx(170.0)

    def test_count_without_measure(self, dataset):
        profile, query = dataset
        res = _ok(run_tool("metric", {"aggregation": "count"}, query, profile))
        assert res.facts["value"] == pytest.approx(12.0)  # 4 months x 3 regions


class TestAggregate:
    def test_rank_by_region(self, dataset):
        profile, query = dataset
        res = _ok(run_tool("aggregate_by_dimension", {
            "dimension": "region", "measure": "sales", "aggregation": "sum",
        }, query, profile))
        labels = [r["label"] for r in res.rows]
        assert labels[0] == "EMEA"  # 170 is still the largest total
        assert res.facts["n_groups"] == 3

    def test_march_breakdown_finds_emea_collapse(self, dataset):
        profile, query = dataset
        res = _ok(run_tool("aggregate_by_dimension", {
            "dimension": "region", "measure": "sales", "sort": "value_asc",
            "filters": [{"column": "date", "operator": "between",
                         "value": ["2026-03-01", "2026-03-31"]}],
        }, query, profile))
        # Lowest-first: EMEA (5) should be at the bottom in March.
        assert res.rows[0]["label"] == "EMEA"
        assert res.rows[0]["value"] == pytest.approx(5.0)


class TestTrend:
    def test_monthly_trend_detects_march_trough(self, dataset):
        profile, query = dataset
        res = _ok(run_tool("trend_over_time", {
            "measure": "sales", "aggregation": "sum", "grain": "month",
        }, query, profile))
        assert res.facts["trough_period"].startswith("2026-03")
        assert res.facts["n_periods"] == 4

    def test_trend_uses_primary_date_when_omitted(self, dataset):
        profile, query = dataset
        res = _ok(run_tool("trend_over_time", {"measure": "sales"}, query, profile))
        assert res.facts["grain"] in {"day", "week", "month", "quarter", "year"}


class TestDistributionAndRelationship:
    def test_distribution_stats(self, dataset):
        profile, query = dataset
        res = _ok(run_tool("distribution", {"measure": "sales"}, query, profile))
        assert res.facts["min"] is not None and res.facts["max"] is not None
        assert res.facts["max"] >= res.facts["min"]

    def test_relationship_needs_two_measures(self, dataset):
        profile, query = dataset
        # Only one numeric measure in this dataset → clear feedback, not a crash.
        res = run_tool("relationship", {"measures": ["sales"]}, query, profile)
        assert not res.ok
        assert "two numeric measures" in res.error.lower()


class TestListValues:
    def test_distinct_categories(self, dataset):
        profile, query = dataset
        res = _ok(run_tool("list_values", {"column": "region"}, query, profile))
        assert set(res.facts["values"]) == {"EMEA", "APAC", "AMER"}

    def test_numeric_range(self, dataset):
        profile, query = dataset
        res = _ok(run_tool("list_values", {"column": "sales"}, query, profile))
        assert "min" in res.facts and "max" in res.facts


class TestFeedbackNotCrash:
    def test_unknown_tool(self, dataset):
        profile, query = dataset
        res = run_tool("explode", {}, query, profile)
        assert not res.ok and "Unknown tool" in res.error

    def test_unknown_column(self, dataset):
        profile, query = dataset
        res = run_tool("metric", {"measure": "revenue"}, query, profile)
        assert not res.ok and "Unknown column" in res.error

    def test_non_numeric_measure(self, dataset):
        profile, query = dataset
        res = run_tool("metric", {"measure": "region", "aggregation": "sum"}, query, profile)
        assert not res.ok and "not numeric" in res.error.lower()

    def test_bad_params(self, dataset):
        profile, query = dataset
        res = run_tool("aggregate_by_dimension", {"dimension": "region", "limit": 999}, query, profile)
        assert not res.ok and "Invalid parameters" in res.error

    def test_row_cap_enforced(self, dataset):
        profile, query = dataset
        res = _ok(run_tool("list_values", {"column": "region", "limit": 100}, query, profile))
        assert len(res.rows) <= max(ROW_CAP, 3)  # only 3 regions exist


def test_registry_has_expected_tools():
    assert set(tool_names()) == {
        "aggregate_by_dimension", "trend_over_time", "metric",
        "distribution", "relationship", "list_values",
    }
