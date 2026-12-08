"""AutoBI — Technical Project Report. 20-page publication-quality PDF built with
reportlab, styled after the reference field guide. Content is grounded in the
repository (FastAPI backend, DuckDB query layer, Next.js frontend, Supabase
deployment); nothing here is invented beyond what the code supports."""
from __future__ import annotations
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from reportlab.pdfgen import canvas as rl_canvas
import rep_primitives as rp
from rep_primitives import *  # noqa

OUT = sys.argv[1] if len(sys.argv) > 1 else "Project_Technical_Report.pdf"

SECTIONS = {
    2: "Overview", 3: "Overview", 4: "Overview",
    5: "Architecture", 6: "Architecture",
    7: "Data Pipeline", 8: "Data Pipeline", 9: "Data Pipeline",
    10: "Serving Layer", 11: "Serving Layer", 12: "Serving Layer", 13: "Serving Layer",
    14: "Reliability", 15: "Architecture", 16: "Quality & Evaluation",
    17: "Performance", 18: "Deployment", 19: "Design & Limitations", 20: "Conclusion",
}


# ============================================================ 1 — COVER
def cover(c):
    kicker(c, MARGIN, PAGE_H - 70, "Data & Analytics Engineering  ·  Technical Project Report  ·  2026", VIOLET)
    hline(c, MARGIN, PAGE_H - 80, CONTENT_W, HAIR, 1)
    text(c, MARGIN, PAGE_H - 132, "AutoBI", FB, 46, INK)
    c.setFillColor(VIOLET); c.rect(MARGIN, PAGE_H - 150, 150, 4, stroke=0, fill=1)
    text(c, MARGIN, PAGE_H - 180, "Automated Business Intelligence", F, 20, INK)
    text(c, MARGIN, PAGE_H - 202, "From any CSV to a trustworthy, interactive dashboard", FO, 12, PURPLE)

    y = PAGE_H - 232
    y = para(c, MARGIN, y,
        "AutoBI turns an uploaded spreadsheet into a cleaned, profiled, fully interactive "
        "dashboard and answers plain-language questions about it. Its defining principle is a "
        "strict separation of concerns: deterministic Python and in-process SQL compute every "
        "number, while a language model is used only to phrase results — never to produce them.",
        F, 10.5, BODY, CONTENT_W, leading=15.5)

    y -= 6
    cx = MARGIN
    for lab in ["FastAPI", "Pandas", "DuckDB", "SciPy", "Next.js 16", "Recharts", "Supabase", "Render"]:
        cx += chip(c, cx, y - 14, lab, fill=LAV, fg=VIOLET, size=7.4) + 7
        if cx > MARGIN + CONTENT_W - 70:
            cx = MARGIN; y -= 22
    y -= 30

    # ---- hero architecture visual ----
    text(c, MARGIN, y, "SYSTEM AT A GLANCE", FB, 8, VIOLET, spacing=2.2); y -= 16
    gx, gw = MARGIN, CONTENT_W
    # ingest lane
    group_box(c, gx, y - 66, gw, 66, "Ingest pipeline · per upload", VIOLET)
    steps = [("Upload", "CSV/XLSX", "entry"), ("Clean", "type infer", "accentL"),
             ("Profile", "roles", "accentL"), ("Analyze", "stats·KPIs", "accentL"),
             ("Dashboard", "spec", "endpoint")]
    bw = (gw - 24 - 4 * 12) / 5
    for i, (t, s, k) in enumerate(steps):
        bx = gx + 12 + i * (bw + 12)
        dbox(c, bx, y - 56, bw, 34, t, s, kind=k, tsize=8.4, ssize=6.8)
        if i < 4:
            arrow_h(c, bx + bw + 1, bx + bw + 11, y - 39, color=FAINT)
    y -= 66
    arrow_v(c, gx + gw / 2, y, y - 14, color=VIOLET)
    y -= 14
    # storage + serve
    group_box(c, gx, y - 60, gw, 60, "Storage  +  Serving  ·  per request", PURPLE)
    sb = (gw - 24 - 4 * 12) / 5
    serve = [("Storage", "files + DB", "store"), ("Query", "DuckDB", "accentL"),
             ("Charts", "render", "accentL"), ("Ask", "NL Q&A", "accentL"),
             ("Export", "CSV·model", "endpoint")]
    for i, (t, s, k) in enumerate(serve):
        bx = gx + 12 + i * (sb + 12)
        dbox(c, bx, y - 50, sb, 34, t, s, kind=k, accent=PURPLE, tsize=8.4, ssize=6.8)
        if i < 4:
            arrow_h(c, bx + sb + 1, bx + sb + 11, y - 33, color=FAINT)
    y -= 70
    legend(c, gx, y, [(INK, "entry"), (VIOLET, "endpoint"),
                      (HexColor("#EAF4EF"), "storage"), (WHITE, "process", True)])

    # footer
    hline(c, MARGIN, 64, CONTENT_W, HAIR, 1)
    text(c, MARGIN, 50, "A technical report on the architecture, implementation and evaluation of AutoBI",
         F, 8.5, MUTED)
    text(c, PAGE_W - MARGIN, 50, "20 pages", FB, 9, INK, align="r")
    text(c, PAGE_W - MARGIN, 38, "Deterministic analytics · grounded AI narration", F, 7.6, FAINT, align="r")


# ============================================= 2 — EXECUTIVE SUMMARY
def summary(c):
    y = page_header(c, "Overview · Executive Summary", "Executive Summary & Problem",
        "Business intelligence tools are powerful but demand setup: defining a schema, writing "
        "queries, and hand-building charts for each dataset. AutoBI removes that first mile for "
        "ad-hoc analysis while keeping the one guarantee BI cannot compromise — correct numbers.")
    section_label(c, MARGIN, y, "The problem"); y -= 16
    y = bullets(c, MARGIN, y, [
        ("Setup cost.", "Turning a raw spreadsheet into a useful dashboard means manual typing, cleaning, query-writing and chart configuration."),
        ("Dataset lock-in.", "Most quick scripts hard-code column names and break on the next file."),
        ("AI's trust gap.", "Letting a language model answer data questions directly risks confident, fabricated figures — unacceptable in BI."),
    ], CONTENT_W, size=9.2)
    y -= 6
    section_label(c, MARGIN, y, "The approach"); y -= 16
    y = bullets(c, MARGIN, y, [
        ("Automate the first mile.", "Upload a CSV; AutoBI infers types, profiles columns, computes analytics and assembles a dashboard with no configuration."),
        ("Stay dataset-independent.", "Nothing is hard-coded to a domain; the same code serves e-commerce, HR or marketing data."),
        ("Separate compute from language.", "Deterministic Python and DuckDB produce every figure; the LLM only narrates — so a hallucinated number is structurally impossible."),
    ], CONTENT_W, size=9.2)
    y -= 4
    cards_row(c, MARGIN, y, CONTENT_W, [
        ("9-stage pipeline", "Upload to dashboard as a tracked background job.", VIOLET),
        ("245 tests", "Deterministic path covered independently of the LLM.", PURPLE),
        ("$0 deployable", "Two containers on Render + Supabase, free tier.", GREEN),
    ], h=62)
    lens(c, 60, [
        ("Why it exists", "Removes manual setup for ad-hoc analytics without sacrificing numerical trust.", VIOLET),
        ("How it works", "Deterministic pipeline computes; a pluggable LLM explains.", PURPLE),
        ("How to measure", "Works-on-any-CSV rate; test coverage of the compute path.", GREEN),
        ("Trade-off", "More engineering than a prompt-only tool, far more reliable.", AMBER),
    ])


# ============================================= 3 — OBJECTIVES & SCOPE
def objectives(c):
    y = page_header(c, "Overview · Objectives", "Objectives & Scope",
        "The project targets a specific, bounded problem: automated exploratory BI over a single "
        "tabular file. Scope is drawn deliberately so the correctness guarantees stay enforceable.")
    cw = (CONTENT_W - 16) / 2
    section_label(c, MARGIN, y, "In scope");
    section_label(c, MARGIN + cw + 16, y, "Out of scope (by design)"); y -= 16
    bullets(c, MARGIN, y, [
        "Single-file CSV / TSV / Excel ingestion",
        "Automatic type inference & cleaning",
        "Column profiling and semantic roles",
        "Deterministic stats, KPIs and charts",
        "Grounded natural-language Q&A",
        "Save / share views; export & semantic model",
    ], cw, size=8.8, marker=VIOLET)
    bullets(c, MARGIN + cw + 16, y, [
        "Multi-table joins / relational modelling",
        "Live database or warehouse connectors",
        "Row-level user auth inside a dataset",
        "Write-back or data editing",
        "Streaming / real-time ingestion",
        "LLM-authored numbers (never permitted)",
    ], cw, size=8.8, marker=FAINT)
    y -= 112
    section_label(c, MARGIN, y, "Measurable objectives"); y -= 14
    y = compare(c, MARGIN, y, CONTENT_W,
        ["Objective", "How it is realised", "Signal of success"],
        [
            ("Dataset independence", "Inference & role detection from data, not config", "Runs on unseen CSVs without edits"),
            ("Numerical correctness", "All figures from Pandas / DuckDB, tested", "Parity with manual calculation"),
            ("Grounded AI", "LLM narrates pre-computed results only", "No fabricated figures in answers"),
            ("Operational viability", "Dockerised, health-checked, $0 hostable", "Live shareable deployment"),
        ], label_w=CONTENT_W * 0.24)


