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
