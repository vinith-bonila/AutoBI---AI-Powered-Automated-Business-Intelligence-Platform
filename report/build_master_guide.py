"""AutoBI - The Complete Master Guide.

A plain-English companion to the technical report: what AutoBI is, how every
stage works, the problems hit while building it, and how to run and extend it.
Styled with the shared `rep_primitives` design language. Every figure here is
taken from the repository - nothing is invented.

Usage:  python build_master_guide.py [output.pdf]
"""
from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

from reportlab.pdfgen import canvas as rl_canvas

import rep_primitives as rp
from rep_primitives import *  # noqa: F401,F403

OUT = sys.argv[1] if len(sys.argv) > 1 else "AutoBI_Master_Guide.pdf"
TAGLINE = "AutoBI · The Complete Master Guide"


# ===================================================== 1 - COVER
def cover(c):
    # Violet band across the very top, as on the reference guide.
    c.setFillColor(VIOLET)
    c.rect(0, PAGE_H - 10, PAGE_W, 10, stroke=0, fill=1)

    y = PAGE_H - 150
    text(c, PAGE_W / 2, y, "AutoBI", FB, 44, VIOLET, align="c")
    y -= 40
    text(c, PAGE_W / 2, y, "Automated Business Intelligence", FB, 17, INK, align="c")
    y -= 32
    text(c, PAGE_W / 2, y, "The Complete Master Guide", F, 15, BODY, align="c")
    y -= 22
    text(c, PAGE_W / 2, y,
         "From a raw CSV to a trustworthy dashboard — explained simply, with examples",
         FO, 10.5, MUTED, align="c")

    # The assembly line: three rows of four.
    y -= 46
    text(c, PAGE_W / 2, y, "T H E   A S S E M B L Y   L I N E", FB, 8.5, VIOLET, align="c")
    y -= 24
    rows = [
        [("Read", "csv · any shape"), ("Profile", "types + roles"),
         ("Clean", "audited"), ("Re-profile", "the clean data")],
        [("Analyse", "stats · trends"), ("Pick KPIs", "that fit"),
         ("Design charts", "validated"), ("Dashboard", "interactive")],
        [("Ask", "plain English"), ("Analyst", "multi-step"),
         ("Export", "Power BI · Excel"), ("Save", "views + config")],
    ]
    bw = (CONTENT_W - 3 * 12) / 4
    for r, row in enumerate(rows):
        ry = y - r * 50
        for i, (t, s) in enumerate(row):
            bx = MARGIN + i * (bw + 12)
            dbox(c, bx, ry - 38, bw, 38, t, s, kind="accentL", tsize=9, ssize=6.8)
            if i < 3:
                arrow_h(c, bx + bw + 1, bx + bw + 11, ry - 19, color=FAINT)
        if r < 2:
            arrow_v(c, MARGIN + bw / 2, ry - 38, ry - 50, color=FAINT)

    y -= 3 * 50 + 14
    callout(c, MARGIN, y, CONTENT_W,
            "Everything described here is in the repository and covered by tests. Where a number "
            "has not been measured, this guide says so rather than guessing.",
            accent=AMBER, fill=AMBER_T, size=8.8, bold_lead="HOW TO TRUST THIS GUIDE   ")

    y -= 96
    text(c, PAGE_W / 2, y, "Source: github.com/vinith-bonila/AutoBI", FB, 10, VIOLET, align="c")
    y -= 18
    text(c, PAGE_W / 2, y, "Backend: FastAPI + DuckDB   ·   Frontend: Next.js 16",
         F, 9.5, BODY, align="c")
    y -= 18
    text(c, PAGE_W / 2, y, "Author: Vinith Bonila", F, 9.5, MUTED, align="c")


# ===================================================== 2 - CONTENTS
def contents(c):
    y = page_header(c, "Start here", "Contents",
                    "Read it straight through, or jump to the part you need.")
    y -= 4
    items = [
        ("0", "How to Read This Guide", 3), ("1", "What Did We Build?", 3),
        ("2", "The Big Picture — The Assembly Line", 4),
        ("3", "Reading and Cleaning Your File", 5),
        ("4", "Understanding Your Columns", 6),
        ("5", "Finding the Story in the Data", 7),
        ("6", "Choosing the KPIs and the Charts", 8),
        ("7", "The Dashboard You Get", 9),
        ("8", "Asking Questions in Plain English", 10),
        ("9", "The AI Data Analyst", 11),
        ("10", "Taking It to Power BI, Tableau and Looker", 12),
        ("11", "The Tools We Used, and Why", 13),
        ("12", "Problems We Hit — and the Fixes", 14),
        ("13", "How to Run and Edit It", 15),
        ("14", "Interview Cheat-Sheet", 16),
        ("15", "Glossary", 17),
    ]
    for num, title, pg in items:
        text(c, MARGIN + 2, y, num.rjust(2), FB, 9.5, VIOLET)
        w = text(c, MARGIN + 26, y, title, F, 10, INK)
        # dot leader
        dots_x = MARGIN + 26 + w + 6
        end_x = PAGE_W - MARGIN - 18
        c.setFillColor(HAIR)
        dx = dots_x
        while dx < end_x:
            c.circle(dx, y + 3, 0.6, fill=1, stroke=0)
            dx += 5
        text(c, PAGE_W - MARGIN, y, str(pg), FB, 9.5, MUTED, align="r")
        y -= 22

    y -= 8
    cards_row(c, MARGIN, y, CONTENT_W, [
        ("New to the project", "Read 0 to 2, then skip to 7 to see what you get.", VIOLET),
        ("Reviewing the code", "Sections 3 to 10 follow the pipeline in order.", PURPLE),
        ("Preparing to talk about it", "Section 14 is the cheat-sheet; 12 has the war stories.", GREEN),
    ], h=64)


