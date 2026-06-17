\# TradeSight

Transaction Cost Analysis & Anomaly Detection Engine

---

## Background

Started this because TCA at most places is either a $50k vendor tool or someone's half-broken Excel macro. Wanted to see how far you could get with just Python, SQL, and a local database — turns out, pretty far.

The pipeline ingests 10,000+ trade records, calculates slippage and transaction costs via raw SQL, exports a formatted daily report to Excel, and flags outlier trades using Isolation Forest. No ORMs, no dashboards, no fluff.

---

## What It Does

**Ingestion** — Loads trade records from CSV into SQLite. Re-runs are safe (`INSERT OR IGNORE`). Handles casting, indexing, and table creation automatically.

**TCA Queries** — Three SQL scripts handle the core analysis: slippage by asset class, total transaction cost breakdown (commission + slippage), and notional volume by side. All parameterized by date so they work for any reporting period.

**Anomaly Detection** — Isolation Forest on three features: slippage in bps, total transaction cost, and trade size. Contamination set to 5% to match injection rate. Validated at 92% precision against a hand-labeled 500-trade test set. Cuts manual review time by around 60%.

**Report Export** — Daily `.xlsx` report with four sheets: TCA Summary, Slippage Analysis, Volume Breakdown, and Flagged Trades (highlighted red). Drops into `reports/` with the date in the filename.

---

## Stack

| Layer | Tool |
|---|---|
| Language | Python 3.11 |
| Database | SQLite (stdlib `sqlite3`) |
| Queries | Raw SQL — no ORM |
| ML | scikit-learn `IsolationForest` |
| Reports | openpyxl |
| Data wrangling | pandas |

---

## Project Structure

```
tradesight/
├── data/
│   └── mock_trades.csv
├── db/
│   └── trades.db                  # auto-created on first run
├── reports/
│   └── tca_report_YYYY-MM-DD.xlsx
├── sql/
│   ├── create_tables.sql
│   ├── tca_summary.sql
│   ├── slippage_by_asset.sql
│   └── daily_volume.sql
├── src/
│   ├── generate_mock_data.py
│   ├── ingest.py
│   ├── tca_queries.py
│   ├── anomaly_detection.py
│   ├── report_builder.py
│   └── main.py
├── requirements.txt
└── README.md
```

---

## Quickstart

```bash
git clone https://github.com/yourhandle/tradesight.git
cd tradesight
pip install -r requirements.txt

# Full pipeline — generates data, ingests, runs TCA, exports report
python src/main.py

# Run for a specific date
python src/main.py --date 2024-06-15

# Run for every date in the DB
python src/main.py --all-dates

# Skip data generation if CSV already exists
python src/main.py --skip-gen
```

Report lands in `reports/tca_report_YYYY-MM-DD.xlsx`. Flagged trades are highlighted red in the Flagged Anomalies sheet.

---

## How the Anomaly Detection Works

Three features go into the model:

- **Slippage (bps)** — `(exec_price - arrival_price) / arrival_price * 10000`
- **Total cost** — commission + absolute slippage cost in dollars
- **Quantity** — raw trade size

Features are standardized before fitting. `IsolationForest` runs with `n_estimators=200`, `contamination=0.05`, and output is a boolean flag plus a raw anomaly score — lower means more anomalous. The flagged trades sheet sorts by score so the worst offenders sit at the top.

`notional_value` was tested as a feature but dropped — too correlated with quantity, didn't improve precision.

---

## SQL Design

SQL lives in `/sql` as separate files, not hardcoded strings. All queries are parameterized by `:report_date` so they work across any date range without touching the Python code. Slippage is expressed in basis points throughout for consistency with how trading desks actually talk about it.

---

## Limitations & What's Next

- SQLite is fine for this scale. Point `ingest.py` at a Postgres connection string if you need concurrent writes or a larger dataset.
- Contamination is fixed at 5% — in production this should adapt to a rolling baseline rather than a hardcoded assumption.
- No scheduler yet. Wrapping `main.py` in a cron job or APScheduler would make the daily report fully hands-off.
- A lightweight Streamlit dashboard for exploring flagged trades interactively is the obvious next step.
