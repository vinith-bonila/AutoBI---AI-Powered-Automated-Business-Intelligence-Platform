"""Design system + diagram primitives for the AutoBI Technical Project Report.

A reportlab reproduction of the reference field-guide's publication style:
white editorial A4 pages, navy ink, a violet/purple accent system, pale
lavender panels, letter-spaced uppercase section labels, boxed flow diagrams
with directional arrows, comparison tables with dark header rows, grids of
cards, and a recurring four-column engineering "lens".

Content (build_report.py) is kept separate from presentation (this module):
every page is composed from these reusable primitives.
"""
from __future__ import annotations

from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase.pdfmetrics import stringWidth

PAGE_W, PAGE_H = A4            # 595.27 x 841.89 pt
MARGIN = 46
CONTENT_W = PAGE_W - 2 * MARGIN
TOTAL_PAGES = 20
TAG = "AutoBI · Technical Project Report"

# ---- palette (from the reference) -----------------------------------------
INK     = HexColor("#101426")   # deep navy — headings
BODY     = HexColor("#59627A")  # muted blue-gray — body
MUTED    = HexColor("#6B7490")
FAINT    = HexColor("#9AA2B6")
HAIR     = HexColor("#E2E4EE")  # borders / dividers
PANEL    = HexColor("#F5F6FA")  # light neutral card
LAV      = HexColor("#F0EEFF")  # pale lavender
LAV2     = HexColor("#E7E3FD")
WHITE    = HexColor("#FFFFFF")

VIOLET   = HexColor("#5144E8")  # primary accent
PURPLE   = HexColor("#813BE8")  # secondary accent
VIOLET_D = HexColor("#3A2FB0")

GREEN    = HexColor("#2E9E6B")  # success (sparingly)
GREEN_T  = HexColor("#E4F4EC")
AMBER    = HexColor("#C77A16")  # warning / tradeoff
AMBER_T  = HexColor("#FaF0DE")
RED      = HexColor("#D1495B")  # failure
RED_T    = HexColor("#FBE9EC")

F  = "Helvetica"
FB = "Helvetica-Bold"
FO = "Helvetica-Oblique"


