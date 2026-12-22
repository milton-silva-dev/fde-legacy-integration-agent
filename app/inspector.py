"""Inspecao deterministica do banco legado e mapeamento de fallback."""

from __future__ import annotations

import sqlite3
from pathlib import Path

from app.schemas import (
    ColumnMapping,
    IntegrationReport,
    LegacyColumn,
    LegacyDatabaseInspection,
    LegacyTable,
)

from data.seed_legacy_db import seed_database


DEFAULT_DB_PATH = Path(__file__).resolve().parent.parent / "data" / "legacy_erp.db"


def inspect_legacy_database(db_path: str | Path = DEFAULT_DB_PATH) -> LegacyDatabaseInspection:
    """Lista tabelas, colunas, tipos, restricoes e tres amostras por tabela."""
    path = Path(db_path).resolve()
    if not path.is_file():
        seed_database(path)

    tables: list[LegacyTable] = []
    with sqlite3.connect(path) as connection:
        connection.row_factory = sqlite3.Row

        table_rows = connection.execute(
            """
            SELECT name
            FROM sqlite_master
            WHERE type = 'table'
              AND name NOT LIKE 'sqlite_%'
            ORDER BY name
            """
        ).fetchall()

        for table_row in table_rows:
            table_name = str(table_row["name"])
            safe_table_name = table_name.replace('"', '""')
            foreign_keys: dict[str, str] = {}

            for foreign_key in connection.execute(
                f'PRAGMA foreign_key_list("{safe_table_name}")'
            ).fetchall():
                foreign_keys[str(foreign_key["from"])] = (
                    f"{foreign_key['table']}.{foreign_key['to']}"
                )

            columns: list[LegacyColumn] = []
            for column in connection.execute(
                f'PRAGMA table_info("{safe_table_name}")'
            ).fetchall():
                name = str(column["name"])
                declared_type = str(column["type"] or "TEXT").strip().upper()
                columns.append(
                    LegacyColumn(
                        name=name,
                        data_type=declared_type,
                        nullable=bool(column["notnull"] == 0),
                        primary_key=bool(column["pk"]),
                        foreign_key=foreign_keys.get(name),
                    )
                )

            sample_rows = [
                dict(row)
                for row in connection.execute(
                    f'SELECT * FROM "{safe_table_name}" LIMIT 3'
                ).fetchall()
            ]
            tables.append(
                LegacyTable(name=table_name, columns=columns, sample_rows=sample_rows)
            )

    return LegacyDatabaseInspection(database_path=str(path), tables=tables)


def deterministic_fallback(
    inspection: LegacyDatabaseInspection,
) -> IntegrationReport:
    """Mapeia nomes legados para um schema moderno por regras deterministicas."""
    mappings: list[ColumnMapping] = []

    exact_destinations: dict[str, str] = {
        "id_cli_01": "customer_id",
        "nm_cli_01": "customer_name",
        "cnpj_cli_01": "customer_tax_id",
        "uf_cli_01": "customer_state",
        "sts_cli_01": "customer_status",
        "id_nf_02": "invoice_id",
        "id_cli_01": "customer_id",
        "dt_emis_doc": "issue_date",
        "vl_tot_nf": "invoice_total",
        "sts_nf_02": "invoice_status",
        "cod_mat_erp": "material_code",
        "desc_mat_erp": "material_description",
        "un_med_erp": "unit_of_measure",
        "vl_custo_erp": "unit_cost",
        "grp_mat_erp": "material_group",
        "id_ord_prod": "production_order_id",
        "qt_plan_ord": "planned_quantity",
        "qt_real_ord": "produced_quantity",
        "st_ord_prod": "production_order_status",
        "dt_ini_ord": "production_start_date",
        "dt_fim_ord": "production_end_date",
    }

    for table in inspection.tables:
        for column in table.columns:
            destination = exact_destinations.get(column.name)
            alerts: list[str] = []

            if destination is None:
                normalized = (
                    column.name.lower()
                    .replace("tb_", "")
                    .replace("_erp", "")
                    .replace("_01", "")
                    .replace("_02", "")
                    .replace("_03", "")
                    .replace("_04", "")
                )
                destination = "_".join(part for part in normalized.split("_") if part)
                if not destination:
                    destination = "unmapped_field"

            if "date" in destination:
                alerts.append("Converter TEXT ISO-8601 para tipo date.")
            if "total" in destination or "cost" in destination or "quantity" in destination:
                alerts.append("Validar precisao decimal antes da carga.")
            if destination.endswith("_id"):
                alerts.append("Validar unicidade e integridade referencial.")
            if column.foreign_key:
                alerts.append(f"Preservar chave estrangeira legada: {column.foreign_key}.")
            if destination.endswith("_status"):
                alerts.append("Normalizar codigos/textos de status para enum moderno.")
            if "tax_id" in destination:
                alerts.append("Remover formatacao do documento fiscal antes da carga.")

            mappings.append(
                ColumnMapping(
                    source_table=table.name,
                    original_name=column.name,
                    suggested_destination=destination,
                    confidence_score=92 if column.name in exact_destinations else 55,
                    data_type=column.data_type,
                    conversion_alerts=alerts,
                )
            )

    return IntegrationReport(
        database_path=inspection.database_path,
        mapper_used="deterministic_fallback",
        mappings=mappings,
        summary=(
            f"Inspecionadas {len(inspection.tables)} tabelas e "
            f"{len(mappings)} colunas legadas."
        ),
        warnings=[
            "Mapeamento baseado em regras locais; revisar destinos e conversoes antes da carga.",
        ],
    )
