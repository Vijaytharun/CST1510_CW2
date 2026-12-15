
import sqlite3
import bcrypt
from pathlib import Path


def generate_hash(password):
    """Generate a secure bcrypt password hash."""
    return bcrypt.hashpw(
        password.encode("utf-8"),
        bcrypt.gensalt()
    ).decode("utf-8")


def is_valid_hash(password, hashed):
    """Check whether a password matches its hash."""
    try:
        return bcrypt.checkpw(
            password.encode("utf-8"),
            hashed.encode("utf-8")
        )
    except (ValueError, TypeError):
        return False


def add_user(conn, username, password_hash, role="user"):
    """Insert a user into the database."""
    conn.execute(
        """
        INSERT INTO users (username, password_hash, role)
        VALUES (?, ?, ?)
        """,
        (username, password_hash, role)
    )
    conn.commit()


def get_user(conn, username):
    """Retrieve one user by username."""
    return conn.execute(
        """
        SELECT id, username, password_hash, role
        FROM users
        WHERE username = ? COLLATE NOCASE
        """,
        (username.strip(),)
    ).fetchone()


def get_all_users(conn):
    """Retrieve all registered users."""
    return conn.execute(
        "SELECT id, username, role FROM users ORDER BY id"
    ).fetchall()


def update_role(conn, username, new_role):
    """Update a user's role."""
    cursor = conn.execute(
        "UPDATE users SET role = ? WHERE username = ? COLLATE NOCASE",
        (new_role, username)
    )
    conn.commit()
    return cursor.rowcount


def delete_user(conn, username):
    """Delete a user by username."""
    cursor = conn.execute(
        "DELETE FROM users WHERE username = ? COLLATE NOCASE",
        (username,)
    )
    conn.commit()
    return cursor.rowcount


def register_user(conn, username, password, role="user"):
    """Register a user. Returns (success, message)."""
    if not isinstance(username, str) or not isinstance(password, str):
        return False, "Invalid username or password."

    username = username.strip()

    if not username:
        return False, "Username cannot be empty."

    if len(password) < 8:
        return False, "Password must be at least 8 characters."

    if get_user(conn, username) is not None:
        return False, "Username already exists."

    password_hash = generate_hash(password)

    try:
        add_user(conn, username, password_hash, role)
        return True, "Registration successful."
    except sqlite3.IntegrityError:
        return False, "Username already exists."


def login_user(conn, username, password):
    """Authenticate a user. Returns (success, message)."""
    if not isinstance(username, str) or not isinstance(password, str):
        return False, "Invalid username or password."

    user = get_user(conn, username.strip())

    if user is None:
        return False, "Invalid username or password."

    if is_valid_hash(password, user[2]):
        return True, "Login successful."

    return False, "Invalid username or password."


def migrate_users_file(conn, path):
    """Migrate username,password-hash pairs from a text file."""
    path = Path(path)

    if not path.exists():
        return 0

    migrated = 0

    with path.open("r", encoding="utf-8") as file:
        for line in file:
            line = line.strip()

            if not line or "," not in line:
                continue

            username, password_hash = line.split(",", 1)

            username = username.strip()
            password_hash = password_hash.strip()

            if not username or not password_hash:
                continue

            if get_user(conn, username) is not None:
                continue

            try:
                add_user(conn, username, password_hash)
                migrated += 1
            except sqlite3.IntegrityError:
                continue

    return migrated