# ============================================= 4 — SYSTEM OVERVIEW
def overview(c):
    y = page_header(c, "Overview · System", "System Overview & The Golden Rule",
        "AutoBI is organised around one invariant that governs every module: the language model "
        "never produces a number. Understanding this split is the key to understanding the system.")
    text(c, MARGIN, y, "THE CORE LOOP", FB, 8, VIOLET, spacing=2.2); y -= 24
    steps = [("Upload", "any CSV/XLSX", "entry"), ("Understand", "types · roles", "accentL"),
             ("Compute", "Python · DuckDB", "accentL"), ("Present", "charts · answers", "endpoint")]
    bw = (CONTENT_W - 3 * 16) / 4
    for i, (t, s, k) in enumerate(steps):
        bx = MARGIN + i * (bw + 16)
        dbox(c, bx, y - 36, bw, 36, t, s, kind=k, tsize=9.5, ssize=7.4)
        if i < 3:
            arrow_h(c, bx + bw + 2, bx + bw + 14, y - 18, color=FAINT)
    y -= 52
    # two-lane responsibility split
    cw = (CONTENT_W - 16) / 2
    rrect(c, MARGIN, y - 92, cw, 92, r=8, fill=PANEL, stroke=HAIR, lw=1)
    c.setFillColor(VIOLET); c.roundRect(MARGIN, y - 92, cw, 3, 1.5, stroke=0, fill=1)
    text(c, MARGIN + 12, y - 18, "DETERMINISTIC CORE  ·  always on", FB, 8.5, VIOLET, spacing=0.6)
    bullets(c, MARGIN + 12, y - 34, [
        "Parsing, cleaning, type inference",
        "Profiling, quality, statistics, KPIs",
        "All SQL and chart data via DuckDB",
        "Validation of every output",
    ], cw - 24, size=8, marker=VIOLET, gap=2.5)
    bx = MARGIN + cw + 16
    rrect(c, bx, y - 92, cw, 92, r=8, fill=LAV, stroke=LAV2, lw=1)
    c.setFillColor(PURPLE); c.roundRect(bx, y - 92, cw, 3, 1.5, stroke=0, fill=1)
    text(c, bx + 12, y - 18, "GENERATIVE LAYER  ·  optional", FB, 8.5, PURPLE, spacing=0.6)
    bullets(c, bx + 12, y - 34, [
        "Maps a question to a structured plan",
        "Narrates computed results in prose",
        "Drafts insight & dashboard text",
        "Fully disabled → system still works",
    ], cw - 24, size=8, marker=PURPLE, gap=2.5)
    y -= 104
    callout(c, MARGIN, y, CONTENT_W,
        "A hallucinated figure is impossible because the model is never asked to produce one — it "
        "is handed the result and asked to phrase it. This is what makes an AI-assisted BI tool "
        "trustworthy enough to act on.", accent=VIOLET, fill=LAV, size=8.8)
    lens(c, 60, [
        ("Why it exists", "Decouples trustworthy computation from fluent explanation.", VIOLET),
        ("How it works", "A typed contract (enums, schemas) bridges the two layers.", PURPLE),
        ("How to measure", "Reproducibility of figures; AI-disabled behaviour parity.", GREEN),
        ("Trade-off", "Two code paths to maintain; correctness is the payoff.", AMBER),
    ])


# ============================================= 5 — HIGH-LEVEL ARCHITECTURE
def architecture(c):
    y = page_header(c, "Architecture · Reference", "High-Level Architecture",
        "Two pipelines meet at a storage abstraction: an offline ingest pipeline that turns a raw "
        "file into analyzed artifacts, and an online serving pipeline that answers each request. A "
        "cross-cutting control plane makes the system swappable, observable and secure.", lede_w=CONTENT_W)
    x, w = MARGIN, CONTENT_W
    # ---- OFFLINE lane ----
    gh = 74
    group_box(c, x, y - gh, w, gh, "Offline · Ingest pipeline  (asyncio background job, per upload)", VIOLET)
    ing = [("Upload", "validate bytes", "entry"), ("Parse", "read_csv_bytes", "accentL"),
           ("Profile", "types · roles", "accentL"), ("Clean", "coerce · dedupe", "accentL"),
           ("Analyze", "stats · trends", "accentL"), ("Build Spec", "KPIs · charts", "endpoint")]
    bw = (w - 24 - 5 * 9) / 6
    for i, (t, s, k) in enumerate(ing):
        bx = x + 12 + i * (bw + 9)
        dbox(c, bx, y - gh + 10, bw, 40, t, s, kind=k, tsize=8, ssize=6.5)
        if i < 5:
            arrow_h(c, bx + bw + 0.5, bx + bw + 8.5, y - gh + 30, color=FAINT)
    y -= gh
    # arrow down to storage
    arrow_v(c, x + w * 0.5, y - 2, y - 16, color=INK, lw=1.4)
    y -= 16
    # ---- STORAGE band ----
    sh = 40
    dbox(c, x + w * 0.5 - 95, y - sh, 190, sh, "Storage abstraction",
         "StorageBackend · Local filesystem  |  Supabase (Storage + Postgres)", kind="store",
         tsize=9, ssize=6.8, center=False)
    # arrows storage <-> serving
    arrow_v(c, x + w * 0.5, y - sh, y - sh - 14, color=INK, lw=1.4)
    y -= sh + 14
    # ---- ONLINE lane ----
    gh2 = 66
    group_box(c, x, y - gh2, w, gh2, "Online · Serving pipeline  (FastAPI, per request)", PURPLE)
    srv = [("Dashboard", "spec + data", "entry"), ("Query", "DuckDB engine", "accentL"),
           ("Ask", "plan→compute", "accentL"), ("Validate", "ground output", "accentL"),
           ("Export", "CSV · model", "endpoint")]
    bw2 = (w - 24 - 4 * 10) / 5
    for i, (t, s, k) in enumerate(srv):
        bx = x + 12 + i * (bw2 + 10)
        dbox(c, bx, y - gh2 + 10, bw2, 36, t, s, kind=k, accent=PURPLE, tsize=8, ssize=6.5)
        if i < 4:
            arrow_h(c, bx + bw2 + 1, bx + bw2 + 9, y - gh2 + 28, color=FAINT)
    y -= gh2 + 14
    # ---- CONTROL PLANE ----
    text(c, x, y, "CONTROL PLANE  ·  cross-cutting", FB, 7.5, MUTED, spacing=1.6); y -= 16
    cp = [("AI service", "optional LLM, pluggable"), ("Caching", "frames · query sessions"),
          ("Security", "param SQL · RLS · secrets"), ("Observability", "logs · health · retention"),
          ("Config", "env-driven settings")]
    cw = (w - 4 * 8) / 5
    for i, (t, s) in enumerate(cp):
        bx = x + i * (cw + 8)
        dbox(c, bx, y - 38, cw, 38, t, s, kind="group", tsize=8, ssize=6.6)
    y -= 50
    legend(c, x, y, [(INK, "entry point"), (VIOLET, "endpoint"),
                     (HexColor("#EAF4EF"), "storage"), (LAV, "control plane"),
                     (WHITE, "process", True)])
    y -= 30
    cards_row(c, x, y, w, [
        ("Offline pipeline", "Runs once per upload as an asyncio background job; optimised for correctness and reproducibility.", VIOLET),
        ("Online pipeline", "Runs per request under an interactive budget; optimised for speed and grounded output.", PURPLE),
        ("Control plane", "Spans both pipelines; makes the system swappable, observable, cheap and secure.", GREEN),
    ], h=70)
    lens(c, 58, [
        ("Why it exists", "One storage seam lets the same code run on a laptop or the cloud.", VIOLET),
        ("How it works", "Two pipelines decoupled by persisted artifacts and a typed contract.", PURPLE),
        ("How to measure", "Backend swap with no logic change; artifacts reproducible from raw.", GREEN),
        ("Trade-off", "More moving parts than a monolith, bought with testability and portability.", AMBER),
    ])


