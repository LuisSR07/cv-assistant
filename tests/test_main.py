import runpy
from pathlib import Path

from fastapi import FastAPI
from fastapi.testclient import TestClient

from cv_assistant.main import build_app


def test_given_the_production_configuration_when_the_app_is_built_then_it_starts_and_reports_ok(monkeypatch):
    # Given: a dummy key, so no real API call can happen
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test-key")

    # When
    client = TestClient(build_app())
    response = client.get("/health")

    # Then
    assert response.status_code == 200


def test_given_the_vercel_entry_point_when_it_is_loaded_then_it_exposes_a_working_app(monkeypatch):
    # Given
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test-key")
    entry_point = Path(__file__).resolve().parents[1] / "app.py"

    # When: load app.py the way Vercel does, and take its `app` variable
    app = runpy.run_path(str(entry_point))["app"]
    response = TestClient(app).get("/health")

    # Then
    assert isinstance(app, FastAPI)
    assert response.status_code == 200
