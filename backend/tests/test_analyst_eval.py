"""Phase 4 — the evaluation harness, offline.

Proves the gold recomputation, the tolerant number matching, the answer
comparator and the metric aggregation — all without a model or a network, using a
scripted `run_fn`. The live accuracy run (`python -m evals.analyst.run`) needs a
real key and is not exercised here.
"""

from __future__ import annotations

import pandas as pd
import pytest

from app.agent.schemas import AgentAnswer, AgentStep
from app.analysis.query import DatasetQuery
from app.config import Settings
from app.profiling.profiler import profile_dataset
from evals.analyst.harness import (
    check_answer,
    evaluate,
    extract_numbers,
    number_present,
    recompute_metric,
    recompute_top,
    summarize,
)


@pytest.fixture(scope="module")
def dataset():
    df = pd.DataFrame({
        "region": ["EMEA", "APAC", "EMEA", "AMER"],
        "sales": [100.0, 40.0, 70.0, 20.0],
    })
    profile = profile_dataset(df, dataset_id="t", name="s.csv", settings=Settings(ai_provider="none"))
    query = DatasetQuery(df)
    yield profile, query
    query.close()


def test_extract_numbers_handles_currency_commas_suffixes():
    nums = extract_numbers("Total was $1,234.50, about 1.2M, and 5 items (3.5%).")
    assert 1234.5 in nums
    assert 1_200_000.0 in nums
    assert 5.0 in nums


def test_number_present_is_tolerant_but_not_loose():
    assert number_present([1_200_000.0], 1_234_567.0)   # compact rounding within 5%
    assert number_present([355.0], 355.0)
    assert not number_present([900.0], 1_234_567.0)


def test_recompute_gold_from_data(dataset):
    profile, query = dataset
    assert recompute_metric({"measure": "sales", "aggregation": "sum"}, query, profile) == pytest.approx(230.0)
    assert recompute_top({"dimension": "region", "measure": "sales", "aggregation": "sum"}, query, profile) == "EMEA"


def test_check_answer_pass_and_fail(dataset):
    profile, query = dataset
    expect = {
        "metric": {"measure": "sales", "aggregation": "sum"},
        "top": {"dimension": "region", "measure": "sales", "aggregation": "sum"},
    }
    good = AgentAnswer(question="q", answer="Total sales are about $230 and EMEA leads by far.")
    ok, detail = check_answer(good, expect, query, profile)
    assert ok, detail

    wrong_number = AgentAnswer(question="q", answer="Total sales are $999 and EMEA leads.")
    assert not check_answer(wrong_number, expect, query, profile)[0]

    wrong_label = AgentAnswer(question="q", answer="Total sales are $230 and APAC leads.")
    assert not check_answer(wrong_label, expect, query, profile)[0]


def test_evaluate_and_summarize(dataset):
    profile, query = dataset
    items = [
        {"id": "a", "dataset": "s.csv", "question": "total?", "tags": ["aggregate"],
         "expect": {"metric": {"measure": "sales", "aggregation": "sum"}}},
        {"id": "b", "dataset": "s.csv", "question": "top?", "tags": ["ranking"],
         "expect": {"top": {"dimension": "region", "measure": "sales", "aggregation": "sum"}}},
    ]
    answers = {
        "total?": AgentAnswer(question="total?", answer="About 230 in total.", steps_taken=1),
        "top?": AgentAnswer(
            question="top?", answer="APAC leads.",  # wrong (gold is EMEA)
            steps=[AgentStep(tool="metric", ok=False, error="boom")],
            steps_taken=1, warning="Reached the analysis step budget.",
        ),
    }
    results = evaluate(items, {"s.csv": (profile, query)}, lambda q, p, qq: answers[q])
    summary = summarize(results)

    assert summary.n == 2
    assert summary.accuracy == pytest.approx(0.5)        # a right, b wrong
    assert summary.invalid_call_rate == pytest.approx(0.5)  # 1 bad of 2 total steps
    assert summary.finished_rate == pytest.approx(0.5)   # a clean, b hit budget
    assert summary.by_tag["aggregate"] == pytest.approx(1.0)
    assert summary.by_tag["ranking"] == pytest.approx(0.0)


def test_questions_file_is_valid():
    import json
    from pathlib import Path

    path = Path(__file__).resolve().parents[1] / "evals" / "analyst" / "questions.jsonl"
    items = [json.loads(line) for line in path.read_text("utf-8").splitlines() if line.strip()]
    assert len(items) >= 10
    for it in items:
        assert {"id", "dataset", "question", "expect"} <= it.keys()
        assert it["expect"].get("metric") or it["expect"].get("top") or it["expect"].get("text")
