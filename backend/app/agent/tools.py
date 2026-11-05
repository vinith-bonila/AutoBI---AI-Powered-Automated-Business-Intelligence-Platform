"""The analyst agent's tool registry.

Each tool is a safe, parameterised wrapper over a `DatasetQuery` method. Tools
validate their parameters against the dataset's real columns and roles, execute
deterministically in DuckDB, and return a compact `ToolResult` the agent reads to
decide its next step. No tool emits raw SQL, and none produces a number the query
engine did not compute.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Callable

import pandas as pd
from pydantic import BaseModel, ValidationError

from ..analysis.query import DatasetQuery, QueryError
from ..schemas.enums import Aggregation, InferredType, TimeGrain
from ..schemas.profile import DatasetProfile
from ..utils.formatting import compact_number, humanize
from .schemas import (
    AggregateParams,
    DistributionParams,
    ListValuesParams,
    MetricParams,
    RelationshipParams,
    ToolResult,
    TrendParams,
)

ROW_CAP = 15  # most rows handed back to the agent / UI per step


class ToolError(ValueError):
    """A tool call that cannot run as asked — surfaced to the agent as feedback."""


# --------------------------------------------------------------------------
# validation helpers — give the agent precise, correctable feedback
# --------------------------------------------------------------------------
def _columns(profile: DatasetProfile) -> str:
    return ", ".join(c.name for c in profile.columns)


def _require(profile: DatasetProfile, name: str):
    col = profile.column(name)
    if col is None:
        raise ToolError(f"Unknown column `{name}`. Available columns: {_columns(profile)}.")
    return col


def _measure(profile: DatasetProfile, name: str | None) -> str | None:
    if name is None:
        return None
    col = _require(profile, name)
    if col.inferred_type != InferredType.NUMERIC:
        raise ToolError(
            f"`{name}` is {col.inferred_type.value}, not numeric, so it cannot be "
            "aggregated as a measure. Use it as a dimension or filter instead."
        )
    return name


def _dimension(profile: DatasetProfile, name: str) -> str:
    _require(profile, name)
    return name


def _date(profile: DatasetProfile, name: str) -> str:
    col = _require(profile, name)
    if col.inferred_type != InferredType.DATETIME:
        raise ToolError(f"`{name}` is not a date column, so it can't be used for a trend.")
    return name


def _num(v: Any) -> str:
    try:
        return compact_number(float(v))
    except (TypeError, ValueError):
        return str(v)


def _measure_label(measure: str | None, agg: Aggregation) -> str:
    return "record count" if measure is None else humanize(measure)


def _fmt_filters(filters) -> str:
    if not filters:
        return ""
    parts = [f"{f.column} {f.operator.value} {f.value}" for f in filters]
    return " where " + ", ".join(parts)


def _grain(profile: DatasetProfile, date_column: str, requested: TimeGrain | None) -> TimeGrain:
    if requested:
        return requested
    col = profile.column(date_column)
    if col and col.datetime and col.datetime.suggested_grain:
        try:
            return TimeGrain(col.datetime.suggested_grain)
        except ValueError:
            pass
    return TimeGrain.MONTH


# --------------------------------------------------------------------------
# executors
# --------------------------------------------------------------------------
def _run_aggregate(query: DatasetQuery, profile: DatasetProfile, p: AggregateParams) -> ToolResult:
    _dimension(profile, p.dimension)
    measure = _measure(profile, p.measure)
    agg = p.aggregation if measure else Aggregation.COUNT
    frame = query.aggregate_by_dimension(
        p.dimension, measure, agg, filters=p.filters, limit=p.limit, sort=p.sort
    ).dropna(subset=["value"])
    label = _measure_label(measure, agg)
    if frame.empty:
        return ToolResult(
            tool="aggregate_by_dimension", ok=True,
            summary=f"No rows matched for {label} by {p.dimension}{_fmt_filters(p.filters)}.",
            facts={"n_groups": 0},
        )
    rows = [
        {"label": str(r["label"]), "value": round(float(r["value"]), 4)}
        for _, r in frame.head(ROW_CAP).iterrows()
    ]
    head = ", ".join(f"{r['label']}={_num(r['value'])}" for r in rows[:5])
    more = f" … ({len(frame)} groups)" if len(frame) > 5 else ""
    direction = "lowest" if p.sort == "value_asc" else "highest"
    summary = (
        f"{agg.value} of {label} by {humanize(p.dimension)}{_fmt_filters(p.filters)} — "
        f"{direction} first: {head}{more}."
    )
    return ToolResult(
        tool="aggregate_by_dimension", ok=True, summary=summary,
        columns=["label", "value"], rows=rows,
        facts={
            "dimension": p.dimension, "measure": label, "aggregation": agg.value,
            "top": rows[:5], "n_groups": int(len(frame)),
        },
    )


def _run_trend(query: DatasetQuery, profile: DatasetProfile, p: TrendParams) -> ToolResult:
    date_col = p.date_column or profile.primary_date_column
    if not date_col:
        raise ToolError("This dataset has no date column, so a trend can't be computed.")
    _date(profile, date_col)
    measure = _measure(profile, p.measure)
    agg = p.aggregation if measure else Aggregation.COUNT
    grain = _grain(profile, date_col, p.grain)
    series = p.series
    if series:
        _dimension(profile, series)
    frame = query.time_series(
        date_col, measure, agg, grain, filters=p.filters, series=series
    ).dropna(subset=["period"])
    label = _measure_label(measure, agg)
    if len(frame) < 2:
        return ToolResult(
            tool="trend_over_time", ok=True,
            summary=f"Not enough dated rows to describe a trend of {label}{_fmt_filters(p.filters)}.",
            facts={"n_periods": int(len(frame))},
        )

    if series:
        rows = [
            {"period": str(r["period"])[:10], "series": str(r["series"]), "value": round(float(r["value"]), 4)}
            for _, r in frame.head(ROW_CAP).iterrows()
        ]
        summary = (
            f"{agg.value} of {label} by {grain.value} split by {humanize(series)}"
            f"{_fmt_filters(p.filters)} — {len(frame)} points across series."
        )
        return ToolResult(
            tool="trend_over_time", ok=True, summary=summary,
            columns=["period", "series", "value"], rows=rows,
            facts={"measure": label, "grain": grain.value, "series": series},
        )

    values = pd.to_numeric(frame["value"], errors="coerce")
    first, last = float(values.iloc[0]), float(values.iloc[-1])
    change = ((last - first) / abs(first) * 100) if first else None
    peak_i = int(values.to_numpy().argmax())
    trough_i = int(values.to_numpy().argmin())
    peak_period = str(frame["period"].iloc[peak_i])[:10]
    trough_period = str(frame["period"].iloc[trough_i])[:10]
    rows = [
        {"period": str(r["period"])[:10], "value": round(float(r["value"]), 4)}
        for _, r in frame.iterrows()
    ][:ROW_CAP]
    chg = f" ({change:+.1f}%)" if change is not None else ""
    summary = (
        f"{label} by {grain.value}{_fmt_filters(p.filters)}: {_num(first)} → {_num(last)}{chg}; "
        f"peak {_num(values.iloc[peak_i])} at {peak_period}, low {_num(values.iloc[trough_i])} at {trough_period}."
    )
    return ToolResult(
        tool="trend_over_time", ok=True, summary=summary,
        columns=["period", "value"], rows=rows,
        facts={
            "measure": label, "grain": grain.value,
            "first": round(first, 4), "last": round(last, 4),
            "change_pct": round(change, 2) if change is not None else None,
            "peak_period": peak_period, "trough_period": trough_period,
            "n_periods": int(len(frame)),
        },
    )


def _run_metric(query: DatasetQuery, profile: DatasetProfile, p: MetricParams) -> ToolResult:
    measure = _measure(profile, p.measure)
    agg = p.aggregation
    if measure is None:
        agg = Aggregation.COUNT
        value: float | None = float(query.row_count(p.filters))
    else:
        value = query.scalar(measure, agg, p.filters)
    label = _measure_label(measure, agg)
    if value is None:
        return ToolResult(
            tool="metric", ok=True,
            summary=f"{agg.value} of {label}{_fmt_filters(p.filters)} could not be computed (no matching rows).",
            facts={"value": None},
        )
    summary = f"{agg.value} of {label}{_fmt_filters(p.filters)} = {_num(value)}."
    return ToolResult(
        tool="metric", ok=True, summary=summary,
        columns=["metric", "value"],
        rows=[{"metric": f"{agg.value} {label}", "value": round(value, 4)}],
        facts={"measure": label, "aggregation": agg.value, "value": round(value, 4)},
    )


def _run_distribution(query: DatasetQuery, profile: DatasetProfile, p: DistributionParams) -> ToolResult:
    _measure(profile, p.measure)
    lo = query.scalar(p.measure, Aggregation.MIN, p.filters)
    hi = query.scalar(p.measure, Aggregation.MAX, p.filters)
    med = query.scalar(p.measure, Aggregation.MEDIAN, p.filters)
    mean = query.scalar(p.measure, Aggregation.AVG, p.filters)
    if lo is None:
        return ToolResult(
            tool="distribution", ok=True,
            summary=f"No numeric values for {p.measure}{_fmt_filters(p.filters)}.",
            facts={},
        )
    frame = query.histogram(p.measure, bins=p.bins, filters=p.filters)
    rows = [
        {"bin": str(r["label"]), "count": int(r["count"])}
        for _, r in frame.iterrows()
    ][:ROW_CAP]
    summary = (
        f"Distribution of {humanize(p.measure)}{_fmt_filters(p.filters)}: "
        f"min {_num(lo)}, median {_num(med)}, mean {_num(mean)}, max {_num(hi)}."
    )
    return ToolResult(
        tool="distribution", ok=True, summary=summary,
        columns=["bin", "count"], rows=rows,
        facts={"min": _r(lo), "median": _r(med), "mean": _r(mean), "max": _r(hi)},
    )


def _run_relationship(query: DatasetQuery, profile: DatasetProfile, p: RelationshipParams) -> ToolResult:
    measures = list(p.measures)
    for m in measures:
        _measure(profile, m)
    if len(measures) < 2:
        measures = (profile.measure_columns or profile.numeric_columns)[:6]
    if len(measures) < 2:
        raise ToolError("Need at least two numeric measures to compute a relationship.")
    frame = query.correlation_matrix(measures, filters=p.filters)
    pairs = [
        (str(r.x), str(r.y), float(r.value))
        for r in frame.itertuples()
        if r.x < r.y and r.value is not None and not pd.isna(r.value)
    ]
    if not pairs:
        return ToolResult(
            tool="relationship", ok=True,
            summary="No usable correlations (constant or all-missing columns).", facts={},
        )
    pairs.sort(key=lambda t: abs(t[2]), reverse=True)
    rows = [{"x": a, "y": b, "correlation": round(v, 4)} for a, b, v in pairs[:ROW_CAP]]
    head = ", ".join(f"{humanize(a)}~{humanize(b)}: {v:+.2f}" for a, b, v in pairs[:4])
    summary = f"Strongest correlations{_fmt_filters(p.filters)}: {head}."
    return ToolResult(
        tool="relationship", ok=True, summary=summary,
        columns=["x", "y", "correlation"], rows=rows,
        facts={"strongest": rows[:4]},
    )


def _run_list_values(query: DatasetQuery, profile: DatasetProfile, p: ListValuesParams) -> ToolResult:
    col = _require(profile, p.column)
    if col.inferred_type == InferredType.NUMERIC:
        lo, hi = query.column_range(p.column)
        return ToolResult(
            tool="list_values", ok=True,
            summary=f"{humanize(p.column)} is numeric, ranging {_num(lo)} to {_num(hi)}.",
            columns=["min", "max"], rows=[{"min": _r(lo), "max": _r(hi)}],
            facts={"min": _r(lo), "max": _r(hi)},
        )
    values = query.distinct_values(p.column, limit=p.limit)
    rows = [{"value": v} for v in values]
    shown = ", ".join(values[:15])
    summary = f"{humanize(p.column)} has {len(values)} value(s) shown: {shown}."
    return ToolResult(
        tool="list_values", ok=True, summary=summary,
        columns=["value"], rows=rows, facts={"values": values[: p.limit]},
    )


def _r(v: Any) -> float | None:
    try:
        return None if v is None or pd.isna(v) else round(float(v), 4)
    except (TypeError, ValueError):
        return None


# --------------------------------------------------------------------------
# registry
# --------------------------------------------------------------------------
@dataclass(frozen=True)
class Tool:
    name: str
    description: str
    params: type[BaseModel]
    run: Callable[[DatasetQuery, DatasetProfile, Any], ToolResult]


TOOLS: dict[str, Tool] = {
    "aggregate_by_dimension": Tool(
        "aggregate_by_dimension",
        "Rank or compare groups: aggregate a measure by one dimension (top/bottom categories). "
        "Params: dimension, measure?, aggregation(sum|avg|min|max|count|count_distinct|median), "
        "sort(value_desc|value_asc), limit, filters.",
        AggregateParams, _run_aggregate,
    ),
    "trend_over_time": Tool(
        "trend_over_time",
        "Aggregate a measure over the date column by day/week/month/quarter/year to see a trend. "
        "Params: measure?, aggregation, date_column?, grain?, series?(split by a dimension), filters.",
        TrendParams, _run_trend,
    ),
    "metric": Tool(
        "metric",
        "Compute a single number: a total, average, min, max, median, count or distinct count, "
        "optionally over a filtered slice. Params: measure?, aggregation, filters.",
        MetricParams, _run_metric,
    ),
    "distribution": Tool(
        "distribution",
        "Summarise the spread of one numeric measure (min/median/mean/max + histogram bins). "
        "Params: measure, bins, filters.",
        DistributionParams, _run_distribution,
    ),
    "relationship": Tool(
        "relationship",
        "Measure how numeric measures move together (Pearson correlation). "
        "Params: measures(>=2; defaults to the key measures), filters.",
        RelationshipParams, _run_relationship,
    ),
    "list_values": Tool(
        "list_values",
        "Discover what values a column holds (distinct categories, or the numeric range), so you "
        "can choose a filter to drill down. Params: column, limit.",
        ListValuesParams, _run_list_values,
    ),
}


def tool_names() -> list[str]:
    return list(TOOLS)


def run_tool(
    name: str, raw_params: dict[str, Any] | None, query: DatasetQuery, profile: DatasetProfile
) -> ToolResult:
    """Validate and execute a tool call, returning a ToolResult.

    An unknown tool, bad parameters, an unknown column or an incompatible role all
    return `ok=False` with a readable `error` rather than raising — so the agent can
    read the feedback and correct its next step.
    """
    tool = TOOLS.get(name)
    if tool is None:
        return ToolResult(
            tool=name, ok=False,
            error=f"Unknown tool `{name}`. Available tools: {', '.join(TOOLS)}.",
        )
    try:
        params = tool.params.model_validate(raw_params or {})
    except ValidationError as exc:
        return ToolResult(tool=name, ok=False, error=_short_validation(exc))
    try:
        return tool.run(query, profile, params)
    except (ToolError, QueryError) as exc:
        return ToolResult(tool=name, ok=False, error=str(exc))


def _short_validation(exc: ValidationError) -> str:
    bits = []
    for err in exc.errors()[:4]:
        loc = ".".join(str(p) for p in err.get("loc", ()))
        bits.append(f"{loc}: {err.get('msg', '')}")
    return "Invalid parameters — " + "; ".join(bits)
