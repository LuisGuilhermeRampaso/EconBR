import requests
import pandas as pd
from datetime import datetime, timedelta


BCB_BASE_URL = "https://api.bcb.gov.br/dados/serie/bcdata.sgs.{codigo}/dados"

SERIES = {
    "selic":       11,   # SELIC diária (% ao dia) — usada nos gráficos históricos
    "meta_selic":  432,  # Meta SELIC (% ao ano) — usada no KPI
    "ipca":        433,
    "cambio_usd":  1,
    "cdi":         12,
}


def fetch_series(codigo: int, start_date: str, end_date: str) -> pd.DataFrame:
    """Busca uma série temporal do BCB SGS API."""
    params = {
        "formato": "json",
        "dataInicial": start_date,
        "dataFinal": end_date,
    }
    url = BCB_BASE_URL.format(codigo=codigo)
    response = requests.get(url, params=params, timeout=30)
    response.raise_for_status()

    data = response.json()
    df = pd.DataFrame(data)
    df["data"] = pd.to_datetime(df["data"], format="%d/%m/%Y")
    df["valor"] = pd.to_numeric(df["valor"], errors="coerce")
    return df


def fetch_all_series(anos: int = 10) -> dict[str, pd.DataFrame]:
    """Busca todas as séries definidas em SERIES para os últimos N anos."""
    end_date = datetime.today()
    start_date = end_date - timedelta(days=anos * 365)

    start_str = start_date.strftime("%d/%m/%Y")
    end_str = end_date.strftime("%d/%m/%Y")

    results = {}
    for nome, codigo in SERIES.items():
        print(f"  Buscando BCB série '{nome}' (código {codigo})...")
        try:
            df = fetch_series(codigo, start_str, end_str)
            results[nome] = df
            print(f"    {len(df)} registros encontrados.")
        except Exception as e:
            print(f"    ERRO ao buscar '{nome}': {e}")
            results[nome] = pd.DataFrame()

    return results
