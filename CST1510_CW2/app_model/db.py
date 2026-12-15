import sqlite3
from pathlib import Path

DB_PATH = Path("C:\\Users\\svija\\Downloads\\CST1510_CW2\\DATA\\app.db").parent.parent / "DATA" / "app.db"


def connect_database(path=DB_PATH):
    path.parent.mkdir(exist_ok=True)
    return sqlite3.connect(path)