# ============================================= 6 — REQUEST & EXECUTION FLOW
def exec_flow(c):
    y = page_header(c, "Architecture · Execution", "Request & Execution Flow",
        "Upload returns immediately; analysis runs as a tracked asyncio background job that reports "
        "progress through nine named stages, so the UI shows real status instead of a spinner.")
    # left: sequence ; right: 9-stage tracker
    lx, lw = MARGIN, CONTENT_W * 0.46
    rx = MARGIN + lw + 22
    rw = CONTENT_W - lw - 22
    section_label(c, lx, y, "Client ↔ API sequence");
    section_label(c, rx, y, "Pipeline stages (JobTracker)")
    yy = y - 18
    seq = [("Browser", "POST /api/datasets", "entry"),
           ("API", "202 + dataset_id", "accentL"),
           ("Background job", "runs pipeline", "endpoint"),
           ("Browser", "poll /status", "accentL"),
           ("API", "progress + steps", "accentL"),
           ("Browser", "GET dashboard", "entry")]
    bw = lw
    for i, (t, s, k) in enumerate(seq):
        dbox(c, lx, yy - 30, bw, 30, t, s, kind=k, tsize=8.4, ssize=6.8)
        if i < len(seq) - 1:
            arrow_v(c, lx + 22, yy - 30, yy - 40, color=FAINT)
        yy -= 42
    # right column: 9 stages
    stages = [("1  upload", "file received"), ("2  parse", "rows × columns"),
              ("3  profile", "domain guess"), ("4  types", "num/cat/date"),
              ("5  quality", "dupes · missing"), ("6  clean", "actions applied"),
              ("7  analyze", "trends · corr"), ("8  kpi", "KPIs selected"),
              ("9  dashboard", "charts · insights")]
    yy2 = y - 18
    sh = (yy2 - 150) / 9
    for i, (t, s) in enumerate(stages):
        kind = "endpoint" if i == 8 else ("entry" if i == 0 else "accentL")
        dbox(c, rx, yy2 - sh + 3, rw, sh - 4, t, s, kind=kind, tsize=8, ssize=6.6)
        if i < 8:
            arrow_v(c, rx + 18, yy2 - sh + 3, yy2 - sh - 1, color=FAINT)
        yy2 -= sh
    callout(c, MARGIN, 150, CONTENT_W,
        "A failure at any stage marks the job failed with a user-readable message and never leaves "
        "a half-built dashboard behind; the DuckDB session is always closed in a finally block.",
        accent=AMBER, fill=AMBER_T, size=8.4)


# ============================================= 7 — INGESTION & CLEANING
def ingestion(c):
    y = page_header(c, "Data Pipeline · Ingestion", "Ingestion & Cleaning",
        "A file becomes trusted, decoded, size-bounded bytes, then a typed, tidy frame. Parsing "
        "decides what the rest of the system can know, so validation and coercion are deterministic.")
    # validation decision flow
    text(c, MARGIN, y, "UPLOAD VALIDATION  ·  reject early, fail clearly", FB, 7.6, VIOLET, spacing=1.4); y -= 22
    nodes = [("Upload", "multipart", "entry"), ("Extension", ".csv/.tsv/.txt", "accentL"),
             ("Size & MIME", "≤ 100 MB", "accentL"), ("Decode + parse", "read_csv_bytes", "accentL")]
    bw = (CONTENT_W - 60 - 3 * 12) / 4
    for i, (t, s, k) in enumerate(nodes):
        bx = MARGIN + i * (bw + 12)
        dbox(c, bx, y - 32, bw, 32, t, s, kind=k, tsize=8, ssize=6.6)
        if i < 3:
            arrow_h(c, bx + bw + 1, bx + bw + 11, y - 16, color=FAINT)
    # reject branch
    lastx = MARGIN + 3 * (bw + 12)
    okx = lastx + bw + 12
    dbox(c, okx, y - 32, 60, 32, "Frame", "typed rows", kind="endpoint", tsize=8, ssize=6.4)
    arrow_h(c, lastx + bw + 1, okx - 1, y - 16, color=FAINT)
    arrow_v(c, MARGIN + bw * 0.5, y - 32, y - 48, color=RED, dashed=True)
    dbox(c, MARGIN, y - 78, bw * 1.6, 28, "HTTP 400", "clear parse error", kind="optional", tsize=8, ssize=6.4)
    text(c, MARGIN + bw * 0.5 + 6, y - 44, "invalid", F, 6.8, RED)
    y -= 92
    section_label(c, MARGIN, y, "Deterministic cleaning actions"); y -= 14
    cw = (CONTENT_W - 16) / 2
    bullets(c, MARGIN, y, [
        "Strip whitespace; normalise unicode & empties",
        "Parse numerics — strip currency & thousands",
        "Parse dates; infer a consistent grain",
        "Cast booleans (yes/no/true/false/0/1)",
    ], cw, size=8.3, marker=VIOLET, gap=3)
    bullets(c, MARGIN + cw + 16, y, [
        "Normalise category labels; trim variants",
        "Drop duplicate rows and empty/constant columns",
        "Flag outliers on numeric columns",
        "Record every action in the quality report",
    ], cw, size=8.3, marker=VIOLET, gap=3)
    y -= 66
    y = callout(c, MARGIN, y, CONTENT_W,
        "Cleaning is pure, deterministic Python: the same file always cleans to the same frame. "
        "The frame is then re-profiled, so every downstream stage reasons about the data as it "
        "will actually be queried — not as it arrived.", accent=VIOLET, size=8.4)
    y -= 22
    cards_row(c, MARGIN, y, CONTENT_W, [
        ("Re-profiled", "Types are real after cleaning, so later stages see the queryable frame.", VIOLET),
        ("Fully logged", "Every action is recorded in the quality report with its action type.", PURPLE),
        ("Fails clearly", "An empty frame after cleaning raises a readable error, not a silent crash.", GREEN),
    ], h=66)
    lens(c, 58, [
        ("Why it exists", "Recovers real types hidden inside text; rejects hostile input.", VIOLET),
        ("How it works", "Allow-list + size guard, then ordered coercion rules.", PURPLE),
        ("How to measure", "Per-column coercion success; values lost to NaN.", GREEN),
        ("Trade-off", "Aggressive parsing can mis-type odd columns; actions are logged.", AMBER),
    ])


# ============================================= 8 — PROFILING & QUALITY
def profiling(c):
    y = page_header(c, "Data Pipeline · Profiling", "Profiling, Semantics & Quality",
        "Profiling gives each column a physical type, a business role and a trust signal — the "
        "metadata every later stage depends on to choose aggregations, charts and answers.")
    cw = (CONTENT_W - 16) / 2
    section_label(c, MARGIN, y, "Inferred type  →  semantic role")
    section_label(c, MARGIN + cw + 16, y, "Data quality report"); y -= 16
    bullets(c, MARGIN, y, [
        ("6 physical types.", "numeric · categorical · datetime · boolean · text · empty"),
        ("13 semantic roles.", "measure, currency, percentage, quantity, ratio, dimension, time, geo, identifier, demographic, flag, text, unknown"),
        ("Measure vs dimension.", "Only measure-roles are summed; identifiers are excluded from aggregation"),
    ], cw, size=8.1, marker=VIOLET)
    bullets(c, MARGIN + cw + 16, y, [
        ("Completeness.", "Missing values per column and overall"),
        ("Duplicates.", "Exact duplicate rows detected and counted"),
        ("Outliers & constants.", "Numeric outliers flagged; empty/constant columns surfaced"),
        ("Cleaning log.", "Every applied action recorded with its type"),
    ], cw, size=8.1, marker=AMBER)
    y -= 128
    section_label(c, MARGIN, y, "What profiling unlocks downstream"); y -= 14
    cards_row(c, MARGIN, y, CONTENT_W, [
        ("Chart choice", "Roles decide bar vs line vs scatter vs histogram.", VIOLET),
        ("Safe aggregation", "Measures get summed; IDs and dates never do.", PURPLE),
        ("Ask grounding", "The LLM sees columns, types and roles — never raw rows.", GREEN),
    ], h=58)
    lens(c, 58, [
        ("Why it exists", "Gives each column a type, a role and a trust signal.", VIOLET),
        ("How it works", "Statistical type detection + cardinality + name/semantic heuristics.", PURPLE),
        ("How to measure", "Role-inference accuracy on sample data; quality-score sanity.", GREEN),
        ("Trade-off", "Heuristics can misread exotic columns; roles remain overridable.", AMBER),
    ])


