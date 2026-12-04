import sqlite3
from datetime import date

DB_NAME = "expenses.db"


def get_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.executescript(
        """
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT NOT NULL,
            type TEXT NOT NULL CHECK(type IN ('Income', 'Expense')),
            category TEXT NOT NULL,
            amount REAL NOT NULL CHECK(amount >= 0),
            description TEXT NOT NULL,
            account_id INTEGER,
            FOREIGN KEY(account_id) REFERENCES accounts(id)
        );

        CREATE TABLE IF NOT EXISTS accounts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE,
            starting_balance REAL NOT NULL DEFAULT 0
        );

        CREATE TABLE IF NOT EXISTS budgets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            month TEXT NOT NULL,
            category TEXT NOT NULL,
            limit_amount REAL NOT NULL CHECK(limit_amount >= 0),
            UNIQUE(month, category)
        );

        CREATE TABLE IF NOT EXISTS recurring_transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            type TEXT NOT NULL CHECK(type IN ('Income', 'Expense')),
            category TEXT NOT NULL,
            amount REAL NOT NULL CHECK(amount > 0),
            description TEXT NOT NULL,
            start_date TEXT NOT NULL,
            next_date TEXT NOT NULL,
            frequency TEXT NOT NULL CHECK(frequency IN ('Monthly', 'Weekly')),
            account_id INTEGER,
            active INTEGER NOT NULL DEFAULT 1,
            FOREIGN KEY(account_id) REFERENCES accounts(id)
        );

        CREATE TABLE IF NOT EXISTS savings_goals (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            target_amount REAL NOT NULL CHECK(target_amount > 0),
            saved_amount REAL NOT NULL DEFAULT 0 CHECK(saved_amount >= 0),
            target_date TEXT,
            completed INTEGER NOT NULL DEFAULT 0
        );

        CREATE INDEX IF NOT EXISTS idx_transactions_date ON transactions(date);
        CREATE INDEX IF NOT EXISTS idx_transactions_category ON transactions(category);
        """
    )

    columns = {row[1] for row in cursor.execute("PRAGMA table_info(transactions)")}
    if "account_id" not in columns:
        cursor.execute("ALTER TABLE transactions ADD COLUMN account_id INTEGER")

    cursor.execute("INSERT OR IGNORE INTO accounts (id, name, starting_balance) VALUES (1, 'Default', 0)")
    cursor.execute("INSERT OR IGNORE INTO accounts (name, starting_balance) VALUES ('Bank Account', 25000)")
    cursor.execute("INSERT OR IGNORE INTO accounts (name, starting_balance) VALUES ('Cash Wallet', 5000)")
    conn.commit()
    conn.close()


