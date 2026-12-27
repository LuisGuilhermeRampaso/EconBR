import requests
import pandas as pd


# PNAD Contínua — Taxa de desocupação (tabela 6381, variável 4099, total Brasil)
DESEMPREGO_URL = (
    "https://servicodados.ibge.gov.br/api/v3/agregados/6381"
    "/periodos/all/variaveis/4099"
    "?localidades=N1[all]"
)

# Símbolos que o IBGE usa no lugar de um valor ausente
SEM_VALOR = ("..", "...", "-", "X", "")


def fetch_desemprego() -> pd.DataFrame:
    """Busca a taxa de desemprego da PNAD Contínua (IBGE SIDRA).

    A tabela 6381 é mensal: cada período ("202410") é um trimestre móvel,
    identificado pelo mês em que termina (agosto a outubro de 2024).
    """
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
                # Um formato inesperado interrompe a carga, em vez de gravar dados errados.
                registros.append({
                    "data": pd.to_datetime(periodo, format="%Y%m"),
                    "periodo": periodo,
                    "valor": float(valor) if valor not in SEM_VALOR else None,
                })

    df = (
        pd.DataFrame(registros)
        .dropna(subset=["valor"])
        .sort_values("data")
        .reset_index(drop=True)
    )
    print(f"    {len(df)} períodos encontrados.")
    return df
