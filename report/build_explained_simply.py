"""AutoBI - Explained Simply.

The beginner-facing companion: what AutoBI is, why each idea exists, the story
of how it was built, and the numbers that are actually measured. Navy-and-gold
edition of the shared `rep_primitives` design language.

Honesty rule for this document: every figure is one the repository can prove.
Where something has not been measured, the page says so instead of estimating.

Usage:  python build_explained_simply.py [output.pdf]
"""
from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

from reportlab.lib.colors import HexColor
from reportlab.pdfgen import canvas as rl_canvas

import rep_primitives as rp
from rep_primitives import *  # noqa: F401,F403

OUT = sys.argv[1] if len(sys.argv) > 1 else "AutoBI_Explained_Simply.pdf"
TAGLINE = "AutoBI · Explained Simply"

# ---- navy + gold palette ---------------------------------------------------
NAVY = HexColor("#123A66")   # headings / primary
BLUE = HexColor("#2E7CC4")   # accent
BLUE_D = HexColor("#1B5C96")
GOLD = HexColor("#D9A22B")   # highlight rule / "new"
GOLD_T = HexColor("#FBF3E0")
PALE = HexColor("#EAF2FA")   # pale blue panel
PALE2 = HexColor("#D6E6F5")


def theme():
    """Re-bind the shared palette to navy/gold.

    Functions read these at call time, so patching the module globals re-skins
    footers, kickers and tables. Default arguments were bound at import, so
    anything accent-coloured is still passed explicitly below.
    """
    rp.VIOLET = BLUE
    rp.PURPLE = BLUE_D
    rp.LAV = PALE
    rp.LAV2 = PALE2
    rp.INK = NAVY
    rp._KIND = {
        "entry":    (NAVY, None, WHITE, HexColor("#A9C3DE")),
        "endpoint": (BLUE, None, WHITE, HexColor("#D8E8F6")),
        "process":  (WHITE, HAIR, NAVY, MUTED),
        "accentL":  (WHITE, HAIR, NAVY, MUTED),
        "group":    (PALE, PALE2, NAVY, MUTED),
        "store":    (HexColor("#EAF4EF"), HexColor("#CDE7DA"), NAVY, MUTED),
        "optional": (WHITE, FAINT, NAVY, MUTED),
    }


def stat_tiles(c, y, tiles, x=MARGIN, w=CONTENT_W, h=72):
    """Big-number tiles, as on the reference cover."""
    n = len(tiles)
    cw = (w - 12 * (n - 1)) / n
    for i, (big, label) in enumerate(tiles):
        bx = x + i * (cw + 12)
        rrect(c, bx, y - h, cw, h, r=8, fill=PALE, stroke=PALE2, lw=1)
        text(c, bx + cw / 2, y - 34, big, FB, 23, BLUE_D, align="c")
        text(c, bx + cw / 2, y - 54, label, F, 8.2, MUTED, align="c")
    return y - h


def pill(c, cx, y, label, size=8.5, spacing=1.6):
    # text() adds `spacing` between every character, so the pill has to be
    # sized for that too - measuring with stringWidth alone clips the ends.
    w = stringWidth(label, FB, size) + spacing * max(len(label) - 1, 0) + 34
    rrect(c, cx - w / 2, y, w, 22, r=11, fill=BLUE)
    text(c, cx, y + 7, label, FB, size, WHITE, spacing=spacing, align="c")


def numbered(c, y, items, accent=BLUE):
    """Narrative numbered blocks: a big numeral, a heading and a paragraph."""
    for i, (title, body) in enumerate(items, start=1):
        lines = wrap(body, F, 9, CONTENT_W - 60)
        h = 22 + len(lines) * 12.4
        c.setFillColor(accent)
        c.circle(MARGIN + 11, y - 13, 11, fill=1, stroke=0)
        text(c, MARGIN + 11, y - 16.5, str(i), FB, 10.5, WHITE, align="c")
        text(c, MARGIN + 34, y - 10, title, FB, 10.5, NAVY)
        yy = y - 26
        for ln in lines:
            text(c, MARGIN + 34, yy, ln, F, 9, BODY)
            yy -= 12.4
        y -= h + 12
    return y


