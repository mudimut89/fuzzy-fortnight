"""models_db.py — SQLite persistence layer (no SQLAlchemy)."""

import sqlite3
from pathlib import Path

DB_PATH = "instance/brain_tumor.db"


def _conn():
    Path("instance").mkdir(exist_ok=True)
    c = sqlite3.connect(DB_PATH)
    c.row_factory = sqlite3.Row
    c.execute("PRAGMA foreign_keys = ON")
    return c


def init_db():
    Path("instance").mkdir(exist_ok=True)
    c = _conn()
    c.executescript("""
        CREATE TABLE IF NOT EXISTS users (
            id            INTEGER PRIMARY KEY,
            username      TEXT    UNIQUE NOT NULL,
            email         TEXT    UNIQUE NOT NULL,
            password_hash TEXT    NOT NULL,
            created_at    TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS predictions (
            id          INTEGER PRIMARY KEY,
            user_id     INTEGER NOT NULL,
            filename    TEXT,
            mode        TEXT,
            result_json TEXT,
            image_path  TEXT,
            created_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(user_id) REFERENCES users(id)
        );
    """)
    c.commit()
    c.close()


def create_user(username, email, password_hash):
    try:
        c = _conn()
        cur = c.execute(
            "INSERT INTO users (username, email, password_hash) VALUES (?, ?, ?)",
            (username, email, password_hash),
        )
        c.commit()
        uid = cur.lastrowid
        c.close()
        return uid
    except sqlite3.IntegrityError:
        return None


def get_user_by_email(email):
    c = _conn()
    row = c.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
    c.close()
    return dict(row) if row else None


def get_user_by_id(user_id):
    c = _conn()
    row = c.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
    c.close()
    return dict(row) if row else None


def get_user_by_username(username):
    c = _conn()
    row = c.execute("SELECT * FROM users WHERE username = ?", (username,)).fetchone()
    c.close()
    return dict(row) if row else None


def save_prediction(user_id, filename, mode, result_json, image_path):
    c = _conn()
    c.execute(
        "INSERT INTO predictions (user_id, filename, mode, result_json, image_path)"
        " VALUES (?, ?, ?, ?, ?)",
        (user_id, filename, mode, result_json, image_path),
    )
    c.commit()
    c.close()


def get_user_history(user_id, limit=50):
    c = _conn()
    rows = c.execute(
        "SELECT * FROM predictions WHERE user_id = ?"
        " ORDER BY created_at DESC LIMIT ?",
        (user_id, limit),
    ).fetchall()
    c.close()
    return [dict(r) for r in rows]


def delete_history_item(item_id, user_id):
    c = _conn()
    cur = c.execute(
        "DELETE FROM predictions WHERE id = ? AND user_id = ?",
        (item_id, user_id),
    )
    c.commit()
    affected = cur.rowcount
    c.close()
    return affected > 0


def clear_user_history(user_id):
    c = _conn()
    c.execute("DELETE FROM predictions WHERE user_id = ?", (user_id,))
    c.commit()
    c.close()


def db_ok():
    try:
        c = _conn()
        c.execute("SELECT 1 FROM users LIMIT 1")
        c.close()
        return True
    except Exception:
        return False
