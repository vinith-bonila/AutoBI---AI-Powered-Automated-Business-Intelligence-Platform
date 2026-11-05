# AutoBI → AI Data Analyst Agent — Implementation Plan

An agentic upgrade to AutoBI's "Ask" feature. The LLM plans a multi-step analysis
**one step at a time** by choosing a *tool* (a parameterised wrapper over the existing
`DatasetQuery` methods), reads the computed result, and decides whether to drill
deeper — until it can answer. The LLM decides *what to run and how to interpret*;
`DatasetQuery` / DuckDB compute every number.

**Golden Rule preserved:** no LLM-generated figures, and **no raw SQL** — the agent
selects from safe, parameterised query builders, so there is zero injection surface.

## Loop

```
Question → [ step: choose a tool + params | or: finish with answer ]
               │ validate against real columns/roles
               ▼
          DatasetQuery runs it → rows → compact result summary
               │ appended to history
               └──► loop (budget-capped, de-duped) ──► answer + step trace + charts
```

## Guardrails
- **Step budget** `AGENT_MAX_STEPS` (default 6); on limit → force best-answer-so-far.
- **Stop decision** each step (LLM returns a tool call *or* a final answer).
- **De-dup / no-progress guard** — identical tool+params rejected, fed back as feedback.
- **Validation = self-correction** — invalid tool call → error *observation*, not a crash.
- **Deterministic fallback** — AI off / loop fails → existing `ask.py` keyword planner.
- **Grounding** — each step sees schema + roles + distinct values of small dimensions +
  compact summaries of prior results. Never raw rows.

## Tool surface (wraps methods already in `analysis/query.py`)

| Tool | Wraps | Use |
|---|---|---|
| `aggregate_by_dimension` | `aggregate_by_dimension` | rank / compare groups |
| `trend_over_time` | `time_series` | trend by day/week/month/quarter/year |
| `metric` | `scalar` / `row_count` | a single total / average / count |
| `distribution` | `histogram` | spread of one measure |
| `relationship` | `correlation_matrix` / `scatter` | how two measures move together |
| `list_values` | `distinct_values` / `column_range` | discover values to filter on |

Every analysis tool accepts `filters: [FilterValue]` (reusing `FilterOperator`
eq/in/between/gte/lte), so drilling into "March, EMEA" is the same tool + filters.

## Files

**New**
- `backend/app/agent/schemas.py` — tool param models, `ToolResult`, `AgentStep`,
  `AgentDecision` (run-tool | finish), `AgentAnswer`.
- `backend/app/agent/tools.py` — tool registry: param model, executor, result summariser.
- `backend/app/agent/orchestrator.py` — the loop.
- `backend/app/agent/prompts.py` — system + per-step templates.
- `backend/evals/analyst/` — `questions.jsonl`, `run.py`, `README.md`.
- Tests: `test_agent_tools.py`, `test_agent_orchestrator.py`, `test_analyst_api.py`,
  `test_analyst_eval.py`.
- `frontend/components/dashboard/AnalystChat.tsx` — chat box + step trace + charts.

**Changed (additive)**
- `backend/app/api/routes/datasets.py` — `POST /api/datasets/{id}/analyst` → `AgentAnswer`.
- `backend/app/config.py` — `agent_enabled`, `agent_max_steps=6`.
- `frontend/lib/api.ts` + dashboard view — wire the chat panel.

## `/analyst` response
`{ question, answer, key_findings[], steps[ {tool, params, rationale, result_summary,
evidence_table?, chart?} ], charts[], steps_taken, ai_used, warning? }` — the UI shows
the conclusion **and** the transparent, number-backed reasoning trail.

## Evaluation
- `questions.jsonl`: NL question + gold key-fact/value (computed deterministically) over
  the bundled sample datasets, tagged single-step → multi-step drill-down.
- **Metrics:** final-answer accuracy (value/fact matches gold within tolerance);
  efficiency (avg steps, % invalid/duplicate calls, % answered within budget).
- **CI:** offline test drives the loop with a *scripted* LLM to prove drill-down, budget,
  de-dup, fallback and summarisation deterministically. Accuracy run needs a key → `run.py`.

## Phases (each: build → tests → diff → approval)
1. **Tool registry** + param schemas + validation + result summariser (no LLM).
2. **Orchestrator loop** + prompts + budget/stop/de-dup guards + deterministic fallback.
3. **`/analyst` endpoint** + tests.
4. **Eval harness** + methodology.
5. **Chat UI** (chat box, trace, charts).

## Acceptance criteria
- Tools reject bad columns/roles/aggregations and validate filters; summariser caps rows.
- Loop drills down, respects budget, de-dups, falls back when AI off — proven with a
  stubbed LLM.
- `/analyst` returns a correct, grounded answer + trace on sample data; existing `/ask`
  and all current tests stay green (≥245).
- No LLM-authored numbers anywhere; `run.py` produces the metrics table.