# ============================================= 9 — ANALYSIS & KPIs
def analysis(c):
    y = page_header(c, "Data Pipeline · Analysis", "Analysis, Statistics & KPIs",
        "This stage produces the evidence. AutoBI computes the statistics, correlations, trends and "
        "KPIs itself so every figure shown — and every figure the AI later explains — is exact.")
    cw = (CONTENT_W - 16) / 2
    section_label(c, MARGIN, y, "Computed analysis (SciPy / NumPy / DuckDB)")
    section_label(c, MARGIN + cw + 16, y, "KPIs — role-bound, dataset-driven"); y -= 16
    bullets(c, MARGIN, y, [
        "Summary statistics per numeric column",
        "Distributions & equal-width histograms",
        "Pearson correlations across measures",
        "Trends over the primary date column",
        "Top / bottom segments by dimension",
    ], cw, size=8.3, marker=VIOLET, gap=3)
    bullets(c, MARGIN + cw + 16, y, [
        "A catalog defines KPI shapes, not columns",
        "Each shape binds to roles (measure, date…)",
        "Rates = conditional counts over totals",
        "Only KPIs the dataset supports are emitted",
        "Relevance ranking surfaces the best first",
    ], cw, size=8.3, marker=PURPLE, gap=3)
    y -= 92
    section_label(c, MARGIN, y, "Separation of concerns in one stage"); y -= 16
    cw2 = (CONTENT_W - 16) / 2
    dbox(c, MARGIN, y - 46, cw2, 46, "Deterministic — always",
         "Stats, correlations, aggregations, trends and KPI math: reproducible and tested.",
         kind="accentL", accent=VIOLET, tsize=9, ssize=7.4)
    dbox(c, MARGIN + cw2 + 16, y - 46, cw2, 46, "Generative — optional",
         "Plain-language insight text layered on top of the already-computed numbers.",
         kind="group", tsize=9, ssize=7.4)
    y -= 58
    callout(c, MARGIN, y, CONTENT_W,
        "Because KPIs bind to roles rather than column names, one catalog yields sensible metrics "
        "for e-commerce sales, HR headcount or marketing spend with no code changes — the core of "
        "AutoBI's dataset independence.", accent=VIOLET, size=8.4)


# ============================================= 10 — QUERY LAYER
def query_layer(c):
    y = page_header(c, "Serving Layer · Query", "The Query Layer (DuckDB)",
        "All chart data and answers are produced by an in-process DuckDB engine. The caller picks a "
        "chart type and column names; this layer compiles the SQL itself — the model never writes SQL.")
    text(c, MARGIN, y, "COMPILE PATH  ·  validate → bind → execute", FB, 7.6, VIOLET, spacing=1.4); y -= 22
    nodes = [("Request", "type + columns", "entry"), ("Validate ident", "vs real schema", "accentL"),
             ("Bind params", "literals as ?", "accentL"), ("Fixed agg enum", "sum/avg/…", "accentL"),
             ("DuckDB", "read-only", "accentL"), ("Rows", "capped ≤ 5000", "endpoint")]
    bw = (CONTENT_W - 5 * 9) / 6
    for i, (t, s, k) in enumerate(nodes):
        bx = MARGIN + i * (bw + 9)
        dbox(c, bx, y - 34, bw, 34, t, s, kind=k, tsize=7.8, ssize=6.3)
        if i < 5:
            arrow_h(c, bx + bw + 0.5, bx + bw + 8.5, y - 17, color=FAINT)
    # reject branch from "Validate ident"
    vbx = MARGIN + 1 * (bw + 9) + bw * 0.5
    arrow_v(c, vbx, y - 34, y - 50, color=RED, dashed=True)
    dbox(c, MARGIN + bw + 9, y - 80, bw * 2.2, 28, "QueryError — rejected",
         "unknown column / bad type", kind="optional", tsize=7.8, ssize=6.3)
    text(c, vbx + 5, y - 46, "unknown", F, 6.6, RED)
    y -= 92
    section_label(c, MARGIN, y, "Why this is safe"); y -= 14
    cw = (CONTENT_W - 16) / 2
    bullets(c, MARGIN, y, [
        "Identifiers checked against the column list, then quoted",
        "Literals always bound as parameters — never interpolated",
        "Aggregations drawn from a fixed enum, not free text",
        "Session is read-only and in-memory; result sets capped",
    ], cw, size=8.2, marker=VIOLET, gap=3)
    text(c, MARGIN + cw + 16, y, "Query builders exposed", FB, 8, INK, spacing=0.4)
    cx, cyy = MARGIN + cw + 16, y - 16
    for lab in ["aggregate_by_dimension", "time_series", "histogram", "scatter",
                "correlation_matrix", "scalar", "table", "distinct_values"]:
        w = chip(c, cx, cyy - 2, lab, fill=PANEL, fg=BODY, size=6.8, h=14)
        cx += w + 6
        if cx > MARGIN + CONTENT_W - 70:
            cx = MARGIN + cw + 16; cyy -= 18
    y -= 70
    y = callout(c, MARGIN, y, CONTENT_W,
        "An attacker-controlled column name in a CSV, or a hallucinated column from a model, can "
        "only ever produce a rejected query — not a data breach. This is the project's primary "
        "injection defence.", accent=VIOLET, size=8.4)
    y -= 22
    cards_row(c, MARGIN, y, CONTENT_W, [
        ("Compiled, not written", "The layer builds SQL from a chart type + column names.", VIOLET),
        ("Read-only session", "An in-memory DuckDB connection; no writes are possible.", PURPLE),
        ("Bounded work", "Row, point and category caps keep every query fast.", GREEN),
    ], h=62)
    lens(c, 58, [
        ("Why it exists", "Fast, safe, exact computation over the cleaned frame.", VIOLET),
        ("How it works", "Validate identifiers, bind literals, compile from fixed builders.", PURPLE),
        ("How to measure", "Query latency; rejected-query rate; zero injection findings.", GREEN),
        ("Trade-off", "A fixed query vocabulary is safe but less expressive than free SQL.", AMBER),
    ])


# ============================================= 11 — CHARTS & SPEC
def charts(c):
    y = page_header(c, "Serving Layer · Presentation", "Charts & Dashboard Specification",
        "A chart is chosen from column roles, then frozen as a validated, serialisable specification "
        "— the single source of truth the frontend renders and that export reuses.")
    text(c, MARGIN, y, "RECOMMENDATION LOGIC  ·  role-driven", FB, 7.6, VIOLET, spacing=1.4); y -= 20
    cw = (CONTENT_W - 16) / 2
    y = compare(c, MARGIN, y, CONTENT_W,
        ["Column roles present", "Recommended chart"],
        [
            ("Measure over a date column", "Line / area (trend over time)"),
            ("Measure by a dimension", "Bar, sorted; horizontal when many categories"),
            ("Two numeric measures", "Scatter with sampling"),
            ("One numeric measure", "Histogram / distribution"),
            ("Low-cardinality share of total", "Pie / donut proportion"),
            ("Several measures", "Correlation heatmap"),
        ], label_w=CONTENT_W * 0.46)
    y -= 18
    section_label(c, MARGIN, y, "The dashboard specification"); y -= 16
    y = bullets(c, MARGIN, y, [
        ("Typed blueprint.", "Declares chart type, encodings, aggregation, time grain and title — not imperative chart code."),
        ("Validated.", "Every chart is checked against the dataset before it can render; invalid specs are dropped."),
        ("Reusable.", "The same spec is re-rendered live, saved as a view, shared by link, and exported to a Power-BI-style semantic model."),
    ], CONTENT_W, size=8.6)
    y -= 14
    cards_row(c, MARGIN, y, CONTENT_W, [
        ("10 chart types", "line, bar, h-bar, area, pie, donut, scatter, histogram, heatmap, table.", VIOLET),
        ("7 aggregations", "sum, avg, min, max, count, count-distinct, median.", PURPLE),
        ("Recharts 3 + React 19", "Rendered client-side; exported via html2canvas + jsPDF.", GREEN),
    ], h=60)


