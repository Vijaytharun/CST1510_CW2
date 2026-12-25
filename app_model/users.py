import sqlite3
import bcrypt
from pathlib import Path


def generate_hash(password):
    return bcrypt.hashpw(
        password.encode("utf-8"),
        bcrypt.gensalt()
    ).decode("utf-8")


def is_valid_hash(password, hashed):
    try:
        return bcrypt.checkpw(
            password.encode("utf-8"),
            hashed.encode("utf-8")
        )
    except (ValueError, TypeError):
        return False

class User:
    """One user account."""

    def __init__(self, username, role="user", password_hash=""):
        self.username = username
        self.role = role
        self.password_hash = password_hash

    def set_password(self, password):
        self.password_hash = generate_hash(password)

    def check_password(self, password):
        return is_valid_hash(password, self.password_hash)


def add_user(conn, username, password_hash, role="user"):
    conn.execute(
        "INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)",
        (username, password_hash, role)
    )
    conn.commit()


def get_user(conn, username):
    return conn.execute(
        """
        SELECT id, username, password_hash, role
        FROM users
        WHERE username = ? COLLATE NOCASE
        """,
        (username.strip(),)
    ).fetchone()


def get_all_users(conn):
    return conn.execute(
        "SELECT id, username, role FROM users ORDER BY id"
    ).fetchall()


def update_role(conn, username, new_role):
    cursor = conn.execute(
        "UPDATE users SET role = ? WHERE username = ? COLLATE NOCASE",
        (new_role, username)
    )
    conn.commit()
    return cursor.rowcount


def delete_user(conn, username):
    cursor = conn.execute(
        "DELETE FROM users WHERE username = ? COLLATE NOCASE",
        (username,)
    )
    conn.commit()
    return cursor.rowcount


def register_user(conn, username, password, role="user"):
    if not isinstance(username, str) or not isinstance(password, str):
        return False, "Invalid username or password."

    username = username.strip()

    if not username:
        return False, "Username cannot be empty."

    if len(password) < 8:
        return False, "Password must be at least 8 characters."

    if get_user(conn, username) is not None:
        return False, "Username already exists."

    try:
        user = User(username, role)
        user.set_password(password)
        add_user(conn, user.username, user.password_hash, user.role)
        return True, "Registration successful."
    except sqlite3.IntegrityError:
        return False, "Username already exists."


def login_user(conn, username, password):
    if not isinstance(username, str) or not isinstance(password, str):
        return False, "Invalid username or password."

    user = get_user(conn, username.strip())

    if user is None:
        return False, "Invalid username or password."

    account = User(user[1], user[3], user[2])
    if account.check_password(password):
        return True, "Login successful."

    return False, "Invalid username or password."


def migrate_users_file(conn, path):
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
