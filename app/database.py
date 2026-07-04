"""
SQLite storage: users, login sessions, and per-user saved reports.
No external database needed - fine for a hackathon. See README for the
persistence caveat on Render's free tier (the file survives restarts but
not full redeploys, unless you attach a persistent disk or external DB).
"""

import sqlite3
import json
import os
import secrets
from datetime import datetime, timezone

DB_PATH = os.path.join(os.path.dirname(__file__), "data", "reports.db")


def _get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = _get_connection()
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash BLOB NOT NULL,
            created_at TEXT NOT NULL
        )
        """
    )
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS sessions (
            token TEXT PRIMARY KEY,
            username TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
        """
    )
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS reports (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL,
            city TEXT NOT NULL,
            created_at TEXT NOT NULL,
            request_json TEXT NOT NULL,
            result_json TEXT NOT NULL
        )
        """
    )
    conn.commit()
    conn.close()


# ---------- Users ----------

def create_user(username: str, password_hash: bytes) -> None:
    conn = _get_connection()
    conn.execute(
        "INSERT INTO users (username, password_hash, created_at) VALUES (?, ?, ?)",
        (username, password_hash, datetime.now(timezone.utc).isoformat()),
    )
    conn.commit()
    conn.close()


def get_user_by_username(username: str):
    conn = _get_connection()
    row = conn.execute("SELECT * FROM users WHERE username = ?", (username,)).fetchone()
    conn.close()
    return dict(row) if row else None


# ---------- Sessions ----------

def create_session(username: str) -> str:
    token = secrets.token_urlsafe(32)
    conn = _get_connection()
    conn.execute(
        "INSERT INTO sessions (token, username, created_at) VALUES (?, ?, ?)",
        (token, username, datetime.now(timezone.utc).isoformat()),
    )
    conn.commit()
    conn.close()
    return token


def get_username_for_token(token: str):
    conn = _get_connection()
    row = conn.execute("SELECT username FROM sessions WHERE token = ?", (token,)).fetchone()
    conn.close()
    return row["username"] if row else None


def delete_session(token: str) -> None:
    conn = _get_connection()
    conn.execute("DELETE FROM sessions WHERE token = ?", (token,))
    conn.commit()
    conn.close()


# ---------- Reports ----------

def save_report(username: str, city: str, request_data: dict, result_data: dict) -> int:
    conn = _get_connection()
    cursor = conn.execute(
        """
        INSERT INTO reports (username, city, created_at, request_json, result_json)
        VALUES (?, ?, ?, ?, ?)
        """,
        (
            username,
            city,
            datetime.now(timezone.utc).isoformat(),
            json.dumps(request_data),
            json.dumps(result_data),
        ),
    )
    conn.commit()
    report_id = cursor.lastrowid
    conn.close()
    return report_id


def list_reports_for_user(username: str) -> list:
    conn = _get_connection()
    rows = conn.execute(
        "SELECT id, city, created_at FROM reports WHERE username = ? ORDER BY created_at DESC",
        (username,),
    ).fetchall()
    conn.close()
    return [dict(row) for row in rows]


def get_report(report_id: int, username: str):
    conn = _get_connection()
    row = conn.execute(
        "SELECT * FROM reports WHERE id = ? AND username = ?",
        (report_id, username),
    ).fetchone()
    conn.close()
    if row is None:
        return None
    data = dict(row)
    data["request_json"] = json.loads(data["request_json"])
    data["result_json"] = json.loads(data["result_json"])
    return data
