import csv
from pathlib import Path
import pandas as pd


def _quote_ident(name):
    return '"' + str(name).replace('"', '""') + '"'


def _validate_column(conn, column, table_name="records"):
    valid_cols = set(get_columns(conn, table_name))
    if column not in valid_cols:
        raise ValueError(f"Invalid column name: {column}")


def load_csv(conn, csv_path, table_name="records"):
    path = Path(csv_path)
    with path.open(mode="r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        rows = list(reader)
    if not rows:
        return 0

    columns = list(rows[0].keys())
    col_defs = ", ".join([f"{_quote_ident(c)} TEXT" for c in columns])
    conn.execute(f"CREATE TABLE IF NOT EXISTS {_quote_ident(table_name)} ({col_defs})")

    placeholders = ", ".join(["?"] * len(columns))
    col_sql = ", ".join([_quote_ident(c) for c in columns])
    sql = f"INSERT INTO {_quote_ident(table_name)} ({col_sql}) VALUES ({placeholders})"
    values = [[row.get(c) for c in columns] for row in rows]

    conn.executemany(sql, values)
    conn.commit()
    return len(values)


def count_records(conn, table_name="records"):
    row = conn.execute(f"SELECT COUNT(*) FROM {_quote_ident(table_name)}").fetchone()
    return row[0] if row else 0


def get_columns(conn, table_name="records"):
    cursor = conn.execute(f"PRAGMA table_info({_quote_ident(table_name)})")
    return [col[1] for col in cursor.fetchall()]


def get_all_records(conn, table_name="records"):
    cols = get_columns(conn, table_name)
    if "row_id" in cols:
        df = pd.read_sql_query(f"SELECT * FROM {_quote_ident(table_name)}", conn)
    else:
        df = pd.read_sql_query(f"SELECT rowid AS row_id, * FROM {_quote_ident(table_name)}", conn)

    for col in df.columns:
        if col == "row_id":
            continue
        converted = pd.to_numeric(df[col], errors="coerce")
        orig_non_null = df[col].notna().sum()
        if orig_non_null > 0 and converted.notna().sum() == orig_non_null:
            df[col] = converted
    return df


def search_records(conn, column, term, table_name="records"):
    _validate_column(conn, column, table_name)
    df = get_all_records(conn, table_name)
    mask = df[column].astype(str).str.contains(str(term), case=False, na=False)
    return df[mask]


def add_record(conn, data_dict, table_name="records"):
    existing = set(get_columns(conn, table_name))
    for col in data_dict:
        if col not in existing:
            conn.execute(f"ALTER TABLE {_quote_ident(table_name)} ADD COLUMN {_quote_ident(col)} TEXT")
            existing.add(col)

    columns = list(data_dict.keys())
    placeholders = ", ".join(["?"] * len(columns))
    col_sql = ", ".join([_quote_ident(c) for c in columns])
    cursor = conn.execute(
        f"INSERT INTO {_quote_ident(table_name)} ({col_sql}) VALUES ({placeholders})",
        [data_dict[c] for c in columns],
    )
    conn.commit()
    return cursor.lastrowid


def update_record(conn, record_id, column_or_dict, value=None, table_name="records"):
    updates = column_or_dict if isinstance(column_or_dict, dict) else {column_or_dict: value}
    for col in updates:
        _validate_column(conn, col, table_name)
    assignments = ", ".join([f"{_quote_ident(c)} = ?" for c in updates.keys()])
    values = list(updates.values()) + [record_id]
    cursor = conn.execute(
        f"UPDATE {_quote_ident(table_name)} SET {assignments} WHERE rowid = ?",
        values,
    )
    conn.commit()
    return cursor.rowcount


def delete_record(conn, record_id, table_name="records"):
    cursor = conn.execute(
        f"DELETE FROM {_quote_ident(table_name)} WHERE rowid = ?",
        (record_id,),
    )
    conn.commit()
    return cursor.rowcount
