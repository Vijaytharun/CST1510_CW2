
import csv
from pathlib import Path
import pandas as pd


def _quote_ident(name):
    """Safely quote a SQLite table or column name."""
    return '"' + str(name).replace('"', '""') + '"'


def _validate_column(conn, column, table_name="records"):
    """Check whether a column exists in the selected table."""
    valid_columns = set(get_columns(conn, table_name))

    if column not in valid_columns:
        raise ValueError(f"Invalid column name: {column}")


def load_csv(conn, csv_path, table_name="records"):
    """Load CSV data into the database."""
    path = Path(csv_path)

    with path.open("r", encoding="utf-8", newline="") as file:
        reader = csv.DictReader(file)
        rows = list(reader)
        columns = reader.fieldnames

    if not columns or not rows:
        return 0

    table = _quote_ident(table_name)

    # Create the table if it does not exist.
    conn.execute(
        f"CREATE TABLE IF NOT EXISTS {table} "
        "(id INTEGER PRIMARY KEY AUTOINCREMENT)"
    )

    # Add any CSV columns that are missing.
    existing_columns = set(get_columns(conn, table_name))

    for column in columns:
        if column not in existing_columns:
            conn.execute(
                f"ALTER TABLE {table} "
                f"ADD COLUMN {_quote_ident(column)} TEXT"
            )

    # Insert CSV rows.
    column_sql = ", ".join(_quote_ident(col) for col in columns)
    placeholders = ", ".join("?" for _ in columns)

    sql = (
        f"INSERT INTO {table} ({column_sql}) "
        f"VALUES ({placeholders})"
    )

    values = [
        [row.get(column) for column in columns]
        for row in rows
    ]

    conn.executemany(sql, values)
    conn.commit()

    return len(values)


def count_records(conn, table_name="records"):
    """Return the number of records in a table."""
    table = _quote_ident(table_name)

    result = conn.execute(
        f"SELECT COUNT(*) FROM {table}"
    ).fetchone()

    return result[0] if result else 0


def get_columns(conn, table_name="records"):
    """Return all column names in a table."""
    table = _quote_ident(table_name)

    cursor = conn.execute(
        f"PRAGMA table_info({table})"
    )

    return [column[1] for column in cursor.fetchall()]


def get_all_records(conn, table_name="records"):
    """Retrieve all records as a pandas DataFrame."""
    table = _quote_ident(table_name)

    df = pd.read_sql_query(
        f"SELECT rowid AS row_id, * FROM {table}",
        conn
    )

    # Convert numeric columns where possible.
    for column in df.columns:
        if column == "row_id":
            continue

        converted = pd.to_numeric(df[column], errors="coerce")

        original_count = df[column].notna().sum()

        if original_count > 0 and converted.notna().sum() == original_count:
            df[column] = converted

    return df


def search_records(conn, column, term, table_name="records"):
    """Search records using a selected column and search term."""
    _validate_column(conn, column, table_name)

    df = get_all_records(conn, table_name)

    matches = df[column].astype(str).str.contains(
        str(term),
        case=False,
        na=False,
        regex=False
    )

    return df[matches]


def add_record(conn, data_dict, table_name="records"):
    """Insert a new record into the database."""
    if not data_dict:
        raise ValueError("Record data cannot be empty.")

    table = _quote_ident(table_name)
    existing_columns = set(get_columns(conn, table_name))

    # Add missing columns if necessary.
    for column in data_dict:
        if column not in existing_columns:
            conn.execute(
                f"ALTER TABLE {table} "
                f"ADD COLUMN {_quote_ident(column)} TEXT"
            )

    columns = list(data_dict.keys())

    column_sql = ", ".join(
        _quote_ident(column) for column in columns
    )

    placeholders = ", ".join("?" for _ in columns)

    values = [data_dict[column] for column in columns]

    cursor = conn.execute(
        f"INSERT INTO {table} ({column_sql}) "
        f"VALUES ({placeholders})",
        values
    )

    conn.commit()

    return cursor.lastrowid


def update_record(conn, record_id, column_or_dict, value=None,
                  table_name="records"):
    """Update an existing record."""
    updates = (
        column_or_dict
        if isinstance(column_or_dict, dict)
        else {column_or_dict: value}
    )

    if not updates:
        raise ValueError("Update data cannot be empty.")

    for column in updates:
        _validate_column(conn, column, table_name)

    table = _quote_ident(table_name)

    assignments = ", ".join(
        f"{_quote_ident(column)} = ?"
        for column in updates
    )

    values = list(updates.values()) + [record_id]

    cursor = conn.execute(
        f"UPDATE {table} SET {assignments} WHERE rowid = ?",
        values
    )

    conn.commit()

    return cursor.rowcount


def delete_record(conn, record_id, table_name="records"):
    """Delete a record using its row ID."""
    table = _quote_ident(table_name)

    cursor = conn.execute(
        f"DELETE FROM {table} WHERE rowid = ?",
        (record_id,)
    )

    conn.commit()

    return cursor.rowcount
