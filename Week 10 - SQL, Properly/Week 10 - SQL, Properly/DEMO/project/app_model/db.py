import sqlite3
from pathlib import Path


DB_PATH = Path(__file__).resolve().parent.parent / "DATA" / "app.db"


def connect_database(path=DB_PATH):
    """Connect to the SQLite database."""
    path = Path(path)

    path.parent.mkdir(parents=True, exist_ok=True)

    conn = sqlite3.connect(path)

    return conn