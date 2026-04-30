"""
Orquestrador do pipeline.
Uso: python run_pipeline.py
"""
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).parent
DBT_DIR = ROOT / "dbt_project"
INGESTION_DIR = ROOT / "ingestion"


def step(titulo: str):
    print(f"\n{'='*60}")
    print(f"  {titulo}")
    print(f"{'='*60}")


def run_ingestion():
    step("FASE 1 — Ingestão de dados (BCB + IBGE → MotherDuck)")
    result = subprocess.run(
        [sys.executable, "load_to_motherduck.py"],
        cwd=INGESTION_DIR,
    )
    if result.returncode != 0:
        print("ERRO na ingestão. Abortando.")
        sys.exit(1)


def run_dbt():
    step("FASE 2 — Transformação com dbt")
    result = subprocess.run(
        ["dbt", "run", "--profiles-dir", str(DBT_DIR)],
        cwd=DBT_DIR,
    )
    if result.returncode != 0:
        print("ERRO no dbt. Abortando.")
        sys.exit(1)


def main():
    print("\n🇧🇷  Pipeline Econômico do Brasil — iniciando...\n")
    run_ingestion()
    run_dbt()
    step("CONCLUÍDO")
    print("\nDados atualizados no MotherDuck.")
    print("Execute o dashboard com:\n")
    print("  streamlit run dashboard/app.py\n")


if __name__ == "__main__":
    main()