# ===================================================== 1 - COVER
def cover(c):
    y = PAGE_H - 140
    pill(c, PAGE_W / 2, y, "M A S T E R   P R O J E C T   G U I D E")
    y -= 56
    text(c, PAGE_W / 2, y, "AutoBI", FB, 44, NAVY, align="c")
    y -= 34
    text(c, PAGE_W / 2, y, "Automated Business Intelligence — Explained Simply",
         FB, 16, BLUE, align="c")
    y -= 16
    c.setFillColor(GOLD)
    c.rect(PAGE_W / 2 - 50, y, 100, 4, stroke=0, fill=1)
    y -= 34
    para_center = [
        "A beginner-friendly walkthrough of what I built, why each piece exists,",
        "and every step from a raw spreadsheet to a dashboard you can take to Power BI.",
    ]
    for ln in para_center:
        text(c, PAGE_W / 2, y, ln, F, 10.2, BODY, align="c")
        y -= 16

    y -= 24
    text(c, PAGE_W / 2, y, "O N E   F I L E ,   S I X   M O V E S", FB, 8.5, BLUE, align="c")
    y -= 26
    moves = [("Upload", "your file"), ("Understand", "every column"),
             ("Clean", "the mess"), ("Analyse", "the numbers"),
             ("Design", "the charts"), ("Explain", "in English")]
    bw = (CONTENT_W - 5 * 8) / 6
    for i, (t, s) in enumerate(moves):
        bx = MARGIN + i * (bw + 8)
        kind = "entry" if i in (0, 5) else "accentL"
        dbox(c, bx, y - 46, bw, 46, t, s, kind=kind, accent=BLUE, tsize=8.6, ssize=6.4)
        if i < 5:
            arrow_h(c, bx + bw + 0.5, bx + bw + 7.5, y - 23, color=FAINT)
    y -= 66

    y = stat_tiles(c, y, [("308", "automated tests"), ("9", "export formats"),
                          ("6", "analyst tools"), ("$0", "hosting bill")])

    y -= 22
    callout(c, MARGIN, y, CONTENT_W,
            "Every number in this guide is one the repository can prove. Where something has "
            "not been measured, the page says so rather than estimating.",
            accent=GOLD, fill=GOLD_T, size=8.8, bold_lead="HOW TO READ THE NUMBERS   ")

    y -= 86
    for label, val in [("Source code:", "github.com/vinith-bonila/AutoBI"),
                       ("Built with:", "FastAPI · DuckDB · Next.js 16"),
                       ("Built by:", "Vinith Bonila")]:
        lw = stringWidth(label, FB, 9.2)
        total = lw + 6 + stringWidth(val, F, 9.2)
        sx = PAGE_W / 2 - total / 2
        text(c, sx, y, label, FB, 9.2, NAVY)
        text(c, sx + lw + 6, y, val, F, 9.2, BODY)
        y -= 17


# ===================================================== 2 - CONTENTS
def contents(c):
    y = page_header(c, "Start here", "What's Inside",
                    "Fifteen short chapters. Read them in order, or jump to the one you need.",
                    kcolor=BLUE)
    items = [
        ("The Big Idea, in One Breath", 3), ("Why This Is the Whole Point", 4),
        ("The Ideas That Make It Work", 5), ("The Words You Need", 6),
        ("The Journey of One Spreadsheet", 7), ("The Parts of the Machine", 8),
        ("The Dashboard You Actually Use", 9), ("Asking It Questions", 10),
        ("The Analyst That Digs Deeper", 11), ("Taking It to Power BI", 12),
        ("What Went Wrong — and What Fixed It", 13),
        ("Getting It Online for Free", 14), ("How I Know It Works", 15),
        ("The Toolbox", 16), ("AutoBI on One Page", 17),
    ]
    for i, (title, pg) in enumerate(items, start=1):
        text(c, MARGIN + 2, y, str(i).rjust(2), FB, 9.5, BLUE)
        w = text(c, MARGIN + 26, y, title, F, 10, NAVY)
        dx = MARGIN + 26 + w + 6
        c.setFillColor(HAIR)
        while dx < PAGE_W - MARGIN - 18:
            c.circle(dx, y + 3, 0.6, fill=1, stroke=0)
            dx += 5
        text(c, PAGE_W - MARGIN, y, str(pg), FB, 9.5, MUTED, align="r")
        y -= 22

    y -= 10
    cards_row(c, MARGIN, y, CONTENT_W, [
        ("Never seen it", "Chapters 1 and 2 explain the whole thing in two pages.", BLUE),
        ("Want the engineering", "Chapters 5, 6 and 11 are the substance.", BLUE_D),
        ("Talking about it", "Chapter 15 is the one-page summary.", GOLD),
    ], h=64)


# ===================================================== 3 - BIG IDEA
def big_idea(c):
    y = page_header(c, "Chapter 1", "The Big Idea, in One Breath",
                    "AutoBI is a website where you upload a spreadsheet and get a finished, "
                    "interactive dashboard about a minute later.", kcolor=BLUE)

    y = para(c, MARGIN, y,
             "That is the whole pitch. You drag in a CSV — sales, employees, campaigns, "
             "transactions, anything with rows and columns — and the site reads it, works out "
             "what the columns mean, repairs the messy values, runs the statistics, picks the "
             "numbers worth putting on screen, designs charts that suit them, and writes a few "
             "sentences about what it found.",
             F, 10, BODY, CONTENT_W, leading=15)
    y -= 14
    y = para(c, MARGIN, y,
             "What makes it interesting is not that it is automatic. It is that it is not a "
             "template. Upload a sales file and an HR file and you get two genuinely different "
             "dashboards, because the layout is worked out from your data rather than chosen "
             "from a shelf of designs.",
             F, 10, BODY, CONTENT_W, leading=15)

    y -= 24
    y = stat_tiles(c, y, [("~1 min", "typical analysis"), ("0", "setup required"),
                          ("any", "tabular domain")], h=68)

    y -= 26
    section_label(c, MARGIN, y, "What you do, and what it does", color=NAVY)
    y -= 18
    y = compare(c, MARGIN, y, CONTENT_W,
                ["You", "AutoBI"],
                [["Drag in a CSV", "Reads it safely, as text, nothing trusted yet"],
                 ["Wait about a minute", "Profiles, cleans, analyses, designs and assembles"],
                 ["Look at the dashboard", "KPIs, charts, filters and written insights"],
                 ["Change anything", "Recomputes against the real data, live"],
                 ["Export it", "Power BI, Tableau, Looker, Excel, PDF or PNG"]],
                label_w=150)

    y -= 22
    callout(c, MARGIN, y, CONTENT_W,
            "No account, no configuration, no telling it what kind of data it is looking at. "
            "The domain is inferred from the columns themselves.",
            accent=BLUE, fill=PALE, size=9.2)