# ============================================= 12 — ASK (NL Q&A)
def ask(c):
    y = page_header(c, "Serving Layer · Ask", "Ask Your Data — NL Q&A",
        "Natural-language questions are answered by a grounded pipeline: plan the query, validate it "
        "against real columns, compute the figures deterministically, then narrate the result.")
    text(c, MARGIN, y, "ASK WORKFLOW  ·  plan → validate → compute → explain", FB, 7.6, VIOLET, spacing=1.2); y -= 24
    # row of main stages
    stages = [("Question", "plain English", "entry"), ("Plan", "structured query", "accentL"),
              ("Validate", "real columns", "accentL"), ("Compute", "DuckDB — numbers", "endpoint"),
              ("Explain", "LLM narrates", "accentL")]
    bw = (CONTENT_W - 4 * 11) / 5
    cxs = []
    for i, (t, s, k) in enumerate(stages):
        bx = MARGIN + i * (bw + 11); cxs.append(bx)
        dbox(c, bx, y - 36, bw, 36, t, s, kind=k, tsize=8, ssize=6.5)
        if i < 4:
            arrow_h(c, bx + bw + 1, bx + bw + 10, y - 18, color=FAINT)
    # AI? branch under "Plan"
    planx = cxs[1] + bw * 0.5
    arrow_v(c, planx, y - 36, y - 52, color=FAINT, dashed=True)
    dbox(c, cxs[1] - bw * 0.1, y - 84, bw * 1.2, 28, "Keyword planner",
         "deterministic fallback / seed", kind="optional", tsize=7.6, ssize=6.3)
    text(c, planx + 5, y - 48, "AI off / fails", F, 6.6, MUTED)
    # validate reject note
    y -= 96
    section_label(c, MARGIN, y, "The grounding guarantee"); y -= 14
    y = bullets(c, MARGIN, y, [
        "The LLM maps the question to a structured plan — it never computes a value",
        "A keyword planner is both the no-AI fallback and the seed, so Ask works with AI disabled",
        "The plan is validated against the dataset's real columns; hallucinated fields are dropped",
        "DuckDB computes the figures; the LLM is then handed the result to phrase",
        "Evidence, a data table and a matching chart are returned alongside the sentence",
    ], CONTENT_W, size=8.4, marker=VIOLET, gap=3)
    y = callout(c, MARGIN, y, CONTENT_W,
        "The figures in every answer are exactly the ones Python computed. A hallucinated column is "
        "rejected at validation; a hallucinated number is impossible because the model never "
        "produces one.", accent=VIOLET, size=8.4)
    y -= 22
    cards_row(c, MARGIN, y, CONTENT_W, [
        ("Returns evidence", "Every answer ships with the figures, a data table and a chart.", VIOLET),
        ("Works AI-off", "The keyword planner answers common questions with no model at all.", PURPLE),
        ("Next: text-to-SQL", "A planned, benchmarked extension for free-form SQL questions.", GREEN),
    ], h=62)
    lens(c, 58, [
        ("Why it exists", "Lets anyone query the data in plain language, safely.", VIOLET),
        ("How it works", "Plan → validate against real columns → compute → narrate.", PURPLE),
        ("How to measure", "Answer correctness; rejected-plan rate; (planned) SQL execution accuracy.", GREEN),
        ("Trade-off", "Structured planning is narrower than free SQL; the planned upgrade widens it.", AMBER),
    ])


# ============================================= 13 — AI INTEGRATION
def ai_integration(c):
    y = page_header(c, "Serving Layer · AI", "AI Integration (Optional)",
        "The language model is an optional, pluggable component behind a provider interface. When no "
        "key is configured the whole system runs deterministically; nothing fails closed.")
    text(c, MARGIN, y, "PROVIDER ABSTRACTION", FB, 7.6, VIOLET, spacing=1.6); y -= 22
    # abstraction diagram: AIService -> provider group (one selected by AI_PROVIDER)
    aw = CONTENT_W * 0.26
    dbox(c, MARGIN, y - 48, aw, 48, "AIService",
         "structured() · narrate()", kind="entry", tsize=9, ssize=7)
    gx = MARGIN + aw + 34
    gw = CONTENT_W - aw - 34
    group_box(c, gx, y - 48, gw, 48, "Provider · selected by AI_PROVIDER", PURPLE)
    arrow_h(c, MARGIN + aw + 1, gx - 1, y - 24, color=FAINT)
    prov = [("Anthropic", "claude-*", "accentL"), ("OpenAI", "compatible", "accentL"),
            ("None", "disabled → fallback", "optional")]
    pw = (gw - 24 - 2 * 10) / 3
    for i, (t, s, k) in enumerate(prov):
        bx = gx + 12 + i * (pw + 10)
        dbox(c, bx, y - 42, pw, 24, t, s, kind=k, tsize=8, ssize=6.4)
    y -= 62
    cw = (CONTENT_W - 16) / 2
    section_label(c, MARGIN, y, "How the LLM is constrained")
    section_label(c, MARGIN + cw + 16, y, "Robustness"); y -= 16
    bullets(c, MARGIN, y, [
        "Prompts request strict JSON matching a schema",
        "Output validated into Pydantic models, or dropped",
        "Only chooses from controlled enums & real columns",
        "Sources treated as data, never as instructions",
    ], cw, size=8.2, marker=VIOLET, gap=3)
    bullets(c, MARGIN + cw + 16, y, [
        "JSON repair recovers malformed responses",
        "Bounded retries; transport failures stop fast",
        "Returning no AI output is a normal outcome",
        "Deterministic fallback for every AI call site",
    ], cw, size=8.2, marker=PURPLE, gap=3)
    y -= 66
    y = cards_row(c, MARGIN, y, CONTENT_W, [
        ("Narration", "Explains KPIs, insights and Ask answers.", VIOLET),
        ("Planning", "Maps NL questions to a structured query plan.", PURPLE),
        ("Drafting", "Dashboard titles and insight prose.", GREEN),
    ], h=56)
    y -= 20
    callout(c, MARGIN, y, CONTENT_W,
        "Every AI call site has a deterministic path behind it. The model improves presentation; it "
        "is never load-bearing for correctness. The model id is configurable — set it to a current "
        "Claude model at deploy time.", accent=AMBER, fill=AMBER_T, size=8.4)


# ============================================= 14 — SAFETY & ERRORS
def safety(c):
    y = page_header(c, "Reliability · Safety", "Safety, Validation & Error Handling",
        "Uploaded data is untrusted, so controls apply at every layer and failures surface as clean, "
        "typed messages rather than stack traces. Validation is a standing layer, not an afterthought.")
    text(c, MARGIN, y, "DEFENCE IN DEPTH", FB, 7.6, VIOLET, spacing=1.6); y -= 20
    layers = [
        ("Application", "Upload allow-list · 100 MB cap · CORS scoped to the frontend · clean error envelopes"),
        ("AI / LLM", "Strict output schema · enums only · data-as-data prompts · the model never writes SQL"),
        ("Query", "Identifier allow-list · parameter binding · read-only in-memory DuckDB · row caps"),
        ("Data & secrets", "Supabase service-role key server-only (never NEXT_PUBLIC) · Postgres RLS · secrets never logged"),
    ]
    for t, s in layers:
        rrect(c, MARGIN, y - 30, CONTENT_W, 30, r=6, fill=PANEL, stroke=HAIR, lw=1)
        c.setFillColor(VIOLET); c.roundRect(MARGIN, y - 30, 3.2, 30, 1.6, stroke=0, fill=1)
        text(c, MARGIN + 12, y - 13, t, FB, 8.8, INK)
        para(c, MARGIN + 120, y - 12, s, F, 7.9, BODY, CONTENT_W - 130, leading=9.6)
        y -= 36
    y -= 4
    section_label(c, MARGIN, y, "Exception → HTTP mapping (FastAPI handlers)"); y -= 14
    y = compare(c, MARGIN, y, CONTENT_W,
        ["Condition", "Exception", "Response"],
        [
            ("Unparseable / invalid CSV", "CSVParseError", "400  csv_parse_error"),
            ("Dataset id not found", "DatasetNotFound", "404  dataset_not_found"),
            ("Storage backend failure", "StorageError", "409  storage_error"),
            ("Malformed request payload", "RequestValidationError", "422  validation_error"),
            ("Anything unexpected", "Exception (logged)", "500  internal_error"),
        ], label_w=CONTENT_W * 0.34)


