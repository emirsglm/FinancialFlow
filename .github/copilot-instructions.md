<!-- Copilot / AI agent instructions for the FinancialFlow repository -->
# FinancialFlow — Copilot Instructions

Purpose: Help AI coding agents be productive quickly by pointing to the project's decisions, constraints, and discoverable conventions.

- Primary sources: `PRD.md` (authoritative product decisions & data model) and `README.md` (project title).

Quick orientation
- Stack (as defined in `PRD.md`): Python backend — Flask (selected for this repo), Tailwind-based frontend, local SQLite for storage. Packaging target: single-file executables (PyInstaller or similar).
- App design philosophy: "Simple and Plain" — keyboard-first, minimal UI, zero-clutter on primary input screen.

Essential architecture & why
- Local-first desktop/web app: data stored in a local SQLite DB rather than remote services. This drives simple file-based data access patterns and backup/export features.
- Single-user, private usage: do not add multi-tenant/auth complexity unless explicitly introduced in a later phase.

Data model conventions (must follow)
- Money: store monetary values as integers in the lowest denomination (e.g., cents). Example: $123.45 -> 12345 in `Transactions.amount`.
- Transactions table fields (per `PRD.md`): ID, Transaction Date (YYYY-MM-DD), Payment/Collection (string), Location (string), Amount (integer cents), Type (enum: `Income` or `Expense`), Method (string), Completed (boolean).
- Targets: `Targets.date` is YYYY or YYYY-MM; `Targets.target` is integer cents.
- Recurring transactions: represent future occurrences as Pending (Completed = false) entries rather than deleting/virtualizing them.

UI & UX conventions to preserve
- Dashboard is the primary screen: show current month's transactions, header stats (Actual Cash, End-of-Month Projection).
- Pending vs Completed: Pending entries are visually muted (grayed) and are excluded from "Actual" sums; include them in Projected sums.
- Inline editing: edits save immediately on Enter or blur. Keep edit UX fast and keyboard-friendly.

Developer workflows (discoverable guidance)
- Entrypoint: `app.py` (Flask). To run locally set the `FLASK_APP` env var and run `flask run` from the repo root. Example (macOS/zsh):
  - `export FLASK_APP=app.py`
  - `flask run`
  - The SQLite DB is stored in the `data/` folder by convention: `data/financialflow.db`.
- Virtualenv best practice: create an isolated env and install dependencies from `requirements.txt` if present.
- Packaging: the PRD requires a single-file executable. Typical command to create a one-file binary:
  - `pyinstaller --onefile app.py` (adjust `app.py` to project entrypoint).
  - Build separately for macOS and Windows (cross-compilation is platform-specific).

Code & feature constraints to respect
- Mandatory: Preserve integer-based money storage (no floats). Any code that manipulates amounts must operate on integers.
- Mandatory: Keep the Dashboard/input screen free from non-essential controls and heavy charts. Charts and imports/exports belong to dedicated screens only.

Integration points & future hooks
- Inflation API: Phase 3+ feature; provide a fallback manual-input path if the remote API is unavailable.
- Investment hook: Phase 3+; treat transfer of "investment" items as an exportable record — don't perform external transfers automatically unless user consents and a secure API is added.

Search tips & concrete examples
- Read `PRD.md` for authoritative table/field names and enums.
- Example SQL insert matching conventions:
  - INSERT INTO transactions (transaction_date, description, location, amount, type, method, completed)
    VALUES ('2025-11-20','Lunch','Cafe',1250,'Expense','Card',1);

When editing or adding code
- Preserve the "Simple & Plain" UX. Small, well-contained changes are preferred over large UI rewrites.
- Add tests or small validation scripts when changing calculation logic (e.g., projecting balances). Focus on integer arithmetic tests that assert cents-level correctness.

If you can't find app code yet
- The PRD describes intended stack; if code is missing, prefer creating minimal scaffolding matching the PRD (a small Streamlit or Flask prototype) and include a local SQLite schema implementing `Transactions` and `Targets` as described.

Where to look first
- `PRD.md` — product constraints, database schema, and mandatory rules (money-as-integers, zero-clutter).
- `README.md` — project title and quick project-level context.

Questions for the maintainer
- Preferred framework (Flask or Streamlit)? The PRD lists both — pick one and document the chosen entrypoint.
- Where should the local SQLite DB file live by convention (project root `.db`, `data/` folder, or user home)? Documenting the path helps avoid accidental data loss.

If you change this file
- Keep it short: this doc aims for 20–50 lines of actionable, repo-specific rules. Preserve the mandatory rules block and examples.

-- End of Copilot instructions --
