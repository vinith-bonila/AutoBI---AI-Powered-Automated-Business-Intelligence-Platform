"""Phase 3 — the /analyst endpoint, end to end through the real app.

AI is disabled in tests, so the agent takes its deterministic fallback path; this
verifies the route wiring, validation and response shape without any API key.
"""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from conftest import SAMPLES_DIR


@pytest.fixture(scope="module")
def client(tmp_path_factory):
    import app.api.deps as deps
    from app.config import Settings, get_settings

    storage_dir = tmp_path_factory.mktemp("analyst-storage")
    overrides = Settings(storage_dir=storage_dir, ai_provider="none", ai_api_key="")

    get_settings.cache_clear()
    for factory in (deps.get_storage, deps.get_tracker, deps.get_ai_service, deps.get_cache):
        factory.cache_clear()

    from app.main import create_app

    application = create_app()
    application.dependency_overrides[get_settings] = lambda: overrides
    from app.services.storage import LocalStorage

    storage = LocalStorage(overrides)
    deps.get_storage.cache_clear()
    application.dependency_overrides[deps.get_storage] = lambda: storage

    with TestClient(application) as test_client:
        yield test_client

    get_settings.cache_clear()


@pytest.fixture(scope="module")
def sales(client):
    name = "ecommerce_sales.csv"
    with (SAMPLES_DIR / name).open("rb") as handle:
        response = client.post("/api/datasets", files={"file": (name, handle, "text/csv")})
    assert response.status_code == 202, response.text
    dataset_id = response.json()["dataset_id"]
    status = client.get(f"/api/datasets/{dataset_id}/status").json()
    assert status["status"] == "complete", status.get("error")
    return dataset_id


class TestAnalystAPI:
    def test_answers_with_ai_disabled(self, client, sales):
        response = client.post(
            f"/api/datasets/{sales}/analyst",
            json={"question": "What is the total revenue?"},
        )
        assert response.status_code == 200, response.text
        body = response.json()
        assert body["question"] == "What is the total revenue?"
        assert body["answer"]
        assert body["ai_used"] is False
        assert body["steps_taken"] >= 1
        assert "steps" in body and isinstance(body["steps"], list)
        assert "disabled" in (body["warning"] or "").lower()

    def test_unknown_dataset_is_404(self, client):
        response = client.post(
            "/api/datasets/deadbeef/analyst", json={"question": "anything at all"}
        )
        assert response.status_code == 404

    def test_empty_question_is_422(self, client, sales):
        response = client.post(f"/api/datasets/{sales}/analyst", json={"question": "   "})
        assert response.status_code == 422

    def test_unknown_filter_column_is_400(self, client, sales):
        response = client.post(
            f"/api/datasets/{sales}/analyst",
            json={
                "question": "totals",
                "filters": [{"column": "definitely_not_a_column", "operator": "eq", "value": "x"}],
            },
        )
        assert response.status_code == 400
