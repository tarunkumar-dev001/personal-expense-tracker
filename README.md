# Personal Expense Tracker & Visualizer

A local Streamlit application for tracking income and expenses, budgeting by category, managing recurring transactions, and visualizing personal finances.

## Features

- Income, expense, and net-balance dashboard
- Date and account filters
- Matplotlib and Plotly visualizations
- Savings rate and monthly spending trends
- Add, edit, delete, and bulk-delete transactions
- Monthly category budgets and warning progress bars
- Recurring weekly and monthly transactions
- Savings goals and contributions
- Multiple accounts
- CSV import and CSV, Excel, and PDF exports

## Run

```powershell
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

Open the local URL printed by Streamlit, usually `http://localhost:8501`.

## CSV Import Format

The imported CSV should contain these columns:

```text
date,type,category,amount,description
```

`type` must be `Income` or `Expense`, and `amount` must be zero or greater.

## Database

The app uses `expenses.db`, a local SQLite database. It is created and migrated automatically on startup.
