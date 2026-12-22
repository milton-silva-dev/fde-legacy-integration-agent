"""Testes dos endpoints HTTP do agente."""

from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_health_endpoint_without_gemini_key(monkeypatch) -> None:
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)

    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "ok"
    assert response.json()["mapper_mode"] == "fallback_offline"
    assert response.json()["gemini_status"] == "inactive"


def test_mcp_tools_endpoint_returns_manifest() -> None:
    response = client.get("/mcp/tools")

    assert response.status_code == 200
    body = response.json()
    assert body["protocol"] == "mcp"
    assert body["server"] == "fde-legacy-integration-agent"
    assert {tool["name"] for tool in body["tools"]} == {
        "inspect_legacy_database",
        "analyze_legacy_database",
    }


def test_analyze_legacy_db_endpoint(monkeypatch) -> None:
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)

    response = client.post("/analyze-legacy-db")

    assert response.status_code == 200
    body = response.json()
    assert body["mapper_used"] == "deterministic_fallback"
    assert len(body["mappings"]) == 22
    assert body["summary"]