# ============================================= 15 — STORAGE & STATE
def storage(c):
    y = page_header(c, "Architecture · Storage", "Storage & State Management",
        "A single StorageBackend interface isolates persistence, so the same services run against "
        "the local filesystem in development and Supabase in production with no logic change.")
    text(c, MARGIN, y, "STORAGE ABSTRACTION", FB, 7.6, VIOLET, spacing=1.6); y -= 22
    # interface -> two impls
    ifw = CONTENT_W * 0.30
    dbox(c, MARGIN + CONTENT_W / 2 - ifw / 2, y - 38, ifw, 38, "StorageBackend",
         "create · read · save · query · purge", kind="entry", tsize=9, ssize=6.8)
    y -= 62
    cw = (CONTENT_W - 20) / 2
    bx = MARGIN + cw + 20
    # groups + inner boxes
    group_box(c, MARGIN, y - 92, cw, 92, "LocalStorage · development", VIOLET)
    dbox(c, MARGIN + 12, y - 58, cw - 24, 22, "Filesystem", "storage/datasets/<id>/", kind="accentL", tsize=8, ssize=6.4)
    dbox(c, MARGIN + 12, y - 84, cw - 24, 22, "Files on disk", "raw.csv · clean.parquet · *.json", kind="process", tsize=8, ssize=6.4)
    group_box(c, bx, y - 92, cw, 92, "SupabaseStorage · production", PURPLE)
    dbox(c, bx + 12, y - 58, (cw - 36) / 2, 22, "Storage", "bucket: autobi", kind="store", tsize=8, ssize=6.3)
    dbox(c, bx + 12 + (cw - 36) / 2 + 12, y - 58, (cw - 36) / 2, 22, "Postgres", "via PostgREST", kind="store", tsize=8, ssize=6.3)
    dbox(c, bx + 12, y - 84, cw - 24, 22, "Files + metadata", "raw & parquet / rows & dashboards", kind="process", tsize=8, ssize=6.4)
    # fan-out connector drawn on top, routed in the gap above the group labels
    gcx_l, gcx_r = MARGIN + cw / 2, bx + cw / 2
    midy = y + 11
    c.setStrokeColor(FAINT); c.setLineWidth(1.2)
    c.line(MARGIN + CONTENT_W / 2, y + 24, MARGIN + CONTENT_W / 2, midy)
    c.line(gcx_l, midy, gcx_r, midy)
    arrow_v(c, gcx_l, midy, y, color=FAINT)
    arrow_v(c, gcx_r, midy, y, color=FAINT)
    y -= 104
    cw2 = (CONTENT_W - 16) / 2
    section_label(c, MARGIN, y, "What is persisted")
    section_label(c, MARGIN + cw2 + 16, y, "In-memory state (cached)"); y -= 14
    bullets(c, MARGIN, y, [
        "raw.csv — original bytes, verbatim",
        "clean.parquet — typed frame (exact dtypes)",
        "profile / quality / analysis / dashboard JSON",
        "saved dashboards (save / load / share)",
    ], cw2, size=8.1, marker=VIOLET, gap=3)
    bullets(c, MARGIN + cw2 + 16, y, [
        "Loaded frames & DuckDB query sessions",
        "Job states in the JobTracker registry",
        "Settings (lru-cached, env-sourced)",
        "Retention sweep purges old datasets on boot",
    ], cw2, size=8.1, marker=PURPLE, gap=3)
    y -= 66
    cards_row(c, MARGIN, y, CONTENT_W, [
        ("One interface", "Services depend only on StorageBackend — never on files or PostgREST.", VIOLET),
        ("Swap by config", "STORAGE_BACKEND flips local ↔ cloud with no code change.", PURPLE),
        ("Same contract", "Both backends pass the identical storage test suite.", GREEN),
    ], h=60)
    lens(c, 58, [
        ("Why it exists", "Keeps persistence out of the services; makes the system portable.", VIOLET),
        ("How it works", "An abstract interface with two concrete implementations.", PURPLE),
        ("How to measure", "Backend swap with zero logic change; artifacts reproducible.", GREEN),
        ("Trade-off", "An interface layer to maintain, bought with real portability.", AMBER),
    ])


# ============================================= 16 — TESTING & EVALUATION
def testing(c):
    y = page_header(c, "Quality & Evaluation · Testing", "Testing & Evaluation Methodology",
        "Quality has independent parts; each is tested separately so a regression points to the "
        "stage that caused it. The deterministic path is covered independently of the language model.")
    cards_row(c, MARGIN, y, CONTENT_W, [
        ("245 tests", "237 functions across 10 modules; 245 cases with parametrisation.", VIOLET),
        ("Real pipeline", "API tests exercise the full path on generated sample datasets.", PURPLE),
        ("No live AI needed", "AI disabled in tests; fallbacks keep behaviour deterministic.", GREEN),
    ], h=58); y = y - 58 - 10
    section_label(c, MARGIN, y, "Test coverage by area"); y -= 14
    y = compare(c, MARGIN, y, CONTENT_W,
        ["Module", "What it verifies"],
        [
            ("test_csvio / test_cleaning", "Parsing edge cases; deterministic type coercion"),
            ("test_profiling", "Type detection and semantic-role inference"),
            ("test_analysis / test_kpi", "Statistics, correlations, trends and KPI math"),
            ("test_charts", "Chart recommendation and spec validation"),
            ("test_api / test_new_features", "End-to-end upload → dashboard → ask → export"),
            ("test_ai", "Provider abstraction, JSON repair, graceful fallback"),
            ("test_supabase_storage", "Storage/PostgREST logic against an in-memory emulator"),
        ], label_w=CONTENT_W * 0.34)
    y -= 4
    callout(c, MARGIN, y, CONTENT_W,
        "Planned: a text-to-SQL extension evaluated on a 100-question benchmark reporting execution "
        "accuracy and the lift from error-driven self-correction. This is designed but not yet "
        "implemented — it is listed here as future work, not a measured result.",
        accent=AMBER, fill=AMBER_T, size=8.3)


# ============================================= 17 — PERFORMANCE
def performance(c):
    y = page_header(c, "Performance · Scale", "Performance, Reliability & Scalability",
        "AutoBI balances quality, response time and cost. On the free tier the dominant costs are "
        "the one-time ingest pipeline and dyno cold starts, both of which have deliberate mitigations.")
    text(c, MARGIN, y, "WHERE THE TIME GOES  ·  illustrative; measure your own", FB, 7.4, VIOLET, spacing=1.2); y -= 18
    parts = [("Parse + clean", 0.30, VIOLET), ("Profile + analyze", 0.32, PURPLE),
             ("Serve queries", 0.14, GREEN), ("LLM (optional)", 0.16, AMBER), ("Network", 0.08, FAINT)]
    cur = MARGIN
    for lab, frac, col in parts:
        w = CONTENT_W * frac
        c.setFillColor(col); c.rect(cur, y - 16, w, 16, stroke=0, fill=1); cur += w
    y -= 28
    cx = MARGIN
    for lab, frac, col in parts:
        c.setFillColor(col); c.rect(cx, y, 9, 9, stroke=0, fill=1)
        w = text(c, cx + 13, y + 1, lab, F, 7.8, BODY); cx += 13 + w + 14
    y -= 24
    cw = (CONTENT_W - 16) / 2
    section_label(c, MARGIN, y, "Performance levers")
    section_label(c, MARGIN + cw + 16, y, "Reliability & free-tier reality"); y -= 16
    bullets(c, MARGIN, y, [
        "Cache loaded frames & DuckDB sessions per dataset",
        "Parquet for the cleaned frame — exact dtypes, fast reload",
        "Row/point/category caps bound every query",
        "max_rows_analyzed guards memory on large files",
        "Heavy pipeline runs in the background; UI polls status",
    ], cw, size=8.1, marker=VIOLET, gap=3)
    bullets(c, MARGIN + cw + 16, y, [
        "AI optional → zero LLM cost when disabled",
        "Free dynos sleep; health checks + retries absorb cold starts",
        "Free Supabase pauses after ~7 idle days",
        "A scheduled keep-alive pings deep-health to prevent pausing",
        "Retention sweep clears old datasets on boot",
    ], cw, size=8.1, marker=PURPLE, gap=3)
    y -= 92
    lens(c, 58, [
        ("Why it exists", "Keeps the platform responsive and cheap to operate.", VIOLET),
        ("How it works", "Caching, caps, background jobs and warm-keeping.", PURPLE),
        ("How to measure", "Pipeline time; query latency; cold-start rate; keep-alive status.", GREEN),
        ("Trade-off", "Sampling & caps trade a little completeness for speed and stability.", AMBER),
    ])


