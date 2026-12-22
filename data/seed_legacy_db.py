"""Cria e popula o banco SQLite que simula um ERP industrial e comercial legado."""

from __future__ import annotations

import sqlite3
from pathlib import Path


DB_PATH = Path(__file__).resolve().parent / "legacy_erp.db"


SCHEMA_SQL = """
PRAGMA foreign_keys = ON;

CREATE TABLE tb_cli_01 (
    id_cli_01 INTEGER PRIMARY KEY,
    nm_cli_01 TEXT NOT NULL,
    cnpj_cli_01 TEXT NOT NULL UNIQUE,
    uf_cli_01 TEXT NOT NULL,
    sts_cli_01 TEXT NOT NULL
);

CREATE TABLE tb_nf_02 (
    id_nf_02 INTEGER PRIMARY KEY,
    id_cli_01 INTEGER NOT NULL,
    dt_emis_doc TEXT NOT NULL,
    vl_tot_nf REAL NOT NULL,
    sts_nf_02 TEXT NOT NULL,
    FOREIGN KEY (id_cli_01) REFERENCES tb_cli_01 (id_cli_01)
);

CREATE TABLE tb_mat_03 (
    cod_mat_erp TEXT PRIMARY KEY,
    desc_mat_erp TEXT NOT NULL,
    un_med_erp TEXT NOT NULL,
    vl_custo_erp REAL NOT NULL,
    grp_mat_erp TEXT NOT NULL
);

CREATE TABLE tb_ord_prod_04 (
    id_ord_prod INTEGER PRIMARY KEY,
    cod_mat_erp TEXT NOT NULL,
    qt_plan_ord REAL NOT NULL,
    qt_real_ord REAL NOT NULL,
    st_ord_prod TEXT NOT NULL,
    dt_ini_ord TEXT NOT NULL,
    dt_fim_ord TEXT,
    FOREIGN KEY (cod_mat_erp) REFERENCES tb_mat_03 (cod_mat_erp)
);
"""


CLIENTES = [
    ("Metalurgica Atlas", "12.345.678/0001-90", "SP", "ATIVO"),
    ("Industria Horizonte", "23.456.789/0001-81", "MG", "ATIVO"),
    ("Comercial Polar", "34.567.890/0001-72", "RS", "ATIVO"),
    ("Aco & Ferro Ltda", "45.678.901/0001-63", "PR", "ATIVO"),
    ("Transporte Vale Verde", "56.789.012/0001-54", "GO", "ATIVO"),
    ("Autopecas Norte Sul", "67.890.123/0001-45", "BA", "ATIVO"),
    ("Construtora Padrao", "78.901.234/0001-36", "RJ", "ATIVO"),
    ("Usinagem Bom Jesus", "89.012.345/0001-27", "SP", "ATIVO"),
    ("Fabrica Delta", "90.123.456/0001-18", "SC", "INATIVO"),
    ("Distribuidora Litoranea", "01.234.567/0001-09", "ES", "ATIVO"),
    ("Ceramica Santa Rita", "11.222.333/0001-44", "PE", "ATIVO"),
    ("Mecanica Central", "22.333.444/0001-55", "MT", "ATIVO"),
    ("Petrovale Produtos", "33.444.555/0001-66", "RN", "ATIVO"),
    ("Agropecuaria Serra", "44.555.666/0001-77", "MS", "ATIVO"),
    ("Logistica Brasil 24", "55.666.777/0001-88", "DF", "ATIVO"),
    ("Fundicao Aurora", "66.777.888/0001-99", "MG", "ATIVO"),
    ("Embalagens Concordia", "77.888.999/0001-00", "SP", "ATIVO"),
    ("Sistemas Hidraulicos Beta", "88.999.000/0001-11", "SC", "ATIVO"),
    ("Energia Industrial Sul", "99.000.111/0001-22", "RS", "INATIVO"),
    ("Coflora Comercio", "10.111.222/0001-33", "CE", "ATIVO"),
]