# ===================================================== 4 - THE POINT
def the_point(c):
    y = page_header(c, "Chapter 2", "Why This Is the Whole Point",
                    "One rule shapes every design decision in the project, and it is worth "
                    "stating plainly before anything else.", kcolor=BLUE)

    rrect(c, MARGIN, y - 66, CONTENT_W, 66, r=9, fill=NAVY)
    text(c, PAGE_W / 2, y - 30, "Numbers are computed. Never generated.",
         FB, 17, WHITE, align="c")
    text(c, PAGE_W / 2, y - 50,
         "Python does the arithmetic. The AI only decides what to say about it.",
         F, 9.6, HexColor("#A9C3DE"), align="c")
    y -= 86

    y = para(c, MARGIN, y,
             "Plenty of tools will hand a spreadsheet to a language model and ask it for "
             "insights. The model then writes something fluent, confident and occasionally "
             "invented, and you have no way to tell which is which. That is the failure mode "
             "this project is built to avoid.",
             F, 9.8, BODY, CONTENT_W, leading=14.6)
    y -= 14
    y = para(c, MARGIN, y,
             "In AutoBI the arithmetic belongs to Python and DuckDB. Every total, average, "
             "correlation, growth rate and outlier is calculated from your file. The model is "
             "handed the finished figures and asked to choose which matter and phrase them "
             "well. It is never asked what a number is.",
             F, 9.8, BODY, CONTENT_W, leading=14.6)

    y -= 22
    section_label(c, MARGIN, y, "Three things that follow from it", color=NAVY)
    y -= 18
    y = numbered(c, y, [
        ("The same input gives the same output",
         "Run the analysis twice and the figures match exactly. Nothing depends on how a "
         "model felt that day, which is what makes the dashboard something you can defend."),
        ("Turning the AI off changes the prose, not the data",
         "With no API key the site still profiles, cleans, analyses, charts and exports. You "
         "lose the narration and the chat, not a single number."),
        ("An unverifiable claim never reaches you",
         "A written insight has to point at a figure the engine computed. If it cannot, it is "
         "dropped before the page is built — silently and automatically."),
    ])


# ===================================================== 5 - IDEAS
def ideas(c):
    y = page_header(c, "Chapter 3", "The Ideas That Make It Work",
                    "Four ideas do most of the heavy lifting. Understand these and the rest "
                    "of the system follows.", kcolor=BLUE)

    blocks = [
        ("Semantic roles", "A column's meaning, not just its type",
         "Revenue, a rating out of five, a year and a customer id are all numbers, but only "
         "one should ever be added up. Every column gets a role — currency, quantity, time, "
         "dimension, identifier — worked out from its values, and that role decides what the "
         "rest of the system is allowed to do with it."),
        ("Validate, then render", "The dashboard is a specification",
         "Nothing generates frontend code. The pipeline produces one typed description of the "
         "dashboard, it is validated, and fixed components draw it. A chart that makes no "
         "sense for its columns is rejected before anything is drawn."),
        ("Clean in the open", "Every repair is logged",
         "Currency symbols, percent signs, four different date formats, duplicate rows. All "
         "of it gets fixed, and all of it gets written down with a row count and a reason, "
         "visible in a Data Quality tab. Missing numbers are excluded, never invented."),
        ("Tools, not SQL", "How the AI is allowed to act",
         "When the analyst investigates, it does not write queries. It fills in the "
         "parameters of a small set of typed tools, and Python runs them. A column it "
         "imagined is rejected before any query is built."),
    ]
    for t, sub, body in blocks:
        lines = wrap(body, F, 8.8, CONTENT_W - 28)
        h = 38 + len(lines) * 11.8
        rrect(c, MARGIN, y - h, CONTENT_W, h, r=8, fill=WHITE, stroke=HAIR, lw=1)
        c.setFillColor(BLUE)
        c.roundRect(MARGIN, y - h, 3.4, h, 1.7, stroke=0, fill=1)
        text(c, MARGIN + 14, y - 19, t, FB, 11, NAVY)
        text(c, MARGIN + 14, y - 32, sub, FO, 8.6, BLUE)
        yy = y - 48
        for ln in lines:
            text(c, MARGIN + 14, yy, ln, F, 8.8, BODY)
            yy -= 11.8
        y -= h + 12