# ---- text ------------------------------------------------------------------
def wrap(text_s, font, size, max_w):
    words, lines, cur = text_s.split(), [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if stringWidth(trial, font, size) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def text(c, x, y, s, font=F, size=10, color=BODY, spacing=0, align="l"):
    c.setFont(font, size)
    c.setFillColor(color)
    w = stringWidth(s, font, size) + spacing * max(len(s) - 1, 0)
    if align == "c":
        x -= w / 2
    elif align == "r":
        x -= w
    if spacing:
        cx = x
        for ch in s:
            c.drawString(cx, y, ch)
            cx += stringWidth(ch, font, size) + spacing
    else:
        c.drawString(x, y, s)
    return w


def para(c, x, y, s, font=F, size=10, color=BODY, max_w=CONTENT_W, leading=None):
    leading = leading or size * 1.45
    for ln in wrap(s, font, size, max_w):
        text(c, x, y, ln, font, size, color)
        y -= leading
    return y


def kicker(c, x, y, s, color=VIOLET):
    text(c, x, y, s.upper(), FB, 8, color, spacing=2.6)


def rrect(c, x, y, w, h, r=7, fill=None, stroke=None, lw=1, dash=None):
    if fill is not None:
        c.setFillColor(fill)
    if stroke is not None:
        c.setStrokeColor(stroke)
        c.setLineWidth(lw)
        if dash:
            c.setDash(dash, 0)
    c.roundRect(x, y, w, h, r, stroke=1 if stroke is not None else 0,
                fill=1 if fill is not None else 0)
    if dash:
        c.setDash([], 0)


def hline(c, x, y, w, color=HAIR, lw=1):
    c.setStrokeColor(color)
    c.setLineWidth(lw)
    c.line(x, y, x + w, y)


def spacing_w(s, size, sp):
    return sp * max(len(s) - 1, 0)


def chip(c, x, y, label, fill=LAV, fg=VIOLET, size=7.5, padx=8, h=16):
    w = stringWidth(label.upper(), FB, size) + spacing_w(label.upper(), size, 1.4) + padx * 2
    rrect(c, x, y, w, h, r=h / 2, fill=fill)
    text(c, x + padx, y + (h - size) / 2 + 1.5, label.upper(), FB, size, fg, spacing=1.4)
    return w


# ---- arrows & connectors ---------------------------------------------------
def _head(c, x, y, direction, color, s=5):
    c.setFillColor(color)
    p = c.beginPath()
    if direction == "right":
        p.moveTo(x, y); p.lineTo(x - s, y + s * 0.6); p.lineTo(x - s, y - s * 0.6)
    elif direction == "left":
        p.moveTo(x, y); p.lineTo(x + s, y + s * 0.6); p.lineTo(x + s, y - s * 0.6)
    elif direction == "down":
        p.moveTo(x, y); p.lineTo(x - s * 0.6, y + s); p.lineTo(x + s * 0.6, y + s)
    else:  # up
        p.moveTo(x, y); p.lineTo(x - s * 0.6, y - s); p.lineTo(x + s * 0.6, y - s)
    p.close()
    c.drawPath(p, fill=1, stroke=0)


def arrow_h(c, x1, x2, y, color=FAINT, lw=1.3, dashed=False):
    c.setStrokeColor(color); c.setLineWidth(lw)
    if dashed:
        c.setDash([2.5, 2.5], 0)
    end = x2 - 5 if x2 > x1 else x2 + 5
    c.line(x1, y, end, y)
    if dashed:
        c.setDash([], 0)
    _head(c, x2, y, "right" if x2 > x1 else "left", color)


def arrow_v(c, x, y1, y2, color=FAINT, lw=1.3, dashed=False):
    c.setStrokeColor(color); c.setLineWidth(lw)
    if dashed:
        c.setDash([2.5, 2.5], 0)
    end = y2 + 5 if y2 < y1 else y2 - 5
    c.line(x, y1, x, end)
    if dashed:
        c.setDash([], 0)
    _head(c, x, y2, "down" if y2 < y1 else "up", color)


def elbow(c, x1, y1, x2, y2, color=FAINT, lw=1.3, first="h", dashed=False, end="auto"):
    """L-shaped connector from (x1,y1) to (x2,y2)."""
    c.setStrokeColor(color); c.setLineWidth(lw)
    if dashed:
        c.setDash([2.5, 2.5], 0)
    if first == "h":
        c.line(x1, y1, x2, y1)
        c.line(x2, y1, x2, y2 + (5 if y2 < y1 else -5))
        d = "down" if y2 < y1 else "up"
    else:
        c.line(x1, y1, x1, y2)
        c.line(x1, y2, x2 + (5 if x2 > x1 else -5), y2)
        d = "right" if x2 > x1 else "left"
    if dashed:
        c.setDash([], 0)
    if end != "none":
        _head(c, x2, y2, d, color)


# ---- diagram nodes ---------------------------------------------------------
_KIND = {
    #            fill     border   title      sub
    "entry":    (INK,     None,    WHITE,     HexColor("#AEB4E8")),
    "endpoint": (VIOLET,  None,    WHITE,     HexColor("#D7D3F8")),
    "process":  (WHITE,   HAIR,    INK,       MUTED),
    "accentL":  (WHITE,   HAIR,    INK,       MUTED),   # white + left accent bar
    "group":    (LAV,     LAV2,    INK,       MUTED),
    "store":    (HexColor("#EAF4EF"), HexColor("#CDE7DA"), INK, MUTED),
    "optional": (WHITE,   FAINT,   INK,       MUTED),   # dashed
}


def dbox(c, x, y, w, h, title, sub=None, kind="process", accent=VIOLET,
         tsize=9, ssize=7.2, center=False):
    fill, border, tcol, scol = _KIND.get(kind, _KIND["process"])
    dash = [2.4, 2.4] if kind == "optional" else None
    rrect(c, x, y, w, h, r=6, fill=fill, stroke=border, lw=1, dash=dash)
    if kind == "accentL":
        c.setFillColor(accent)
        c.roundRect(x, y, 3.3, h, 1.6, stroke=0, fill=1)
    tlines = wrap(title, FB, tsize, w - 14)[:2]
    if center and not sub:
        ty = y + h / 2 - tsize / 2 + 2 + (tsize + 1) * (len(tlines) - 1) / 2
        for ln in tlines:
            text(c, x + w / 2, ty, ln, FB, tsize, tcol, align="c"); ty -= tsize + 1
        return
    ty = y + h - 12
    for ln in tlines:
        text(c, x + 8, ty, ln, FB, tsize, tcol); ty -= tsize + 1.5
    if sub:
        for ln in wrap(sub, F, ssize, w - 14)[:2]:
            text(c, x + 8, ty - 1, ln, F, ssize, scol); ty -= ssize + 1.2


def group_box(c, x, y, w, h, label, color=VIOLET, fill=None):
    """Labeled container drawn behind a cluster of nodes."""
    rrect(c, x, y, w, h, r=9, fill=fill, stroke=HAIR, lw=1)
    text(c, x + 12, y + h - 15, label.upper(), FB, 7.5, color, spacing=1.8)


def legend(c, x, y, items):
    """items: list of (swatch_color, label, dashed?)."""
    cx = x
    for it in items:
        col, lab = it[0], it[1]
        dashed = it[2] if len(it) > 2 else False
        rrect(c, cx, y, 11, 9, r=2.5, fill=(WHITE if dashed else col),
              stroke=(col if dashed else None), lw=1,
              dash=([1.8, 1.8] if dashed else None))
        w = text(c, cx + 16, y + 1, lab, F, 7.6, BODY)
        cx += 16 + w + 16
    return cx


# ---- composite content blocks ---------------------------------------------
def bullets(c, x, y, items, w, size=9, leading=None, gap=4.5, color=BODY, marker=VIOLET):
    leading = leading or size * 1.36
    for it in items:
        bold = None
        if isinstance(it, tuple):
            bold, it = it
        c.setFillColor(marker)
        c.circle(x + 2, y + size / 2 - 1, 1.7, fill=1, stroke=0)
        yy = y
        if bold:
            bw = text(c, x + 10, yy, bold + "  ", FB, size, INK)
            first = wrap(it, F, size, w - 10 - bw)
            if first:
                text(c, x + 10 + bw, yy, first[0], F, size, color)
                rest = first[1:]
            else:
                rest = []
            yy -= leading
            for ln in rest:
                text(c, x + 10, yy, ln, F, size, color); yy -= leading
        else:
            for ln in wrap(it, F, size, w - 12):
                text(c, x + 10, yy, ln, F, size, color); yy -= leading
        y = yy - gap
    return y


def section_label(c, x, y, s, color=INK, size=10.5):
    text(c, x, y, s.upper(), FB, size, color, spacing=1.3)


def compare(c, x, y, w, heads, rows, label_w=None, zebra=True):
    """Table with a dark navy header row. heads: list of column titles.
    rows: list of tuples matching len(heads). First column is bold."""
    ncol = len(heads)
    label_w = label_w or w * (0.26 if ncol > 2 else 0.3)
    rest = (w - label_w) / (ncol - 1)
    xs = [x] + [x + label_w + i * rest for i in range(ncol - 1)]
    # header
    rrect(c, x, y - 18, w, 18, r=4, fill=INK)
    for i, hd in enumerate(heads):
        text(c, xs[i] + 7, y - 12.5, hd, FB, 8, WHITE, spacing=0.3)
    y -= 18
    for ri, row in enumerate(rows):
        cells = [wrap(str(row[0]), FB, 8.2, label_w - 12)] + [
            wrap(str(row[i]), F, 8, (rest if i else label_w) - 12) for i in range(1, ncol)
        ]
        rh = max(len(cc) for cc in cells) * 10.5 + 8
        if zebra and ri % 2 == 1:
            c.setFillColor(PANEL); c.rect(x, y - rh, w, rh, stroke=0, fill=1)
        for ci in range(ncol):
            yy = y - 13
            col = INK if ci == 0 else BODY
            fnt = FB if ci == 0 else F
            for ln in cells[ci]:
                text(c, xs[ci] + 7, yy, ln, fnt, 8.2 if ci == 0 else 8, col)
                yy -= 10.5
        y -= rh
        hline(c, x, y, w, HAIR, 0.6)
    return y


def cards_row(c, x, y, w, cards, h=None, gap=12):
    """cards: list of (title, body, accent). Equal-width row."""
    n = len(cards)
    cw = (w - gap * (n - 1)) / n
    h = h or 78
    for i, (t, b, col) in enumerate(cards):
        bx = x + i * (cw + gap)
        rrect(c, bx, y - h, cw, h, r=7, fill=PANEL, stroke=HAIR, lw=1)
        c.setFillColor(col); c.roundRect(bx, y - h, cw, 3, 1.5, stroke=0, fill=1)
        text(c, bx + 10, y - 18, t.upper(), FB, 8, col, spacing=0.8)
        para(c, bx + 10, y - 32, b, F, 8, BODY, cw - 20, leading=10.5)
    return y - h


def _wrap_indented(s, font, size, max_w, first_indent):
    """wrap(), but the first line is shortened by `first_indent` points.

    Needed by callout(bold_lead=...): the lead-in sits on the first line, so
    that line has less room. Wrapping everything at full width and then drawing
    the lead on top is what made the two overlap.
    """
    if first_indent <= 0:
        return wrap(s, font, size, max_w)
    words = s.split()
    cur, used = "", 0
    for used, word in enumerate(words):
        trial = (cur + " " + word).strip()
        if stringWidth(trial, font, size) <= max_w - first_indent:
            cur = trial
        else:
            break
    else:
        used = len(words)
    rest = words[used:]
    return ([cur] if cur else []) + (wrap(" ".join(rest), font, size, max_w) if rest else [])


def callout(c, x, y, w, s, accent=VIOLET, fill=LAV, size=8.6, pad=10, bold_lead=None):
    inner = w - pad * 2 - 4
    lead_w = stringWidth(bold_lead, FB, size) if bold_lead else 0
    lines = _wrap_indented(s, F, size, inner, lead_w)
    h = len(lines) * (size * 1.36) + pad * 2 - 4
    rrect(c, x, y - h, w, h, r=6, fill=fill)
    c.setFillColor(accent); c.roundRect(x, y - h, 3, h, 1.5, stroke=0, fill=1)
    yy = y - pad - size + 3
    for i, ln in enumerate(lines):
        off = 0
        if i == 0 and bold_lead:
            off = text(c, x + pad + 4, yy, bold_lead, FB, size, accent)
        text(c, x + pad + 4 + off, yy, ln, F, size, INK)
        yy -= size * 1.36
    return y - h


def lens(c, y, items, x=MARGIN, w=CONTENT_W, h=84):
    """Four-column engineering lens. items: 4 x (label, body, color)."""
    rrect(c, x, y, w, h, r=8, fill=PANEL, stroke=HAIR, lw=1)
    text(c, x + 12, y + h - 15, "ENGINEERING LENS", FB, 8, INK, spacing=2.2)
    hline(c, x + 12, y + h - 22, w - 24, HAIR, 0.8)
    cw = (w - 24) / 4
    for i, (lab, bod, col) in enumerate(items):
        cx = x + 12 + i * cw
        text(c, cx, y + h - 35, lab.upper(), FB, 7.2, col, spacing=0.9)
        yy = y + h - 46
        for ln in wrap(bod, F, 7.5, cw - 12)[:5]:
            text(c, cx, yy, ln, F, 7.5, BODY); yy -= 9.2
        if i < 3:
            c.setStrokeColor(HAIR); c.setLineWidth(0.6)
            c.line(cx + cw - 7, y + 11, cx + cw - 7, y + h - 30)
    return y


# ---- page chrome -----------------------------------------------------------
def page_header(c, kick, title, lede, kcolor=VIOLET, lede_w=CONTENT_W):
    y = PAGE_H - 56
    kicker(c, MARGIN, y, kick, kcolor)
    y -= 25
    for ln in wrap(title, FB, 22, CONTENT_W):
        text(c, MARGIN, y, ln, FB, 22, INK); y -= 25
    y -= 2
    y = para(c, MARGIN, y, lede, F, 10, MUTED, lede_w, leading=13.8)
    return y - 10


def footer(c, page_no, section):
    hline(c, MARGIN, 48, CONTENT_W, HAIR, 0.8)
    text(c, MARGIN, 36, f"{page_no:02d}", FB, 8, VIOLET)
    text(c, MARGIN + 17, 36, section.upper(), FB, 8, FAINT, spacing=1.8)
    text(c, PAGE_W - MARGIN, 36, f"{TAG}", F, 8, FAINT, align="r")
    text(c, PAGE_W - MARGIN, 24, f"{page_no} / {TOTAL_PAGES}", FB, 8, FAINT, align="r")
