import duckdb
import pandas as pd

from run_dbt_models import run_models


def criar_raw(con, tabela, linhas):
    df = pd.DataFrame(linhas, columns=["data", "valor"])
    df["data"] = pd.to_datetime(df["data"])
    if tabela == "ibge_desemprego":
        df["periodo"] = df["data"].dt.strftime("%Y%m")
    con.execute(f"CREATE TABLE raw.{tabela} AS SELECT * FROM df")


def test_mart_tem_uma_linha_por_mes_com_o_desemprego_do_mes():
    con = duckdb.connect()
    con.execute("CREATE SCHEMA raw")
    criar_raw(con, "bcb_selic", [("2026-08-31", 0.05), ("2026-09-30", 0.05)])
    criar_raw(con, "bcb_cambio_usd", [("2026-08-31", 5.4), ("2026-09-30", 5.3)])
    criar_raw(con, "bcb_ipca", [("2026-08-01", 0.2), ("2026-09-01", 0.3)])
    criar_raw(con, "ibge_desemprego", [("2026-08-01", 5.3), ("2026-09-01", 5.2)])

    run_models(con)

    linhas = con.execute(
        "SELECT strftime(mes, '%Y-%m'), taxa_desemprego_pct FROM marts.mart_economia_brasil ORDER BY mes"
    ).fetchall()
    assert linhas == [("2026-08", 5.3), ("2026-09", 5.2)]
