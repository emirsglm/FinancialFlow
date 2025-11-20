import os
import sqlite3

from db_init import init_db

from app import DB_PATH


def setup_function(func):
    # ensure a clean DB for each test
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)
    init_db()


def test_pending_vs_completed_projection():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    # completed income 1000, completed expense 400
    cur.execute("INSERT INTO transactions (transaction_date, description, amount, type, completed) VALUES (?,?,?,?,?)",
                ("2025-11-01", "Salary", 100000, "Income", 1))
    cur.execute("INSERT INTO transactions (transaction_date, description, amount, type, completed) VALUES (?,?,?,?,?)",
                ("2025-11-02", "Groceries", 40000, "Expense", 1))
    # pending income 500, pending expense 200
    cur.execute("INSERT INTO transactions (transaction_date, description, amount, type, completed) VALUES (?,?,?,?,?)",
                ("2025-12-01", "Bonus", 50000, "Income", 0))
    cur.execute("INSERT INTO transactions (transaction_date, description, amount, type, completed) VALUES (?,?,?,?,?)",
                ("2025-12-02", "Planned Purchase", 20000, "Expense", 0))
    conn.commit()

    # compute actual and projected
    cur.execute("SELECT SUM(amount) FROM transactions WHERE completed=1 AND type='Income'")
    income = cur.fetchone()[0] or 0
    cur.execute("SELECT SUM(amount) FROM transactions WHERE completed=1 AND type='Expense'")
    expense = cur.fetchone()[0] or 0
    actual = int(income) - int(expense)

    cur.execute("SELECT SUM(amount) FROM transactions WHERE completed=0 AND type='Income'")
    p_income = cur.fetchone()[0] or 0
    cur.execute("SELECT SUM(amount) FROM transactions WHERE completed=0 AND type='Expense'")
    p_expense = cur.fetchone()[0] or 0
    projected = actual + (int(p_income) - int(p_expense))

    assert actual == 100000 - 40000
    assert projected == actual + (50000 - 20000)


def test_targets_table_and_values():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    # insert a yearly target of 120000 cents
    cur.execute("INSERT INTO targets (date, target) VALUES (?,?)", ("2025", 120000))
    conn.commit()
    cur.execute("SELECT date, target FROM targets WHERE date='2025'")
    row = cur.fetchone()
    assert row is not None
    assert row[0] == '2025'
    assert row[1] == 120000
