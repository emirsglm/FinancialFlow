import os
import sqlite3

from app import app, DB_PATH
from db_init import init_db


def setup_module(module):
    # ensure a clean DB for tests
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)
    init_db()


def test_balance_calculation():
    # insert two transactions: income 100000 cents, expense 250 cents
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO transactions (transaction_date, description, amount, type, completed) VALUES (?,?,?,?,?)",
        ("2025-11-20", "Salary", 100000, "Income", 1),
    )
    cur.execute(
        "INSERT INTO transactions (transaction_date, description, amount, type, completed) VALUES (?,?,?,?,?)",
        ("2025-11-21", "Coffee", 250, "Expense", 1),
    )
    conn.commit()
    conn.close()

    client = app.test_client()
    resp = client.get("/")
    assert resp.status_code == 200
    data = resp.get_json()
    assert data["transactions_count"] == 2
    assert data["actual_balance_cents"] == 100000 - 250
