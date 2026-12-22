"""API FastAPI do agente de integracao legada."""

from __future__ import annotations

import os

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException

from app.llm_mapper import generate_integration_report
from app.schemas import IntegrationReport


load_dotenv()

app = FastAPI(
    title="FDE Legacy Integration Agent",
    version="1.0.0",
    description="Inspecao, mapeamento e onboarding de sistemas legados.",
)


def gemini_is_configured() -> bool:
    """Indica se uma chave Gemini esta configurada no ambiente."""
    return bool(os.getenv("GEMINI_API_KEY", "").strip())


@app.get("/health")
def health() -> dict[str, str]:
    """Retorna o estado da API e do motor de mapeamento."""
    mapper_mode = "gemini" if gemini_is_configured() else "fallback_offline"
    return {
        "status": "ok",
        "mapper_mode": mapper_mode,
        "gemini_status": "active" if gemini_is_configured() else "inactive",
    }


@app.get("/mcp/tools")
def mcp_tools() -> dict[str, object]:
    """Exibe as ferramentas disponiveis no formato de manifesto MCP."""
    return {
        "protocol": "mcp",
        "server": "fde-legacy-integration-agent",
        "tools": [
            {
                "name": "inspect_legacy_database",
                "description": (
                    "Inspeciona tabelas, colunas, tipos, chaves e ate tres "
                    "amostras de dados do banco SQLite legado."
                ),
                "inputSchema": {
                    "type": "object",
                    "properties": {},
                    "additionalProperties": False,
                },
                "outputSchema": {
                    "type": "object",
                    "description": "Estrutura LegacyDatabaseInspection.",
                },
            },
            {
                "name": "analyze_legacy_database",
                "description": (
                    "Inspeciona o banco legado e gera mapeamentos modernos "
                    "com Gemini ou fallback deterministico."
                ),
                "inputSchema": {
                    "type": "object",
                    "properties": {},
                    "additionalProperties": False,
                },
                "outputSchema": {
                    "type": "object",
                    "description": "Relatorio IntegrationReport.",
                },
            },
        ],
    }


@app.post("/analyze-legacy-db", response_model=IntegrationReport)
def analyze_legacy_db() -> IntegrationReport:
    """Gera o relatorio completo de onboarding do banco legado."""
    try:
        return generate_integration_report()
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Falha ao analisar o banco legado: {type(exc).__name__}",
        ) from exc
