import os
import sys


def get_data_dir():
    # Allow override via environment variable
    env = os.environ.get('FINANCIALFLOW_DATA_DIR') or os.environ.get('FINFLOW_DATA_DIR')
    if env:
        os.makedirs(env, exist_ok=True)
        return env

    # If running as a bundled executable (PyInstaller), prefer executable dir
    if getattr(sys, 'frozen', False):
        base = os.path.dirname(sys.executable)
    else:
        base = os.path.dirname(__file__)

    candidate = os.path.join(base, 'data')

    # Platform-specific user data directory
    if sys.platform == 'darwin':
        user = os.path.expanduser('~/Library/Application Support/FinancialFlow')
    elif sys.platform == 'win32':
        user = os.path.join(os.environ.get('APPDATA', os.path.expanduser('~')), 'FinancialFlow')
    else:
        user = os.path.join(os.environ.get('XDG_DATA_HOME', os.path.expanduser('~/.local/share')), 'financialflow')

    # Prefer candidate if it already contains a DB (developer workflow), otherwise use user dir
    if os.path.exists(os.path.join(candidate, 'financialflow.db')):
        os.makedirs(candidate, exist_ok=True)
        return candidate

    os.makedirs(user, exist_ok=True)
    return user


DATA_DIR = get_data_dir()
DB_DIR = DATA_DIR
DB_PATH = os.path.join(DB_DIR, 'financialflow.db')