NOTAS_FISCAL = [
    (1, "2025-01-08", 18450.90, "FATURADA"),
    (2, "2025-01-15", 9630.40, "PAGA"),
    (3, "2025-02-03", 27120.75, "FATURADA"),
    (4, "2025-02-19", 4428.20, "CANCELADA"),
    (5, "2025-03-07", 35890.00, "PAGA"),
    (6, "2025-03-22", 12875.55, "FATURADA"),
    (7, "2025-04-11", 67540.30, "PAGA"),
    (8, "2025-04-28", 20318.10, "FATURADA"),
    (10, "2025-05-06", 7450.00, "PAGA"),
    (11, "2025-05-20", 51300.45, "FATURADA"),
    (12, "2025-06-04", 8890.25, "PAGA"),
    (13, "2025-06-17", 13422.80, "FATURADA"),
    (14, "2025-07-02", 23560.90, "PAGA"),
    (15, "2025-07-18", 17980.35, "FATURADA"),
    (16, "2025-08-05", 41230.60, "PAGA"),
    (17, "2025-08-21", 15840.15, "FATURADA"),
    (18, "2025-09-09", 32990.75, "PAGA"),
    (19, "2025-09-24", 2210.40, "CANCELADA"),
    (20, "2025-10-10", 78945.20, "FATURADA"),
    (9, "2025-10-27", 9876.50, "PAGA"),
]


MATERIAIS = [
    ("MAT-1001", "Chapa de aco carbono 3 mm", "KG", 18.75, "MATERIA_PRIMA"),
    ("MAT-1002", "Perfil U 100 mm", "BAR", 214.30, "MATERIA_PRIMA"),
    ("MAT-1003", "Tubo inox 1 1/2 pol", "MT", 89.90, "MATERIA_PRIMA"),
    ("MAT-1004", "Parafuso sextavado M12", "PC", 2.15, "FIXADORES"),
    ("MAT-1005", "Porca flangeada M12", "PC", 1.75, "FIXADORES"),
    ("MAT-1006", "Correia trapezoidal B42", "PC", 47.80, "COMPONENTES"),
    ("MAT-1007", "Rolamento 6205 ZZ", "PC", 39.20, "COMPONENTES"),
    ("MAT-1008", "Pintura epoxi cinza", "LT", 62.40, "ACABAMENTO"),
    ("MAT-1009", "Solda MIG arame 1.2 mm", "KG", 31.15, "INSUMOS"),
    ("MAT-1010", "Oleo hidraulico ISO 68", "LT", 24.60, "INSUMOS"),
    ("MAT-1011", "Motor eletrico 5 CV", "UN", 2450.00, "COMPONENTES"),
    ("MAT-1012", "Valvula direcional 4 vias", "UN", 860.75, "COMPONENTES"),
    ("MAT-1013", "Mangueira trancada 1/2 pol", "MT", 28.40, "MATERIA_PRIMA"),
    ("MAT-1014", "Conector rapido pneumatico", "PC", 16.90, "COMPONENTES"),
    ("MAT-1015", "Painel de controle IP65", "UN", 1890.00, "ELETRICO"),
    ("MAT-1016", "Disjuntor tripolar 32 A", "PC", 132.50, "ELETRICO"),
    ("MAT-1017", "Fita de marcacao industrial", "RL", 55.30, "INSUMOS"),
    ("MAT-1018", "Engrenagem helicoidal 40 dentes", "UN", 690.00, "COMPONENTES"),
    ("MAT-1019", "Eixo temperado 45 mm", "KG", 21.80, "MATERIA_PRIMA"),
    ("MAT-1020", "Vedacao de borracha EPDM", "MT", 18.25, "INSUMOS"),
]


