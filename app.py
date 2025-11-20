import os
import sqlite3
from flask import Flask, g, jsonify
from flask import request, send_from_directory
from config import DB_DIR, DB_PATH

BASE_DIR = os.path.dirname(__file__)

app = Flask(__name__)


def get_db():
    db = getattr(g, "_database", None)
    if db is None:
        os.makedirs(DB_DIR, exist_ok=True)
        db = g._database = sqlite3.connect(DB_PATH)
        db.row_factory = sqlite3.Row
    return db


@app.teardown_appcontext
def close_connection(exception):
    db = getattr(g, "_database", None)
    if db is not None:
        db.close()


@app.route("/health")
def health():
    return jsonify({"status": "ok"})


@app.route("/")
def index():
    db = get_db()
    cur = db.cursor()
    # Ensure tables may exist; if not, return minimal info
    try:
        cur.execute("SELECT COUNT(*) as c FROM transactions")
        tx_count = cur.fetchone()[0]
    except Exception:
        tx_count = 0

    try:
        cur.execute("SELECT SUM(amount) as total FROM transactions WHERE completed=1 AND type='Income'")
        income = cur.fetchone()[0] or 0
        cur.execute("SELECT SUM(amount) as total FROM transactions WHERE completed=1 AND type='Expense'")
        expense = cur.fetchone()[0] or 0
    except Exception:
        income = 0
        expense = 0

    actual_balance = int(income) - int(expense)

    # Projected balance includes pending (completed=0) transactions
    try:
        cur.execute("SELECT SUM(amount) as total FROM transactions WHERE completed=0 AND type='Income'")
        pending_income = cur.fetchone()[0] or 0
        cur.execute("SELECT SUM(amount) as total FROM transactions WHERE completed=0 AND type='Expense'")
        pending_expense = cur.fetchone()[0] or 0
    except Exception:
        pending_income = 0
        pending_expense = 0

    projected_balance = actual_balance + (int(pending_income) - int(pending_expense))

    return jsonify({
        "transactions_count": tx_count,
        "actual_balance_cents": actual_balance,
        "projected_balance_cents": projected_balance,
        "db_path": DB_PATH,
    })


# Serve static frontend (single-page app)
@app.route('/static/<path:filename>')
def static_files(filename):
    return send_from_directory(os.path.join(BASE_DIR, 'static'), filename)


# API endpoints for CRUD operations
@app.route('/api/transactions', methods=['GET'])
def list_transactions():
    db = get_db()
    cur = db.cursor()
    month = request.args.get('month')  # YYYY-MM
    if month:
        # match YYYY-MM-*
        like = f"{month}-%"
        cur.execute("SELECT * FROM transactions WHERE transaction_date LIKE ? ORDER BY transaction_date DESC, id DESC", (like,))
    else:
        cur.execute("SELECT * FROM transactions ORDER BY transaction_date DESC, id DESC")
    rows = [dict(r) for r in cur.fetchall()]
    return jsonify(rows)


@app.route('/api/summary', methods=['GET'])
def summary():
    """Return actual and projected balance for a given month (query param month=YYYY-MM).
    If month is not provided, compute for all time."""
    db = get_db()
    cur = db.cursor()
    month = request.args.get('month')
    if month:
        like = f"{month}-%"
        cur.execute("SELECT SUM(amount) as total FROM transactions WHERE completed=1 AND type='Income' AND transaction_date LIKE ?", (like,))
        income = cur.fetchone()[0] or 0
        cur.execute("SELECT SUM(amount) as total FROM transactions WHERE completed=1 AND type='Expense' AND transaction_date LIKE ?", (like,))
        expense = cur.fetchone()[0] or 0
        cur.execute("SELECT SUM(amount) as total FROM transactions WHERE completed=0 AND type='Income' AND transaction_date LIKE ?", (like,))
        pending_income = cur.fetchone()[0] or 0
        cur.execute("SELECT SUM(amount) as total FROM transactions WHERE completed=0 AND type='Expense' AND transaction_date LIKE ?", (like,))
        pending_expense = cur.fetchone()[0] or 0
    else:
        cur.execute("SELECT SUM(amount) as total FROM transactions WHERE completed=1 AND type='Income'")
        income = cur.fetchone()[0] or 0
        cur.execute("SELECT SUM(amount) as total FROM transactions WHERE completed=1 AND type='Expense'")
        expense = cur.fetchone()[0] or 0
        cur.execute("SELECT SUM(amount) as total FROM transactions WHERE completed=0 AND type='Income'")
        pending_income = cur.fetchone()[0] or 0
        cur.execute("SELECT SUM(amount) as total FROM transactions WHERE completed=0 AND type='Expense'")
        pending_expense = cur.fetchone()[0] or 0

    actual = int(income) - int(expense)
    projected = actual + (int(pending_income) - int(pending_expense))

    return jsonify({
        'actual_balance_cents': actual,
        'projected_balance_cents': projected,
    })


