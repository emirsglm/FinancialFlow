# Packaging notes

This project targets single-file executables (PyInstaller recommended) as described in `PRD.md`.

Example (macOS) to build a one-file binary:

```bash
# Ensure you're in the project's virtualenv where dependencies are installed
pip install pyinstaller
pyinstaller --onefile app.py --name financialflow
```

Notes:
- `app.py` is the Flask entrypoint used for dev. For production builds you may want a small WSGI wrapper that creates the app without `debug=True`.
- Cross-compiling for Windows from macOS is non-trivial. Build on the target platform or use CI runners for each OS.
- Include `data/` in packaging decisions: the SQLite DB is user data and should be external to the binary; the binary should look for `data/financialflow.db` next to the executable or in a platform-appropriate user data directory.

Recommended follow-ups:
- Add a `pyinstaller.spec` that bundles static assets (if/when added) and configures a runtime path for `data/`.
- Add CI steps to produce macOS and Windows artifacts.
