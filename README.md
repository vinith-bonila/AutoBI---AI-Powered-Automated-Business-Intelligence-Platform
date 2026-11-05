# AutoBI — AI-Powered Automated Business Intelligence

**Drop in a CSV. Get an interactive dashboard, an AI analyst that explains it,
and a Power BI project you can open.**

AutoBI does the work a data analyst normally does by hand — profiling, cleaning,
statistics, KPI selection, chart design — and it does it for *any* structured
tabular dataset. A sales file and an HR file produce entirely different KPIs,
charts and insights from the same code path. Nothing is templated.

```mermaid
flowchart LR
    A[📄 CSV] --> B[Profile<br/>& Clean]
    B --> C[Analyse<br/>EDA]
    C --> D[KPIs<br/>& Charts]
    D --> E[📊 Dashboard]
    E --> F[🤖 Ask the<br/>AI analyst]
    E --> G[⬇ Export to<br/>Power BI]

    classDef hot fill:#4F8CFF,stroke:#2563EB,color:#fff
    classDef warm fill:#A78BFA,stroke:#7C3AED,color:#fff
    class E hot
    class F,G warm
```

---

## The one rule that shapes everything

> **Numbers are computed. Never generated.**

Every KPI value, trend, correlation and insight figure is calculated
deterministically in Python (pandas + DuckDB). The optional LLM only *chooses*
what matters and *narrates* it — it never produces a number, and never writes
SQL. An AI-written insight citing a metric the engine did not compute is
discarded automatically.

```mermaid
flowchart TB
    subgraph DET["🔒 Deterministic — owns every number"]
        Q[DuckDB query layer]
        S[Statistics · KPIs · Charts]
        Q --> S
    end

    subgraph LLM["💭 LLM — owns only judgement"]
        P[Which metrics matter]
        N[How to say it in English]
    end

    S -- "computed values" --> V{Validator}
    LLM -- "proposals &<br/>wording" --> V
    V -- "✅ traceable to a metric" --> OUT[Dashboard / Answer]
    V -- "❌ cites an unknown number" --> X[Discarded]

    classDef det fill:#064E3B,stroke:#34D399,color:#ECFDF5
    classDef llm fill:#3B0764,stroke:#A78BFA,color:#F5F3FF
    classDef bad fill:#7F1D1D,stroke:#FB7185,color:#FEF2F2
    class Q,S det
    class P,N llm
    class X bad
    style DET fill:#0B2F24,stroke:#34D399,color:#ECFDF5
    style LLM fill:#241046,stroke:#A78BFA,color:#F5F3FF
```

**Why it matters:** the dashboard is reproducible and auditable. Run it twice,
get identical figures. Turn the AI off and the numbers do not change — only the
prose does.

---

## How it works — the pipeline

Upload returns immediately with a `dataset_id`; the pipeline runs in the
background and the UI polls per-step progress.

```mermaid
flowchart TD
    U([CSV upload]) --> P1["1 · PARSE<br/>everything as strings,<br/>size &amp; type limited"]
    P1 --> P2["2 · PROFILE<br/>types, cardinality, missing %,<br/>semantic role per column"]
    P2 --> P3["3 · CLEAN<br/>currency/percent parsing, mixed dates,<br/>de-dup — every change logged"]
    P3 --> P4["4 · RE-PROFILE<br/>the cleaned frame"]
    P4 --> P5["5 · ANALYSE<br/>stats, correlations, trends,<br/>segments, outliers, anomalies"]
    P5 --> P6["6 · DISCOVER KPIs<br/>rule patterns vs. actual columns"]
    P5 --> P7["7 · RECOMMEND CHARTS<br/>visualisation grammar"]
    P6 --> V{"8 · VALIDATE<br/>the spec"}
    P7 --> V
    AI(["LLM proposal<br/>(optional)"]) -.-> V
    V --> D([📊 DashboardSpecification])
    D --> R[Fixed React components render it]

    classDef step fill:#1E293B,stroke:#475569,color:#E2E8F0
    classDef gate fill:#78350F,stroke:#FBBF24,color:#FFFBEB
    classDef out fill:#064E3B,stroke:#34D399,color:#ECFDF5
    class P1,P2,P3,P4,P5,P6,P7 step
    class V gate
    class D,R out
```

**Re-profiling is deliberate.** The cleaned frame is profiled a *second* time so
every downstream stage reasons about the data as it will actually be queried,
not as it arrived.

**The dashboard is a specification, not generated code.** The LLM emits a small
typed proposal; the backend compiles it into a validated
`DashboardSpecification` that fixed React components render. The model never
writes frontend code or SQL.

---

## 🤖 The AI Data Analyst agent

