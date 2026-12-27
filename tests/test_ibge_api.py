import json
from pathlib import Path

import pandas as pd
import pytest

import ibge_api

FIXTURE = Path(__file__).parent / "fixtures" / "ibge_6381.json"


class FakeResponse:
    def __init__(self, payload):
        self.payload = payload

    def raise_for_status(self):
        pass

    def json(self):
        return self.payload


@pytest.fixture
def payload():
    """Resposta real da API do IBGE, reduzida aos períodos a partir de 2025."""
    return json.loads(FIXTURE.read_text(encoding="utf-8"))


@pytest.fixture
def desemprego(monkeypatch, payload):
    monkeypatch.setattr(ibge_api.requests, "get", lambda *args, **kwargs: FakeResponse(payload))
    return ibge_api.fetch_desemprego()


def serie(payload):
    return payload[0]["resultados"][0]["series"][0]["serie"]


def test_mantem_todos_os_periodos(desemprego, payload):
    assert len(desemprego) == len(serie(payload)) == 22


def test_uma_linha_por_mes(desemprego):
    esperado = pd.date_range("2025-01-01", "2026-10-01", freq="MS")
    assert list(desemprego["data"]) == list(esperado)


def test_ultimo_valor_e_o_do_periodo_mais_recente(desemprego):
    ultimo = desemprego.iloc[-1]
    assert ultimo["data"] == pd.Timestamp("2026-10-01")
    assert ultimo["valor"] == 5.1


def test_ignora_periodos_sem_valor(monkeypatch, payload):
    serie(payload)["202610"] = "..."
    monkeypatch.setattr(ibge_api.requests, "get", lambda *args, **kwargs: FakeResponse(payload))

    assert ibge_api.fetch_desemprego()["data"].max() == pd.Timestamp("2026-09-01")


def test_periodo_invalido_interrompe_a_carga(monkeypatch, payload):
    serie(payload)["2026T1"] = "5.0"
    monkeypatch.setattr(ibge_api.requests, "get", lambda *args, **kwargs: FakeResponse(payload))

    with pytest.raises(ValueError):
        ibge_api.fetch_desemprego()
