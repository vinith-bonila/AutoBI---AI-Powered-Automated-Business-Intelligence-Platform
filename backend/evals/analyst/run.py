"""Run the AI Data Analyst Agent evaluation against the bundled sample datasets.

Requires a configured AI provider (AI_PROVIDER + AI_API_KEY); without one it
prints a notice and exits 0 — the harness logic itself is covered by the offline
test `tests/test_analyst_eval.py`, which needs no key.

Usage (from backend/):
    python -m evals.analyst.run
    python -m evals.analyst.run --questions evals/analyst/questions.jsonl --out results.json
"""

from __future__ import annotations

import argparse
import asyncio
import json
from pathlib import Path

from app.agent.orchestrator import run_analysis
from app.agent.schemas import AgentAnswer
from app.analysis.query import DatasetQuery
from app.cleaning.cleaner import clean_dataset
from app.config import Settings
from app.profiling.profiler import profile_dataset
from app.schemas.profile import DatasetProfile
from app.utils.csvio import read_csv_bytes
from app.ai.client import AIService

from .harness import evaluate, format_report, summarize

BACKEND_ROOT = Path(__file__).resolve().parents[2]
SAMPLES_DIR = BACKEND_ROOT.parent / "data" / "samples"


def build_dataset(path: Path, settings: Settings) -> tuple[DatasetProfile, DatasetQuery]:
    """Clean and profile a CSV exactly as the pipeline does, then open a query."""
    parsed = read_csv_bytes(path.read_bytes(), max_rows=settings.max_rows_analyzed)
    raw_profile = profile_dataset(parsed.frame, dataset_id=path.stem, name=path.name, settings=settings)
    cleaning = clean_dataset(parsed.frame, raw_profile, settings=settings, extra_warnings=parsed.warnings)
    profile = profile_dataset(cleaning.frame, dataset_id=path.stem, name=path.name, settings=settings)
    return profile, DatasetQuery(cleaning.frame)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--questions", default=str(Path(__file__).with_name("questions.jsonl")))
    ap.add_argument("--samples", default=str(SAMPLES_DIR))
    ap.add_argument("--out", default="")
    args = ap.parse_args()

    settings = Settings()
    ai = AIService(settings)
    if not ai.is_enabled:
        print("AI is not configured (set AI_PROVIDER and AI_API_KEY). Skipping the live "
              "evaluation — the harness logic is covered by tests/test_analyst_eval.py.")
        return 0

    items = [json.loads(line) for line in Path(args.questions).read_text("utf-8").splitlines() if line.strip()]
    samples = Path(args.samples)

    datasets: dict[str, tuple[DatasetProfile, DatasetQuery]] = {}
    for name in sorted({it["dataset"] for it in items}):
        datasets[name] = build_dataset(samples / name, settings)

    def run_fn(question: str, profile: DatasetProfile, query: DatasetQuery) -> AgentAnswer:
        return asyncio.run(run_analysis(question, profile, query, ai=ai, settings=settings))

    results = evaluate(items, datasets, run_fn)
    summary = summarize(results)
    print(format_report(summary, results))

    if args.out:
        Path(args.out).write_text(json.dumps({
            "summary": summary.__dict__,
            "results": [r.__dict__ for r in results],
        }, indent=2), encoding="utf-8")
        print(f"\nWrote {args.out}")

    for _, query in datasets.values():
        query.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