# ===================================================== 6 - WORDS
def words(c):
    y = page_header(c, "Chapter 4", "The Words You Need",
                    "Every term this guide uses, in one sentence each. Come back here whenever "
                    "something reads like jargon.", kcolor=BLUE)
    y = compare(c, MARGIN, y, CONTENT_W,
                ["Word", "What it actually means"],
                [["Profiling", "Looking at a column and working out what it is"],
                 ["Semantic role", "A column's job: money, a date, a category, an id"],
                 ["Cleaning", "Repairing messy values without changing their meaning"],
                 ["KPI", "A headline number someone would act on"],
                 ["Measure", "A column you do maths on, like revenue"],
                 ["Dimension", "A column you group by, like region"],
                 ["Aggregation", "Squashing many rows into one number"],
                 ["Deterministic", "Same input, same answer, every single time"],
                 ["Grounded", "Every figure traces back to a real calculation"],
                 ["Agent", "A model that picks tools in a loop instead of answering once"],
                 ["DuckDB", "A database that runs SQL on files, with no server"],
                 ["Semantic model", "A portable description of tables, types and measures"],
                 ["DAX", "Power BI's formula language"],
                 ["Row-level security", "Database rules about which rows you may see"]],
                label_w=128)
    y -= 22
    callout(c, MARGIN, y, CONTENT_W,
            "If only one of these sticks, make it semantic role. Almost every clever thing "
            "AutoBI does traces back to knowing that a year is a date and not a quantity.",
            accent=GOLD, fill=GOLD_T, size=9.2, bold_lead="THE ONE TO REMEMBER   ")


# ===================================================== 7 - JOURNEY
def journey(c):
    y = page_header(c, "Chapter 5", "The Journey of One Spreadsheet",
                    "Follow a single file all the way through the machine, from the moment "
                    "you drop it in to the dashboard on your screen.", kcolor=BLUE)

    steps = [
        ("It arrives", "The file is accepted but not trusted. Every value is read as text, the "
                       "size is capped, and nothing is parsed yet."),
        ("Every column is studied", "Types, how many values are missing, how many are distinct, "
                                    "and what the column is for. The evidence is kept."),
        ("The mess is repaired", "Currency and percent strings become numbers, mixed date "
                                 "formats become real dates, duplicates go, and every change is logged."),
        ("It is studied again", "The cleaned file is profiled a second time, because the types "
                                "have changed and everything downstream must see the data as it now is."),
        ("The statistics run", "Totals and averages, correlations with significance, trends "
                               "with growth rates, segment concentration, outliers and anomalies."),
        ("The dashboard is designed", "KPI patterns that fit these columns fire; charts are "
                                      "proposed and then filtered by a validator that throws out the nonsense."),
        ("It is assembled and drawn", "One validated specification goes to the frontend, and "
                                      "fixed components render it. You see a dashboard."),
    ]
    numbered(c, y, steps)


# ===================================================== 8 - PARTS
def parts(c):
    y = page_header(c, "Chapter 6", "The Parts of the Machine",
                    "Each part of the backend has exactly one job. Here is the whole team and "
                    "what each member is responsible for.", kcolor=BLUE)
    y = compare(c, MARGIN, y, CONTENT_W,
                ["Part", "Its one job"],
                [["profiling/", "Decide what every column is and what it is for"],
                 ["cleaning/", "Repair messy values, and write down every repair"],
                 ["analysis/", "Run the statistics, and own the DuckDB query layer"],
                 ["kpi/", "Match KPI patterns against the columns that actually exist"],
                 ["charts/", "Propose charts, then reject the ones that are invalid"],
                 ["insights/", "Write findings, and discard any that cite an unknown figure"],
                 ["agent/", "The analyst loop: tools, orchestration and prompts"],
                 ["services/", "Storage, the pipeline, dashboard assembly, BI exporters"],
                 ["schemas/", "The typed contracts every other part agrees on"],
                 ["api/", "HTTP routes only — no business logic lives here"]],
                label_w=110)

    y -= 22
    section_label(c, MARGIN, y, "Why it is split this way", color=NAVY)
    y -= 18
    y = bullets(c, MARGIN, y, [
        "Each part can be tested on its own, which is how the suite reached 308 tests",
        "The schemas in the middle mean a change to one part cannot quietly break another",
        "Storage sits behind an interface, so moving from local files to Supabase touched "
        "one module and nothing else",
    ], CONTENT_W, size=9.2, marker=BLUE, gap=5)

    y -= 16
    cards_row(c, MARGIN, y, CONTENT_W, [
        ("One job each", "A part you can describe in a sentence is a part you can test.", BLUE),
        ("Typed in between", "Contracts catch mistakes at the boundary, not in production.", BLUE_D),
        ("Swappable edges", "Storage and the AI provider are both behind interfaces.", GOLD),
    ], h=64)


