# AutoBI — Technical Project Report (build guide)

A 20-page, publication-quality PDF describing AutoBI's architecture, implementation
and evaluation, styled after the reference field guide (white editorial A4 pages,
navy ink, a violet/purple accent system, boxed flow diagrams, comparison tables and
a recurring engineering lens).

It is generated deterministically with **reportlab** — no browser or HTML→PDF engine
is required, and the output is byte-stable across rebuilds.

## Files

| File | Role |
|------|------|
| `Project_Technical_Report.pdf` | The final deliverable (A4, 20 pages). |
| `build_report.py` | Report **content** — one function per page, plus the page list and driver. |
| `rep_primitives.py` | Reusable **design system**: palette, typography, diagram nodes/arrows/legends, tables, cards, the engineering lens, and page chrome (header/footer). |
| `REPORT_BUILD.md` | This file. |

Content (what each page says) is kept separate from presentation (how it looks), so
the report can be revised by editing `build_report.py` without touching the layout
engine in `rep_primitives.py`.

## Regenerate the PDF

From this `report/` directory, using the project's backend virtualenv (which already
has reportlab installed):

```bash
../backend/.venv/Scripts/python.exe build_report.py Project_Technical_Report.pdf
```

On macOS/Linux the interpreter path is `../backend/.venv/bin/python`. Any Python with
`reportlab` installed also works:

```bash
pip install reportlab
python build_report.py Project_Technical_Report.pdf
```

The script prints `WROTE <path> PAGES 20` on success.

## Visual QA (optional)

Pages were inspected by rendering to PNG with `pypdfium2` and reviewing the cover,
every diagram page, the densest tables and the final page for overlaps, clipping,
margins and page-fill balance. To reproduce:

```bash
pip install pypdfium2
python - <<'PY'
import pypdfium2 as pdfium
pdf = pdfium.PdfDocument("Project_Technical_Report.pdf")
for i in range(len(pdf)):
    pdf[i].render(scale=2.0).to_pil().save(f"page_{i+1:02d}.png")
print("rendered", len(pdf), "pages")
PY
```

## Editing notes

- **Diagrams** are composed from primitives in `rep_primitives.py`:
  `dbox()` (typed node — entry/endpoint/process/group/store/optional), `arrow_h/arrow_v/elbow()`
  (connectors), `group_box()` (labeled container) and `legend()`. Nodes are placed
  with explicit coordinates per diagram for precise control.
- **Tables** use `compare()` (dark navy header row, zebra striping). **Cards** use
  `cards_row()`. The four-column `lens()` is the recurring engineering-analysis strip.
- **Page chrome** is `page_header(kicker, title, lede)` at the top and
  `footer(page_no, section)` at the bottom; `SECTIONS` maps each page to its section
  label and `TOTAL_PAGES` drives the "N / 20" count.
- When adding content below a `bullets()`, `cards_row()`, `compare()` or `callout()`
  call, capture its return value (`y = ...`) — these return the new y cursor, and not
  capturing it is what causes overlap.
- The palette is defined once at the top of `rep_primitives.py` (INK / VIOLET /
  PURPLE / LAV / GREEN / AMBER / …). Change it there to re-theme the whole report.

## Accuracy

Every figure, module name, dependency version, route and the test count are taken
from the repository (see `backend/`, `frontend/package.json`, `requirements.txt`).
Where something is designed but not yet implemented (e.g. the text-to-SQL evaluation),
the report labels it as future work rather than a measured result.
