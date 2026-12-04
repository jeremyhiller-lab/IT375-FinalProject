import os
import sqlite3
from werkzeug.security import generate_password_hash

DB_PATH = os.environ.get("NOTES_DB_PATH", "notes.db")

DEFAULT_USERS = [
    ("student1", generate_password_hash("UserPass123!", method="pbkdf2:sha256"), "user"),
    ("admin1", generate_password_hash("AdminPass123!", method="pbkdf2:sha256"), "admin"),
]


def init_db(db_path: str = DB_PATH) -> None:
    conn = sqlite3.connect(db_path)
    try:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                role TEXT NOT NULL DEFAULT 'user'
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS notes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                title TEXT NOT NULL,
                body TEXT NOT NULL,
                FOREIGN KEY (user_id) REFERENCES users(id)
            )
            """
        )

        # Ensure existing notes tables get user_id if created before auth was added
        columns = [row[1] for row in conn.execute("PRAGMA table_info(notes)").fetchall()]
        if "user_id" not in columns:
            conn.execute("ALTER TABLE notes ADD COLUMN user_id INTEGER")

        for username, password_hash, role in DEFAULT_USERS:
            conn.execute(
                """
                INSERT OR IGNORE INTO users (username, password_hash, role)
                VALUES (?, ?, ?)
                """,
                (username, password_hash, role),
            )

        conn.commit()
    finally:
        conn.close()


if __name__ == "__main__":
    init_db()
    print(f"Database initialized at {DB_PATH}")