# ===================================================== 9 - DASHBOARD
def dashboard(c):
    y = page_header(c, "Chapter 7", "The Dashboard You Actually Use",
                    "The generated dashboard is a starting point, not a finished picture. "
                    "Everything it chose, you can change.", kcolor=BLUE)
    feats = [
        ("Filter anything", "Every KPI and chart recomputes against the real data, live."),
        ("Change the time grain", "Daily to monthly genuinely re-buckets; it is not a relabel."),
        ("Rework any chart", "Switch type, axes or aggregation — only valid options appear."),
        ("Add your own", "Build a chart with a live preview before committing to it."),
        ("Make it yours", "Light and dark themes, palettes, layouts, KPI order."),
        ("Keep it", "Save a named view and come back to it later."),
    ]
    cw = (CONTENT_W - 12) / 2
    for i, (t, b) in enumerate(feats):
        r, col = divmod(i, 2)
        bx = MARGIN + col * (cw + 12)
        by = y - r * 64
        rrect(c, bx, by - 56, cw, 56, r=8, fill=PALE, stroke=PALE2, lw=1)
        text(c, bx + 12, by - 21, t, FB, 10, NAVY)
        para(c, bx + 12, by - 35, b, F, 8.6, BODY, cw - 24, leading=11.5)
    y -= 3 * 64 + 8

    y = callout(c, MARGIN, y, CONTENT_W,
                "All of it lives in one saved configuration, so a dashboard is reloadable and "
                "exportable rather than a one-time render that vanishes on refresh.",
                accent=BLUE, fill=PALE, size=9.2)

    y -= 22
    section_label(c, MARGIN, y, "And a tab that shows its working", color=NAVY)
    y -= 18
    bullets(c, MARGIN, y, [
        "The Data Quality view lists every cleaning action, the missing-value strategy, the "
        "full column profile and a preview of the cleaned rows",
        "If a number looks wrong, you can follow it back to the column it came from",
    ], CONTENT_W, size=9.2, marker=GOLD, gap=5)


# ===================================================== 10 - ASKING
def asking(c):
    y = page_header(c, "Chapter 8", "Asking It Questions",
                    "Type a question the way you would ask a colleague. The order the answer "
                    "is built in is what makes it trustworthy.", kcolor=BLUE)

    stages = [("Your question", "plain English", "entry"), ("Plan", "a structured request", "accentL"),
              ("Check", "against real columns", "accentL"), ("Compute", "DuckDB", "endpoint"),
              ("Phrase", "the AI writes", "accentL")]
    bw = (CONTENT_W - 4 * 10) / 5
    for i, (t, s, k) in enumerate(stages):
        bx = MARGIN + i * (bw + 10)
        dbox(c, bx, y - 44, bw, 44, t, s, kind=k, accent=BLUE, tsize=8.4, ssize=6.5)
        if i < 4:
            arrow_h(c, bx + bw + 0.5, bx + bw + 9, y - 22, color=FAINT)
    y -= 62

    y = numbered(c, y, [
        ("The model plans, it does not calculate",
         "Your sentence becomes a structured request: which measure, grouped by what, filtered "
         "how. That is a translation job, which models are genuinely good at."),
        ("The plan is checked against reality",
         "If the model refers to a column that does not exist, it is dropped before a query "
         "is ever built. Nothing invented reaches the database."),
        ("Python computes, then the model phrases",
         "DuckDB produces the figure, a supporting table and a chart. Only then is the model "
         "handed the result to write a sentence around."),
    ])

    y -= 4
    callout(c, MARGIN, y, CONTENT_W,
            "There is also a keyword planner that uses no AI at all. It is both the fallback "
            "when no key is configured and the starting point the model refines, so asking "
            "questions still works with the AI switched off entirely.",
            accent=GOLD, fill=GOLD_T, size=9.2, bold_lead="WORKS WITH NO AI   ")


