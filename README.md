# 🧾 Smart Billing & Sales Analytics System

🔗 **Live Demo**: [tripti-billing-analytics-app.streamlit.app](https://tripti-billing-analytics-app.streamlit.app/)
📦 **Repo**: [github.com/Tripti1020/billing-analytics-app](https://github.com/Tripti1020/billing-analytics-app)

A retail billing application with a built-in sales analytics dashboard.
Originally a desktop Tkinter script, rebuilt as a web app with **Streamlit**,
a **SQLite** database, and **Pandas/Plotly**-powered analytics.

## Features

- Generate itemized customer invoices with automatic **18% tax** and a
  **tiered discount engine** (2%–20% based on bill value).
- Every bill is persisted to a local SQLite database (`billing.db`) instead
  of a throwaway text file.
- **Analytics Dashboard**: total revenue, average bill value, revenue trend
  over time, top-selling items, revenue by discount tier, and top customers
  by spend — all computed live from stored data with Pandas and rendered
  with interactive Plotly charts.
- **Bill History** tab with a searchable table and CSV export.
- `seed_data.py` generates 60 days of realistic demo transactions, so the
  dashboard has data to show immediately after cloning the repo.

## Tech Stack

| Layer            | Tool                          |
|-------------------|-------------------------------|
| UI / Web App       | Streamlit                     |
| Data storage       | SQLite (via `sqlite3`)        |
| Data analysis       | Pandas                        |
| Visualization       | Plotly Express                |
| Language            | Python 3                      |

## Project Structure

```
billing-analytics-app/
├── app.py           # Streamlit app (UI + billing logic + dashboard)
├── database.py       # SQLite schema + data access functions
├── seed_data.py       # Generates demo transactions for the dashboard
├── requirements.txt
└── README.md
```

## Getting Started

```bash
# 1. Clone the repo
git clone https://github.com/<your-username>/billing-analytics-app.git
cd billing-analytics-app

# 2. Install dependencies
pip install -r requirements.txt

# 3. (Optional but recommended) seed demo data so the dashboard isn't empty
python seed_data.py

# 4. Run the app
streamlit run app.py
```

The app opens at `http://localhost:8501`. Use the **Create Bill** tab to
generate a new invoice, then check the **Analytics Dashboard** tab.

## How the Discount Engine Works

| Bill value (after tax) | Discount |
|---|---|
| ₹5,000 – ₹9,999        | 2%  |
| ₹10,000 – ₹14,999      | 5%  |
| ₹15,000 – ₹49,999      | 10% |
| ₹50,000 – ₹99,999      | 15% |
| ₹100,000+              | 20% |

## Possible Extensions

- Swap SQLite for PostgreSQL and deploy on Streamlit Community Cloud.
- Add user authentication for multiple cashiers/stores.
- Add a forecasting tab (e.g. simple moving average or `statsmodels`) to
  project next week's revenue from historical bills.

## Adding This to Your Resume

Suggested resume/GitHub bullet points:

> **Smart Billing & Sales Analytics System** — Python, Streamlit, SQLite, Pandas, Plotly
> - Built a full-stack billing web app that generates itemized invoices with an automated tax/discount engine and persists every transaction to a relational SQLite database.
> - Designed a live analytics dashboard using Pandas and Plotly to surface revenue trends, top-selling products, and top customers from transaction data.
> - Replaced a single-file desktop (Tkinter) prototype with a modular, deployable web app (UI, business logic, and data layer separated across files).

## License

MIT — free to use for learning and portfolio purposes.