# ===================================================== 3 - HOW TO READ / WHAT
def how_to_read(c):
    y = page_header(c, "Section 0 · 1", "How to Read This Guide",
                    "This guide explains the whole of AutoBI — what it is, how each part works, "
                    "why it was built that way, and what went wrong on the road there.")
    y = bullets(c, MARGIN, y, [
        ("Plain words first.", "Every section opens with the idea in ordinary English, then "
         "adds the engineering detail underneath."),
        ("Nothing invented.", "Figures come from the repository and its test suite. Where "
         "something has not been measured, the guide says so."),
        ("Read in any order.", "Sections are self-contained; the contents page lists them."),
    ], CONTENT_W, size=9.4, marker=VIOLET, gap=6)

    y -= 14
    hline(c, MARGIN, y, CONTENT_W)
    y -= 26
    text(c, MARGIN, y, "1.  WHAT DID WE BUILD?", FB, 13, INK, spacing=0.6)
    y -= 22
    y = para(c, MARGIN, y,
             "AutoBI is a website where you upload a spreadsheet — sales, HR, marketing, "
             "finance, anything in rows and columns — and get back a finished, interactive "
             "dashboard about a minute later. It reads the file, works out what each column "
             "means, cleans the mess, runs the statistics, picks the numbers worth showing, "
             "designs the charts, and writes the insights.",
             F, 9.8, BODY, CONTENT_W, leading=14.5)
    y -= 12
    y = para(c, MARGIN, y,
             "The important part is what it does NOT do: it never templates. A sales file and "
             "an HR file travel the same code path and come out looking completely different, "
             "because the dashboard is derived from the data rather than chosen from a shelf.",
             F, 9.8, BODY, CONTENT_W, leading=14.5)

    y -= 20
    y = cards_row(c, MARGIN, y, CONTENT_W, [
        ("Upload anything tabular", "CSV in; the domain is inferred, not configured.", VIOLET),
        ("Get a real dashboard", "KPIs, charts, filters, insights — all interactive.", PURPLE),
        ("Take it with you", "Export to Power BI, Tableau, Looker, Excel or PDF.", GREEN),
    ], h=64)

    y -= 22
    y = callout(c, MARGIN, y, CONTENT_W,
                "Every number you see was computed by Python from your file. The optional AI "
                "only chooses what to highlight and writes the sentences around it. Turn the AI "
                "off and the figures are identical — only the prose changes.",
                accent=VIOLET, size=9, bold_lead="THE ONE RULE   ")


# ===================================================== 4 - BIG PICTURE
def big_picture(c):
    y = page_header(c, "Section 2", "The Big Picture — The Assembly Line",
                    "AutoBI works like a factory line. Your file enters at one end and a "
                    "dashboard leaves at the other; each station does one job and hands on.")

    stations = [
        ("1. Read", "Open the file as plain text. Nothing is trusted yet — every value is a "
                    "string until it has been checked."),
        ("2. Profile", "Look at every column and decide what it is: a date, money, a quantity, "
                       "a category, an id. Record the evidence for the decision."),
        ("3. Clean", "Fix what is fixable: currency symbols, percent signs, mixed date formats, "
                     "stray spaces, duplicate rows. Log every change."),
        ("4. Re-profile", "Look again at the cleaned data, because the types have changed and "
                          "every later stage must reason about the data as it now is."),
        ("5. Analyse", "Run the statistics: totals, averages, correlations, trends over time, "
                       "segment concentration, outliers and anomalies."),
        ("6. Choose", "Pick the KPIs that suit this data and design charts that are valid for "
                      "the columns involved — then throw away the ones that are not."),
        ("7. Assemble", "Build one validated specification describing the dashboard, and let "
                        "fixed components render it."),
    ]
    for i, (name, body) in enumerate(stations):
        rrect(c, MARGIN, y - 50, CONTENT_W, 50, r=7, fill=(PANEL if i % 2 == 0 else WHITE),
              stroke=HAIR, lw=1)
        c.setFillColor(VIOLET)
        c.roundRect(MARGIN, y - 50, 3.3, 50, 1.6, stroke=0, fill=1)
        text(c, MARGIN + 14, y - 19, name, FB, 10.5, INK)
        para(c, MARGIN + 120, y - 18, body, F, 8.8, BODY, CONTENT_W - 134, leading=12)
        if i < len(stations) - 1:
            arrow_v(c, MARGIN + 60, y - 50, y - 56, color=FAINT)
        y -= 56

    y -= 2
    callout(c, MARGIN, y, CONTENT_W,
            "Stations 1 to 4 decide what can be said about the data. Stations 5 to 7 decide "
            "what is actually said. Keeping them apart is why the same code produces a sales "
            "dashboard and an HR dashboard without being told which it is looking at.",
            accent=VIOLET, size=8.8)