ORDENS_PRODUCAO = [
    (1, "MAT-1001", 800.0, 780.0, "CONCLUIDA", "2025-01-03", "2025-01-07"),
    (2, "MAT-1002", 120.0, 118.0, "CONCLUIDA", "2025-01-10", "2025-01-14"),
    (3, "MAT-1003", 350.0, 342.0, "CONCLUIDA", "2025-01-20", "2025-01-25"),
    (4, "MAT-1004", 5000.0, 4980.0, "CONCLUIDA", "2025-02-01", "2025-02-03"),
    (5, "MAT-1005", 4200.0, 4200.0, "CONCLUIDA", "2025-02-12", "2025-02-15"),
    (6, "MAT-1006", 180.0, 175.0, "CONCLUIDA", "2025-02-20", "2025-02-24"),
    (7, "MAT-1007", 300.0, 295.0, "CONCLUIDA", "2025-03-03", "2025-03-06"),
    (8, "MAT-1008", 200.0, 0.0, "EM_EXECUCAO", "2025-03-15", None),
    (9, "MAT-1009", 900.0, 860.0, "SUSPENSA", "2025-03-18", None),
    (10, "MAT-1010", 400.0, 400.0, "CONCLUIDA", "2025-04-01", "2025-04-05"),
    (11, "MAT-1011", 35.0, 34.0, "CONCLUIDA", "2025-04-10", "2025-04-14"),
    (12, "MAT-1012", 60.0, 58.0, "CONCLUIDA", "2025-04-20", "2025-04-24"),
    (13, "MAT-1013", 600.0, 590.0, "EM_INSPECAO", "2025-05-02", None),
    (14, "MAT-1014", 750.0, 740.0, "CONCLUIDA", "2025-05-11", "2025-05-13"),
    (15, "MAT-1015", 25.0, 24.0, "EM_EXECUCAO", "2025-05-22", None),
    (16, "MAT-1016", 500.0, 490.0, "CONCLUIDA", "2025-06-04", "2025-06-07"),
    (17, "MAT-1017", 120.0, 118.0, "CONCLUIDA", "2025-06-14", "2025-06-16"),
    (18, "MAT-1018", 45.0, 43.0, "EM_EXECUCAO", "2025-06-25", None),
    (19, "MAT-1019", 700.0, 690.0, "PLANEJADA", "2025-07-01", None),
    (20, "MAT-1020", 1000.0, 0.0, "PLANEJADA", "2025-07-10", None),
]


def seed_database(db_path: Path = DB_PATH) -> dict[str, int]:
    """Recria as tabelas legadas e insere dados realistas."""
    db_path.parent.mkdir(parents=True, exist_ok=True)

    with sqlite3.connect(db_path) as connection:
        connection.execute("PRAGMA foreign_keys = ON")
        connection.executescript(
            """
            DROP TABLE IF EXISTS tb_ord_prod_04;
            DROP TABLE IF EXISTS tb_nf_02;
            DROP TABLE IF EXISTS tb_mat_03;
            DROP TABLE IF EXISTS tb_cli_01;
            """
        )
        connection.executescript(SCHEMA_SQL)

        connection.executemany(
            """
            INSERT INTO tb_cli_01
                (id_cli_01, nm_cli_01, cnpj_cli_01, uf_cli_01, sts_cli_01)
            VALUES (?, ?, ?, ?, ?)
            """,
            [(index, *cliente) for index, cliente in enumerate(CLIENTES, start=1)],
        )
        connection.executemany(
            """
            INSERT INTO tb_nf_02
                (id_nf_02, id_cli_01, dt_emis_doc, vl_tot_nf, sts_nf_02)
            VALUES (?, ?, ?, ?, ?)
            """,
            [
                (index, *nota)
                for index, nota in enumerate(NOTAS_FISCAL, start=1001)
            ],
        )
        connection.executemany(
            """
            INSERT INTO tb_mat_03
                (cod_mat_erp, desc_mat_erp, un_med_erp, vl_custo_erp, grp_mat_erp)
            VALUES (?, ?, ?, ?, ?)
            """,
            MATERIAIS,
        )
        connection.executemany(
            """
            INSERT INTO tb_ord_prod_04
                (id_ord_prod, cod_mat_erp, qt_plan_ord, qt_real_ord,
                 st_ord_prod, dt_ini_ord, dt_fim_ord)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            ORDENS_PRODUCAO,
        )

        counts = {
            table: connection.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
            for table in (
                "tb_cli_01",
                "tb_nf_02",
                "tb_mat_03",
                "tb_ord_prod_04",
            )
        }

    return counts


if __name__ == "__main__":
    totals = seed_database()
    print(f"Banco legado criado em: {DB_PATH}")
    for table, total in totals.items():
        print(f"- {table}: {total} registros")