# ===================================================== 11 - ANALYST
def analyst(c):
    y = page_header(c, "Chapter 9", "The Analyst That Digs Deeper",
                    "Asking a question gets you one answer. The analyst keeps pulling the "
                    "thread until it reaches a cause.", kcolor=BLUE)

    y = para(c, MARGIN, y,
             "Ask why did revenue drop in March? and no single query answers it. A real "
             "analyst would split revenue by region, find the worst one, then look at how it "
             "moved over time. The analyst agent does the same: it picks a tool, reads what "
             "came back, and chooses the next step from what it just learned.",
             F, 9.8, BODY, CONTENT_W, leading=14.6)
    y -= 20

    stages = [("Question", "entry"), ("Pick a tool", "accentL"), ("Compute", "endpoint"),
              ("Read it", "accentL"), ("Answer", "entry")]
    bw = (CONTENT_W - 4 * 12) / 5
    for i, (t, k) in enumerate(stages):
        bx = MARGIN + i * (bw + 12)
        dbox(c, bx, y - 34, bw, 34, t, None, kind=k, accent=BLUE, tsize=8.8, center=True)
        if i < 4:
            arrow_h(c, bx + bw + 1, bx + bw + 11, y - 17, color=FAINT)
    text(c, MARGIN, y - 50, "the middle three repeat, up to a fixed budget of steps",
         F, 7.6, BLUE_D)
    y -= 66

    section_label(c, MARGIN, y, "The six tools it may use", color=NAVY)
    y -= 18
    y = compare(c, MARGIN, y, CONTENT_W,
                ["Tool", "In plain words"],
                [["aggregate_by_dimension", "Total something, broken down by a category"],
                 ["trend_over_time", "Follow something across time"],
                 ["metric", "One number, under the filters that are on"],
                 ["distribution", "How spread out a column is"],
                 ["relationship", "Whether two measures move together"],
                 ["list_values", "What values a category actually contains"]],
                label_w=150)

    y -= 20
    callout(c, MARGIN, y, CONTENT_W,
            "It cannot write SQL and it cannot produce a number. It fills in typed parameters, "
            "Python runs the query, and the finished answer arrives with the full trail of "
            "steps attached so you can check how it got there.",
            accent=BLUE, fill=PALE, size=9.2, bold_lead="THE GUARDRAIL   ")


# ===================================================== 12 - POWER BI
def powerbi(c):
    y = page_header(c, "Chapter 10", "Taking It to Power BI",
                    "The analysis should not be trapped in one website. AutoBI writes the model "
                    "out in the real project format each BI tool uses.", kcolor=BLUE)

    steps = [("1", "Download", "A .zip, because a Power BI project is a folder of files"),
             ("2", "Extract", "Right-click → Extract All. Not from inside the zip viewer"),
             ("3", "Open", "Double-click the .pbip in the folder you extracted"),
             ("4", "Refresh", "Home → Refresh, once. The schema and rows load")]
    bw = (CONTENT_W - 3 * 12) / 4
    for i, (n, t, s) in enumerate(steps):
        bx = MARGIN + i * (bw + 12)
        dbox(c, bx, y - 54, bw, 54, f"{n}. {t}", s, kind="accentL", accent=BLUE,
             tsize=9.4, ssize=6.8)
        if i < 3:
            arrow_h(c, bx + bw + 1, bx + bw + 11, y - 27, color=FAINT)
    y -= 72

    y = callout(c, MARGIN, y, CONTENT_W,
                "A .pbip stores the model definition, not a copy of the data, so the first "
                "open always needs that one Refresh. Nothing else needs setting up: the rows "
                "travel inside the model, so there is no file path to repair.",
                accent=GOLD, fill=GOLD_T, size=9.2, bold_lead="WHY THE REFRESH   ")

    y -= 24
    section_label(c, MARGIN, y, "What you get", color=NAVY)
    y -= 18
    y = bullets(c, MARGIN, y, [
        "A three-page report: the dashboard, a breakdowns page, and the records table",
        "Your KPIs as real DAX measures, so they recalculate under Power BI's own filters",
        "Every column correctly typed, so dates behave as dates and totals actually total",
        "The same model also exports as a Tableau data source and a Looker view",
    ], CONTENT_W, size=9.2, marker=BLUE, gap=5)

    y -= 16
    callout(c, MARGIN, y, CONTENT_W,
            "No .pbix file is produced. That format is an undocumented binary, and a fabricated "
            "one simply would not open — so the export uses .pbip, which is the documented "
            "format Microsoft actually publishes.",
            accent=BLUE, fill=PALE, size=9.2, bold_lead="AN HONEST LIMIT   ")


# ===================================================== 13 - WHAT WENT WRONG
def went_wrong(c):
    y = page_header(c, "Chapter 11", "What Went Wrong — and What Fixed It",
                    "The most useful page in this guide. Five real failures, what each one "
                    "actually was, and what it changed.", kcolor=BLUE)

    rows = [
        ["A total of 18 million years",
         "A release-year column is numeric, so it was treated as something to add up.",
         "Year and identifier columns can no longer be summed anywhere."],
        ["A table with headings and no rows",
         "The Power BI export opened, showed every column name, and zero rows. No error.",
         "The CSV begins with a byte-order mark; pinning the encoding folded it into the "
         "first column name. Removing the pinned encoding fixed it."],
        ["Numbers that would not add up",
         "Data loaded, but the measures returned nothing useful.",
         "Every column arrived as text while the model declared real types. The export now "
         "casts each column to its declared type."],
        ["One visual saying only Error",
         "A single chart failed while its neighbours on the same page worked.",
         "A Top-N clause Power BI rejects inside a report query. Removed; sorting kept."],
        ["A database that kept falling asleep",
         "The free database auto-paused after a week idle, breaking every upload.",
         "A daily job now pings the database directly instead of going through the backend, "
         "which had three separate ways to fail silently."],
    ]
    for title, prob, fix in rows:
        plines = wrap(prob, F, 8.6, CONTENT_W - 30)
        flines = wrap("Fixed by: " + fix, F, 8.6, CONTENT_W - 30)
        h = 26 + (len(plines) + len(flines)) * 11.6 + 6
        rrect(c, MARGIN, y - h, CONTENT_W, h, r=8, fill=WHITE, stroke=HAIR, lw=1)
        c.setFillColor(GOLD)
        c.roundRect(MARGIN, y - h, 3.4, h, 1.7, stroke=0, fill=1)
        text(c, MARGIN + 14, y - 18, title, FB, 10, NAVY)
        yy = y - 32
        for ln in plines:
            text(c, MARGIN + 14, yy, ln, F, 8.6, BODY)
            yy -= 11.6
        yy -= 4
        for ln in flines:
            text(c, MARGIN + 14, yy, ln, F, 8.6, GREEN)
            yy -= 11.6
        y -= h + 10

    y += 2
    callout(c, MARGIN, y, CONTENT_W,
            "Four of those five produced no error at all — just a wrong or empty result that "
            "looked plausible. Each now has a test asserting the exact trap, because a bug that "
            "stays quiet is one you will ship twice.",
            accent=BLUE, fill=PALE, size=8.8, bold_lead="THE LESSON   ")


