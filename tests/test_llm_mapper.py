"""Testes do roteamento entre Gemini e fallback."""

from app.llm_mapper import map_with_fallback
from app.inspector import DEFAULT_DB_PATH, inspect_legacy_database


def test_mapper_uses_deterministic_fallback_without_api_key(monkeypatch) -> None:
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    inspection = inspect_legacy_database(DEFAULT_DB_PATH)

    report = map_with_fallback(inspection)

    assert report.mapper_used == "deterministic_fallback"
    assert len(report.mappings) == 22