Ask *"why did revenue drop in March?"* and the agent plans a multi-step
investigation — it picks a tool, reads the computed result, and drills deeper
until it can answer.

```mermaid
sequenceDiagram
    participant You
    participant Agent as 🤖 Agent
    participant Tools as Tool registry
    participant DB as DuckDB

    You->>Agent: "Why did revenue drop in March?"
    loop up to 6 steps
        Agent->>Tools: pick a tool + typed params
        Tools->>DB: parameterised query
        DB-->>Tools: computed rows
        Tools-->>Agent: observation
        Note over Agent: decides the next step<br/>from what came back
    end
    Agent-->>You: answer + every figure + full trace
```

It chooses from six typed tools — `aggregate_by_dimension`, `trend_over_time`,
`metric`, `distribution`, `relationship`, `list_values` — all Pydantic-validated
wrappers over the query layer.

| Property | How |
|---|---|
| **Cannot hallucinate a number** | Tools return computed rows; the model only selects and narrates |
| **Cannot write SQL** | Arguments are typed params, not free text |
| **Bounded** | Step budget, de-duplication of repeated calls, feedback on bad calls |
| **Auditable** | The full reasoning trace ships with the answer |
| **Degrades safely** | No API key → a deterministic planner answers instead |

An eval harness (`backend/evals/analyst/`) scores answers against gold values
**recomputed from the data**, so the benchmark cannot drift from reality.

```bash
cd backend && python -m evals.analyst.run     # needs AI_PROVIDER + AI_API_KEY
```

---

## ⬇ Take it to your BI tool

AutoBI's semantic model — typed columns, roles, format strings, DAX measures —
serialises into the documented, text-based project format of each major tool.

```mermaid
flowchart LR
    SM[(Semantic model<br/>typed columns · measures)]
    SM --> PBI["POWER BI<br/>.pbip · TMDL model + report"]
    SM --> TAB["TABLEAU<br/>.tds · typed fields"]
    SM --> LOOK["LOOKER<br/>.lkml · dimensions &amp; measures"]
    SM --> OTHER["Excel · CSV · JSON<br/>Markdown · data dictionary"]

    classDef src fill:#1E3A8A,stroke:#60A5FA,color:#EFF6FF
    classDef tool fill:#1E293B,stroke:#475569,color:#E2E8F0
    class SM src
    class PBI,TAB,LOOK,OTHER tool
```

### The Power BI export is a real, working project

Not a screenshot, not a CSV — a `.pbip` that opens in Power BI Desktop with
your dashboard already built:

- **Rows embedded in the model** via `Table.FromRows` over a compressed Base64
  blob — the same mechanism Power BI's own *Enter data* uses. No file paths to
  repair, no encoding traps.
- **A three-page report** — Overview (KPI cards, slicers, charts), Breakdowns
  (treemaps, matrix, combo chart), Records — under a dark custom theme.
- **Real DAX measures** generated from your KPIs: `Profit Margin` becomes
  `DIVIDE(SUM([Profit]), SUM([Sales]))`.
- **Interactive out of the box** — slicers (including a date range slider) and
  cross-filtering across all pages.

> **No `.pbix`.** That format is an undocumented binary with no supported way to
> produce a valid file. Fabricating one would ship a document that does not
> open. `.pbip` is the correct, Git-friendly, *documented* target.

Open it in four steps: **download → extract the zip → open the `.pbip` →
press Refresh.** (A `.pbip` stores the model *definition*, not a data cache, so
the first open always materialises rows through one refresh. It needs no setup.)

---

## Platform features

AutoBI is a customisable BI workspace, not a one-shot report generator.

| | |
|---|---|
| **Customize** | Theme (Light / Dark / Professional), 7 palettes or custom colours, 5 layouts, show/hide/reorder/reformat KPIs. Charts recolour live. |
| **Time aggregation** | Daily → Yearly re-buckets the underlying data (`DATE_TRUNC`), not a relabel. |
| **Change any chart** | Switch type (only valid combinations offered), change axes or aggregation, duplicate, remove, drag-to-reorder. |
| **Add visualization** | Build a chart with no code, with a live preview. |
| **Ask your data** | Grounded Q&A — computed first, phrased second, always with supporting metrics and a chart. |
| **AI Data Analyst** | The multi-step agent above, with its full reasoning trace. |
| **Saved views** | Persist and reload named dashboard configurations. |
| **Export** | PNG, PDF, cleaned CSV, Excel, Markdown report, data dictionary, dashboard config, semantic model, **Power BI / Tableau / Looker**. |

## Analysis features

- **Dataset profiling** — per-column types, missing %, cardinality, duplicates,
  and a *semantic role* (currency, quantity, percentage, dimension, time,
  identifier, geo, flag…) inferred from both name and values, each with the
  evidence that produced it.
