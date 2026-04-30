import requests
import pandas as pd


# PNAD Contínua — Taxa de desocupação (tabela 6381, variável 4099, total Brasil)
DESEMPREGO_URL = (
    "https://servicodados.ibge.gov.br/api/v3/agregados/6381"
    "/periodos/all/variaveis/4099"
    "?localidades=N1[all]"
)


def fetch_desemprego() -> pd.DataFrame:
    """Busca taxa de desemprego trimestral da PNAD Contínua (IBGE SIDRA)."""
    print("  Buscando IBGE: Taxa de desemprego (PNAD Contínua)...")
    response = requests.get(DESEMPREGO_URL, timeout=30)
    response.raise_for_status()

    data = response.json()
    registros = []

    for variavel in data:
        for resultado in variavel.get("resultados", []):
            serie = resultado.get("series", [])
            if not serie:
                continue
            for periodo, valor in serie[0].get("serie", {}).items():
                # Período no formato "2024T1" → data do início do trimestre
                try:
                    ano = int(periodo[:4])
                    trimestre = int(periodo[5])
                    mes = (trimestre - 1) * 3 + 1
                    data_ref = pd.Timestamp(year=ano, month=mes, day=1)
                    val = float(valor) if valor not in ("...", "-", "") else None
                    registros.append({
                        "data": data_ref,
                        "trimestre": periodo,
                        "valor": val,
                    })
                except (ValueError, IndexError):
                    continue

    df = (
        pd.DataFrame(registros)
        .dropna(subset=["valor"])
        .drop_duplicates(subset=["trimestre"])
        .sort_values("data")
        .reset_index(drop=True)
    )
    print(f"    {len(df)} trimestres encontrados.")
    return df