# ===================================================== 5 - READ & CLEAN
def read_clean(c):
    y = page_header(c, "Section 3", "Reading and Cleaning Your File",
                    "Real spreadsheets are messy. This stage makes the data usable without "
                    "ever quietly changing what it means.")

    section_label(c, MARGIN, y, "What gets fixed")
    y -= 16
    y = compare(c, MARGIN, y, CONTENT_W,
                ["Mess in your file", "What AutoBI does"],
                [["$1,299.00", "Reads it as the number 1299.00, remembers it is currency"],
                 ["12.5%", "Reads it as a percentage, keeps the unit for formatting"],
                 ["03/04/2024 vs 2024-04-03", "Parses both, settles on one real date type"],
                 ["  Delhi  vs delhi", "Trims and normalises casing so they group together"],
                 ["The same row twice", "Removes the duplicate — and logs that it did"],
                 ["An empty cell in a total", "Excludes it from the maths. Never invents a value"]],
                label_w=175)

    y -= 20
    y = callout(c, MARGIN, y, CONTENT_W,
                "Missing numbers are never filled in. A blank is left blank and excluded from "
                "the aggregation, because a guessed value becomes a real-looking number that "
                "nobody can trace back.",
                accent=AMBER, fill=AMBER_T, size=9, bold_lead="WHAT WE REFUSE TO DO   ")

    y -= 22
    section_label(c, MARGIN, y, "Everything is written down")
    y -= 16
    y = bullets(c, MARGIN, y, [
        "Each transformation records what it did, how many rows it touched and why",
        "The dashboard has a Data Quality tab showing that log in full, plus a 0-100 score",
        "Nothing is hidden: if the cleaner changed your data, you can see exactly where",
    ], CONTENT_W, size=9.2, marker=VIOLET, gap=4)

    y -= 16
    cards_row(c, MARGIN, y, CONTENT_W, [
        ("Non-destructive", "Your original file is kept; cleaning produces a new copy.", VIOLET),
        ("Auditable", "Every change is listed with a reason and a row count.", PURPLE),
        ("Scored", "A quality score summarises how much had to be repaired.", GREEN),
    ], h=64)


# ===================================================== 6 - COLUMNS
def columns(c):
    y = page_header(c, "Section 4", "Understanding Your Columns",
                    "Before anything can be analysed, AutoBI has to work out what each column "
                    "actually means — not just its data type, but its job.")

    section_label(c, MARGIN, y, "Type is not meaning")
    y -= 16
    y = para(c, MARGIN, y,
             "Knowing a column holds numbers is not enough. Revenue, a rating out of five, a "
             "year and a customer id are all numeric, but only one of them should ever be "
             "added up. AutoBI gives every column a semantic role as well as a type.",
             F, 9.5, BODY, CONTENT_W, leading=14)
    y -= 18

    roles = [("currency", "money"), ("quantity", "counts"), ("percentage", "rates"),
             ("time", "dates & years"), ("dimension", "group by this"), ("identifier", "a key"),
             ("geo", "places"), ("flag", "yes / no")]
    cw = (CONTENT_W - 3 * 10) / 4
    for i, (name, note) in enumerate(roles):
        r, col = divmod(i, 4)
        bx = MARGIN + col * (cw + 10)
        by = y - r * 42
        dbox(c, bx, by - 34, cw, 34, name, note, kind="accentL", tsize=9, ssize=6.8)
    y -= 2 * 42 + 10

    y = callout(c, MARGIN, y, CONTENT_W,
                "This is the single most useful thing the profiler does. Because a year is "
                "tagged as time rather than a measure, nothing ever offers you a Total Release "
                "Year of 18 million — a real bug this project hit and fixed.",
                accent=VIOLET, size=9, bold_lead="WHY IT MATTERS   ")

    y -= 22
    section_label(c, MARGIN, y, "How the decision is made")
    y -= 16
    y = bullets(c, MARGIN, y, [
        ("The name is a hint, not proof.", "A column called amount suggests money, but the "
         "values decide."),
        ("The values are the evidence.", "Symbols, ranges, how many distinct values there are, "
         "and how many are missing."),
        ("The reasoning is kept.", "Each role is stored with the evidence that produced it, so "
         "a wrong guess can be understood instead of just overridden."),
    ], CONTENT_W, size=9.2, marker=VIOLET, gap=5)


