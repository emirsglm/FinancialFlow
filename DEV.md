# Development quick start

Short commands to get the project running locally (macOS / zsh).

Create and activate a virtualenv:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Install and enable git hooks:

```bash
# pre-commit is included in requirements.txt; if not installed, run:
pip install pre-commit
pre-commit install
```

Initialize the local SQLite database (creates `data/financialflow.db`):

```bash
python db_init.py
```

Run the Flask dev server:

```bash
export FLASK_APP=app.py
flask run
# or: python app.py (starts with debug=True)
```

Health check:

```bash
curl http://127.0.0.1:5000/health
```

Run tests:

```bash
pytest -q
```

Notes:
- Database path: `data/financialflow.db` (per repo convention).
- Money amounts are stored as integer cents (see `PRD.md`).