def validate_transaction_payload(data):
    # Minimal validation and defaults
    required = ['transaction_date', 'amount', 'type']
    for r in required:
        if r not in data:
            return False, f"Missing field: {r}"
    if data['type'] not in ('Income', 'Expense'):
        return False, "Invalid type"
    try:
        int(data['amount'])
    except Exception:
        return False, "amount must be integer cents"
    return True, None


@app.route('/api/transactions', methods=['POST'])
def create_transaction():
    payload = request.get_json() or {}
    ok, err = validate_transaction_payload(payload)
    if not ok:
        return jsonify({'error': err}), 400
    db = get_db()
    cur = db.cursor()
    cur.execute(
        "INSERT INTO transactions (transaction_date, description, location, amount, type, method, completed) VALUES (?,?,?,?,?,?,?)",
        (
            payload.get('transaction_date'),
            payload.get('description'),
            payload.get('location'),
            int(payload.get('amount')),
            payload.get('type'),
            payload.get('method'),
            1 if payload.get('completed') else 0,
        ),
    )
    db.commit()
    return jsonify({'id': cur.lastrowid}), 201


@app.route('/api/transactions/<int:tx_id>', methods=['PUT'])
def update_transaction(tx_id):
    payload = request.get_json() or {}
    db = get_db()
    cur = db.cursor()
    # Build update
    fields = []
    values = []
    updatable = ['transaction_date', 'description', 'location', 'amount', 'type', 'method', 'completed']
    for k in updatable:
        if k in payload:
            fields.append(f"{k} = ?")
            if k == 'amount':
                values.append(int(payload[k]))
            elif k == 'completed':
                values.append(1 if payload[k] else 0)
            else:
                values.append(payload[k])
    if not fields:
        return jsonify({'error': 'no updatable fields provided'}), 400
    values.append(tx_id)
    sql = f"UPDATE transactions SET {', '.join(fields)} WHERE id = ?"
    cur.execute(sql, values)
    db.commit()
    return jsonify({'updated': cur.rowcount})


@app.route('/api/transactions/<int:tx_id>', methods=['DELETE'])
def delete_transaction(tx_id):
    db = get_db()
    cur = db.cursor()
    cur.execute("DELETE FROM transactions WHERE id = ?", (tx_id,))
    db.commit()
    return jsonify({'deleted': cur.rowcount})


@app.route('/api/targets', methods=['GET'])
def list_targets():
    db = get_db()
    cur = db.cursor()
    cur.execute("SELECT * FROM targets ORDER BY date DESC")
    rows = [dict(r) for r in cur.fetchall()]
    return jsonify(rows)


@app.route('/api/targets', methods=['POST'])
def create_target():
    payload = request.get_json() or {}
    if 'date' not in payload or 'target' not in payload:
        return jsonify({'error': 'date and target required'}), 400
    db = get_db()
    cur = db.cursor()
    cur.execute("INSERT INTO targets (date, target) VALUES (?,?)", (payload['date'], int(payload['target'])))
    db.commit()
    return jsonify({'id': cur.lastrowid}), 201


@app.route('/api/targets/<int:target_id>', methods=['PUT'])
def update_target(target_id):
    payload = request.get_json() or {}
    if 'target' not in payload and 'date' not in payload:
        return jsonify({'error': 'nothing to update'}), 400
    db = get_db()
    cur = db.cursor()
    fields = []
    values = []
    if 'date' in payload:
        fields.append('date = ?')
        values.append(payload['date'])
    if 'target' in payload:
        fields.append('target = ?')
        values.append(int(payload['target']))
    values.append(target_id)
    sql = f"UPDATE targets SET {', '.join(fields)} WHERE id = ?"
    cur.execute(sql, values)
    db.commit()
    return jsonify({'updated': cur.rowcount})


@app.route('/api/targets/<int:target_id>', methods=['DELETE'])
def delete_target(target_id):
    db = get_db()
    cur = db.cursor()
    cur.execute('DELETE FROM targets WHERE id = ?', (target_id,))
    db.commit()
    return jsonify({'deleted': cur.rowcount})


if __name__ == "__main__":
    # Helpful for quick local runs: `python app.py`
    app.run(debug=True, host="127.0.0.1", port=5000)
