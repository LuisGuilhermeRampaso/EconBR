import os
import duckdb
from dotenv import load_dotenv
from bcb_api import fetch_all_series
from ibge_api import fetch_desemprego


load_dotenv()


def get_connection() -> duckdb.DuckDBPyConnection:
    token = os.getenv("MOTHERDUCK_TOKEN")
    if not token:
        raise EnvironmentError(
            "MOTHERDUCK_TOKEN não encontrado.\n"
            "Copie .env.example para .env e preencha com seu token do motherduck.com"
        )
    # Conecta sem banco para criar o banco caso não exista
    con = duckdb.connect(f"md:?motherduck_token={token}")
    con.execute("CREATE DATABASE IF NOT EXISTS economia_brasil")
    con.close()
    return duckdb.connect(f"md:economia_brasil?motherduck_token={token}")


def load_dataframe(con: duckdb.DuckDBPyConnection, schema: str, table: str, df) -> None:
    con.execute(f"CREATE SCHEMA IF NOT EXISTS {schema}")
    con.execute(f"DROP TABLE IF EXISTS {schema}.{table}")
    con.execute(f"CREATE TABLE {schema}.{table} AS SELECT * FROM df")
    count = con.execute(f"SELECT COUNT(*) FROM {schema}.{table}").fetchone()[0]
    print(f"    Tabela {schema}.{table} criada com {count} linhas.")


def run():
    print("Conectando ao MotherDuck...")
    con = get_connection()
    print("Conexão estabelecida.\n")

    print("=== Ingestão BCB ===")
    bcb_series = fetch_all_series(anos=10)

    print("\nCarregando séries BCB no MotherDuck...")
    for nome, df in bcb_series.items():
        if not df.empty:
            load_dataframe(con, "raw", f"bcb_{nome}", df)

    print("\n=== Ingestão IBGE ===")
    df_desemprego = fetch_desemprego()
    load_dataframe(con, "raw", "ibge_desemprego", df_desemprego)

    con.close()
    print("\nIngestão concluída com sucesso!")


if __name__ == "__main__":
    run()
