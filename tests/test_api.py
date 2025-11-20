import os
import sqlite3

from app import app, DB_PATH
from db_init import init_db


def setup_function(module):
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)
    init_db()


def test_transactions_crud():
    client = app.test_client()

    # Create
    payload = {
        'transaction_date': '2025-11-20',
        'description': 'Test',
        'location': 'Home',
        'amount': 1234,
        'type': 'Expense',
        'method': 'Card',
        'completed': True,
    }
    r = client.post('/api/transactions', json=payload)
    assert r.status_code == 201
    data = r.get_json()
    tx_id = data['id']

    # Read list
    r = client.get('/api/transactions')
    assert r.status_code == 200
    items = r.get_json()
    assert any(int(it['id']) == tx_id for it in items)

    # Update
    r = client.put(f'/api/transactions/{tx_id}', json={'description': 'Updated', 'amount': 2000})
    assert r.status_code == 200

    # Verify update persisted
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute('SELECT description, amount FROM transactions WHERE id = ?', (tx_id,))
    row = cur.fetchone()
    conn.close()
    assert row[0] == 'Updated'
    assert row[1] == 2000

    # Delete
    r = client.delete(f'/api/transactions/{tx_id}')
    assert r.status_code == 200
    assert r.get_json().get('deleted') == 1


def test_summary_endpoint():
    client = app.test_client()
    # create two transactions in month 2025-11
    client.post('/api/transactions', json={
        'transaction_date': '2025-11-05', 'amount': 1000, 'type': 'Income', 'completed': True
    })
    client.post('/api/transactions', json={
        'transaction_date': '2025-11-06', 'amount': 250, 'type': 'Expense', 'completed': True
    })
    r = client.get('/api/summary?month=2025-11')
    assert r.status_code == 200
    data = r.get_json()
    assert data['actual_balance_cents'] == 1000 - 250
