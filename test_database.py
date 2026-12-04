import os
import tempfile

import database


def setup_temp_database():
    temp_dir = tempfile.TemporaryDirectory()
    old_db_name = database.DB_NAME
    database.DB_NAME = os.path.join(temp_dir.name, "test.db")
    database.init_db()
    return temp_dir, old_db_name


def test_add_and_delete_transaction():
    temp_dir, old_db_name = setup_temp_database()
    try:
        database.add_transaction("2026-12-01", "Expense", "Food", 42.5, "Lunch", 1)
        transactions = database.get_all_transactions()
        assert len(transactions) == 1
        assert transactions.iloc[0]["amount"] == 42.5
        database.delete_transaction(int(transactions.iloc[0]["id"]))
        assert database.get_all_transactions().empty
    finally:
        database.DB_NAME = old_db_name
        temp_dir.cleanup()


def test_update_transaction():
    temp_dir, old_db_name = setup_temp_database()
    try:
        database.add_transaction("2026-12-01", "Income", "Salary", 1000, "Salary", 1)
        transaction_id = int(database.get_all_transactions().iloc[0]["id"])
        database.update_transaction(transaction_id, "2026-12-02", "Expense", "Rent", 500,
                                     "Updated rent", 1)
        transaction = database.get_all_transactions().iloc[0]
        assert transaction["type"] == "Expense"
        assert transaction["category"] == "Rent"
        assert transaction["amount"] == 500
    finally:
        database.DB_NAME = old_db_name
        temp_dir.cleanup()


def test_budget_and_goal():
    temp_dir, old_db_name = setup_temp_database()
    try:
        database.set_budget("2026-12", "Food", 300)
        assert database.get_budgets("2026-12")[0]["limit_amount"] == 300
        database.add_goal("Emergency fund", 5000, 500, "2027-12-01")
        goals = database.get_goals()
        assert len(goals) == 1
        database.add_goal_progress(goals[0]["id"], 250)
        assert database.get_goals()[0]["saved_amount"] == 750
    finally:
        database.DB_NAME = old_db_name
        temp_dir.cleanup()
