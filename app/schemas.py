"""Modelos Pydantic usados pelo agente de integracao legada."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class LegacyColumn(BaseModel):
    """Descricao de uma coluna encontrada no banco legado."""

    model_config = ConfigDict(extra="forbid")

    name: str
    data_type: str
    nullable: bool
    primary_key: bool = False
    foreign_key: str | None = None


class LegacyTable(BaseModel):
    """Tabela legada e suas amostras de dados."""

    model_config = ConfigDict(extra="forbid")

    name: str
    columns: list[LegacyColumn]
    sample_rows: list[dict[str, Any]]


class LegacyDatabaseInspection(BaseModel):
    """Resultado completo da inspeção de um banco SQLite legado."""

    model_config = ConfigDict(extra="forbid")

    database_path: str
    tables: list[LegacyTable]


class ColumnMapping(BaseModel):
    """Mapeamento sugerido para uma coluna legada."""

    model_config = ConfigDict(extra="forbid")

    source_table: str
    original_name: str
    suggested_destination: str
    confidence_score: int = Field(ge=0, le=100)
    data_type: str
    conversion_alerts: list[str] = Field(default_factory=list)


class MappingCollection(BaseModel):
    """Colecao estruturada de mapeamentos usada pelo Gemini."""

    model_config = ConfigDict(extra="forbid")

    mappings: list[ColumnMapping]


class IntegrationReport(BaseModel):
    """Relatorio final de integracao gerado pelo agente."""

    model_config = ConfigDict(extra="forbid")

    database_path: str
    mapper_used: str
    mappings: list[ColumnMapping]
    summary: str
    warnings: list[str] = Field(default_factory=list)