# ===================================================== 7 - ANALYSIS
def analysis_page(c):
    y = page_header(c, "Section 5", "Finding the Story in the Data",
                    "With clean, understood columns, AutoBI runs the statistics an analyst "
                    "would run by hand — and keeps only what survives a sanity check.")

    blocks = [
        ("Descriptive statistics",
         "Totals, averages, medians, spread and skew for every measure. The median is "
         "preferred where a column is heavily skewed, because an average quietly lies there."),
        ("Correlations",
         "Which measures move together, with a significance test attached so a coincidence "
         "across twelve rows is not reported as a finding."),
        ("Trends over time",
         "Where a date column exists, values are bucketed by day, week, month, quarter or year, "
         "with growth rates and period-over-period change."),
        ("Segments",
         "Which categories dominate, and by how much — concentration measured properly "
         "rather than eyeballed from a bar chart."),
        ("Outliers and anomalies",
         "Individual values far outside the normal range, and points in a time series that "
         "break its own pattern."),
    ]
    for title, body in blocks:
        rrect(c, MARGIN, y - 54, CONTENT_W, 54, r=7, fill=WHITE, stroke=HAIR, lw=1)
        c.setFillColor(VIOLET)
        c.roundRect(MARGIN, y - 54, 3.3, 54, 1.6, stroke=0, fill=1)
        text(c, MARGIN + 14, y - 20, title, FB, 10, INK)
        para(c, MARGIN + 14, y - 34, body, F, 8.8, BODY, CONTENT_W - 28, leading=12)
        y -= 62

    y += 6
    callout(c, MARGIN, y, CONTENT_W,
            "An insight that cannot point at a computed figure is discarded before you ever "
            "see it. That rule is what stops the AI layer from turning a hunch into a "
            "confident-sounding sentence.",
            accent=VIOLET, size=9, bold_lead="THE FILTER   ")


# ===================================================== 8 - KPIS & CHARTS
def kpis_charts(c):
    y = page_header(c, "Section 6", "Choosing the KPIs and the Charts",
                    "Two questions decide what the dashboard shows: which numbers matter for "
                    "this kind of data, and which pictures are honest for these columns.")

    section_label(c, MARGIN, y, "KPIs are matched, not listed")
    y -= 16
    y = para(c, MARGIN, y,
             "AutoBI holds a catalogue of KPI patterns — profit margin, average order "
             "value, conversion rate, return on ad spend, attrition rate and more. Each pattern "
             "states what it needs. A pattern only fires when the dataset actually has those "
             "columns, so the KPIs you get are the ones your data can support.",
             F, 9.4, BODY, CONTENT_W, leading=13.6)
    y -= 16
    y = compare(c, MARGIN, y, CONTENT_W,
                ["If your file has…", "You get"],
                [["revenue and cost", "Profit Margin, Total Profit"],
                 ["revenue and an order id", "Average Order Value, Total Orders"],
                 ["clicks and conversions", "Conversion Rate"],
                 ["joiners and leavers", "Attrition Rate, Headcount"]],
                label_w=190)

    y -= 20
    section_label(c, MARGIN, y, "Charts must earn their place")
    y -= 16
    y = bullets(c, MARGIN, y, [
        "A rule set proposes charts from the column roles — a date plus a measure suggests "
        "a trend line; a category plus a measure suggests a bar chart",
        "A validator then rejects the nonsense: a pie chart of 4,000 ids, a line chart with no "
        "date axis, a donut of averages that do not sum to anything meaningful",
        "Only the survivors reach the dashboard, which is why it never shows an unreadable chart",
    ], CONTENT_W, size=9.2, marker=VIOLET, gap=4)

    y -= 14
    cards_row(c, MARGIN, y, CONTENT_W, [
        ("Derived", "Nothing is hardcoded per domain; the data decides.", VIOLET),
        ("Validated", "Invalid chart and column combinations are refused.", PURPLE),
        ("Editable", "Every choice can be changed in the dashboard afterwards.", GREEN),
    ], h=64)