- **Automated cleaning** — currency/percent parsing, mixed-format dates,
  numeric-string coercion, whitespace and casing normalisation, safe de-dup,
  with a full audit report and a 0–100 quality score.
- **EDA engine** — descriptive statistics, correlations with significance, time
  trends with growth rates, segment analysis with concentration/Gini, IQR
  outliers and time-series anomalies.
- **KPI discovery** — rule patterns matched against the dataset's actual columns
  and inferred domain: profit margin, AOV, conversion rate, ROAS, attrition
  rate — chosen dynamically, never from a fixed list.
- **Chart recommendation** — a visualisation-grammar rule set proposes charts
  and a deterministic validator rejects the nonsense: a pie of 4,000 ids, a line
  chart with no date axis, a donut of averages.
- **Data quality view** — the full cleaning log, missing-value strategy, column
  profile, and a preview of the cleaned data.

---

## Tech stack

| Layer | Choices |
|-------|---------|
| Frontend | Next.js 16 (App Router), React 19, TypeScript, Tailwind CSS 4, Recharts |
| Backend | Python 3.13, FastAPI, pandas, NumPy, SciPy, DuckDB, Pydantic v2 |
| AI | Provider-agnostic (Anthropic / OpenAI-compatible), fully optional |
| Storage | Local filesystem or Supabase Storage, behind a `StorageBackend` interface |

---

## Project structure

```
backend/
  app/
    agent/        🤖 analyst agent: tool registry, orchestrator loop, prompts
    ai/           provider-agnostic LLM client, prompts, JSON repair
    analysis/     DuckDB query layer + EDA engine
    api/          FastAPI routes + dependencies (no business logic)
    charts/       chart recommendation + deterministic validator
    cleaning/     auditable cleaning pipeline
    insights/     deterministic insights + LLM narration
    kpi/          KPI catalogue + discovery/calculation engine
    profiling/    type detection + semantic role inference
    schemas/      Pydantic contracts (the system's backbone)
    services/     storage, pipeline, dashboard assembly, BI-tool exporters
    utils/        CSV I/O, coercion, formatting, serialization
  evals/analyst/  agent evaluation harness + question set
  tests/          308 tests across 16 files
data/
  generate_samples.py   creates realistic messy test datasets
frontend/
  app/            landing, analyze (progress), dashboard pages
  components/     ui, upload, dashboard, charts, insights, quality
  lib/            typed API client, formatting, chart theme
  types/          TypeScript mirrors of the backend contracts
docs/
  ARCHITECTURE.md · ANALYST_AGENT_PLAN.md
```

---

## Quick start

Prerequisites: **Python 3.11+** (3.13 recommended) and **Node.js 20+**.

```bash
# 1 — backend
cd backend
python -m venv .venv
.venv\Scripts\activate          # Windows
source .venv/bin/activate       # macOS/Linux
pip install -r requirements.txt
cp .env.example .env            # optional — defaults work as-is

# 2 — sample data (optional)
python ../data/generate_samples.py

# 3 — frontend
cd ../frontend
npm install
cp .env.local.example .env.local
```

Then run both, in two terminals:

```bash
uvicorn app.main:app --reload --port 8000   # from backend/
```

```bash
npm run dev                                  # from frontend/
```

Open **http://localhost:3000** and drop in a CSV from `data/samples/`.
API docs live at **http://127.0.0.1:8000/docs**.

---

## Environment variables

All backend config lives in `backend/.env` (see `.env.example`). Every value has
a working default — **the app runs with no `.env` at all.**

| Variable | Default | Meaning |
|----------|---------|---------|
| `AI_PROVIDER` | `none` | `anthropic`, `openai`, or `none` (deterministic mode) |
| `AI_MODEL` | `claude-sonnet-5` | Model id for the chosen provider |
| `AI_API_KEY` | *(empty)* | Provider API key. **Never exposed to the frontend.** |
| `AI_BASE_URL` | *(empty)* | Override for OpenAI-compatible endpoints |
| `AGENT_MAX_STEPS` | `6` | Step budget for the analyst agent loop |
| `MAX_UPLOAD_BYTES` | `104857600` | Upload size limit (100 MB) |
| `MAX_ROWS_ANALYZED` | `1000000` | Row cap per dataset |
| `RETENTION_HOURS` | `24` | Datasets older than this are purged on startup |
| `CORS_ORIGINS` | `http://localhost:3000,…` | Allowed frontend origins |

The frontend reads one public variable, `NEXT_PUBLIC_API_URL`.

### Enabling AI

```bash
# backend/.env
AI_PROVIDER=anthropic
AI_MODEL=claude-sonnet-5
AI_API_KEY=sk-ant-...
```

