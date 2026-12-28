# EconBR

A data pipeline and dashboard for the Brazilian economy. It collects ten years of public data on interest rates, inflation, the dollar and unemployment, joins everything by month, and shows it in an interactive dashboard. The dashboard is in Portuguese.

![Dashboard with the current indicators and their history](docs/dashboard.png)

## How it works

```
Central Bank (BCB) and IBGE APIs
        │   Python, requests, pandas
        ▼
Raw tables in MotherDuck (DuckDB in the cloud)
        │   dbt
        ▼
Staging views  →  one monthly table with all indicators
        │
        ▼
Streamlit and Plotly dashboard
```

| Indicator | Source | Frequency |
|---|---|---|
| Selic, daily rate | BCB, series 11 | Daily |
| Selic, target rate | BCB, series 432 | Daily |
| Inflation (IPCA) | BCB, series 433 | Monthly |
| US dollar in reais | BCB, series 1 | Daily |
| CDI | BCB, series 12 | Daily |
| Unemployment (PNAD) | IBGE, table 6381 | Monthly, three-month average |

## Run it locally

Requires Python 3.11 or newer and a free [MotherDuck](https://motherduck.com) account.

```bash
git clone https://github.com/LuisGuilhermeRampaso/EconBR.git
cd EconBR
pip install -r requirements.txt
cp .env.example .env
```

Paste your MotherDuck access token in `.env`, then run the pipeline and open the dashboard:

```bash
python run_pipeline.py
streamlit run dashboard/app.py
```

## Technical decisions

- **Raw data first.** The API data is saved in raw tables, and dbt does the cleaning and the joins. A rule can change without downloading everything again.
- **One row per month.** The sources have different frequencies. Daily series use the last value of the month, and the dollar also has a monthly average.
- **12-month inflation is compounded.** Monthly rates are multiplied, not added, using a SQL window function.
- **Unemployment is a moving average.** IBGE publishes a new number every month, and each one covers three months. The code `202610` means the three months that end in October, not a quarter. An earlier version read it as a quarter and lost half of the data, so now there is a test for it.

## Tests

```bash
pip install -r requirements-dev.txt
pytest
```

The tests use a real IBGE response saved in `tests/fixtures/` and a DuckDB database in memory, so they need no internet or token. GitHub Actions runs them on every pull request.

## Known limits

- The pipeline runs by hand. It has no schedule yet.
- The 12-month inflation of the first 11 months in the table covers less than 12 months.
- Unemployment is published later than the other indicators, so the last month can be empty.

## Project structure

```
ingestion/            Reads the APIs and loads the raw tables
dbt_project/models/   Staging views and the monthly table
dashboard/app.py      Streamlit dashboard
run_pipeline.py       Runs the ingestion and then dbt
run_dbt_models.py     Runs the same models without dbt
tests/                Data and SQL tests
```

Public data from the [Central Bank of Brazil](https://www.bcb.gov.br) and [IBGE](https://www.ibge.gov.br).

## Author

Luis Guilherme Rampaso: [GitHub](https://github.com/LuisGuilhermeRampaso) · [LinkedIn](https://www.linkedin.com/in/luis-rampaso)
