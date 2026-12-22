"""Testes do inspector e do fallback deterministico."""

from app.inspector import DEFAULT_DB_PATH, deterministic_fallback, inspect_legacy_database


def test_inspector_returns_tables_columns_and_samples() -> None:
    inspection = inspect_legacy_database(DEFAULT_DB_PATH)

    assert len(inspection.tables) == 4
    for table in inspection.tables:
        assert table.columns
        assert 1 <= len(table.sample_rows) <= 3


def test_deterministic_fallback_maps_legacy_columns() -> None:
    inspection = inspect_legacy_database(DEFAULT_DB_PATH)
    report = deterministic_fallback(inspection)

    mapped_names = {
        mapping.original_name: mapping.suggested_destination
        for mapping in report.mappings
    }
    assert mapped_names["nm_cli_01"] == "customer_name"
    assert mapped_names["vl_tot_nf"] == "invoice_total"
    assert mapped_names["cod_mat_erp"] == "material_code"
    assert mapped_names["st_ord_prod"] == "production_order_status"


def test_inspector_creates_database_when_it_is_missing(tmp_path) -> None:
    db_path = tmp_path / "legacy_erp.db"

    inspection = inspect_legacy_database(db_path)

    assert db_path.is_file()
    assert len(inspection.tables) == 4