def seed_demo_data():
    import calendar

    conn = get_connection()
    cursor = conn.cursor()

    marker_count = cursor.execute(
        "SELECT COUNT(*) FROM transactions WHERE description LIKE 'Demo:%'"
    ).fetchone()[0]
    if marker_count:
        conn.close()
        return

    account_ids = {
        row["name"]: row["id"]
        for row in cursor.execute("SELECT id, name FROM accounts").fetchall()
    }

    bank_id = account_ids.get("Bank Account", 1)
    cash_id = account_ids.get("Cash Wallet", 1)

    expense_entries = {
        "Food": [2100, 1850, 2400, 2300, 2650, 2550, 2800, 2200, 2500, 2700, 2900, 2600],
        "Rent": [12000] * 12,
        "Transport": [1800, 1500, 2200, 1900, 2100, 1750, 2300, 2000, 1850, 2150, 2400, 2050],
        "Utilities": [3200, 2900, 3100, 2800, 2600, 3400, 3600, 3300, 3000, 2850, 3200, 3500],
        "Entertainment": [2200, 1700, 2800, 2000, 3500, 2400, 3200, 1800, 2600, 3000, 4200, 3300],
        "Health": [900, 1200, 800, 2500, 1000, 950, 1600, 1100, 1400, 850, 1800, 2200],
        "Shopping": [3200, 2500, 4800, 3600, 5200, 2800, 6100, 3900, 4300, 3400, 5800, 4600],
    }

    transactions = []
    for month in range(1, 13):
        month_text = f"2026-{month:02d}"
        salary_day = 1
        freelance_day = 15

        transactions.append((
            f"{month_text}-{salary_day:02d}", "Income", "Salary",
            85000, f"Demo: Monthly salary", bank_id,
        ))
        if month in (3, 6, 9, 11):
            transactions.append((
                f"{month_text}-{freelance_day:02d}", "Income", "Freelance",
                12500, "Demo: Freelance project payment", bank_id,
            ))

        for category, amounts in expense_entries.items():
            amount = amounts[month - 1]
            day = 3 if category == "Rent" else min(28, 5 + (month * 2 + list(expense_entries).index(category)) % 20)
            descriptions = {
                "Food": "Groceries and dining",
                "Rent": "Apartment rent",
                "Transport": "Fuel and public transport",
                "Utilities": "Electricity, internet and water",
                "Entertainment": "Movies, events and subscriptions",
                "Health": "Medicine and healthcare",
                "Shopping": "Clothing and household shopping",
            }
            transactions.append((
                f"{month_text}-{day:02d}", "Expense", category,
                amount, f"Demo: {descriptions[category]}",
                cash_id if category in ("Food", "Transport") else bank_id,
            ))

    cursor.executemany(
        "INSERT INTO transactions(date, type, category, amount, description, account_id) "
        "VALUES (?, ?, ?, ?, ?, ?)",
        transactions,
    )

    cursor.execute("DELETE FROM budgets")
    for category, limit_amount in (
        ("Food", 3000), ("Rent", 12000), ("Transport", 2500),
        ("Utilities", 3800), ("Entertainment", 3500),
        ("Health", 2500), ("Shopping", 5000),
    ):
        cursor.execute(
            "INSERT INTO budgets(month, category, limit_amount) VALUES (?, ?, ?)",
            ("2026-12", category, limit_amount),
        )

    cursor.execute("DELETE FROM savings_goals")
    cursor.execute(
        "INSERT INTO savings_goals(name, target_amount, saved_amount, target_date, completed) "
        "VALUES (?, ?, ?, ?, ?)",
        ("Emergency Fund", 300000, 185000, "2027-06-30", 0),
    )
    cursor.execute(
        "INSERT INTO savings_goals(name, target_amount, saved_amount, target_date, completed) "
        "VALUES (?, ?, ?, ?, ?)",
        ("Vacation", 120000, 72000, "2027-02-28", 0),
    )

    cursor.execute("DELETE FROM recurring_transactions")
    recurring = (
        ("Expense", "Rent", 12000, "Apartment rent", "2026-12-03", "2027-01-03", "Monthly", bank_id),
        ("Expense", "Utilities", 3500, "Internet and utility bills", "2026-12-10", "2027-01-10", "Monthly", bank_id),
        ("Income", "Salary", 85000, "Monthly salary", "2026-12-01", "2027-01-01", "Monthly", bank_id),
    )
    cursor.executemany(
        "INSERT INTO recurring_transactions(type, category, amount, description, start_date, next_date, frequency, account_id) "
        "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
        recurring,
    )

    conn.commit()
    conn.close()


def add_transaction(date_value, transaction_type, category, amount, description, account_id=None):
    conn = get_connection()
    conn.execute(
        "INSERT INTO transactions (date, type, category, amount, description, account_id) VALUES (?, ?, ?, ?, ?, ?)",
        (date_value, transaction_type, category, float(amount), description.strip(), account_id),
    )
    conn.commit()
    conn.close()


def update_transaction(transaction_id, date_value, transaction_type, category, amount, description, account_id=None):
    conn = get_connection()
    conn.execute(
        """UPDATE transactions
           SET date=?, type=?, category=?, amount=?, description=?, account_id=?
           WHERE id=?""",
        (date_value, transaction_type, category, float(amount), description.strip(), account_id, int(transaction_id)),
    )
    conn.commit()
    conn.close()


def delete_transaction(transaction_id):
    conn = get_connection()
    conn.execute("DELETE FROM transactions WHERE id=?", (int(transaction_id),))
    conn.commit()
    conn.close()


def delete_transactions(transaction_ids):
    if not transaction_ids:
        return
    conn = get_connection()
    placeholders = ",".join("?" for _ in transaction_ids)
    conn.execute(f"DELETE FROM transactions WHERE id IN ({placeholders})", [int(value) for value in transaction_ids])
    conn.commit()
    conn.close()