# ===================================================== 9 - DASHBOARD
def dashboard(c):
    y = page_header(c, "Section 7", "The Dashboard You Get",
                    "Not a static report — a workspace. Everything the generator chose can "
                    "be changed, and every change recomputes against the real data.")

    feats = [
        ("Filters", "Change a filter and every KPI and chart recomputes — no page reload."),
        ("Time grain", "Switch daily to monthly and the data is genuinely re-bucketed, not relabelled."),
        ("Any chart, changed", "Switch chart type, axes or aggregation; only valid options are offered."),
        ("Add a visual", "Build a new chart with a live preview before you commit to it."),
        ("Themes and layout", "Light, dark or professional; palettes, column layouts, KPI order."),
        ("Saved views", "Name a configuration and come back to it later."),
    ]
    cw = (CONTENT_W - 12) / 2
    for i, (t, b) in enumerate(feats):
        r, col = divmod(i, 2)
        bx = MARGIN + col * (cw + 12)
        by = y - r * 62
        rrect(c, bx, by - 54, cw, 54, r=7, fill=PANEL, stroke=HAIR, lw=1)
        text(c, bx + 12, by - 20, t, FB, 10, INK)
        para(c, bx + 12, by - 34, b, F, 8.6, BODY, cw - 24, leading=11.5)
    y -= 3 * 62 + 6

    y = callout(c, MARGIN, y, CONTENT_W,
                "All of this lives in one configuration object, saved per dataset and "
                "exportable as JSON. That is what makes a dashboard reloadable and shareable "
                "rather than a one-time render.",
                accent=VIOLET, size=9, bold_lead="WHY IT PERSISTS   ")

    y -= 22
    section_label(c, MARGIN, y, "And a tab that shows its working")
    y -= 16
    bullets(c, MARGIN, y, [
        "The Data Quality view lists every cleaning action, the missing-value strategy, the "
        "full column profile and a preview of the cleaned rows",
        "If you do not trust a number, you can follow it back to the column it came from",
    ], CONTENT_W, size=9.2, marker=GREEN, gap=4)


# ===================================================== 10 - ASK + ANALYST
def ask_page(c):
    y = page_header(c, "Section 8", "Asking Questions in Plain English",
                    "Type a question the way you would ask a colleague. The answer is computed "
                    "first and phrased second — never the other way round.")

    stages = [("Your question", "plain English", "entry"), ("Plan", "a structured query", "accentL"),
              ("Check", "against real columns", "accentL"), ("Compute", "DuckDB", "endpoint"),
              ("Explain", "AI phrases it", "accentL")]
    bw = (CONTENT_W - 4 * 11) / 5
    for i, (t, s, k) in enumerate(stages):
        bx = MARGIN + i * (bw + 11)
        dbox(c, bx, y - 40, bw, 40, t, s, kind=k, tsize=8.2, ssize=6.6)
        if i < 4:
            arrow_h(c, bx + bw + 1, bx + bw + 10, y - 20, color=FAINT)
    y -= 56

    y = bullets(c, MARGIN, y, [
        ("The model plans; it does not calculate.", "It turns your sentence into a structured "
         "request — which measure, grouped by what, filtered how."),
        ("The plan is checked.", "Any column the model invented is dropped before a query runs."),
        ("Python computes.", "DuckDB produces the figure, a supporting table and a chart."),
        ("Then it is phrased.", "The AI is handed the result and writes the sentence around it."),
    ], CONTENT_W, size=9.2, marker=VIOLET, gap=5)

    y -= 10
    y = callout(c, MARGIN, y, CONTENT_W,
                "There is also a keyword planner that needs no AI at all. It is both the "
                "fallback when no API key is configured and the seed the model starts from, so "
                "Ask keeps working with the AI switched off.",
                accent=GREEN, fill=GREEN_T, size=9, bold_lead="WORKS WITHOUT AI   ")

    y -= 22
    section_label(c, MARGIN, y, "What comes back")
    y -= 16
    cards_row(c, MARGIN, y, CONTENT_W, [
        ("A sentence", "The answer in plain English, grounded in the figures.", VIOLET),
        ("The evidence", "The actual numbers used, so you can check them.", PURPLE),
        ("A picture", "A chart matching the question, not a generic one.", GREEN),
    ], h=64)


