"""Initialize the local SQLite database with the schema from PRD.md.

Usage:
  python db_init.py

This creates `data/financialflow.db` with `transactions` and `targets` tables.
"""
import os
import sqlite3

from config import DB_DIR, DB_PATH

BASE_DIR = os.path.dirname(__file__)


SCHEMA = [
    """
    CREATE TABLE IF NOT EXISTS transactions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        transaction_date TEXT NOT NULL,
        description TEXT,
        location TEXT,
        amount INTEGER NOT NULL,
        type TEXT CHECK(type IN ('Income','Expense')) NOT NULL,
        method TEXT,
        completed INTEGER NOT NULL DEFAULT 0
    );
    """,
    """
    CREATE TABLE IF NOT EXISTS targets (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        date TEXT NOT NULL,
        target INTEGER NOT NULL
    );
    """,
]


def init_db(path=DB_PATH):
    os.makedirs(DB_DIR, exist_ok=True)
    conn = sqlite3.connect(path)
    cur = conn.cursor()
    for stmt in SCHEMA:
        cur.executescript(stmt)
    conn.commit()
    conn.close()


if __name__ == "__main__":
    init_db()
    print(f"Initialized database at {DB_PATH}")