# ===================================================== 14 - ONLINE FREE
def online_free(c):
    y = page_header(c, "Chapter 12", "Getting It Online for Free",
                    "The rule was strict: live on the internet for zero pounds, no card. That "
                    "turned into its own engineering problem.", kcolor=BLUE)

    y = compare(c, MARGIN, y, CONTENT_W,
                ["The problem", "What I did about it"],
                [["Needed somewhere to run Python",
                  "Render's free tier, deploying straight from the repository"],
                 ["Needed somewhere to keep files",
                  "Supabase: free Postgres for metadata, object storage for the data"],
                 ["Free dynos fall asleep",
                  "Accepted it, and made the first request wake the service cleanly"],
                 ["The free database auto-pauses",
                  "A scheduled job pings it daily so the inactivity timer never runs out"],
                 ["Secrets must not leak",
                  "Keys live only in the host's environment; none reaches the browser"]],
                label_w=190)

    y -= 22
    callout(c, MARGIN, y, CONTENT_W,
            "The keep-alive is a mitigation, not a guarantee. Scheduled jobs can be delayed, "
            "and a long enough outage would still let the timer expire. The only way to truly "
            "never pause is a paid plan — worth saying plainly rather than claiming it is "
            "solved forever.",
            accent=GOLD, fill=GOLD_T, size=9, bold_lead="BEING HONEST ABOUT IT   ")

    y -= 26
    section_label(c, MARGIN, y, "What that cost in effort", color=NAVY)
    y -= 18
    y = bullets(c, MARGIN, y, [
        "The first keep-alive went through the backend, and had three ways to fail silently — "
        "including one where it reported success while touching nothing at all",
        "Pointing it straight at the database removed every one of them",
        "A file-path bug in storage only appeared once real uploads were running remotely",
    ], CONTENT_W, size=9.2, marker=BLUE, gap=5)

    y -= 18
    stat_tiles(c, y, [("$0", "monthly bill"), ("2", "free services"), ("1", "daily keep-alive")],
               h=68)


# ===================================================== 15 - SCOREBOARD
def scoreboard(c):
    y = page_header(c, "Chapter 13", "How I Know It Works",
                    "What has actually been measured, what has not, and how to tell the "
                    "difference.", kcolor=BLUE)

    y = stat_tiles(c, y, [("308", "automated tests"), ("16", "test files"),
                          ("9", "export formats"), ("0", "known open bugs")], h=72)

    y -= 26
    section_label(c, MARGIN, y, "What the tests actually cover", color=NAVY)
    y -= 18
    y = bullets(c, MARGIN, y, [
        "Parsing, profiling and cleaning, including deliberately malformed files",
        "The query layer — including attempts at SQL injection through column names",
        "KPI calculation, chart validation and dashboard-specification validation",
        "The AI path: invalid JSON, repair, retry, and the no-AI fallback",
        "The analyst agent's tools and its orchestration loop",
        "The BI exporters, asserting the traps that fail silently inside Power BI",
    ], CONTENT_W, size=9.2, marker=BLUE, gap=4)

    y -= 18
    y = callout(c, MARGIN, y, CONTENT_W,
                "The analyst has an evaluation harness whose gold answers are recomputed from "
                "the data at scoring time, so the benchmark cannot drift. It needs an API key "
                "to run, and I have not published an accuracy figure — so this guide does not "
                "quote one. Claiming a number I have not measured would undermine every number "
                "that is real.",
                accent=GOLD, fill=GOLD_T, size=9, bold_lead="WHAT IS NOT MEASURED   ")

    y -= 24
    cards_row(c, MARGIN, y, CONTENT_W, [
        ("Edge cases", "Empty columns, no dates, three-row files, all-text files.", BLUE),
        ("Silent failures", "Tests assert the bugs that produce no error at all.", BLUE_D),
        ("Still to do", "Published eval accuracy, and load testing at scale.", GOLD),
    ], h=64)


