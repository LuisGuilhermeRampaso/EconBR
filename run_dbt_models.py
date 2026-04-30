"""
Executa os modelos dbt diretamente via DuckDB.
Usado como fallback quando dbt-core ainda não suporta a versão do Python instalada.
Os arquivos SQL em dbt_project/models/ permanecem idênticos ao padrão dbt.
"""
import os
import re
import duckdb
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

ROOT = Path(__file__).parent
MODELS_DIR = ROOT / "dbt_project" / "models"

# Ordem de execução respeitando as dependências
MODEL_ORDER = [
    ("staging", "stg_bcb_selic"),
    ("staging", "stg_bcb_ipca"),
    ("staging", "stg_bcb_cambio"),
    ("staging", "stg_ibge_desemprego"),
    ("marts",   "mart_economia_brasil"),
]

SCHEMA_MAP = {
    "staging": "staging",
    "marts":   "marts",
}

MATERIALIZATION = {
    "staging": "VIEW",
    "marts":   "TABLE",
}


def resolve_refs(sql: str, schema_map: dict) -> str:
    """Substitui {{ ref('model') }} pelo nome qualificado da tabela/view."""
    def replacer(match):
        model_name = match.group(1).strip().strip("'\"")
        for layer, schema in schema_map.items():
            sql_path = MODELS_DIR / layer / f"{model_name}.sql"
            if sql_path.exists():
                return f"{schema}.{model_name}"
        return model_name

    return re.sub(r'\{\{\s*ref\(([^)]+)\)\s*\}\}', replacer, sql)


def run_models(con: duckdb.DuckDBPyConnection):
    for layer, model in MODEL_ORDER:
        schema = SCHEMA_MAP[layer]
        kind = MATERIALIZATION[layer]
        sql_file = MODELS_DIR / layer / f"{model}.sql"

        raw_sql = sql_file.read_text(encoding="utf-8")
        sql = resolve_refs(raw_sql, SCHEMA_MAP)

        con.execute(f"CREATE SCHEMA IF NOT EXISTS {schema}")
        con.execute(f"DROP {kind} IF EXISTS {schema}.{model}")
        con.execute(f"CREATE {kind} {schema}.{model} AS (\n{sql}\n)")
        print(f"  OK  {schema}.{model} ({kind})")


def main():
    token = os.getenv("MOTHERDUCK_TOKEN")
    con = duckdb.connect(f"md:economia_brasil?motherduck_token={token}")

    print("\n=== Executando modelos dbt (via DuckDB direto) ===\n")
    run_models(con)
    con.close()
    print("\nModelos criados com sucesso no MotherDuck!")


if __name__ == "__main__":
    main()
