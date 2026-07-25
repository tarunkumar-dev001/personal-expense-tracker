import sqlite3
import pandas as pd
import matplotlib.pyplot as plt
import streamlit as st
import datetime

DB_NAME = "expenses.db"


def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT NOT NULL,
            type TEXT NOT NULL,
            category TEXT NOT NULL,
            amount REAL NOT NULL,
            description TEXT NOT NULL
        )
        """
    )
    conn.commit()
    conn.close()


def add_transaction(date_value, transaction_type, category, amount, description):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO transactions (date, type, category, amount, description) VALUES (?, ?, ?, ?, ?)",
        (date_value, transaction_type, category, amount, description),
    )
    conn.commit()
    conn.close()


def delete_transaction(transaction_id):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM transactions WHERE id = ?", (transaction_id,))
    conn.commit()
    conn.close()


def get_all_transactions():
    conn = sqlite3.connect(DB_NAME)
    df = pd.read_sql_query("SELECT * FROM transactions ORDER BY date DESC, id DESC", conn)
    conn.close()
    if df.empty:
        return df
    df["amount"] = pd.to_numeric(df["amount"], errors="coerce")
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    return df


def plot_expense_by_category(df):
    expense_df = df[df["type"] == "Expense"].copy()
    if expense_df.empty:
        fig, ax = plt.subplots(figsize=(5, 5))
        ax.text(0.5, 0.5, "No expense data yet", ha="center", va="center")
        ax.axis("off")
        return fig

    category_totals = expense_df.groupby("category")["amount"].sum().sort_values(ascending=False)
    labels = category_totals.index.tolist()
    sizes = category_totals.values.tolist()

    fig, ax = plt.subplots(figsize=(6, 6))
    ax.pie(
        sizes,
        labels=labels,
        autopct="%1.1f%%",
        startangle=90,
        wedgeprops={"edgecolor": "white", "linewidth": 1},
    )
    ax.set_title("Expenses by Category")
    ax.axis("equal")
    return fig


def plot_income_vs_expense(df):
    if df.empty:
        fig, ax = plt.subplots(figsize=(6, 3))
        ax.text(0.5, 0.5, "No data available", ha="center", va="center")
        ax.axis("off")
        return fig

    income_total = df.loc[df["type"] == "Income", "amount"].sum()
    expense_total = df.loc[df["type"] == "Expense", "amount"].sum()

    fig, ax = plt.subplots(figsize=(6, 3))
    categories = ["Income", "Expenses"]
    values = [income_total, expense_total]
    colors = ["#2ecc71", "#e74c3c"]
    ax.bar(categories, values, color=colors)
    ax.set_title("Income vs Expenses")
    ax.set_ylabel("Amount")
    for bar, value in zip(ax.patches, values):
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height(), f"{value:.0f}", ha="center", va="bottom")
    return fig


st.set_page_config(page_title="Personal Expense Tracker & Visualizer", page_icon="💳", layout="wide")
init_db()

st.title("💳 Personal Expense Tracker & Visualizer")

page = st.sidebar.radio(
    "Navigation",
    ["Dashboard", "Add / Manage Transactions", "Export Data"],
    index=0,
)

transactions_df = get_all_transactions()

if page == "Dashboard":
    total_income = transactions_df.loc[transactions_df["type"] == "Income", "amount"].sum()
    total_expenses = transactions_df.loc[transactions_df["type"] == "Expense", "amount"].sum()
    net_balance = total_income - total_expenses

    col1, col2, col3 = st.columns(3)
    col1.metric("Total Income", f"${total_income:,.2f}")
    col2.metric("Total Expenses", f"${total_expenses:,.2f}")
    col3.metric("Net Balance", f"${net_balance:,.2f}")

    chart_col1, chart_col2 = st.columns(2)
    with chart_col1:
        st.pyplot(plot_expense_by_category(transactions_df))
    with chart_col2:
        st.pyplot(plot_income_vs_expense(transactions_df))

    st.subheader("Recent Transactions")
    if not transactions_df.empty:
        recent_df = transactions_df.head(10).copy()
        recent_df["date"] = recent_df["date"].dt.strftime("%Y-%m-%d")
        st.dataframe(recent_df, use_container_width=True)
    else:
        st.info("No transactions recorded yet.")

elif page == "Add / Manage Transactions":
    st.subheader("Add New Transaction")
    left_col, right_col = st.columns([1.2, 1.0])

    with left_col:
        with st.form("add_transaction_form", clear_on_submit=True):
            entry_date = st.date_input("Date", datetime.date.today())
            transaction_type = st.selectbox("Type", ["Expense", "Income"])
            if transaction_type == "Expense":
                categories = ["Food", "Rent", "Transport", "Utilities", "Entertainment", "Health", "Shopping", "Others"]
            else:
                categories = ["Salary", "Freelance", "Business", "Investment", "Gift", "Refund", "Others"]
            category = st.selectbox("Category", categories)
            amount = st.number_input("Amount", min_value=0.0, step=0.01)
            description = st.text_area("Description")
            submitted = st.form_submit_button("Add Transaction")
            if submitted:
                if description.strip():
                    add_transaction(
                        entry_date.strftime("%Y-%m-%d"),
                        transaction_type,
                        category,
                        amount,
                        description.strip(),
                    )
                    st.success("Transaction added successfully!")
                    st.rerun()
                else:
                    st.warning("Please enter a description.")

    with right_col:
        st.subheader("Manage Transactions")
        if transactions_df.empty:
            st.info("No transactions to manage.")
        else:
            st.dataframe(transactions_df[["id", "date", "type", "category", "amount", "description"]], use_container_width=True)
            delete_id = st.number_input("Transaction ID to Delete", min_value=1, step=1)
            if st.button("Delete Selected Transaction"):
                delete_transaction(int(delete_id))
                st.success("Transaction deleted successfully!")
                st.rerun()

else:
    st.subheader("Export Data")
    if transactions_df.empty:
        st.info("No transactions available to export.")
    else:
        st.dataframe(transactions_df, use_container_width=True)
        csv = transactions_df.to_csv(index=False)
        st.download_button(
            label="Download CSV",
            data=csv,
            file_name="transactions.csv",
            mime="text/csv",
        )
