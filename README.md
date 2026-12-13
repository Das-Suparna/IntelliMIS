<<<<<<< HEAD
# IntelliMIS
Enterprise retail analytics and MIS reporting portfolio project. All data is synthetic; gross profit excludes overhead and is not net profit.

## Run locally (Python 3.12 recommended)
```powershell
python -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
python -m streamlit run app.py
```
On Linux/macOS activate with `source .venv/bin/activate`. First launch generates 500,000 deterministic synthetic transactions in SQLite. Open http://localhost:8501. No credentials required. Delete data/mis.db to regenerate.

## Features
Date and region filtering, executive KPIs, sales and gross profit analysis, monthly growth, customer RFM inputs and monetary segmentation, baseline trend forecast with holdout MAE, data quality checks, Excel reports with formulas and chart, CSV exports, SQL window functions, GitHub Actions tests.

## Publish live
Push files to GitHub, open https://share.streamlit.io, select your repository and app.py, then deploy. Hosting memory limits may affect full-data exports. Docker alternative: `docker build -t intellimis .` then `docker run -p 8501:8501 intellimis`.

## BI tools
Run `python export.py` to generate CSV and Excel. Import exports/sales.csv into Power BI as sales; set date to Date type, create a Calendar table with CALENDAR(MIN(sales[date]),MAX(sales[date])), mark it as date table and relate Calendar[Date] to sales[date]. Add measures individually from powerbi/measures.dax. Build cards and monthly, regional, category charts. Tableau Public: connect the same CSV and create sheets for those KPIs. Only publish synthetic data.

## Tests
`python -m unittest discover -s tests`

## Scope
This runnable first release uses Streamlit and SQLite instead of Next.js/FastAPI and PostgreSQL. Native PBIX/TWB, VBA, HR/inventory facts, PDF reports, Airflow, dbt and Snowflake are not implemented. Forecast is a simple baseline, not production forecasting. No authentication or live company data. Do not claim these unimplemented features on a resume.
=======
# IntelliMIS
>>>>>>> 1e17d3c0e5a05ef5417c4c04ce50b2f8257c004f
