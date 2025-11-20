PY?=.venv
PY_BIN=$(PY)/bin

.PHONY: venv install init-db run test package clean

venv:
	python3 -m venv .venv
	. .venv/bin/activate && pip install --upgrade pip setuptools wheel pre-commit || true
	@echo "Created virtualenv at .venv"

install: venv
	. .venv/bin/activate && pip install -r requirements.txt
	. .venv/bin/activate && pre-commit install || true


format:
	. .venv/bin/activate && ruff check . --fix
	. .venv/bin/activate && black --fast .

init-db:
	. .venv/bin/activate && python db_init.py

run:
	@echo "Run the dev server: export FLASK_APP=app.py && flask run"

test:
	. .venv/bin/activate && pytest -q

package:
	@echo "See PACKAGING.md for packaging instructions (PyInstaller)."

clean:
	-rm -rf build dist __pycache__ .pytest_cache .venv