# ===================================================== 16 - TOOLBOX
def toolbox(c):
    y = page_header(c, "Chapter 14", "The Toolbox",
                    "Every tool in the project and the reason it was chosen over the "
                    "alternatives.", kcolor=BLUE)
    y = compare(c, MARGIN, y, CONTENT_W,
                ["Job", "Tool", "Why this one"],
                [["Backend", "FastAPI", "Async, and validates every request against a schema"],
                 ["Data wrangling", "pandas", "The standard for reshaping tabular data"],
                 ["Querying", "DuckDB", "Real SQL over local files, with no server to run"],
                 ["Statistics", "SciPy", "Significance testing done properly"],
                 ["Contracts", "Pydantic", "One typed definition the whole system shares"],
                 ["Frontend", "Next.js 16", "App Router and server components"],
                 ["Charts", "Recharts", "Composable React charts that theme cleanly"],
                 ["Documents", "reportlab", "Full control of the page — this guide is built with it"],
                 ["Storage", "Supabase", "Free Postgres and object storage behind a REST API"],
                 ["Hosting", "Render", "Free containers, deployed from the repository"]],
                label_w=92)

    y -= 22
    callout(c, MARGIN, y, CONTENT_W,
            "DuckDB is the one worth knowing. It runs proper SQL directly over a file with "
            "nothing to install, which is the only reason the analysis feels instant on free "
            "hosting with no database server anywhere.",
            accent=BLUE, fill=PALE, size=9.2, bold_lead="THE QUIET HERO   ")

    y -= 26
    section_label(c, MARGIN, y, "And what is deliberately absent", color=NAVY)
    y -= 18
    bullets(c, MARGIN, y, [
        "No vector database — this is structured data; SQL is the right tool",
        "No model fine-tuning — the model never needs to know your schema",
        "No charting AI — chart choice is a rule set, so it is testable and explainable",
    ], CONTENT_W, size=9.2, marker=GOLD, gap=5)


# ===================================================== 17 - ONE PAGE
def one_page(c):
    y = page_header(c, "Chapter 15", "AutoBI on One Page",
                    "If you remember nothing else from this guide, remember this page.",
                    kcolor=BLUE)

    rrect(c, MARGIN, y - 58, CONTENT_W, 58, r=9, fill=NAVY)
    text(c, PAGE_W / 2, y - 26, "Any CSV in. A dashboard you can defend out.",
         FB, 15, WHITE, align="c")
    text(c, PAGE_W / 2, y - 44, "Computed by Python. Narrated, optionally, by AI.",
         F, 9.4, HexColor("#A9C3DE"), align="c")
    y -= 78

    y = compare(c, MARGIN, y, CONTENT_W,
                ["Question", "The short answer"],
                [["What is it?", "A site that turns a spreadsheet into an interactive dashboard"],
                 ["Who is it for?", "Anyone with tabular data and no time to build a dashboard"],
                 ["What makes it different?", "Every figure is computed; the AI never produces one"],
                 ["Does it need AI?", "No. Without a key you lose the prose, not the numbers"],
                 ["Is the AI real?", "Yes — a tool-calling agent that investigates in a loop"],
                 ["Can I take it with me?", "Power BI, Tableau, Looker, Excel, PDF and PNG"],
                 ["How is it tested?", "308 automated tests across 16 files"],
                 ["What does it cost?", "Nothing. It runs entirely on free tiers"]],
                label_w=150)

    y -= 24
    y = cards_row(c, MARGIN, y, CONTENT_W, [
        ("The rule", "Numbers are computed, never generated.", BLUE),
        ("The method", "Profile, clean, analyse, validate, then render.", BLUE_D),
        ("The promise", "If it cannot prove a number, it does not print it.", GOLD),
    ], h=64)

    y -= 24
    callout(c, MARGIN, y, CONTENT_W,
            "Thanks for reading. The code, the tests and the documents that describe them all "
            "live in the same repository — nothing in this guide is claimed anywhere it "
            "cannot also be checked.",
            accent=BLUE, fill=PALE, size=9.2)


PAGES = [
    (cover, None),
    (contents, "Contents"),
    (big_idea, "The Idea"),
    (the_point, "The Idea"),
    (ideas, "The Idea"),
    (words, "Reference"),
    (journey, "How It Works"),
    (parts, "How It Works"),
    (dashboard, "The Product"),
    (asking, "The Product"),
    (analyst, "The Product"),
    (powerbi, "The Product"),
    (went_wrong, "The Build"),
    (online_free, "The Build"),
    (scoreboard, "Evidence"),
    (toolbox, "Reference"),
    (one_page, "Summary"),
]


def main():
    theme()
    rp.TOTAL_PAGES = len(PAGES)
    rp.TAG = TAGLINE
    c = rl_canvas.Canvas(OUT, pagesize=(PAGE_W, PAGE_H))
    c.setTitle("AutoBI - Explained Simply")
    c.setAuthor("Vinith Bonila")
    c.setSubject("A beginner-friendly guide to AutoBI")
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