# ===================================================== 11 - ANALYST AGENT
def analyst(c):
    y = page_header(c, "Section 9", "The AI Data Analyst",
                    "Ask answers one question. The analyst keeps going — it investigates, "
                    "reads what came back, and decides what to look at next.")

    y = para(c, MARGIN, y,
             "Ask revenue dropped in March, why? and a single query cannot answer it. A real "
             "analyst would break revenue down by region, find the worst one, then look at its "
             "trend. The agent does exactly that: it picks a tool, reads the computed result, "
             "and chooses the next step based on what it just learned.",
             F, 9.5, BODY, CONTENT_W, leading=14)
    y -= 18

    stages = [("Question", "entry"), ("Pick a tool", "accentL"), ("Compute", "endpoint"),
              ("Read result", "accentL"), ("Answer + trace", "entry")]
    bw = (CONTENT_W - 4 * 12) / 5
    for i, (t, k) in enumerate(stages):
        bx = MARGIN + i * (bw + 12)
        dbox(c, bx, y - 32, bw, 32, t, None, kind=k, tsize=8.4, center=True)
        if i < 4:
            arrow_h(c, bx + bw + 1, bx + bw + 11, y - 16, color=FAINT)
    text(c, MARGIN, y - 48, "steps 2 to 4 repeat until it can answer, within a fixed budget",
         F, 7.4, PURPLE)
    y -= 66

    section_label(c, MARGIN, y, "Six tools — and no SQL")
    y -= 16
    y = compare(c, MARGIN, y, CONTENT_W,
                ["Tool", "What it does"],
                [["aggregate_by_dimension", "Totals a measure, broken down by a category"],
                 ["trend_over_time", "Follows a measure across time"],
                 ["metric", "One number under the current filters"],
                 ["distribution", "How spread out a column is"],
                 ["relationship", "Whether two measures move together"],
                 ["list_values", "What values a category actually contains"]],
                label_w=155)

    y -= 18
    callout(c, MARGIN, y, CONTENT_W,
            "The model never writes SQL and never produces a number. It fills in typed "
            "parameters, Python runs the query, and the answer arrives with the full trail of "
            "steps attached so you can audit how it got there.",
            accent=VIOLET, size=9, bold_lead="THE GUARDRAIL   ")


# ===================================================== 12 - POWER BI
def powerbi(c):
    y = page_header(c, "Section 10", "Taking It to Power BI, Tableau and Looker",
                    "The analysis should not be trapped in one website. AutoBI writes the model "
                    "out in the real project format each tool uses.")

    y = compare(c, MARGIN, y, CONTENT_W,
                ["Export", "What you get"],
                [["Power BI (.pbip)", "A project that opens with the dashboard already built"],
                 ["Tableau (.tds)", "A data source with every field typed and roled"],
                 ["Looker (.lkml)", "A view with dimensions and measures written out"],
                 ["Excel, CSV, PDF, PNG", "The data, the report and the dashboard as pictures"]],
                label_w=150)

    y -= 20
    section_label(c, MARGIN, y, "Opening the Power BI project")
    y -= 16
    steps = [("1", "Download", "A .zip — a .pbip is a folder, not one file"),
             ("2", "Extract", "Right-click, Extract All. Do not open from inside the zip"),
             ("3", "Open", "Double-click the .pbip in the extracted folder"),
             ("4", "Refresh", "Home → Refresh, once. It loads the schema and the rows")]
    bw = (CONTENT_W - 3 * 12) / 4
    for i, (n, t, s) in enumerate(steps):
        bx = MARGIN + i * (bw + 12)
        dbox(c, bx, y - 50, bw, 50, f"{n}. {t}", s, kind="accentL", tsize=9.2, ssize=6.8)
        if i < 3:
            arrow_h(c, bx + bw + 1, bx + bw + 11, y - 25, color=FAINT)
    y -= 66

    y = callout(c, MARGIN, y, CONTENT_W,
                "A .pbip stores the model definition, not a copy of the data, so the first open "
                "always needs one Refresh. Nothing else has to be set up: the rows travel inside "
                "the model, so there is no file path to repair.",
                accent=AMBER, fill=AMBER_T, size=9, bold_lead="WHY REFRESH   ")

    y -= 22
    y = bullets(c, MARGIN, y, [
        "Your KPIs arrive as real DAX measures, so they recalculate under Power BI's own filters",
        "No .pbix is produced — that format is an undocumented binary, and a fabricated one "
        "simply would not open",
    ], CONTENT_W, size=9.2, marker=VIOLET, gap=4)


# ===================================================== 13 - TOOLS
def tools(c):
    y = page_header(c, "Section 11", "The Tools We Used, and Why",
                    "Every choice here was made for a reason. These are the reasons.")

    y = compare(c, MARGIN, y, CONTENT_W,
                ["Tool", "Job", "Why this one"],
                [["FastAPI", "The backend", "Async, and validates every request against a typed schema"],
                 ["pandas", "Cleaning", "The standard for reshaping tabular data"],
                 ["DuckDB", "Queries", "SQL speed over local data with no database to run"],
                 ["SciPy", "Statistics", "Significance testing done properly"],
                 ["Pydantic", "Contracts", "One typed definition the whole system agrees on"],
                 ["Next.js 16", "The frontend", "App Router, server components, fast navigation"],
                 ["Recharts", "Charts", "Composable React charts that theme cleanly"],
                 ["reportlab", "PDFs", "Full control over the page — this guide was built with it"],
                 ["Supabase", "Storage", "Free Postgres and object storage with a REST API"],
                 ["Render", "Hosting", "Free container hosting, deploys from the repository"]],
                label_w=92)

    y -= 18
    callout(c, MARGIN, y, CONTENT_W,
            "DuckDB is the quiet hero. It runs real SQL directly over a file with no server to "
            "install, which is what makes the whole analysis layer fast enough to feel instant "
            "on free hosting.",
            accent=VIOLET, size=9, bold_lead="THE ONE TO KNOW   ")


