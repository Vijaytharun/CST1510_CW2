def create_user_table(conn):
    """Create the users table."""
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE COLLATE NOCASE,
            password_hash TEXT NOT NULL,
            role TEXT DEFAULT 'user'
        )
        """
    )
    conn.commit()


def create_records_table(conn):
    """Create the records table."""
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS records (
            id INTEGER PRIMARY KEY AUTOINCREMENT
        )
        """
    )
    conn.commit()


def create_all_tables(conn):
    """Create all database tables."""
    create_user_table(conn)
    create_records_table(conn)