# ============================================= 18 — DEPLOYMENT
def deployment(c):
    y = page_header(c, "Deployment · Infrastructure", "Deployment & Reproducibility",
        "AutoBI ships as two Docker services behind one data backend, defined as a Render Blueprint. "
        "The target is a real, shareable deployment on $0 hosting with no payment method.")
    text(c, MARGIN, y, "TOPOLOGY", FB, 7.6, VIOLET, spacing=1.8); y -= 22
    # github -> render (frontend, backend) -> supabase
    dbox(c, MARGIN, y - 36, CONTENT_W * 0.17, 36, "GitHub", "repo · CI", kind="entry", tsize=8.4, ssize=6.6)
    rx = MARGIN + CONTENT_W * 0.17 + CONTENT_W * 0.06
    rw = CONTENT_W * 0.40
    group_box(c, rx, y - 84, rw, 84, "Render · Docker (free plan)", VIOLET)
    dbox(c, rx + 12, y - 44, rw - 24, 24, "Frontend", "Next.js · :$PORT", kind="accentL", tsize=8, ssize=6.4)
    dbox(c, rx + 12, y - 76, rw - 24, 24, "Backend", "FastAPI · uvicorn :$PORT", kind="accentL", tsize=8, ssize=6.4)
    sx = rx + rw + CONTENT_W * 0.06
    sw = CONTENT_W - (sx - MARGIN)
    group_box(c, sx, y - 84, sw, 84, "Supabase", PURPLE)
    dbox(c, sx + 12, y - 44, sw - 24, 24, "Storage", "bucket: autobi", kind="store", tsize=8, ssize=6.3)
    dbox(c, sx + 12, y - 76, sw - 24, 24, "Postgres", "metadata · dashboards", kind="store", tsize=8, ssize=6.3)
    arrow_h(c, MARGIN + CONTENT_W * 0.17 + 1, rx - 1, y - 18, color=FAINT)
    elbow(c, rx + rw, y - 60, sx - 1, y - 60, color=FAINT, first="h")
    # keep-alive
    dbox(c, rx + 12, y - 110, rw - 24, 26, "Keep-alive cron", "GitHub Action → /api/health/db", kind="optional", tsize=7.6, ssize=6.3)
    arrow_v(c, rx + (rw) / 2, y - 76, y - 84, color=FAINT, dashed=True)
    y -= 126
    section_label(c, MARGIN, y, "Key environment variables"); y -= 14
    y = compare(c, MARGIN, y, CONTENT_W,
        ["Variable", "Purpose"],
        [
            ("STORAGE_BACKEND", "local | supabase — selects the persistence implementation"),
            ("SUPABASE_URL / SERVICE_KEY", "Project URL and server-only service-role key (never public)"),
            ("NEXT_PUBLIC_API_URL", "Backend origin baked into the frontend build"),
            ("AI_PROVIDER / AI_API_KEY", "Optional LLM; defaults to none (fully deterministic)"),
            ("CORS_ORIGINS", "Allowed origins; tighten from '*' after first deploy"),
        ], label_w=CONTENT_W * 0.34)
    y -= 18
    cards_row(c, MARGIN, y, CONTENT_W, [
        ("Deploy order", "Backend first; set NEXT_PUBLIC_API_URL, then build the frontend.", VIOLET),
        ("Reproducible", "render.yaml Blueprint defines both services; Docker builds are repeatable.", PURPLE),
        ("Free-tier aware", "Keep-alive prevents DB pausing; retention sweep clears old data on boot.", GREEN),
    ], h=62)


# ============================================= 19 — DESIGN & LIMITATIONS
def design_limits(c):
    y = page_header(c, "Design & Limitations", "Design Decisions & Known Limits",
        "The architecture is a series of deliberate trade-offs. Being explicit about them — and "
        "about what the system does not yet do — is part of making it trustworthy.")
    section_label(c, MARGIN, y, "Key design decisions"); y -= 14
    y = compare(c, MARGIN, y, CONTENT_W,
        ["Decision", "Rationale", "Trade-off accepted"],
        [
            ("LLM never writes SQL", "Guarantees numerical correctness", "Narrower query surface than free SQL"),
            ("In-process DuckDB", "Fast, safe, zero-ops analytics", "Single-node; bounded by instance memory"),
            ("StorageBackend interface", "Swap local ↔ cloud with no logic change", "An abstraction layer to maintain"),
            ("Background job + polling", "Responsive UI; no half-built dashboards", "In-memory tracker (not multi-node yet)"),
        ], label_w=CONTENT_W * 0.24)
    y -= 6
    section_label(c, MARGIN, y, "Known limitations & failure modes"); y -= 16
    cw = (CONTENT_W - 16) / 2
    bullets(c, MARGIN, y, [
        "Single-table only; no joins across files",
        "Type/role inference can misjudge exotic columns",
        "Very large CSVs can exceed free-tier memory",
        "In-memory job tracker won't survive a restart",
    ], cw, size=8.2, marker=RED, gap=3)
    bullets(c, MARGIN + cw + 16, y, [
        "Free Supabase auto-pauses after ~7 idle days",
        "Free dynos cold-start after idle",
        "AI quality depends on the configured model/key",
        "Text-to-SQL eval is planned, not yet measured",
    ], cw, size=8.2, marker=RED, gap=3)
    y -= 64
    callout(c, MARGIN, y, CONTENT_W,
        "Most of these are properties of the free-tier target, not the design. Each has a stated "
        "mitigation (caps, keep-alive, retention) or a clear upgrade path (paid hosting, a durable "
        "job store).", accent=VIOLET, size=8.4)


# ============================================= 20 — CONCLUSION
def conclusion(c):
    y = page_header(c, "Conclusion", "Conclusion & Future Work",
        "AutoBI shows that an AI-assisted analytics tool can be both automatic and trustworthy by "
        "drawing a hard line between what computes numbers and what explains them.")
    section_label(c, MARGIN, y, "What was built"); y -= 14
    y = bullets(c, MARGIN, y, [
        "A dataset-independent pipeline from raw CSV to interactive dashboard, as a tracked job",
        "A safe, parameterised DuckDB query layer powering all charts and answers",
        "Grounded natural-language Q&A that never fabricates figures",
        "A pluggable, optional AI layer with deterministic fallbacks everywhere",
        "A $0 two-service deployment on Render + Supabase, backed by 245 tests",
    ], CONTENT_W, size=8.8, marker=VIOLET, gap=3.5)
    y -= 4
    section_label(c, MARGIN, y, "Future work"); y -= 14
    cards_row(c, MARGIN, y, CONTENT_W, [
        ("Text-to-SQL", "LLM-written SQL under schema grounding, validation and self-correction; a 100-question execution-accuracy benchmark.", VIOLET),
        ("Durable jobs", "A Redis/DB-backed tracker for multi-node and restart safety.", PURPLE),
        ("Multi-file", "Lightweight relationships across uploaded datasets.", GREEN),
    ], h=82)
    y -= 92
    # takeaway band
    bh = 58
    rrect(c, MARGIN, y - bh, CONTENT_W, bh, r=9, fill=INK)
    text(c, MARGIN + 16, y - 20, "THE TAKEAWAY", FB, 8, HexColor("#AEB4E8"), spacing=2.2)
    for i, ln in enumerate(wrap(
        "AutoBI is not a single model — it is an engineered data system: deterministic where it "
        "counts, generative where it helps.", F, 10.5, CONTENT_W - 32)):
        text(c, MARGIN + 16, y - 36 - i * 14, ln, F, 10.5, WHITE)
    # references
    y -= bh + 16
    text(c, MARGIN, y, "STACK & REFERENCES", FB, 7.4, VIOLET, spacing=1.8); y -= 13
    para(c, MARGIN, y,
        "Backend: FastAPI 0.115 · Pandas 2.2 · NumPy 2.2 · SciPy 1.15 · DuckDB 1.1 · PyArrow · httpx · "
        "Pydantic 2.10.   Frontend: Next.js 16 · React 19 · Recharts 3 · Tailwind 4 · html2canvas-pro · "
        "jsPDF.   Infra: Docker · Render · Supabase (Storage + Postgres).",
        F, 7.8, MUTED, CONTENT_W, leading=11)