# ===================================================== 14 - PROBLEMS
def problems(c):
    y = page_header(c, "Section 12", "Problems We Hit — and the Fixes",
                    "The parts that did not work first time, and what each one taught. These "
                    "are the most useful pages in the guide.")

    items = [
        ("A chart that summed years",
         "A column of release years is numeric, so it was treated as a measure — producing "
         "a headline Total Release Year of 18 million.",
         "Numeric columns whose role is time or identifier are now barred from being summed."),
        ("A Power BI export that loaded nothing",
         "The file opened, the table appeared with all its column headings, and zero rows. No "
         "error anywhere.",
         "The cleaned CSV starts with a byte-order mark, and pinning the encoding made Power "
         "Query read it as part of the first column name. Removing the pinned encoding fixed it."),
        ("Everything arriving as text",
         "After that, the data loaded but the measures stopped adding up.",
         "The query returned every column as text while the model declared real types. The "
         "export now casts each column to its declared type."),
        ("A visual that just said Error",
         "One chart failed while every other chart on the page worked.",
         "A Top-N clause that Power BI rejects in a report query. Removed; sorting stayed."),
        ("A database that kept pausing",
         "The free database auto-paused after a week of inactivity, breaking uploads.",
         "A scheduled job now pings the database directly rather than through the backend, "
         "which had three ways to fail silently."),
    ]
    for t, prob, fix in items:
        rrect(c, MARGIN, y - 72, CONTENT_W, 72, r=7, fill=WHITE, stroke=HAIR, lw=1)
        c.setFillColor(AMBER)
        c.roundRect(MARGIN, y - 72, 3.3, 72, 1.6, stroke=0, fill=1)
        text(c, MARGIN + 14, y - 18, t, FB, 9.8, INK)
        yy = para(c, MARGIN + 14, y - 32, prob, F, 8.5, BODY, CONTENT_W - 28, leading=11.4)
        para(c, MARGIN + 14, yy - 2, "Fix: " + fix, F, 8.5, GREEN, CONTENT_W - 28, leading=11.4)
        y -= 80

    y += 8
    callout(c, MARGIN, y, CONTENT_W,
            "Four of those five failed silently — no crash, no error, just a wrong or empty "
            "result. Each now has a test that asserts the specific trap, because a bug that "
            "does not announce itself will come back.",
            accent=VIOLET, size=8.8, bold_lead="THE PATTERN   ")


# ===================================================== 15 - RUN & EDIT
def run_edit(c):
    y = page_header(c, "Section 13", "How to Run and Edit It",
                    "Everything needed to get it running locally, and where to change things.")

    section_label(c, MARGIN, y, "Run it on your computer")
    y -= 16
    code = [
        "# backend  (Python 3.11+)",
        "cd backend && python -m venv .venv",
        ".venv\\Scripts\\activate          # macOS/Linux: source .venv/bin/activate",
        "pip install -r requirements.txt",
        "uvicorn app.main:app --reload --port 8000",
        "",
        "# frontend  (Node 20+), in a second terminal",
        "cd frontend && npm install && npm run dev",
    ]
    h = len(code) * 12 + 16
    rrect(c, MARGIN, y - h, CONTENT_W, h, r=6, fill=HexColor("#11162A"))
    cy = y - 18
    for ln in code:
        text(c, MARGIN + 12, cy, ln, "Courier", 8.2,
             HexColor("#8E97C4") if ln.startswith("#") else HexColor("#E6E9F7"))
        cy -= 12
    y -= h + 16
    y = para(c, MARGIN, y, "Then open localhost:3000 and drop in a CSV. The API documents "
             "itself at 127.0.0.1:8000/docs.", F, 9.2, BODY, CONTENT_W, leading=13)

    y -= 20
    section_label(c, MARGIN, y, "Settings worth knowing")
    y -= 16
    y = compare(c, MARGIN, y, CONTENT_W,
                ["Setting", "Default", "What it does"],
                [["AI_PROVIDER", "none", "anthropic, openai, or none for deterministic mode"],
                 ["AI_API_KEY", "empty", "Your key. Server-side only — never sent to the browser"],
                 ["AGENT_MAX_STEPS", "6", "How far the analyst may investigate"],
                 ["MAX_UPLOAD_BYTES", "100 MB", "Largest file accepted"],
                 ["RETENTION_HOURS", "24", "How long an uploaded dataset is kept"]],
                label_w=118)

    y -= 18
    callout(c, MARGIN, y, CONTENT_W,
            "It runs with no .env file at all. Every setting has a working default, and with no "
            "AI key the app still profiles, cleans, analyses, charts and exports — you lose "
            "the narration, not the numbers.",
            accent=GREEN, fill=GREEN_T, size=9, bold_lead="NO KEY REQUIRED   ")


