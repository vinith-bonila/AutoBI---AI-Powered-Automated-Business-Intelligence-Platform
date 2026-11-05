"""Schemas for the analyst agent: tool parameters, tool results, the per-step LLM
decision, and the final answer with its reasoning trace."""

from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, Field

from ..schemas.api import FilterValue
from ..schemas.enums import Aggregation, TimeGrain


# --------------------------------------------------------------------------
# tool parameter models — one per tool. Every analysis tool takes `filters`,
# so drilling into a slice ("March, EMEA") is the same tool with filters added.
# --------------------------------------------------------------------------
class AggregateParams(BaseModel):
    dimension: str
    measure: str | None = None
    aggregation: Aggregation = Aggregation.SUM
    sort: Literal["value_desc", "value_asc"] = "value_desc"
    limit: int = Field(10, ge=1, le=50)
    filters: list[FilterValue] = Field(default_factory=list)


class TrendParams(BaseModel):
    measure: str | None = None
    aggregation: Aggregation = Aggregation.SUM
    date_column: str | None = None
    grain: TimeGrain | None = None
    series: str | None = None
    filters: list[FilterValue] = Field(default_factory=list)


class MetricParams(BaseModel):
    measure: str | None = None
    aggregation: Aggregation = Aggregation.SUM
    filters: list[FilterValue] = Field(default_factory=list)


class DistributionParams(BaseModel):
    measure: str
    bins: int = Field(20, ge=3, le=50)
    filters: list[FilterValue] = Field(default_factory=list)


class RelationshipParams(BaseModel):
    measures: list[str] = Field(default_factory=list)
    filters: list[FilterValue] = Field(default_factory=list)


class ListValuesParams(BaseModel):
    column: str
    limit: int = Field(25, ge=1, le=100)


# --------------------------------------------------------------------------
# tool result — what an executed tool returns. `summary` and `facts` are what
# the agent reads next step; `rows` is capped and feeds the UI evidence table.
# --------------------------------------------------------------------------
class ToolResult(BaseModel):
    tool: str
    ok: bool
    summary: str = ""
    columns: list[str] = Field(default_factory=list)
    rows: list[dict[str, Any]] = Field(default_factory=list)
    facts: dict[str, Any] = Field(default_factory=dict)
    chart: dict[str, Any] | None = None
    error: str | None = None


# --------------------------------------------------------------------------
# the per-step decision the LLM returns: run a tool, or finish with an answer.
# --------------------------------------------------------------------------
class ToolCall(BaseModel):
    tool: str
    params: dict[str, Any] = Field(default_factory=dict)
    rationale: str | None = None


class AgentDecision(BaseModel):
    action: Literal["run", "finish"]
    tool_call: ToolCall | None = None
    answer: str | None = None
    key_findings: list[str] = Field(default_factory=list)


# --------------------------------------------------------------------------
# the trace: one step per executed tool, and the final grounded answer.
# --------------------------------------------------------------------------
class AgentStep(BaseModel):
    tool: str
    params: dict[str, Any] = Field(default_factory=dict)
    rationale: str | None = None
    ok: bool = True
    summary: str = ""
    columns: list[str] = Field(default_factory=list)
    rows: list[dict[str, Any]] = Field(default_factory=list)
    chart: dict[str, Any] | None = None
    error: str | None = None


class AgentAnswer(BaseModel):
    question: str
    answer: str
    key_findings: list[str] = Field(default_factory=list)
    steps: list[AgentStep] = Field(default_factory=list)
    steps_taken: int = 0
    ai_used: bool = False
    warning: str | None = None