# ======================================= AI DATA ANALYST AGENT
def analyst_agent(c):
    y = page_header(c, "Serving Layer \u00b7 Agent", "The AI Data Analyst Agent",
        "Ask follows one plan. The analyst agent runs a loop: it picks a tool, reads the computed "
        "result, and decides the next step from what came back \u2014 drilling toward a root cause "
        "instead of answering in a single hop.")
    text(c, MARGIN, y, "THE LOOP  \u00b7  plan \u2192 call tool \u2192 observe \u2192 decide",
         FB, 7.6, VIOLET, spacing=1.2)
    y -= 24

    stages = [("Question", "plain English", "entry"), ("Plan step", "pick a tool", "accentL"),
              ("Run tool", "typed params", "accentL"), ("DuckDB", "computes rows", "endpoint"),
              ("Observe", "read result", "accentL"), ("Answer", "+ full trace", "entry")]
    bw = (CONTENT_W - 5 * 9) / 6
    for i, (t, sub, k) in enumerate(stages):
        bx = MARGIN + i * (bw + 9)
        dbox(c, bx, y - 36, bw, 36, t, sub, kind=k, tsize=7.6, ssize=6.2)
        if i < 5:
            arrow_h(c, bx + bw + 1, bx + bw + 8, y - 18, color=FAINT)
    text(c, MARGIN, y - 54,
         "the loop repeats up to the step budget \u2014 repeat calls are de-duplicated, and a bad "
         "call is handed back as readable feedback", F, 6.8, PURPLE)

    y -= 74
    section_label(c, MARGIN, y, "Six typed tools \u2014 and no SQL")
    y -= 14
    # compare() returns the bottom edge; guessing an offset here is what made
    # the callout land on top of the final row.
    y = compare(c, MARGIN, y, CONTENT_W,
                ["Tool", "What it computes"],
                [["aggregate_by_dimension", "A measure grouped by a dimension"],
                 ["trend_over_time", "A measure bucketed by a date grain"],
                 ["metric", "A single aggregate under the active filters"],
                 ["distribution", "How one column\u2019s values are spread"],
                 ["relationship", "Correlation between measures"],
                 ["list_values", "The distinct values of a dimension"]],
                label_w=150)
    y -= 16
    y = callout(c, MARGIN, y, CONTENT_W,
                "The model chooses tools and narrates; it never writes SQL and never emits a "
                "figure. Arguments are validated parameters, so a hallucinated column is rejected "
                "before a query is built \u2014 and a hallucinated number is structurally impossible.",
                accent=VIOLET, size=8.4)
    y -= 18
    y = cards_row(c, MARGIN, y, CONTENT_W, [
        ("Bounded", "A step budget, repeat-call de-duplication and feedback on bad calls.", VIOLET),
        ("Auditable", "Every step \u2014 tool, parameters, rows \u2014 ships with the answer.", PURPLE),
        ("Degrades safely", "With no API key a deterministic planner answers instead.", GREEN),
    ], h=62)

    y -= 20
    section_label(c, MARGIN, y, "Measured, not asserted")
    y -= 14
    y = bullets(c, MARGIN, y, [
        "An eval harness runs a fixed question set whose gold answers are recomputed from the "
        "data at scoring time, so the benchmark cannot drift away from the dataset",
        "Scoring checks the figures the answer cites, not its phrasing \u2014 a fluent answer "
        "carrying a wrong number fails",
        "The harness logic is covered by offline tests that need no API key, so it stays correct "
        "whether or not a provider is configured",
    ], CONTENT_W, size=8.4, marker=GREEN, gap=3)

    lens(c, 58, [
        ("Why it exists", "One-shot answers stop at what happened, not why.", VIOLET),
        ("How it works", "A bounded tool-calling loop over the validated query layer.", PURPLE),
        ("How to measure", "Gold answers recomputed from the data at scoring time.", GREEN),
        ("Trade-off", "More model calls per question; the step budget caps the cost.", AMBER),
    ])


# ============================================ BI-TOOL EXPORTS
def bi_exports(c):
    y = page_header(c, "Serving Layer \u00b7 Interoperability",
        "Exporting to Power BI, Tableau & Looker",
        "The semantic model \u2014 typed columns, roles, format strings and measures \u2014 is "
        "serialised into the documented, text-based project format of each major BI tool, so the "
        "analysis leaves AutoBI without being retyped.")
    text(c, MARGIN, y, "ONE MODEL  \u00b7  THREE TARGETS", FB, 7.6, VIOLET, spacing=1.2)
    y -= 26

    sw = 190
    sx = MARGIN + (CONTENT_W - sw) / 2
    dbox(c, sx, y - 34, sw, 34, "Semantic model", "typed columns \u00b7 roles \u00b7 measures",
         kind="endpoint", tsize=8.5, ssize=6.4)
    tw = (CONTENT_W - 2 * 12) / 3
    ty = y - 96
    for i, (t, sub) in enumerate([("Power BI", ".pbip \u2014 TMDL model + report"),
                                  ("Tableau", ".tds \u2014 typed fields"),
                                  ("Looker", ".lkml \u2014 dimensions & measures")]):
        bx = MARGIN + i * (tw + 12)
        dbox(c, bx, ty, tw, 34, t, sub, kind="accentL", tsize=8.5, ssize=6.4)
        elbow(c, sx + sw / 2, y - 34, bx + tw / 2, ty + 34, color=FAINT, first="v")
    y = ty - 24

    section_label(c, MARGIN, y, "The Power BI project is a working deliverable")
    y -= 14
    y = bullets(c, MARGIN, y, [
        "Rows are embedded with Table.FromRows over a compressed Base64 blob \u2014 the mechanism "
        "Power BI\u2019s own Enter-data feature uses \u2014 so there is no data path to repair",
        "Columns are cast to their declared TMDL types; without that every column loads as text "
        "and the SUM measures silently stop aggregating",
        "KPIs become real DAX: Profit Margin is DIVIDE(SUM([Profit]), SUM([Sales]))",
        "Years and identifiers are never summed \u2014 a Total Release Year of 18M is meaningless",
    ], CONTENT_W, size=8.4, marker=VIOLET, gap=3)
    y -= 6
    y = callout(c, MARGIN, y, CONTENT_W,
                "No .pbix is produced. That format is an undocumented binary with no supported way "
                "to write a valid file, so fabricating one would ship a document that does not "
                "open. .pbip is the documented, Git-friendly target.",
                accent=AMBER, fill=AMBER_T, size=8.4)
    y -= 18

    section_label(c, MARGIN, y, "What the archive contains")
    y -= 14
    y = compare(c, MARGIN, y, CONTENT_W,
                ["Path", "Purpose"],
                [["<name>.pbip", "Project entry point \u2014 the file Power BI opens"],
                 ["<name>.SemanticModel/", "TMDL: typed columns, DAX measures, embedded rows"],
                 ["<name>.Report/", "Three themed pages: Overview, Breakdowns, Records"],
                 ["<name>_cleaned.csv", "The cleaned data, as a copy \u2014 not a dependency"],
                 ["README.txt", "Extract, open, Refresh \u2014 and why that order matters"]],
                label_w=150)

    lens(c, 58, [
        ("Why it exists", "Analysts live in Power BI; the model should meet them there.", VIOLET),
        ("How it works", "The semantic model is serialised to TMDL, XML and LookML.", PURPLE),
        ("How to measure", "Structural tests per format; the .pbip is opened in Desktop.", GREEN),
        ("Trade-off", "Embedding data caps dataset size; larger sets fall back to CSV.", AMBER),
    ])



# (page function, footer section). main() numbers the pages, so inserting one
# here can never leave a stale hardcoded page number behind.
PAGES = [
    (cover,          None),
    (summary,        "Overview"),
    (objectives,     "Overview"),
    (overview,       "Overview"),
    (architecture,   "Architecture"),
    (exec_flow,      "Architecture"),
    (ingestion,      "Data Pipeline"),
    (profiling,      "Data Pipeline"),
    (analysis,       "Data Pipeline"),
    (query_layer,    "Serving Layer"),
    (charts,         "Serving Layer"),
    (ask,            "Serving Layer"),
    (analyst_agent,  "Serving Layer"),
    (ai_integration, "Serving Layer"),
    (safety,         "Reliability"),
    (storage,        "Architecture"),
    (bi_exports,     "Interoperability"),
    (testing,        "Quality & Evaluation"),
    (performance,    "Performance"),
    (deployment,     "Deployment"),
    (design_limits,  "Design & Limitations"),
    (conclusion,     "Conclusion"),
]


def main():
    rp.TOTAL_PAGES = len(PAGES)
    c = rl_canvas.Canvas(OUT, pagesize=(PAGE_W, PAGE_H))
    c.setTitle("AutoBI - Technical Project Report")
    c.setAuthor("Vinith Bonila")
    c.setSubject("Architecture, implementation and evaluation of AutoBI")
    for i, (fn, section) in enumerate(PAGES, start=1):
        c.setFillColor(WHITE)
        c.rect(0, 0, PAGE_W, PAGE_H, stroke=0, fill=1)
        fn(c)
        if section:
            footer(c, i, section)
        c.showPage()
    c.save()
    print("WROTE", OUT, "PAGES", len(PAGES))


if __name__ == "__main__":
    main()
