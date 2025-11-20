import os
import sqlite3

from app import app, DB_PATH
from db_init import init_db


def setup_function(module):
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)
    init_db()


def test_targets_crud():
    client = app.test_client()
    # create
    r = client.post('/api/targets', json={'date': '2025-11', 'target': 50000})
    assert r.status_code == 201
    tid = r.get_json()['id']

    # list
    r = client.get('/api/targets')
    assert r.status_code == 200
    items = r.get_json()
    assert any(int(it['id']) == tid for it in items)

    # update
    r = client.put(f'/api/targets/{tid}', json={'target': 60000})
    assert r.status_code == 200
    # verify
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute('SELECT target FROM targets WHERE id=?', (tid,))
    row = cur.fetchone()
    conn.close()
    assert row[0] == 60000

    # delete
    r = client.delete(f'/api/targets/{tid}')
    assert r.status_code == 200
    assert r.get_json().get('deleted') == 1
