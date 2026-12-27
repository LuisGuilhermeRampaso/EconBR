# 🇧🇷 Brazilian Economy Data Pipeline

![Python](https://img.shields.io/badge/Python-3.11+-blue?logo=python&logoColor=white)
![dbt](https://img.shields.io/badge/dbt-1.9-orange?logo=dbt&logoColor=white)
![DuckDB](https://img.shields.io/badge/DuckDB-MotherDuck-yellow?logo=duckdb&logoColor=black)
![Streamlit](https://img.shields.io/badge/Streamlit-Cloud-red?logo=streamlit&logoColor=white)

Pipeline de dados **end-to-end** que coleta indicadores econômicos brasileiros via APIs públicas, transforma com **dbt** e exibe em dashboard interativo no **Streamlit Cloud**.

> 🔗 **[Ver dashboard ao vivo →](https://seu-app.streamlit.app)** *(substitua após o deploy)*

---

## Arquitetura

```
BCB API (SELIC, IPCA, Câmbio, CDI)
         │
IBGE API (Desemprego PNAD)
         │
         ▼
   Python Ingest          ← requests + pandas
         │
         ▼
  MotherDuck Cloud        ← DuckDB na nuvem (schema: raw)
         │
         ▼
    dbt transform         ← staging views + mart table
         │
         ▼
 Streamlit Cloud          ← dashboard interativo (link público)
```

## Stack

| Camada | Ferramenta | Função |
|--------|-----------|--------|
| Extração | Python + requests | Fetch das APIs públicas |
| Armazenamento | MotherDuck (DuckDB Cloud) | Data warehouse gratuito |
| Transformação | dbt Core + dbt-duckdb | Modelagem e limpeza dos dados |
| Visualização | Streamlit + Plotly | Dashboard interativo |
| CI/CD | GitHub + Streamlit Cloud | Deploy automático |

## Indicadores Monitorados

| Indicador | Fonte | Frequência |
|-----------|-------|-----------|
| Taxa SELIC | BCB SGS (série 11) | Diária |
| IPCA | BCB SGS (série 433) | Mensal |
| Câmbio USD/BRL | BCB SGS (série 1) | Diária |
| CDI | BCB SGS (série 12) | Diária |
| Desemprego (PNAD) | IBGE SIDRA (tabela 6381) | Mensal (trimestre móvel) |

## Como Rodar Localmente

### Pré-requisitos

- Python 3.11+
- Conta gratuita no [motherduck.com](https://motherduck.com) (obter token em Settings → Access tokens)

### 1. Clonar e instalar dependências

```bash
git clone https://github.com/seu-usuario/economia-brasil-pipeline.git
cd economia-brasil-pipeline
pip install -r requirements.txt
```

### 2. Configurar token do MotherDuck

```bash
cp .env.example .env
# Edite .env e cole seu MOTHERDUCK_TOKEN
```

### 3. Executar o pipeline (ingestão + dbt)

```bash
python run_pipeline.py
```

### 4. Abrir o dashboard

```bash
streamlit run dashboard/app.py
```

## Testes

```bash
pip install -r requirements-dev.txt
pytest
```

Usam uma resposta real do IBGE salva em `tests/fixtures/` e um DuckDB em memória, sem internet nem token.

## Deploy no Streamlit Cloud (gratuito)

1. Faça push do projeto para o GitHub (sem o `.env`)
2. Acesse [share.streamlit.io](https://share.streamlit.io) e conecte o repositório
3. Em **Settings → Secrets**, adicione:
   ```toml
   MOTHERDUCK_TOKEN = "seu_token_aqui"
   ```
4. Main file: `dashboard/app.py`
5. Clique em **Deploy** — o link público ficará disponível em minutos

## Estrutura do Projeto

```
economia-brasil-pipeline/
├── ingestion/
│   ├── bcb_api.py              # Fetch BCB SGS API
│   ├── ibge_api.py             # Fetch IBGE SIDRA API
│   └── load_to_motherduck.py   # Salva raw tables no MotherDuck
├── dbt_project/
│   ├── dbt_project.yml
│   ├── profiles.yml            # Conexão dbt → MotherDuck
│   └── models/
│       ├── staging/            # Limpeza e padronização
│       └── marts/              # Tabela analítica unificada
├── dashboard/
│   └── app.py                  # Streamlit + Plotly
├── run_pipeline.py             # Orquestrador
├── requirements.txt
└── .env.example
```

## Modelos dbt

```
raw.bcb_selic          ──┐
raw.bcb_ipca           ──┤
raw.bcb_cambio_usd     ──┤──► staging/* ──► marts.mart_economia_brasil
raw.bcb_cdi            ──┤
raw.ibge_desemprego    ──┘
```

O mart final entrega uma tabela mensal com todos os indicadores unidos, incluindo IPCA acumulado 12 meses calculado via window function.

---

*Dados abertos do [Banco Central do Brasil](https://www.bcb.gov.br) e [IBGE](https://www.ibge.gov.br).*