# ===================================================== 16 - CHEAT SHEET
def cheatsheet(c):
    y = page_header(c, "Section 14", "Interview Cheat-Sheet",
                    "The questions you will actually be asked, and answers that hold up to a "
                    "follow-up.")

    qa = [
        ("What is AutoBI, in one sentence?",
         "A platform that turns any tabular CSV into an interactive dashboard, where every "
         "number is computed deterministically and the AI only decides what to highlight."),
        ("Where exactly does the AI sit?",
         "At the edges. It proposes which metrics matter and writes the prose; Python and "
         "DuckDB compute every figure. Anything citing an uncomputed number is discarded."),
        ("So is it really an AI project?",
         "The analyst is a genuine tool-calling agent: it chooses from typed tools in a loop "
         "and decides each step from the last result. What it cannot do is invent a number — "
         "which is a stronger claim, not a weaker one."),
        ("How does it work for any domain?",
         "Nothing is templated. Columns get a semantic role from their values; KPI patterns "
         "fire only when the required columns exist; a validator rejects invalid charts."),
        ("What stops a prompt injection or a bad column name?",
         "Queries are built from validated column names with bound parameters. A name that is "
         "not in the profile is rejected before SQL is constructed."),
        ("What would you do next?",
         "Postgres-backed persistence behind the existing storage interface, auth and shared "
         "workspaces, and a measured text-to-SQL path alongside the typed tools."),
    ]
    for q, a in qa:
        lines = wrap(a, F, 8.8, CONTENT_W - 26)
        h = 24 + len(lines) * 11.8
        rrect(c, MARGIN, y - h, CONTENT_W, h, r=7, fill=PANEL, stroke=HAIR, lw=1)
        text(c, MARGIN + 13, y - 17, "Q.  " + q, FB, 9.4, VIOLET)
        yy = y - 31
        for ln in lines:
            text(c, MARGIN + 13, yy, ln, F, 8.8, BODY)
            yy -= 11.8
        y -= h + 10


# ===================================================== 17 - GLOSSARY
def glossary(c):
    y = page_header(c, "Section 15", "Glossary",
                    "Plain definitions for the words this guide uses.")
    y = compare(c, MARGIN, y, CONTENT_W,
                ["Term", "What it means"],
                [["Profiling", "Working out what each column is and what job it does"],
                 ["Semantic role", "A column's meaning — money, a date, a category, an id"],
                 ["KPI", "A headline number someone would actually act on"],
                 ["DuckDB", "A database that runs SQL over local files with no server"],
                 ["Aggregation", "Combining many rows into one number — a sum or an average"],
                 ["Dimension", "A column you group by, such as region or category"],
                 ["Measure", "A column you do maths on, such as revenue"],
                 ["Deterministic", "Same input, same output, every time — no randomness"],
                 ["Grounded", "Every stated figure traces back to a computed value"],
                 ["Agent", "A model that picks tools in a loop rather than answering once"],
                 ["Semantic model", "The portable description of tables, types and measures"],
                 ["TMDL", "The text format Power BI uses to describe a data model"],
                 ["DAX", "Power BI's formula language, used here for the KPI measures"],
                 ["Schema", "The agreed shape of some data, enforced in code"]],
                label_w=118)

    y -= 20
    callout(c, MARGIN, y, CONTENT_W,
            "If a term in the dashboard is unfamiliar, the Data Quality tab usually shows the "
            "underlying column and the cleaning that was applied to it — often the quickest "
            "way to understand what a number really is.",
            accent=VIOLET, size=9)


PAGES = [
    (cover, None),
    (contents, "Contents"),
    (how_to_read, "Introduction"),
    (big_picture, "How It Works"),
    (read_clean, "How It Works"),
    (columns, "How It Works"),
    (analysis_page, "How It Works"),
    (kpis_charts, "How It Works"),
    (dashboard, "The Product"),
    (ask_page, "The Product"),
    (analyst, "The Product"),
    (powerbi, "The Product"),
    (tools, "Engineering"),
    (problems, "Engineering"),
    (run_edit, "Engineering"),
    (cheatsheet, "Reference"),
    (glossary, "Reference"),
]


def main():
    rp.TOTAL_PAGES = len(PAGES)
    rp.TAG = TAGLINE
    c = rl_canvas.Canvas(OUT, pagesize=(PAGE_W, PAGE_H))
    c.setTitle("AutoBI - The Complete Master Guide")
    c.setAuthor("Vinith Bonila")
    c.setSubject("A plain-English guide to how AutoBI works, end to end")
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
