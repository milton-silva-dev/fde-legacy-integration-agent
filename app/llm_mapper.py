"""Mapeamento inteligente com Gemini e fallback deterministico."""

from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

from app.inspector import DEFAULT_DB_PATH, deterministic_fallback, inspect_legacy_database
from app.schemas import IntegrationReport, LegacyDatabaseInspection, MappingCollection


load_dotenv()


def map_with_fallback(
    inspection: LegacyDatabaseInspection,
) -> IntegrationReport:
    """Tenta o Gemini; usa o fallback em caso de ausencia de chave ou erro."""
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key:
        return deterministic_fallback(inspection)

    try:
        from google import genai

        client = genai.Client(api_key=api_key)
        prompt = (
            "Analise o banco legado abaixo e mapeie cada coluna para um schema moderno "
            "em snake_case. Use nomes como customer_id, customer_name, invoice_total, "
            "issue_date, material_code e production_order_status quando apropriado. "
            "Atribua confidence_score de 0 a 100 e liste riscos de conversao. "
            "Nao invente tabelas ou colunas ausentes.\n\n"
            f"{inspection.model_dump_json(indent=2)}"
        )

        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt,
            config={
                "response_mime_type": "application/json",
                "response_schema": MappingCollection,
            },
        )

        parsed = getattr(response, "parsed", None)
        if isinstance(parsed, MappingCollection):
            collection = parsed
        elif getattr(response, "text", None):
            collection = MappingCollection.model_validate_json(response.text)
        else:
            raise RuntimeError("Resposta do Gemini sem JSON estruturado.")

        llm_names = {
            (mapping.source_table, mapping.original_name)
            for mapping in collection.mappings
        }
        source_names = {
            (table.name, column.name)
            for table in inspection.tables
            for column in table.columns
        }
        if llm_names != source_names:
            raise ValueError("O Gemini omitiu ou inventou colunas no mapeamento.")

        return IntegrationReport(
            database_path=inspection.database_path,
            mapper_used="gemini-2.5-flash",
            mappings=collection.mappings,
            summary=(
                f"Gemini inspecionou {len(inspection.tables)} tabelas e sugeriu "
                f"{len(collection.mappings)} mapeamentos."
            ),
            warnings=[
                "Validar os mapeamentos sugeridos pela IA antes da carga em producao.",
            ],
        )
    except Exception as exc:
        fallback = deterministic_fallback(inspection)
        fallback.warnings.append(
            f"Fallback deterministico ativado apos erro da API: "
            f"{type(exc).__name__}: {exc}"
        )
        return fallback


def generate_integration_report(
    db_path: str | Path = DEFAULT_DB_PATH,
) -> IntegrationReport:
    """Inspeciona o banco e gera o relatorio de integracao."""
    inspection = inspect_legacy_database(db_path)
    return map_with_fallback(inspection)