def get_all_transactions():
    import pandas as pd

    conn = get_connection()
    df = pd.read_sql_query(
        """SELECT t.*, COALESCE(a.name, 'Default') AS account
           FROM transactions t
           LEFT JOIN accounts a ON a.id=t.account_id
           ORDER BY date DESC, id DESC""",
        conn,
    )
    conn.close()
    if not df.empty:
        df["amount"] = pd.to_numeric(df["amount"], errors="coerce")
        df["date"] = pd.to_datetime(df["date"], errors="coerce")
    return df


def get_accounts():
    conn = get_connection()
    rows = conn.execute("SELECT * FROM accounts ORDER BY name").fetchall()
    conn.close()
    return [dict(row) for row in rows]


def add_account(name, starting_balance):
    conn = get_connection()
    conn.execute("INSERT INTO accounts (name, starting_balance) VALUES (?, ?)", (name.strip(), float(starting_balance)))
    conn.commit()
    conn.close()


def get_budgets(month=None):
    conn = get_connection()
    if month:
        rows = conn.execute("SELECT * FROM budgets WHERE month=? ORDER BY category", (month,)).fetchall()
    else:
        rows = conn.execute("SELECT * FROM budgets ORDER BY month DESC, category").fetchall()
    conn.close()
    return [dict(row) for row in rows]


def set_budget(month, category, limit_amount):
    conn = get_connection()
    conn.execute(
        "INSERT INTO budgets(month, category, limit_amount) VALUES (?, ?, ?) "
        "ON CONFLICT(month, category) DO UPDATE SET limit_amount=excluded.limit_amount",
        (month, category, float(limit_amount)),
    )
    conn.commit()
    conn.close()


def get_goals():
    conn = get_connection()
    rows = conn.execute("SELECT * FROM savings_goals ORDER BY target_date, id").fetchall()
    conn.close()
    return [dict(row) for row in rows]


def add_goal(name, target_amount, saved_amount, target_date):
    conn = get_connection()
    conn.execute(
        "INSERT INTO savings_goals(name, target_amount, saved_amount, target_date) VALUES (?, ?, ?, ?)",
        (name.strip(), float(target_amount), float(saved_amount), target_date or None),
    )
    conn.commit()
    conn.close()


def add_goal_progress(goal_id, amount):
    conn = get_connection()
    conn.execute(
        "UPDATE savings_goals SET saved_amount=MIN(saved_amount + ?, target_amount), "
        "completed=CASE WHEN saved_amount + ? >= target_amount THEN 1 ELSE 0 END WHERE id=?",
        (float(amount), float(amount), int(goal_id)),
    )
    conn.commit()
    conn.close()


def get_recurring():
    conn = get_connection()
    rows = conn.execute("SELECT * FROM recurring_transactions ORDER BY next_date").fetchall()
    conn.close()
    return [dict(row) for row in rows]


def add_recurring(transaction_type, category, amount, description, start_date, frequency, account_id=None):
    conn = get_connection()
    conn.execute(
        """INSERT INTO recurring_transactions
           (type, category, amount, description, start_date, next_date, frequency, account_id)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
        (transaction_type, category, float(amount), description.strip(), start_date, start_date, frequency, account_id),
    )
    conn.commit()
    conn.close()


def process_recurring_transactions(today=None):
    from datetime import datetime, timedelta

    today = today or date.today()
    conn = get_connection()
    rows = conn.execute("SELECT * FROM recurring_transactions WHERE active=1").fetchall()
    for row in rows:
        next_date = datetime.strptime(row["next_date"], "%Y-%m-%d").date()
        while next_date <= today:
            conn.execute(
                "INSERT INTO transactions(date, type, category, amount, description, account_id) VALUES (?, ?, ?, ?, ?, ?)",
                (next_date.strftime("%Y-%m-%d"), row["type"], row["category"], row["amount"], row["description"], row["account_id"]),
            )
            if row["frequency"] == "Weekly":
                next_date += timedelta(days=7)
            else:
                month = next_date.month + 1
                year = next_date.year
                if month == 13:
                    month = 1
                    year += 1
                day = min(next_date.day, 28)
                next_date = date(year, month, day)
            conn.execute("UPDATE recurring_transactions SET next_date=? WHERE id=?", (next_date.strftime("%Y-%m-%d"), row["id"]))
    conn.commit()
    conn.close()