…or any OpenAI-compatible endpoint:

```bash
AI_PROVIDER=openai
AI_MODEL=gpt-4o-mini
AI_API_KEY=sk-...
AI_BASE_URL=https://api.openai.com/v1
```

> 🔐 Keep the key server-side. Never commit it, and never prefix it with
> `NEXT_PUBLIC_` — that ships it to every browser.

---

## API

| Method & path | Purpose |
|---------------|---------|
| `POST /api/datasets` | Upload a CSV; returns a `dataset_id` and starts analysis |
| `GET /api/datasets` | List analysed datasets |
| `GET /api/datasets/{id}/status` | Poll pipeline progress (per-step) |
| `GET /api/datasets/{id}` | Full dashboard payload (spec, profile, quality, analysis) |
| `GET /api/datasets/{id}/preview` | Sample of the cleaned data |
| `GET /api/datasets/{id}/fields` | Column metadata for the customization UI |
| `POST /api/datasets/{id}/kpis` | Recompute KPI values under filters |
| `POST /api/datasets/{id}/charts/{chart_id}/data` | Chart data under a set of filters |
| `POST /api/datasets/{id}/charts/execute` | Run an ad-hoc (switched/custom) chart |
| `POST /api/datasets/{id}/charts/validate` | Validate a chart & list valid types |
| `POST /api/datasets/{id}/ask` | Grounded natural-language Q&A |
| `POST /api/datasets/{id}/analyst` | 🤖 Multi-step agent: answer + reasoning trace |
| `GET` / `POST /api/datasets/{id}/dashboards` | Saved views |
| `GET /api/datasets/{id}/export/{kind}` | Export — see table below |
| `DELETE /api/datasets/{id}` | Delete a dataset |
| `GET /api/config` | Capability flags for the frontend (never the API key) |
| `GET /api/health` · `/api/health/db` | Liveness · deep storage check |

**Export kinds:** `cleaned-csv`, `excel`, `report`, `config`, `data-dictionary`,
`semantic-model`, `powerbi-project`, `tableau-tds`, `looker-lkml`.

---

## Example datasets

`data/generate_samples.py` creates four realistic, deliberately *messy* datasets
— currency symbols, percent strings, mixed date formats, duplicates, missing
values, inconsistent casing — plus edge cases:

| Dataset | Detected domain | Example KPIs |
|---------|-----------------|--------------|
| `ecommerce_sales.csv` (~20k orders) | **sales** | Total Revenue, Profit Margin, AOV, Return Rate |
| `hr_employees.csv` (2.4k people) | **hr** | Headcount, Attrition Rate, Total Salary |
| `marketing_campaigns.csv` | **marketing** | Conversion Rate, ROAS, Cost per Acquisition |
| `financial_transactions.csv` | **finance** | Total Amount, Effective Tax Rate |

Uploading each produces a visibly different dashboard — proof the system reads
the data rather than templating it.

---

## Testing

```bash
cd backend && pytest        # 308 tests
```

Coverage spans CSV parsing, profiling, cleaning, the query layer (including SQL
injection attempts), KPI calculation, chart validation, dashboard-spec
validation, the AI JSON-repair/retry/fallback path, insight grounding, the agent
loop and its tools, the BI-tool exporters, and the full API surface against the
real pipeline.

Edge cases covered include empty columns, all-categorical and all-numeric
datasets, datasets with no dates, three-row datasets and malformed input. The
export tests go further and assert the traps that fail *silently* in Power BI —
a visual whose `queryRef` has no matching field, a role name that is wrong for
its visual type, a year column being summed, numbers embedded as text.

---

## Design decisions

- **Deterministic core, AI at the edges.** Statistics must be reproducible and
  correct, so Python owns them; naming, ranking and narration benefit from
  judgement, so the LLM contributes there — behind validation. Full rationale in
  `docs/ARCHITECTURE.md`.
- **Typed contracts as the backbone.** Pydantic schemas are the interface
  between every stage, and TypeScript mirrors them on the frontend.
- **Untrusted input, throughout.** Uploads are size- and type-limited, parsed as
  strings, and every DuckDB query is built from validated column names with
  bound parameters — an attacker-controlled or hallucinated column name is
  rejected, never executed.
- **Graceful degradation over hard dependency.** No API key, no AI features —
  but never a broken page and never a fabricated number.

---

## Roadmap

- Persist datasets and dashboards in PostgreSQL (the `StorageBackend` interface
  is already the seam).
- Authentication and multi-user workspaces; shareable dashboard links.
- More chart types (funnel, choropleth, box plot) and drill-down.
- Streaming progress over WebSockets instead of polling.
- Scheduled email digests.

---

## License

Provided as a portfolio / reference implementation.
